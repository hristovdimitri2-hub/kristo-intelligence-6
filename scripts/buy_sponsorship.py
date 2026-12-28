# -*- coding: utf-8 -*-
"""Buy a sponsored slot on x402apis.com — the first thing this project ever BUYS over its own rail.

WHY THIS IS NOT JUST $0.05 OF ADVERTISING.

*Every payment this service has ever made has been to itself, from `demo_private_key.txt`, to exercise
the paywall and trigger Bazaar indexing.* **That is in the ledger as the `own_key` class, and it is
9 of the 25 wallets that have ever touched the rail.** *Buying something from somebody else, with money
that arrived as revenue, is a different act:* **it makes this address a payer rather than only a payee,
and it is the half of the rail the project has never been on.**

AND IT PROVES THE RAIL BOTH WAYS WITH OUR OWN MONEY RATHER THAN A STRANGER'S. *The complaints this
month -- from Matthew Brace on repeat purchases and from Dexter Mos on what a buyer sees -- are all
about the half we have never experienced.*

WHAT IT BUYS: **`$0.05` for one hour, and by the intro deal the slot then STAYS until another sponsor
books one.** *That is why `grid402.online` and `pennycaptcha` are both "held over" -- they paid once.*
**So this is not an hourly rate; it is one payment for a front-page slot while it is uncontested.**

SAFETY. *The payer is `receiver_key.txt` because that is the wallet with USDC in it* -- the demo wallet
holds 0.0015. **The script never prints or logs the key, never writes it anywhere, and refuses to send
unless `--send` is passed.** *The dry run signs, recovers, and prints every field it is about to commit
to, so the transaction can be read before it exists.*

Usage:
    python scripts/buy_sponsorship.py --endpoint 9069 --hours 1            # dry run
    python scripts/buy_sponsorship.py --endpoint 9069 --hours 1 --send     # real
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import secrets as py_secrets
import sys
import time
import urllib.error
import urllib.request

from eth_account import Account
from eth_account.messages import encode_typed_data

SPONSOR_URL = "https://x402apis.com/api/sponsor"
KEY_FILE = os.path.join("secrets", "receiver_key.txt")


def _post(body: dict, extra_headers: dict | None = None) -> tuple[int, dict, dict]:
    """POST and return (status, headers, parsed-body-or-empty). 402 lands here as a normal result.

    **`User-Agent` IS SET, AND IT SAYS WHAT WE ARE.** *The first attempt came back `403` from
    Cloudflare's error 1010 -- "the site owner has blocked access based on your browser's signature" --
    which is a block on `urllib`'s default string rather than on this request.* **So the fix is not to
    impersonate a browser: it is to name the client honestly**, because a payment arriving from an
    unidentified script is exactly the thing a directory is right to refuse. *A buyer that will not say
    who it is has no business asking for a slot.*
    """
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        # Honest, specific, and contactable. Not a browser string: we are an x402 client.
        "User-Agent": "kristo-x402-buyer/1.0 (+https://kristo-intelligence-api.onrender.com)",
    }
    headers.update(extra_headers or {})
    req = urllib.request.Request(SPONSOR_URL, data=json.dumps(body).encode(),
                                headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            return resp.status, dict(resp.headers), json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as exc:              # 402 is expected on the first attempt
        raw = exc.read()
        try:
            return exc.code, dict(exc.headers), json.loads(raw or b"{}")
        except ValueError:
            return exc.code, dict(exc.headers), {"raw": raw[:400].decode("utf-8", "replace")}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--endpoint", type=int, required=True)
    ap.add_argument("--hours", type=int, default=1)
    ap.add_argument("--send", action="store_true", help="actually transmit the payment")
    args = ap.parse_args()

    body = {"endpoint": args.endpoint, "hours": args.hours}

    # ── 1. THE CHALLENGE ────────────────────────────────────────────────────────
    status, headers, payload = _post(body)
    print("  first request: HTTP %d" % status)
    if status != 402:
        # A 409 means every slot is booked, and it says when one frees up.
        print("  NOT a 402, so nothing to sign: %s" % json.dumps(payload)[:400])
        return 0 if status == 200 else 1

    required = headers.get("PAYMENT-REQUIRED") or headers.get("payment-required")
    if not required:
        print("  no PAYMENT-REQUIRED header")
        return 1
    challenge = json.loads(base64.urlsafe_b64decode(required + "=" * (-len(required) % 4)))
    accept = (challenge.get("accepts") or [{}])[0]

    amount_atomic = int(accept.get("amount") or 0)
    print("  accepts[0]: scheme=%s network=%s asset=%s"
          % (accept.get("scheme"), accept.get("network"), (accept.get("asset") or "")[:12] + "…"))
    print("  asks for  : %.6f USDC to %s" % (amount_atomic / 1e6, accept.get("payTo")))
    print("  token     : %s" % accept.get("extra"))

    # ── 2. SIGN WITH THE WALLET THAT HOLDS THE USDC ─────────────────────────────
    #
    # ── AND THE SHAPE IS COPIED FROM OUR OWN WORKING CLIENT, NOT INVENTED ───────
    #
    # *`scripts/_buyer_pay.py` pays our own service and it SETTLES.* **This script first used a
    # different shape and CDP refused it with `Error at "/paymentPayload/pay…"`** -- *the complaint
    # names the `payload` field itself, so the signature was not the problem.* **What the working
    # client does differently:**
    #
    #     validAfter   0            (not now-60)
    #     validBefore  now + 55     (not now + maxTimeoutSeconds)
    #     types        no EIP712Domain block, signed through sign_typed_data
    #     accepted     dict(acc)    -- and this one this script had to learn the hard way
    #     encoding     base64.b64encode WITH padding
    #
    # **The lesson is not the five differences. It is that this project has a working payer, wrote it
    # on 04.12 to buy from a real seller, recorded what it learned in the client's docstring -- and
    # this script then re-derived the envelope from the library's schema and got four of five fields
    # subtly different.** *A working example is worth more than a correct schema, and we had both.*
    key = open(KEY_FILE).read().strip()
    if not key.startswith("0x"):
        key = "0x" + key
    acct = Account.from_key(key)
    domain = {"name": (accept.get("extra") or {}).get("name", "USD Coin"),
              "version": (accept.get("extra") or {}).get("version", "2"),
              "chainId": int(str(accept.get("network", "eip155:8453")).split(":")[-1]),
              "verifyingContract": accept.get("asset")}
    types = {"TransferWithAuthorization": [
        {"name": "from", "type": "address"}, {"name": "to", "type": "address"},
        {"name": "value", "type": "uint256"}, {"name": "validAfter", "type": "uint256"},
        {"name": "validBefore", "type": "uint256"}, {"name": "nonce", "type": "bytes32"}]}
    nonce_bytes = py_secrets.token_bytes(32)
    msg = {"from": acct.address, "to": accept.get("payTo"), "value": amount_atomic,
           "validAfter": 0, "validBefore": int(time.time()) + 55, "nonce": nonce_bytes}
    signed = Account.sign_typed_data(key, domain_data=domain, message_types=types, message_data=msg)
    sig = signed.signature.hex()
    sig = sig if sig.startswith("0x") else "0x" + sig
    authorization = {"from": acct.address, "to": accept.get("payTo"),
                     "value": str(amount_atomic), "validAfter": "0",
                     "validBefore": str(msg["validBefore"]), "nonce": "0x" + nonce_bytes.hex()}

    # ── 3. READ IT BEFORE IT EXISTS ─────────────────────────────────────────────
    print("  --- about to commit to ---")
    print("    from   : %s   (the wallet holding the USDC)" % authorization["from"])
    print("    to     : %s" % authorization["to"])
    print("    value  : %d atomic = $%.4f" % (amount_atomic, amount_atomic / 1e6))
    print("    domain : %s v%s chain %s" % (domain["name"], domain["version"], domain["chainId"]))
    print("    valid  : 0 .. %s" % authorization["validBefore"])

    if authorization["to"].lower() == acct.address.lower():
        print("  REFUSING: payTo is our own address, so this would be a self-payment")
        return 1

    if not args.send:
        print("  DRY RUN — nothing sent. Re-run with --send to pay.")
        return 0

    # ── 4. PAY ──────────────────────────────────────────────────────────────────
    #
    # ── THE ENVELOPE, AND IT TOOK A REFUSAL TO LEARN IT ─────────────────────────
    #
    # *The first attempt sent `scheme` and `network` beside `payload`, which is the **v1** shape, and
    # came back `{"error": "No matching payment requirements"}`.* **A valid signature, discarded for a
    # framing reason** -- and the message is literal rather than vague: *they compare the `accepted`
    # object against their own `accepts` entries, and we had sent none.*
    #
    # **THE V2 SHAPE IS DIFFERENT, AND THE LIBRARY IS THE AUTHORITY ON IT:**
    #
    #     PaymentPayload(x402Version, payload*, accepted*, resource, extensions)
    #     PaymentPayloadV1(x402Version, scheme, network, payload)
    #
    # *`accepted` is REQUIRED in v2 and carries the WHOLE `accepts[0]` entry back* -- scheme, network,
    # asset, amount, payTo, maxTimeoutSeconds, extra. **So a v2 payer echoes the requirement it is
    # satisfying rather than naming it in two fields.**
    #
    # **AND THE LESSON IS NOT ABOUT THEIR SERVER.** *This project has verified for months that its wall
    # can be READ -- every discovery crawler parses the challenge and the route stays listed. Nobody
    # ever tried to PAY it.* **The payer's half of a 402 was never exercised until now, and the first
    # thing it did was refuse a shape the seller's own service would have accepted.**
    envelope = {
        "x402Version": int(challenge.get("x402Version", 2)),
        # *`dict(acc)` rather than a rebuilt object:* the working client echoes the accept block
        # **exactly as the server issued it**, so a facilitator comparing the two finds them equal by
        # construction rather than by our having reproduced every field correctly.
        "accepted": dict(accept),
        "payload": {"signature": sig, "authorization": authorization},
    }
    # ── THE ENCODING, AND THE ANSWER WAS IN OUR OWN PUBLISHED CLIENT ────────────
    #
    # *`packages/x402-client-python/kristo_x402_client/__init__.py`, in `_to_base64url`'s docstring,
    # with the measurement already done:*
    #
    #     base64url, padding stripped     -> 400 {"error":"invalid_payload"}
    #     standard base64, stripped       -> 400 {"error":"invalid_payload"}
    #     standard base64, WITH padding   -> 200, settled on chain
    #
    # **"Measured 04.12.2026 by paying a real seller with our own money."**
    #
    # *So this project already paid an outside seller once, learned exactly this, wrote it into the
    # client it publishes -- and this script then hand-rolled `urlsafe_b64encode(...).rstrip("=")`
    # anyway.* **A lenient server hides the defect completely, and ours is lenient: it decodes both
    # alphabets, so every test against our own wall passes.** *Which is the sentence in that docstring
    # that matters most: "a client that only sends the form its own server happens to accept is a
    # client that fails on the first seller who reads the spec strictly, and nothing in the exchange
    # explains why."*
    header = base64.standard_b64encode(json.dumps(
        envelope, separators=(",", ":")).encode("utf-8")).decode("ascii")
    status2, _h2, payload2 = _post(body, {"PAYMENT-SIGNATURE": header})
    print("  paid request: HTTP %d" % status2)
    # THE WHOLE BODY, NOT THE FIRST 600 CHARACTERS. *The facilitator's complaint names the exact
    # field it disliked -- `Error at "/paymentPayload/pa…"` -- and a truncated message is the
    # difference between reading the answer and guessing at it.*
    print("  full response:")
    print(json.dumps(payload2, indent=2))
    if isinstance(payload2, dict) and isinstance(payload2.get("error"), str):
        print("  --- the error, unescaped ---")
        print("  " + payload2["error"])
    return 0 if status2 == 200 else 1


if __name__ == "__main__":
    raise SystemExit(main())
