"""Who is holding the database, and for how long — measured from Postgres itself.

**The number this produces is the reason to do B before A.** *The external audit says the producers share one
connection with the web process and that the crash came from there; the traceback just now says a query timed
out at sixty seconds.* **Neither gives a figure.** `pg_stat_activity` does: every session, its state, how long
its current statement has been running, and what it is waiting on.

**Read-only, and it uses the audit script's own `_db` helper so nothing new touches production.** *If the query
itself times out, that is the measurement too.*
"""
import os
import sys

REPO = r"C:\Users\AlienWare\Desktop\проекти\kristo-intelligence-6"
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "scripts"))

import inbound_traffic_audit as audit  # noqa: E402

QUERY = """
SELECT pid,
       usename,
       application_name,
       state,
       wait_event_type,
       wait_event,
       now() - query_start                       AS running_for,
       now() - state_change                      AS in_state_for,
       left(regexp_replace(query, '\\s+', ' ', 'g'), 110) AS statement
FROM pg_stat_activity
WHERE backend_type = 'client backend'
ORDER BY query_start ASC NULLS LAST
"""

print("asking Postgres who is connected and for how long…", flush=True)
try:
    rows = audit._db(QUERY)
except Exception as exc:                                            # noqa: BLE001
    print("the query itself failed:", str(exc)[:200])
    raise SystemExit(0)

print("sessions:", len(rows) if isinstance(rows, list) else rows)
for row in (rows if isinstance(rows, list) else [])[:14]:
    values = list(row) if not isinstance(row, dict) else [
        row.get("pid"), row.get("usename"), row.get("application_name"), row.get("state"),
        row.get("wait_event_type"), row.get("wait_event"), row.get("running_for"),
        row.get("in_state_for"), row.get("statement")]
    print("   pid=%-8s app=%-22s state=%-12s wait=%-14s running=%-14s in_state=%-14s %s"
          % (str(values[0])[:8], str(values[2])[:22], str(values[3])[:12],
             str(values[4])[:14], str(values[6])[:14], str(values[7])[:14], str(values[8])[:70]))
