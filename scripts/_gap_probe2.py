"""The gap measurement, with the cast the first attempt was missing.

`request_log.ts` is TEXT, not timestamptz -- measured by the SQL error
"operator does not exist: text - text". So the interval must be cast before it can
be subtracted. The project note said this database has `interval`; what it did not
say is that the column is a string, and a subtraction on strings is the error.

This is the number the whole TIER 1.1 question reduces to:
  how long does the instance actually go with NO inbound request?
If that number is under ~900 s everywhere, the instance never sleeps and the 15.56 s
was something else. If it exceeds 900 s, there is a hole and the keep-alive's
interval is the cause.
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
SERVICE = os.environ.get("RENDER_SERVICE_ID", "srv-d9maroe7bikc73adkaug")

SQL = {
    "longest_gap_24h": (
        "WITH t AS (SELECT ts::timestamptz AS t, LAG(ts::timestamptz) OVER "
        "(ORDER BY ts::timestamptz) AS prev FROM request_log "
        "WHERE ts >= '2026-12-16T08:00') "
        "SELECT prev, t, EXTRACT(EPOCH FROM (t - prev)) AS gap_s "
        "FROM t WHERE prev IS NOT NULL ORDER BY gap_s DESC LIMIT 10"),

    "longest_gap_7d": (
        "WITH t AS (SELECT ts::timestamptz AS t, LAG(ts::timestamptz) OVER "
        "(ORDER BY ts::timestamptz) AS prev FROM request_log "
        "WHERE ts >= '2026-12-10T00:00') "
        "SELECT prev, t, EXTRACT(EPOCH FROM (t - prev)) AS gap_s "
        "FROM t WHERE prev IS NOT NULL ORDER BY gap_s DESC LIMIT 10"),

    # the keep-alive's own cadence: the gap between consecutive /health pings from
    # the Render agent specifically. If the loop runs, this is ~600 s, tightly.
    "keepalive_cadence": (
        "WITH t AS (SELECT ts::timestamptz AS t, LAG(ts::timestamptz) OVER "
        "(ORDER BY ts::timestamptz) AS prev FROM request_log "
        "WHERE user_agent = 'Render/1.0' AND path = '/health' "
        "AND ts >= '2026-12-16T00:00') "
        "SELECT prev, t, EXTRACT(EPOCH FROM (t - prev)) AS gap_s "
        "FROM t WHERE prev IS NOT NULL ORDER BY gap_s DESC LIMIT 10"),

    "keepalive_stats": (
        "SELECT COUNT(*) AS pings, MIN(ts) AS first_ts, MAX(ts) AS last_ts "
        "FROM request_log WHERE user_agent = 'Render/1.0' AND path = '/health' "
        "AND ts >= '2026-12-16T00:00'"),

    # the window the buyer's 15.56 s call sat in, in full second resolution
    "the_slow_window": (
        "SELECT ts, source, path, status_code, user_agent FROM request_log "
        "WHERE ts >= '2026-12-17T07:21:00' AND ts <= '2026-12-17T07:26:00' "
        "ORDER BY ts LIMIT 60"),
}


def key():
    with open(os.path.join(ROOT, "secrets", "render_api_key.txt"), encoding="utf-8") as fh:
        return fh.read().strip()


inner = '''
import json, os, psycopg
from psycopg.rows import dict_row
SQL = __SQL__
out = {}
with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row,
                     connect_timeout=20) as conn, conn.cursor() as cur:
    for name, q in SQL.items():
        try:
            cur.execute(q)
            out[name] = [dict(r) for r in cur.fetchall()]
        except Exception as exc:
            conn.rollback()
            out[name] = [{"error": str(exc)[:300]}]
print(json.dumps(out, default=str, separators=(",", ":")))
'''
inner = inner.replace("__SQL__", json.dumps(SQL))
payload = base64.b64encode(inner.encode()).decode()
k = key()
r = requests.post("https://api.render.com/v1/services/%s/jobs" % SERVICE,
                  headers={"Authorization": "Bearer " + k, "Accept": "application/json",
                           "Content-Type": "application/json"},
                  json={"startCommand": "echo %s | base64 -d | python -X utf8 -" % payload},
                  timeout=90)
job = r.json()
jid = (job.get("job") or job).get("id")
if not jid:
    raise SystemExit("job create failed: " + json.dumps(job)[:300])
print("job:", jid, flush=True)

terminal, out = 0, None
for _ in range(60):
    time.sleep(5)
    info = requests.get("https://api.render.com/v1/services/%s/jobs/%s" % (SERVICE, jid),
                        headers={"Authorization": "Bearer " + k}, timeout=60).json()
    j2 = info.get("job") or info
    state = str(j2.get("status") or j2.get("state") or "").lower()
    ll = requests.get("https://api.render.com/v1/logs?ownerId=%s&resource=%s" % (SERVICE, jid),
                      headers={"Authorization": "Bearer " + k}, timeout=60).json()
    entries = ll.get("logs") or ll.get("entries") or [] if isinstance(ll, dict) else ll
    for e in entries:
        line = (e.get("message") or e.get("line") or "") if isinstance(e, dict) else str(e)
        m = re.search(r"(\{.*\})", line, re.S)
        if m and '"longest_gap_24h' in m.group(1):
            out = json.loads(m.group(1))
    if out:
        break
    if state in {"succeeded", "failed", "canceled"}:
        terminal += 1
        if terminal >= 4:
            break

if not out:
    raise SystemExit("no payload from job " + jid)
with open(os.path.join(ROOT, "_gap2.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, indent=1, default=str)
print("wrote _gap2.json")
