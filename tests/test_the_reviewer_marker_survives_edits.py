# -*- coding: utf-8 -*-
"""`### REPORT FOR EXTERNAL REVIEWER` is load-bearing, and it has been eaten five times.

WHY THIS FILE EXISTS. `HANDOVER.md` is edited by appending a section, and the section has to go
BEFORE the marker rather than over it. Five times now an edit has used the marker line itself as the
anchor and replaced it with the new text — **on 08.12.2026 twice in one hour, the second time
immediately after writing a note to self that said "every edit to this file must end with a marker
check".**

That is the whole argument for this file: *a rule written in prose and not enforced by a check is a
rule that gets skipped*, and a note-to-self made during the session that broke it is the strongest
possible evidence. The marker is not decoration — it is the boundary an external reviewer reads the
file by, and its absence is a silent truncation of the record rather than a visible error.

The guard is deliberately blunt: the marker must be present EXACTLY once, and it must be the last
`###`-level heading before the report body, so an edit that lands text on top of it fails here
instead of in a reviewer's hands.
"""
from __future__ import annotations

import io
import os
import re

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HANDOVER = os.path.join(REPO, "HANDOVER.md")

MARKER = "### REPORT FOR EXTERNAL REVIEWER"


def _text():
    return io.open(HANDOVER, encoding="utf-8").read()


def test_the_marker_is_present_exactly_once():
    count = _text().count(MARKER)
    assert count == 1, (
        "the external reviewer marker appears %d time(s); it must appear exactly once. **An edit "
        "that anchors on this line and replaces it deletes the boundary an external reviewer reads "
        "the record by.** Append the new section ABOVE it and leave the marker in place." % count)


def test_the_marker_is_not_the_last_line():
    """An empty report body means the marker was moved to the end rather than kept in place."""
    lines = _text().splitlines()
    index = next((i for i, l in enumerate(lines) if l == MARKER), None)
    assert index is not None, "the marker is missing entirely"
    body = [l for l in lines[index + 1:] if l.strip()]
    assert body, "the marker is the last thing in the file — the report body was lost"
    assert len(body) > 5, (
        "only %d non-blank line(s) follow the marker; the report body looks truncated" % len(body))


def test_the_sections_are_above_the_marker_in_order():
    """Sections are appended in order and the marker stays below all of them."""
    text = _text()
    sections = re.findall(r"^## §F([A-Z]) —", text, re.M)
    assert sections, "no §F sections found — the file is not the one this test expects"
    assert sections == sorted(sections), (
        "the §F sections are out of order: %s" % "".join(sections))
    marker_at = text.index(MARKER)
    last_section_at = text.rindex("## §F")
    assert last_section_at < marker_at, (
        "a §F section sits BELOW the reviewer marker — it was appended after the report body "
        "instead of before it")
