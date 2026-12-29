# -*- coding: utf-8 -*-
"""
Integration connector registry for Kristo Intelligence.

One place that knows every external network / protocol / marketplace the
system is wired to, exposes live status for the dashboard, and implements
the standard-x402 (EIP-3009 / X-PAYMENT) inbound rail through a facilitator.

Connectors:
  base-usdc-receiver      inbound   Base/USDC on-chain settlement (monitor)
  x402-challenge-v2       inbound   canonical x402 v2 challenge builders
  x402-eip3009            inbound   STANDARD X-PAYMENT rail via facilitator
  x402-outbound-buyer     outbound  pay OTHER x402 APIs (packages/x402-client)
  l402-lightning          outbound  L402 (Lightning macaroon/preimage) bridge
  mcp-sse                 inbound   MCP clients (Claude Desktop, Cursor, …)
  marketplace-x402scan    outbound  listing/distribution
  marketplace-payapi      outbound  listing/distribution
  marketplace-nohumans    outbound  listing/distribution
"""
import base64
import json
import logging
import os
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

from config import get_base_fee_receiver
import config
from redaction import redact_rpc

log = logging.getLogger(__name__)

# ── THE CRYPTO STACK IS IMPORTED HERE, AT MODULE LOAD, ON PURPOSE ───────────
#
# THE BUG THIS FIXES, and it took a bounded rail to see it. Every payment was
# refused after `precheck_payment_payload` cleared in 0.000s, and the step that
# followed — `_local_recover_signer`, pure EIP-712 arithmetic that costs 0.015s
# here — never returned inside twenty seconds.
#
# Because it was not arithmetic that was slow. `from eth_account import Account`
# sat INSIDE that function, and `eth_account` was not loaded at boot:
#
#     import main                                  2.51s
#     'eth_account' in sys.modules after import    False
#     'web3' in sys.modules after import           False
#
# The first payment therefore paid the whole import: measured, `eth_account`
# pulls in FOUR HUNDRED AND SEVENTEEN modules, 151 of them heavy — pycryptodome,
# eth_keys, eth_utils, cytoolz, rlp. That is ~1.2s on this machine and well over
# twenty on a 0.1-CPU instance, which is exactly the shape of the failure: fast
# locally, hanging in production, and nothing anywhere saying "import".
#
# Paying it once at boot, off the request path, is the whole fix. A buyer's first
# payment must not be the thing that compiles the crypto stack.
from eth_account import Account  # noqa: E402
from eth_account.messages import encode_typed_data  # noqa: E402

# ── Activity ledger (in-memory, per-process) ────────────────────────────────
_ACTIVITY = {}  # conn_id -> ISO timestamp of last real use


def touch(conn_id: str) -> None:
    """Record a real interaction with a connector (call it on every use)."""
    _ACTIVITY[conn_id] = datetime.now(timezone.utc).isoformat()


def last_activity(conn_id: str):
    return _ACTIVITY.get(conn_id)


# ── Standard x402 (EIP-3009) facilitator rail ───────────────────────────────
FACILITATOR_TIMEOUT = float(os.getenv("X402_FACILITATOR_TIMEOUT", "15"))

# Facilitator chain (tried in order on TRANSPORT errors):
#   1. env override X402_FACILITATOR_URL (if set)
#   2. PayAI public facilitator — free, no auth, supports x402 v2
#      (verified live 2026-08-31: recovers EIP-3009 signers exactly)
#   3. Coinbase CDP facilitator — needs CDP API keys (401 without); kept
#      last so a deployment with CDP credentials can adopt it.
_DEFAULT_CHAIN = [
    ("payai", "https://facilitator.payai.network"),
    ("cdp", "https://api.cdp.coinbase.com/platform/v2/x402"),
]

FACILITATOR_URL = os.getenv(
    "X402_FACILITATOR_URL",
    "https://facilitator.payai.network",
).rstrip("/")

# ── Dual-rail CDP selection (config only, double-gated 11.10) ──────────────
# Optional credential pair, namespaced from the legacy CDP_API_KEY_* names.
# Selection rule: BOTH present → the defaults portion of the chain prefers
# the CDP facilitator (PayAI stays as the transport fallback); anything less
# — which is every current deployment — keeps the chain and every byte of the
# default behavior EXACTLY as today. X402_FACILITATOR_URL keeps absolute
# priority when explicitly set. Activation (Render env, test settlements,
# CDP Bazaar listing) is OUT OF SCOPE and separately gated.
CDP_RAIL_KEY_ID_ENV = "FACILITATOR_CDP_API_KEY_ID"
CDP_RAIL_KEY_SECRET_ENV = "FACILITATOR_CDP_API_KEY_SECRET"
_CHAIN_BY_NAME = dict(_DEFAULT_CHAIN)


def _cdp_rail_ready() -> bool:
    """True only when the full dual-rail CDP credential pair is configured."""
    return bool(
        (os.getenv(CDP_RAIL_KEY_ID_ENV) or "").strip()
        and (os.getenv(CDP_RAIL_KEY_SECRET_ENV) or "").strip()
    )


def _facilitator_chain():
    chain = []
    env_url = os.getenv("X402_FACILITATOR_URL", "").strip()
    if env_url:
        chain.append(("env", env_url.rstrip("/")))
    if _cdp_rail_ready():
        # Opt-in switch (see block comment): CDP first, PayAI still behind it.
        chain.append(("cdp", _CHAIN_BY_NAME["cdp"]))
        chain.append(("payai", _CHAIN_BY_NAME["payai"]))
    else:
        chain.extend(_DEFAULT_CHAIN)
    return chain


def _facilitator_post(base_url: str, endpoint: str, body: dict,
                      token: str | None = None):
    """
    POST JSON to a facilitator; returns (http_status, parsed_dict_or_None,
    raw_text, response_headers_dict). Logs every attempt and every failure
    reason clearly — this is the observability PayAPI's review asked for.

    The response HEADERS are returned too: facilitator extension receipts
    (EXTENSION-RESPONSES) travel there and must reach the client.
    """
    url = f"{base_url}/{endpoint}"
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode(),
        method="POST",
        headers=headers,
    )
    try:
        with urllib.request.urlopen(req, timeout=FACILITATOR_TIMEOUT) as resp:
            raw = resp.read().decode()
            resp_headers = dict(resp.headers or {})
            try:
                return resp.status, json.loads(raw), raw, resp_headers
            except ValueError:
                return resp.status, None, raw, resp_headers
    except urllib.error.HTTPError as e:
        raw = e.read().decode(errors="replace")[:500]
        log.warning("facilitator %s %s -> HTTP %s: %s",
                    base_url, endpoint, e.code, raw)
        return e.code, None, raw, dict(getattr(e, "headers", None) or {})
    except Exception as e:  # transport (DNS, timeout, TLS)
        log.warning("facilitator %s %s -> %s: %s",
                    base_url, endpoint, type(e).__name__, e)
        return None, None, f"{type(e).__name__}: {redact_rpc(e)}", {}


def decode_payment_payload(header_value):
    """
    Decode the PAYMENT-SIGNATURE payload — DOUBLE COMPATIBILITY (audit #5).

    Accepts BOTH alphabets so no existing client breaks on the encoding fix:
      * STANDARD base64 with padding — what the x402 v2 SDK emits via its
        safeBase64Encode (btoa / Buffer.toString("base64")),
      * base64url, padding optional — our legacy form clients may still send.
    Already-decoded dicts pass through. Returns a dict or None (logged).
    """
    if isinstance(header_value, dict):
        return header_value
    if not header_value or not isinstance(header_value, str):
        return None
    data = header_value.strip()
    padded = data + "=" * (-len(data) % 4)
    # urlsafe first: Python translates -_ then decodes, and leaves +/ intact —
    # one pass that correctly handles BOTH alphabets. b64decode is the belt.
    for decoder in (base64.urlsafe_b64decode, base64.b64decode):
        try:
            return json.loads(decoder(padded))
        except Exception:
            continue
    log.warning("PAYMENT-SIGNATURE payload undecodable in both alphabets: %.80s",
                data)
    return None


# б2 (07.10, одит): авторизационният прозорец има ГОРНА граница — challenge-ът
# обявява maxTimeoutSeconds=60; по-дълъг прозорец = replayable подпис по-дълго
# от договореното. Валидира се спрямо ВРЕМЕТО НА СЪРВЪРА.
_MAX_AUTH_WINDOW_SECONDS = 60

# Clock skew, and why the buyer cannot pay without it (measured 29.12.2026).
#
# The client signs `validBefore = ITS clock + maxTimeoutSeconds`. We check against OUR
# clock. So a client whose clock runs ahead of ours by more than its own round trip is
# refused -- for signing exactly what we publish. Measured on the live service: our test
# host's clock is 0.40s AHEAD of the service's, and a signature built on the published
# 60s was refused 2 times out of 2, while the identical code with 55s was served. The
# refusal is not a bad signature: the published limit is simply unusable as published.
#
# Ten seconds is deliberately more than any sane clock skew and small enough to be
# meaningless as a replay bound: an authorization is single-use on chain by its nonce,
# so the seconds of skew close nothing that the nonce does not already close. Read the
# allowance as part of the published tolerance, not as a relaxation of it.
_AUTH_WINDOW_CLOCK_SKEW_SECONDS = 10

#: The upper bound actually enforced, and the ONLY place it is formed.
_AUTH_WINDOW_ENFORCED_SECONDS = (
    _MAX_AUTH_WINDOW_SECONDS + _AUTH_WINDOW_CLOCK_SKEW_SECONDS
)


