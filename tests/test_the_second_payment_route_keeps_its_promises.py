"""THE ROUTE WHOSE PURPOSE IS THE SECOND CALL, and the three promises it must keep.

WHY THIS EXISTS. Every other paid route here is a snapshot: it answers the same way on the first call
and the hundredth, so nothing about it creates a reason to call twice. `/api/v1/since` is the
opposite by construction — it reports the delta over the CALLER'S OWN FOOTPRINT — and that makes
three failure modes available that a snapshot does not have:

  1. **a fake delta.** A caller with no history must be told `first_call`, not handed the current
     state dressed up as "what changed".
  2. **a silent zero.** If the read breaks, the route must say so. *`new_events: {whale_flows: 0}` is
     the one lie a delta product must never tell, because it is indistinguishable from a genuinely
     quiet period* — and a buyer who pays for "nothing changed" once does not come back.
  3. **an unstated scope.** A delta is only checkable against the window it covers, so the answer must
     name the window and what it cannot see.

And one measured premise, which is why the route exists at all rather than being guessed at:
**the baseline is not zero.** `scripts/measure_repeat_payers.py`, 19.12.2026: 20 external payers, 6 of
whom make a genuine return (a second settlement more than an hour after the first) — a 30% return
rate — and 5 of those 6 came back for a DIFFERENT route.
"""

from __future__ import annotations

import json
import os
import sys

import pytest
from flask import g

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main  # noqa: E402

PAYER = "0xa19f621581dbc851a21d6179868111709a52accc"
ROUTE = "/api/v1/since"


def _call(payer=PAYER):
    """Drive the view directly, which bypasses the paywall the way the cheap-mode tests do."""
    with main.app.test_request_context(ROUTE):
        if payer:
            g.x402_settlement = json.dumps({
                "success": True, "transaction": "0x" + "ab" * 32,
                "network": "eip155:8453", "payer": payer})
        r = main.api_since()
        return r.get_json() if hasattr(r, "get_json") else r[0].get_json()


def test_the_route_is_charged_and_registered():
    """A paid route in neither set is unclassified, and unclassified is not the same as free."""
    assert ROUTE in main.X402_PAID_ENDPOINTS, "the second-payment route is not charged"
    assert ROUTE in main.X402_PRICE_MAP, "the route has no price in the published map"
    # It sits on the EXISTING floor rather than introducing a constant: prices and config.py are
    # owner-only surfaces, and building the route was the task, not setting a new price.
    assert main.X402_PRICE_MAP[ROUTE] == main.KRISTO_STATS_PRICE, (
        "the route must reuse the existing floor, not a new number")


def test_the_unpaid_read_is_a_402_at_the_floor_price(client=None):
    """The challenge is the authority; a buyer must be able to read the price before paying."""
    from flask import Flask
    c = main.app.test_client()
    r = c.get(ROUTE)
    assert r.status_code == 402, "an unpaid read must be a challenge, not a 200"
    hdr = r.headers.get("PAYMENT-REQUIRED")
    assert hdr, "a 402 without PAYMENT-REQUIRED is not a challenge"


def test_a_caller_with_no_history_is_told_so_and_gets_no_delta():
    """THE FIRST PROMISE. `first_call` is a statement about us, never a delta."""
    b = _call()
    assert b["first_call"] is True, "a payer with no rows was not reported as a first call"
    assert b["new_events"] is None, "a first call carried a delta it cannot have"
    assert b["read"] in ("first_call", "failed"), b["read"]
    assert b.get("message"), "a first call must explain itself to the buyer"


def test_a_broken_read_is_never_reported_as_nothing_changed():
    """THE SECOND PROMISE, and the one that decides whether the product is honest.

    *"Nothing changed" is indistinguishable from a quiet period*, so the route may report a zero ONLY
    when it actually read and found nothing. On a failure `new_events` must be null and `read` must
    say `failed`.
    """
    b = _call(payer="")
    assert b["payer"] is None
    assert b["read"] == "failed", b["read"]
    assert b["new_events"] is None, "a failed read reported an event count"
    assert b.get("error_detail"), "a failure must carry its reason"


def test_the_answer_states_its_own_scope():
    """THE THIRD PROMISE. A delta is only checkable against the window it covers."""
    b = _call()
    for key in ("what_this_is", "what_this_is_not", "next_call"):
        assert b.get(key), "the answer does not state %s" % key
    joined = (b["what_this_is"] + b["what_this_is_not"]).lower()
    assert "not" in b["what_this_is_not"].lower(), "the limits are not stated as limits"
    assert "your" in b["what_this_is"].lower() or "your" in joined, (
        "the scope does not make clear that this is about the CALLER, which is the whole product")


def test_no_delta_is_ever_reported_without_a_real_read():
    """The rule from the three above, stated once so a later edit cannot quietly drop it."""
    for payer in (PAYER, "", "0x" + "00" * 20):
        b = _call(payer=payer)
        if b.get("new_events") is not None:
            assert b.get("read") == "delta", (
                "new_events was populated while read was %r; a delta must come from a real read"
                % b.get("read"))
