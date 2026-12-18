"""TASK 4 — THE MEASUREMENT THAT DECIDES. Does signing cost as much as settling?

THE OWNER'S QUESTION, from the measured table:

    unpaid, quiet             0.38 s
    unpaid, 40 concurrent     0.99 s
    PAID, quiet               2.02 s   <- under the bar
    PAID, 24 concurrent    7.26-9.68 s <- over it

**The fastest of 24 concurrent paid calls was 7.26 s -- 3.6x the quiet latency -- so every one of
them waited for something SHARED.** *The named hypothesis: PayAI serialises or rate-limits per payer
address, because 24 calls are 24 settlement attempts from ONE wallet.*

**THE MEASUREMENT:** *an unpaid burst that SIGNS but does not call the facilitator.* **If signing 24
authorizations concurrently is fast, the cost is the facilitator. If it is slow, it is our own
signature path (the GIL, a lock, a shared RPC).**

HOW TO SIGN WITHOUT SETTLING, and the distinction is the whole design:
  * an EIP-3009 `TransferWithAuthorization` is a **local EIP-712 signature** -- no network, no
    facilitator, no gas;
  * the challenge comes from a real unpaid GET, so the domain and the amount are the real ones;
  * the signature is never sent anywhere, so nothing settles and nothing is spent.

THREE ARMS, so the comparison is controlled rather than asserted:

  ARM A  quiet signature        -- the floor
  ARM B  24 concurrent          -- the burst, in-process
  ARM C  unpaid GET x24         -- the control: how much of it is just HTTP

*A measurement with no control arm is a number, not an experiment.*
"""
import json
import os
import statistics
import sys
import threading
import time
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

BASE = "https://kristo-intelligence-api.onrender.com"
ROUTE = "/api/stats"
N_BURST = 24
UA = {"User-Agent": "kristo-bench/1.0", "Accept": "*/*"}


def fetch_challenge(route=ROUTE, timeout=60):
    """A real 402, so the domain and amount signed against are the live ones."""
    t0 = time.time()
    req = urllib.request.Request(BASE + route, headers=UA)
    try:
        urllib.request.urlopen(req, timeout=timeout)
        raise RuntimeError("expected 402, got 200")
    except urllib.error.HTTPError as e:
        if e.code != 402:
            raise RuntimeError("expected 402, got %s" % e.code)
        body = e.read().decode("utf-8", "replace")
        hdr = e.headers.get("PAYMENT-REQUIRED") or e.headers.get("payment-required")
    return {"elapsed": time.time() - t0, "body": body, "header": hdr}


def sign_once(challenge, key):
    """Sign an EIP-3009 authorization LOCALLY. No network, no facilitator, nothing spent."""
    import base64
    import secrets

    from eth_account import Account
    from eth_account.messages import encode_typed_data
    from eth_utils import to_checksum_address

    raw = challenge["header"]
    if raw:
        pad = "=" * (-len(raw) % 4)
        doc = json.loads(base64.b64decode(raw + pad))
    else:
        doc = json.loads(challenge["body"])
    accept = (doc.get("accepts") or [{}])[0]
    extra = accept.get("extra") or {}

    t0 = time.time()
    typed = {
        "types": {
            "EIP712Domain": [
                {"name": "name", "type": "string"},
                {"name": "version", "type": "string"},
                {"name": "chainId", "type": "uint256"},
                {"name": "verifyingContract", "type": "address"},
            ],
            "TransferWithAuthorization": [
                {"name": "from", "type": "address"},
                {"name": "to", "type": "address"},
                {"name": "value", "type": "uint256"},
                {"name": "validAfter", "type": "uint256"},
                {"name": "validBefore", "type": "uint256"},
                {"name": "nonce", "type": "bytes32"},
            ],
        },
        "primaryType": "TransferWithAuthorization",
        "domain": {
            "name": extra.get("name") or "USD Coin",
            "version": extra.get("version") or "2",
            "chainId": int(str(accept.get("network", "eip155:8453")).split(":")[-1]),
            "verifyingContract": to_checksum_address(accept["asset"]),
        },
        "message": {
            "from": to_checksum_address(Account.from_key(key).address),
            "to": to_checksum_address(accept["payTo"]),
            "value": int(accept["amount"]),
            "validAfter": 0,
            "validBefore": int(time.time()) + 300,
            "nonce": "0x" + secrets.token_hex(32),
        },
    }
    signed = Account.sign_message(encode_typed_data(full_message=typed), private_key=key)
    return time.time() - t0, signed.signature.hex()