def precheck_payment_payload(payload: dict, requirements: dict):
    """
    Structural pre-check of the decoded EIP-3009 payload against the
    requirements WE issued in the 402 challenge. Returns a list of problems
    (empty list = structurally valid). Covers exactly what the review asked
    to see validated: scheme, network, amount, receiver, asset and the
    authorization time window (validAfter/validBefore).
    
    FIX v3: Also validate extra.name and extra.version are pinned exactly
    to what was challenged (no polymorphic clients).
    """
    problems = []
    # `_accepted_option`, not `payload.get("accepted")`: our 402 ships `accepts`,
    # an ARRAY, and a client echoing it back sends `accepts` — so reading only
    # the singular spelling left `accepted` empty and skipped the scheme, network
    # and asset checks entirely. `_accepted_option` reads both spellings, so the
    # checks now run on the same object the client actually accepted.
    accepted = _accepted_option(payload)
    inner = payload.get("payload") or {}
    auth = inner.get("authorization") or {}
    # The EIP-712 domain `_local_recover_signer` builds comes from the ACCEPTED
    # option's `extra` (spec spelling). This used to read only the TOP-LEVEL
    # `extra`, so the pinning check validated an object that was not the one the
    # signature was made over. Read the accepted one first and keep the
    # top-level as a fallback for clients that echo it there.
    extra = accepted.get("extra") or payload.get("extra") or {}
    now = int(time.time())

    if accepted.get("scheme") not in (None, "exact"):
        problems.append(f"scheme mismatch: {accepted.get('scheme')!r} != 'exact'")
    # THE NETWORK IS WHATEVER WE CHALLENGED, NOT WHATEVER WE USED TO CHALLENGE.
    #
    # This line read `not in (None, "eip155:8453")` — Base spelled as a literal —
    # until 29.12.2026, when Arc became a second accepted network. **A hardcoded
    # chain in a verifier is a refusal waiting for a new rail:** an Arc payment,
    # correctly signed over the Arc domain, would have been rejected here with
    # `network mismatch` and the reason would have named the BUYER's network as
    # wrong. The requirement now supplies the expected value, and the literal is
    # kept only as the fallback for a caller that passes requirements without one,
    # so every pre-Arc code path behaves exactly as it did.
    _want_network = requirements.get("network") or "eip155:8453"
    if accepted.get("network") not in (None, _want_network):
        problems.append(
            f"network mismatch: {accepted.get('network')!r} != {_want_network!r}")
    want_amount = str(requirements.get("amount", ""))
    # The SIGNED value is what actually moves money on-chain; the echoed
    # accepted.amount is client-supplied and unsigned. Reading the echo first
    # (audit F-02) let a payload echo the full price while signing a far smaller
    # value: a genuine signature over 1 atomic unit plus an echoed 5000 passed
    # this function with zero problems, and _self_broadcast_settlement then
    # broadcasts the signed value, so the buyer would have received $0.005 of
    # data for $0.000001. The signature decides; the echo is only a fallback for
    # payloads that carry no authorization value at all.
    signed_amount = auth.get("value")
    echoed_amount = accepted.get("amount")
    # Only a lying echo is a problem: one claiming MORE than was signed. An echo
    # that claims less is a client paying above the quoted price, which is
    # allowed — rejecting that would be stricter than the protocol and could
    # turn away real money.
    if (signed_amount is not None and echoed_amount is not None
            and str(signed_amount).isdigit() and str(echoed_amount).isdigit()
            and int(echoed_amount) > int(signed_amount)):
        problems.append(
            f"accepted.amount {echoed_amount} > signed authorization.value "
            f"{signed_amount}: the echo is unsigned and cannot raise the price"
        )
    got_amount = str(signed_amount if signed_amount is not None
                     else (echoed_amount or ""))
    if want_amount and got_amount.isdigit() and int(got_amount) < int(want_amount):
        problems.append(
            f"amount below price: {got_amount} < {want_amount} atomic units"
        )
    if accepted.get("asset") not in (None, requirements.get("asset")):
        problems.append(f"asset mismatch: {accepted.get('asset')!r}")
    if auth.get("to") and str(auth.get("to")).lower() != str(
        requirements.get("payTo", "")
    ).lower():
        problems.append(
            f"authorization.to != payTo: {auth.get('to')} != {requirements.get('payTo')}"
        )
    try:
        valid_before = int(auth.get("validBefore", "0"))
        valid_after = int(auth.get("validAfter", "0"))
        if valid_before <= now:
            problems.append(
                f"authorization expired: validBefore={valid_before} <= now={now}"
            )
        if valid_after > now:
            problems.append(
                f"authorization not yet valid: validAfter={valid_after} > now={now}"
            )
        # б2: горна граница на прозореца. The published maxTimeoutSeconds PLUS the clock-skew
        # allowance, because the buyer signs against its own clock and cannot read ours.
        if valid_before > now + _AUTH_WINDOW_ENFORCED_SECONDS:
            problems.append(
                f"authorization window too long: validBefore={valid_before} > "
                f"now+{_AUTH_WINDOW_ENFORCED_SECONDS}s (maxTimeoutSeconds="
                f"{_MAX_AUTH_WINDOW_SECONDS}s + {_AUTH_WINDOW_CLOCK_SKEW_SECONDS}s "
                f"clock-skew allowance). Sign a shorter window."
            )
    except (ValueError, TypeError):
        problems.append("validAfter/validBefore are not integers")
    if not inner.get("signature"):
        problems.append("payload.signature missing")
    
    # FIX v3: Validate extra.name and extra.version are pinned (no polymorphic clients)
    expected_name = requirements.get("extra_name")
    expected_version = requirements.get("extra_version")
    
    if expected_name and extra.get("name") != expected_name:
        problems.append(
            f"extra.name mismatch: {extra.get('name')!r} != {expected_name!r}"
        )
    if expected_version and extra.get("version") != expected_version:
        problems.append(
            f"extra.version mismatch: {extra.get('version')!r} != {expected_version!r}"
        )
    
    return problems


def _accepted_option(payload: dict) -> dict:
    """The payment option the client accepted — under EITHER spelling.

    THE BUG THIS FIXES, found on the live rail on 08.11.2026. The x402 v2 spec
    names the chosen option `accepted` (singular, one object), and this code read
    exactly that:

        accepted = payload.get("accepted") or {}

    But clients echo what the 402 GAVE them, and our 402 ships `accepts` — an
    ARRAY. So `accepted` came back empty, `verifyingContract` became None, and
    EIP-712 recovery failed on every genuine payment:

        local_eip712_recovery_failed: ValueError: Missing value for field
        `verifyingContract` of type `address`

    A payment that cannot be verified is a sale that cannot happen, and the
    refusal was recorded honestly as a 401 — which is why the dashboard showed
    `credentials_today: 8` and nobody noticed the two spellings behind it.

    Accepting both is not laxity: the array case is unambiguous (one option was
    offered, so that is the one accepted), and rejecting a real buyer over a
    field name is the more expensive mistake by far.
    """
    accepted = payload.get("accepted")
    if isinstance(accepted, dict) and accepted:
        return accepted
    accepts = payload.get("accepts")
    if isinstance(accepts, list) and accepts and isinstance(accepts[0], dict):
        return accepts[0]
    if isinstance(accepts, dict):        # some clients send a bare object
        return accepts
    return {}


def _local_recover_signer(payload: dict, requirements: dict = None):
    """
    Local EIP-712 recovery for the exact/EIP-3009 TransferWithAuthorization
    message (Base mainnet USDC domain: name 'USD Coin', version '2').
    Returns (recovered_address | None, error | None). Fails fast with a
    precise reason before any facilitator is involved.

    THE DOMAIN IS OURS, NOT THE CLIENT'S. It used to be built entirely from the
    client's `accepted` block, so a client that echoed a PARTIAL `accepted` —
    `scheme` and `network`, say, but no `asset` — left `verifyingContract` as
    None and eth_account raised

        ValueError: Missing value for field `verifyingContract` of type `address`

    which surfaced as `local_eip712_recovery_failed` and read like our bug, and
    cost the sale. Observed twice on 09.11. We KNOW the asset, the network and
    the token domain — we issued them in the 402 — so they win, and the client's
    values are only a fallback for a payload that carries more than we asked for.
    This is the same rule as `_merged_requirements`, for the same reason.

    Recovering against OUR domain is also the correct CHECK: a signature made
    over a different domain recovers to a different address, which then fails
    the `from` comparison at the call site — exactly the rejection we want.
    """
    try:
        from eth_account import Account
        from eth_account.messages import encode_typed_data

        accepted = _accepted_option(payload)
        req = dict(requirements or {})
        inner = payload.get("payload") or {}
        auth = inner.get("authorization") or {}
        # Server first, client as fallback.
        req_extra = req.get("extra")
        extra = (req_extra if isinstance(req_extra, dict) else None) \
            or accepted.get("extra") or payload.get("extra") or {}
        network = str(req.get("network") or accepted.get("network") or "eip155:8453")
        chain_id = int(network.split(":")[1]) if ":" in network else 8453
        verifying_contract = req.get("asset") or accepted.get("asset")
        if not verifying_contract:
            # A clean refusal instead of eth_account's raw ValueError: nothing
            # named an asset, so there is no domain to recover against.
            return None, ("no asset in the payload or in the requirements, so "
                          "the EIP-712 domain has no verifyingContract")
        domain = {
            "name": extra.get("name") or "USD Coin",
            "version": extra.get("version") or "2",
            "chainId": chain_id,
            "verifyingContract": verifying_contract,
        }
        types = {"TransferWithAuthorization": [
            {"name": "from", "type": "address"},
            {"name": "to", "type": "address"},
            {"name": "value", "type": "uint256"},
            {"name": "validAfter", "type": "uint256"},
            {"name": "validBefore", "type": "uint256"},
            {"name": "nonce", "type": "bytes32"},
        ]}
        sm = encode_typed_data(
            domain_data=domain, message_types=types, message_data=auth
        )
        recovered = Account.recover_message(sm, signature=inner.get("signature"))
        return recovered, None
    except Exception as e:
        return None, f"{type(e).__name__}: {redact_rpc(e)}"


