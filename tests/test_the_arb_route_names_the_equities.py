"""A spread on a tokenised stock is not a crypto spread, and the route now says so.

**MEASURED 15–16.12.2026.** Tokenised equities trade mainly on Aerodrome — *the thread on Base's tokenised
stocks says about 96.5% of Coinbase stock trading on Base DEXs* — and `/api/arb/opportunities` already reads
Base DEX spreads. **So the pairs were in the data all along and only the name was missing.** DEXScreener, the
source the route already uses, returns eight stock contracts on Base with real volume: NVDAc moves 9.4M USD a
day and SPCXc 8.3M.

**Two rules are pinned here, and both come from this project's own discipline:**

* a row whose symbol the registry does not hold is left **untouched** — *a miss, never a guess*;
* a labelled row carries **the date of the universe it was labelled against** — *because "this is an equity"
  is only true relative to the set of contracts that existed when the row was read.*
"""

import pytest


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    import main

    return main


def test_the_registry_answers_by_symbol_and_the_route_can_use_it():
    """The join the route relies on: the registry has symbols, and the scanner's rows carry one."""
    from services import tokenized_equities as equities

    registry = equities.load_registry()
    assert registry, "the registry is empty, so the label can never fire"
    symbols = {str(entry.get("symbol", "")).lower() for entry in registry.values()}
    assert "nvdac" in symbols, "the registry does not hold the launch symbols the thread named"
    assert equities.universe_as_of(registry), "a registry with no date cannot say what it labelled against"


def test_an_unknown_symbol_is_a_miss_and_never_a_guess():
    from services import tokenized_equities as equities

    registry = equities.load_registry()
    assert equities.classify("0x" + "9" * 40, registry) is None
    by_symbol = {str(e.get("symbol", "")).lower() for e in registry.values()}
    assert "not-a-stock" not in by_symbol


def test_the_route_labels_a_tokenised_pair_and_leaves_the_rest_alone(client, monkeypatch):
    """Through the route, with the scanner stubbed: one equity pair, one crypto pair, one label."""
    from services import arb_radar

    rows = [
        {"pair": "NVDAc/USDC", "symbol": "NVDAc", "quote_symbol": "USDC", "spread_pct": 1.0},
        {"pair": "WETH/USDC", "symbol": "WETH", "quote_symbol": "USDC", "spread_pct": 1.0},
    ]
    monkeypatch.setattr(arb_radar, "get_opportunities", lambda: [dict(r) for r in rows])
    monkeypatch.setattr(arb_radar, "get_scan_info", lambda: {})
    monkeypatch.setattr(client, "FREE_TIER_LIMIT", 50)
    client._free_tier_usage.clear()

    body = client.app.test_client().get("/api/arb/opportunities").get_json()
    by_pair = {row.get("pair"): row for row in body.get("opportunities", [])}
    equity = by_pair.get("NVDAc/USDC") or {}
    crypto = by_pair.get("WETH/USDC") or {}
    assert equity.get("asset_class") == "tokenized_equity", equity
    assert equity.get("equity_symbol") == "NVDAc"
    assert equity.get("equity_universe_as_of"), "a label without its universe date is a claim that cannot be checked"
    assert "asset_class" not in crypto, "a crypto pair was labelled an equity: %r" % crypto
