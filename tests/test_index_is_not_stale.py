# -*- coding: utf-8 -*-
"""`docs/INDEX.md` must not be able to go stale without a test going red.

WHY THIS FILE EXISTS. `docs/INDEX.md` opens by telling an external auditor how to check
whether their copy is live, and the check it gave them was:

    "HANDOVER.md must be over 8 400 lines and must reach §135."

Measured 02.12.2026: the live file is **16,892 lines reaching §EK**. **So the guard
certified a copy 8,400 lines and ninety sections out of date** — and it is the guard
`docs/INDEX.md` blames, four lines earlier, for *"three independent audits so far were
performed against stale copies"*. The instrument that was supposed to catch stale copies
was itself stale, and the same file also carried `1 415 tests` against 1,788 and
`chronological record, 4300+ lines` against 16,892 — **one fact in three places.**

The fix is the project's own principle, applied to prose: **derive it, and fail when the
derivation and the document disagree.** `scripts/bump_index_freshness.py` rewrites the
numbers; this test is what makes running it non-optional.
"""
from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "docs", "INDEX.md")
HANDOVER = os.path.join(ROOT, "HANDOVER.md")


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def handover_facts():
    text = read(HANDOVER)
    lines = text.count("\n") + 1
    sections = re.findall(r"^## (§[A-Z]{2,3})\b", text, re.M)
    return lines, (sections[-1] if sections else "?")


def test_the_staleness_threshold_is_a_floor_under_the_real_file():
    """THE GUARD. A copy below this line count is stale, and the floor must be real."""
    text = read(INDEX)
    match = re.search(r"must be \*\*over ([\d\s]+) lines\*\* and must reach \*\*(§\w+)\*\*",
                      text)
    assert match, (
        "docs/INDEX.md must state the freshness check; without it an auditor cannot tell "
        "a live copy from a stale one")
    floor = int(match.group(1).replace(" ", "").replace(",", ""))
    stated_section = match.group(2)
    lines, last_section = handover_facts()

    assert floor <= lines, (
        "the threshold says %d lines and the file has %d — the guard certifies a copy "
        "that is already behind the one in use" % (floor, lines))
    assert lines - floor <= 500, (
        "the threshold is %d lines below the file; it is meant to be a floor, not a "
        "snapshot" % (lines - floor))
    assert stated_section == last_section, (
        "docs/INDEX.md says a live copy reaches %s and the file reaches %s"
        % (stated_section, last_section))


def test_the_prose_line_count_is_the_real_one():
    """The same fact in a second place inside the same file."""
    text = read(INDEX)
    match = re.search(r"chronological record, ([\d,]+) lines", text)
    assert match, "INDEX.md quotes the record's length; it must quote it correctly"
    lines, _ = handover_facts()
    assert int(match.group(1).replace(",", "")) == lines, (
        "INDEX.md says %s lines and HANDOVER.md has %d" % (match.group(1), lines))


def test_the_test_count_matches_the_other_published_sites():
    """INDEX.md is a THIRD place the suite size is published.

    It is not compared against pytest here — that would be a collection run inside a
    collection run. It is compared against the other two places that publish it, so the
    three cannot disagree. `scripts/bump_suite_count.py` is the single writer.
    """
    index_text = read(INDEX)
    match = re.search(r"\| ([\d\s]+) tests \|", index_text)
    assert match, "INDEX.md publishes the suite size; it must be findable"
    stated = int(match.group(1).replace(" ", ""))

    discovery = read(os.path.join(ROOT, "app", "blueprints", "discovery.py"))
    others = {int(n.replace(" ", "")) for n in
              re.findall(r"SUITE_TESTS_PASSED\s*=\s*([\d\s]+)", discovery)}
    assert others, "the /validation page publishes the suite size; none was found"
    assert stated in others, (
        "INDEX.md says %d tests and /validation publishes %s — one number, two readers"
        % (stated, sorted(others)))


def test_every_sized_file_is_within_tolerance_of_the_real_one():
    """The table's approximations, which had drifted by up to 15%."""
    text = read(INDEX)
    for name, stated in re.findall(r"\| `([\w/\.]+\.py)` \| ~?(\d+) \|", text):
        path = os.path.join(ROOT, name.replace("/", os.sep))
        if not os.path.exists(path):
            continue
        real = read(path).count("\n") + 1
        assert abs(real - int(stated)) <= max(50, real * 0.25), (
            "docs/INDEX.md says %s is ~%s lines and it is %d — run "
            "scripts/bump_index_freshness.py --write" % (name, stated, real))