def _with_accepted(payload: dict, requirements: dict) -> dict:
    """Ensure the forwarded payload names the option the buyer accepted.

    THE GAP THIS CLOSES, and it is what makes our fallback real.

    Measured 09.11 by calling PayAI directly and reading the body:

        HTTP 400
        {"errorReason":"invalid_payload",
         "errorMessage":"accepted: Invalid input: expected object,
                         received undefined"}

    x402 v2 names the chosen option `accepted` — ONE OBJECT. Our 402 ships
    `accepts`, an ARRAY, and a client that simply echoes what it was given sends
    the array back. CDP tolerates that; PayAI does not.

    So until now the facilitator chain was only a fallback for clients that spell
    the field the spec way. Everyone else — including most agents echoing our own
    402 — had exactly ONE working facilitator, and Coinbase has scheduled system
    maintenance on 14 November with up to four hours of degraded performance
    across multiple products. A single point of failure with a maintenance window
    announced in advance is not a fallback.

    FILLING IT IN IS RECONSTRUCTION, NOT FALSIFICATION. The server built the 402,
    so it knows the options it offered; `accepted` records WHICH ONE was taken, and
    when only one was offered there is nothing to guess. The buyer's signature is
    over the authorization, not over this field, and `paymentRequirements` is
    already merged from the buyer's own accepted values.

    A client that sent `accepted` keeps it, byte for byte — its answer wins.
    """
    if not isinstance(payload, dict) or payload.get("accepted"):
        return payload
    option = _accepted_option(payload)
    if not option:
        return payload
    out = dict(payload)
    out["accepted"] = option
    log.warning("x402 payload carried no `accepted` — filled it from the "
                "client's own terms (%s %s) so the facilitator chain is not a "
                "single point of failure",
                option.get("scheme", "?"), option.get("amount", "?"))
    return out


def _merged_requirements(payload: dict, requirements: dict) -> dict:
    """Requirements as the SERVER issued them.

    The client's echo must not override the server's terms. The client controls
    the payload, so a client that echoes `asset`/`payTo`/`network`/`amount` from
    a different domain could redirect the settlement to a token it chose. The
    server's 402 is the authority; `precheck_payment_payload` already rejects an
    echo that disagrees with it. Only the scheme is taken from the client — it is
    the client's choice among the options the server offered.

    This used to be "the client's echoed values win". The docstring claimed the
    signature is over the buyer's values, which is true — but the buyer's values
    are the client's own, and the server cannot verify a signature against a
    domain the client picked. The server's terms are the domain, so they win.
    """
    merged = dict(requirements)
    accepted = _accepted_option(payload or {})
    if accepted.get("scheme") is not None:
        merged["scheme"] = accepted["scheme"]
    return merged


def _requirements_for(facilitator: str, requirements: dict) -> dict:
    """The requirements as THIS facilitator should receive them.

    TWO things are stripped, and both were measured on the live catalogue on
    16.11.2026 rather than reasoned about:

    1. `resource` has two legitimate shapes. The x402 spec declares it a string
       URI, and CDP — which has settled our payments for months — expects that.
       A facilitator that also publishes a catalogue indexes the settlement by
       the OBJECT form (`resource.url`), which is how our own 402 publishes it;
       handed the string it accepts the payment and then lists nothing. So the
       server sends both and this picks one per facilitator.

    2. `extra_name` / `extra_version` are OURS. They exist so the server's own
       `precheck_payment_payload` can pin the EIP-712 domain, they appear in no
       facilitator schema, and sending them STOPS THE INDEXING ENTIRELY. Isolated
       by settling the same route three ways: with them, /api/stats was settled
       eight times across two rounds and never listed; without them, and with the
       spec-legal `description` and `mimeType` still present, it listed within 45
       seconds. The cost was silent — the settlement still succeeded, so the
       client saw a tx and we simply never appeared.

    The helper keys are dropped for every facilitator either way; they are not
    spec fields and nothing off-process should ever see them.
    """
    reqs = dict(requirements)
    obj = reqs.pop("resource_object", None)
    url = reqs.pop("resource_url", None)
    reqs.pop("extra_name", None)
    reqs.pop("extra_version", None)
    if facilitator == "cdp":
        if url is not None:
            reqs["resource"] = url
    elif isinstance(obj, dict):
        reqs["resource"] = obj
    return reqs


#: Set `X402_LOG_OUTBOUND=1` to log the SHAPE of every settlement body sent to a
#: facilitator — keys, types, and the resource URL, never a signature.
#:
#: Added 16.11.2026 while chasing why a route settled through the live server is
#: never listed while the same route settled by a direct local call is listed
#: within 45 seconds. Two defects were found that way (`resource` as a string,
#: and our own `extra_name`/`extra_version`), and the remaining difference could
#: not be found by reading the code — only by comparing what actually leaves.
#: Off by default: this is a diagnostic, not telemetry.
_OUTBOUND_SHAPE = os.getenv("X402_LOG_OUTBOUND", "").strip() == "1"


def _log_outbound_shape(facilitator: str, body: dict) -> None:
    """Log what is actually being sent, without logging anything secret."""
    if not _OUTBOUND_SHAPE:
        return
    try:
        reqs = body.get("paymentRequirements") or {}
        pl = body.get("paymentPayload") or {}
        res = reqs.get("resource")
        pres = pl.get("resource")
        log.warning(
            "x402 OUTBOUND[%s] reqKeys=%s resource=%s url=%s | "
            "plKeys=%s plResource=%s plAccepted=%s | bodyKeys=%s header=%s",
            facilitator, sorted(reqs),
            "object" if isinstance(res, dict) else type(res).__name__,
            (res.get("url") if isinstance(res, dict) else res),
            sorted(pl), "object" if isinstance(pres, dict) else type(pres).__name__,
            sorted(pl.get("accepted") or {}) if isinstance(pl.get("accepted"), dict)
            else bool(pl.get("accepted")),
            sorted(body),
            len(body.get("paymentHeader") or "") if body.get("paymentHeader") else 0)
    except Exception as exc:  # noqa: BLE001 — a diagnostic must never break a settle
        log.warning("x402 OUTBOUND shape log failed: %s", type(exc).__name__)


def _split_signature(signature_hex: str):
    """
    Split a 65-byte hex signature into (v, r, s). Handles both v=27/28 and
    yParity 0/1 encodings. Returns (v:int, r:bytes, s:bytes) or None.
    """
    try:
        raw = signature_hex[2:] if signature_hex.startswith("0x") else signature_hex
        sig = bytes.fromhex(raw)
        if len(sig) != 65:
            return None
        r, s, v = sig[:32], sig[32:64], sig[64]
        v = v if v >= 27 else v + 27
        return v, r, s
    except (ValueError, TypeError):
        return None


# ERC-20 transferWithAuthorization (EIP-3009) selector on USDC:
# transferWithAuthorization(address,address,uint256,uint256,uint256,bytes32,uint8,bytes32,bytes32)
_TWA_SELECTOR = "e3ee160b"

#: ONE gas wallet means ONE nonce sequence. Two concurrent settlements that both
#: call `get_transaction_count` read the SAME number, so the second transaction
#: is rejected as "nonce too low" — or, worse, replaces the first in the
#: mempool and burns gas for a settlement nobody records. The read-and-send is
#: held under one lock, and the count is read with "pending" so a transaction
#: already sent but not yet mined is counted too.
_SELF_BROADCAST_LOCK = threading.Lock()


