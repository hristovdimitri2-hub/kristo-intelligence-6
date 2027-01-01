"""Sample the database WHILE a deploy boots, to name the holder of the 302-second wedge.

*Measured twice on 01.01.2027: every deploy leaves the service `degraded` for 302 seconds — `database.ready:
false`, writes refused — and then it clears by itself. Two candidates were already ruled out by reading
(connections 8 of 103; nothing blocked four minutes in), so the answer has to come from the first ninety
seconds, which is a window nobody has looked at yet.*

*This runs with the store's own rules in mind: **every statement is a SELECT**, it is read-only, and it polls
the server's view rather than the application's.*

Run it BEFORE triggering a deploy, then push: python scripts/watch_the_boot_window.py
"""
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(r"C:\Users\AlienWare\Desktop\проекти\kristo-intelligence-6")
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import build_demand_census as census  # noqa: E402

QUERIES = {
    "activity": ("SELECT pid, state, wait_event_type, wait_event, "
                 "round(extract(epoch from (now() - query_start))::numeric, 1) AS running_s, "
                 "round(extract(epoch from (now() - xact_start))::numeric, 1) AS xact_s, "
                 "left(regexp_replace(query, '\\s+', ' ', 'g'), 110) AS query "
                 "FROM pg_stat_activity WHERE datname = current_database() "
                 "AND state <> 'idle' ORDER BY query_start NULLS LAST LIMIT 12"),
    "counts": ("SELECT count(*) AS sessions, "
               "count(*) FILTER (WHERE state = 'active') AS active, "
               "count(*) FILTER (WHERE wait_event_type = 'Lock') AS lock_waiters, "
               "count(*) FILTER (WHERE state = 'idle in transaction') AS idle_in_txn "
               "FROM pg_stat_activity WHERE datname = current_database()"),
}

DEADLINE = time.time() + 330


def main() -> int:
    while time.time() < DEADLINE:
        stamp = time.strftime("%H:%M:%S")
        try:
            out = census._db(QUERIES)
        except BaseException as exc:                            # noqa: BLE001
            print("%s  probe failed: %s: %s" % (stamp, type(exc).__name__, exc), flush=True)
            continue
        counts = out.get("counts")
        rows = out.get("activity") or []
        print("%s  %s" % (stamp, json.dumps(counts, default=str)[:150]), flush=True)
        for row in rows:
            if not isinstance(row, dict):
                continue
            print("      pid=%-9s %-8s wait=%-10s run=%-7s %s"
                  % (row.get("pid"), row.get("state"),
                     "%s/%s" % (row.get("wait_event_type"), row.get("wait_event")),
                     row.get("running_s"), (row.get("query") or "")[:100]), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
