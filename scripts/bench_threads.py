"""TASK 6 -- did `--threads 16` help? The first paid call under 3 seconds?

WHAT WAS CHANGED (HANDOVER 64e): the Render start command went from
`--workers 1 --threads 8` to `--workers 1 --threads 16` at 18.12.2026 ~08:40 UTC, because on
17.12 at 07:21:26 FOURTEEN requests arrived inside one second against eight threads.

THE CLAIM TO TEST, and it must be tested against a defined quantity rather than a feeling:
  * the buyer's FIRST paid call on 17.12 took 15.56 s;
  * repeats took 2.5 s;
  * the question is whether a first call now lands under 3 s.

WHAT "FIRST" CAN HONESTLY MEAN HERE, and this is the trap. The 15.56 s was a queue behind a
crawler burst, not a cold start -- measured then, and the instance never sleeps (5.31 s
worst gap in 24 h). So a quiet first call today would NOT prove the fix; it would prove the
absence of the burst. **The honest test therefore has two halves:**

  A. a quiet-window measurement, so we know today's baseline; and
  B. a BURST we generate ourselves -- more than 16 requests inside a second -- which is the
     only way to test the ceiling the change was made for.

Without B, a fast call today is not evidence about `--threads 16` at all.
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


def get(url, timeout=120, tries=2, headers=None):
    """One call, with the elapsed time measured even when the answer is an ERROR.

    Measured 18.12.2026, and it is the defect this function had first: the timing was set to
    0.0 in the HTTPError branch, so every 402 -- which is a CORRECT answer, not a failure --
    reported 0.00 s and the whole benchmark read as infinitely fast. A timing harness that
    times only the successes times nothing here, because the 402 IS the answer being timed.
    """
    h = {"Accept": "application/json", "User-Agent": "kristo-threads-bench/1.0"}
    if headers:
        h.update(headers)
    last = None
    for _ in range(tries):
        t0 = time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h),
                                        timeout=timeout) as r:
                return r.status, r.read().decode("utf8", "replace"), dict(r.headers), time.time() - t0
        except urllib.error.HTTPError as e:
            return (e.code, e.read().decode("utf8", "replace"), dict(e.headers),
                    time.time() - t0)
        except Exception as e:
            last = e
            time.sleep(1.0)
    return None, "ERR %s" % last, {}, 0.0


def signed_payment(path):
    """A real EIP-3009 payload for `path`, so the timing includes settlement."""
    key = (ROOT / "secrets" / "demo_private_key.txt").read_text(encoding="utf-8").strip()
    if not key.startswith("0x"):
        key = "0x" + key
    payer = Account.from_key(key).address
    st, body, _, _ = get(BASE + path)
    if st != 402:
        return None, None, st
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
    hdr = base64.b64encode(json.dumps({
        "x402Version": 2, "accepted": dict(acc),
        "payload": {"signature": sig,
                    "authorization": {"from": payer, "to": acc["payTo"],
                                      "value": str(amount), "validAfter": "0",
                                      "validBefore": str(vb),
                                      "nonce": "0x" + nonce.hex(), "amount": amount}}},
        separators=(",", ":")).encode()).decode()
    return hdr, amount, 402


print("=== A. QUIET WINDOW: five sequential UNPAID calls to the cheapest paid route")
lat = []
for i in range(5):
    st, body, _, dt = get(BASE + "/api/stats")
    lat.append(dt)
    print("   call %d: HTTP %s in %.2f s" % (i + 1, st, dt))
    time.sleep(0.4)
print("   median %.2f s, max %.2f s (unpaid 402 -- the challenge path, no settlement)"
      % (statistics.median(lat), max(lat)))

print("\n=== B. A BURST OF 40 CONCURRENT UNPAID CALLS -- the ceiling the change is about")
N = 40
results = [None] * N


def hit(i):
    st, body, _, dt = get(BASE + "/api/stats")
    results[i] = (st, dt)


t0 = time.time()
threads = [threading.Thread(target=hit, args=(i,)) for i in range(N)]
for t in threads:
    t.start()
for t in threads:
    t.join()
elapsed = time.time() - t0

oks = [r for r in results if r and r[0] == 402]
times = sorted(r[1] for r in oks)
print("   %d/%d answered 402, whole burst took %.2f s" % (len(oks), N, elapsed))
if times:
    print("   fastest %.2f s   median %.2f s   p90 %.2f s   slowest %.2f s"
          % (times[0], statistics.median(times),
             times[int(len(times) * 0.9) - 1] if len(times) > 9 else times[-1], times[-1]))
    print("   the queue cost (slowest - fastest): %.2f s" % (times[-1] - times[0]))
print("   with --threads 8, a burst of 40 was 5 waves of 8; with 16 it is 3 waves.")
print("   the measurement that matters is the SLOWEST, because that is the tail a burst")
print("   punishes -- and on 17.12 that tail was 15.56 s against ONE buyer call.")