def _self_broadcast_settlement(payload: dict):
    """
    Broadcast the buyer's transferWithAuthorization ourselves — we ARE the
    facilitator. Our wallet only pays gas; funds flow buyer → receiver and
    nobody can alter amount or destination (they are signed by the buyer).
    Requires WALLET_PRIVATE_KEY with a dust of Base ETH for gas (~$0.001
    per settlement). Returns (tx_hash | None, detail).
    """
    key = (os.getenv("WALLET_PRIVATE_KEY") or "").strip()
    if not key:
        return None, "self_broadcast: no WALLET_PRIVATE_KEY configured"
    try:
        from web3 import Web3
        from eth_account import Account
        from eth_abi import encode as abi_encode

        rpc = os.getenv("BASE_RPC_URL", "https://mainnet.base.org")
        w3 = Web3(Web3.HTTPProvider(rpc, {"timeout": 20}))
        if not w3.is_connected():
            return None, "self_broadcast: RPC not reachable"
        acct = Account.from_key(key if key.startswith("0x") else "0x" + key)

        inner = payload.get("payload") or {}
        auth = inner.get("authorization") or {}
        parts = _split_signature(inner.get("signature", ""))
        if not parts:
            return None, "self_broadcast: signature is not a 65-byte hex"
        v, r, s = parts

        gas_balance = w3.eth.get_balance(acct.address)
        gas_price = w3.eth.gas_price
        max_fee_per_gas = gas_price * 2
        gas_cap = 120000
        required_wei = max_fee_per_gas * gas_cap
        if gas_balance <= required_wei:
            return None, (
                f"self_broadcast: gas wallet {acct.address} has "
                f"{gas_balance / 1e18:.8f} ETH but one settlement needs up to "
                f"~{required_wei / 1e18:.8f} ETH — fund it with Base ETH"
            )

        data = bytes.fromhex(_TWA_SELECTOR) + abi_encode(
            ["address", "address", "uint256", "uint256", "uint256",
             "bytes32", "uint8", "bytes32", "bytes32"],
            [auth["from"], auth["to"], int(auth["value"]),
             int(auth["validAfter"]), int(auth["validBefore"]),
             bytes.fromhex(auth["nonce"][2:] if auth["nonce"].startswith("0x")
                           else auth["nonce"]),
             v, r, s],
        )
        to_address = Web3.to_checksum_address(os.getenv(
            "BASE_USDC_CONTRACT",
            "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"))

        # ── Free pre-flight: would this authorization actually succeed? ──────
        # Broadcasting costs OUR gas and nobody reimburses a transaction that
        # reverts. Every way this can fail is knowable BEFORE spending anything:
        # a nonce already spent, a `validBefore` already past, a `validAfter`
        # still in the future, or a payer who simply holds no USDC. An anonymous
        # client controls all four, so without this check anyone can make our gas
        # wallet pay for a doomed transaction, repeatedly and for free.
        #
        # This cannot refuse a paying customer. A payer who really holds the
        # funds inside a live window simulates clean and we broadcast exactly as
        # before. If it does NOT simulate clean we merely decline to spend OUR
        # gas — the caller falls through to the facilitator chain, which pays its
        # own, so a funded payer is still settled through them.
        try:
            w3.eth.call(
                {"from": acct.address, "to": to_address, "data": data,
                 "value": 0},
                block_identifier="latest",
            )
        except Exception as exc:                      # noqa: BLE001 — any revert
            reason = " ".join(str(exc).split())[:160]
            log.info("self-broadcast declined: authorization would revert (%s)",
                     reason)
            return None, (
                "self_broadcast: authorization would revert (%s) — not "
                "spending gas on it" % reason)

        # The nonce read and the broadcast are ONE critical section: with two
        # threads, both could read the same count before either sends, and the
        # second transaction would be rejected as "nonce too low" (or replace
        # the first, burning gas for a settlement nobody records).
        with _SELF_BROADCAST_LOCK:
            tx = {
                "from": acct.address,
                "to": to_address,
                "data": data,
                "value": 0,
                "nonce": w3.eth.get_transaction_count(acct.address, "pending"),
                "chainId": 8453,
                "maxFeePerGas": max_fee_per_gas,
                "maxPriorityFeePerGas": w3.to_wei(0.001, "gwei"),
                "gas": gas_cap,
            }
            signed = acct.sign_transaction(tx)
            tx_hash = w3.eth.send_raw_transaction(signed.raw_transaction)
        hex_tx = tx_hash.hex() if hasattr(tx_hash, "hex") else str(tx_hash)
        log.info("self-broadcast settlement sent: tx=%s broadcaster=%s",
                 hex_tx, acct.address)

        # Confirm the receipt — a revert means the buyer's USDC did NOT move,
        # so we must NOT grant the call (this is exactly what a canary checks).
        deadline = time.time() + 24
        while time.time() < deadline:
            try:
                receipt = w3.eth.get_transaction_receipt(tx_hash)
                status = receipt.get("status")
                if status == 1:
                    block = receipt.get("blockNumber")
                    log.info("self-broadcast settlement CONFIRMED: tx=%s block=%s",
                             hex_tx, block)
                    return hex_tx, "settled_self_broadcast"
                if status == 0:
                    log.warning("self-broadcast settlement REVERTED: tx=%s "
                                "(buyer USDC balance or replay?)", hex_tx)
                    return None, (
                        f"self_broadcast_reverted: tx {hex_tx} — the on-chain "
                        f"transferWithAuthorization failed (insufficient buyer "
                        f"USDC balance or authorization already used)"
                    )
            except Exception:
                pass  # not yet mined — keep polling
            time.sleep(2)
        # Not confirmed within 24s — do NOT grant; the monitor may reconcile
        # the transfer later, but this request fails closed.
        return None, (
            f"self_broadcast_pending: tx {hex_tx} not confirmed within 24s — "
            f"retry the same PAYMENT-SIGNATURE shortly (one-time-use nonce "
            f"protects against double settle)"
        )
    except Exception as e:
        log.warning("self-broadcast settlement failed: %s: %s",
                    type(e).__name__, e)
        return None, f"self_broadcast_error: {type(e).__name__}: {redact_rpc(e)}"


def _cdp_jwt(host: str, path: str = "/platform/v2/x402/verify",
             method: str = "POST"):
    """
    Build a CDP Platform JWT for the x402 facilitator endpoints.

    Claims format VERIFIED against the live CDP gateway (2026-09-01, HTTP 400
    = auth accepted) using the official cdp-sdk as ground truth:
      header : {alg: ES256, kid: <KEY_ID>, nonce, typ: JWT}
      claims : {sub: <KEY_ID>, iss: 'cdp', nbf, exp,
                uris: ['<METHOD> <host><path>']}
    NOTE: 'aud' and 'iat' are NOT part of CDP's accepted claims — including
    them caused silent 401s. 'uris' (method + host + path, no scheme) is
    the auth discriminator. Supports BOTH CDP secret formats:
      - PEM EC private key ("-----BEGIN EC PRIVATE KEY-----") — current portal
      - legacy base64-encoded raw 32-byte key
    Handles Render-style pasting artifacts: literal "\\n" escapes in the PEM,
    surrounding quotes and whitespace.
    Returns (token | None, detail) where detail explains a failure precisely
    (missing keys vs unparseable PEM vs wrong curve).
    """
    key_id = (os.getenv(CDP_RAIL_KEY_ID_ENV) or
              os.getenv("CDP_API_KEY_ID") or
              os.getenv("X402_FACILITATOR_API_KEY_ID") or "").strip()
    secret = (os.getenv(CDP_RAIL_KEY_SECRET_ENV) or
              os.getenv("CDP_API_KEY_SECRET") or
              os.getenv("X402_FACILITATOR_API_KEY_SECRET") or "").strip()
    if not key_id or not secret:
        missing = []
        if not key_id:
            missing.append("CDP_API_KEY_ID")
        if not secret:
            missing.append("CDP_API_KEY_SECRET")
        return None, f"missing env: {', '.join(missing)}"
    try:
        import base64 as _b64
        import uuid
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import ec
        from cryptography.hazmat.primitives.asymmetric.utils import (
            decode_dss_signature,
        )

        # Normalize common paste artifacts before parsing.
        if secret.startswith('"') and secret.endswith('"'):
            secret = secret[1:-1]
        if "\\n" in secret:
            secret = secret.replace("\\n", "\n")
        secret = secret.strip()

        # A secret that is not PEM text may still be a PEM wrapped in base64
        # (the new CDP export). Decode the base64 layer once; if the result is
        # PEM text, re-enter the PEM path. This is a loop, not a recursive call
        # — no environment mutation, no infinite recursion.
        if "-----BEGIN" not in secret:
            try:
                _raw = _b64.b64decode(secret)
            except Exception:
                _raw = b""
            if _raw[:10] == b"-----BEGIN":
                secret = _raw.decode(errors="replace")

        if "-----BEGIN" in secret:
            # Rebuild a CANONICAL PEM from whatever mangling the env var
            # suffered (newlines stripped to spaces, single-line paste, etc.):
            # extract the base64 payload between the markers, remove ALL
            # whitespace, re-encode as proper 64-char-line DER PEM.
            import re as _re
            # The secret may be double-encoded: base64(PEM), as the new CDP
            # export does. Decode the base64 layer, and if the result is PEM
            # text, decode again. This is a LOOP, not a recursive call: the old
            # code set os.environ["CDP_API_KEY_SECRET"] and called _cdp_jwt
            # itself — a global mutation in a multi-threaded server, and an
            # infinite recursion when the secret came from CDP_RAIL_KEY_SECRET_ENV.
            for _ in range(2):
                m = _re.search(r"-----BEGIN ([A-Z ]+)-----(.*?)-----END", secret, _re.S)
                if not m:
                    return None, (
                        "CDP_API_KEY_SECRET looks like a PEM but has no "
                        "BEGIN/END markers we can parse"
                    )
                b64_payload = _re.sub(r"\s+", "", m.group(2))
                try:
                    # PEM base64 has '=' padding ONLY at the very end — truncate
                    # anything after the first '=' (handles paste junk appended
                    # to the secret), then re-pad to a multiple of 4.
                    first_pad = b64_payload.find("=")
                    if first_pad != -1:
                        b64_payload = b64_payload[:first_pad]
                    core = b64_payload.rstrip("=")
                    der = _b64.b64decode(
                        core + "=" * ((-len(core)) % 4)
                    )
                except Exception as e:
                    return None, (
                        f"CDP_API_KEY_SECRET base64 payload is not decodable: "
                        f"{type(e).__name__}: {redact_rpc(e)}"
                    )
                if der[:10] == b"-----BEGIN":
                    secret = der.decode(errors="replace")
                    continue
                break
            try:
                priv = serialization.load_der_private_key(der, password=None)
            except Exception as e:
                return None, (
                    f"CDP_API_KEY_SECRET DER parse failed "
                    f"(len={len(der)}B, not a valid DER EC key): "
                    f"{type(e).__name__}: {redact_rpc(e)}"
                )
            if not isinstance(priv, ec.EllipticCurvePrivateKey):
                return None, (
                    "CDP_API_KEY_SECRET is not an EC private key "
                    f"(got {type(priv).__name__})"
                )
            if priv.curve.name != "secp256r1":
                return None, (
                    f"CDP_API_KEY_SECRET curve is {priv.curve.name} — ES256 "
                    f"requires secp256r1 (P-256); create an EC (not Ed25519) "
                    f"key in the CDP portal"
                )
        else:
            priv = ec.derive_private_key(
                int.from_bytes(_b64.b64decode(secret), "big"), ec.SECP256R1()
            )
        header = {"alg": "ES256", "kid": key_id, "nonce": str(uuid.uuid4())}
        now = int(time.time())
        claims = {"sub": key_id, "iss": "cdp",
                  "nbf": now, "exp": now + 120,
                  "uris": [f"{method} {host}{path}"]}

        def b64(obj):
            return _b64.urlsafe_b64encode(
                obj if isinstance(obj, bytes) else json.dumps(obj).encode()
            ).rstrip(b"=")

        inp = b64(header) + b"." + b64(claims)
        der_sig = priv.sign(inp, ec.ECDSA(hashes.SHA256()))
        r, s = decode_dss_signature(der_sig)
        jwt_sig = r.to_bytes(32, "big") + s.to_bytes(32, "big")
        token = (inp + b"." + b64(jwt_sig)).decode()
        log.info("CDP JWT built successfully (kid=%s…, PEM=%s)",
                 key_id[:24], "-----BEGIN" in secret)
        return token, "ok"
    except Exception as e:
        detail = f"jwt_build_failed: {type(e).__name__}: {redact_rpc(e)}"
        log.warning("CDP JWT build failed: %s", detail)
        return None, detail


