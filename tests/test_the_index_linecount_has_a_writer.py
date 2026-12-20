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


def test_the_pointer_names_the_repository_the_length_and_the_date():
    """THE GUARD, for the shape the file now has. A pointer missing any of the three is not one."""
    text = open(INDEX, encoding="utf-8").read()
    assert "kristo-intelligence-data" in text, (
        "docs/INDEX.md no longer names the private repository that holds the record -- a pointer "
        "that does not say where the record is, is not a pointer")
    assert re.search(r"\*\*[\d,]+ lines\*\*", text), (
        "docs/INDEX.md no longer states the RECORD's length, so a reader cannot tell how much "
        "they are not holding")
    assert re.search(r"20\d\d-\d\d-\d\d", text), (
        "docs/INDEX.md no longer states when the record moved, so an auditor cannot date the copy")


def test_the_pointer_length_is_the_file_length():
    """The one clause a script can verify by itself: the pointer states its own size, and it is true."""
    text = open(INDEX, encoding="utf-8").read()
    match = re.search(r"The pointer itself is \*\*(\d+) lines\*\*", text)
    assert match, "docs/INDEX.md no longer states the pointer's own length"
    lines = open(HANDOVER, encoding="utf-8").read().count("\n") + 1
    assert int(match.group(1)) == lines, (
        "docs/INDEX.md says the pointer is %s lines and the file has %d" % (match.group(1), lines))


def test_the_record_length_is_plausible_and_not_the_pointer_length():
    """Two numbers about two files, and a document that carries the same one twice is the defect.

    *The record is long and the pointer is short; if they ever match, one of them is about the
    wrong file.*
    """
    text = open(INDEX, encoding="utf-8").read()
    record = re.search(r"--\s*\n?\s*\*\*([\d,]+) lines\*\*", text)
    pointer = re.search(r"The pointer itself is \*\*(\d+) lines\*\*", text)
    assert record, "docs/INDEX.md no longer states the record's length"
    assert pointer, "docs/INDEX.md no longer states the pointer's length"
    record_n = int(record.group(1).replace(",", ""))
    pointer_n = int(pointer.group(1))
    assert record_n >= 1000, (
        "the stated record length is %d, which is not plausible for a 24,000-line record" % record_n)
    assert record_n != pointer_n, (
        "the record and the pointer are stated as the same length, so one of them is about the "
        "wrong file")
