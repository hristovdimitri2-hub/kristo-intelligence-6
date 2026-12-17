"""THE BUYER'S PURCHASE — a real x402 payment to our own service, as a customer.

Not a demo, not a dry run. This pays with the buyer wallet, measures every wait,
and prints what came back. The point is to see the service from the outside.

Usage: python scripts/_buyer_pay.py <path> [--amount-check]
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
from eth_account import Account

ROOT = pathlib.Path(__file__).resolve().parents[1]
KEY_FILE = ROOT / "secrets" / "demo_private_key.txt"
BASE = "https://kristo-intelligence-api.onrender.com"
CHAIN_ID = 8453
HEADER = "PAYMENT-SIGNATURE"


def now() -> str:
    return time.strftime("%H:%M:%S", time.gmtime()) + "Z"


def get(url, timeout=120, tries=3):
    last = None
    for _ in range(tries):
        try:
            with urllib.request.urlopen(
                urllib.request.Request(url, headers={"Accept": "application/json"}),
                timeout=timeout,
            ) as r:
                return r.status, r.read().decode("utf8", "replace"), dict(r.headers)
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf8", "replace"), dict(e.headers)
        except Exception as e:
            last = e
            time.sleep(2)
    raise last


def main() -> None:
    path = sys.argv[1] if len(sys.argv) > 1 else "/api/stats"
    url = BASE + path
    key = KEY_FILE.read_text(encoding="utf-8").strip()
    if not key.startswith("0x"):
        key = "0x" + key
    payer = Account.from_key(key).address

    print(f"BUYER: {payer}")
    print(f"ROUTE: {path}")
    print(f"START: {now()}")

    # --- 1. the challenge, as any library would fetch it
    t0 = time.time()
    st, body, hdrs = get(url)
    t_chal = time.time() - t0
    print(f"\n[1] challenge   HTTP {st}  in {t_chal:.2f}s   ({now()})")
    if st != 402:
        print("    NOT A 402 — the buyer expected a paywall:", body[:400])
        return
    ch = json.loads(body)
    acc = (ch.get("accepts") or [{}])[0]
    amount = int(acc["amount"])
    print(f"    amount={amount} atomic  (${amount/1e6:.4f})  payTo={acc['payTo']}")
    print(f"    network={acc['network']}  asset={acc['asset']}  extra={acc.get('extra')}")
    print(f"    resource.url={((ch.get('resource') or {}) or {}).get('url')}")

    # --- 2. sign
    domain = {"name": acc["extra"]["name"], "version": acc["extra"]["version"],
              "chainId": CHAIN_ID, "verifyingContract": acc["asset"]}
    types = {"TransferWithAuthorization": [
        {"name": "from", "type": "address"}, {"name": "to", "type": "address"},
        {"name": "value", "type": "uint256"}, {"name": "validAfter", "type": "uint256"},
        {"name": "validBefore", "type": "uint256"}, {"name": "nonce", "type": "bytes32"}]}
    nonce = py_secrets.token_bytes(32)
    msg = {"from": payer, "to": acc["payTo"], "value": amount, "validAfter": 0,
           "validBefore": int(time.time()) + 55, "nonce": nonce}
    signed = Account.sign_typed_data(key, domain_data=domain,
                                     message_types=types, message_data=msg)
    sig = signed.signature.hex()
    sig = sig if sig.startswith("0x") else "0x" + sig
    authorization = {"from": payer, "to": acc["payTo"], "value": str(amount),
                     "validAfter": "0", "validBefore": str(msg["validBefore"]),
                     "nonce": "0x" + nonce.hex()}
    payload = {"x402Version": int(ch.get("x402Version", 2)), "accepted": dict(acc),
               "payload": {"signature": sig, "authorization": authorization}}
    header = base64.b64encode(json.dumps(payload, separators=(",", ":")).encode()).decode()
    print(f"\n[2] signed      nonce=0x{nonce.hex()[:12]}…  header {len(header)} chars  ({now()})")

    # --- 3. pay: this is the moment of truth for a buyer
    t0 = time.time()
    req = urllib.request.Request(url, headers={"Accept": "application/json", HEADER: header})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            st2, txt, h2 = r.status, r.read().decode("utf8", "replace"), dict(r.headers)
    except urllib.error.HTTPError as e:
        st2, txt, h2 = e.code, e.read().decode("utf8", "replace"), dict(e.headers)
    except Exception as e:
        st2, txt, h2 = None, f"{type(e).__name__}: {e}", {}
    t_pay = time.time() - t0
    print(f"\n[3] PAID        HTTP {st2}  in {t_pay:.2f}s  ({now()})   <-- what the buyer waited")
    for k, v in h2.items():
        if any(s in k.lower() for s in ("payment-response", "extension", "x-payment", "retry")):
            dv = v
            try:
                dv = base64.b64decode(v + "==").decode()
            except Exception:
                pass
            print(f"    {k}: {dv[:500]}")

    print(f"\n[4] DELIVERED   {len(txt)} bytes")
    if st2 != 200:
        print("    buyer was NOT served:")
        print("   ", txt[:1200])
        return
    try:
        d = json.loads(txt)
        print("    top-level keys:", list(d.keys())[:25])
        print("    " + json.dumps(d, indent=1)[:2200].replace("\n", "\n    "))
    except Exception:
        print("    non-JSON body:", txt[:800])

    print(f"\n[5] TIMING      challenge {t_chal:.2f}s + payment {t_pay:.2f}s "
          f"= {t_chal + t_pay:.2f}s end to end")


if __name__ == "__main__":
    main()