def _local_verify_transaction_payload(pl: dict, requirements: dict):
    """
    Verify a v2 transaction-shape payload (newest x402 v2 'exact' scheme):
      payload: {transaction: <signed raw tx hex>, from: <buyer address>}
    The client signs a full USDC.transfer(payTo, amount) transaction; the
    facilitator broadcasts it. Checks:
      1. signature recovers to 'from'
      2. chainId == Base (8453)
      3. tx.to == USDC contract
      4. tx.data == transfer(receiver, amount >= price)
    Returns (ok, payer, detail).
    """
    from eth_account import Account
    from eth_utils import keccak as _keccak

    inner = pl.get("payload") or {}
    raw_tx = inner.get("transaction")
    declared_from = inner.get("from") or pl.get("from")
    if not raw_tx or not declared_from:
        return False, None, "transaction payload missing 'transaction'/'from'"
    raw_hex = raw_tx[2:] if raw_tx.startswith("0x") else raw_tx
    try:
        signer = Account.recover_transaction("0x" + raw_hex)
    except Exception as e:
        return False, declared_from or None, f"tx_recovery_failed: {redact_rpc(e)}"
    if str(signer).lower() != str(declared_from).lower():
        return False, signer, f"tx signer {signer} != declared from {declared_from}"
    try:
        from eth_account.typed_transactions.typed_transaction import (
            TypedTransaction,
        )
        from hexbytes import HexBytes
        raw_bytes = bytes.fromhex(raw_hex)
        tt = TypedTransaction.from_bytes(HexBytes(raw_bytes))
        as_dict = tt.as_dict()
        tx_to = as_dict.get("to")
        tx_data = as_dict.get("data") or b""
        chain_id = as_dict.get("chainId") or as_dict.get("chain_id")
    except Exception as e:
        return False, signer, f"tx_decode_failed: {redact_rpc(e)}"
    if chain_id and int(chain_id) != 8453:
        return False, signer, f"tx chainId {chain_id} != Base 8453"
    to_s = ("0x" + tx_to.hex()) if isinstance(tx_to, (bytes, bytearray)) else str(tx_to)
    usdc = (os.getenv("BASE_USDC_CONTRACT",
                      "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913")).lower()
    if str(to_s).lower() != usdc:
        return False, signer, f"tx.to {to_s} is not the USDC contract"
    data_hex = tx_data.hex() if isinstance(tx_data, (bytes, bytearray)) else str(tx_data)
    if data_hex.startswith("0x"):
        data_hex = data_hex[2:]
    receiver = (requirements.get("payTo") or requirements.get("receiver")
                or get_base_fee_receiver()).lower().replace("0x", "")
    selector = _keccak(text="transfer(address,uint256)")[:4].hex()
    expected_prefix = selector + receiver.rjust(64, "0")
    if not data_hex.startswith(expected_prefix):
        return False, signer, (
            f"tx.data is not transfer({receiver}, …) — got {data_hex[:74]}…"
        )
    try:
        tx_amount = int(data_hex[72:136], 16)
    except ValueError:
        return False, signer, "tx amount not parseable"
    price_src = (requirements.get("amount")
                 or requirements.get("maxAmountRequired") or "0")
    try:
        price_atomic = int(str(price_src))
    except ValueError:
        price_atomic = int(float(price_src) * 1_000_000)
    if tx_amount < price_atomic:
        return False, signer, (f"tx amount {amount_usd_repr(tx_amount)} below "
                               f"price {amount_usd_repr(price_atomic)}")
    log.info("standard x402 tx-payload verified: buyer=%s amount=%s atomic",
             signer, tx_amount)
    return True, signer, "verified_transaction_payload"


def amount_usd_repr(atomic: int) -> str:
    return f"{atomic} atomic ({atomic / 1_000_000:.6f} USDC)"


def _broadcast_client_transaction(raw_tx_hex: str):
    """Broadcast the CLIENT's signed transfer tx (buyer pays gas).
    Returns (tx_hash | None, detail). Fail-closed on revert/timeout."""
    from web3 import Web3
    w3 = Web3(Web3.HTTPProvider(
        os.getenv("BASE_RPC_URL", "https://mainnet.base.org"),
        request_kwargs={"timeout": 30}))
    if not w3.is_connected():
        return None, "client_tx_broadcast_failed: RPC unreachable"
    raw = bytes.fromhex(raw_tx_hex[2:] if raw_tx_hex.startswith("0x") else raw_tx_hex)
    try:
        tx_hash = w3.eth.send_raw_transaction(raw)
    except Exception as e:
        return None, f"client_tx_broadcast_failed: {type(e).__name__}: {redact_rpc(e)}"
    hex_tx = tx_hash.hex() if isinstance(tx_hash, (bytes, bytearray)) else str(tx_hash)
    deadline = time.time() + 24
    while time.time() < deadline:
        try:
            receipt = w3.eth.get_transaction_receipt(tx_hash)
            status = receipt.get("status")
            if status == 1:
                return hex_tx, "settled"
            return None, (f"client_tx_reverted: tx {hex_tx} status=0 — "
                          f"buyer wallet likely lacks Base ETH for gas")
        except Exception:
            pass
        time.sleep(2)
    return None, (f"client_tx_pending: tx {hex_tx} not confirmed within 24s — "
                  f"retry the same PAYMENT-SIGNATURE shortly")


def verify_standard_payment(payment_header, requirements: dict):
    """
    Verify a STANDARD x402 payment (PAYMENT-SIGNATURE / X-PAYMENT, EIP-3009).

    Verification is LOCAL and canonical (no third party involved):
      1. decode → structural pre-check (amount, receiver, asset, window)
      2. EIP-712 recovery over the Base USDC domain (USD Coin / v2) — the
         signature must recover exactly to authorization.from

    This is cryptographically complete. Settlement (the actual on-chain
    transfer) is a separate concern — see settle_standard_payment.

    Returns (ok: bool, payer: str | None, detail: str) where detail is
    ALWAYS precise enough to debug a rejection.
    """
    payload = decode_payment_payload(payment_header)
    if not isinstance(payload, dict):
        touch("x402-eip3009")
        return False, None, "payload_undecodable"

    # TIMED, because this is where the time goes and locally it costs nothing.
    # Measured in production: the caller logged `challenge_core 0.000s` and then
    # NOTHING — so the hang is inside this function, whose four steps were all
    # 0.000s when run locally. Production differs from this process somehow, and
    # guessing which step is the difference is what these lines remove.
    _vt = time.monotonic()

    def _vstep(label):
        log.warning("x402 verify step %-28s %7.3fs",
                    label, time.monotonic() - _vt)

    # Shape detection: newest v2 'exact' scheme carries a signed TRANSACTION
    # ({payload: {transaction, from}}) instead of EIP-3009 authorization.
    inner_pl = payload.get("payload") or {}
    if isinstance(inner_pl, dict) and "transaction" in inner_pl:
        ok, payer, detail = _local_verify_transaction_payload(payload, requirements)
        touch("x402-eip3009")
        _vstep("transaction-payload")
        return ok, payer, detail

    problems = precheck_payment_payload(payload, requirements)
    _vstep("precheck_payment_payload")
    if problems:
        touch("x402-eip3009")
        detail = "; ".join(problems)
        log.warning("standard x402 precheck failed: %s", detail)
        return False, None, detail

    recovered, err = _local_recover_signer(payload, requirements)
    _vstep("_local_recover_signer")
    declared_from = (
        (payload.get("payload") or {}).get("authorization") or {}
    ).get("from", "")
    if recovered is None:
        touch("x402-eip3009")
        log.warning("standard x402 local recovery failed: %s", err)
        return False, declared_from or None, (
            f"local_eip712_recovery_failed: {redact_rpc(err)}")
    if str(recovered).lower() != str(declared_from).lower():
        touch("x402-eip3009")
        detail = (
            f"signature recovers to {recovered} but authorization.from is "
            f"{declared_from}"
        )
        log.warning("standard x402 signature mismatch: %s", detail)
        return False, recovered, detail

    touch("x402-eip3009")
    log.info("standard x402 locally verified: payer=%s (canonical EIP-712, "
             "no facilitator needed for verification)", recovered)
    return True, recovered, "verified_locally"


