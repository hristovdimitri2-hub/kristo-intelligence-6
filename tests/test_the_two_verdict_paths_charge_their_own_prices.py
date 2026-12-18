"""TWO PATHS, TWO PRICES, AND NEITHER CAN SERVE THE OTHER'S PRODUCT.

WHY THIS EXISTS. The $0.005 cached verdict was deferred by three sessions because *"a
different price on the same route is impossible without the paywall charging by mode"* (§55).
The cure was to make it a PATH. That works only if three things stay true, and each is a way
this could quietly break:

  1. **the two paths charge their own prices** and not each other's;
  2. **the cheap path takes the cached branch WITHOUT being asked**, so a buyer who pays
     $0.005 does not receive the full audit and a buyer who pays $0.05 does not receive a
     cached one by accident;
  3. **the full route's behaviour is unchanged**, `?cached=1` included, because existing
     callers depend on it and no price was moved to make room for the new one.
"""

from __future__ import annotations

import base64
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config  # noqa: E402
import main  # noqa: E402
from app.blueprints import discovery  # noqa: E402

ADDRESS = "0x5f6d3f20282a8958c6607d7e17dc8c83b1f0ee74"
FULL = "/api/v1/verify-seller"
CHEAP = "/api/v1/verify-seller/cached"


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.setenv("ADMIN_API_TOKEN", "t")
    monkeypatch.setattr(main, "FREE_TIER_LIMIT", 0)
    main._free_tier_usage.clear()
    return main.app.test_client()


def amount_of(resp):
    hdr = resp.headers.get("PAYMENT-REQUIRED")
    assert hdr, "a 402 without PAYMENT-REQUIRED is not a challenge"
    d = json.loads(base64.b64decode(hdr + "=="))
    return int((d.get("accepts") or [{}])[0]["amount"])


def test_the_two_paths_charge_their_own_prices(client):
    main._free_tier_usage.clear()
    full = client.get(FULL)
    main._free_tier_usage.clear()
    cheap = client.get(CHEAP)
    assert full.status_code == 402 and cheap.status_code == 402
    assert amount_of(full) == int(round(config.KRISTO_VERIFY_SELLER_PRICE * 1_000_000)), (
        "the full audit no longer charges its own price")
    assert amount_of(cheap) == int(round(config.KRISTO_VERIFY_SELLER_CACHED_PRICE * 1_000_000)), (
        "the cheap path does not charge the cheap price")
    assert amount_of(cheap) < amount_of(full), "the cheap path is not cheaper"


def json_of(result):
    """The body of a view result, which is either a Response or a (Response, status) tuple.

    Measured 18.12.2026: the cheap branch returns `jsonify(...), 200` and the full path
    returns a bare `jsonify(...)`, so a test that assumed one shape failed on the other.
    *That inconsistency is not worth changing in the route -- a tuple carries a status and a
    bare response carries 200, and both are correct -- so the test reads both.*
    """
    if isinstance(result, tuple):
        result = result[0]
    return result.get_json()


def test_the_cheap_path_takes_the_cached_branch_without_being_asked():
    """THE ASSERTION THE PRODUCT RESTS ON.

    A buyer who pays $0.005 must receive the cached verdict, not the $0.05 audit -- and the
    decision is made on `request.path`, not on a query parameter, so a caller cannot buy the
    cheap product and receive the expensive one.
    """
    with main.app.test_request_context("%s?receiver=%s" % (CHEAP, ADDRESS)):
        body = json_of(discovery.verify_seller())
    assert body["read"] == "not_computed", (
        "the cheap path scanned the chain; it answered %r, and a $0.005 call may never do "
        "$0.05 of work" % body["read"])


def test_the_full_route_still_honours_the_cached_parameter():
    """Unchanged behaviour, because existing callers depend on it."""
    with main.app.test_request_context("%s?receiver=%s&cached=1" % (FULL, ADDRESS)):
        body = json_of(discovery.verify_seller())
    assert body["read"] == "not_computed", (
        "`?cached=1` on the full route stopped taking the cached branch")


def test_both_paths_are_charged_and_declared():
    """A route in neither set is unclassified, and unclassified is not the same as free."""
    for path in (FULL, CHEAP):
        assert path in main.X402_PAID_ENDPOINTS, "%s is not charged" % path
        assert path in main.X402_PRICE_MAP, "%s has no price in the published map" % path


def test_the_cheap_path_is_not_an_alias_of_the_full_one():
    """An alias would inherit the full price and defeat the whole step."""
    assert CHEAP not in main.X402_PATH_ALIASES, (
        "the cheap path was registered as an alias; an alias resolves its price from the "
        "canonical route, so it would charge $0.05 and the tier would not exist")
