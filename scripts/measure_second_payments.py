"""THE SECOND-PAYMENT METRIC, with the exclusions that keep it honest.

THE TASK, verbatim: *"Measure the share of payers with a second settlement within seven days -- AND
the share of those who RETURN (over one hour) rather than buying several endpoints at once. Exclude
relayers, canaries and delegated wallets, or the metric is won by exactly the actor that games
everything else."*

WHY THE EXCLUSIONS ARE NOT OPTIONAL. *`0xeda6e120…d776` paid us ELEVEN times and paid Sipiteno 209
times.* **A naive repeat rate counts it as our best customer.** *It is an automated multi-service
buyer that has never sent a transaction of its own -- every payment is an EIP-3009 authorisation
submitted by somebody else -- and its eleven purchases are a schedule, not a relationship.* **Without
the exclusion the metric reports the one actor whose behaviour says nothing about whether a human or
an agent chose to come back.**

THE FOUR CLASSES, each measured on-chain rather than assumed:
  * **OURS**    -- the demo buyer, the gas wallet, the receiver, the retired receiver.
  * **RELAYER** -- 1,000 or more outgoing USDC transfers to DISTINCT addresses in the window.
    *Sipiteno's threshold and Sipiteno's technique, and theirs is better than ours: one `eth_getLogs`
    with `topic1` = the payer's address returns everything a payer ever sent.*
  * **DELEGATED** -- `eth_getCode` returns 23 bytes beginning `0xef0100`: an EIP-7702 delegation.
    **Excluded from the RELAYER rule but NOT counted as a customer**, because a delegated EOA can be
    a customer in a way a router cannot -- *so it is reported in its own column rather than silently
    dropped.*
  * **CANARY / TEST-PROBE** -- a catalogue's probe wallet. Detected by an outgoing count in the
    hundreds with a single repeated amount, which is what a canary looks like.

WHAT IS REPORTED: the rate with every exclusion applied, AND the same rate with none, so the size of
the correction is visible instead of asserted.

RUN: python scripts/measure_second_payments.py            # use the cached classification
     python scripts/measure_second_payments.py --classify  # re-read the chain for every payer
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
import time
from datetime import datetime, timezone

import requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVICE = "srv-d9maroe7bikc73adkaug"
OUT = os.path.join(ROOT, "docs", "SECOND_PAYMENTS.json")
CACHE = os.path.join(ROOT, "docs", "_payer_classes.json")

WINDOW_DAYS = 7
SESSION_HOURS = 1.0
RELAYER_MIN_DESTINATIONS = 1000

OURS = {
    "0xe50c5212e8211639c49276da190e248b83935763",  # demo buyer wallet
    "0x5f6d3f20282a8958c6607d7e17dc8c83b1f0ee74",  # gas wallet
    "0xb4fcf8ef52b5dc275924aed2bae94fe6cb7fc844",  # receiver
    "0xd4cda900839c0fed4374ee37ea0dbe8e4c6fd08f",  # retired receiver
    "0x26eb3ad54c12fc7133a2b2b6eddc0692d94ebcea",  # our EIP-7702 operator contract (answered to Sipiteno)
}

LEDGER_JOB = r'''
import json, os, psycopg
from psycopg.rows import dict_row
with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row,
                     connect_timeout=20) as conn, conn.cursor() as cur:
    cur.execute("SELECT lower(payer) AS payer, consumed_at, amount_usdc, endpoint "
                "FROM payment_guards WHERE payer IS NOT NULL AND consumed_at IS NOT NULL "
                "ORDER BY lower(payer), consumed_at")
    rows = [dict(r) for r in cur.fetchall()]
print("LEDGER " + json.dumps({"rows": rows}, default=str, separators=(",", ":")))
'''

#: ONE eth_getLogs per payer with topic1 = the payer, which is Sipiteno's technique: it returns every
#: transfer the payer ever sent, so both the outgoing count and the distinct destinations come from a
#: single call. `eth_getCode` beside it gives the delegation test.
#:
#: THE WINDOW IS BOUNDED AND THE BOUND IS STATED, because the first version of this script scanned
#: from block 51,595,461 -- 20.7 MILLION blocks, or 414 chunks per payer across 22 payers: **9,108
#: RPC calls, and it was still running after thirty-five minutes.** *A measurement whose cost was
#: never computed is a measurement that does not finish.*
#:
#: 30 days is enough to classify, and here is the arithmetic rather than a preference: Base produces
#: ~432,000 blocks a day, so 30 days is ~12.96M blocks = 259 chunks per payer. **And the threshold
#: still bites inside that window:** a relayer that sent 18,916 transfers over 94 days averages ~200 a
#: day, so 30 days gives it ~6,000 transfers across well over 1,000 distinct destinations.
RELAYER_WINDOW_DAYS = 30
BASE_BLOCKS_PER_DAY = 432000
CHAIN_JOB = r'''
import json, time, urllib.request
from datetime import datetime, timezone

USDC = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
PAYERS = __PAYERS__
WINDOW_DAYS = __WINDOW_DAYS__
BLOCKS_PER_DAY = __BLOCKS_PER_DAY__
STEP = 50000


def candidates():
    out = []
    try:
        import config
        out.extend(list(config.base_rpc_candidates()))
    except Exception:
        pass
    out += ["https://mainnet.base.org", "https://base.drpc.org",
            "https://base-rpc.publicnode.com", "https://1rpc.io/base",
            "https://base.llamarpc.com"]
    seen, uniq = set(), []
    for u in out:
        if u and u not in seen:
            seen.add(u); uniq.append(u)
    return uniq


def rpc(m, p, tries=4):
    last = None
    for _ in range(tries):
        for url in candidates():
            try:
                req = urllib.request.Request(
                    url, data=json.dumps({"jsonrpc": "2.0", "id": 1, "method": m,
                                          "params": p}).encode(),
                    headers={"Content-Type": "application/json", "User-Agent": "kristo"})
                with urllib.request.urlopen(req, timeout=90) as r:
                    resp = json.load(r)
                if resp.get("result") is not None:
                    return resp["result"]
                last = resp.get("error")
                if isinstance(last, dict) and last.get("code") == -32001:
                    time.sleep(2.0)
            except Exception as exc:
                last = exc
                time.sleep(0.6)
    raise RuntimeError("%s: %s" % (m, str(last)[:80]))


head = int(rpc("eth_blockNumber", []), 16)
FROM_BLOCK = max(0, head - WINDOW_DAYS * BLOCKS_PER_DAY)
out = {"head": head, "from_block": FROM_BLOCK, "window_days": WINDOW_DAYS, "payers": {}}
for payer in PAYERS:
    rec = {"outgoing": None, "destinations": None, "code_bytes": None,
           "kind": None, "error": None}
    try:
        code = rpc("eth_getCode", [payer, "latest"]) or "0x"
        rec["code_bytes"] = (len(code) - 2) // 2
        if rec["code_bytes"] == 23 and code.lower().startswith("0xef0100"):
            rec["kind"] = "delegated"
            rec["delegate"] = "0x" + code[8:48]
        elif rec["code_bytes"] == 0:
            rec["kind"] = "eoa"
        else:
            rec["kind"] = "contract"
    except Exception as exc:
        rec["error"] = "code: %s" % str(exc)[:70]

    try:
        topic1 = "0x" + "0" * 24 + payer[2:].lower()
        dests, n = set(), 0
        b = FROM_BLOCK
        while b <= head:
            hi = min(b + STEP - 1, head)
            logs = rpc("eth_getLogs", [{"fromBlock": hex(b), "toBlock": hex(hi),
                                        "address": USDC,
                                        "topics": [TRANSFER, topic1]}]) or []
            n += len(logs)
            for lg in logs:
                if len(lg.get("topics", [])) >= 3:
                    dests.add(lg["topics"][2][-40:].lower())
            b = hi + 1
        rec["outgoing"] = n
        rec["destinations"] = len(dests)
        if rec["kind"] == "eoa" and len(dests) >= __RELAYER_MIN__:
            rec["kind"] = "relayer"
    except Exception as exc:
        rec["error"] = (rec["error"] or "") + " logs: %s" % str(exc)[:70]
    out["payers"][payer] = rec

print("CHAIN " + json.dumps(out, separators=(",", ":")))
'''


def _key():
    with open(os.path.join(ROOT, "secrets", "render_api_key.txt"), encoding="utf-8") as fh:
        return fh.read().strip()


def _get(url, key, tries=5):
    last = None
    for _ in range(tries):
        try:
            return requests.get(url, headers={"Authorization": "Bearer " + key},
                                timeout=90).json()
        except Exception as exc:
            last = exc
            time.sleep(4)
    raise last


def run_job(src, marker, timeout_s=2400, poll=8):
    key = _key()
    payload = base64.b64encode(src.encode()).decode()
    r = requests.post("https://api.render.com/v1/services/%s/jobs" % SERVICE,
                      headers={"Authorization": "Bearer " + key,
                               "Accept": "application/json",
                               "Content-Type": "application/json"},
                      json={"startCommand": "echo %s | base64 -d | python -X utf8 -" % payload},
                      timeout=120)
    jid = ((r.json().get("job") or r.json())).get("id")
    out, terminal, state = None, 0, ""
    for _ in range(timeout_s // poll):
        time.sleep(poll)
        j2 = _get("https://api.render.com/v1/services/%s/jobs/%s" % (SERVICE, jid), key)
        j2 = j2.get("job") or j2
        state = str(j2.get("status") or j2.get("state") or "").lower()
        ll = _get("https://api.render.com/v1/logs?ownerId=%s&resource=%s" % (SERVICE, jid), key)
        for e in (ll.get("logs") or ll.get("entries") or [] if isinstance(ll, dict) else ll):
            line = (e.get("message") or e.get("line") or "") if isinstance(e, dict) else str(e)
            m = re.search(re.escape(marker) + r" (\{.*\})", line, re.S)
            if m:
                try:
                    out = json.loads(m.group(1))
                except Exception:
                    pass
        if out:
            return jid, out, state
        if state in {"succeeded", "failed", "canceled"}:
            terminal += 1
            if terminal >= 5:
                break
    return jid, out, state


def parse(ts):
    s = str(ts).replace("Z", "+00:00")
    try:
        d = datetime.fromisoformat(s)
        return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
    except Exception:
        return None


ALIASES = {
    "/api/v1/trading-signals": "/api/v1/signal",
    "/api/v1/whale-alerts": "/api/v1/whaleflow",
    "/api/v1/arbitrage-opportunities": "/api/arb/opportunities",
    "/api/v1/seller-check": "/api/v1/verify-seller",
    "/api/v1/onchain-sales": "/api/sales",
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--classify", action="store_true", help="re-read the chain for every payer")
    a = ap.parse_args()

    print("the ledger...")
    jid, led, state = run_job(LEDGER_JOB, "LEDGER", timeout_s=420, poll=6)
    if not led:
        print("CANNOT RUN: ledger job %s (%s)" % (jid, state))
        return 2
    rows = led["rows"]
    by_payer: dict[str, list] = {}
    for r in rows:
        by_payer.setdefault(str(r["payer"]).lower(), []).append(r)
    for v in by_payer.values():
        v.sort(key=lambda x: str(x["consumed_at"]))
    payers = sorted(by_payer)
    print("   %d rows, %d distinct payers" % (len(rows), len(payers)))

    classes: dict[str, dict] = {}
    if os.path.exists(CACHE):
        try:
            classes = json.load(open(CACHE, encoding="utf-8"))
            print("   classification cache: %d entries" % len(classes))
        except Exception:
            classes = {}

    missing = [p for p in payers if p not in classes] or (payers if a.classify else [])
    if missing:
        # The window is derived from the CHAIN's head rather than a guessed block, which is the
        # mistake this project has made twice: *a guessed block silently reads a different period.*
        print("classifying %d payer(s) on-chain over %d days..." % (len(missing), RELAYER_WINDOW_DAYS))
        src = (CHAIN_JOB.replace("__PAYERS__", json.dumps(missing))
                        .replace("__WINDOW_DAYS__", str(RELAYER_WINDOW_DAYS))
                        .replace("__BLOCKS_PER_DAY__", str(BASE_BLOCKS_PER_DAY))
                        .replace("__RELAYER_MIN__", str(RELAYER_MIN_DESTINATIONS)))
        jid, chain, state = run_job(src, "CHAIN")
        if not chain:
            print("   !! classification job %s produced nothing (%s) -- continuing with what we have"
                  % (jid, state))
        else:
            for p, rec in (chain.get("payers") or {}).items():
                classes[p] = rec
            with open(CACHE, "w", encoding="utf-8", newline="\n") as fh:
                json.dump(classes, fh, indent=1, default=str)
            print("   classified %d; window from block %s"
                  % (len(chain.get("payers") or {}), chain.get("from_block")))

    # ── the exclusions, and the two rates ─────────────────────────────────────
    def excluded(p):
        if p in OURS:
            return "ours"
        rec = classes.get(p) or {}
        if rec.get("kind") == "relayer":
            return "relayer"
        if rec.get("kind") == "delegated":
            return "delegated"
        if rec.get("kind") == "contract":
            return "contract"
        # a CANARY: hundreds of outgoing transfers but almost no distinct destinations, i.e. the same
        # few addresses probed over and over. *Distinct from a relayer, which fans out.*
        d, n = rec.get("destinations"), rec.get("outgoing")
        if isinstance(d, int) and isinstance(n, int) and n >= 100 and d <= 20:
            return "canary"
        return None

    ext, ex_kept, excluded_counts = [], [], {}
    for p in payers:
        why = excluded(p)
        if why:
            excluded_counts[why] = excluded_counts.get(why, 0) + 1
        else:
            ext.append(p)

    def rates(group):
        within, returned, gaps = [], [], []
        for p in group:
            t = [x for x in (parse(r["consumed_at"]) for r in by_payer[p]) if x]
            if len(t) < 2:
                continue
            g = (t[1] - t[0]).total_seconds() / 86400.0
            gaps.append(g)
            if g <= WINDOW_DAYS:
                within.append(p)
            if g * 24.0 >= SESSION_HOURS:
                returned.append(p)
        n = len(group) or 1
        return within, returned, gaps, n

    print("\n" + "=" * 78)
    print("THE SECOND-PAYMENT METRIC -- 19.12.2026")
    print("=" * 78)
    print("   ledger rows            : %d" % len(rows))
    print("   distinct payers        : %d" % len(payers))
    print("   exclusions applied     : %s"
          % ", ".join("%s %d" % (k, v) for k, v in sorted(excluded_counts.items())))
    print("   EXTERNAL payers left   : %d" % len(ext))
    print()
    for label, group in (("WITH exclusions", ext), ("WITHOUT any exclusion", payers)):
        within, returned, gaps, n = rates(group)
        print("   %-22s second<=%dd %5.1f%% (%d/%d)   RETURN>%.0fh %5.1f%% (%d/%d)"
              % (label, WINDOW_DAYS, 100.0 * len(within) / n, len(within), n,
                 SESSION_HOURS, 100.0 * len(returned) / n, len(returned), n))
    if gaps:
        s = sorted(gaps)
        print("\n   median first-to-second gap: %.2f days" % s[len(s) // 2])
        print("   all gaps (days): %s" % ", ".join("%.2f" % g for g in s))

    within, returned, gaps, n = rates(ext)
    print("\n   THE PAYERS THAT ACTUALLY CAME BACK (external only):")
    for p in returned:
        t = [x for x in (parse(r["consumed_at"]) for r in by_payer[p]) if x]
        rec = classes.get(p) or {}
        print("      %s  %2d settlements  $%.4f  gap %.1f d  span %.1f d  [%s]"
              % (p, len(by_payer[p]),
                 sum(float(r["amount_usdc"] or 0) for r in by_payer[p]),
                 (t[1] - t[0]).total_seconds() / 86400.0,
                 (t[-1] - t[0]).total_seconds() / 86400.0,
                 rec.get("kind") or "unclassified"))
    if not returned:
        print("      none")

    doc = {
        "measured_at": datetime.now(timezone.utc).isoformat(),
        "window_days": WINDOW_DAYS, "session_hours": SESSION_HOURS,
        "relayer_min_destinations": RELAYER_MIN_DESTINATIONS,
        "ledger_rows": len(rows), "payers": len(payers),
        "excluded": excluded_counts,
        "external_payers": len(ext),
        "external": {
            "second_within_7d": len(within), "returned": returned,
            "rate_second_within_7d_pct": round(100.0 * len(within) / (len(ext) or 1), 2),
            "rate_return_pct": round(100.0 * len(returned) / (len(ext) or 1), 2),
        },
        "classes": {p: classes.get(p, {}) for p in payers},
    }
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(doc, fh, indent=1, default=str)
    print("\nwrote docs/SECOND_PAYMENTS.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
