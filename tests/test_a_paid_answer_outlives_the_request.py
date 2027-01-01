# -*- coding: utf-8 -*-
"""A paid answer must outlive the request that produced it.

**THE SIX RULES, and the file is named for the first one.** *The problem they repair is in our own
ledger: **nine settled calls that were never delivered**, newest 27.11.2026, and none of them ever claimed
by the retry path — because the settlement is durable and the answer was not.* **Sipiteno's audit and
HumanMirror's payment work arrived at the same contract inside one week, and the rules as agreed are:**

1. the response body is stored against the settling transaction, with the route and the time;
2. a settlement with no stored body is **settled, not delivered**;
3. the same settled transaction asking again gets **the stored body, with no second charge**;
4. nothing stored is said **clearly**, and never charged a second time;
5. the retrieval is bound to **that transaction AND that route**;
6. the body lives **thirty days**; the delivered/not-delivered indicator lives for ever.

*Every property below is one of those six or the refusal that keeps it honest — and the ones that matter
most are the refusals: a store that serves the wrong route's answer, or re-executes a route whose answer is
already held, is worse than no store at all.*
"""
from __future__ import annotations

import base64
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

TX = "0x" + "cd" * 32
OTHER_TX = "0x" + "ef" * 32
ROUTE = "/api/v1/signal"
OTHER_ROUTE = "/api/v1/whaleflow"
PAYER = "0x" + "11" * 20


def _proof_header(tx_hash: str, amount_usdc: float = 0.05) -> str:
    payload = {"payer": PAYER, "transaction_hash": tx_hash, "amount_usdc": amount_usdc}
    return base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip("=")


@pytest.fixture()
def paid(tmp_path, monkeypatch):
    """A client whose paid calls resolve offline, on its own store."""
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    import main
    from integrations.catalog_store import create_catalog_store
    from integrations.dashboard_store import DashboardStore

    monkeypatch.setattr(main, "catalog_store", create_catalog_store(tmp_path / "catalog.db"))
    dash = DashboardStore(tmp_path / "dashboard_state.db")
    monkeypatch.setattr(main, "dashboard_db", dash)
    monkeypatch.setattr(main, "FREE_TIER_LIMIT", 0)
    monkeypatch.setattr(main, "_free_tier_usage", {})
    monkeypatch.setattr(main, "_paid_calls_usage", {})
    monkeypatch.setattr(main, "_verified_payments", set())
    monkeypatch.setattr(main, "_latest_signals", {
        "generated_at": "2027-01-01T00:00:00+00:00",
        "signals": [{"token": "ETH", "action": "monitor", "confidence": 0.5,
                     "price_usd": 2500.0, "reasoning": "fixture", "note": ""}],
    })
    monkeypatch.setattr(main, "_sales_history", [
        {"tx_hash": TX, "token": "USDC", "amount_usd": 0.05, "sender": PAYER},
        {"tx_hash": OTHER_TX, "token": "USDC", "amount_usd": 0.05, "sender": PAYER},
    ])
    return main.app.test_client(), main, dash


def _call(client, tx, path=ROUTE):
    """A paid call on the self-described proof rail, exactly as `test_payment_guards`
    drives it: the header is `X-Payment-Proof`, and the proof resolves offline."""
    return client.get(path, headers={"X-Payment-Proof": _proof_header(tx)})


# ── rule 1: the answer is kept ───────────────────────────────────────────────

def test_a_paid_call_delivers_and_keeps_what_it_delivered(paid):
    client, _main, dash = paid

    response = _call(client, TX)

    assert response.status_code == 200, response.status_code
    stored = dash.stored_paid_response(TX, ROUTE)
    assert stored is not None, "the answer went out and nothing was kept"
    assert stored["body"] == response.get_data(as_text=True), (
        "the stored answer is not the answer that was delivered")
    assert stored["status_code"] == 200, stored["status_code"]


