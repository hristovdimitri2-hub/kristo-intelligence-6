# -*- coding: utf-8 -*-
"""The recovery path for a payment that was consumed but never delivered.

WHY THIS FILE EXISTS. An outside review of the pricing and positioning said — of this
project — *"you charge, then return `401 replay_detected` without data, and refuse the
retry as a duplicate. That is the worst of the three possible positions: paid, no result,
no repeat."* That is the pre-01.12 behaviour; `_admit_undelivered_payment` exists precisely
so a settlement whose response never left is still owed one delivery.

**But the function had no test at all.** It is called from both rails (C1 and the standard
one), it decides whether a paying buyer is served or told they are a replayer, and nothing
had ever seen it return `True`. That is the same rule as the duplicate-letter guard
established an hour earlier: *a guard that has never been seen to fire is not a guard* —
and a gate that has never been seen to OPEN is worse, because the failure is silent and
lands on someone who has already paid.

The four properties below are the whole contract, and three of them are refusals.
"""
from __future__ import annotations

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main  # noqa: E402

TX = "0x" + "ab" * 32
ROUTE = "/api/stats"
OTHER = "/api/v1/whaleflow"


def _row(**overrides):
    row = {"tx_hash": TX, "endpoint": ROUTE, "delivered_at": None}
    row.update(overrides)
    return row


@pytest.fixture()
def context():
    """A request context, because the function stamps `g.x402_retry_token`."""
    with main.app.test_request_context("/"):
        yield


def test_a_settlement_nobody_consumed_is_not_a_recovery(monkeypatch, context):
    """No durable row means nothing was spent, so there is nothing to recover."""
    monkeypatch.setattr(main.dashboard_db, "payment_guard_row", lambda tx: None)
    assert main._admit_undelivered_payment(TX, ROUTE) is False


def test_a_DELIVERED_payment_stays_refused(monkeypatch, context):
    """THE PROPERTY THAT MUST NOT REGRESS. Paying twice serves once.

    If this ever returned True, a buyer could settle the same authorization once and
    collect the product indefinitely — every retry billed to nobody.
    """
    monkeypatch.setattr(main.dashboard_db, "payment_guard_row",
                        lambda tx: _row(delivered_at="2026-12-02T15:00:00+00:00"))
    monkeypatch.setattr(main.dashboard_db, "claim_payment_retry_slot",
                        lambda tx, token: pytest.fail(
                            "a delivered payment must not be offered a retry slot"))
    assert main._admit_undelivered_payment(TX, ROUTE) is False


def test_a_recovery_never_changes_the_route(monkeypatch, context):
    """H2. Paying for /api/stats must not collect /api/v1/whaleflow.

    The claim is bound to one endpoint, and the recovery is the one place where a
    caller-supplied value could otherwise widen it.
    """
    monkeypatch.setattr(main.dashboard_db, "payment_guard_row",
                        lambda tx: _row(endpoint=ROUTE))
    monkeypatch.setattr(main.dashboard_db, "claim_payment_retry_slot",
                        lambda tx, token: pytest.fail(
                            "a route-mismatched recovery must not get a slot"))
    assert main._admit_undelivered_payment(TX, OTHER) is False


def test_a_consumed_undelivered_payment_gets_exactly_one_admission(monkeypatch,
                                                                  context):
    """THE GATE OPENING, which nothing had ever seen.

    Consumed, never delivered, same route, slot free → the buyer is served, and the
    token is stamped so the delivery can be tied to this admission.
    """
    monkeypatch.setattr(main.dashboard_db, "payment_guard_row", lambda tx: _row())
    monkeypatch.setattr(main.dashboard_db, "claim_payment_retry_slot",
                        lambda tx, token: True)
    monkeypatch.setattr(main.dashboard_db, "record_guard_event",
                        lambda *a, **k: None)

    assert main._admit_undelivered_payment(TX, ROUTE) is True
    assert getattr(main.g, "x402_retry_token", None), (
        "the admission must stamp a token, or the delivery cannot be attributed to it")


def test_a_second_recovery_in_flight_is_refused(monkeypatch, context):
    """Single-flight. Two concurrent retries of one settlement deliver once."""
    monkeypatch.setattr(main.dashboard_db, "payment_guard_row", lambda tx: _row())
    monkeypatch.setattr(main.dashboard_db, "claim_payment_retry_slot",
                        lambda tx, token: False)
    monkeypatch.setattr(main.dashboard_db, "record_guard_event",
                        lambda *a, **k: None)
    assert main._admit_undelivered_payment(TX, ROUTE) is False
