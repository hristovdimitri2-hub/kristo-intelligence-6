"""THE CENSUS DELTA -- what changed on this 402 rail between two archived readings.

WHY THIS IS A PRODUCT RATHER THAN A REPORT. **The comparison needs TWO MONTHLY SNAPSHOTS TAKEN FROM
INSIDE THE SERVICE.** *Anyone can read a catalogue today; nobody else has last month's reading of their
own rail, because nobody else counted it and published how.* **The archive is the asset.**

AND THE NUMBER THAT NOBODY ELSE CAN SAY: *"999 agents arrived at this paywall this month, 623 stopped
coming, 871 came back, and three more paid."* **Requests FELL 4% while DISTINCT AGENTS ROSE 25%** --
*less noise, more visitors* -- and that is a sentence one number cannot make and two can.

WHAT IT CANNOT SAY, and this travels with every report because it is the honest limit: **it compares two
snapshots, so anything that happened between them and was captured by NEITHER is invisible.** *An agent
that arrived and left inside November appears in neither file, and no arithmetic on these two documents
can recover it.* **A reader who takes these figures as a full accounting of a month has been misled by
the reader, not by the report.**

REPRODUCIBILITY, which is the point of publishing the method: **a stranger holding the same two archived
files and this script gets the same numbers.** *Nothing here reads the live ledger, the network or an
environment variable.*
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from datetime import datetime, timezone

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

#: The directory the private checkout lands in when the SERVICE builds, and the name
#: `scripts/record_arrival_windows.py` already reads. *Kept identical so the two agree on where
#: the private data is instead of each guessing.*
KRISTO_DATA_DIR = os.environ.get("KRISTO_DATA_DIR", os.path.join(ROOT, "kristo-data"))

#: Where the two archived readings live, in the order they are looked for.
#:
#: ── THE TWO DEPLOYED PATHS COME FIRST, AND THE ORDER IS THE LESSON ──────────────────────────
#:
#: Until 21.12.2026 this list held ONLY the two local paths. **So the route worked on the machine
#: that wrote it and was unable to sell on the deployment**, and the failure was invisible from
#: both ends:
#:
#:   * the Render build command clones the private repository to `./kristo-data`, so on the
#:     service the archive is at `/opt/render/project/src/kristo-data/snapshots/archive` --
#:     *a directory neither candidate named;*
#:   * `/api/v1/demand-census` had worked in production for a month because
#:     `KRISTO_DEMAND_CENSUS_SNAPSHOT` names its file explicitly. **This route was written
#:     without the equivalent, and nothing noticed, because "no archive" and "an archive holding
#:     one reading" produce the same generic refusal.**
#:
#: **The general shape is worth keeping: a path list built by looking at your own machine is a
#: description of your machine.** *Two of these four are true on a laptop and two are true on the
#: service, and a route that is only ever tested where it was written cannot tell which it got.*
#:
#: `KRISTO_CENSUS_ARCHIVE` is the explicit override, the same shape the demand census uses, for a
#: deployment that puts the data somewhere else again.
ARCHIVE_CANDIDATES = [
    os.environ.get("KRISTO_CENSUS_ARCHIVE", ""),
    os.path.join(KRISTO_DATA_DIR, "snapshots", "archive"),
    os.path.join(os.path.dirname(ROOT), "kristo-intelligence-data", "snapshots", "archive"),
    os.path.join(ROOT, "snapshots", "archive"),
]


def find_archive():
    for d in ARCHIVE_CANDIDATES:
        if os.path.isdir(d) and glob.glob(os.path.join(d, "demand_census_*.json")):
            return d
    return None


def load_snapshots(archive, baseline=None, current=None):
    """The two readings, named rather than guessed where possible."""
    files = sorted(glob.glob(os.path.join(archive, "demand_census_*.json")))
    if len(files) < 2:
        raise SystemExit("need at least two archived snapshots; found %d in %s" % (len(files), archive))

    def pick(want):
        if not want:
            return None
        for f in files:
            if want in os.path.basename(f):
                return f
        return None

    base = pick(baseline) or files[0]
    curr = pick(current) or files[-1]
    if base == curr:
        raise SystemExit("the baseline and the current reading are the same file: %s" % base)
    return base, curr, json.load(open(base, encoding="utf-8")), json.load(open(curr, encoding="utf-8"))


def by_agent(doc):
    return {a["user_agent"]: a for a in doc.get("agents") or []}


def delta(base_doc, curr_doc):
    """The three movements, and the totals for both months.

    THE DEFINITIONS ARE THE REPORT, so they are stated rather than implied:
      * NEW      -- present in the current reading, absent from the baseline
      * STOPPED  -- present in the baseline, absent from the current reading
      * RETURNED -- present in BOTH, and this is the only one of the three that is a return rather
                    than an arrival or a departure. **An agent in both files did not go anywhere.**
    """
    b, c = by_agent(base_doc), by_agent(curr_doc)
    new = sorted(set(c) - set(b))
    stopped = sorted(set(b) - set(c))
    returned = sorted(set(b) & set(c))
    return {
        "new": new, "stopped": stopped, "returned": returned,
        "windows": {"baseline": base_doc.get("generated_at"), "current": curr_doc.get("generated_at")},
        "totals": {"baseline": base_doc.get("totals") or {}, "current": curr_doc.get("totals") or {}},
        "payments": {"baseline": base_doc.get("payments") or {}, "current": curr_doc.get("payments") or {}},
        "attempts": {"baseline": base_doc.get("attempts") or {}, "current": curr_doc.get("attempts") or {}},
    }


def build_report(d, base_name, curr_name):
    """The document a subscriber receives. **Every figure carries its window, its denominator and its
    date**, which is the house style and also the thing Sipiteno called the best self-description on
    the market: *a partially-read window cannot simulate a full count.*"""
    bt, ct = d["totals"]["baseline"], d["totals"]["current"]
    bp, cp = d["payments"]["baseline"], d["payments"]["current"]
    ba, ca = d["attempts"]["baseline"], d["attempts"]["current"]

    def pct(was, now):
        try:
            return round((now - was) / was * 100.0, 1) if was else None
        except Exception:
            return None

    return {
        "report": "/api/v1/census-delta",
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "compares": {
            "baseline_file": base_name, "current_file": curr_name,
            "baseline_measured_at": d["windows"]["baseline"],
            "current_measured_at": d["windows"]["current"],
            "note": ("Two archived readings of this service's own ledger. **Everything between them "
                     "that neither reading captured is invisible to this report** -- an agent that "
                     "arrived and left inside one month appears in neither file, and no arithmetic on "
                     "two documents can recover it."),
        },
        "movements": {
            "new_agents": {"value": len(d["new"]), "kind": "minimum",
                           "why": ("agents seen in the current reading and not in the baseline. **A "
                                   "minimum rather than a total:** an agent that arrived and left "
                                   "inside the month was never captured by either reading.")},
            "stopped_agents": {"value": len(d["stopped"]), "kind": "exact",
                               "why": ("agents in the baseline with no trace in the current reading, "
                                       "over that reading's own window")},
            "returned_agents": {"value": len(d["returned"]), "kind": "exact",
                                "why": ("agents present in BOTH readings. This is the only one of the "
                                        "three that is a return rather than an arrival or a departure.")},
            "net_change": {"value": len(d["new"]) - len(d["stopped"]), "kind": "derived",
                           "why": "new minus stopped; not a count of anything measured"},
        },
        "both_months": {
            "requests": {"baseline": bt.get("requests"), "current": ct.get("requests"),
                         "change_pct": pct(bt.get("requests") or 0, ct.get("requests") or 0),
                         "kind": "total", "denominator": "this service's own request_log, 30 days"},
            "distinct_user_agents": {"baseline": bt.get("distinct_user_agents"),
                                     "current": ct.get("distinct_user_agents"),
                                     "change_pct": pct(bt.get("distinct_user_agents") or 0,
                                                       ct.get("distinct_user_agents") or 0),
                                     "kind": "total", "denominator": "distinct strings, not people"},
            "agents_challenged_on_paid_routes": {
                "baseline": bt.get("agents_challenged_on_paid_routes"),
                "current": ct.get("agents_challenged_on_paid_routes"), "kind": "total",
                "denominator": "agents that reached a paid route and were asked to pay"},
            "agents_ever_paid": {"baseline": bt.get("agents_ever_paid"),
                                 "current": ct.get("agents_ever_paid"), "kind": "total",
                                 "denominator": "every payer in the ledger's own retained window"},
            "payments_count": {"baseline": bp.get("count"), "current": cp.get("count"),
                               "kind": "total",
                               "denominator": ("rows in our ledger, WHICH MIXES OUR OWN TEST TRAFFIC "
                                               "WITH CUSTOMERS. A sale is not claimed by this figure.")},
            "payments_total_usdc": {"baseline": bp.get("total_usdc"), "current": cp.get("total_usdc"),
                                    "kind": "total",
                                    "denominator": ("as above -- and not split by payer relationship, "
                                                    "so it must not be quoted as revenue")},
        },
        "method": {
            "source": "two archived demand-census snapshots taken from this service's own ledger",
            "files": [base_name, curr_name],
            "how": ("load both files, index each by `user_agent`, and compare the two key sets: new = "
                    "current-only, stopped = baseline-only, returned = in both. **No network, no "
                    "ledger, no environment variable** -- anyone holding the same two files gets the "
                    "same numbers."),
            "reproduce": "python scripts/census_delta.py --json out.json",
        },
        "cannot_say": [
            "Anything that happened between the two readings and was captured by NEITHER is invisible.",
            "`distinct_user_agents` counts distinct strings, not people: one agent changing its "
            "user-agent mid-month appears as two.",
            "A stopped agent may be a rename rather than a departure, and this report cannot tell the "
            "two apart.",
            "The payment figures are ledger rows and they MIX OUR OWN TEST TRAFFIC WITH CUSTOMERS. "
            "Nothing here is revenue until the payer is known not to be ours.",
            "A month's window and the previous month's may differ in length; each reading states its "
            "own, and they are not normalised to a common period.",
        ],
    }


def render_text(r):
    c, m, b = r["compares"], r["movements"], r["both_months"]
    L = []
    L.append("CENSUS DELTA -- %s" % r["generated_at"])
    L.append("compares  %s  ->  %s" % (c["baseline_measured_at"], c["current_measured_at"]))
    L.append("files     %s  ->  %s" % (c["baseline_file"], c["current_file"]))
    L.append("")
    L.append("MOVEMENTS   (new is a MINIMUM; the other two are exact)")
    for k in ("new_agents", "stopped_agents", "returned_agents", "net_change"):
        v = m[k]
        L.append("   %-18s %6d   %s" % (k, v["value"], v["kind"]))
    L.append("")
    L.append("BOTH MONTHS  %-22s %12s %12s" % ("", "baseline", "current"))
    for k, v in b.items():
        L.append("   %-34s %12s %12s%s" % (
            k, v.get("baseline"), v.get("current"),
            ("   (%+.1f%%)" % v["change_pct"]) if v.get("change_pct") is not None else ""))
    L.append("")
    L.append("WHAT THIS REPORT CANNOT SAY")
    for i, s in enumerate(r["cannot_say"], 1):
        L.append("   %d. %s" % (i, s))
    L.append("")
    L.append("METHOD: %s" % r["method"]["how"])
    return "\n".join(L)


def main() -> int:
    ap = argparse.ArgumentParser(description="What changed on this rail between two archived readings.")
    ap.add_argument("--archive", help="directory holding the archived snapshots")
    ap.add_argument("--baseline", help="substring of the baseline filename, e.g. 2026-11-24")
    ap.add_argument("--current", help="substring of the current filename")
    ap.add_argument("--json", help="write the full report here")
    a = ap.parse_args()

    archive = a.archive or find_archive()
    if not archive:
        print("no archive found; looked in:")
        for d in ARCHIVE_CANDIDATES:
            print("   %s" % d)
        return 2

    base_f, curr_f, base_doc, curr_doc = load_snapshots(archive, a.baseline, a.current)
    d = delta(base_doc, curr_doc)
    report = build_report(d, os.path.basename(base_f), os.path.basename(curr_f))

    print("archive: %s" % archive)
    print(render_text(report))

    if a.json:
        with open(a.json, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(report, fh, indent=1)
        print("\nwrote %s" % a.json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
