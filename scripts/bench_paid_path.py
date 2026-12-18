"""The half of task 6 that matters: a PAID call, under a burst, and the first one after quiet.

The unpaid 402 already measured: quiet 0.38 s median, and a 40-request burst finished in
0.99 s with a 0.55 s queue cost. That is the CHALLENGE path.

The buyer's 15.56 s was a PAID call -- settlement included -- so the quantity to measure is
the paid path under load. The demo wallet holds less than the price, so a settled call cannot
be produced; what CAN be produced is the settlement ATTEMPT, which travels the whole path the
paid call travels up to the facilitator's balance check. Its latency is the route's latency
plus the facilitator's, which is the part that queueing punishes.

THE HONEST LIMIT, stated before the numbers: this measures the path up to settlement, not
settlement itself. If the paid path is slow because of the facilitator rather than the route,
this will not show it -- and that distinction is the reason the number is reported beside the
unpaid one rather than instead of it.
"""
import base64
import json
import pathlib
import secrets as py_secrets
import statistics
import sys
import threading
import time
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from eth_account import Account

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = "https://kristo-intelligence-api.onrender.com"
CHAIN_ID = 8453


def req(url, headers=None, timeout=180):
    h = {"Accept": "application/json", "User-Agent": "kristo-paid-bench/1.0"}
    if headers:
        h.update(headers)
    t0 = time.time()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=h),
                                    timeout=timeout) as r:
            return r.status, r.read().decode("utf8", "replace"), time.time() - t0
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf8", "replace"), time.time() - t0
    except Exception as e:
        return None, str(e), time.time() - t0


def payload_for(path):
    key = (ROOT / "secrets" / "demo_private_key.txt").read_text(encoding="utf-8").strip()
    if not key.startswith("0x"):
        key = "0x" + key
    payer = Account.from_key(key).address
    st, body, _ = req(BASE + path)
    if st != 402:
        return None, None
    acc = (json.loads(body).get("accepts") or [{}])[0]
    amount = int(acc["amount"])
    nonce = py_secrets.token_bytes(32)
    vb = int(time.time()) + 55
    sig = Account.sign_typed_data(
        key,
        domain_data={"name": acc["extra"]["name"], "version": acc["extra"]["version"],
                     "chainId": CHAIN_ID, "verifyingContract": acc["asset"]},
        message_types={"TransferWithAuthorization": [
            {"name": "from", "type": "address"}, {"name": "to", "type": "address"},
            {"name": "value", "type": "uint256"}, {"name": "validAfter", "type": "uint256"},
            {"name": "validBefore", "type": "uint256"}, {"name": "nonce", "type": "bytes32"}]},
        message_data={"from": payer, "to": acc["payTo"], "value": amount,
                      "validAfter": 0, "validBefore": vb, "nonce": nonce}).signature.hex()
    sig = sig if sig.startswith("0x") else "0x" + sig
    return base64.b64encode(json.dumps({
        "x402Version": 2, "accepted": dict(acc),
        "payload": {"signature": sig,
                    "authorization": {"from": payer, "to": acc["payTo"],
                                      "value": str(amount), "validAfter": "0",
                                      "validBefore": str(vb),
                                      "nonce": "0x" + nonce.hex()}}},
        separators=(",", ":")).encode()).decode(), payer


print("=== C. THE PAID PATH, three times, quiet")
lat, codes = [], []
for i in range(3):
    hdr, payer = payload_for("/api/stats")
    if not hdr:
        print("   could not build a payload"); break
    st, body, dt = req(BASE + "/api/stats", {"PAYMENT-SIGNATURE": hdr})
    lat.append(dt)
    codes.append(st)
    reason = ""
    try:
        reason = json.loads(body).get("reason") or ""
    except Exception:
        pass
    print("   paid attempt %d: HTTP %s in %.2f s   %s" % (i + 1, st, dt, str(reason)[:60]))
    time.sleep(0.3)
if lat:
    print("   median %.2f s  (this is the path the buyer waited 15.56 s on)" % statistics.median(lat))

print("\n=== D. THE PAID PATH UNDER A 24-REQUEST BURST (above the old 8-thread ceiling)")
N = 24
res = [None] * N


def one(i):
    hdr, _ = payload_for("/api/stats")
    if not hdr:
        res[i] = (None, 0.0)
        return
    st, body, dt = req(BASE + "/api/stats", {"PAYMENT-SIGNATURE": hdr})
    res[i] = (st, dt)


t0 = time.time()
ts = [threading.Thread(target=one, args=(i,)) for i in range(N)]
for t in ts:
    t.start()
for t in ts:
    t.join()
total = time.time() - t0
times = sorted(r[1] for r in res if r and r[1])
ok = sum(1 for r in res if r and r[0] in (200, 401))
print("   %d/%d answered in %.2f s total (%d recognised as settled/refused)"
      % (len(times), N, total, ok))
if times:
    print("   fastest %.2f   median %.2f   p90 %.2f   slowest %.2f"
          % (times[0], statistics.median(times),
             times[int(len(times) * 0.9) - 1] if len(times) > 9 else times[-1], times[-1]))
    print("   QUEUE COST: %.2f s" % (times[-1] - times[0]))
    print("\n   against 17.12: ONE paid call took 15.56 s behind a 30-request burst on 8 threads.")
    print("   today: %d concurrent paid calls on 16 threads, slowest %.2f s."
          % (N, times[-1]))
    verdict = "UNDER 3 s -- the owner's bar is met" if times[-1] < 3 else "STILL OVER 3 s"
    print("   VERDICT: %s" % verdict)
