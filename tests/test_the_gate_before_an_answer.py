# -*- coding: utf-8 -*-
"""The gate before an answer: thesis, antithesis, synthesis.

The owner's instruction on 02.12.2026 is that no answer, no number and no outgoing letter
is given until the competing explanation has been named and the measurement that decides
between them has been taken. These tests keep that rule where a future session reads it,
and keep the two corollaries attached to it — a partial read is not a read, and a value is
read from where it is SET rather than from where it is written.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGENTS = os.path.join(ROOT, "AGENTS.md")


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def test_the_gate_exists_and_comes_first():
    """It is rule zero on purpose: the rules below it were not preventing the failures."""
    text = read(AGENTS)
    assert "## 0." in text, "the gate must be section 0 of AGENTS.md"
    zero = text.index("## 0.")
    one = text.index("## 1.")
    assert zero < one, "the gate must come before every other rule"


def test_the_three_steps_are_named():
    text = read(AGENTS)
    for step in ("Thesis.", "Antithesis.", "Synthesis."):
        assert step in text, "missing the '%s' step of the gate" % step


def test_it_says_nothing_is_sent_before_the_measurement():
    """The sentence that would have stopped the wrong letter to a counterparty."""
    text = read(AGENTS)
    assert "nothing is sent to anyone" in text, (
        "the rule has to say that an outgoing letter waits for the measurement, or it is "
        "advice rather than a gate")


def test_it_carries_the_two_corollaries():
    text = read(AGENTS)
    assert "A partial read is not a read" in text, (
        "answering from a partial read is how a wrong answer gets sent with confidence")
    assert "read the one that is SET" in text, (
        "a declaration, a default, a comment and a summary are claims about a value; the "
        "value is what the running system returns")


def test_it_names_the_failures_it_exists_for():
    """A rule with its own counter-examples is checkable; a principle is not."""
    text = read(AGENTS)
    for example in ("PG_LOCK_WAIT_SECONDS", "accepts", "eth_getLogs"):
        assert example in text, (
            "'%s' is one of the failures this rule exists for and it is not named" % example)
