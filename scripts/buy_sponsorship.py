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
    key = open(KEY_FILE).read().strip()
    acct = Account.from_key(key)
    now = int(time.time())
    valid_after, valid_before = now - 60, now + int(accept.get("maxTimeoutSeconds") or 60)

    typed = {
        "types": {
            "EIP712Domain": [{"name": "name", "type": "string"},
                             {"name": "version", "type": "string"},
                             {"name": "chainId", "type": "uint256"},
                             {"name": "verifyingContract", "type": "address"}],
            "TransferWithAuthorization": [
                {"name": "from", "type": "address"}, {"name": "to", "type": "address"},
                {"name": "value", "type": "uint256"}, {"name": "validAfter", "type": "uint256"},
                {"name": "validBefore", "type": "uint256"}, {"name": "nonce", "type": "bytes32"}],
        },
        "primaryType": "TransferWithAuthorization",
        "domain": {
            "name": (accept.get("extra") or {}).get("name", "USD Coin"),
            "version": (accept.get("extra") or {}).get("version", "2"),
            "chainId": int(str(accept.get("network", "eip155:8453")).split(":")[-1]),
            "verifyingContract": accept.get("asset"),
        },
        "message": {
            "from": acct.address,
            "to": accept.get("payTo"),
            "value": amount_atomic,
            "validAfter": valid_after,
            "validBefore": valid_before,
            "nonce": "0x" + py_secrets.token_hex(32),
        },
    }

    signed = Account.sign_message(encode_typed_data(full_message=typed), private_key=key)
    recovered = Account.recover_message(encode_typed_data(full_message=typed),
                                        signature=signed.signature)

    # ── 3. READ IT BEFORE IT EXISTS ─────────────────────────────────────────────
    print("  --- about to commit to ---")
    print("    from   : %s   (the wallet holding the USDC)" % typed["message"]["from"])
    print("    to     : %s" % typed["message"]["to"])
    print("    value  : %d atomic = $%.4f" % (amount_atomic, amount_atomic / 1e6))
    print("    domain : %s v%s chain %s" % (typed["domain"]["name"], typed["domain"]["version"],
                                            typed["domain"]["chainId"]))
    print("    valid  : %d .. %d  (%d s)" % (valid_after, valid_before, valid_before - valid_after))
    print("    signer recovers to the from address: %s" % (recovered.lower() == acct.address.lower()))

    if recovered.lower() != acct.address.lower():
        print("  REFUSING: the signature does not recover to the payer")
        return 1
    if typed["message"]["to"].lower() == acct.address.lower():
        print("  REFUSING: payTo is our own address, so this would be a self-payment")
        return 1

    if not args.send:
        print("  DRY RUN — nothing sent. Re-run with --send to pay.")
        return 0

    # ── 4. PAY ──────────────────────────────────────────────────────────────────
    envelope = {
        "x402Version": challenge.get("x402Version", 2),
        "scheme": accept.get("scheme", "exact"),
        "network": accept.get("network"),
        "payload": {
            "signature": signed.signature.hex(),
            "authorization": {
                "from": typed["message"]["from"], "to": typed["message"]["to"],
                "value": str(amount_atomic), "validAfter": str(valid_after),
                "validBefore": str(valid_before), "nonce": typed["message"]["nonce"],
            },
        },
    }
    header = base64.urlsafe_b64encode(json.dumps(envelope).encode()).decode().rstrip("=")
    status2, _h2, payload2 = _post(body, {"PAYMENT-SIGNATURE": header})
    print("  paid request: HTTP %d" % status2)
    print("  %s" % json.dumps(payload2)[:600])
    return 0 if status2 == 200 else 1


if __name__ == "__main__":
    raise SystemExit(main())
