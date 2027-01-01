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
    # THE BODY GOES, THE SETTLEMENT STAYS — and that is a different state from an expired one.
    # *Deleting it directly rather than ageing it keeps the settlement inside its horizon, which is what
    # makes this the `nothing_stored` case rather than the `response_expired` one.*
    with _aged(dash, days=31):
        assert dash.purge_paid_responses() == 1
    fresh = _fresh_settlement(dash)
    assert fresh is True, 'the settlement had to be brought back inside its horizon'
    assert dash.stored_paid_response(TX, ROUTE) is None

    retry = _call(client, TX)

    assert retry.headers.get("X-Stored-Answer") is None, (
        "an answer was served for a transaction with nothing stored")
    # ── AND IT SAYS SO, RATHER THAN BLAMING THE BUYER (01.01.2027, rules 2 and 4) ────────────────────
    # *Before this, the answer was `401 invalid_payment_proof`, whose text guesses that the transaction is
    # "unknown, already used, or below the required amount" — said to somebody who has already paid.*
    # **Now it is a state: `nothing_stored`, `settled: true`, `charged_now: false`, and no payment
    # challenge of any kind.**
    assert retry.status_code == 404, retry.get_data(as_text=True)[:200]
    payload = retry.get_json()
    assert payload["error"] == "nothing_stored", payload
    assert payload["settled"] is True and payload["charged_now"] is False, payload
    assert "PAYMENT-REQUIRED" not in retry.headers, dict(retry.headers)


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
        # AND THE SETTLEMENT IT BELONGS TO. *The horizon runs from settlement, and the body is written
        # seconds later, so aging only the body creates a state the service can never be in.* **The test
        # that found this asserted 410 and got 404, because the answer read the settlement while the
        # horizon read the body.**
        self.store.history._run(
            "UPDATE payment_guards SET consumed_at = ?, delivered_at = "
            "COALESCE(delivered_at, ?)", (aged, aged))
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


# ── THE REQUEST FINGERPRINT (gap G1, Sipiteno's guide, 01.01.2027) ───────────

#: A route that takes PARAMETERS, which is where the gap was: the cached seller audit is $0.005, answers
#: without reading the chain, and returns 200 on an empty cache. *The route is the point — on a path with no
#: parameters the fingerprint can never differ, so a test on `/api/v1/signal` would prove nothing.*
PARAM_ROUTE = "/api/v1/verify-seller/cached"
RECEIVER_A = "0x" + "aa" * 20
RECEIVER_B = "0x" + "bb" * 20
ALIAS_ROUTE = "/api/v1/trading-signals"          # declared: folds to ROUTE


def test_a_payment_buys_the_request_it_paid_for_not_merely_the_route(paid):
    """**G1: one payment must not retrieve a DIFFERENT request's answer on the same route.**

    *Rule 5 forbids one payment buying two products, and the query string is the second way to buy one.*
    **The first request is stored; the second names another receiver and must be refused rather than served
    the first receiver's report.**
    """
    client, _main, dash = paid

    first = _call(client, TX, path="%s?receiver=%s&days=7" % (PARAM_ROUTE, RECEIVER_A))
    assert first.status_code == 200, first.get_data(as_text=True)[:200]

    same = _call(client, TX, path="%s?receiver=%s&days=7" % (PARAM_ROUTE, RECEIVER_A))
    assert same.status_code == 200, same.get_data(as_text=True)[:200]
    assert same.headers.get("X-Stored-Answer") == "true", dict(same.headers)
    assert same.get_data(as_text=True) == first.get_data(as_text=True)

    changed = _call(client, TX, path="%s?receiver=%s&days=7" % (PARAM_ROUTE, RECEIVER_B))
    assert changed.status_code == 409, changed.get_data(as_text=True)[:300]
    assert changed.get_json()["error"] == "request_mismatch", changed.get_json()
    assert changed.get_json()["charged_now"] is False, changed.get_json()
    assert changed.get_data(as_text=True) != first.get_data(as_text=True), (
        "a changed request was served the answer bought for another request")

    assert dash.paid_response_census()["bodies_held"] == 1, dash.paid_response_census()


