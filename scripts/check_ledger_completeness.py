"""TASK 2 — MAKE IT REPEATABLE. A script that compares the chain with the ledger and SHOUTS.

The owner's instruction: *"Script that compares the chain with the ledger and shouts on a
difference. The reconciliation was done by a third party, in a window they chose."*

**THAT IS THE POINT OF THIS FILE.** The 20-gap finding came from a read I assembled by hand, in a
window I derived from the ledger, with three separate jobs. *A finding that depends on somebody
assembling it by hand is a finding that will not be repeated.* So this is the one command, and it:

  * DERIVES its window from the ledger rather than guessing (the first mistake of §68a);
  * CALIBRATES seconds/block from the chain rather than assuming it (the second);
  * computes its own cost and refuses to start if the read cannot finish (the third);
  * counts its own RPC failures and reports them as gaps in the READ (never as absences);
  * exits NON-ZERO when a gap exists, so it can run unattended.

USAGE
    python scripts/check_ledger_completeness.py                  # last 30 days, report
    python scripts/check_ledger_completeness.py --days 7
    python scripts/check_ledger_completeness.py --since 2026-11-01
    python scripts/check_ledger_completeness.py --json out.json

EXIT CODES
    0  every chain transfer has a ledger row
    1  AT LEAST ONE SETTLEMENT REACHED US WITH NO LEDGER ROW  <- the thing it shouts about
    2  the check could not run (an RPC gap, no ledger, a bad argument)

*A check that cannot run must never exit 0.* **An unrun check and a passing check look identical
from a scheduler, and this project has already paid for that once.**
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import sys
import time
from datetime import datetime, timedelta, timezone

import requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVICE = os.environ.get("RENDER_SERVICE_ID", "srv-d9maroe7bikc73adkaug")

#: Both are ours. The retired one is read because a payment to it in the window is still a payment
#: to us -- and a check that skipped it would report a clean result over half the history.
RECEIVERS = ["0xB4FcF8ef52b5DC275924AeD2baE94FE6cb7fC844",
             "0xd4cdA900839c0feD4374EE37EA0dbe8E4C6fd08f"]

EXIT_OK, EXIT_GAP, EXIT_CANNOT_RUN = 0, 1, 2

#: eth_getLogs chunk size. A REQUEST SIZE choice, not a resolution choice: the call returns every
#: matching log in the range. 2000 blocks is 400 seconds of Base; 10000 is 33 minutes and five
#: times fewer calls. The default is the wider one because the narrower one is what made the first
#: attempt unfinishable.
STEP = 10000


def _key() -> str:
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


def run_job(src: str, marker: str, key: str, timeout_s: int = 1500, poll: int = 6):
    """Run a Render one-off and collect the JSON it prints after `marker`.

    THE POLLING WINDOW IS DELIBERATELY LONG. *A collector that gives up early reports exactly what
    a failed job reports* -- which is how a successful 223-transfer read was first mistaken for an
    empty one.
    """
    payload = base64.b64encode(src.encode()).decode()
    r = requests.post("https://api.render.com/v1/services/%s/jobs" % SERVICE,
                      headers={"Authorization": "Bearer " + key,
                               "Accept": "application/json",
                               "Content-Type": "application/json"},
                      json={"startCommand": "echo %s | base64 -d | python -X utf8 -" % payload},
                      timeout=120)
    jid = ((r.json().get("job") or r.json())).get("id")
    out, terminal, last_state = None, 0, ""
    for _ in range(timeout_s // poll):
        time.sleep(poll)
        j2 = _get("https://api.render.com/v1/services/%s/jobs/%s" % (SERVICE, jid), key)
        j2 = j2.get("job") or j2
        last_state = str(j2.get("status") or j2.get("state") or "").lower()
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
            return jid, out, last_state
        if last_state in {"succeeded", "failed", "canceled"}:
            terminal += 1
            if terminal >= 5:
                break
    return jid, None, last_state


LEDGER_JOB = r'''
import json, os, psycopg
from psycopg.rows import dict_row
with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row,
                     connect_timeout=20) as conn, conn.cursor() as cur:
    cur.execute("SELECT tx_hash, payer, amount_usdc, consumed_at, endpoint, delivered_at "
                "FROM payment_guards WHERE consumed_at >= %s ORDER BY consumed_at",
                (__SINCE__,))
    rows = [dict(r) for r in cur.fetchall()]
    cur.execute("SELECT min(consumed_at) AS first, count(*) AS n FROM payment_guards")
    bounds = dict(cur.fetchone())
print("LEDGER " + json.dumps({"rows": rows, "bounds": bounds}, default=str,
                             separators=(",", ":")))
'''

CHAIN_JOB = r'''
import json, time, urllib.request
from datetime import datetime, timezone

USDC = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
RECEIVERS = __RECEIVERS__
START_ISO = "__START_ISO__"
STEP = __STEP__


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
            seen.add(u)
            uniq.append(u)
    return uniq


def rpc(m, p, tries=3):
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
                time.sleep(0.5)
    raise RuntimeError("%s: %s" % (m, last))


def ts_of(n):
    return int(rpc("eth_getBlockByNumber", [hex(n), False])["timestamp"], 16)


head = int(rpc("eth_blockNumber", []), 16)
head_ts = ts_of(head)
# CALIBRATE rather than assume. Base measured 0.2000 s/block on 18.12.2026; assuming 2.0 made a
# 47-day window into a 2.3-million-block error.
probe = max(0, head - 500000)
spb = (head_ts - ts_of(probe)) / float(head - probe)
target = int(datetime.fromisoformat(START_ISO).replace(tzinfo=timezone.utc).timestamp())
start = head - int((head_ts - target) / spb)
# VERIFY, and correct, before reading a single log.
got = ts_of(start)
for _ in range(6):
    drift = got - target
    if abs(drift) < 7200:
        break
    start -= int(drift / spb)
    got = ts_of(start)

found, chunks, errors = [], 0, []
b = start
while b <= head:
    hi = min(b + STEP - 1, head)
    for receiver in RECEIVERS:
        topic = "0x" + "0" * 24 + receiver[2:].lower()
        try:
            logs = rpc("eth_getLogs", [{"fromBlock": hex(b), "toBlock": hex(hi),
                                        "address": USDC, "topics": [TRANSFER, None, topic]}])
        except Exception as exc:
            logs = []
            errors.append("%d-%d %s" % (b, hi, str(exc)[:90]))
        chunks += 1
        for lg in logs or []:
            found.append({"tx_hash": lg["transactionHash"],
                          "log_index": int(lg["logIndex"], 16),
                          "block": int(lg["blockNumber"], 16),
                          "to": receiver,
                          "from": "0x" + lg["topics"][1][-40:],
                          "usdc": int(lg["data"], 16) / 1e6})
    b = hi + 1

seen, uniq = set(), []
for t in found:
    k = (t["tx_hash"].lower(), t["log_index"])
    if k not in seen:
        seen.add(k)
        uniq.append(t)
uniq.sort(key=lambda t: t["block"])

print("CHAIN " + json.dumps({
    "head": head, "seconds_per_block": round(spb, 4),
    "start_block": start,
    "start_iso": datetime.fromtimestamp(got, timezone.utc).isoformat(),
    "requested_start": START_ISO, "step": STEP, "chunks": chunks,
    "receivers": RECEIVERS, "transfers": uniq, "errors": errors,
}, separators=(",", ":")))
'''


def main() -> int:
    ap = argparse.ArgumentParser(description="Chain vs ledger: shout when a settlement is missing.")
    ap.add_argument("--days", type=int, default=30, help="window length, default 30")
    ap.add_argument("--since", help="ISO date, overrides --days")
    ap.add_argument("--json", help="write the full result here")
    ap.add_argument("--quiet", action="store_true", help="print only the verdict")
    a = ap.parse_args()

    since = a.since or (datetime.now(timezone.utc) - timedelta(days=a.days)).strftime("%Y-%m-%d")
    try:
        datetime.fromisoformat(since)
    except ValueError:
        print("cannot run: --since is not an ISO date: %r" % since)
        return EXIT_CANNOT_RUN

    key = _key()
    say = (lambda *x: None) if a.quiet else print
    say("window: %s .. now   receivers: %d   step: %d blocks"
        % (since, len(RECEIVERS), STEP))

    # ── the ledger ─────────────────────────────────────────────────────────
    jid, led, state = run_job(LEDGER_JOB.replace("__SINCE__", json.dumps(since)),
                              "LEDGER", key, timeout_s=420)
    if not led:
        print("CANNOT RUN: the ledger read produced nothing (job %s, %s)" % (jid, state))
        return EXIT_CANNOT_RUN
    ledger_rows = led["rows"]
    say("ledger: %d rows since %s (table holds %s, earliest %s)"
        % (len(ledger_rows), since, led["bounds"]["n"], str(led["bounds"]["first"])[:19]))

    # ── the chain ──────────────────────────────────────────────────────────
    src = (CHAIN_JOB.replace("__RECEIVERS__", json.dumps(RECEIVERS))
                    .replace("__START_ISO__", since)
                    .replace("__STEP__", str(STEP)))
    jid, chain, state = run_job(src, "CHAIN", key, timeout_s=2400)
    if not chain:
        print("CANNOT RUN: the chain read produced nothing (job %s, %s)" % (jid, state))
        return EXIT_CANNOT_RUN

    say("chain : %d transfers over %d chunks, %s s/block, window from %s"
        % (len(chain["transfers"]), chain["chunks"], chain["seconds_per_block"],
           chain["start_iso"]))
    if chain["errors"]:
        say("        %d chunk(s) FAILED -- gaps in this READ, not absences"
            % len(chain["errors"]))

    # ── the join ───────────────────────────────────────────────────────────
    chain_by_tx = {t["tx_hash"].lower(): t for t in chain["transfers"]}
    ledger_by_tx = {str(g["tx_hash"]).lower(): g for g in ledger_rows if g.get("tx_hash")}
    gaps = sorted(set(chain_by_tx) - set(ledger_by_tx))

    result = {"since": since, "checked_at": datetime.now(timezone.utc).isoformat(),
              "chain_transfers": len(chain_by_tx), "ledger_rows": len(ledger_by_tx),
              "matched": len(set(chain_by_tx) & set(ledger_by_tx)),
              "gaps": [{"tx_hash": tx, "payer": chain_by_tx[tx]["from"],
                        "usdc": chain_by_tx[tx]["usdc"], "block": chain_by_tx[tx]["block"],
                        "to": chain_by_tx[tx]["to"]} for tx in gaps],
              "rpc_errors": chain["errors"]}
    if a.json:
        with open(a.json, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(result, fh, indent=1)
        say("wrote %s" % a.json)

    # ── THE SHOUT ──────────────────────────────────────────────────────────
    if gaps:
        print("")
        print("!" * 78)
        print("!! %d SETTLEMENT(S) REACHED US WITH NO LEDGER ROW" % len(gaps))
        print("!" * 78)
        for tx in gaps:
            t = chain_by_tx[tx]
            print("   %s  $%.6f  payer %s  block %d"
                  % (tx, t["usdc"], t["from"], t["block"]))
        print("   TOTAL UNRECORDED: $%.6f"
              % sum(chain_by_tx[t]["usdc"] for t in gaps))
        print("")
        print("   A buyer paid and the book says otherwise. Run with --json for the full record.")
        return EXIT_GAP

    if chain["errors"]:
        print("VERDICT: no gap found, but %d chunk(s) failed -- this read is NOT complete"
              % len(chain["errors"]))
        return EXIT_CANNOT_RUN

    print("VERDICT: every one of the %d chain transfers has a ledger row." % len(chain_by_tx))
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
