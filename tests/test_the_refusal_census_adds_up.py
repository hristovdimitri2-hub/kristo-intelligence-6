# -*- coding: utf-8 -*-
"""The refusal census: the window and the counts must agree, or the test refuses.

WHY THIS FILE EXISTS. This is **P1.1**, the first deliverable of path B — *"sell the measurement to
the trust layer, in the on-chain-derivable shape they can verify"*. Its readiness criterion was
written BEFORE the work, and this file is half of it. The other half is that it is free and
documented; the part that can only be enforced here is:

> **a test that FAILS if the window and the counts do not sum.**

**And one field in it was added on review, from a stranger who caught a gap in our own method.**
`minia2auk` in `x402-foundation/x402#4367`: *"`reference_as_of` without a content digest is not
reproducible. A listing row is mutable in place: a timestamp says WHEN you read it, not WHAT you
read."* So the document carries `reference_digest` — sha256 over the canonical JSON of the rows it
counted — and these tests prove it MOVES when a row changes, because a digest that cannot change
proves nothing.

**And the distinction the whole repository insists on is pinned here too: an unreadable ledger is
not a zero.** A count of nothing and a failure to count are different facts.
"""
from __future__ import annotations

import os
import sys
from datetime import datetime, timedelta, timezone

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "services"))

import refusal_census  # noqa: E402


def _row(outcome, detail="", payer="0xaa", ts="2026-12-01T00:00:00+00:00", path="/api/stats"):
    return {"ts": ts, "path": path, "outcome": outcome, "payer": payer,
            "amount_usdc": "0.005", "detail": detail, "tx_hash": ""}


def _window():
    until = datetime(2026, 12, 8, tzinfo=timezone.utc)
    return until - timedelta(days=30), until


def test_the_window_and_the_counts_must_sum():
    """THE READINESS CRITERION, enforced rather than asserted in prose."""
    since, until = _window()
    rows = [_row("settled"), _row("rejected", "payload_undecodable"),
            _row("rejected", "payload_undecodable"), _row("settle_failed")]
    document = refusal_census.build(since, until, rows)

    assert document["sum_check"]["agrees"] is True, document["sum_check"]
    assert document["sum_check"]["sum_of_classes"] == document["sum_check"]["attempts"]
    assert document["totals"]["attempts"] == len(rows)
    assert sum(document["by_outcome"].values()) == len(rows)


def test_the_document_carries_the_window_it_actually_covered():
    since, until = _window()
    document = refusal_census.build(since, until, [], recorded_since="2026-12-01T00:00:00+00:00")
    window = document["window"]
    assert window["since"] and window["until"]
    assert window["days"] == pytest.approx(30.0, abs=0.01)
    # The window ASKED FOR and the window the DATA covers are different facts, published apart.
    assert window["recorded_since"] == "2026-12-01T00:00:00+00:00"


def test_the_digest_moves_when_a_row_changes():
    """A digest that cannot change proves nothing — the point `minia2auk` made about timestamps."""
    since, until = _window()
    first = refusal_census.build(since, until, [_row("settled")])["reference_digest"]
    same = refusal_census.build(since, until, [_row("settled")])["reference_digest"]
    changed = refusal_census.build(since, until, [_row("rejected")])["reference_digest"]

    assert first == same, "the same rows must produce the same digest"
    assert first != changed, "a different outcome must produce a different digest"
    assert first.startswith("sha256:")


def test_an_unreadable_ledger_is_not_a_zero():
    """`None` and `[]` are different answers, and this is where that is enforced."""
    since, until = _window()
    unreadable = refusal_census.build(since, until, None)
    assert unreadable["readable"] is False
    assert "totals" not in unreadable, "an unreadable ledger must publish NO counts"
    assert unreadable["error"] == "ledger_unreadable"

    empty = refusal_census.build(since, until, [])
    assert empty["readable"] is True
    assert empty["totals"]["attempts"] == 0, "genuinely nothing IS a zero, and says so"


def test_every_outcome_the_store_writes_is_named_even_at_zero():
    """An absent class and an empty class are different facts."""
    since, until = _window()
    document = refusal_census.build(since, until, [_row("settled")])
    for outcome in refusal_census.PAYMENT_ATTEMPT_OUTCOMES:
        assert outcome in document["by_outcome"], (
            "%r is missing from by_outcome — a class that never fired must still be named" % outcome)


def test_the_detail_breakdown_ranks_by_count():
    since, until = _window()
    rows = ([_row("rejected", "payload_undecodable")] * 3
            + [_row("rejected", "amount_below_price")] * 1)
    document = refusal_census.build(since, until, rows)
    ranked = list(document["by_detail"].items())
    assert ranked[0][0] == "payload_undecodable" and ranked[0][1] == 3


def test_the_limits_travel_with_every_answer():
    """A classification whose limits are implicit is one a reader will over-trust."""
    since, until = _window()
    document = refusal_census.build(since, until, [])
    assert document["cannot_say"], "the document must state what it cannot say"
    assert any("LOST SALE" in line for line in document["cannot_say"])


def test_the_route_is_free_and_declared_as_such():
    """A trust layer that must buy a wallet to verify our number will not verify it."""
    import main
    assert "/api/v1/refusal-census" in main.X402_FREE_ENDPOINTS
    assert "/api/v1/refusal-census" not in main.X402_PRICE_MAP
    assert "/api/v1/refusal-census" not in main.X402_PAID_ENDPOINTS


def test_the_route_answers_and_never_500s():
    import main
    client = main.app.test_client()
    for suffix in ("", "?days=7", "?days=not-a-number", "?days=99999", "?days=-5"):
        response = client.get("/api/v1/refusal-census" + suffix)
        assert response.status_code == 200, "%r answered %s" % (suffix, response.status_code)
        document = response.get_json()
        assert "window" in document and "cannot_say" in document
        # The window is clamped rather than trusted.
        assert document["window"]["days"] <= 90.0
