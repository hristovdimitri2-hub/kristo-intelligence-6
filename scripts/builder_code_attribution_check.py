#!/usr/bin/env python3
"""Prove the attribution is really on chain, or say that it is not.

WHY THIS EXISTS. Declaring `extensions["builder-code"]` in a 402 only ASKS a
facilitator to write an ERC-8021 suffix into the settlement calldata. Nothing
in the payment's success depends on whether it does: the buyer is charged, we
deliver, and the response is a 200 either way. So a facilitator that ignored
the extension would cost us every attribution we are paying gas for, and the
only signal would be its absence — which is exactly the kind of silent failure
this project keeps finding by reading the bytes instead of the description.

WHAT IT DOES.
  1. Fetch the live 402 and check it declares `a` (the app code).
  2. DRY RUN by default: sign the EIP-3009 authorization, confirm the signed
     values match the challenge, and stop before transmitting anything.
  3. With `--send`: pay, take the transaction hash out of the PAYMENT-RESPONSE
     header, then read that transaction's INPUT from Base and decode the suffix.
  4. Report the attribution map, or say plainly that the marker was absent.

The last step is the point. It reads the chain, not the facilitator's answer.

Usage:
    python scripts/builder_code_attribution_check.py
    python scripts/builder_code_attribution_check.py --route /api/v1/signal
    python scripts/builder_code_attribution_check.py --send

Exit codes: 0 = the claim in the flag was verified, 1 = it was not, 2 = the
run could not make the claim (dry run, missing key, RPC refusal).
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import pathlib
import secrets as py_secrets
import sys
import time
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parent.parent
load_dotenv(REPO / ".env")

from services import builder_code  # noqa: E402

DEFAULT_BASE = "https://kristo-intelligence-api.onrender.com"
DEFAULT_ROUTE = "/api/v1/signal"
CHAIN_ID = 8453
PAYMENT_HEADER = "PAYMENT-SIGNATURE"
KEY_FILE = REPO / "secrets" / "gas_wallet_key.txt"


def log(msg: str) -> None:
    print(msg, file=sys.stderr)


def fetch_challenge(base: str, route: str):
    """The 402 body and the challenge the header carries, or raise."""
    req = urllib.request.Request(base + route, headers={"Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raise SystemExit(f"{route} answered {resp.status}, not the 402 we need")
    except urllib.error.HTTPError as exc:
        if exc.code != 402:
            raise SystemExit(f"{route} answered {exc.code}, not 402")
        body = json.loads(exc.read().decode())
        header = exc.headers.get("PAYMENT-REQUIRED")
    decoded = None
    if header:
        padded = header + "=" * (-len(header) % 4)
        decoded = json.loads(base64.urlsafe_b64decode(padded))
    return body, decoded


def rpc(method: str, params: list):
    """One JSON-RPC call, with the refusal-vs-absence rule this repo learned.

    A public node answers an out-of-range or unsupported request with HTTP 200
    and `{"error": …}` and no `result`. That is a refusal, and returning `None`
    for it would print a hole as a measurement.

    Two hops, because `mainnet.base.org` answers the default Python signature
    with a flat `HTTP 403` — a refusal that reads exactly like "no data".
    """
    candidates = [os.getenv("BASE_RPC_URL"), "https://base.drpc.org",
                  "https://base-rpc.publicnode.com", "https://mainnet.base.org"]
    payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method,
                          "params": params}).encode()
    last = "no endpoint configured"
    for url in [c for c in candidates if c]:
        req = urllib.request.Request(url, data=payload, headers={
            "Content-Type": "application/json",
            # Without this the public Base node refuses with 403, which is a
            # refusal and not an absence of attribution.
            "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                           "AppleWebKit/537.36 (KHTML, like Gecko) "
                           "Chrome/131.0.0.0 Safari/537.36")})
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                out = json.loads(resp.read().decode())
        except Exception as exc:  # noqa: BLE001
            last = f"{url}: {type(exc).__name__}"
            continue
        if "error" in out:
            last = f"{url}: {out['error']}"
            continue
        return out.get("result")
    raise RuntimeError(last)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base", default=os.getenv("KRISTO_API_BASE") or DEFAULT_BASE)
    ap.add_argument("--route", default=DEFAULT_ROUTE)
    ap.add_argument("--send", action="store_true",
                    help="actually pay (default is a dry run)")
    args = ap.parse_args()
    base = args.base.rstrip("/")

    body, header = fetch_challenge(base, args.route)
    acc = (body.get("accepts") or [None])[0]
    if not acc:
        log("FAIL: the 402 has no accepts[0]")
        return 1

    declared = ((body.get("extensions") or {}).get("builder-code") or {})
    declared_a = (declared.get("info") or {}).get("a")
    header_a = (((header or {}).get("extensions") or {})
                .get("builder-code") or {}).get("info", {}).get("a")
    log(f"route      {args.route}")
    log(f"price      {acc.get('amount')} atomic, payTo {acc.get('payTo')}")
    log(f"declared a {declared_a!r}  (header: {header_a!r})")
    if not declared_a:
        log("FAIL: the challenge declares no builder code — nothing will be "
            "attributed. Set X402_BUILDER_CODE on the service.")
        return 1
    if header_a != declared_a:
        log("FAIL: the body and the PAYMENT-REQUIRED header disagree about `a`")
        return 1

    if not KEY_FILE.exists():
        log(f"FAIL: {KEY_FILE} not found — refusing to generate a key")
        return 2
    key = KEY_FILE.read_text(encoding="utf-8").strip()

    from eth_account import Account  # noqa: E402

    payer = Account.from_key(key).address
    extra = acc.get("extra") or {}
    now = int(time.time())
    authorization = {
        "from": payer,
        "to": acc["payTo"],
        "value": str(int(acc["amount"])),
        "validAfter": "0",
        "validBefore": str(now + 55),
        "nonce": "0x" + py_secrets.token_bytes(32).hex(),
    }
    domain = {"name": extra.get("name"), "version": extra.get("version"),
              "chainId": CHAIN_ID, "verifyingContract": acc["asset"]}
    types = {"TransferWithAuthorization": [
        {"name": "from", "type": "address"},
        {"name": "to", "type": "address"},
        {"name": "value", "type": "uint256"},
        {"name": "validAfter", "type": "uint256"},
        {"name": "validBefore", "type": "uint256"},
        {"name": "nonce", "type": "bytes32"},
    ]}
    message = dict(authorization, value=int(authorization["value"]),
                   validAfter=0, validBefore=int(authorization["validBefore"]),
                   nonce=bytes.fromhex(authorization["nonce"][2:]))
    signed = Account.sign_typed_data(key, domain_data=domain,
                                     message_types=types, message_data=message)
    log(f"payer      {payer}")
    log("signed     the EIP-3009 authorization for exactly this challenge")

    if not args.send:
        log("DRY RUN — nothing transmitted. Re-run with --send to verify the "
            "attribution on chain.")
        return 2

    # The extension block the 402 declared rides back with the payment. The
    # facilitator reads `a` from here — it is the only channel the code has.
    #
    # ECHOED VERBATIM, and that is not laziness. `PaymentPayload` is documented
    # in the spec as a FLAT `{"a": …, "s": …}`, but the reference facilitator
    # (`builder-code/facilitator.ts`, `extractClientExtension`) reads
    # `extensions["builder-code"].info.a` — the same `info` wrapper the
    # PaymentRequired declaration uses. A flat echo is silently ignored: the
    # payment settles, the facilitator writes only its own `w`, and the app
    # code is missing. Measured on chain 29.11.2026 — see the module docstring
    # of the failing run this replaced.
    payload = {
        "x402Version": int(body.get("x402Version", 2)),
        "accepted": dict(acc),
        "payload": {"signature": signed.signature.hex()
                    if signed.signature.hex().startswith("0x")
                    else "0x" + signed.signature.hex(),
                    "authorization": authorization},
        "extensions": dict(body.get("extensions") or {}),
        "resource": body.get("resource"),
    }
    header_value = base64.urlsafe_b64encode(json.dumps(
        payload, separators=(",", ":")).encode()).decode().rstrip("=")

    tx_hash, receipt_headers = "", {}
    for attempt in range(1, 7):
        req = urllib.request.Request(
            base + args.route,
            headers={"Accept": "application/json", PAYMENT_HEADER: header_value})
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                resp.read()
                receipt_headers = dict(resp.headers)
                break
        except urllib.error.HTTPError as exc:
            receipt_headers = dict(exc.headers)
            raw = exc.read().decode("utf-8", "replace")
            if exc.code == 425 and attempt < 6:
                log(f"  attempt {attempt}: settlement in flight, retrying")
                time.sleep(5)
                continue
            log(f"FAIL: {exc.code} {raw[:300]}")
            return 1
    log(f"receipt    {json.dumps({k: v for k, v in receipt_headers.items() if 'PAYMENT' in k.upper()})[:300]}")

    for name, value in receipt_headers.items():
        if name.upper() != "PAYMENT-RESPONSE":
            continue
        padded = value + "=" * (-len(value) % 4)
        try:
            decoded = json.loads(base64.urlsafe_b64decode(padded))
        except Exception:  # noqa: BLE001
            continue
        tx_hash = decoded.get("transaction") or decoded.get("txHash") or ""
        log(f"settled    tx {tx_hash} network {decoded.get('network')}")
    if not tx_hash:
        log("FAIL: no transaction hash in PAYMENT-RESPONSE — cannot read the "
            "chain, so the attribution is unproven (not disproven)")
        return 2

    tx = rpc("eth_getTransactionByHash", [tx_hash])
    if not tx:
        log("FAIL: the node returned no transaction — this is a refusal or a "
            "lag, not an absence of attribution")
        return 2
    calldata = tx.get("input") or ""
    log(f"calldata   {len(calldata)} hex chars")

    try:
        attribution = builder_code.decode_suffix(calldata)
    except ValueError as exc:
        log(f"FAIL: the calldata carries a malformed suffix: {exc}")
        return 1

    if attribution is None:
        log("FAIL: NO ERC-8021 marker in the settlement calldata. The "
            "facilitator settled the payment and credited nobody — this is the "
            "silent failure the declaration cannot detect by itself.")
        return 1

    log(f"ATTRIBUTION {json.dumps(attribution, sort_keys=True)}")
    if attribution.get("a") == declared_a:
        log(f"VERIFIED: on-chain `a` == {declared_a} — the settlement names us.")
        return 0
    log(f"FAIL: on-chain `a` is {attribution.get('a')!r}, not {declared_a!r}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
