"""One `/api/v1/verify-seller` response, exactly as served, pinned by its SHA-256.

WHY THIS EXISTS. `Ansinger` asked for it in `x402-foundation/x402#4367` on 30.12.2026: *"If you still have
one of those responses exactly as served, could you publish it with its SHA-256? I'd run the committed
comparator on it and post the result here, whatever it is"* — and he named the two limits he would print
beside it himself: **the response is older than his frozen rule, so a fail could also mean the rule changed
since; and it is one response from a seller buying from itself, not a rate.**

This pays the route for real with the buyer wallet and writes the RAW BYTES to
`docs/FIELD_SAMPLE_VERIFY_SELLER.json`, then a companion document carrying the request line, the time, the
status, the payment's transaction hash and the SHA-256 of exactly those bytes. **The bytes are pinned, not
reformatted:** a comparator has to run against what a buyer received, so nothing here is pretty-printed on
the way out.
"""
from __future__ import annotations

import base64
import hashlib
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
#: A real address with real USDC history on Base, so the answer is substantive rather than empty. The
#: receiver retired on 10.11.2026 is used because it is ours, public in every 402's history, and has
#: settled traffic behind it.
SUBJECT = "0xd4cdA900839c0feD4374EE37EA0dbe8E4C6fd08f"
PATH = "/api/v1/verify-seller?receiver=%s&days=30" % SUBJECT


def get(url, timeout=180, payment=None, tries=4):
    """One GET, with transport retries. *A retry after a transport error is safe here:* the retry carries
    the SAME signature and nonce, so if the first attempt did reach the seller and settle, the replay guard
    refuses the second rather than charging twice."""
    headers = {"Accept": "application/json"}
    if payment:
        headers[HEADER] = payment            # the retry is the one that carries the signature
    last = None
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers),
                                        timeout=timeout) as r:
                return r.status, r.read(), dict(r.headers)
        except urllib.error.HTTPError as e:
            return e.code, e.read(), dict(e.headers)
        except Exception as exc:                                       # noqa: BLE001
            last = exc
            print("    transport error (%s), attempt %d/%d" % (type(exc).__name__, attempt + 1, tries))
            time.sleep(3)
    raise last


def main() -> int:
    key = KEY_FILE.read_text(encoding="utf-8").strip()
    key = key if key.startswith("0x") else "0x" + key
    payer = Account.from_key(key).address
    url = BASE + PATH
    print("BUYER : %s" % payer)
    print("ROUTE : %s" % PATH)

    status, raw, _h = get(url)
    print("[1] challenge HTTP %s (%d bytes)" % (status, len(raw)))
    if status != 402:
        print("    expected a 402, got:", raw[:300])
        return 1
    challenge = json.loads(raw.decode())
    accepted = (challenge.get("accepts") or [{}])[0]
    amount = int(accepted["amount"])
    print("    amount=%d atomic ($%.4f) payTo=%s" % (amount, amount / 1e6, accepted["payTo"]))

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
    payload = {
        "x402Version": int(challenge.get("x402Version", 2)),
        "accepted": dict(accepted),
        "payload": {"signature": signature, "authorization": {
            "from": payer, "to": accepted["payTo"], "value": str(amount),
            "validAfter": "0", "validBefore": str(message["validBefore"]),
            "nonce": "0x" + nonce.hex()}},
    }
    header = base64.b64encode(json.dumps(payload, separators=(",", ":")).encode()).decode()
    print("[2] signed, header %d chars" % len(header))

    started = time.time()
    status2, body, headers2 = get(url, timeout=240, payment=header)
    waited = time.time() - started
    print("[3] PAID HTTP %s in %.2fs, %d bytes" % (status2, waited, len(body)))
    if status2 != 200:
        print("    NOT SERVED:", body[:600])
        return 1

    receipt = headers2.get("PAYMENT-RESPONSE") or headers2.get("payment-response") or ""
    tx = ""
    if receipt:
        try:
            tx = json.loads(base64.b64decode(receipt + "=" * (-len(receipt) % 4))).get(
                "transaction", "")
        except Exception:                                             # noqa: BLE001
            tx = ""

    digest = hashlib.sha256(body).hexdigest()
    sample = ROOT / "docs" / "FIELD_SAMPLE_VERIFY_SELLER.json"
    sample.write_bytes(body)
    print("[4] wrote %s (%d bytes)" % (sample.name, len(body)))
    print("    sha256(exact bytes) = %s" % digest)
    print("    settlement tx       = %s" % (tx or "(no receipt header)"))

    stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    print("\n--- what to publish beside it ---")
    print(json.dumps({"request": "GET %s" % PATH, "read_at": stamp, "status": status2,
                      "bytes": len(body), "sha256": digest,
                      "settlement_tx": tx or None}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
