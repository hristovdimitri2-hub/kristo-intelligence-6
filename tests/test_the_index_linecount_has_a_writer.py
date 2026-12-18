"""The INDEX line count and its floor have a WRITER, and it must stay the only one.

WHY THIS EXISTS. CI failed on `f759ff8` with:

    E   the threshold is 576 lines below the file; it is meant to be a floor, not a snapshot
    E   assert (23876 - 23300) <= 500

`docs/INDEX.md` carries TWO numbers about `HANDOVER.md` -- the exact line count and a staleness
floor -- and that commit updated only the first. **The guard checked both, which is why it caught
the omission; but nothing MOVED the floor, so it was moved by hand three times in one session,
each time only after a test had already failed.**

`scripts/bump_suite_count.py` is the precedent and states the principle: *"It COLLECTS the real
count from pytest rather than trusting an argument, so the number cannot be typed wrong."*
`scripts/bump_index_linecount.py` is the same writer for these two numbers, and these tests keep
it honest: it must AGREE with the file, and the margin it leaves must be inside the guard's limit.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "docs", "INDEX.md")
HANDOVER = os.path.join(ROOT, "HANDOVER.md")


def test_the_writer_reports_no_drift():
    """If this fails, run: python scripts/bump_index_linecount.py --write

    A writer that is not run is a writer that does not exist, so its own check runs in the suite
    rather than in somebody's memory.
    """
    r = subprocess.run([sys.executable, "scripts/bump_index_linecount.py"],
                       cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, (
        "docs/INDEX.md has drifted from HANDOVER.md -- run "
        "`python scripts/bump_index_linecount.py --write`:\n%s" % (r.stdout or ""))


def test_the_writer_leaves_slack_inside_the_guards_limit():
    """A writer that leaves no slack turns every later edit into a CI failure.

    *That is how a guard gets deleted rather than obeyed*, so the margin it sets must sit well
    inside the 500 the staleness guard allows.
    """
    text = open(INDEX, encoding="utf-8").read()
    floor = int(re.search(r"must be \*\*over ([\d\s]+) lines\*\*", text)
                .group(1).replace(" ", "").replace(",", ""))
    lines = open(HANDOVER, encoding="utf-8").read().count("\n") + 1
    slack = lines - floor
    assert 0 <= slack <= 500, "the floor is outside the guard's own range (%d)" % slack
    assert slack >= 100, (
        "the floor leaves only %d lines of slack, so the next section written will fail CI "
        "before anybody remembers to run the writer" % slack)


def test_both_numbers_are_present_and_distinct():
    """Two numbers about one file, and a document that carries only one is the defect.

    *The exact count must equal the file; the floor must merely be near it.* If they ever become
    the same number, one of them has stopped doing its job.
    """
    text = open(INDEX, encoding="utf-8").read()
    count = re.search(r"chronological record, ([\d,]+) lines", text)
    floor = re.search(r"must be \*\*over ([\d\s]+) lines\*\*", text)
    assert count, "docs/INDEX.md no longer states the exact line count"
    assert floor, "docs/INDEX.md no longer states the staleness floor"
    assert count.group(1) != floor.group(1), (
        "the count and the floor are the same number, so one of them has stopped working")
