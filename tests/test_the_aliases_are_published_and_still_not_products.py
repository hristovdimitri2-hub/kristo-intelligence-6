"""The five aliases are PUBLISHED, and this fails if they stop being.

WHY THIS EXISTS. Measured 17.12.2026 from the buyer's position: five routes were
charged, priced and working, and named on 0 of 6 published surfaces. They exist on
purpose -- `main.py:255-278` records that CDP ranks a listing by the buyer's own words
rather than by the path, and that we "already appear for 11 of 20 buyer-intent words,
every one of them through an alias's vocabulary, never through a canonical route's".

The failure was not the idea; it was that the idea was never published. So this test
pins the publication, and it pins the DISTINCTION at the same time: an alias is the
same product under a second name, which is why it is in `aliases` and not in
`agents` -- the vitrine is the set whose plumbing is proven by a settled canary, and
no alias has ever been canaried.

WHAT IT ASSERTS:

  1. `/.well-known/x402` names every alias, with the URL a buyer would call;
  2. each alias carries the price of the canonical route it fronts -- read from the
     price map, not repeated, so the two cannot disagree;
  3. the alias block is derived: its size equals `X402_PATH_ALIASES`'s;
  4. the aliases are NOT in the vitrine, because the canary rule must survive the fix.

The last one is the one that would be easiest to lose. "Make the aliases published"
has a tempting wrong answer -- put them in REAL_X402_ROUTES -- and that answer would
claim proven demand nobody has measured.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main  # noqa: E402

HOST = "https://kristo-intelligence-api.onrender.com"


def discovery():
    return main._build_x402_discovery(HOST)


def test_the_well_known_names_every_alias():
    doc = discovery()
    published = {a["url"] for a in doc["aliases"]}
    expected = {HOST + a for a in main.X402_PATH_ALIASES}
    assert published == expected, (
        "the discovery document does not publish the same aliases as X402_PATH_ALIASES.\n"
        "  unpublished: %s\n  unexpected: %s"
        % (sorted(expected - published), sorted(published - expected)))


def test_every_published_alias_carries_its_canonical_price():
    """The price is READ from the price map, so an alias can never quote its own."""
    for a in discovery()["aliases"]:
        alias = a["url"][len(HOST):]
        canonical = main.X402_PATH_ALIASES[alias]
        expected = round(float(main.X402_PRICE_MAP[canonical]), 6)
        assert a["price_usdc"] == expected, (
            "%s advertises $%s and its canonical route %s is priced $%s"
            % (alias, a["price_usdc"], canonical, expected))
        assert a["canonical"] == HOST + canonical, (
            "%s points at %s, not at the canonical route %s"
            % (alias, a["canonical"], canonical))


def test_the_alias_block_is_derived_from_the_alias_map():
    doc = discovery()
    assert len(doc["aliases"]) == len(main.X402_PATH_ALIASES), (
        "the document publishes %d aliases and X402_PATH_ALIASES holds %d -- the "
        "block must be derived, not typed"
        % (len(doc["aliases"]), len(main.X402_PATH_ALIASES)))
    assert str(len(main.X402_PATH_ALIASES)) in doc["aliases_note"], (
        "aliases_note states a count that is not the number of aliases: %r"
        % doc["aliases_note"])


def test_the_aliases_are_still_NOT_in_the_vitrine():
    """The canary rule survives the fix. This is the assertion worth having."""
    vitrine = {r["endpoint"] for r in main.REAL_X402_ROUTES}
    intruders = sorted(set(main.X402_PATH_ALIASES) & vitrine)
    assert not intruders, (
        "an alias was promoted into REAL_X402_ROUTES: %s. The vitrine is routes whose "
        "plumbing is proven by a SETTLED CANARY (ROUTE_CANARIES); no alias has one. "
        "Publish it in `aliases` instead." % intruders)


def test_the_note_count_is_the_vitrine_length_not_the_charged_length():
    """The document must not claim the alias count as its endpoint count.

    `agents` holds the vitrine and `note` counts it. If the aliases were folded into
    `agents`, this test would fail -- which is the point, because folding them in is
    how "publish the aliases" turns into "advertise eleven products where six exist".
    """
    doc = discovery()
    assert len(doc["agents"]) == len(main.REAL_X402_ROUTES)
    assert str(len(doc["agents"])) in doc["note"]
    assert len(doc["agents"]) < len(main.X402_PAID_ENDPOINTS)
