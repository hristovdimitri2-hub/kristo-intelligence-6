# -*- coding: utf-8 -*-
"""The window we publish must be a window a client can actually sign.

WHY THIS FILE EXISTS. `maxTimeoutSeconds: 60` is published in every 402 challenge. A client
signs `validBefore = its own clock + maxTimeoutSeconds` and we check it against OUR clock.
So a client whose clock runs ahead of ours -- by more than its own round trip -- is refused
for signing exactly what we advertise.

Measured on the live service, 29.12.2026:

  * our test host's clock is 0.40 seconds AHEAD of the service's;
  * a signature built on the published 60s was refused HTTP 401 "authorization window too
    long: validBefore=... > now+60s" -- **two times out of two**;
  * the identical code signing 55s was served HTTP 200;
  * and the refusal's own message told the buyer "the facilitator did not settle this in
    time. Retry the same signed authorization; it is idempotent" -- the wrong cause, and
    advice that keeps failing because the same signature keeps the same window.

The cause of that second thing is a substring: the reason contains `maxTimeoutSeconds`, and
`timeout` was matched inside it. Both halves are guarded here, and both guards are shown to
refuse as well as to admit.
"""
from __future__ import annotations

import os
import sys
import time

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main  # noqa: E402
from services import connectors  # noqa: E402

PAYER = "0xE50c5212e8211639c49276dA190E248B83935763"
PAYTO = "0xB4FcF8ef52b5DC275924AeD2baE94FE6cb7fC844"
USDC = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"

#: The exact reason string the live service returned on 29.12.2026, before the fix.
LIVE_REASON = ("authorization window too long: validBefore=1798550172 > now+60s "
               "(maxTimeoutSeconds)")


def _payload(valid_before: int) -> dict:
    auth = {"from": PAYER, "to": PAYTO, "value": "5000",
            "validAfter": "0", "validBefore": str(valid_before),
            "nonce": "0x" + "33" * 32}
    return {
        "accepted": {"scheme": "exact", "network": "eip155:8453", "amount": "5000",
                     "asset": USDC, "payTo": PAYTO,
                     "extra": {"name": "USD Coin", "version": "2"}},
        "payload": {"signature": "0x" + "44" * 65, "authorization": auth},
    }


def _reqs() -> dict:
    return {"amount": "5000", "asset": USDC, "payTo": PAYTO}


def _window_problem(monkeypatch, client_signed_at: int, server_now: int) -> list:
    """Check a payload signed at `client_signed_at` against a server clock at `server_now`."""
    # The two clocks are genuinely different machines; the whole defect lives in the gap.
    monkeypatch.setattr(connectors.time, "time", lambda: server_now)
    return [p for p in connectors.precheck_payment_payload(
        _payload(client_signed_at + connectors._MAX_AUTH_WINDOW_SECONDS), _reqs())
        if "window too long" in p]


def test_the_published_window_survives_the_clock_gap(monkeypatch):
    """THE REGRESSION. A client signing the advertised 60s, with our clock 0.40s behind."""
    now = int(time.time())
    skew = 0.40
    problems = _window_problem(monkeypatch, client_signed_at=now,
                               server_now=int(now - skew))
    assert not problems, (
        "a buyer signing exactly the published maxTimeoutSeconds was refused: %r" % problems)


def test_a_window_wider_than_the_published_tolerance_is_still_refused(monkeypatch):
    """THE COUNTER-CASE. The bound must still be a bound: 120s is not admitted."""
    now = int(time.time())
    problems = _window_problem(monkeypatch, client_signed_at=now + 120,
                               server_now=now)
    assert problems, "a 120s authorization window was admitted; the bound stopped bounding"


def test_without_the_allowance_the_same_buyer_is_refused(monkeypatch):
    """A GUARD THAT HAS NEVER REFUSED IS NOT A GUARD -- so this makes the first test fail.

    Set the allowance to zero, which is exactly what the code did before this fix, and the
    buyer who signs the published window must be refused again. If this test ever passes,
    the first test is not measuring the allowance.
    """
    monkeypatch.setattr(connectors, "_AUTH_WINDOW_ENFORCED_SECONDS",
                        connectors._MAX_AUTH_WINDOW_SECONDS)
    now = int(time.time())
    problems = _window_problem(monkeypatch, client_signed_at=now, server_now=int(now - 0.40))
    assert problems, (
        "with no skew allowance the published window was still admitted, so the "
        "regression test above is not testing the allowance at all")


def test_the_enforced_window_is_the_published_one_plus_a_named_allowance():
    assert connectors._AUTH_WINDOW_ENFORCED_SECONDS == (
        connectors._MAX_AUTH_WINDOW_SECONDS + connectors._AUTH_WINDOW_CLOCK_SKEW_SECONDS)
    assert 0 < connectors._AUTH_WINDOW_CLOCK_SKEW_SECONDS <= 30, (
        "a skew allowance outside a sane range is a replay window wearing its name")


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.setenv("ADMIN_API_TOKEN", "t")
    monkeypatch.setattr(main, "FREE_TIER_LIMIT", 0)
    main._free_tier_usage.clear()
    return main.app.test_client()


def test_the_live_challenge_publishes_the_window_the_checker_enforces(client):
    """DRIFT GUARD. The number is written in three places; this is the only thing that
    compares them. `main.py` builds the envelope, `connectors.py` enforces the bound, and
    a hand-copy that drifts would silently refuse what the other surface advertises."""
    resp = client.get("/api/v1/signal")
    assert resp.status_code == 402, "the route did not answer with a challenge"
    accepts = (resp.get_json() or {}).get("accepts") or []
    assert accepts, "the challenge carries no accepts[]"
    published = accepts[0].get("maxTimeoutSeconds")
    assert published == connectors._MAX_AUTH_WINDOW_SECONDS, (
        "the challenge publishes maxTimeoutSeconds=%r and the checker enforces %r"
        % (published, connectors._MAX_AUTH_WINDOW_SECONDS))


def test_a_window_refusal_does_not_claim_the_facilitator_timed_out():
    """THE SECOND DEFECT. `timeout` used to match inside `maxTimeoutSeconds`."""
    message = main._payment_rejection_message(LIVE_REASON)
    assert "did not settle this in time" not in message, (
        "a window refusal is still reported as a facilitator timeout: %r" % message)
    assert "window" in message.lower(), (
        "the true cause is not led with: %r" % message)
    assert LIVE_REASON in message, "the verbatim reason must still travel with the message"


def test_a_real_facilitator_timeout_still_leads_with_the_timeout_message():
    """THE COUNTER-CASE for the same fix: matching on word boundaries must not have
    quietly deleted the mapping it was protecting."""
    message = main._payment_rejection_message("settlement timeout: facilitator gave up")
    assert "did not settle this in time" in message, (
        "a genuine timeout lost its message: %r" % message)
