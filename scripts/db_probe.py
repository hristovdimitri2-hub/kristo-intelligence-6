"""Does the job mechanism work at all? One trivial query, no regex, no escaping."""
import os
import sys

REPO = r"C:\Users\AlienWare\Desktop\проекти\kristo-intelligence-6"
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "scripts"))

import inbound_traffic_audit as audit  # noqa: E402

for label, query in (
    ("count sessions", "SELECT count(*) AS n FROM pg_stat_activity"),
    ("our sessions", "SELECT count(*) AS n FROM pg_stat_activity WHERE backend_type = 'client backend'"),
):
    print("---", label, flush=True)
    try:
        rows = audit._db(query)
    except Exception as exc:                                        # noqa: BLE001
        print("   failed:", str(exc)[:160])
        continue
    print("   returned:", str(rows)[:300])