def test_an_error_is_not_a_product_and_is_not_stored(paid, monkeypatch):
    """*A 500 is not what anybody bought.* Only a delivered 2xx answer is kept."""
    client, main, dash = paid
    monkeypatch.setattr(main, "_latest_signals", {})     # makes the route refuse

    response = _call(client, TX)

    assert response.status_code != 200, response.status_code
    assert dash.stored_paid_response(TX, ROUTE) is None, (
        "a refusal was stored as a product")


# ── rule 3: the same settlement asking again ─────────────────────────────────

def test_the_same_settlement_asking_again_is_served_from_the_store(paid):
    """**The whole point: a settlement that already bought this route is owed the
    answer, not a demand to pay again.**"""
    client, _main, dash = paid

    first = _call(client, TX)
    second = _call(client, TX)

    assert first.status_code == 200, first.status_code
    assert second.status_code == 200, (
        "the retry of a paid call was refused: %s" % second.status_code)
    assert second.headers.get("X-Stored-Answer") == "true", dict(second.headers)
    assert second.get_data(as_text=True) == first.get_data(as_text=True), (
        "the retry got a different answer than the payment bought")
    assert dash.paid_response_census()["bodies_held"] == 1, (
        "serving the stored answer wrote a second copy")


def test_serving_the_stored_answer_does_not_charge_again(paid):
    """One payment, one product, however many times the buyer asks."""
    client, _main, dash = paid
    _call(client, TX)

    before = dash.payment_guard_row(TX)
    _call(client, TX)
    after = dash.payment_guard_row(TX)

    assert before["consumed_at"] == after["consumed_at"], (
        "the retry moved the settlement")
    assert after["delivered_at"] == before["delivered_at"], after["delivered_at"]


def test_the_retry_is_served_and_not_re_executed(paid, monkeypatch):
    """**The route must not run a second time**, and this is how to see it.

    *If the retry re-executed `/api/v1/signal`, the answer would follow whatever the
    engine holds NOW — so the test changes what the engine holds between the two calls.
    A stored answer ignores the change; a re-execution cannot.* **This is the property
    that separates "we kept the product" from "we made a new one", and without it a
    served retry could quietly be a different product than the one that was paid for.**
    """
    client, main, _dash = paid
    first = _call(client, TX)
    assert first.status_code == 200, first.status_code

    monkeypatch.setattr(main, "_latest_signals", {
        "generated_at": "2027-01-01T00:00:00+00:00",
        "signals": [{"token": "BTC", "action": "SELL", "confidence": 0.99,
                     "price_usd": 1.0, "reasoning": "different engine state",
                     "note": ""}],
    })

    second = _call(client, TX)

    assert second.headers.get("X-Stored-Answer") == "true", dict(second.headers)
    assert second.get_data(as_text=True) == first.get_data(as_text=True), (
        "the retry re-executed the route and returned a NEW product")
    assert "BTC" not in second.get_data(as_text=True), (
        "the live engine's newer answer leaked into a stored delivery")


# ── rule 5: the route is part of the key ─────────────────────────────────────

def test_the_stored_answer_is_bound_to_the_route(paid):
    """*A payment that settled against one route must not fetch another route's
    answer, or one payment buys two products.*"""
    client, _main, dash = paid
    first = _call(client, TX)

    assert dash.stored_paid_response(TX, ROUTE) is not None
    assert dash.stored_paid_response(TX, OTHER_ROUTE) is None, (
        "the same transaction found an answer on another route")

    other = _call(client, TX, path=OTHER_ROUTE)

    assert other.headers.get("X-Stored-Answer") is None, (
        "another route's answer was served for this settlement")
    assert other.get_data(as_text=True) != first.get_data(as_text=True)


def test_an_empty_answer_is_not_stored_so_it_can_never_be_served(paid):
    """An empty body is not a product — and a stored empty one would be served as a
    200 that says nothing, which is the worst of both."""
    _client, _main, dash = paid

    assert dash.store_paid_response(TX, ROUTE, "", 200, "application/json") is False
    assert dash.stored_paid_response(TX, ROUTE) is None


# ── rule 2 and rule 4: what a settlement with no answer says ─────────────────

