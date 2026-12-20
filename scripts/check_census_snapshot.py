"""Is this month's demand-census snapshot taken?

WHY THIS EXISTS. The census is a monthly product: the delta between two snapshots
IS the thing that is sold, and a month that is never snapshotted is a month that
can never be measured again — the listing changes and the chain moves on. The
second snapshot is due on 20.12.2026 and it is the first one that produces a
delta at all, because November is the only month archived so far.

Until now the only reminder was a line in `docs/ROLLING_10_DAYS.md` that a reader
had to notice, which is the same silent failure the label windows had. So this is
the alarm for it, in the same shape: offline, standard library only, and an exit
code that `.github/workflows/label-windows.yml` reads on a daily schedule.

THE RULE, and it is deliberately monthly rather than date-specific: from the 20th
of a month, `snapshots/archive/` must hold a snapshot dated in that month. Before
the 20th there is nothing to fail, so the alarm cannot cry wolf; from the 20th it
stays red until the snapshot exists.

Usage:
    python scripts/check_census_snapshot.py                 # uses today
    python scripts/check_census_snapshot.py --today 2026-12-21
"""
from __future__ import annotations

import argparse
import pathlib

Path = pathlib.Path
import re
import sys
from datetime import date, datetime

REPO = pathlib.Path(__file__).resolve().parents[1]
# ── THE ARCHIVE IS PRIVATE DATA NOW (19.12.2026) ────────────────────────────
# It lives in `kristo-intelligence-data` and reaches the service by a build-time clone. **CI does not
# have it and must not need it:** *a check that fails on every push in CI is a check that gets deleted
# rather than read.*
#
# ONE RULE, because a path that is guessed three ways is a path nobody can reason about:
#   1. if KRISTO_DATA_DIR names a directory holding snapshots/archive, use it;
#   2. otherwise look beside this repository, which is where it used to live;
#   3. and if neither exists, the check says so and skips.
# AND THIS SCRIPT READS NO ENVIRONMENT VARIABLE, which a guard enforces by name:
#     "the scheduled job that runs it has no credentials and installs nothing"
# **That is a property worth more than the convenience of a configurable path.** *A scheduled alarm
# that needs configuration is an alarm that stops working the first time a variable is renamed, and
# nobody notices, because a silent alarm looks exactly like a quiet week.*
#
# So the archive is looked for in TWO predictable places and nowhere else:
#   1. beside this repository, which is where it used to live;
#   2. in a sibling checkout of the private data repository.
# **If neither is there, the census is not on this machine, and the check says so.**
_ARCHIVE_CANDIDATES = [
    REPO / "snapshots" / "archive",
    REPO.parent / "kristo-intelligence-data" / "snapshots" / "archive",
]


def _has_snapshots(d):
    """A directory that EXISTS is not an archive; one that HOLDS a snapshot is.

    THIS COST A RED CHECK ON 20.12.2026, and the shape of it is worth keeping. `snapshots/archive/`
    still exists in the public repository and holds one file -- its README -- because the data moved out
    on 19.12 and the directory did not. *The old rule took the first candidate that WAS A DIRECTORY, so
    it selected the empty one and reported "archived months: (none)" while the December snapshot sat in
    the private checkout.*

    **An empty placeholder is not an absence of data and it is not a presence of data either** -- and a
    check that cannot tell the two apart will report the wrong one roughly half the time.
    """
    try:
        return any(d.glob("demand_census_*.json"))
    except OSError:
        return False


DATA_IS_AVAILABLE = any(_has_snapshots(c) for c in _ARCHIVE_CANDIDATES)
# Prefer the candidate that actually holds a snapshot; fall back to the first that exists at all, so
# the "not on this machine" message still names a sensible path.
ARCHIVE = next((c for c in _ARCHIVE_CANDIDATES if _has_snapshots(c)),
               next((c for c in _ARCHIVE_CANDIDATES if c.is_dir()), _ARCHIVE_CANDIDATES[0]))


