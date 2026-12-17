"""Cold vs warm: what a FIRST buyer pays in waiting time, and what a returner pays.

The first paid call to /api/stats took 15.56 s; three repeats took 2.5-2.7 s.
Thesis: a cold Render container makes the first purchase slow.
Antithesis: the first call warmed the market-data cache, so it is the BUYER's
first call, not the container, that is slow -- in which case a second route
would be slow too while a repeat route is fast.
Measurement: pay a route never called today, then pay a route already called.
"""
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


def get(url, timeout=120, tries=3):
    last = None
    for _ in range(tries):
        try:
            with urllib.request.urlopen(
                urllib.request.Request(url, headers={"Accept": "application/json"}), timeout=timeout
            ) as r:
                return r.status, r.read().decode("utf8", "replace"), dict(r.headers)
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf8", "replace"), dict(e.headers)
        except Exception as e:
            last = e
            time.sleep(2)
    raise last


def pay(key, payer, path):
    url = BASE + path
    t0 = time.time()
    st, body, _ = get(url)
    t_ch = time.time() - t0
    if st != 402:
        return {"path": path, "err": f"challenge HTTP {st}", "t_challenge": t_ch}
    ch = json.loads(body)
    acc = (ch.get("accepts") or [{}])[0]
    amount = int(acc["amount"])
    domain = {"name": acc["extra"]["name"], "version": acc["extra"]["version"],
              "chainId": CHAIN_ID, "verifyingContract": acc["asset"]}
    types = {"TransferWithAuthorization": [
        {"name": "from", "type": "address"}, {"name": "to", "type": "address"},
        {"name": "value", "type": "uint256"}, {"name": "validAfter", "type": "uint256"},
        {"name": "validBefore", "type": "uint256"}, {"name": "nonce", "type": "bytes32"}]}
    nonce = py_secrets.token_bytes(32)
    msg = {"from": payer, "to": acc["payTo"], "value": amount, "validAfter": 0,
           "validBefore": int(time.time()) + 55, "nonce": nonce}
    sig = Account.sign_typed_data(key, domain_data=domain, message_types=types,
                                  message_data=msg).signature.hex()
    sig = sig if sig.startswith("0x") else "0x" + sig
    payload = {"x402Version": 2, "accepted": dict(acc),
               "payload": {"signature": sig,
                           "authorization": {"from": payer, "to": acc["payTo"],
                                             "value": str(amount), "validAfter": "0",
                                             "validBefore": str(msg["validBefore"]),
                                             "nonce": "0x" + nonce.hex()}}}
    hdr = base64.b64encode(json.dumps(payload, separators=(",", ":")).encode()).decode()
    t0 = time.time()
    try:
        with urllib.request.urlopen(urllib.request.Request(
                url, headers={"Accept": "application/json", "PAYMENT-SIGNATURE": hdr}),
                timeout=180) as r:
            st2, txt, h2 = r.status, r.read().decode("utf8", "replace"), dict(r.headers)
    except urllib.error.HTTPError as e:
        st2, txt, h2 = e.code, e.read().decode("utf8", "replace"), dict(e.headers)
    except Exception as e:
        st2, txt, h2 = None, str(e), {}
    t_pay = time.time() - t0
    tx = ""
    pr = h2.get("payment-response") or h2.get("Payment-Response")
    if pr:
        try:
            tx = json.loads(base64.b64decode(pr + "==")).get("transaction", "")
        except Exception:
            pass
    keys = []
    if st2 == 200:
        try:
            keys = list(json.loads(txt).keys())[:8]
        except Exception:
            pass
    return {"path": path, "usd": amount / 1e6, "t_challenge": t_ch, "t_pay": t_pay,
            "status": st2, "bytes": len(txt), "tx": tx, "keys": keys}


key = KEY_FILE.read_text().strip()
if not key.startswith("0x"):
    key = "0x" + key
payer = Account.from_key(key).address

ROUTES = ["/api/v1/demand-census", "/api/v1/trading-signals", "/api/v1/onchain-sales",
          "/api/v1/whale-alerts", "/api/stats"]
print("buyer:", payer)
print(f"{'route':<32}{'usd':>7}{'chal':>7}{'paid':>8}{'total':>8}  status  bytes  keys")
print("-" * 110)
for p in ROUTES:
    r = pay(key, payer, p)
    if "err" in r:
        print(f"{p:<32}{'-':>7}{r['t_challenge']:>7.2f}{'-':>8}{'-':>8}  ERR: {r['err']}")
        continue
    print(f"{p:<32}{r['usd']:>7.3f}{r['t_challenge']:>7.2f}{r['t_pay']:>8.2f}"
          f"{r['t_challenge']+r['t_pay']:>8.2f}  {r['status']}  {r['bytes']:>6}  {r['keys']}")
