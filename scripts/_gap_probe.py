"""H1/H2/H3 settled with data.

H1 (the loop does not start in production) -- quantity 593,393 Render/1.0 requests over
30 days is 19,780 a day, which is a request every 4.4 s. A 600 s keep-alive cannot
produce that alone, so Render/1.0 is not only our loop. That must be split before any
conclusion, or the evidence proves the wrong thing.

The decisive question is narrower than "is it running": it is WHAT THE GAP LOOKED LIKE
around 07:23 UTC on 17.12, when the buyer's first paid call took 15.56 s.

SQL that answers it directly, and it is a SELECT:
  1. every request in the 20 minutes around the 15.56 s call, with path and status;
  2. the distinct minute-buckets over the last 24 h, so a sleep window is a HOLE;
  3. the longest gap between consecutive requests in the last 24 h -- that number is
     the answer to "how long does the instance actually go untouched".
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
    # 1. the window around the buyer's slow call, minute by minute
    "around_the_slow_call": (
        "SELECT substr(ts,1,16) AS minute, source, COUNT(*) AS n, "
        "COUNT(DISTINCT user_agent) AS agents "
        "FROM request_log WHERE ts >= '2026-12-17T06:55' AND ts <= '2026-12-17T07:35' "
        "GROUP BY 1,2 ORDER BY 1"),

    # 2. what the keep-alive's own agent looks like, split from the platform's
    "render_agent_by_path": (
        "SELECT path, COUNT(*) AS n, MIN(ts) AS first_ts, MAX(ts) AS last_ts "
        "FROM request_log WHERE user_agent = 'Render/1.0' "
        "GROUP BY 1 ORDER BY 2 DESC LIMIT 15"),

    # 3. THE NUMBER THAT ANSWERS IT: the longest gap with no inbound traffic, 24 h
    "longest_gap_24h": (
        "WITH t AS (SELECT ts, LAG(ts) OVER (ORDER BY ts) AS prev FROM request_log "
        "WHERE ts >= '2026-12-16T08:00') "
        "SELECT prev, ts, EXTRACT(EPOCH FROM (ts - prev)) AS gap_seconds "
        "FROM t WHERE prev IS NOT NULL ORDER BY gap_seconds DESC LIMIT 12"),

    # 4. the same gap in the last 6 h, which is what the buyer's window sat in
    "longest_gap_6h": (
        "WITH t AS (SELECT ts, LAG(ts) OVER (ORDER BY ts) AS prev FROM request_log "
        "WHERE ts >= '2026-12-17T02:30') "
        "SELECT prev, ts, EXTRACT(EPOCH FROM (ts - prev)) AS gap_seconds "
        "FROM t WHERE prev IS NOT NULL ORDER BY gap_seconds DESC LIMIT 12"),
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

terminal = 0
out = None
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
        if m and '"longest_gap' in m.group(1):
            out = json.loads(m.group(1))
    if out:
        break
    if state in {"succeeded", "failed", "canceled"}:
        terminal += 1
        if terminal >= 4:
            break

if not out:
    raise SystemExit("no payload from job " + jid)

with open(os.path.join(ROOT, "_gap_report.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, indent=1, default=str)
print("wrote _gap_report.json")