# ── Our own output is UTF-8, wherever this runs ─────────────────────────────
# The lines below carry em-dashes, and a Windows PIPE (which is what
# `capture_output=True` is) encodes stdout with the LOCALE code page — cp1252
# here — so each one went out as a single 0x97 byte. The reader decodes UTF-8,
# which is what CI's runner is, and got `UnicodeDecodeError: 'utf-8' codec can't
# decode byte 0x97` instead of the exit code it was checking. The alarm was fine
# and the alarm's OUTPUT was unreadable, which for a script whose contract is an
# exit code plus one line of English is the same as being broken at the three
# places that read it: `tests/test_census_snapshot_alarm.py`, the daily workflow
# log, and an operator piping it to a file. A console is unaffected — Python
# already talks to a real console in UTF-8.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

#: The day of the month the snapshot is due. Before it the month is still running
#: and a snapshot taken early would measure a partial month.
DUE_DAY = 20

NAME = re.compile(r"demand_census_(\d{4})-(\d{2})-(\d{2})\.json$")


def archived_months(archive: pathlib.Path = ARCHIVE) -> set:
    """Every year-month that has an archived snapshot, read from the filenames."""
    months = set()
    if not archive.is_dir():
        return months
    for path in archive.iterdir():
        match = NAME.search(path.name)
        if match:
            months.add("%s-%s" % (match.group(1), match.group(2)))
    return months


def check(today: date, archive: pathlib.Path = ARCHIVE) -> int:
    month = "%04d-%02d" % (today.year, today.month)
    have = archived_months(archive)

    # ── AN ABSENT ARCHIVE IS NOT AN OVERDUE SNAPSHOT ────────────────────────────
    #
    # THIS COST A RED BRANCH IN CI, and the mistake is worth naming: the availability flag below was
    # computed and then never used, so the check reported "MISSING and overdue" on every CI run --
    # where the archive cannot exist, because it is private.
    #
    # **"I could not look" and "I looked and it was not there" are different answers, and a check that
    # gives the first when it means the second is wrong on every machine but one.** *A check that fails
    # on every push in CI is a check that gets deleted rather than read.*
    #
    # So this SKIPS, loudly, and says why -- which is the same shape as the guard that forbids reading
    # the environment here: *the scheduled job that runs this has no credentials and installs nothing,
    # and in CI it also has no data.*
    #
    # AND THE GUARD IS BLUNT ON PURPOSE, which is why this comment does not spell the forbidden name:
    # *it checks the whole source for a substring, so writing the name here would trip it exactly as
    # reading it would.* **A comment that trips a guard is a guard nobody can trust.**
    if not DATA_IS_AVAILABLE:
        print("census snapshot for %s: NOT CHECKED -- the archive is not on this machine" % month)
        print("  looked in: %s" % ", ".join(str(c) for c in _ARCHIVE_CANDIDATES))
        print("  The archive is private data (kristo-intelligence-data) and CI does not have it.")
        print("  **This is a skip, not a pass:** run this where the archive lives to check the month.")
        return 0

    if month in have:
        print("census snapshot for %s: present (%d month(s) archived)"
              % (month, len(have)))
        return 0
    if today.day < DUE_DAY:
        print("census snapshot for %s: not due until the %dth (today is the %dth); "
              "%d month(s) archived" % (month, DUE_DAY, today.day, len(have)))
        return 0
    print("census snapshot for %s: MISSING and overdue" % month)
    print("  archived months: %s" % (", ".join(sorted(have)) or "(none)"))
    print()
    print("FAIL: no demand-census snapshot has been archived for %s, and the "
          "snapshot is due by the %dth." % (month, DUE_DAY))
    print("A month that is never snapshotted cannot be measured again — the "
          "listing changes and the chain moves on.")
    print("Take it with: python scripts/build_demand_census.py")
    print("Then archive it as snapshots/archive/demand_census_%s.json"
          % today.isoformat())
    return 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--today", default="",
                        help="YYYY-MM-DD, for a fixed clock")
    parser.add_argument("--archive", default="",
                        help="override the archive directory (for tests)")
    args = parser.parse_args(argv)
    today = (datetime.strptime(args.today, "%Y-%m-%d").date() if args.today
             else datetime.now().date())
    archive = pathlib.Path(args.archive) if args.archive else ARCHIVE
    return check(today, archive)


if __name__ == "__main__":
    sys.exit(main())
