"""A WRITER for the two numbers in docs/INDEX.md that describe HANDOVER.md.

WHY THIS EXISTS, and it is the lesson of `f759ff8` made into a tool. That commit's CI failed on:

    E   the threshold is 576 lines below the file; it is meant to be a floor, not a snapshot
    E   assert (23876 - 23300) <= 500

**The INDEX carried TWO numbers about one file -- the exact line count (23,876, correct) and a
staleness floor ("over 23 300 lines") -- and the commit updated only the first.** *The guard checks
both, which is why it caught the omission; but nothing MOVED the floor, so it was moved by hand
three times in one session, each time only after a test failed.*

`scripts/bump_suite_count.py` is the precedent and states the principle in its own docstring:
*"It COLLECTS the real count from pytest rather than trusting an argument, so the number cannot be
typed wrong."* **This is the same writer for the other two numbers.**

USAGE
    python scripts/bump_index_linecount.py            # report the drift, change nothing
    python scripts/bump_index_linecount.py --write    # set both numbers from HANDOVER.md

The floor is set to `lines - FLOOR_MARGIN`, and the margin is well inside the guard's 500 so that
an edit which does not re-run this writer still passes. *A writer that leaves no slack turns every
subsequent edit into a CI failure, which is how a guard gets deleted.*
"""
import io
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HANDOVER = os.path.join(ROOT, "HANDOVER.md")
INDEX = os.path.join(ROOT, "docs", "INDEX.md")

#: The floor sits this far below the real length. The guard allows 500, so 300 leaves ~200 lines
#: of slack -- about two sections -- before a forgotten run breaks CI.
FLOOR_MARGIN = 300


def facts():
    with io.open(HANDOVER, encoding="utf-8") as fh:
        text = fh.read()
    return text.count("\n") + 1


def main() -> int:
    write = "--write" in sys.argv
    lines = facts()

    with io.open(INDEX, encoding="utf-8") as fh:
        text = fh.read()

    m_count = re.search(r"chronological record, ([\d,]+) lines", text)
    m_floor = re.search(r"must be \*\*over ([\d\s]+) lines\*\*", text)
    if not m_count or not m_floor:
        print("could not find both numbers in docs/INDEX.md")
        return 2

    stated = int(m_count.group(1).replace(",", ""))
    floor = int(m_floor.group(1).replace(" ", "").replace(",", ""))
    want_floor = lines - FLOOR_MARGIN

    print("HANDOVER.md            : %d lines" % lines)
    print("  INDEX line count     : %d  %s" % (stated, "ok" if stated == lines else "STALE"))
    print("  INDEX staleness floor: %d  %s (%d below the file; guard allows 500)"
          % (floor, "ok" if 0 <= lines - floor <= 500 else "OUT OF RANGE", lines - floor))
    print("  floor this writer sets: %d" % want_floor)

    if stated == lines and floor == want_floor:
        print("\nnothing to do")
        return 0
    if not write:
        print("\ndrift found -- re-run with --write to fix it")
        return 1

    text = text[:m_count.start(1)] + "{:,}".format(lines) + text[m_count.end(1):]
    m_floor = re.search(r"must be \*\*over ([\d\s]+) lines\*\*", text)
    text = (text[:m_floor.start(1)]
            + "{:,}".format(want_floor).replace(",", " ")
            + text[m_floor.end(1):])
    with io.open(INDEX, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    print("\nwrote docs/INDEX.md: %d lines, floor %d" % (lines, want_floor))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