def extract_authorization_nonce(payment_header) -> str:
    """The EIP-3009 authorization nonce — the idempotency key (F1/F6).

    The statistician's correction after audit #4: key idempotency on the
    NONCE, never on payer+amount. Our prices are fixed, so two different
    signals at the same price would collide under a payer+amount key and we
    could adopt the WRONG transaction; one signed authorization carries one
    nonce, and every settler of it (our self-broadcast, the Coinbase CDP
    facilitator, PayAI) burns that same nonce and emits `AuthorizationUsed`
    for it — which is what makes recovery channel-agnostic.

    Returns '' for transaction-shape payloads (no EIP-3009 authorization) and
    for anything undecodable: the caller then settles normally, i.e. this is
    strictly an optimisation that can never reject a payment.
    """
    try:
        payload = decode_payment_payload(payment_header)
        if not isinstance(payload, dict):
            return ""
        inner = payload.get("payload") or {}
        auth = inner.get("authorization") or {}
        nonce = str(auth.get("nonce") or "").strip().lower()
        if not nonce:
            return ""
        if not nonce.startswith("0x"):
            nonce = "0x" + nonce
        int(nonce, 16)                 # must be a hex word, not a typo
        return nonce
    except Exception:
        return ""


def _extension_receipt_from_headers(headers) -> str | None:
    """EXTENSION-RESPONSES header from a facilitator settle response (if any)."""
    if not headers:
        return None
    for key, value in headers.items():
        if str(key).lower() == "extension-responses":
            return value
    return None


def _tx_hash_or_none(value) -> str | None:
    """`value` as a 32-byte hex transaction hash, or None.

    ONE shape check for every place that adopts a hash a facilitator named. A
    private key and a transaction hash look identical, so this deliberately
    checks the SHAPE only — what the hash is WORTH is decided on chain, by the
    caller, which verifies a USDC Transfer to our receiver for at least the
    price before delivering.
    """
    tx = str(value or "").strip()
    if not tx.startswith("0x") or len(tx) != 66:
        return None
    try:
        int(tx[2:], 16)
    except ValueError:
        return None
    return tx


#: x402 v2 spec §9: "the settlement transaction was broadcast but its
#: confirmation could not be established". NON-TERMINAL — the transaction may
#: still confirm — and a response carrying it MUST include the broadcast hash.
SETTLEMENT_PENDING_CODE = "settlement_pending"


def _adopt_settlement_pending(resp) -> str | None:
    """The tx hash from a NON-TERMINAL `settlement_pending` settle response.

    Spec §9: a facilitator that broadcast the transaction but could not confirm
    it (an RPC error or a timeout while waiting for the receipt) MAY answer with
    `errorReason: "settlement_pending"`, which is explicitly NOT a terminal
    failure — the transaction may still land, and the response MUST carry the
    broadcast hash and the network so the caller can reconcile on chain.

    Before this, `success: false` was read as "the payment failed", so a
    settlement that HAD been broadcast was refused and the paying customer lost
    their call. The rate is not theoretical: on a production facilitator Lena
    Hierzi measured 19 settle 500s in ~11.7k settles, and 9 of them had actually
    settled. This is the same defect class as `_adopt_already_settled`, now with
    a name the spec gives us.

    Matching is on the CODE, never the message text — spec §9 requires that, and
    a facilitator may reword `errorMessage` in any release.
    """
    if not isinstance(resp, dict):
        return None
    if resp.get("success") is True:
        return None  # the regular success path handles it
    if str(resp.get("errorReason") or "").strip() != SETTLEMENT_PENDING_CODE:
        return None
    return _tx_hash_or_none(resp.get("transaction"))


def _adopt_already_settled(resp) -> str | None:
    """
    Bonus fix (2026-10-07): a CDP 400 body can carry the transaction field
    for an authorization that is ALREADY settled on-chain
    ("authorization nonce already submitted; transaction already on-chain" —
    observed with tx 0x64cf7a79…). That is a SUCCESS the response status
    failed to express — adopt the tx instead of failing a settlement that has,
    in fact, happened.

    Safety subset of the agreed rule: the body must also confirm with the
    word "already" (errorMessage/errorReason/invalidReason/error). A failure
    body without it keeps the old behaviour (never adopt an unrelated tx).

    THE BODY IS STILL JUST A CLAIM. The facilitator names a hash; nothing here
    proves that hash moved the buyer's USDC to us. Two things bound the damage:
    the value must at least LOOK like a transaction hash, and the caller
    (`main.py`) reads that receipt and verifies a USDC Transfer to our receiver
    for at least the price before delivering. An unrelated or invented hash
    therefore fails there rather than unlocking a free call.
    """
    if not isinstance(resp, dict):
        return None
    if resp.get("success") is True:
        return None  # the regular success path handles it
    # Must be a 32-byte hex hash. Without this, any string in the body — a URL,
    # a label, a number — was adopted and passed on as a "transaction".
    tx = _tx_hash_or_none(resp.get("transaction"))
    if tx is None:
        return None
    msg = " ".join(str(resp.get(k, "")) for k in
                   ("errorMessage", "errorReason", "invalidReason", "error")).lower()
    if "already" not in msg:
        return None
    return tx


# ── Arc: settlement through an open facilitator, added 29.12.2026 ───────────
#
# WHY THE SETTLE SIDE IS SHORT AND THE BASE SIDE IS LONG. On Base this project is
# its own facilitator: it broadcasts the buyer's EIP-3009 authorization itself and
# pays the gas (~$0.001), with CDP and PayAI behind it as fallbacks. On Arc there
# is nothing to broadcast — **the buyer needs no native gas at all, and the
# facilitator fronts it**, so the whole rail is one POST. Measured on the live
# facilitator on 29.12.2026: `/pricing` → `freeCreditsPerWallet 1000,
# creditUsd 0.001, gasMultiplier 1.3`, and `/credits?payTo=<our receiver>` →
# `freeCreditsLeft 1000`. So the first thousand Arc settlements cost this project
# nothing, and after that they cost the gas actually used × 1.30 in credits.
#
# WHAT IT WILL NOT DO, AND EACH REFUSAL IS ITS OWN SENTENCE:
#   * It does not adopt a transaction it cannot see. `invalid_transaction_state`
#     means a duplicate is in flight — a real answer for a retry, and NOT a
#     settlement, so it refuses with that reason rather than inventing a hash.
#   * It does not accept a transaction-shape payload. Arc's facilitator documents
#     the EIP-3009 authorization flow; a `payload.transaction` signed for Arc is a
#     shape this rail cannot settle, and the honest answer is to say so.
#   * It does not touch `base-usdc-receiver`. **Recording Base receiver activity
#     for an Arc settlement would be a false record about which chain money
#     arrived on**, and the whole point of the delivery ledger is that its rows
#     can be checked.
ARC_NETWORK = config.ARC_NETWORK
ARC_FACILITATOR_URL = config.ARC_FACILITATOR_URL


def arc_rail_requested(requirements: dict) -> bool:
    """Does THIS payment's requirement name the Arc network?

    The switch is the requirement, never a global flag: a payload is settled on the
    rail it was challenged for, so a Base buyer is untouched by Arc existing.
    """
    return str((requirements or {}).get("network") or "").strip() == ARC_NETWORK


def arc_requirements(requirements: dict) -> dict:
    """The requirement as Arclight documents it — the seven fields, nothing else.

    *This is `_requirements_for`'s lesson applied before the defect rather than
    after it:* two of our helper keys once stopped a facilitator indexing every
    settlement, silently, while the settlements themselves succeeded. The fix at
    the time was to strip per facilitator; for a facilitator whose published
    example is exactly seven keys, the safe direction is to send exactly those
    seven and let an unknown field be a refusal rather than a silent omission.
    """
    keep = ("scheme", "network", "asset", "amount", "payTo",
            "maxTimeoutSeconds", "extra")
    return {k: requirements[k] for k in keep if k in requirements}


def settle_arc_payment(payload: dict, requirements: dict):
    """Settle an Arc payment via the open facilitator. Returns (tx, detail, receipt).

    FAIL-CLOSED AND SPECIFIC: a transaction hash is returned only when the
    facilitator answers 200 with `success: true` AND a `transaction`. Everything
    else returns None with a detail precise enough to name the cause, because a
    settle path that reports optimism is a service that gives data away.
    """
    body = {
        "x402Version": 2,
        "paymentPayload": payload,
        "paymentRequirements": arc_requirements(requirements or {}),
    }
    status, resp, _raw, resp_headers = _facilitator_post(
        ARC_FACILITATOR_URL, "settle", body)
    if not isinstance(resp, dict):
        return None, "arc_settle_unreadable(status=%s)" % status, None
    if status == 200 and resp.get("success") is True:
        tx = _tx_hash_or_none(resp.get("transaction"))
        if tx:
            touch("x402-eip3009")      # the rail, not the chain
            return tx, "settled_arc", _extension_receipt_from_headers(resp_headers)
        return None, "arc_settle_success_without_transaction", None
    reason = (resp.get("errorReason") or resp.get("errorMessage")
              or resp.get("error") or "status=%s" % status)
    return None, "arc:%s" % str(reason)[:160], None


