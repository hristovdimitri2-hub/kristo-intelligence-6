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


def test_the_pointer_carries_all_three_facts():
    """THE GUARD. The freshness check is now the presence of three facts, not a line threshold."""
    text = read(INDEX)
    missing = [name for name, pattern in (
        ("the private repository", r"kristo-intelligence-data"),
        ("the record's length", r"--\s*\n?\s*\*\*[\d,]+ lines\*\*"),
        ("the move date", r"20\d\d-\d\d-\d\d"),
    ) if not re.search(pattern, text)]
    assert not missing, (
        "docs/INDEX.md must state the freshness check; without it an auditor cannot tell a live "
        "copy from a stale one. Missing: %s" % ", ".join(missing))


def test_the_pointer_states_its_own_length_and_it_is_true():
    """The only clause a script can verify by itself, and the one that catches a stale pointer."""
    text = read(INDEX)
    match = re.search(r"The pointer itself is \*\*(\d+) lines\*\*", text)
    assert match, "docs/INDEX.md no longer states the pointer's own length"
    lines, _section = handover_facts()
    assert int(match.group(1)) == lines, (
        "docs/INDEX.md says the pointer is %s lines and the file has %d" % (match.group(1), lines))
