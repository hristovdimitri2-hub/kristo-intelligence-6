# -*- coding: utf-8 -*-
"""The confirmation wait must OBSERVE the chain, not sleep through it.

WHY THIS FILE EXISTS. `_confirmations_ok_with_lag_refresh` waited for settlement depth
by sleeping the full `KRISTO_C2_LAG_WAIT_SECONDS` — 2.5 s in production — on the
synchronous request path, and then reading the head once. The comment above that sleep
already said the depth *"normally arrives within about a second"* on Base, whose blocks
are 0.2 s. So it waited two and a half seconds for something it could have seen after
one, and the buyer's client waited with it.

Measured in production on 01.12.2026, on all three calls that lost their delivery:

    C2: depth shortfall resolved after a 2.5s wait
        (block 64598423, head 64598424 -> 64598437)

A fixed 2.5 s inside a round trip the client gave up on and retried into a consumed
hash. **The fix keeps the budget and keeps the refusal; it only makes the observation
continuous.** These tests pin exactly that, and nothing about the money path's
decisions.
"""
from __future__ import annotations

import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main  # noqa: E402

BUDGET = 2.5
REQUIRED = 5


def _head_that_arrives_on_the(attempt):
    """A `read_head` that only satisfies the depth on its Nth call."""
    state = {"n": 0}

    def _read():
        state["n"] += 1
        if state["n"] < attempt:
            return 1_000          # far behind the receipt: not deep enough
        return 1_000 + REQUIRED + 1
    return _read, state


def test_a_depth_that_arrives_early_is_not_waited_for_in_full(monkeypatch):
    """THE DEFECT. Half a second of chain must not cost two and a half seconds."""
    monkeypatch.setenv("KRISTO_C2_POLL_SECONDS", "0.2")
    read_head, _state = _head_that_arrives_on_the(2)

    started = time.monotonic()
    head = main._c2_wait_for_depth(block=1_000, read_head=read_head,
                                   required=REQUIRED, budget=BUDGET)
    elapsed = time.monotonic() - started

    assert main._confirmations_ok(1_000, head, REQUIRED), (
        "the wait must return a head that satisfies the depth: %r" % (head,))
    assert elapsed < 1.0, (
        "the depth was reachable after one poll and the wait took %.2fs of a %.1fs "
        "budget — that is the fixed sleep coming back" % (elapsed, BUDGET))


def test_it_polls_more_than_once_inside_the_budget(monkeypatch):
    """The old code read the head exactly twice: once, sleep, once more."""
    monkeypatch.setenv("KRISTO_C2_POLL_SECONDS", "0.1")
    read_head, state = _head_that_arrives_on_the(99)   # never satisfied

    main._c2_wait_for_depth(block=1_000, read_head=read_head,
                            required=REQUIRED, budget=0.6)

    assert state["n"] > 2, (
        "only %d head reads in 0.6s — a fixed sleep, not an observation"
        % state["n"])


def test_the_budget_is_still_the_budget_and_the_refusal_still_refuses(monkeypatch):
    """Fail-closed is unchanged: an unburied block is refused, after the budget."""
    monkeypatch.setenv("KRISTO_C2_POLL_SECONDS", "0.1")

    def _never():
        return 1_000                      # the receipt block itself, never buried

    started = time.monotonic()
    head = main._c2_wait_for_depth(block=1_000, read_head=_never,
                                   required=REQUIRED, budget=0.5)
    elapsed = time.monotonic() - started

    assert elapsed >= 0.4, (
        "it gave up after %.2fs of a 0.5s budget, so a genuinely late block would "
        "be refused early" % elapsed)
    assert elapsed < 1.4, "it overspent the budget: %.2fs" % elapsed
    assert not main._confirmations_ok(1_000, head, REQUIRED), (
        "an unburied block must not satisfy the depth")


def test_an_unreadable_clock_is_still_a_refusal(monkeypatch):
    """A head that cannot be read is not evidence that a block was buried."""
    monkeypatch.setenv("KRISTO_C2_POLL_SECONDS", "0.1")

    def _boom():
        raise RuntimeError("rpc down")

    head = main._c2_wait_for_depth(block=1_000, read_head=_boom,
                                   required=REQUIRED, budget=0.3)
    assert head is None
    assert not main._confirmations_ok(1_000, head, REQUIRED)


def test_a_zero_budget_still_reads_the_head_once(monkeypatch):
    """`KRISTO_C2_LAG_WAIT_SECONDS=0` is how the suite avoids sleeping; it must
    still take one reading rather than returning without looking."""
    monkeypatch.setenv("KRISTO_C2_LAG_WAIT_SECONDS", "0")
    monkeypatch.setenv("KRISTO_C2_POLL_SECONDS", "0.1")
    read_head, state = _head_that_arrives_on_the(1)

    head = main._c2_wait_for_depth(block=1_000, read_head=read_head,
                                   required=REQUIRED, budget=0.0)

    assert state["n"] >= 1, "it never read the head at all"
    assert main._confirmations_ok(1_000, head, REQUIRED)
