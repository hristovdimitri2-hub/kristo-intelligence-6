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


def test_the_writers_leave_the_line_endings_alone():
    """The one difference `git diff` cannot show here, and therefore the one nobody reviews.

    *Measured 31.12.2026: one run of `bump_index_freshness.py --write` left `docs/INDEX.md` with CRLF
    endings while git answered `i/lf w/crlf` — the committed blob stays LF because of the
    `text=auto eol=lf` attribute, so every reviewer sees four changed lines.* **The cause is one default:
    `Path.write_text` translates `\\n` to `\\r\\n` on Windows unless it is told not to**, and the writer
    that owns this file was the only one of the three that did not say so — `bump_suite_count.py` writes
    bytes and refuses if the endings change, which is where the idea came from.

    This checks the files the writers own, **not every `.md` in the tree**: 79 of the 337 markdown files
    here are CRLF, most of them inside a checked-out worktree and never rewritten by anything, and a
    guard that fails on all of them is a guard to doubt before it is a guard to obey.
    """
    for name in ("docs/INDEX.md", "README.md", "HANDOVER.md"):
        with open(os.path.join(ROOT, name), "rb") as handle:
            raw = handle.read()
        assert b"\r\n" not in raw, (
            "%s has CRLF line endings while the repository stores it as LF — a difference the diff "
            "cannot show, which means a change nobody reviewed" % name)

    source = read(os.path.join(ROOT, "scripts", "bump_index_freshness.py"))
    assert 'newline="\\n"' in source, (
        "the freshness writer no longer asks for LF explicitly, so its next `--write` on Windows will "
        "flip the file's line endings again — the EOL check above only fires on a day a number changes, "
        "and a guard that fires late is a guard that fires after the edit is already reviewed")
