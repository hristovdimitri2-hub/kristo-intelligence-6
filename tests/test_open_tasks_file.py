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

#: The commitments that must be in the Dated section, because each one fires on its own and costs
#: something if it is missed. *A date that is only in the prose is a date nobody is watching.*
REQUIRED_COMMITMENTS = ("29.12", "05.01", "07.01", "08.01", "20.01")

DATE = re.compile(r"\b\d{2}\.\d{2}(?:\.\d{4})?\b")


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def dated_rows(text):
    """The rows of the `## Dated` table, as raw lines. Empty if the section is gone."""
    if "## Dated" not in text:
        return []
    section = text.split("## Dated", 1)[1]
    section = section.split("\n## ", 1)[0]
    return [line for line in section.splitlines() if line.strip().startswith("|")]


def missing_commitments(text, required=REQUIRED_COMMITMENTS):
    """Which required alarms the Dated section does not name."""
    rows = " ".join(dated_rows(text))
    return [day for day in required if day not in rows]


def dated_rows_without_a_date(text):
    """Rows in the Dated table that carry no date at all — a header row is not one of them."""
    out = []
    for line in dated_rows(text):
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if not cells or set(cells[0]) <= set("-: ") or cells[0].lower() == "when":
            continue
        if not DATE.search(cells[0]):
            out.append(cells[0][:60])
    return out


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
    """The dated rows are the ones that fire whether or not anyone remembers.

    THE LIST WAS REBUILT ON 28.12.2026, and this test was rebuilt with it. It used to assert six days
    from November and early December — five of which had already passed — *which is a guard that
    certifies a file for carrying history rather than for carrying alarms.* A dated row whose date is
    behind us cannot fire, so the dates here are the commitments that are still AHEAD, and the
    negative control below is what keeps this from becoming a list of words that happen to appear.
    """
    text = read(OPEN_TASKS)
    missing = missing_commitments(text)
    assert not missing, (
        "%s is a dated commitment and is not in the Dated section" % ", ".join(missing))


def test_the_dated_guard_refuses_a_file_with_an_alarm_removed():
    """THE NEGATIVE CONTROL. *A guard that has never been seen to refuse is not a guard.*"""
    text = read(OPEN_TASKS)
    poisoned = text.replace("**29.12**", "**29 December**")
    assert missing_commitments(poisoned) == ["29.12"], (
        "the guard did not notice an alarm removed from the Dated section")

    # ...and a date that is in the prose but not in the Dated section must not count as an alarm.
    without_section = text.split("## Dated", 1)[0]
    assert len(missing_commitments(without_section)) == len(REQUIRED_COMMITMENTS)


def test_every_dated_row_carries_a_date():
    """A row in the Dated table with no date in it is not an alarm, it is a wish."""
    text = read(OPEN_TASKS)
    undated = dated_rows_without_a_date(text)
    assert undated == [], "these Dated rows carry no date: %s" % "; ".join(undated)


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


def test_the_plan_at_the_top_is_short_enough_to_read():
    """If the day's order stops fitting in a minute it has stopped doing its job.

    THIS GUARD WAS REBUILT ON 29.12.2026, and the reason is the owner's own instruction of that
    day: *"обединяваш абсолютно всички задачи, без да изтърваш нищо"* — consolidate absolutely
    every task without dropping anything, because *"тия изтървания на нас ни костват всичко"*.
    **A file that holds all 179 found items cannot also be short, and the old version of this
    test bounded the whole file's table rows (<= 60) — which would now force exactly the
    dropping he forbade.** So the proxy changed and the contract did not: *the PLAN stays a
    minute's read, and completeness is guarded instead by a checker that refuses*
    (`scripts/check_task_coverage.py`, exercised by
    `tests/test_the_consolidated_list_cannot_drop_a_task.py`).

    *A bound that passes because it stopped measuring the thing is worse than no bound; this
    one still fails on a plan that grows into a document.*
    """
    text = read(OPEN_TASKS)
    assert "## TOMORROW" in text, "the list must carry a TOMORROW block: the day's order"
    plan = text.split("## TOMORROW", 1)[1].split("\n## ", 1)[0]
    steps = [line for line in plan.splitlines() if re.match(r"^\s*\d+\.\s", line)]
    assert 3 <= len(steps) <= 12, (
        "the TOMORROW plan has %d numbered steps; it is the part meant to be read in a "
        "minute, so it stays between 3 and 12" % len(steps))


def test_completeness_is_guarded_by_a_checker_that_can_refuse():
    """The full list is long by the owner's instruction, so 'nothing was dropped' needs a guard.

    *A promise of completeness is worth nothing; a checker that has been seen to refuse is
    worth something.* This asserts the checker and its evidence file exist and are named here,
    so neither can be deleted while the claim stays.
    """
    text = read(OPEN_TASKS)
    checker = os.path.join(ROOT, "scripts", "check_task_coverage.py")
    inventory = os.path.join(ROOT, "docs", "TASK_INVENTORY_29DEC2026.md")
    assert os.path.isfile(checker), (
        "scripts/check_task_coverage.py is what makes 'nothing was dropped' checkable")
    assert os.path.isfile(inventory), (
        "docs/TASK_INVENTORY_29DEC2026.md is the cited evidence the coverage checker reads")
    assert "check_task_coverage.py" in text and "TASK_INVENTORY_29DEC2026.md" in text, (
        "docs/OPEN_TASKS.md must name both the checker and the inventory it is checked against, "
        "or a reader cannot tell that completeness was verified rather than asserted")
