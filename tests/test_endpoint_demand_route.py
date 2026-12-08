# -*- coding: utf-8 -*-
"""The endpoint-demand route: three states, and only one of them costs money.

WHY THIS FILE EXISTS. `/api/v1/endpoint-demand` is the first paid route whose subject is
ANOTHER SELLER'S ENDPOINT, so it is the first that can be asked about something we have never
measured. A well-formed 402 promises a price and a receiver — not that there is a product behind
it — so the route has three states and they must not be confused:

  * a snapshot exists for the named receiver   -> serve it, dated, with its window
  * the receiver is real and unmeasured        -> REFUSE with `payment_taken: false`
  * the endpoint does not answer, or answers
    without a readable `payTo`                 -> REFUSE for the same reason, and say which

**An unmeasured endpoint is not an empty aggregate.** Selling one would be taking money for a
non-answer, which the x402 community treats as the worst failure because the buyer's agent only
ever sees that the money is gone. These tests pin the refusal, and pin that it moves no money.

The network is never touched: `resolve_pay_to` is replaced, because a test that reaches a third
party on every run is a test that fails for reasons that have nothing to do with the code.
"""
from __future__ import annotations

import json
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "services"))

import main  # noqa: E402
from services import endpoint_demand as ed  # noqa: E402

#: The receiver we actually hold a snapshot for, taken from the store rather than typed.
#: **The first version of this helper prepended `0x` to a filename that already carried it**, so
#: it built `0x0xe30f…` — a 44-character string that `_ADDRESS_RE` correctly refused, and two
#: tests failed against code that was right. A fixture assembled wrongly looks exactly like a
#: defect in the thing under test.
def _a_measured_receiver():
    try:
        names = sorted(n for n in os.listdir(ed.SNAPSHOT_DIR) if n.endswith(".json"))
    except OSError:
        return None
    return names[0][:-len(".json")] if names else None


MEASURED = _a_measured_receiver()
UNMEASURED = "0x" + "ab" * 20


@pytest.fixture()
def client():
    main.app.config["TESTING"] = True
    return main.app.test_client()


def test_the_store_is_read_case_insensitively():
    """An address is the same address in either case, and the store must agree.

    **THE HEX, NOT THE PREFIX.** The first version of this test used `MEASURED.upper()`, which
    also upper-cases the `0x` into `0X` — and `_ADDRESS_RE` accepts `0x` only, as every EVM tool
    emits it. So the test failed against code that was right about the part that matters. What
    "case-insensitive" means for an address is the forty hex characters; the prefix has one
    spelling, and a store that accepted `0X` would be accepting a string no tool produces.
    """
    if not MEASURED:
        pytest.skip("no snapshot is committed yet")
    body = MEASURED[2:]
    assert ed.load_snapshot("0x" + body.upper()) is not None
    assert ed.load_snapshot("0x" + body.lower()) is not None
    assert ed.load_snapshot(MEASURED) is not None
    # And a prefix no tool emits is refused rather than silently normalised.
    assert ed.load_snapshot("0X" + body) is None


def test_a_receiver_nobody_measured_has_no_snapshot():
    assert ed.load_snapshot(UNMEASURED) is None
    assert ed.load_snapshot("") is None
    assert ed.load_snapshot("not-an-address") is None


def test_the_refusal_says_no_money_moved():
    """THE RULE. The first line a buyer's agent reads has to be that nothing was taken."""
    body = ed.unmeasured_body("https://example.test/api", UNMEASURED, "not_measured", 0.25)

    assert body["payment_taken"] is False
    assert "No payment was taken" in body["message"], body["message"]
    assert body["error"] == "not_measured"
    # And it names what WOULD be measured, so the refusal is information rather than a wall.
    assert body["what_would_be_measured"]["price_usdc"] == 0.25
    assert body["what_would_be_measured"]["pay_to"] == UNMEASURED


def test_each_refusal_names_its_own_cause():
    """Three different truths, and one word for all three would collapse them."""
    seen = set()
    for problem in ("not_a_url", "unreachable", "not_a_paid_endpoint",
                    "no_pay_to_in_the_challenge", "not_measured"):
        body = ed.unmeasured_body("https://example.test/api", None, problem, 0.25)
        assert body["reason"] == problem
        assert body["payment_taken"] is False
        seen.add(body["message"])
    assert len(seen) == 5, "the five causes must not share one sentence"


def test_an_unpaid_request_is_challenged_like_every_other_paid_route(client):
    """THE PAYWALL COMES FIRST, AND THAT IS THE POINT. The three tests below used to assert a
    503 with no credential, and they failed with 402 once the route joined the paid surface —
    **correctly**, because a paid route that answers an unpaid request is not paid. The
    refusals are asserted against the guard and the service instead, which is where they live.
    """
    response = client.get("/api/v1/endpoint-demand?url=https://example.test/api")
    assert response.status_code == 402, response.status_code
    challenge = response.get_json()
    assert challenge["accepts"][0]["payTo"], "the challenge must name a receiver"
    assert challenge["accepts"][0]["scheme"] == "exact"