def burst(fn, n, label):
    """Run n calls as simultaneously as threads allow, and report the whole distribution."""
    results, errors = [None] * n, []

    def worker(i):
        try:
            results[i] = fn()
        except Exception as exc:
            errors.append("%s: %s" % (type(exc).__name__, str(exc)[:80]))

    barrier = threading.Barrier(n)

    def gated(i):
        barrier.wait()
        worker(i)

    threads = [threading.Thread(target=gated, args=(i,)) for i in range(n)]
    t0 = time.time()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    wall = time.time() - t0
    got = [r for r in results if r is not None]
    print("\n   %s" % label)
    if not got:
        print("      no results; errors: %s" % errors[:3])
        return None
    got.sort()
    print("      n=%d  wall=%.2fs  fastest=%.3fs  median=%.3fs  slowest=%.3fs"
          % (len(got), wall, got[0], statistics.median(got), got[-1]))
    if errors:
        print("      errors: %d (%s)" % (len(errors), errors[0]))
    return {"n": len(got), "wall": wall, "fastest": got[0],
            "median": statistics.median(got), "slowest": got[-1]}


def main():
    from eth_account import Account
    # THE SAME KEY THE PAID BENCH USES, so this measures the wallet the 7.26 s floor came from.
    # *A signing benchmark against a different wallet would be a different experiment.*
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    key_path = os.path.join(root, "secrets", "demo_private_key.txt")
    if not os.path.exists(key_path):
        raise SystemExit("no secrets/demo_private_key.txt; this measures signing and needs the "
                         "payer key the paid benchmark uses")
    with open(key_path, encoding="utf-8") as fh:
        key = fh.read().strip()
    payer = Account.from_key(key).address
    print("payer: %s" % payer)

    print("ARM A -- one challenge, then one signature, quiet")
    ch = fetch_challenge()
    print("   challenge fetch: %.3fs" % ch["elapsed"])
    quiet = []
    for _ in range(5):
        dt, _sig = sign_once(ch, key)
        quiet.append(dt)
        time.sleep(0.2)
    quiet.sort()
    print("   sign, quiet: fastest=%.4fs median=%.4fs slowest=%.4fs"
          % (quiet[0], statistics.median(quiet), quiet[-1]))

    print("\nARM B -- %d signatures CONCURRENTLY, in-process, nothing sent" % N_BURST)
    arm_b = burst(lambda: sign_once(ch, key)[0], N_BURST, "concurrent signing")

    print("\nARM C -- CONTROL: %d unpaid GETs concurrently (HTTP only, no signing)"
          % N_BURST)
    arm_c = burst(lambda: fetch_challenge()["elapsed"], N_BURST, "concurrent unpaid GET")

    print("\n" + "=" * 78)
    print("THE VERDICT")
    print("=" * 78)
    print("   quiet signature          : %.4f s" % statistics.median(quiet))
    if arm_b:
        print("   %d concurrent signatures  : fastest %.3f s (%.1fx quiet)"
              % (arm_b["n"], arm_b["fastest"], arm_b["fastest"] / statistics.median(quiet)))
    if arm_c:
        print("   %d concurrent unpaid GETs : fastest %.3f s" % (arm_c["n"], arm_c["fastest"]))
    print()
    if arm_b and arm_c:
        if arm_b["fastest"] < 1.0:
            print("   -> SIGNING IS CHEAP UNDER BURST. The paid path's 7.26 s floor is NOT our")
            print("      signature path, so the shared wait is downstream: the facilitator.")
        else:
            print("   -> SIGNING IS EXPENSIVE UNDER BURST. The cost is in our own process, and")
            print("      the facilitator is not the first place to look.")
        print("   -> and the control says how much of the burst is simply HTTP: %.3f s"
              % arm_c["fastest"])

    with open("docs/_paid_path_arms.json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"quiet_sign_median": statistics.median(quiet),
                   "quiet_sign_all": quiet, "burst_sign": arm_b, "burst_get": arm_c}, fh, indent=1)


if __name__ == "__main__":
    main()
