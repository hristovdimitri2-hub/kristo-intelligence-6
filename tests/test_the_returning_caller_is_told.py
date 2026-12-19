"""Every caller of `/api/v1/signal` is told that a route for returning callers exists.

**MEASURED 19.12.2026, and it is the first real customer this service has had:** `0xa19f6215…accc` bought
`/api/v1/signal` **eleven times over 90.4 days** — *09-16, 09-23, 09-30, 10-07 … 12-16* — **a weekly cadence
nobody designed, and it kept paying when the price rose from $0.003 to $0.010.**

**We believed we had no repeat buyers.** *We had one, and we were reading "zero organic" — a figure from
somebody else's rule — as if it meant "zero repeat".*

**And `/api/v1/since` was built for exactly that caller** *— the only route here whose value comes from the
caller having called BEFORE.* **The subscriber has never been told it exists, because a wallet cannot be
emailed and this response is the only channel we have to the person paying us.**

**Why the view is called directly rather than through HTTP:** *`/api/v1/signal` is paid, so a plain request
gets the 402 and never reaches the body.* **The thing under test is the body, so the test calls the function
that builds it inside a request context.** *Reaching the body through the paywall would test the paywall
instead, and it is already tested elsewhere.*
"""

import pytest


@pytest.fixture()
def signal_body(monkeypatch):
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    import main

    with main.app.test_request_context("/api/v1/signal"):
        payload = main.api_signal()
    # the route returns a jsonify-like object; decode it to a dict
    body = payload.get_json() if hasattr(payload, "get_json") else payload
    return body if isinstance(body, dict) else (body[0] if isinstance(body, tuple) else {})


def test_the_signal_response_names_the_route_for_returning_callers(signal_body):
    """The channel to the one paying customer we have must not be removable by accident."""
    note = signal_body.get("delta_route")
    assert note, (
        "the signal response no longer tells a returning caller that /api/v1/since exists — and that "
        "response is the only channel this service has to a payer, because a wallet cannot be emailed")
    assert "/api/v1/since" in note, "the note must name the route, not describe it"


def test_the_note_says_what_makes_that_route_different(signal_body):
    """A name is not enough: the reason to switch is that it carries the CHANGE."""
    note = str(signal_body.get("delta_route", "")).lower()
    assert "change" in note, (
        "the note does not say the delta route returns what changed, which is the only reason a "
        "scheduled caller would want it")