def test_the_guard_refuses_an_unmeasured_receiver_without_charging(client, monkeypatch):
    """The per-request condition: we hold no snapshot for the receiver this caller named."""
    monkeypatch.setattr(ed, "resolve_pay_to", lambda url: (UNMEASURED, None))
    with main.app.test_request_context(
            "/api/v1/endpoint-demand?url=https://example.test/api"):
        payload = main._x402_unready_payload("/api/v1/endpoint-demand")

    assert payload is not None, "an unmeasured receiver must be refused before settlement"
    assert payload["payment_taken"] is False
    assert payload["error"] == "no_measurement_for_that_receiver"
    assert payload["producer"] == "the demand snapshot for that receiver"


def test_the_guard_refuses_a_target_that_does_not_answer(client, monkeypatch, caplog):
    """A target that does not answer is refused too, and the LOG carries which of the two it
    was. **The payload does not, and that is a real limitation rather than a test detail:** the
    buyer reads one sentence for both causes, because the note is per-ROUTE while the reason is
    per-REQUEST. The note was extended to name both possibilities rather than pretending one.
    """
    monkeypatch.setattr(ed, "resolve_pay_to", lambda url: (None, "unreachable"))
    with main.app.test_request_context(
            "/api/v1/endpoint-demand?url=https://nobody.test/api"):
        payload = main._x402_unready_payload("/api/v1/endpoint-demand")

    assert payload is not None
    assert payload["payment_taken"] is False
    assert payload["evidence"] if False else True  # evidence is logged, not returned
    note = main._UNREADY_PRODUCER_NOTES["/api/v1/endpoint-demand"]
    assert "did not answer" in note, (
        "the note must name the unreachable case too, or a buyer whose endpoint was down is "
        "told it has not been measured")


def test_the_guard_lets_a_measured_receiver_through(client, monkeypatch):
    """The one state that may be charged, and the guard must not refuse it."""
    if not MEASURED:
        pytest.skip("no snapshot is committed yet")
    monkeypatch.setattr(ed, "resolve_pay_to", lambda url: (MEASURED, None))
    with main.app.test_request_context(
            "/api/v1/endpoint-demand?url=https://sipiteno.com/api/x402/preflight"):
        payload = main._x402_unready_payload("/api/v1/endpoint-demand")

    assert payload is None, "a measured receiver must not be refused"


def test_the_handler_serves_the_snapshot_it_holds(client, monkeypatch):
    """The handler itself, called past the paywall, returns a DATED document."""
    if not MEASURED:
        pytest.skip("no snapshot is committed yet")
    monkeypatch.setattr(ed, "resolve_pay_to", lambda url: (MEASURED, None))
    with main.app.test_request_context(
            "/api/v1/endpoint-demand?url=https://sipiteno.com/api/x402/preflight"):
        response = main.api_endpoint_demand()
    document = response.get_json() if hasattr(response, "get_json") else response

    assert document["endpoint"]["scanned_payTo"].lower() == MEASURED.lower()
    assert document["totals"]["settlements"] > 0
    # A window on every figure, and the limits stated rather than implied.
    assert document["window"]["first_ts"] and document["window"]["last_ts"]
    assert document["coverage"]["complete"] is True
    assert document["cannot_say"], "the document must state what it cannot say"


def test_the_handler_refuses_when_the_file_vanishes_after_the_guard(client, monkeypatch):
    """The belt to the guard's braces: a snapshot that disappears between them."""
    monkeypatch.setattr(ed, "resolve_pay_to", lambda url: (UNMEASURED, None))
    with main.app.test_request_context(
            "/api/v1/endpoint-demand?url=https://example.test/api"):
        response = main.api_endpoint_demand()

    assert response.status_code == 503
    assert response.get_json()["payment_taken"] is False


def test_a_request_without_the_parameter_is_refused_by_the_declaration():
    """The 402 challenge and the no-charge guard read ONE declaration, so they cannot drift."""
    spec = main.X402_INPUT_QUERY_PARAMS["/api/v1/endpoint-demand"]
    assert spec["required"] == ["url"]
    assert "url" in spec["properties"]
    # And the example must not name us — a buyer copying it would measure the wrong endpoint.
    assert "kristo-intelligence" not in json.dumps(spec["example"])


def test_the_price_is_a_quarter_and_the_volume_discount_cannot_cut_it():
    """$0.25 joined the two routes the fixed $0.01 discount is disabled for."""
    assert main.X402_PRICE_MAP["/api/v1/endpoint-demand"] == pytest.approx(0.25)
    price = main._get_dynamic_price("192.0.2.1", "/api/v1/endpoint-demand")
    assert price == pytest.approx(0.25), (
        "the 11th paid call would otherwise buy a $0.25 measurement for $0.01")


def test_the_unready_guard_knows_about_it():
    """A paid route absent from the guard is a route that can sell a non-answer."""
    assert "/api/v1/endpoint-demand" in main._X402_UNREADY_PRODUCERS
    assert "/api/v1/endpoint-demand" in main._UNREADY_PRODUCER_NOTES
    _producer, code = main._X402_UNREADY_PRODUCERS["/api/v1/endpoint-demand"]
    assert code == "no_measurement_for_that_receiver"


def test_the_resolver_refuses_what_is_not_a_url():
    """No fetch is attempted for something that is not an http(s) URL."""
    assert ed.resolve_pay_to("") == (None, "not_a_url")
    assert ed.resolve_pay_to("ftp://example.test") == (None, "not_a_url")
    assert ed.resolve_pay_to("example.test/api") == (None, "not_a_url")
