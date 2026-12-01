# -*- coding: utf-8 -*-
"""The open-task list is the memory, so it has to exist, be current and be referenced.

The owner asked for one thing above all others: that the tasks which remain do not get
lost. `docs/OPEN_TASKS.md` is that list and `AGENTS.md` is what tells a future session
to end every report with it. These tests keep both from quietly disappearing — a rule
that lives only in a conversation is a rule that expires with the conversation.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OPEN_TASKS = os.path.join(ROOT, "docs", "OPEN_TASKS.md")
AGENTS = os.path.join(ROOT, "AGENTS.md")


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def test_the_open_task_list_exists():
    assert os.path.isfile(OPEN_TASKS), (
        "docs/OPEN_TASKS.md is the list of what is still owed; without it the tasks "
        "live only in a conversation")


def test_it_says_when_it_was_rebuilt():
    """A list with no date is a list nobody can tell is stale."""
    text = read(OPEN_TASKS)
    match = re.search(r"Last rebuilt:\s*\*\*(\d{4}-\d{2}-\d{2})", text)
    assert match, "docs/OPEN_TASKS.md must carry a `Last rebuilt: **YYYY-MM-DD` line"
    assert re.match(r"20\d\d-\d\d-\d\d", match.group(1))


def test_it_groups_by_who_owns_the_task():
    """The owner's question is always 'whose is it', so the headings answer it."""
    text = read(OPEN_TASKS)
    for heading in ("Waiting on a third party", "The owner's",
                    "Dated", "Open questions"):
        assert heading in text, "missing the '%s' section" % heading


def test_the_dated_section_names_the_alarms():
    """The dated rows are the ones that fire whether or not anyone remembers."""
    text = read(OPEN_TASKS)
    for day in ("05.12", "06.12", "12.12", "20.12", "25.12", "29.12"):
        assert day in text, "%s is a dated commitment and is not in the list" % day


def test_agents_md_carries_the_rule():
    """The rule has to be somewhere a future session reads before it starts work."""
    assert os.path.isfile(AGENTS), "AGENTS.md is what a future session reads first"
    text = read(AGENTS)
    assert "OPEN_TASKS.md" in text, (
        "AGENTS.md must name the open-task list, or a session will not know it exists")
    assert "ends with the open tasks" in text, (
        "AGENTS.md must say that every report ends with the list")


def test_the_record_points_at_the_list():
    """Someone reading HANDOVER.md should be sent to what is still owed."""
    handover = read(os.path.join(ROOT, "HANDOVER.md"))
    assert "OPEN_TASKS.md" in handover, (
        "HANDOVER.md should point a reader at docs/OPEN_TASKS.md")


def test_the_list_is_short_enough_to_read():
    """If it stops fitting in a minute it has stopped doing its job."""
    text = read(OPEN_TASKS)
    rows = [line for line in text.splitlines() if line.startswith("|")]
    assert len(rows) <= 60, (
        "docs/OPEN_TASKS.md has %d table rows; it is meant to be short enough to read "
        "in a minute — prune it rather than grow it" % len(rows))
