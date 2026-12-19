"""RE-DERIVE THE CAUSE FOR EACH OF THE TWENTY ROWS.

WHY THIS IS A RE-DERIVATION AND NOT A RE-READ. The 19.12 session measured the cause for nine of the
twenty from `guard_events` and `payment_attempts` -- **and then wrote those findings into HANDOVER.md
as prose while keeping the machine-readable copy in a scratch file that was deleted.** *A finding
recorded only as a sentence cannot be handed to a third party as evidence, and Sipiteno asked for the
hashes WITH the mechanism.*

**So the query is re-run.** *It is cheap, it is exact, and it is the only way to hand over evidence
rather than a summary of evidence.*

The three causes the 19.12 session named, and what each looks like in the tables:
  * a CONFIRMATION RACE      -- `guard_events.kind` in c2_insufficient_confirmations,
                                c2_settlement_in_flight, or node_lagging_rejected
  * a DURABLE-CLAIM REFUSAL  -- `guard_events.kind = c1_replay`, with a settlement that DID succeed
  * a REVERTED RECEIPT       -- `guard_events.kind = c2_receipt_status_refused`
  * and NOTHING AT ALL       -- no row in either table, which on 19.12 was traced to `request_log`
                                keeping only thirty days
"""
import base64
import json
import os
import re
import sys
import time

import requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVICE = "srv-d9maroe7bikc73adkaug"
OUT = os.path.join(ROOT, "docs", "TWENTY_ROWS_WITH_CAUSES.json")

doc = json.load(open(os.path.join(ROOT, "docs", "LEDGER_COMPLETENESS.json"), encoding="utf-8"))
HASHES = [g["tx_hash"].lower() for g in doc.get("gaps") or []]
BY_HASH = {g["tx_hash"].lower(): g for g in doc.get("gaps") or []}
if len(HASHES) != 20:
    print("!! expected 20 gaps, found %d" % len(HASHES))

JOB = r'''
import json, os, psycopg
from psycopg.rows import dict_row

HASHES = __HASHES__
out = {"attempts": {}, "events": {}, "attempts_total": 0, "events_total": 0}
with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row,
                     connect_timeout=20) as conn, conn.cursor() as cur:
    cur.execute("SELECT count(*) AS n FROM payment_attempts")
    out["attempts_total"] = cur.fetchone()["n"]
    cur.execute("SELECT count(*) AS n FROM guard_events")
    out["events_total"] = cur.fetchone()["n"]
    for h in HASHES:
        cur.execute("SELECT ts, path, outcome, payer, amount_usdc, detail FROM payment_attempts "
                    "WHERE lower(tx_hash) = %s", (h,))
        out["attempts"][h] = [dict(r) for r in cur.fetchall()]
        cur.execute("SELECT ts, kind, endpoint, detail FROM guard_events "
                    "WHERE lower(tx_hash) = %s", (h,))
        out["events"][h] = [dict(r) for r in cur.fetchall()]
print("CAUSE " + json.dumps(out, default=str, separators=(",", ":")))
'''


def _key():
    with open(os.path.join(ROOT, "secrets", "render_api_key.txt"), encoding="utf-8") as fh:
        return fh.read().strip()


KEY = _key()
payload = base64.b64encode(JOB.replace("__HASHES__", json.dumps(HASHES)).encode()).decode()
r = requests.post("https://api.render.com/v1/services/%s/jobs" % SERVICE,
                  headers={"Authorization": "Bearer " + KEY, "Accept": "application/json",
                           "Content-Type": "application/json"},
                  json={"startCommand": "echo %s | base64 -d | python -X utf8 -" % payload},
                  timeout=120)
jid = ((r.json().get("job") or r.json())).get("id")
print("job:", jid, flush=True)

data, terminal = None, 0
for _ in range(60):
    time.sleep(5)
    j2 = requests.get("https://api.render.com/v1/services/%s/jobs/%s" % (SERVICE, jid),
                      headers={"Authorization": "Bearer " + KEY}, timeout=90).json()
    j2 = j2.get("job") or j2
    state = str(j2.get("status") or j2.get("state") or "").lower()
    ll = requests.get("https://api.render.com/v1/logs?ownerId=%s&resource=%s" % (SERVICE, jid),
                      headers={"Authorization": "Bearer " + KEY}, timeout=90).json()
    for e in (ll.get("logs") or ll.get("entries") or [] if isinstance(ll, dict) else ll):
        line = (e.get("message") or e.get("line") or "") if isinstance(e, dict) else str(e)
        m = re.search(r"CAUSE (\{.*\})", line, re.S)
        if m:
            try:
                data = json.loads(m.group(1))
            except Exception:
                pass
    if data:
        break
    if state in {"succeeded", "failed", "canceled"}:
        terminal += 1
        if terminal >= 4:
            break

if not data:
    raise SystemExit("no payload from job %s" % jid)

# ── map each row to a cause, in the words Sipiteno will read ─────────────────
CAUSE_BY_KIND = {
    "c2_insufficient_confirmations": "confirmation race",
    "c2_settlement_in_flight": "confirmation race",
    "node_lagging_rejected": "confirmation race",
    "c1_replay": "durable-claim refusal (the settlement succeeded; the repeat was refused)",
    "c2_receipt_status_refused": "reverted receipt, refused fail-closed",
}
rows = []
counts = {}
for h in sorted(HASHES, key=lambda x: BY_HASH[x].get("block") or 0):
    g = BY_HASH[h]
    kinds, causes = [], []
    for ev in (data["events"].get(h) or []):
        k = ev.get("kind") or ""
        kinds.append(k)
        c = CAUSE_BY_KIND.get(k)
        if c and c not in causes:
            causes.append(c)
    for at in (data["attempts"].get(h) or []):
        if (at.get("outcome") or "") in ("settled", "settle_failed", "rejected"):
            kinds.append("attempt:" + at["outcome"])
    cause = "; ".join(causes) if causes else (
        "attempt recorded, no guard event" if (data["attempts"].get(h)) else
        "NO ROW IN EITHER TABLE -- the evidence is older than request_log's 30 days")
    counts[cause] = counts.get(cause, 0) + 1
    rows.append({"tx_hash": h, "block": g.get("block"), "usdc": g.get("usdc"),
                 "payer": g.get("payer"), "kinds": sorted(set(kinds)), "cause": cause})

print("\nTHE TWENTY ROWS WITH THEIR CAUSE")
print("=" * 104)
for n, r_ in enumerate(rows, 1):
    print("%-2d %-66s %9.6f  %s" % (n, r_["tx_hash"], r_["usdc"] or 0, r_["payer"][:18]))
    print("      %s" % r_["cause"][:150])
    if r_["kinds"]:
        print("      events: %s" % ", ".join(r_["kinds"])[:150])

print("\n" + "=" * 104)
print("THE CAUSES, COUNTED")
for c, n in sorted(counts.items(), key=lambda kv: -kv[1]):
    print("   %-4d %s" % (n, c))

out = {"measured_at": __import__("datetime").datetime.now(
           __import__("datetime").timezone.utc).isoformat(),
       "rows": rows, "causes": counts,
       "attempts_total": data["attempts_total"], "events_total": data["events_total"],
       "window": doc.get("method", {}).get("chain")}
with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
    json.dump(out, fh, indent=1, default=str)
print("\nwrote docs/TWENTY_ROWS_WITH_CAUSES.json")
