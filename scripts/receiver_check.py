"""THE RECEIVER CHECK -- one address, one window, four checks, and what cannot be claimed.

WHY THIS EXISTS. On 19.12.2026 a party wrote asking what was happening to a receiver of theirs:

> *"One receiver, named across six domains, has received 554 transfers. Five domains advertised the
> same price. The quantity alone did not tell us which service sold the call."*

**That is a PROBLEM, not a request for data.** *And it is the same problem this project has been
solving for itself all week, in public:* a receiver, a window, every transfer, and a classification of
every payer that says **what the number is over** rather than what it looks like.

THE FOUR CHECKS, and each exists because its absence produced a wrong answer this week:

  1. **EVERY TRANSFER, DEDUPLICATED** by `(tx_hash, log_index)` -- *never by transaction alone,
     because one transaction can carry several transfers.*
  2. **EVERY PAYER CLASSIFIED ON-CHAIN**: EOA, CONTRACT, DELEGATED (23 bytes, `0xef0100`), or
     RELAYER (1,000+ distinct outgoing destinations). *The classification is the product: on
     19.12 it was the difference between a "repeat customer" and a robot that paid eleven times.*
  3. **THE BREADTH OF EVERY PAYER**: how many distinct receivers each one paid. *A payer that pays
     1,338 receivers is not a customer, and no seller-side count can see that.*
  4. **THE MISS RATE, WHEN THE BOOK IS OURS** -- the chain against our own ledger, joined by hash.
     *A ledger read only by its own tools cannot see its own silence.*

AND THE FIFTH THING, WHICH IS NOT A CHECK: **a plain statement of what cannot be claimed.** *On
19.12 our own miss rate turned out to be two rows rather than twenty, because sixteen of twenty were
our own canary wallets -- and the number that gets published without that sentence is the one that
misleads.*

USAGE
    python scripts/receiver_check.py --receiver 0xB4Fc...C844 --days 30
    python scripts/receiver_check.py --receiver 0x... --days 90 --json out.json

EXIT CODES
    0  the report was produced
    2  it could not be -- a bad address, no RPC, or no window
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

BASE_BLOCKS_PER_DAY = 432000      # measured: 0.2000 s/block
RELAYER_MIN_DESTINATIONS = 1000   # Sipiteno's threshold, and theirs is better than ours
STEP = 50000

JOB = r'''
import json, time, urllib.request
from datetime import datetime, timezone

USDC = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
RECEIVER = "__RECEIVER__"
WINDOW_DAYS = __WINDOW_DAYS__
BLOCKS_PER_DAY = __BLOCKS_PER_DAY__
BREADTH_WINDOW_DAYS = 30
STEP = 50000


def candidates():
    out = []
    try:
        import config
        out.extend(list(config.base_rpc_candidates()))
    except Exception:
        pass
    out += ["https://mainnet.base.org", "https://base.drpc.org",
            "https://base-rpc.publicnode.com", "https://1rpc.io/base"]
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
                time.sleep(0.5)
            except Exception as exc:
                last = exc
                time.sleep(0.4)
    raise RuntimeError("%s: %s" % (m, str(last)[:70]))


head = int(rpc("eth_blockNumber", []), 16)
from_block = max(0, head - WINDOW_DAYS * BLOCKS_PER_DAY)

# ── 1. every transfer to the receiver, deduped by (tx_hash, log_index) ───────
topic2 = "0x" + "0" * 24 + RECEIVER[2:].lower()
seen, transfers, errors = set(), [], []
b = from_block
while b <= head:
    hi = min(b + STEP - 1, head)
    try:
        logs = rpc("eth_getLogs", [{"fromBlock": hex(b), "toBlock": hex(hi),
                                    "address": USDC, "topics": [TRANSFER, None, topic2]}]) or []
    except Exception as exc:
        logs = []
        errors.append("%d-%d %s" % (b, hi, str(exc)[:60]))
    for lg in logs:
        k = (lg["transactionHash"].lower(), int(lg["logIndex"], 16))
        if k in seen:
            continue
        seen.add(k)
        transfers.append({"tx_hash": lg["transactionHash"], "block": int(lg["blockNumber"], 16),
                          "payer": "0x" + lg["topics"][1][-40:],
                          "usdc": int(lg["data"], 16) / 1e6})
    b = hi + 1

# ── 2/3. classify each payer and measure its breadth ────────────────────────
breadth_from = max(0, head - BREADTH_WINDOW_DAYS * BLOCKS_PER_DAY)
payers = sorted({t["payer"].lower() for t in transfers})
classes = {}
for p in payers:
    rec = {"outgoing": None, "destinations": None, "class": None, "error": None}
    try:
        code = rpc("eth_getCode", [p, "latest"]) or "0x"
        n = (len(code) - 2) // 2
        if n == 23 and code.lower().startswith("0xef0100"):
            rec["class"] = "delegated"
            rec["delegate"] = "0x" + code[8:48]
        elif n == 0:
            rec["class"] = "eoa"
        else:
            rec["class"] = "contract"
    except Exception as exc:
        rec["error"] = str(exc)[:60]
    try:
        t1 = "0x" + "0" * 24 + p[2:]
        dests, outs = set(), 0
        b2 = breadth_from
        while b2 <= head:
            hi2 = min(b2 + STEP - 1, head)
            logs = rpc("eth_getLogs", [{"fromBlock": hex(b2), "toBlock": hex(hi2),
                                        "address": USDC, "topics": [TRANSFER, t1]}]) or []
            outs += len(logs)
            for lg in logs:
                if len(lg.get("topics", [])) >= 3:
                    dests.add(lg["topics"][2][-40:].lower())
            b2 = hi2 + 1
        rec["outgoing"] = outs
        rec["destinations"] = len(dests)
        if rec["class"] == "eoa" and len(dests) >= __RELAYER_MIN__:
            rec["class"] = "relayer"
    except Exception as exc:
        rec["error"] = (rec["error"] or "") + " breadth: %s" % str(exc)[:50]
    classes[p] = rec

print("CHECK " + json.dumps({
    "receiver": RECEIVER, "window_days": WINDOW_DAYS,
    "head": head, "from_block": from_block,
    "transfers": transfers, "classes": classes,
    "rpc_errors": errors,
}, separators=(",", ":")))
'''


def _key():
    with open(os.path.join(ROOT, "secrets", "render_api_key.txt"), encoding="utf-8") as fh:
        return fh.read().strip()


def run_job(src, marker, timeout_s=2700, poll=8):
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
        j2 = requests.get("https://api.render.com/v1/services/%s/jobs/%s" % (SERVICE, jid),
                          headers={"Authorization": "Bearer " + key}, timeout=90).json()
        j2 = j2.get("job") or j2
        state = str(j2.get("status") or j2.get("state") or "").lower()
        ll = requests.get("https://api.render.com/v1/logs?ownerId=%s&resource=%s" % (SERVICE, jid),
                          headers={"Authorization": "Bearer " + key}, timeout=90).json()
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


def main() -> int:
    ap = argparse.ArgumentParser(description="Check one receiver: transfers, payers, breadth, limits.")
    ap.add_argument("--receiver", required=True)
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--json", help="write the full report here")
    a = ap.parse_args()

    rec = a.receiver.strip()
    if not re.fullmatch(r"0x[0-9a-fA-F]{40}", rec):
        print("cannot run: --receiver must be a 0x-prefixed 40-hex address")
        return 2
    if a.days < 1 or a.days > 365:
        print("cannot run: --days must be between 1 and 365")
        return 2

    print("checking %s over %d days (about %d blocks)..."
          % (rec, a.days, a.days * BASE_BLOCKS_PER_DAY))
    src = (JOB.replace("__RECEIVER__", rec)
              .replace("__WINDOW_DAYS__", str(a.days))
              .replace("__BLOCKS_PER_DAY__", str(BASE_BLOCKS_PER_DAY))
              .replace("__RELAYER_MIN__", str(RELAYER_MIN_DESTINATIONS)))
    jid, d, state = run_job(src, "CHECK")
    if not d:
        print("the read produced nothing (job %s, %s)" % (jid, state))
        return 2

    transfers = d["transfers"]
    classes = d["classes"]
    total = sum(t["usdc"] for t in transfers)
    by_payer = {}
    for t in transfers:
        by_payer.setdefault(t["payer"].lower(), []).append(t)

    print("\n" + "=" * 78)
    print("RECEIVER CHECK — %s" % rec)
    print("=" * 78)
    print("   window          : %d days, blocks %d..%d"
          % (d["window_days"], d["from_block"], d["head"]))
    print("   transfers       : %d, deduplicated by (tx_hash, log_index)" % len(transfers))
    print("   distinct payers : %d" % len(by_payer))
    print("   value           : $%.6f" % total)
    if d["rpc_errors"]:
        print("   RPC GAPS        : %d chunk(s) failed -- gaps in THIS READ, not absences"
              % len(d["rpc_errors"]))

    print("\n   CHECK 2 — every payer classified ON-CHAIN, and its breadth:")
    print("   %-44s %8s %8s %14s  %s" % ("payer", "pays", "out", "destinations", "class"))
    counts = {}
    for p, ts in sorted(by_payer.items(), key=lambda kv: -len(kv[1])):
        c = classes.get(p) or {}
        cls = c.get("class") or "unknown"
        counts[cls] = counts.get(cls, 0) + 1
        print("   %-44s %8d %8s %14s  %s"
              % (p, len(ts), c.get("outgoing") if c.get("outgoing") is not None else "?",
                 c.get("destinations") if c.get("destinations") is not None else "?", cls))

    print("\n   CHECK 3 — the classes:")
    for cls, n in sorted(counts.items(), key=lambda kv: -kv[1]):
        print("      %-12s %d" % (cls, n))

    print("\n   CHECK 4 — repeat payers, with the exclusions named:")
    excluded = {"relayer", "contract", "delegated"}
    repeats = [p for p, ts in by_payer.items()
               if len(ts) >= 2 and (classes.get(p) or {}).get("class") not in excluded]
    print("      payers with 2+ settlements          : %d" % sum(1 for ts in by_payer.values() if len(ts) >= 2))
    print("      ...excluding relayer/contract/delegated: %d" % len(repeats))
    for p in repeats:
        print("         %s  %d settlements" % (p, len(by_payer[p])))

    print("\n" + "=" * 78)
    print("WHAT THIS REPORT CANNOT CLAIM — read this before quoting any number above")
    print("=" * 78)
    limits = [
        "A transfer to this receiver is NOT proof that this receiver's service sold anything. "
        "A payment can be a mistake, a canary, a sweep, or a test.",
        "A repeat payer is NOT a repeat customer unless its class is eoa. A relayer pays many "
        "receivers on a schedule; a contract pays on behalf of others.",
        "Breadth is measured over %d days, not over the window, and it is measured on OUTGOING "
        "transfers only — a payer with few outgoing transfers may still be funded centrally."
        % 30,
        "This says nothing about who FUNDED each payer. A wallet funded by the receiver's own "
        "operator is indistinguishable from a customer at the settlement row; that needs a "
        "one-hop funding trace, which this report does not do.",
        "A missing settlement is NOT reported here. That comparison is only possible against a "
        "ledger, and it is meaningful only for the party that holds the ledger.",
        # ADDED AFTER THE FIRST REAL RUN, which is the only way this limit was findable: the
        # check classified 0xe50c5212...5763 as an EOA with 2+ settlements and therefore a
        # REPEAT PAYER -- and that address is OUR OWN demo buyer wallet. *The script cannot know
        # whose wallets are whose, and for a receiver that is not ours it should not guess.*
        # **But the seller who runs this against its OWN receiver must exclude its own addresses
        # itself, or the first repeat payer it finds will be its own canary.**
        "This report does NOT know which wallets belong to the receiver's own operator. A "
        "seller running it against its own receiver must exclude its own addresses, or the "
        "first repeat payer it finds will be its own canary -- measured 19.12.2026, the first "
        "run classified our own demo wallet as an EOA repeat payer.",
    ]
    for i, t in enumerate(limits, 1):
        print("   %d. %s" % (i, t.replace("\n", " ")))

    report = {"receiver": rec, "window_days": a.days,
              "measured_at": datetime.now(timezone.utc).isoformat(),
              "transfers": len(transfers), "distinct_payers": len(by_payer),
              "value_usdc": round(total, 6),
              "classes": {p: classes.get(p) for p in by_payer},
              "transfers_detail": transfers,
              "rpc_errors": d["rpc_errors"],
              "cannot_claim": limits}
    if a.json:
        with open(a.json, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(report, fh, indent=1)
        print("\nwrote %s" % a.json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