def settle_standard_payment(payment_header, requirements: dict):
    """
    Settle a locally-verified standard x402 payment ON-CHAIN.

    Chain (first that settles wins):
      1. self-broadcast — our wallet pays gas (~$0.001/settlement); funds
         flow buyer → receiver exactly as the buyer signed. No third party.
      2. Coinbase CDP facilitator — when CDP_API_KEY_ID/SECRET are set.
      3. PayAI public facilitator — fallback (v1-era; noisy on some v2
         payloads, so it goes last).

    Returns (tx_hash | None, detail, extension_receipt | None) — the receipt
    is the facilitator's EXTENSION-RESPONSES header value (if any).

    EVERY PHASE IS TIMED, and that is not decoration. Measured 08.11.2026: a
    request carrying a VALID payment signature never reached the access log at
    all, while the same request with an invalid one answered 401 in 0.4s. An
    absent access-log line means a request that never COMPLETED — and gunicorn
    is configured with `--timeout 120`, so a settlement that overruns 120s gets
    its worker killed. That is the whole service going down for every caller in
    flight, and it is what the repeated "Background threads started" lines in
    the log were: workers respawning after being killed.

    So each phase now reports what it cost, at WARNING, whether it succeeded or
    failed. The next paid call names the slow phase instead of leaving a 90s
    silence, and `_SETTLE_DEADLINE_SECONDS` stops the total from ever reaching
    gunicorn's limit.
    """
    _t_start = time.monotonic()

    def _phase(label, started, ok, detail=""):
        cost = time.monotonic() - started
        log.warning("x402 settle phase %-22s %6.2fs  %s%s",
                    label, cost, "ok" if ok else "FAILED",
                    (" — %s" % str(detail)[:100]) if detail else "")

    payload = decode_payment_payload(payment_header)
    # ENSURED BEFORE THE CHAIN, so that EVERY facilitator in it can read the
    # payload — not just the lenient one. See `_with_accepted`: without this the
    # chain was a fallback only for clients that spell `accepted` the spec way,
    # and Coinbase has a four-hour maintenance window on 14 November.
    payload = _with_accepted(payload, requirements)
    payment_requirements = _merged_requirements(payload, requirements)

    # ── ARC FIRST, AND BEFORE ANY BASE MACHINERY RUNS ────────────────────────
    #
    # Placed ABOVE the transaction-shape branch and above the self-broadcast on
    # purpose: everything below this point is Base-specific — broadcasting the
    # buyer's signature from OUR gas wallet, searching Base logs by nonce,
    # falling back to CDP. An Arc authorization that fell into any of it would
    # either be broadcast to the wrong chain or reported as a failure of ours.
    # *The rail is chosen by the requirement, so a Base payment never reaches
    # this branch and cannot be changed by it.*
    if arc_rail_requested(requirements):
        _t = time.monotonic()
        inner_shape = (payload or {}).get("payload") or {}
        if isinstance(inner_shape, dict) and "transaction" in inner_shape:
            _phase("arc-transaction-shape", _t, False, "Arc settles EIP-3009 only")
            return None, "arc_transaction_shape_unsupported", None
        tx_hash, detail, receipt = settle_arc_payment(payload or {}, payment_requirements)
        _phase("arc-facilitator-settle", _t, bool(tx_hash), detail)
        return tx_hash, detail, receipt

    # Shape detection: transaction-shape → broadcast the CLIENT's signed tx
    inner_pl = (payload or {}).get("payload") or {}
    if isinstance(inner_pl, dict) and "transaction" in inner_pl:
        _t = time.monotonic()
        tx_hash, detail = _broadcast_client_transaction(inner_pl["transaction"])
        _phase("broadcast-client-tx", _t, bool(tx_hash), detail)
        if tx_hash:
            touch("base-usdc-receiver")
            touch("x402-eip3009")
            return tx_hash, detail, None
        last_detail = detail
        # CDP fallback: pass the v2 transaction payload through untouched.
        _t = time.monotonic()
        token, cdp_detail = _cdp_jwt("api.cdp.coinbase.com",
                                     "/platform/v2/x402/settle")
        _phase("cdp-jwt", _t, bool(token), cdp_detail)
        if token:
            body = {"x402Version": 2,
                    "paymentPayload": payload,
                    "paymentRequirements": _requirements_for(
                        "cdp", payment_requirements)}
            _t = time.monotonic()
            status, resp, _raw, resp_headers = _facilitator_post(
                "https://api.cdp.coinbase.com/platform/v2/x402", "settle",
                body, token=token)
            _phase("cdp-settle", _t, status == 200,
                   (resp or {}).get("errorReason", "status=%s" % status))
            if isinstance(resp, dict) and resp.get("success") is True \
                    and resp.get("transaction"):
                touch("base-usdc-receiver")
                touch("x402-eip3009")
                return resp["transaction"], "settled", \
                    _extension_receipt_from_headers(resp_headers)
            adopted = _adopt_already_settled(resp)   # (г) already on-chain
            if adopted:
                log.warning("cdp reported already-settled tx %s — adopting "
                            "instead of failing (tx-shape path)", adopted)
                return adopted, "settled_already_onchain", \
                    _extension_receipt_from_headers(resp_headers)
            pending = _adopt_settlement_pending(resp)   # §9: broadcast, unconfirmed
            if pending:
                log.warning("cdp reported settlement_pending tx %s — adopting "
                            "and reconciling on chain (tx-shape path)", pending)
                return pending, "settled_pending_reconcile", \
                    _extension_receipt_from_headers(resp_headers)
            reason = (resp or {}).get("errorReason", f"cdp_settle(status={status})")
            last_detail = f"cdp:{reason}"
        log.warning("x402 settle TOTAL %.2fs (tx-shape path, failed)",
                    time.monotonic() - _t_start)
        return None, last_detail, None

    # 1) Self-broadcast: we are the facilitator.
    _t = time.monotonic()
    tx_hash, detail = _self_broadcast_settlement(payload or {})
    _phase("self-broadcast", _t, bool(tx_hash), detail)
    if tx_hash:
        touch("base-usdc-receiver")
        touch("x402-eip3009")
        return tx_hash, detail, None
    last_detail = detail

    # 2) + 3) Facilitator chain.
    for name, base_url in _facilitator_chain():
        _t = time.monotonic()
        token = None
        if name == "cdp":
            token, cdp_detail = _cdp_jwt("api.cdp.coinbase.com",
                                         "/platform/v2/x402/settle")
            _phase("cdp-jwt", _t, bool(token), cdp_detail)
            if not token:
                last_detail = f"cdp: {cdp_detail}"
                continue
        body = {"x402Version": 2,
                "paymentPayload": payload,
                "paymentRequirements": _requirements_for(
                    name, payment_requirements)}
        if name != "cdp":
            # legacy facilitators (PayAI) also accept the raw header field
            body["paymentHeader"] = (payment_header
                                     if isinstance(payment_header, str) else None)
        _log_outbound_shape(name, body)
        _t = time.monotonic()
        status, resp, _raw, resp_headers = _facilitator_post(base_url, "settle",
                                                             body, token=token)
        if not isinstance(resp, dict):
            _phase("%s-settle" % name, _t, False, "unreachable status=%s" % status)
            last_detail = f"{name}_unreachable(status={status})"
            continue
        if resp.get("success") is True and resp.get("transaction"):
            _phase("%s-settle" % name, _t, True)
            touch("base-usdc-receiver")
            log.info("standard x402 settled via %s: tx=%s",
                     name, resp["transaction"])
            log.warning("x402 settle TOTAL %.2fs (settled via %s)",
                        time.monotonic() - _t_start, name)
            return resp["transaction"], "settled", \
                _extension_receipt_from_headers(resp_headers)
        _phase("%s-settle" % name, _t, False,
               resp.get("errorReason") or resp.get("invalidReason"))
        # Spec §9: NON-TERMINAL, and any facilitator may answer it — not only
        # CDP. The hash it carries is what lets us reconcile on chain instead of
        # refusing a payment that has already been broadcast.
        pending = _adopt_settlement_pending(resp)
        if pending:
            log.warning("standard x402 settle: %s reported settlement_pending "
                        "tx %s — adopting and reconciling on chain",
                        name, pending)
            return pending, "settled_pending_reconcile", \
                _extension_receipt_from_headers(resp_headers)
        if name == "cdp":
            adopted = _adopt_already_settled(resp)   # (г) already on-chain
            if adopted:
                log.warning("standard x402 settle: %s reported already-settled "
                            "tx %s (%s) — adopting instead of failing",
                            name, adopted, resp.get("errorReason"))
                return adopted, "settled_already_onchain", \
                    _extension_receipt_from_headers(resp_headers)
        reason = resp.get("errorReason",
                          resp.get("invalidReason", "settle_failed"))
        last_detail = f"{name}:{reason}"
        log.warning("standard x402 settle failed via %s: %s",
                    name, last_detail)
    log.warning("x402 settle TOTAL %.2fs (no facilitator settled) — %s",
                time.monotonic() - _t_start, last_detail)
    return None, last_detail, None


# ── L402 (Lightning) outbound bridge ────────────────────────────────────────
def l402_parse_challenge(www_authenticate: str):
    """
    Parse an L402 challenge: 'L402 macaroon=<b64>, invoice=<bolt11>'.
    Returns {'macaroon': …, 'invoice': …} or None. Parsing is always
    available; SETTLEMENT additionally requires a Lightning node
    (L402_LND_ADDRESS / L402_LND_MACAROON env vars) — see l402_ready().
    """
    if not www_authenticate or "L402" not in www_authenticate:
        return None
    out = {}
    # Strip the scheme prefix ("L402 macaroon=..." / "L402 macaroon=...")
    for part in www_authenticate.replace("L402", "", 1).split(","):
        if "=" in part:
            k, _, v = part.partition("=")
            out[k.strip().lower()] = v.strip().strip('"')
    if "macaroon" in out and "invoice" in out:
        return {"macaroon": out["macaroon"], "invoice": out["invoice"]}
    return None


def l402_ready() -> bool:
    """Lightning settlement is available only with node credentials set."""
    return bool(os.getenv("L402_LND_ADDRESS")) and bool(os.getenv("L402_LND_MACAROON"))


# ── Registry status (consumed by /api/connectors + dashboard) ───────────────
#: The public registry is free and unauthenticated, so this must not sign a
#: fresh ES256 JWT on every request: that is CPU spent on behalf of an anonymous
#: caller, and the failure text (env var names, DER byte lengths) is diagnostic
#: detail a stranger has no use for. Cache the built string briefly, and show
#: the failure REASON only to an authenticated operator.
_EIP3009_DETAIL_CACHE: dict = {}
_EIP3009_DETAIL_TTL_SECONDS = 60

