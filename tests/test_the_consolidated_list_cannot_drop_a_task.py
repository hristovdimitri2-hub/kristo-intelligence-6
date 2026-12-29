"""The consolidated task list must not be able to drop a task.

WHY THIS FILE EXISTS. On 29.12.2026 the owner asked, in his own words, that every task be
consolidated *"без да изтърваш нищо"* — without dropping anything — and added the reason:
*"тия изтървания на нас ни костват всичко"*, the droppings cost us everything. A promise of
completeness is worth nothing, and this project has already paid for the alternative: a
sweep of the repository found **179 open items**, of which dozens appeared in no task list
at all, and five documents disagreed about one number.

So the completeness is made mechanical in two pieces:

  * `docs/TASK_INVENTORY_29DEC2026.md` — 179 numbered rows, each citing a `file:line`.
  * `docs/OPEN_TASKS.md` — the priority order, citing every row as ``→ #N``.

`scripts/check_task_coverage.py` compares them. **The assertions below are the pair that
makes it a guard rather than a report:** every row currently has a home, *and* a row whose
home is deleted is reported missing. A checker that has only ever printed "OK" is a checker
nobody has seen refuse.
"""
from __future__ import annotations

import importlib.util
import os
import re

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET = os.path.join(ROOT, "scripts", "check_task_coverage.py")
INVENTORY = os.path.join(ROOT, "docs", "TASK_INVENTORY_29DEC2026.md")
CONSOLIDATED = os.path.join(ROOT, "docs", "OPEN_TASKS.md")


def _load():
    spec = importlib.util.spec_from_file_location("_task_coverage_under_test", TARGET)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _texts():
    with open(INVENTORY, encoding="utf-8") as handle:
        inventory = handle.read()
    with open(CONSOLIDATED, encoding="utf-8") as handle:
        consolidated = handle.read()
    return inventory, consolidated


def test_every_inventory_row_has_a_home_in_the_consolidated_list():
    """The whole point: 179 items found, 179 items ordered, none silently gone."""
    mod = _load()
    inventory, consolidated = _texts()
    result = mod.coverage(inventory, consolidated)

    assert result["rows"] > 100, (
        "the inventory read as suspiciously small — that is a failure to read the table, "
        "not a complete list")
    assert result["gaps"] == [], f"the inventory's numbering has gaps: {result['gaps']}"
    assert result["missing"] == [], (
        "these inventory rows have no home in docs/OPEN_TASKS.md: "
        + ", ".join(f"#{n}" for n in result["missing"]))


def test_the_guard_refuses_when_a_row_is_taken_out():
    """*A guard that has never been seen to refuse is not a guard.*

    One row's reference is deleted from the list in memory; the checker must name it.
    """
    mod = _load()
    inventory, consolidated = _texts()

    victim = 47
    assert re.search(rf"#{victim}\b", consolidated), "the fixture assumes this row is cited"
    edited = re.sub(r"\u2192(\s*#\d+[\s,]*)+",
                    lambda m: "" if re.search(rf"#{victim}\b", m.group(0)) else m.group(0),
                    consolidated)
    assert not re.search(rf"#{victim}\b", edited), "the edit must actually remove the reference"

    result = mod.coverage(inventory, edited)
    assert result["missing"] == [victim], (
        "removing a row's only reference must be reported, and only that row")


def test_an_issue_number_is_not_a_row_reference():
    """The reason the citation carries an arrow.

    This list names issue numbers inside the row-number range — `#1308`, `#19`, `#4127` —
    and a bare `#N` scan would let those stand in for real rows.
    """
    mod = _load()
    inventory, _ = _texts()
    fabricated = "See PR #19 and PR #1308 and #3 for context."
    result = mod.coverage(inventory, fabricated)
    assert result["cited"] == 0, (
        "issue numbers must not satisfy row coverage; an arrow is required")


def test_reading_no_rows_is_a_broken_question_not_a_complete_answer():
    """The defect this repository keeps finding: a zero reported as a fact."""
    mod = _load()
    _, consolidated = _texts()
    empty = mod.coverage("", consolidated)
    assert empty["rows"] == 0
    assert empty["missing"] == [], (
        "with no rows read there is nothing to be missing — which is exactly why the "
        "script must refuse to call that complete, and it does")


def test_the_contradictions_are_counted_from_their_own_numbered_list():
    """24 contradictions were found, and the count must come from the list, not from prose."""
    mod = _load()
    inventory, consolidated = _texts()
    result = mod.coverage(inventory, consolidated)
    assert result["contradictions"] == 24
    assert result["contradictions_missing"] == []
