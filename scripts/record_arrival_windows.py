"""Record one crawler-arrival measurement, dated, with the window it came from.

WHY THIS EXISTS. Four indexes and monitors crawl this service and publish a
number for us. Checking that number before quoting it back turned up the same
defect three times over — **one fact, several places, no date**:

    x402station   199,669  (HANDOVER:15337)  and  92,468  (OPENBOT_AND_AGENTCORE:125)
    Agent402      151,318  /  115,162  /  114,896   — three figures, three dates,
                                                      none of them stated

Each of those was true when it was measured and none of them says when. So no
letter is written against a number that cannot be defended, and this script is
what makes a number defensible: it reads the demand-census document — which
already carries a MEASURED window, computed from the rows actually found rather
than assumed — and writes a dated snapshot in which **every row repeats the
window it belongs to**, so a row lifted out of the file on its own is still a
number with a date.

    python scripts/record_arrival_windows.py                    # newest census
    python scripts/record_arrival_windows.py --census <path> --out <path>
    python scripts/record_arrival_windows.py --print

WHY A CRAWLER IS A LIST OF USER-AGENT STRINGS. "Agent402" is not one user agent
here, it is five — `Agent402/1.0`, `Agent402-Probe/1.0`, `Agent402-Crawler/1.0`,
`agent402-live/1`, `agent402-runner` — and that is precisely how one operator came
to have three published figures. The snapshot therefore prints EVERY matched
string with its own count beside the sum, so a reader can add it up rather than
trust it. A family is only ever as complete as the strings listed for it, and the
file says so out loud in `unmatched_top` rather than pretending otherwise.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# THE CENSUS IS PRIVATE DATA NOW (19.12.2026). It is not in this repository, and where it lives
# is decided by whoever runs this -- *a path baked into a script is a path that is wrong on every
# machine but one.*
DEFAULT_CENSUS = os.path.join(
    os.environ.get("KRISTO_DATA_DIR", os.path.join(ROOT, "kristo-data")),
    "snapshots", "demand_census.json")

#: Crawler name -> the user-agent substrings that belong to it, matched
#: case-insensitively. EXTEND THIS RATHER THAN EDITING A NUMBER: a family that is
#: missing a string under-reports, and the under-report is invisible unless the
#: string is looked for. `unmatched_top` in the output is how you find the next one.
FAMILIES = (
    ("Agent402", ("agent402",)),
    ("x402station", ("x402station",)),
    ("CarbonMonitor", ("carbonmonitor",)),
    ("x402-list-monitor", ("x402-list-monitor",)),
)

#: How many unmatched agents to publish, so a family's incompleteness is visible.
UNMATCHED_TOP = 15


def _sha256(path: str) -> str:
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def _arrivals(row: dict) -> int:
    """The one field that is a count of arrivals, whatever the producer calls it."""
    for key in ("requests", "arrivals", "n", "count", "hits"):
        value = row.get(key)
        if isinstance(value, int):
            return value
    return 0


def _user_agent(row: dict) -> str:
    return str(row.get("user_agent") or row.get("agent") or "")


def build(census: dict, measured_at: str, source: dict) -> dict:
    """The dated snapshot: one row per crawler, each carrying the window."""
    window = ((census.get("window") or {}).get("requests") or {})
    window_start = window.get("first_ts")
    window_end = window.get("last_ts")
    window_days = window.get("days")
    agents = census.get("agents") or []

    crawlers = []
    claimed = set()
    for name, needles in FAMILIES:
        matched = []
        for row in agents:
            ua = _user_agent(row)
            if any(needle in ua.lower() for needle in needles):
                claimed.add(id(row))
                matched.append({
                    "user_agent": ua,
                    "arrivals": _arrivals(row),
                    "challenged": row.get("challenged"),
                    "delivered": row.get("delivered"),
                    "ever_paid": bool(row.get("ever_paid")),
                    "first_seen": row.get("first_seen"),
                    "last_seen": row.get("last_seen"),
                })
        matched.sort(key=lambda r: r["arrivals"], reverse=True)
        crawlers.append({
            "crawler": name,
            # THE WINDOW IS REPEATED ON EVERY ROW ON PURPOSE: a row quoted out of
            # this file must still say which window it measured.
            "window_start": window_start,
            "window_end": window_end,
            "measured_at": measured_at,
            "arrivals": sum(r["arrivals"] for r in matched),
            "challenged": sum(r["challenged"] or 0 for r in matched),
            "delivered": sum(r["delivered"] or 0 for r in matched),
            "ever_paid": any(r["ever_paid"] for r in matched),
            "user_agent_count": len(matched),
            "user_agents": matched,
            # An empty family is not "no arrivals", it is "no string in FAMILIES
            # matched a row" — a different claim, and the one that keeps a letter
            # from opening with a zero that is really a typo.
            "matched": bool(matched),
        })

    unmatched = sorted(({"user_agent": _user_agent(r), "arrivals": _arrivals(r)}
                        for r in agents if id(r) not in claimed),
                       key=lambda r: r["arrivals"], reverse=True)
    return {
        "measured_at": measured_at,
        "window_start": window_start,
        "window_end": window_end,
        "window_days": window_days,
        "source": source,
        "note": ("Every arrivals figure is the number of request_log rows for the "
                 "user-agent strings listed beneath it, over the ONE window stated "
                 "on this row. A figure without this window is not comparable with "
                 "any other figure for the same crawler."),
        "crawlers": crawlers,
        "unmatched_top": unmatched[:UNMATCHED_TOP],
    }


def main_cli(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--census", default=DEFAULT_CENSUS,
                        help="the demand-census document to read (default %s)"
                             % os.path.relpath(DEFAULT_CENSUS, ROOT))
    parser.add_argument("--out", default="",
                        help="where to write the snapshot; default is "
                             "snapshots/arrivals_<today>.json")
    parser.add_argument("--print", dest="show", action="store_true",
                        help="print the snapshot as well")
    args = parser.parse_args(argv)

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if not os.path.exists(args.census):
        raise SystemExit(
            "no census document at %s — take one with "
            "python scripts/build_demand_census.py" % args.census)
    with open(args.census, encoding="utf-8") as handle:
        census = json.load(handle)

    now = datetime.now(timezone.utc)
    measured_at = now.isoformat(timespec="seconds")
    source = {
        "document": os.path.relpath(os.path.abspath(args.census), ROOT).replace(
            os.sep, "/"),
        "generated_at": census.get("generated_at"),
        "sha256": _sha256(args.census),
    }
    document = build(census, measured_at, source)

    out = args.out or os.path.join(
        ROOT, "snapshots", "arrivals_%s.json" % now.date().isoformat())
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    # newline="\n" and explicit UTF-8, like the census: this file is compared
    # byte-for-byte by a test, not read by a person.
    with open(out, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(document, handle, ensure_ascii=False, indent=2, sort_keys=False)
        handle.write("\n")

    print("wrote %s" % os.path.relpath(out, ROOT))
    print("  window : %s -> %s (%s days)"
          % (document["window_start"], document["window_end"],
             document["window_days"]))
    print("  source : %s (sha256 %s)" % (source["document"], source["sha256"][:16]))
    for row in document["crawlers"]:
        print("  %-20s %8d arrivals over %d user-agent string(s)%s"
              % (row["crawler"], row["arrivals"], row["user_agent_count"],
                 "" if row["matched"] else "   <-- NO STRING MATCHED"))
    if args.show:
        print(json.dumps(document, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main_cli())
