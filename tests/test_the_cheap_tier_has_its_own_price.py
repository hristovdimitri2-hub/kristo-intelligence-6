"""The cheap tier's price is a constant, and this fails if it becomes a literal.

WHY THIS EXISTS. The $0.005 cached verdict has been deferred by three sessions, and the
reason each time is the same: *"a different price on the same route is impossible without the
paywall charging by mode"* (§55). The cure is not to teach the paywall a second dimension --
it is to make the cheap product a PATH, and for that path to have a price that lives in one
place like every other price in `config.py`.

This test pins the first half of that: the price exists, it is read from the environment, and
it is not the same number as the full audit. A constant that silently equalled
`KRISTO_VERIFY_SELLER_PRICE` would make the cheap tier pointless without anything failing.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import config  # noqa: E402


def test_the_cheap_price_exists_and_is_half_a_cent():
    assert hasattr(config, "KRISTO_VERIFY_SELLER_CACHED_PRICE"), (
        "the cheap tier has no price constant; the product cannot be priced without one")
    assert config.KRISTO_VERIFY_SELLER_CACHED_PRICE == 0.005, (
        "the owner decided $0.005 on 15.12.2026; this says %s"
        % config.KRISTO_VERIFY_SELLER_CACHED_PRICE)


def test_the_cheap_price_is_not_the_full_price():
    """A cheap tier that costs the same as the audit is not a tier."""
    assert config.KRISTO_VERIFY_SELLER_CACHED_PRICE < config.KRISTO_VERIFY_SELLER_PRICE, (
        "the cached verdict costs %s and the full audit %s -- the cheap tier is not cheaper"
        % (config.KRISTO_VERIFY_SELLER_CACHED_PRICE, config.KRISTO_VERIFY_SELLER_PRICE))
    ratio = config.KRISTO_VERIFY_SELLER_PRICE / config.KRISTO_VERIFY_SELLER_CACHED_PRICE
    assert ratio >= 5, (
        "the cheap tier is only %sx cheaper; at that ratio an agent has no reason to prefer "
        "it to the real audit" % ratio)


def test_the_cheap_price_is_read_from_the_environment():
    """Every price in this project is overridable without a deploy, for one reason."""
    src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "config.py"), encoding="utf-8").read()
    start = src.find("KRISTO_VERIFY_SELLER_CACHED_PRICE")
    assert start > 0
    block = src[max(0, start - 400):start + 200]
    assert "KRISTO_VERIFY_SELLER_CACHED_PRICE" in block and "os.getenv" in block, (
        "the cheap price is not read from the environment, so it cannot be changed without "
        "a deploy -- which is the defect that cost three rounds on the x402apis token")


def test_the_cheap_price_matches_the_floor_price():
    """$0.005 is the same number as `stats`, deliberately: two floors would be two stories.

    §55 argument 2: 'It is the same number as `stats`. So the catalogue has one floor and the
    buyer's mental model is simple: the cheap check is half a cent, the deep audit is five
    cents.'
    """
    assert config.KRISTO_VERIFY_SELLER_CACHED_PRICE == config.KRISTO_STATS_PRICE, (
        "the cheap verdict is %s and the catalogue floor is %s; §55 decided they are one "
        "number" % (config.KRISTO_VERIFY_SELLER_CACHED_PRICE, config.KRISTO_STATS_PRICE))
