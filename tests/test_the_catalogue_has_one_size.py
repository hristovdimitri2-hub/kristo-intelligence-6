"""The catalogue size is ONE number from ONE source, and this fails when it is not.

WHY THIS EXISTS, measured 17.12.2026 by taking the buyer's position. Five surfaces
described our own catalogue, and all five disagreed:

    the running service charges   17 paths   (measured by probing every route)
    /.well-known/x402              9 resources
    openapi.json                  12 priced operations
    docs/INDEX.md                  8, typed by hand
    x402 Trust                    23 endpoints

A seller that cannot count its own routes cannot be trusted by a buyer who counts.
The same defect class as the suite size, which already has a single writer
(`scripts/bump_suite_count.py`) and a test that compares its four published sites.

WHAT THE ONE SOURCE IS, and this is the part worth stating because it is not the
obvious one. `X402_PRICE_MAP` is the PUBLISHED price list -- `server.json` and the
"verify-seller is the dearest route we sell" invariant both read it whole -- and
`X402_PATH_ALIASES` is deliberately NOT in it, because an alias is the same product
under a second name and a duplicate row would advertise a product we do not have
(main.py:240-245). The price is resolved from the canonical route at charge time.

So the catalogue has THREE parts, and the honest count says which is which:

    canonical priced routes   X402_PRICE_MAP                  -> the products
    alias routes              X402_PATH_ALIASES               -> the same products, second name
    charged total             price map | aliases             -> what the paywall answers

WHAT THIS TEST ASSERTS, in both directions:

  1. every charged path is either priced directly or resolves to a priced canonical
     route -- so a route can never be charged without a price behind it;
  2. every alias resolves to a canonical route that EXISTS, so an alias can never
     point at a product that was deleted;
  3. `docs/INDEX.md` names the canonical set exactly, because it is the one place the
     catalogue is published as PROSE and it was wrong by a subset (it listed 8,
     including one alias, and omitted the census, the endpoint-demand route and /mcp).
"""

from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "docs", "INDEX.md")


def canonical_priced():
    return set(main.X402_PRICE_MAP)


def aliases():
    return set(main.X402_PATH_ALIASES)


def charged():
    return set(main.X402_PAID_ENDPOINTS)


def test_every_charged_route_has_a_price_behind_it():
    """No route may be charged without a price it can resolve to."""
    priced = canonical_priced()
    alias_map = main.X402_PATH_ALIASES
    orphan = []
    for path in sorted(charged()):
        if path in priced:
            continue
        target = alias_map.get(path)
        if target is None:
            orphan.append("%s (not priced and not an alias)" % path)
        elif target not in priced:
            orphan.append("%s -> %s (canonical route is not priced)" % (path, target))
    assert not orphan, (
        "a charged route resolves to no price: %s. An alias is priced from its "
        "canonical route at charge time (main.py:240-245), so a target that leaves "
        "X402_PRICE_MAP leaves its alias unpriceable." % "; ".join(orphan))


def test_every_alias_points_at_a_route_that_exists():
    """An alias must not outlive the product it fronts."""
    priced = canonical_priced()
    dangling = [(a, c) for a, c in sorted(main.X402_PATH_ALIASES.items())
                if c not in priced]
    assert not dangling, (
        "an alias fronts a canonical route that is no longer priced: %s"
        % "; ".join("%s -> %s" % pair for pair in dangling))


def test_the_paywall_set_is_exactly_the_price_map_plus_the_aliases():
    """The charged set is DERIVED, not typed. main.py:538 does the union."""
    expected = canonical_priced() | aliases()
    assert charged() == expected, (
        "X402_PAID_ENDPOINTS is not price map | aliases.\n  only charged: %s\n"
        "  only priced/aliased: %s"
        % (sorted(charged() - expected), sorted(expected - charged())))


def test_index_md_names_the_canonical_catalogue_exactly():
    """docs/INDEX.md is the one PROSE place the catalogue is published.

    It is compared against the source rather than against a number, because a number
    in prose drifts the moment a route is added and nothing makes it move. Reading
    the list of paths out of the sentence means adding a route breaks this test
    until the sentence is edited -- which is the point.
    """
    text = open(INDEX, encoding="utf-8").read()
    m = re.search(r"Paid routes\s*\((\d+)\)[^:]*:(.*?)(?:\n\n|\Z)", text, re.S)
    assert m, (
        "docs/INDEX.md no longer publishes the paid-route set; a buyer reading the "
        "index cannot find what we sell")
    stated_count = int(m.group(1))
    listed = set(re.findall(r"`(/[A-Za-z0-9_\-/.]+)`", m.group(2)))
    priced = canonical_priced()
    assert listed == priced, (
        "docs/INDEX.md lists a different paid-route set than X402_PRICE_MAP.\n"
        "  only in INDEX.md: %s\n  only in the price map: %s"
        % (sorted(listed - priced), sorted(priced - listed)))
    assert stated_count == len(priced), (
        "docs/INDEX.md says (%d) and lists %d routes; the price map holds %d"
        % (stated_count, len(listed), len(priced)))


def test_the_aliases_are_not_counted_as_separate_products():
    """The distinction the fix must not lose.

    It would be easy to "make the numbers agree" by merging the aliases into the
    price map. That would advertise eleven products where there are six, and
    main.py:240-245 says why that is wrong. This test keeps the two sets disjoint.
    """
    overlap = canonical_priced() & aliases()
    assert not overlap, (
        "an alias was given its own price-map row: %s. An alias is the same product "
        "under a second name; a row here advertises a product we do not have."
        % sorted(overlap))
