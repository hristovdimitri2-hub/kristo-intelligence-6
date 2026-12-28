# -*- coding: utf-8 -*-
"""Can a standard client pay US? Four shapes against our own 402, and the error says where each fails.

WHY THIS IS THE MOST IMPORTANT TEST OF 28.12.2026.

*Today this project could not pay a standard x402 endpoint with a hand-built envelope in four attempts.*
**And the reason it was invisible for three months is written in our own client's docstring:**

> "A lenient server -- ours included, which decodes both alphabets -- hides the defect completely, so it
> was invisible from every test we had. **A client that only sends the form its own server happens to
> accept is a client that fails on the first seller who reads the spec strictly**, and nothing in the
> exchange explains why."

**EVERY TEST IN THIS REPOSITORY PAYS US WITH A HEADER WE ACCEPT.** *Not one asks whether a header a
STRICT seller would refuse also works here.* **So the question is not whether our wall can be read -- it
can, every crawler proves that daily. It is whether a v1-shaped envelope on a v2 challenge is allowed,
and whether unpadded base64 is allowed, and if so, what that costs us.**

**THE METHOD, WHICH NEEDS NO MONEY.** *The demo wallet holds 0.0015 USDC, so nothing can settle. But
that is useful rather than limiting:* **a shape that fails validation produces a SHAPE error, and a shape
that passes produces a FUNDS or facilitator error.** *So the error message is the answer, and the wallet
balance never has to move.*

Usage:
    python scripts/can_a_standard_client_pay_us.py
"""
from __future__ import annotations

import base64
import json
import os
import secrets as py_secrets
import sys
import time
import urllib.error
import urllib.request

from eth_account import Account

sys.path.insert(0, r"C:\Users\AlienWare\Desktop\проекти\kristo-intelligence-6")
sys.stdout.reconfigure(encoding="utf-8")
os.chdir(r"C:\Users\AlienWare\Desktop\проекти\kristo-intelligence-6")

BASE = "https://kristo-intelligence-api.onrender.com"
PATH = "/api/sales"                      # the cheapest route, $0.005
HEADER = "PAYMENT-SIGNATURE"
UA = {"Accept": "application/json",
      "User-Agent": "kristo-x402-conformance/1.0 (+https://kristo-intelligence-api.onrender.com)"}


def fetch():
    req = urllib.request.Request(BASE + PATH, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            return r.status, dict(r.headers), r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read().decode("utf-8", "replace")


def send(header_value: str):
    req = urllib.request.Request(BASE + PATH, headers={**UA, HEADER: header_value})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


status, headers, body = fetch()
print("  challenge: HTTP %d" % status)
raw = headers.get("PAYMENT-REQUIRED") or headers.get("payment-required")
ch = json.loads(base64.urlsafe_b64decode(raw + "=" * (-len(raw) % 4)))
acc = ch["accepts"][0]
amount = int(acc["amount"])
print("  %s asks %d atomic ($%.4f) to %s" % (PATH, amount, amount / 1e6, acc["payTo"]))

key = open(os.path.join("secrets", "demo_private_key.txt")).read().strip()
payer = Account.from_key(key).address
domain = {"name": acc["extra"]["name"], "version": acc["extra"]["version"],
          "chainId": int(acc["network"].split(":")[-1]), "verifyingContract": acc["asset"]}
types = {"TransferWithAuthorization": [
    {"name": "from", "type": "address"}, {"name": "to", "type": "address"},
    {"name": "value", "type": "uint256"}, {"name": "validAfter", "type": "uint256"},
    {"name": "validBefore", "type": "uint256"}, {"name": "nonce", "type": "bytes32"}]}
nonce = py_secrets.token_bytes(32)
msg = {"from": payer, "to": acc["payTo"], "value": amount, "validAfter": 0,
       "validBefore": int(time.time()) + 55, "nonce": nonce}
signed = Account.sign_typed_data(key, domain_data=domain, message_types=types, message_data=msg)
sig = signed.signature.hex()
sig = sig if sig.startswith("0x") else "0x" + sig
auth = {"from": payer, "to": acc["payTo"], "value": str(amount), "validAfter": "0",
        "validBefore": str(msg["validBefore"]), "nonce": "0x" + nonce.hex()}
print("  payer: %s  (holds 0.0015 USDC, so nothing can settle)" % payer)


def b64(obj, standard=True, pad=True):
    raw_bytes = json.dumps(obj, separators=(",", ":")).encode()
    txt = (base64.standard_b64encode(raw_bytes) if standard
           else base64.urlsafe_b64encode(raw_bytes)).decode("ascii")
    return txt if pad else txt.rstrip("=")


# THE FOUR SHAPES. The first is what actually settled against x402apis.com; the rest are what a
# lenient server might also be accepting.
SHAPES = {
    "v2, accepted, standard b64 WITH padding":
        ("the shape that settled against x402apis.com today",
         b64({"x402Version": 2, "accepted": dict(acc),
              "payload": {"signature": sig, "authorization": auth}})),

    "v2, accepted, base64url padding STRIPPED":
        ("the form our own client used to emit, which a strict facilitator refuses with "
         "400 invalid_payload",
         b64({"x402Version": 2, "accepted": dict(acc),
              "payload": {"signature": sig, "authorization": auth}}, standard=False, pad=False)),

    "v1 SHAPE: scheme+network, no accepted":
        ("the envelope this project sent first today, and the one v1 clients send -- is a v2 "
         "challenge allowed to accept it?",
         b64({"x402Version": 2, "scheme": "exact", "network": acc["network"],
              "payload": {"signature": sig, "authorization": auth}})),

    "v2, accepted MISSING entirely":
        ("the control: if this fails but the v1 shape passes, then `accepted` is not required here",
         b64({"x402Version": 2,
              "payload": {"signature": sig, "authorization": auth}})),
}

print()
for label, (why, value) in SHAPES.items():
    st, text = send(value)
    t = " ".join(text.split())[:190]
    print("  %-46s HTTP %s" % (label, st))
    print("      why : %s" % why)
    print("      said: %s" % t)
    print()
