# -*- coding: utf-8 -*-
"""The arbitrage payload must not sell the same trade five times.

WHY THIS FILE EXISTS. `_scan_for_arbitrage` walks `SEARCH_QUERIES`, and a token
pair answers more than one of those queries, so the same opportunity was appended
once per query that returned its pair. Measured against the live DEX sources on
02.12.2026 — after 402reviews reported "20 rows, but only 10 distinct" from the
outside:

    rows returned      : 20
    distinct (pair,dex): 8
      PEPE/WETH  quickswap -> uniswap      x5
      cbBTC/WETH uniswap   -> pancakeswap  x6
      cbXRP/WETH aero      -> pancakeswap  x4

A buyer pays $0.005 for that payload and gets twenty rows of which twelve are
copies — same pair, same two venues, same profit, nothing to tell them apart. The
list is worth eight trades.

THE RULE THIS PINS: ONE TRADE, ONE ROW — keyed on the trade (the pair AND both
venues), NOT on the pair name alone. The same pair on two different venue pairs is
two real opportunities, and collapsing those would be the opposite defect.
"""
from __future__ import annotations

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services import arb_radar  # noqa: E402


def _pair(dex, price, pair_address, symbol="WETH", quote="USDC",
          liquidity=1_000_000, volume=100_000):
    """One DexScreener row, shaped like the real API's."""
    return {
        "dexId": dex,
        "pairAddress": pair_address,
        "priceUsd": str(price),
        "liquidity": {"usd": liquidity},
        "volume": {"h24": volume},
        "baseToken": {"address": "0x" + "b" * 40, "symbol": symbol},
        "quoteToken": {"address": "0x" + "q".rjust(40, "0"), "symbol": quote},
    }


def _install_source(monkeypatch, per_query):
    """Feed `_scan_for_arbitrage` a fixed answer for each search query."""
    monkeypatch.setattr(arb_radar, "_fetch_base_block", lambda: 55_000_000)
    calls = {"n": 0}

    def _fetch(query):
        index = min(calls["n"], len(per_query) - 1)
        calls["n"] += 1
        return per_query[index]
    monkeypatch.setattr(arb_radar, "_fetch_dexscreener_pairs", _fetch)
    return calls


def test_the_same_trade_is_returned_once_however_many_queries_find_it(monkeypatch):
    """THE DEFECT. Eight queries, one trade: eight rows before, one row after."""
    # The SAME pair on the SAME two venues, returned for EVERY query — with the
    # spread growing, so the kept row can be checked to be the best one.
    per_query = [[
        _pair("uniswap", 2500.0, "0x" + "1" * 40, symbol="PEPE"),
        _pair("quickswap", 2500.0 * (1 + 0.002 * (n + 1)), "0x" + "2" * 40,
              symbol="PEPE"),
    ] for n in range(8)]
    _install_source(monkeypatch, per_query)

    rows = arb_radar._scan_for_arbitrage()

    assert len(rows) == 1, (
        "the same trade reached the payload %d times; the payload is a LIST a "
        "buyer pays for, and a duplicate is not a second opportunity" % len(rows))
    # The best copy survives, not the first one seen.
    best = max(r["spread_pct"] for r in rows)
    assert rows[0]["spread_pct"] == pytest.approx(best)
    assert rows[0]["spread_pct"] == pytest.approx(0.002 * 8 * 100), (
        "the LAST query had the widest spread, so the dedupe must keep that row "
        "and not simply the first")


def test_two_different_venue_pairs_for_one_token_stay_two_rows(monkeypatch):
    """THE NARROWNESS. The key is the TRADE, not the pair name.

    WETH/USDC bought on quickswap and sold on uniswap is one trade. The SAME token
    pair, later answered by a query that saw a different set of venues, can be a
    different trade — aerodrome to pancakeswap — and a buyer paying for the spread
    list must see both. Deduping on the pair name alone would hide one of them,
    which is the opposite defect and the reason the key carries both venues.
    """
    per_query = [
        [_pair("uniswap", 2510.0, "0x" + "1" * 40),
         _pair("quickswap", 2500.0, "0x" + "2" * 40)],
        [_pair("pancakeswap", 2520.0, "0x" + "3" * 40),
         _pair("aerodrome", 2505.0, "0x" + "4" * 40)],
    ]
    # The remaining six queries repeat the second answer, so the second trade is
    # found seven times and must still appear once.
    _install_source(monkeypatch, per_query)

    rows = arb_radar._scan_for_arbitrage()
    venue_pairs = {(r["buy_dex"], r["sell_dex"]) for r in rows}

    assert venue_pairs == {("quickswap", "uniswap"), ("aerodrome", "pancakeswap")}, (
        "both venue pairs are real trades and both must survive: %s"
        % sorted(venue_pairs))
    assert len(rows) == 2, (
        "two distinct trades found seven times between them must be two rows, "
        "not seven: %d" % len(rows))


def test_every_row_is_distinct_on_the_trade_key(monkeypatch):
    """The invariant itself, stated so a future change cannot quietly break it."""
    _install_source(monkeypatch, [[
        _pair("uniswap", 2500.0, "0x" + "1" * 40),
        _pair("quickswap", 2510.0, "0x" + "2" * 40),
        _pair("pancakeswap", 2520.0, "0x" + "3" * 40),
    ]])

    rows = arb_radar._scan_for_arbitrage()
    keys = [(r["pair_buy"], r["pair_sell"], r["buy_dex"], r["sell_dex"])
            for r in rows]
    assert len(keys) == len(set(keys)), keys
