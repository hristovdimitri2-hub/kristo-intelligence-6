# -*- coding: utf-8 -*-
"""The C1 claim rows are readable — admin-only, and they are the missing instrument.

WHY THIS EXISTS. On 01.12.2026 four parallel paid calls from one payer settled;
three were answered `401 replay_detected` and **one was served**. Nothing could say
why, because the claim row is the only record of whether an attempt claimed a
hash, delivered a response, or was admitted as a recovery — and **no surface
exposed one**, not even the admin view. `consumed_total` says how many; these say
what happened to each.

The four columns are the whole question: `consumed_at` is when a hash was taken,
`delivered_at` whether a response went out for it, `retry_claimed_at` whether a
recovery was admitted, and `endpoint` binds the claim to a route (H2).

ADMIN-ONLY, and ABSENT rather than null for everyone else — a row carries
`tx_hash`, which is what `/api/sales` sells (F-01). So these tests pin BOTH
directions: the paid read has the rows, and the free read does not.
"""
import importlib
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


@pytest.fixture()
def dash(monkeypatch):
    return importlib.import_module("main")


def _guards(payload):
    return payload["sections"]["guards"]


def test_the_free_payload_does_not_carry_the_claim_rows(dash):
    """F-01: the hash is what /api/sales sells, so it stays off the free board."""
    payload = dash._canonical_dashboard_payload()
    guards = _guards(payload)
    assert "recent_claims" not in guards, (
        "the claim rows carry tx_hash and must be ABSENT from a free payload, "
        "not empty — an empty list is a different claim from a withheld one")
    assert "tx_hash" not in repr(guards), (
        "a tx_hash reached the free guards section")


def test_the_paid_read_carries_the_claim_rows(dash):
    """The admin/operator read is the one that has to answer 'what happened'."""
    payload = dash._canonical_dashboard_payload(include_sales_detail=True)
    guards = _guards(payload)
    assert "recent_claims" in guards, (
        "the operator read must carry the claim rows; without them the "
        "three-refusals-and-one-success case cannot be explained from any "
        "surface the service exposes")
    assert isinstance(guards["recent_claims"], list)


def test_the_list_says_how_much_of_the_table_it_is(dash):
    """A TRUNCATED LIST IS NOT EVIDENCE OF ABSENCE, and this cost a wrong reading.

    The first version returned the newest 25 of 171 rows, and the conclusion
    drawn from it was that three hashes were *"absent from the table"* when they
    were only absent from the newest 25. The two counts travel with the list so
    the difference is visible without counting by hand.
    """
    payload = dash._canonical_dashboard_payload(include_sales_detail=True)
    guards = _guards(payload)
    assert "claims_returned" in guards and "claims_total" in guards, (
        "the claim list must carry how many rows it returned and how many the "
        "table holds, or a partial read looks like a complete one")
    assert guards["claims_returned"] == len(guards["recent_claims"])
    assert guards["claims_total"] == guards["consumed_total"]


def test_the_free_read_carries_neither_the_rows_nor_their_counts(dash):
    """The counts are admin-only too: they belong to the rows they describe."""
    guards = _guards(dash._canonical_dashboard_payload())
    for key in ("recent_claims", "claims_returned", "claims_total"):
        assert key not in guards, (
            "%s is part of the claim-row read and must be ABSENT from a free "
            "payload, not empty" % key)


def test_the_store_returns_the_columns_the_question_needs(tmp_path):
    """Built on a real store, because the local ledger has no payment_guards."""
    store_module = importlib.import_module("integrations.dashboard_store")
    store = store_module.DashboardStore(tmp_path / "claims.sqlite")
    assert store.claim_payment_tx("0x" + "ab" * 32, endpoint="/api/sales",
                                  payer="0xpayer", amount_usdc=0.005) is True
    rows = store.recent_payment_claims(10)
    assert len(rows) == 1, rows
    row = rows[0]
    for column in ("tx_hash", "endpoint", "payer", "amount_usdc",
                   "consumed_at", "delivered_at", "retry_claimed_at",
                   "block_number", "delivered"):
        assert column in row, "%s missing from the claim row" % column
    assert row["endpoint"] == "/api/sales"
    assert row["consumed_at"], "a claim with no consumed_at cannot be ordered"
    assert row["delivered_at"] is None, (
        "nothing has been delivered yet, and the row must say so rather than "
        "leaving the reader to infer it")
    assert row["delivered"] is False


def test_a_delivered_claim_says_so(tmp_path):
    """The one column that decides whether a refusal was correct."""
    store_module = importlib.import_module("integrations.dashboard_store")
    store = store_module.DashboardStore(tmp_path / "delivered.sqlite")
    tx = "0x" + "cd" * 32
    assert store.claim_payment_tx(tx, endpoint="/api/bot-status") is True
    assert store.mark_payment_delivered(tx) is True
    row = store.recent_payment_claims(10)[0]
    assert row["delivered_at"], "the stamp was set but the row does not show it"
    assert row["delivered"] is True


def test_an_unreadable_store_returns_nothing_rather_than_raising(monkeypatch):
    """Telemetry must never take the board down — the 14.09 rule.

    Driven through the real method with its query broken, because a stub that
    raises proves only that a stub can raise.
    """
    store_module = importlib.import_module("integrations.dashboard_store")
    import tempfile
    store = store_module.DashboardStore(
        os.path.join(tempfile.mkdtemp(), "broken.db"))

    def boom(*args, **kwargs):
        raise RuntimeError("lock backend down")

    # `_run` lives on the history store, not on the facade.
    monkeypatch.setattr(store.history, "_run", boom)
    assert store.recent_payment_claims(10) == [], (
        "an unreadable lock must report NO claims rather than raising into the "
        "dashboard build — the caller cannot tell an outage from an empty list, "
        "which is why `payment_guard_stats` carries `stats_error`")


def test_the_reader_reports_its_own_failure(dash):
    """The absence of a row list must be distinguishable from an outage."""
    import integrations.dashboard_store as ds
    source = open(ds.__file__, encoding="utf-8").read()
    assert "recent_payment_claims unavailable" in source, (
        "the reader must log its failure instead of silently returning nothing")


def test_the_rows_are_read_only_for_a_caller_who_cannot_see_them(dash):
    """A free request must not pay for a query whose answer it is not given."""
    source = open(os.path.join(ROOT, "main.py"), encoding="utf-8").read()
    at = source.index("guard_claim_rows = (")
    block = source[at:at + 400]
    assert "if include_sales_detail else []" in block, (
        "the claim rows are read for every caller; a free request should not "
        "pay for a query whose answer it will not be given")
