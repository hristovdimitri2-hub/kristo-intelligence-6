# -*- coding: utf-8 -*-
"""`dex_pairs_base` must only contain Base pairs — a paying reviewer found PulseChain in it.

WHY THIS FILE EXISTS. On 402reviews, 01.12.2026, a paying agent reported: *"2 of 10 'base' DEX pairs
were on PulseChain."* **They were right.** `fetch_dexscreener_pairs` falls back to
`/latest/dex/search?q=Base` when the primary endpoint fails — and **that is a search for the WORD
"Base", which matches any token NAMED Base on any chain.** PulseChain has one.

So a field whose name says Base served rows from another network, and the reviewer found it before
we did. **The fix is a filter on `chainId`, not a better query:** a search string can always match a
name, and `chainId` IS the chain.
"""
from __future__ import annotations

import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "services"))

import market_data  # noqa: E402


class _Response:
    def __init__(self, payload, ok=True):
        self._payload = payload
        self.ok = ok

    def json(self):
        return self._payload

    def raise_for_status(self):
        return None


def _patch(monkeypatch, payload):
    """Only `requests.get` is replaced, so the code under test is the real function."""
    monkeypatch.setattr(market_data.requests, "get",
                        lambda *a, **k: _Response(payload))
    # The cache would hide a second call.
    for name in dir(market_data):
        if name.startswith("_") and "CACHE" in name.upper():
            cache = getattr(market_data, name)
            if isinstance(cache, dict):
                cache.clear()


BASE_PAIR = {"chainId": "base", "pairAddress": "0xbase1",
             "baseToken": {"symbol": "AERO", "name": "Aerodrome"},
             "quoteToken": {"symbol": "USDC"}, "dexId": "aerodrome",
             "priceUsd": "1.23", "volume": {"h24": 1000}, "liquidity": {"usd": 50000}}
PULSE_PAIR = {"chainId": "pulsechain", "pairAddress": "0xpulse1",
              "baseToken": {"symbol": "BASE", "name": "Base"},
              "quoteToken": {"symbol": "WPLS"}, "dexId": "pulsex",
              "priceUsd": "0.0001", "volume": {"h24": 10}, "liquidity": {"usd": 29000}}
ETH_PAIR = {"chainId": "ethereum", "pairAddress": "0xeth1",
            "baseToken": {"symbol": "BASE", "name": "Base"},
            "quoteToken": {"symbol": "WETH"}, "dexId": "uniswap",
            "priceUsd": "0.01", "volume": {"h24": 99}, "liquidity": {"usd": 5000}}


def test_a_pulsechain_pair_is_not_returned_as_a_base_pair(monkeypatch):
    """THE MEASURED DEFECT, in one row."""
    _patch(monkeypatch, [BASE_PAIR, PULSE_PAIR])
    pairs = market_data.fetch_dexscreener_pairs(chain="base", limit=10)
    symbols = [p["base_token"] for p in pairs]
    assert "AERO" in symbols, "the real Base pair was dropped"
    assert "BASE" not in symbols, (
        "a PulseChain pair whose TOKEN is named 'Base' was returned as a Base pair")


def test_another_chain_with_a_token_named_base_is_also_excluded(monkeypatch):
    """PulseChain was the instance; the rule is the chain, not the name."""
    _patch(monkeypatch, [BASE_PAIR, ETH_PAIR])
    pairs = market_data.fetch_dexscreener_pairs(chain="base", limit=10)
    assert [p["base_token"] for p in pairs] == ["AERO"]


def test_every_returned_pair_really_is_on_base(monkeypatch):
    """The invariant, stated as the field's own name: everything in it is Base."""
    _patch(monkeypatch, [BASE_PAIR, PULSE_PAIR, ETH_PAIR, BASE_PAIR])
    pairs = market_data.fetch_dexscreener_pairs(chain="base", limit=10)
    assert pairs, "the filter ate everything"
    for pair in pairs:
        assert pair["pair_address"] in ("0xbase1",), pair


def test_an_empty_result_is_not_an_error(monkeypatch):
    """A search that matches nothing on Base must return nothing, not raise."""
    _patch(monkeypatch, [PULSE_PAIR])
    assert market_data.fetch_dexscreener_pairs(chain="base", limit=10) == []


def test_a_pair_with_no_chain_id_is_dropped_rather_than_assumed(monkeypatch):
    """An absent chain is not evidence of the chain we want."""
    nameless = dict(BASE_PAIR, pairAddress="0xunknown")
    nameless.pop("chainId")
    _patch(monkeypatch, [nameless, BASE_PAIR])
    pairs = market_data.fetch_dexscreener_pairs(chain="base", limit=10)
    assert [p["pair_address"] for p in pairs] == ["0xbase1"]