def test_the_parameter_order_is_not_part_of_the_request(paid):
    """*Two clients that send the same parameters in a different order asked the same question.*

    A fingerprint that sorts is a fingerprint that does not refuse a buyer for the order of their query
    string.
    """
    client, _main, _dash = paid

    first = _call(client, TX, path="%s?receiver=%s&days=7" % (PARAM_ROUTE, RECEIVER_A))
    assert first.status_code == 200, first.get_data(as_text=True)[:200]

    reordered = _call(client, TX, path="%s?days=7&receiver=%s" % (PARAM_ROUTE, RECEIVER_A))

    assert reordered.status_code == 200, reordered.get_data(as_text=True)[:200]
    assert reordered.headers.get("X-Stored-Answer") == "true", dict(reordered.headers)


# ── THE HONEST ANSWERS (gap G2) ──────────────────────────────────────────────

def test_an_expired_answer_says_expired_and_never_charges_again(paid):
    """**G2: past the horizon the answer is gone and the buyer is told which state they are in.**

    *410 `response_expired`, the delivery flag carried from the settlement row, `charged_now: false`, and no
    payment challenge — because "pay again" is the one thing a settled buyer must never be told.*
    """
    client, _main, dash = paid
    _call(client, TX)
    with _aged(dash, days=31):
        assert dash.purge_paid_responses() == 1

    retry = _call(client, TX)

    assert retry.status_code in (404, 410), retry.get_data(as_text=True)[:200]
    payload = retry.get_json()
    assert payload["error"] == "response_expired", payload
    assert payload["settled"] is True and payload["delivered"] is True, payload
    assert payload["charged_now"] is False, payload
    assert "PAYMENT-REQUIRED" not in retry.headers, dict(retry.headers)


def test_a_settlement_with_no_stored_body_is_a_state_not_a_reproach(paid):
    """Rule 2's own case: **settled, not delivered** — said in those words.

    *The nine historical rows are exactly this state, and the answer they would get today is the one this
    asserts.*
    """
    _client, _main, dash = paid
    dash.claim_payment_tx(TX, endpoint=ROUTE, payer=PAYER, amount_usdc=0.01,
                          fingerprint="whatever-the-original-was")
    row = dash.payment_guard_row(TX)
    assert row["delivered_at"] is None, row

    import main as main_module
    with main_module.app.test_request_context(ROUTE):
        response, status = main_module._nothing_stored_response(TX, ROUTE, row)

    assert status == 404, status
    payload = response.get_json()
    assert payload["delivered"] is False and payload["charged_now"] is False, payload
    assert "not been charged again" in payload["message"].lower(), payload["message"]


# ── THE DECLARED ALIASES (gap G4) ────────────────────────────────────────────

def test_a_payment_through_a_declared_alias_is_found_under_its_canonical_path(paid):
    """**G4: a declared alias is the same product, and the settlement must be retrievable under either name.**

    *`X402_PATH_ALIASES` already folded aliases for pricing and for required fields — never for the keys that
    bind a payment to a product, so a buyer who paid through the alias and retried on the canonical path
    would have been told nothing was stored for a payment they had made.*
    """
    client, _main, dash = paid

    paid_via_alias = _call(client, TX, path=ALIAS_ROUTE)
    assert paid_via_alias.status_code == 200, paid_via_alias.get_data(as_text=True)[:200]
    assert dash.stored_paid_response(TX, ROUTE) is not None, (
        "the answer was not stored under the canonical route")

    canonical_retry = _call(client, TX, path=ROUTE)

    assert canonical_retry.status_code == 200, canonical_retry.get_data(as_text=True)[:200]
    assert canonical_retry.headers.get("X-Stored-Answer") == "true", dict(canonical_retry.headers)
    assert canonical_retry.get_data(as_text=True) == paid_via_alias.get_data(as_text=True)