#: Cache for the gas-wallet balance probe. Only an authenticated operator view
#: pays for it, and never more than once per TTL.
_GAS_WALLET_CACHE: dict = {}
_GAS_WALLET_EMPTY_TTL = 60
_GAS_WALLET_FUNDED_TTL = 600


def _gas_balance_wei(address: str) -> int:
    """Base ETH balance of `address` in wei. Raises on failure.

    Its own function so the tests can replace the RPC without a network, which
    is the only way the `empty` branch can be covered at all.
    """
    rpc = os.getenv("BASE_RPC_URL", "https://mainnet.base.org")
    body = json.dumps({
        "jsonrpc": "2.0", "id": 1, "method": "eth_getBalance",
        "params": [address, "latest"],
    }).encode()
    req = urllib.request.Request(
        rpc, data=body,
        headers={"User-Agent": "kristo-gas-probe",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=8) as resp:
        result = json.load(resp).get("result")
    return int(result, 16) if result else 0


def _gas_wallet_status(probe: bool = False) -> str:
    """What is actually KNOWN about the self-broadcast gas wallet.

    `absent`  — no key configured, so self-broadcast cannot sign at all.
    `key-set` — a key exists; we are NOT claiming it holds gas. This is all the
                free public line says, because the alternative costs an RPC call
                per anonymous request.
    `funded`  — probed: the wallet holds Base ETH.
    `empty`   — probed: it holds NONE, so self-broadcast cannot pay gas.
    `unknown` — the probe failed; say so rather than guess.

    WHY THIS EXISTS. The line used to print `gas=True` from
    `bool(os.getenv("WALLET_PRIVATE_KEY"))`, which says only that a KEY EXISTS.
    On 13.11 the production key derived to 0x9c1eb97e…750dd holding
    0.00000000 ETH, so /api/connectors advertised a self-broadcast fallback that
    could not run — while CDP was about to be degraded for eight hours. The only
    reader who cares about that line is an operator during exactly such a window,
    and `gas=True` told them the opposite of the truth.
    """
    key = (os.getenv("WALLET_PRIVATE_KEY") or "").strip()
    if not key:
        return "absent"
    if not probe:
        return "key-set"
    now = time.time()
    hit = _GAS_WALLET_CACHE.get("v")
    if hit:
        age, status = hit
        ttl = (_GAS_WALLET_FUNDED_TTL if status == "funded"
               else _GAS_WALLET_EMPTY_TTL)
        if now - age < ttl:
            return status
    status = "unknown"
    try:
        from eth_account import Account
        acct = Account.from_key(key if key.startswith("0x") else "0x" + key)
        status = "funded" if _gas_balance_wei(acct.address) > 0 else "empty"
    except Exception as exc:  # noqa: BLE001 - the label IS the fallback
        log.info("gas wallet probe failed: %s", type(exc).__name__)
        status = "unknown"
    _GAS_WALLET_CACHE["v"] = (now, status)
    return status


def _eip3009_detail(reveal_detail: bool = False) -> str:
    """
    Live health of the standard rail: checks the CDP JWT build for real
    (not just env presence) so a bad PEM shows up HERE instead of failing
    a canary with a misleading reason.

    THE ORDER IS READ FROM THE CHAIN, NOT TYPED (09.11). This string used to
    hardcode `... → CDP ({cdp}) → payai`, which was only true while the
    dual-rail pair was configured. With `X402_FACILITATOR_URL` set, or with the
    FACILITATOR_CDP_* pair removed — the exact configuration used to prove the
    PayAI leg on the live rail — the public registry would still have claimed
    CDP goes first. A public claim about our own failover has to come from the
    code that does the failing over.

    `reveal_detail` is the operator signal, the same one that governs the
    wallet address: the reason a JWT failed is troubleshooting, not status.
    """
    _now = time.time()
    gas = _gas_wallet_status(probe=reveal_detail)
    chain = _facilitator_chain()
    key_id = (os.getenv(CDP_RAIL_KEY_ID_ENV) or
              os.getenv("CDP_API_KEY_ID") or "").strip()
    # The cache key is the CONFIGURATION, not just the flag: a changed
    # facilitator chain or a newly added key must produce a fresh line, not a
    # stale one. A cache that survives a config change would publish a claim
    # about a setup we are no longer running.
    _ck = (reveal_detail, tuple(chain), key_id, gas)
    _hit = _EIP3009_DETAIL_CACHE.get(_ck)
    if _hit and _now - _hit[0] < _EIP3009_DETAIL_TTL_SECONDS:
        return _hit[1]
    # "env" is whatever X402_FACILITATOR_URL names; call it by its host so the
    # line stays readable, and never print a token or a credential.
    parts = []
    for name, url in chain:
        label = {"cdp": "CDP", "payai": "payai"}.get(name)
        if label is None:
            host = urllib.parse.urlparse(url).netloc or url
            label = "env(%s)" % host
        parts.append(label)
    detail = " → ".join(parts) or "none configured"
    if any(name == "cdp" for name, _ in chain):
        if not key_id:
            cdp = "keys missing"
        else:
            token, cdp_detail = _cdp_jwt("api.cdp.coinbase.com",
                                         "/platform/v2/x402/verify")
            if token:
                cdp = "JWT OK"
            elif reveal_detail:
                cdp = f"JWT FAIL ({cdp_detail})"
            else:
                cdp = "JWT FAIL"
        detail += " (cdp: %s)" % cdp
    # `gas=empty` is the one an operator must not miss: the chain below it looks
    # healthy while its first leg cannot run at all.
    gas_label = {
        "empty": "EMPTY — self-broadcast cannot pay",
        "key-set": "key-set, funds unprobed",
        "unknown": "unknown (probe failed)",
    }.get(gas, gas)
    result = (f"verify=local canonical; settle=self-broadcast "
              f"(gas={gas_label}) → {detail}")
    _EIP3009_DETAIL_CACHE[_ck] = (_now, result)
    return result


def registry_status(wallet_state: dict, reveal_wallet: bool = False) -> list:
    """Build the live connector list for the dashboard / API.

    `reveal_wallet` (04.11): the gas-paying wallet's ADDRESS is operational
    intelligence, not a status. On the free, unauthenticated, publicly
    advertised /api/connectors it published which wallet we relay from and
    tied it to this service. The registry itself is genuinely useful public
    evidence that we are operational, so the endpoint stays open and only the
    address is withheld - the entry still says whether a wallet is loaded,
    which is the part that answers "is this rail working".

    Passed in rather than decided here so the caller can grant it to an
    authenticated operator, exactly like the sales columns on the dashboard.
    """
    now_iso = datetime.now(timezone.utc).isoformat()
    wallet_addr = wallet_state.get("wallet_address")
    receiver = wallet_state.get("fee_receiver")
    monitor_ready = bool(receiver) and bool(wallet_state.get("fee_receiver"))

    entries = [
        {
            "id": "base-usdc-receiver",
            "name": "Base / USDC settlement",
            "protocol": "ERC-20 Transfer monitor (Base mainnet)",
            "direction": "inbound",
            "status": "active" if monitor_ready else "inactive",
            "detail": f"receiver={receiver}" if receiver else "no receiver bound",
        },
        {
            "id": "x402-challenge-v2",
            "name": "x402 v2 challenge builders",
            "protocol": "x402 v2 (CAIP-2, atomic units, bazaar schema)",
            "direction": "inbound",
            "status": "active",
            "detail": "canonical challenges on all paid routes",
        },
        {
            "id": "x402-eip3009",
            "name": "Standard x402 client rail (PAYMENT-SIGNATURE / EIP-3009)",
            "protocol": "local EIP-712 verify + self-broadcast settle (CDP/PayAI fallback)",
            "direction": "inbound",
            "status": "active" if FACILITATOR_URL else "inactive",
            "detail": _eip3009_detail(reveal_detail=reveal_wallet),
        },
        {
            "id": "x402-outbound-buyer",
            "name": "x402 outbound buyer",
            "protocol": "x402 client (packages/x402-client)",
            "direction": "outbound",
            "status": "active" if wallet_addr else "inactive",
            "detail": (f"payer wallet={wallet_addr}" if reveal_wallet
                       else "payer wallet loaded") if wallet_addr
            else "no WALLET_PRIVATE_KEY loaded",
        },
        {
            "id": "l402-lightning",
            "name": "L402 / Lightning bridge",
            "protocol": "L402 (macaroon + bolt11 invoice, preimage retry)",
            "direction": "outbound",
            "status": "active" if l402_ready() else "inactive",
            "detail": "settlement ready" if l402_ready()
            else "challenge parsing active; settlement needs L402_LND_ADDRESS + L402_LND_MACAROON",
        },
        {
            "id": "mcp-sse",
            "name": "MCP client gateway",
            "protocol": "Model Context Protocol (SSE)",
            "direction": "inbound",
            "status": "active",
            "detail": "/mcp/sse + /api/mcp/manifest live",
        },
        {
            "id": "marketplace-x402scan",
            "name": "x402scan directory",
            "protocol": "x402scan discovery spec",
            "direction": "outbound",
            "status": "active",
            "detail": "11 resources listed (2026-08-28)",
        },
        {
            "id": "marketplace-payapi",
            "name": "PayAPI Market directory",
            "protocol": "settlement-verified listings",
            "direction": "outbound",
            "status": "active",
            "detail": "resubmission in review (2026-08-29)",
        },
        {
            "id": "marketplace-nohumans",
            "name": "nohumans.directory",
            "protocol": "agent directory",
            "direction": "outbound",
            "status": "active",
            "detail": "3x VERIFIED",
        },
    ]
    for e in entries:
        e["last_activity"] = _ACTIVITY.get(e["id"], now_iso)
    return entries

