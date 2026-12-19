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

#: The floor sits this far below the real length when the script has to SET it. The guard allows 500,
#: so 300 leaves ~200 lines of slack -- about two sections -- before a forgotten run breaks CI.
FLOOR_MARGIN = 300

#: ...AND THESE TWO ARE THE GUARD'S OWN BOUNDS, which is what the script must respect rather than
#: FLOOR_MARGIN alone. *A floor anywhere in this band is valid and is left untouched* -- see the long
#: note in main(). The minimum mirrors `test_the_index_linecount_has_a_writer`'s 100-line slack rule.
FLOOR_SLACK_MAX = 500
FLOOR_SLACK_MIN = 100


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

    # ── THE FLOOR IS A FLOOR, AND DEMANDING EXACTNESS ON IT COST SEVEN RED COMMITS ──────────────
    #
    # MEASURED 19.12.2026. This script used to require `floor == lines - 300` and call anything else
    # "drift", so the guard `test_the_writer_reports_no_drift` FAILED whenever the floor had been set
    # by hand to any other value inside the guard's own range. **Seven of the last eight commits were
    # red on exactly this, and the commit messages admit it: "the linecount writer, run late".**
    #
    # A floor of 24,500 against a 24,670-line file is 170 below and PERFECTLY VALID -- the guard
    # allows 500. *The script was treating a tolerant number as an exact one, which is the same defect
    # this project keeps finding in other people's documents.*
    #
    # So the rule is now the guard's own rule, stated once:
    #   the COUNT must equal the file, because an exact number has to be exact;
    #   the FLOOR must merely be inside [lines - 500, lines - 100], and is left alone when it is.
    # **The script only rewrites what is actually wrong.** *A writer that rewrites a correct value is
    # a writer that will disagree with a human who set it deliberately.*
    floor_ok = FLOOR_SLACK_MIN <= (lines - floor) <= FLOOR_SLACK_MAX
    count_ok = stated == lines

    print("HANDOVER.md            : %d lines" % lines)
    print("  INDEX line count     : %d  %s" % (stated, "ok" if count_ok else "STALE"))
    print("  INDEX staleness floor: %d  %s (%d below the file; guard allows %d)"
          % (floor, "ok" if floor_ok else "OUT OF RANGE", lines - floor, FLOOR_SLACK_MAX))
    print("  floor this writer would set: %d%s"
          % (want_floor, "" if not floor_ok else "  (not needed: the current one is valid)"))

    if count_ok and floor_ok:
        print("\nnothing to do")
        return 0
    if not write:
        print("\ndrift found -- re-run with --write to fix it")
        return 1

    if not count_ok:
        text = text[:m_count.start(1)] + "{:,}".format(lines) + text[m_count.end(1):]
    if not floor_ok:
        m_floor = re.search(r"must be \*\*over ([\d\s]+) lines\*\*", text)
        text = (text[:m_floor.start(1)]
                + "{:,}".format(want_floor).replace(",", " ")
                + text[m_floor.end(1):])
    with io.open(INDEX, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    print("\nwrote docs/INDEX.md: count %d%s, floor %d%s"
          % (lines, "" if not count_ok else " (unchanged)",
             floor if floor_ok else want_floor, "" if not floor_ok else " (unchanged)"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