def test_the_alias_fold_is_the_one_the_code_publishes(paid):
    """*The test above would pass if the two routes happened to share a key by accident.*

    This asserts the mechanism: the alias is declared, and the fold is what binds the payment.
    """
    from main import X402_PATH_ALIASES, _canonical_endpoint

    assert X402_PATH_ALIASES.get(ALIAS_ROUTE) == ROUTE, X402_PATH_ALIASES.get(ALIAS_ROUTE)
    assert _canonical_endpoint(ALIAS_ROUTE) == ROUTE
    assert _canonical_endpoint(ROUTE) == ROUTE, "the canonical route must fold to itself"
    assert _canonical_endpoint("/api/v1/undeclared-thing") == "/api/v1/undeclared-thing", (
        "an undeclared path must not be folded into anything")


# ── THE TWO TEST-ONLY PAUSES (the switches Sipiteno's run needs) ─────────────

#: A route that is NOT the canonical signal route, so arming the pause cannot disturb the tests above.
PAUSE_ROUTE = "/api/bot-status"


def _arm_pause(monkeypatch, when, route=PAUSE_ROUTE, seconds="2"):
    monkeypatch.setenv("KRISTO_TEST_PAUSE_ROUTE", route)
    monkeypatch.setenv("KRISTO_TEST_PAUSE_WHEN", when)
    monkeypatch.setenv("KRISTO_TEST_PAUSE_SECONDS", seconds)


def test_both_pauses_are_off_unless_armed(monkeypatch):
    """**A test hook in a paid path must be inert by default.**

    *With no switch set, neither moment does anything — and this is asserted rather than assumed, because the
    failure of an always-on pause is an outage rather than a bad test result.*
    """
    import main

    monkeypatch.delenv("KRISTO_TEST_PAUSE_ROUTE", raising=False)
    monkeypatch.delenv("KRISTO_TEST_PAUSE_WHEN", raising=False)
    with main.app.test_request_context(PAUSE_ROUTE):
        started = main.time.monotonic()
        main._test_pause(main.TEST_PAUSE_AFTER_EFFECT)
        main._test_pause(main.TEST_PAUSE_AFTER_SETTLEMENT)
        elapsed = main.time.monotonic() - started
    assert elapsed < 0.5, "an unarmed pause held the request for %.2fs" % elapsed


def test_a_pause_holds_only_its_own_route_and_its_own_moment(monkeypatch):
    """*Two ways to be wrong, and both are checked: the pause must not touch another route, and it must not
    fire at the other moment.*"""
    import main

    _arm_pause(monkeypatch, main.TEST_PAUSE_AFTER_EFFECT)

    with main.app.test_request_context("/api/v1/signal"):        # a different route
        started = main.time.monotonic()
        main._test_pause(main.TEST_PAUSE_AFTER_EFFECT)
        assert main.time.monotonic() - started < 0.5, "the pause touched another route"

    with main.app.test_request_context(PAUSE_ROUTE):             # the right route, the other moment
        started = main.time.monotonic()
        main._test_pause(main.TEST_PAUSE_AFTER_SETTLEMENT)
        assert main.time.monotonic() - started < 0.5, "the pause fired at the wrong moment"


def test_a_pause_releases_as_soon_as_it_is_disarmed(monkeypatch):
    """**The run must be able to let the request go without waiting out the ceiling.**

    *One thread holds at the pause while the main thread disarms it; the release has to happen on the next
    half-second check rather than after the full hold — otherwise every run costs its maximum.*
    """
    import threading
    import main

    _arm_pause(monkeypatch, main.TEST_PAUSE_AFTER_EFFECT, seconds="30")
    released = threading.Event()

    def hold():
        with main.app.test_request_context(PAUSE_ROUTE):
            main._test_pause(main.TEST_PAUSE_AFTER_EFFECT)
        released.set()

    worker = threading.Thread(target=hold, daemon=True)
    started = main.time.monotonic()
    worker.start()
    main.time.sleep(1.0)
    monkeypatch.setenv("KRISTO_TEST_PAUSE_WHEN", "")             # disarm
    worker.join(timeout=5)

    assert released.is_set(), "the pause did not release after being disarmed"
    assert main.time.monotonic() - started < 5, "the release waited for the ceiling"


