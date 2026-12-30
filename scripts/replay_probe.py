"""What does OUR endpoint answer when a buyer lost the reply and retries the same payment?

    python scripts/replay_probe.py [/api/stats]

WHY THIS EXISTS. On 30.12.2026 a public study of 200 x402 APIs reported that on a repeat of an
IDENTICAL signed payment — the buyer simulating a lost reply — **160 of 189 endpoints answered
`402 payment required` again**, 16 answered 200, only 7 answered `409 already handled`, and of the
160 only 28 said in the body that the payment had been used. The study's own conclusion is that
the danger is not the repeat (EIP-3009 rejects a spent authorization, so no money moves) but the
**agent reading 402 as "pay again" and signing a fresh payment**. It ends with a direct question:
*"What does your endpoint answer when the buyer lost the reply and retries with the same payment?"*

**We hold our own answer, so it is measured rather than described** — one real paid call with the
buyer wallet, then the identical header replayed, with both responses printed verbatim.

COST: the route's price, paid from the buyer wallet (ours), which the ledger classifies as a canary
and not as revenue. One call, cents. Nothing else moves: the replay is the same authorization, and a
spent EIP-3009 authorization cannot settle twice.

WHAT IT DOES NOT DO: it never signs twice. A second signature would be a second payment, which is the
mistake this probe exists to detect in sellers — and the one our own client refuses to make.
"""
from __future__ import annotations

import base64
import json
import pathlib
import secrets as py_secrets
import sys
import time
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from eth_account import Account  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
KEY_FILE = ROOT / "secrets" / "demo_private_key.txt"
BASE = "https://kristo-intelligence-api.onrender.com"
CHAIN_ID = 8453
HEADER = "PAYMENT-SIGNATURE"


def call(url, header=None, timeout=180):
    """(status, body, headers) — a 402 is a response here, not an exception."""
    req = urllib.request.Request(url, headers={"Accept": "application/json",
                                               **(header and {HEADER: header} or {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf8", "replace"), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf8", "replace"), dict(e.headers)
    except Exception as e:  # noqa: BLE001
        return None, "%s: %s" % (type(e).__name__, e), {}


def receipt_of(headers):
    for name, value in headers.items():
        if name.lower() in ("payment-response", "x-payment-response"):
            try:
                return json.loads(base64.b64decode(value + "==").decode())
            except Exception:  # noqa: BLE001
                return {"raw": value[:200]}
    return None


def main() -> int:
    path = sys.argv[1] if len(sys.argv) > 1 else "/api/stats"
    url = BASE + path
    key = KEY_FILE.read_text(encoding="utf-8").strip()
    if not key.startswith("0x"):
        key = "0x" + key
    payer = Account.from_key(key).address
    print("buyer : %s" % payer)
    print("route : %s" % path)

    status, body, _ = call(url)
    print("\n[1] unpaid          HTTP %s" % status)
    if status != 402:
        print("    expected 402; got this instead:", body[:300])
        return 1
    challenge = json.loads(body)
    accepted = (challenge.get("accepts") or [{}])[0]
    amount = int(accepted["amount"])
    print("    accepts[0]: %s  %s atomic ($%.4f)  payTo=%s  extra=%s"
          % (accepted["network"], amount, amount / 1e6, accepted["payTo"],
             accepted.get("extra")))

    domain = {"name": accepted["extra"]["name"], "version": accepted["extra"]["version"],
              "chainId": CHAIN_ID, "verifyingContract": accepted["asset"]}
    types = {"TransferWithAuthorization": [
        {"name": "from", "type": "address"}, {"name": "to", "type": "address"},
        {"name": "value", "type": "uint256"}, {"name": "validAfter", "type": "uint256"},
        {"name": "validBefore", "type": "uint256"}, {"name": "nonce", "type": "bytes32"}]}
    nonce = py_secrets.token_bytes(32)
    message = {"from": payer, "to": accepted["payTo"], "value": amount, "validAfter": 0,
               "validBefore": int(time.time()) + 55, "nonce": nonce}
    signed = Account.sign_typed_data(key, domain_data=domain, message_types=types,
                                     message_data=message)
    signature = signed.signature.hex()
    signature = signature if signature.startswith("0x") else "0x" + signature
    payload = {"x402Version": int(challenge.get("x402Version", 2)),
               "accepted": dict(accepted),
               "payload": {"signature": signature,
                           "authorization": {"from": payer, "to": accepted["payTo"],
                                             "value": str(amount), "validAfter": "0",
                                             "validBefore": str(message["validBefore"]),
                                             "nonce": "0x" + nonce.hex()}}}
    header = base64.b64encode(json.dumps(payload, separators=(",", ":")).encode()).decode()
    print("\n[2] signed once     nonce=0x%s…  (this header is used for BOTH calls below; "
          "no second signature is ever made)" % nonce.hex()[:12])

    t0 = time.time()
    paid_status, paid_body, paid_headers = call(url, header)
    print("\n[3] first call      HTTP %s in %.1fs" % (paid_status, time.time() - t0))
    receipt = receipt_of(paid_headers)
    print("    receipt header  : %s" % json.dumps(receipt)[:300] if receipt
          else "    receipt header  : (none)")
    print("    body (%d bytes) : %s" % (len(paid_body), paid_body[:200].replace("\n", " ")))

    time.sleep(2)
    t0 = time.time()
    again_status, again_body, again_headers = call(url, header)
    print("\n[4] IDENTICAL REPLAY (what the study asks about)")
    print("    HTTP %s in %.1fs" % (again_status, time.time() - t0))
    print("    PAYMENT-RESPONSE: %s" % (json.dumps(receipt_of(again_headers))[:200]
                                        if receipt_of(again_headers) else "(none)"))
    print("    body verbatim:")
    for line in again_body[:1500].splitlines():
        print("      " + line)

    print("\n[5] VERDICT against the study's checklist")
    said_used = any(word in again_body.lower()
                    for word in ("already", "used", "consum", "replay", "spent"))
    print("    status answered            : %s" % again_status)
    print("      - 402 would invite a fresh payment (the study's inferred risk)")
    print("      - 409 is what the study's checklist asks for")
    print("    body says the payment was used : %s" % said_used)
    print("    money moved again              : %s"
          % ("no" if again_status != 200 or not again_body else "POSSIBLY — inspect"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
