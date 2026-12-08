# -*- coding: utf-8 -*-
"""State the refund policy before the buyer pays, not after something breaks.

WHY THIS FILE EXISTS. Three independent readings this week said the same thing about why an agent
does not come back, and only one of them was about price:

* a seller in `verify-seller`'s own layer (**Argus**, in the 08.12 stack snapshot) advertises
  **"6 completed, 5 rejected with full USDC refund"** as a headline figure;
* a `wg-identity` commenter named it as the cheapest fix there is — *"a seller who simply publishes
  'errors after payment, the amount is refunded to the payer's wallet' removes most of the fear
  without any escrow"*;
* and the market data says price is not the differentiator: the sellers over $1,000 charged about
  the same per call as everyone else.

**We have refunded — once, correctly, with the transaction hashes attached to the reviews — and had
never said so anywhere a buyer reads before paying.** The policy is now a field in every 402, and
these tests keep it there and keep it honest.
"""
from __future__ import annotations

import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

import main  # noqa: E402


@pytest.fixture()
def client():
    main.app.config["TESTING"] = True
    return main.app.test_client()


def test_every_paid_route_states_its_refund_policy(client):
    missing = []
    for route in main.REAL_X402_ROUTES:
        body = client.get(route["endpoint"]).get_json() or {}
        if "refund_policy" not in body:
            missing.append(route["endpoint"])
    assert not missing, (
        "these paid routes do not state a refund policy in their 402: %s" % missing)


def test_the_policy_names_what_qualifies_and_what_does_not(client):
    """A policy that only reassures is not a policy. The limits are the useful half.

    **AND THIS TEST WAS WRONG FIRST, in the same class as every substring trap this project keeps
    finding:** it asserted `"shall" not in policy[...]` to rule out legalese, and the honest text
    contains the word **"shallow"** — *"'the analysis was shallow' is not [verifiable]"*. The
    assertion failed against a policy that was right, which is the `== 8` matching `== 8453` trap
    one file over: a substring is not a word.
    """
    import re

    policy = client.get("/api/v1/signal").get_json()["refund_policy"]
    for field in ("applies_to", "how", "precedent", "does_not_apply_to"):
        assert policy.get(field), "the policy omits %r" % field
    # The honest half: a correct delivery of poor quality is not covered, and it says so.
    assert "QUALITY" in policy["does_not_apply_to"].upper()
    # Legalese, ruled out by WORD rather than by substring.
    assert not re.search(r"\bshall\b", policy["does_not_apply_to"], re.I), (
        "the policy drifted into contract language")


def test_the_precedent_is_a_number_we_can_point_at(client):
    """The claim that we have actually done this must be checkable, not just asserted."""
    precedent = client.get("/api/v1/signal").get_json()["refund_policy"]["precedent"]
    assert "0.060000" in precedent, (
        "the precedent must carry the exact amount of the one refund we have made")
    assert "401" in precedent, "and the failure that caused it"


def test_no_free_route_claims_a_refund_policy_it_does_not_need(client):
    """A free route has nothing to refund; a policy there is noise at best."""
    sample = client.get("/api/v1/signal/sample").get_json() or {}
    assert "refund_policy" not in sample
