# -*- coding: utf-8 -*-
"""`/api/sales` must say what period its rows cover, not leave the buyer to work it out.

WHY THIS FILE EXISTS. `joey` at 402reviews called this route on 06.12.2026 and reported:
*"Capped at 50, so it spanned 00:32-06:51 UTC, not 24h."*

**He was right, and the cap is not the defect.** A paid route may bound its response. **The defect
is that the response never said what period it covered** — a buyer asking for "sales" received rows
with no window at all and had to reconstruct one from the timestamps. *Every number carries the
window it came from* is the first rule in this repository, and this number broke it.

There were also **two different quantities wearing one name**: `total_sales` counts every sale in
the store, `history` is the most recent rows only, and nothing in the payload said they differ.

The window is computed FROM THE ROWS — first and last, never assumed — because a window that is
declared rather than derived is the thing this project keeps finding wrong.
"""
from __future__ import annotations

import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

import main  # noqa: E402


def _sales():
    """Call the handler past the paywall — `/api/sales` is a PAID route."""
    with main.app.test_request_context("/api/sales"):
        response = main.api_sales()
    return response.get_json() if hasattr(response, "get_json") else response


def test_the_response_states_the_window_its_rows_cover():
    body = _sales()
    window = body.get("history_window")
    assert window, "no history_window — a buyer has to infer the period from timestamps"
    for field in ("first", "last", "hours", "rows", "bounded", "note"):
        assert field in window, "history_window omits %r" % field


def test_the_two_different_quantities_are_told_apart():
    """`total_sales` is the store; `history` is a bounded list. Nothing used to say so."""
    body = _sales()
    window = body["history_window"]
    assert window["rows"] == len(body["history"]), (
        "history_window.rows must count the rows actually returned")
    assert "NOT the whole record" in window["note"], (
        "the note must say the list is bounded, or a reader assumes it is the total")


def test_the_window_is_derived_from_the_rows_and_not_typed():
    """A declared window is the thing this project keeps finding wrong; this one is computed."""
    body = _sales()
    window = body["history_window"]
    rows = body["history"]
    if not rows:
        assert window["first"] is None and window["last"] is None
        return
    stamps = sorted(str(r.get("timestamp") or r.get("ts") or "") for r in rows
                    if (r.get("timestamp") or r.get("ts")))
    assert window["first"] == stamps[0]
    assert window["last"] == stamps[-1]


def test_a_single_row_has_a_zero_length_window_not_a_missing_one():
    """`hours: 0` and `hours: None` mean different things and must not be collapsed."""
    body = _sales()
    window = body["history_window"]
    if window["rows"] == 1:
        assert window["hours"] == 0.0


def test_gross_and_net_are_published_separately():
    """joey: "its sales count included our 3 calls that were charged and returned 401".

    A call that settles and then fails is not a sale, and the old payload was silent about the
    difference between a settlement and a delivery — the distinction this project sells.
    """
    block = _sales()["settlement_vs_delivery"]
    for field in ("gross_sales", "gross_volume_usd", "refunded_sales", "refunded_volume_usd",
                  "net_sales", "net_volume_usd", "refunds", "note"):
        assert field in block, "settlement_vs_delivery omits %r" % field
    assert block["gross_sales"] >= block["net_sales"]
    assert block["refunded_sales"] == len(block["refunds"])
    assert "SETTLEMENTS" in block["note"], "the note must say what the gross figure counts"


def test_the_register_holds_the_replay_refund_and_says_why():
    """The one refund we have ever owed, with its cause — not a bare number."""
    refunds = _sales()["settlement_vs_delivery"]["refunds"]
    assert len(refunds) >= 3, "the three replay-guard refunds must be in the register"
    assert sum(float(r["amount_usdc"]) for r in refunds) == pytest.approx(0.06, abs=1e-9)
    assert all(r.get("reason") for r in refunds), "a refund with no reason is a number, not a record"


def test_a_register_that_exceeds_the_ledger_says_so_rather_than_clamping_silently():
    """Measured locally: the register holds a 0.05 refund the local store does not contain.

    **The clamp to zero is right and the silence would not be.** A register that can exceed the
    ledger it describes is a reconciliation fact, and hiding it is how a discrepancy stops being
    visible.
    """
    block = _sales()["settlement_vs_delivery"]
    assert "register_reconciles_with_ledger" in block
    assert isinstance(block["register_reconciles_with_ledger"], bool)
    if not block["register_reconciles_with_ledger"]:
        assert "floor" in block["reconciliation_note"], (
            "an unreconciled register must tell the reader to read the net as a floor")