def test_a_forgotten_pause_cannot_outlive_its_ceiling(monkeypatch):
    """*The property that makes it safe to leave the code in place: a switch nobody turns off delays ONE
    request and then the service carries on.*"""
    import main

    _arm_pause(monkeypatch, main.TEST_PAUSE_AFTER_EFFECT, seconds="3600")   # absurd on purpose
    monkeypatch.setattr(main, "TEST_PAUSE_MAX_SECONDS", 2)

    with main.app.test_request_context(PAUSE_ROUTE):
        started = main.time.monotonic()
        main._test_pause(main.TEST_PAUSE_AFTER_EFFECT)
        elapsed = main.time.monotonic() - started

    assert 1.5 < elapsed < 5, "the ceiling did not bound the pause: %.2fs" % elapsed


def test_the_daily_aggregate_counts_settled_delivered_and_not(paid):
    """**Check 5's aggregate, and the invariant asserted rather than assumed.**

    *Three settlements, two delivered: the day and the route must show 3 / 2 / 1, and the row must say the
    invariant holds — with the two counts taken SEPARATELY, so the assertion can fail.*
    """
    _client, _main, dash = paid
    for suffix, route in ((("a1"), ROUTE), (("a2"), ROUTE), (("a3"), OTHER_ROUTE)):
        dash.claim_payment_tx("0x" + suffix * 32, endpoint=route, payer=PAYER, amount_usdc=0.01)
    dash.mark_payment_delivered("0x" + "a1" * 32)
    dash.mark_payment_delivered("0x" + "a3" * 32)

    rows = {row["route"]: row for row in dash.payment_delivery_daily()}

    assert rows[ROUTE]["settled"] == 2, rows[ROUTE]
    assert rows[ROUTE]["delivered"] == 1, rows[ROUTE]
    assert rows[ROUTE]["not_delivered"] == 1, rows[ROUTE]
    assert rows[OTHER_ROUTE]["settled"] == 1 and rows[OTHER_ROUTE]["delivered"] == 1, rows[OTHER_ROUTE]
    for row in rows.values():
        assert row["settled_equals_delivered_plus_not_delivered"] is True, row
        assert row["day"], row


def test_a_body_past_its_horizon_is_expired_even_though_it_is_still_on_disk(paid):
    """**The sharpest half of the thirty-day boundary, and the one the external run will hit.**

    *A deletion job that has not run yet must not extend the period: with the body still in the store and its
    timestamp past the horizon, retrieval answers `410 response_expired` rather than serving it.* **This is
    also exactly what the aged test record seeds, so the live check and this test assert the same thing.**
    """
    client, _main, dash = paid
    first = _call(client, TX)
    assert first.status_code == 200

    with _aged(dash, days=31):
        assert dash.stored_paid_response(TX, ROUTE) is not None, (
            "the body has to still be on disk for this test to mean anything")
        retry = _call(client, TX)

    assert retry.status_code == 410, retry.get_data(as_text=True)[:200]
    payload = retry.get_json()
    assert payload["error"] == "response_expired", payload
    assert payload["settled"] is True and payload["delivered"] is True, payload
    assert payload["charged_now"] is False, payload


def _fresh_settlement(store) -> bool:
    """Bring every settlement back inside its horizon, so a test can isolate "nothing stored".

    *The counterpart of `_aged`: one moves a purchase into the past, the other brings it back, and a test that
    wants one state rather than the other says which in one line.*
    """
    from datetime import datetime, timezone
    store.history._run("UPDATE payment_guards SET consumed_at = ?",
                       (datetime.now(timezone.utc).isoformat(),))
    return True