def test_a_settlement_with_no_stored_answer_never_looks_like_a_success(paid):
    """Rule 4's shape: nothing stored is said clearly and never charged again.

    *The state is manufactured the honest way — the body expires past its horizon
    while the settlement stays — because that is precisely the state of the nine
    historical failures, and it is the state a store that is simply EMPTY is in.*
    """
    client, _main, dash = paid
    _call(client, TX)
    with _aged(dash, days=31):
        assert dash.purge_paid_responses() == 1
    assert dash.stored_paid_response(TX, ROUTE) is None

    retry = _call(client, TX)

    assert retry.headers.get("X-Stored-Answer") is None, (
        "an answer was served for a transaction with nothing stored")
    assert not (retry.status_code == 200 and not retry.get_data()), (
        "a paid retry with nothing stored answered with an empty 200")
    assert retry.status_code in (401, 402, 409, 425), (
        "the refusal does not say what state the settlement is in: HTTP %s"
        % retry.status_code)


# ── the store's own contract ─────────────────────────────────────────────────

def test_the_first_answer_for_a_key_wins(paid):
    """*The buyer paid for the answer that was produced.* A store that can be
    rewritten is a store that can rewrite history."""
    _client, _main, dash = paid

    assert dash.store_paid_response(TX, ROUTE, '{"first": true}') is True
    assert dash.store_paid_response(TX, ROUTE, '{"second": true}') is False
    assert dash.stored_paid_response(TX, ROUTE)["body"] == '{"first": true}'


def test_the_body_expires_on_the_horizon_and_the_indicator_does_not(paid):
    """Rule 6, and the two halves are deliberately different lengths of time."""
    _client, _main, dash = paid
    dash.store_paid_response(TX, ROUTE, '{"ok": true}')
    dash.claim_payment_tx(TX, endpoint=ROUTE, payer=PAYER, amount_usdc=0.01)
    dash.mark_payment_delivered(TX)

    with _aged(dash, days=31):
        assert dash.purge_paid_responses() == 1, "the aged body was not purged"

    assert dash.stored_paid_response(TX, ROUTE) is None, "the body outlived its horizon"
    row = dash.payment_guard_row(TX)
    assert row is not None and row["delivered_at"], (
        "the delivered indicator was purged with the body — a buyer could no longer "
        "learn what happened to their money")


class _aged:
    """Move the stored answer's timestamp back in time, then let the caller purge.

    *The purge compares `created_at` against a horizon, so the honest way to test the
    horizon is to age the row rather than to shorten the horizon past its clamp.*
    **This is the one place a test reaches into the store directly, and it is deliberate:
    `store_paid_response` will not let a caller choose `created_at`, because a store that
    can be back-dated is a store whose horizon means nothing.**
    """

    def __init__(self, store, days: int):
        self.store = store
        self.days = days

    def __enter__(self):
        from datetime import datetime, timedelta, timezone
        aged = (datetime.now(timezone.utc) - timedelta(days=self.days)).isoformat()
        # `DashboardStore` is a thin wrapper over `HistoryStore`, and the store's API
        # deliberately offers no way to back-date a row.
        self.store.history._run("UPDATE paid_responses SET created_at = ?", (aged,))
        return self

    def __exit__(self, *exc):
        return False


def test_the_census_counts_what_is_held_and_what_is_missing(paid):
    """*The number the six rules are judged by*: bodies held, and settled calls with
    no body — which is exactly the class of the nine historical failures."""
    _client, _main, dash = paid
    dash.store_paid_response(TX, ROUTE, '{"ok": true}')
    dash.claim_payment_tx(TX, endpoint=ROUTE, payer=PAYER, amount_usdc=0.01)
    dash.claim_payment_tx(OTHER_TX, endpoint=ROUTE, payer=PAYER, amount_usdc=0.01)

    census = dash.paid_response_census()

    assert census["bodies_held"] == 1, census
    assert census["by_route"] == {ROUTE: 1}, census
    assert census["settled_without_a_body"] == 1, (
        "a settlement with no stored body was not counted: %s" % census)
