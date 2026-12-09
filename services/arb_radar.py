"""
Kristo Arb Radar — real-time cross-DEX arbitrage spread detection on Base
==========================================================================
Background service that monitors top Base DEX pairs via DEXScreener,
computes cross-DEX price spreads, and maintains an in-memory list of
arbitrage opportunities. The paid endpoint /api/arb/opportunities serves
this data with zero additional RPC cost per call.

Target buyers: trading bots and arbitrageurs on Base who need actionable
spread data without building their own monitoring infrastructure.
"""
from __future__ import annotations

import json
import logging
import os
import threading
import time
from datetime import datetime, timezone
from typing import List, Optional

import requests

from config import BASE_RPC_URL, KRISTO_ARB_PRICE  # noqa: F401 — price + RPC re-exports

log = logging.getLogger("kristo.v6.arb_radar")

SCAN_INTERVAL = max(30, int(os.getenv("ARB_SCAN_INTERVAL", "60")))
MIN_LIQUIDITY_USD = float(os.getenv("ARB_MIN_LIQUIDITY", "10000"))
MIN_SPREAD_PCT = float(os.getenv("ARB_MIN_SPREAD", "0.05"))
MAX_OPPORTUNITIES = int(os.getenv("ARB_MAX_OPPORTUNITIES", "20"))

# ── Net Edge (plan Product 1: est_profit_usd = "нет след газ") ──────────────
# Gas for a full round trip (2 swaps ≈ 300k gas) expressed in USDC.
# Default 0.10 = conservative typical Base conditions (~0.1 gwei × 300k gas
# × ~$3.5k ETH); override for spikes (e.g. ARB_GAS_COST_USDC=1.00).
GAS_COST_USDC = float(os.getenv("ARB_GAS_COST_USDC", "0.10"))
# Plan filter: keep the opportunity only if gross profit > gas × 3.
GAS_SAFETY_MULT = float(os.getenv("ARB_GAS_SAFETY_MULT", "3"))

#: WHAT `est_profit_usd` DEDUCTS, AND WHAT IT LEAVES OUT. Published with every response as
#: `estimate_basis`, because the field's own name is the promise and it was the wrong promise.
#:
#: A paying reviewer read the listing's "net profit estimates", opened the payload, and reported:
#: *"profit is net of $0.10 gas ONLY, with no swap fees or price impact, so treat it as an upper
#: bound"*. **He is right, and it is a description defect rather than an arithmetic one** — the
#: formula below does exactly what it says, and the sentence describing it said more.
#:
#: Both omitted terms only ever REDUCE the number: a DEX charges a swap fee on each leg, and a trade
#: of `est_trade_usd` against the pools named in the row moves the price against itself. So the true
#: net is **at or below** this figure, and the direction of the error is known even though its size
#: is not — which is what makes "upper bound" a stronger claim than "estimate", not a weaker one.
#:
#: The two omitted terms are named individually rather than summarised, because a buyer deciding
#: whether the row is worth executing needs to know which costs are missing, not that some are.
#: **`est_trade_usd` is a notional, not a recommendation**: it is 2% of the shallower pool, chosen so
#: the number is reproducible from the row's own liquidity fields, and a buyer trading a different
#: size gets a different (and for a larger size, worse) answer.
ESTIMATE_BASIS: dict = {
    "est_profit_usd": "an UPPER BOUND, not an expected profit",
    "formula": "est_trade_usd × spread_pct ÷ 100 − gas_cost_usdc",
    "deducts": [
        "an estimated round-trip gas cost (scan_info.gas_cost_usdc)",
    ],
    "does_not_deduct": [
        "DEX swap fees, charged by each pool on each leg",
        "price impact of the trade itself, against the pools named in the row",
        "slippage between the quoted price and the fill",
        "the cost of getting funds to the buy venue and back out of the sell venue",
        "failed-transaction risk, including a leg that reverts",
    ],
    "notional_basis": (
        "est_trade_usd = 2% of the shallower of the two pools' liquidity, published per row so "
        "the figure is reproducible; a different trade size gives a different answer, and a "
        "larger one gives a worse one"
    ),
    "direction_of_error": (
        "every omitted term only reduces the profit, so the true net is at or below this figure"
    ),
    "action": "verify the pair on-chain at the stated notional before executing",
}

#: The one-word marker each row carries, so a buyer reading a single row — not the document — sees
#: that the number beside it is a ceiling. Kept short because it repeats on every row.
ESTIMATE_BOUND_MARKER = "upper"

# Base block time used to convert wall-clock age → data_age_blocks (no RPC
# on the serve path — the endpoint stays zero-RPC-per-call).
#
# MEASURED 09.11: 0.2 s/block (5 blocks/second), not 2 — Base's cadence after
# the 2026 upgrade. Confirmed at head 55,269,652 from the head/head−1,000/
# head−10,000/head−100,000 timestamps, all exactly 0.2000 s. The stale 2.0 made
# every `data_age_blocks` in the paid response TEN TIMES too small, i.e. the
# number a buyer uses to judge staleness flattered us by an order of magnitude.
# Same number as integrations/dashboard_store.BLOCK_TIME_SECONDS (a test asserts
# the two agree, so the next upgrade cannot update one and forget the other).
BASE_BLOCK_TIME_SECONDS = float(os.getenv("ARB_BLOCK_TIME_SECONDS", "0.2"))

SEARCH_QUERIES = [
    "WETH USDC base",
    "cbBTC USDC base",
    "AERO WETH base",
    "USDC USDT base",
    "DEGEN WETH base",
    "VIRTUAL WETH base",
    "BRETT WETH base",
    "AIXBT WETH base",
]

_lock = threading.Lock()
_opportunities: List[dict] = []
_last_scan: Optional[datetime] = None
_scan_count = 0
_last_block: Optional[int] = None  # Base block at last scan (plan: block_number)


def get_opportunities() -> List[dict]:
    """Return the current top arbitrage opportunities (thread-safe copy).

    Each row carries the plan's transparency fields: `block_number` (Base
    block at scan time) and `data_age_blocks` (estimated from wall-clock
    age at 2 s/block — zero RPC on the serve path).

    Falls back to the last persisted scan when this process has not completed
    one yet, so a deploy serves the previous snapshot with its real age stated
    instead of an empty list. See `_persisted_snapshot`.
    """
    now = datetime.now(timezone.utc)
    with _lock:
        rows = [dict(o) for o in _opportunities]
    if not rows:
        _last, _count, persisted_rows = _persisted_snapshot()
        if persisted_rows:
            rows = [dict(o) for o in persisted_rows]
    for row in rows:
        try:
            scanned = datetime.fromisoformat(row["scanned_at"])
            age_s = max(0.0, (now - scanned).total_seconds())
            row["data_age_blocks"] = int(age_s / BASE_BLOCK_TIME_SECONDS)
        except Exception:
            row["data_age_blocks"] = None
    return rows


#: Where the scan clock is persisted, so a restart does not empty it.
SCAN_CLOCK_KEY = "arb_last_scan"
SCAN_COUNT_KEY = "arb_scan_count"
#: ...and where the ROWS are persisted, which is the half that makes the clock
#: mean anything. See `_persisted_snapshot`.
SCAN_ROWS_KEY = "arb_last_opportunities"


def _persisted_snapshot() -> tuple:
    """`(last_scan, count, rows)` from the shared store.

    `rows` is `None` when no snapshot has ever been written, and a list —
    possibly empty — when one has. The distinction is load-bearing and is the
    whole point of this function: an empty LIST is a real answer ("the scanner
    ran and found no spread"), while `None` is "no producer has run here".

    WHY THE ROWS AND NOT JUST THE CLOCK (02.12.2026). The first version of this
    persisted the clock alone, and that was WORSE than persisting nothing. The
    unready guard in `main.py` asks `bool(get_scan_info()["last_scan"])` — "has
    the producer run" — and stood down on a clock written by a PREVIOUS process
    whose rows had died with it, so the route went on to answer `count: 0` and
    take $0.005 for it. That is the exact failure the guard exists to prevent,
    and it was reachable. Measured on this machine, before this change:

        in-process `_last_scan`          : None
        in-process `_opportunities`      : 0 rows
        `get_scan_info()["last_scan"]`   : '2026-12-02T10:06:44+00:00'
        `_x402_unready_payload(...)`     : None  (i.e. NOT refused)

    A clock with no product behind it is a promise the route cannot keep, so the
    snapshot travels with the clock or neither of them is used.

    AND THE STORE HAS TO BE THE DURABLE ONE. `arb_*` keys were absent from
    `DashboardStore.DURABLE_META_KEYS`, so they were written to the LOCAL SQLite
    file — which on Render is on the ephemeral disk and is wiped by every deploy.
    The persistence could therefore never be read by the process it was written
    for, and the 503 it was written to prevent came back on every deploy. Both
    halves are needed: the rows, and a store that survives the deploy.
    """
    last = None
    count = 0
    rows = None
    try:
        from main import dashboard_db
        raw = dashboard_db.get_meta(SCAN_CLOCK_KEY, "")
        if raw:
            last = datetime.fromisoformat(str(raw))
        raw_count = dashboard_db.get_meta(SCAN_COUNT_KEY, "")
        if raw_count:
            count = int(raw_count)
        raw_rows = dashboard_db.get_meta(SCAN_ROWS_KEY, "")
        if raw_rows:
            parsed = json.loads(raw_rows)
            if isinstance(parsed, list):
                rows = parsed
    except Exception:                                              # noqa: BLE001
        pass
    return last, count, rows


def _persist_scan_clock(when: datetime, count: int, rows: List[dict]) -> None:
    """Write the clock AND the rows where the next process can read them.

    Best-effort, and effectively all-or-nothing: the guard stands down only when
    the rows come back (`snapshot_available`), so a half-written store costs one
    refusal cycle instead of a paid non-answer. The rows go last for the same
    reason — a clock without rows is the dangerous state, so it must never be
    the state a reader can catch mid-write.
    """
    try:
        from main import dashboard_db
        dashboard_db.set_meta(SCAN_CLOCK_KEY, when.isoformat())
        dashboard_db.set_meta(SCAN_COUNT_KEY, str(count))
        dashboard_db.set_meta(SCAN_ROWS_KEY, json.dumps(rows))
    except Exception:                                              # noqa: BLE001
        pass


def get_scan_info() -> dict:
    """Return metadata about the last scan.

    Falls back to the persisted snapshot when this process has not scanned yet,
    so a deploy does not make a working route look like a producer that never
    ran — and so the route has something to sell while it catches up.

    `snapshot_available` is the field the unready guard reads, and it answers a
    strictly narrower question than `last_scan` does: not "has a scan ever
    finished anywhere" but "is there a snapshot in hand right now". A clock
    whose rows are missing is NOT an available snapshot.
    """
    with _lock:
        last = _last_scan
        count = _scan_count
        opportunities = len(_opportunities)
        # A completed pass in THIS process is an available snapshot even when it
        # found nothing: `_last_scan` is set by the pass itself.
        available = last is not None
    clock_from_store = False
    if last is None:
        persisted, persisted_count, persisted_rows = _persisted_snapshot()
        if persisted is not None:
            last = persisted
            count = max(count, persisted_count)
            clock_from_store = True
            if persisted_rows is not None:
                available = True
                opportunities = max(opportunities, len(persisted_rows))
    return {
        "last_scan": last.isoformat() if last else None,
        "scan_count": count,
        "opportunity_count": opportunities,
        "scan_interval_seconds": SCAN_INTERVAL,
        "block_number": _last_block,
        "gas_cost_usdc": GAS_COST_USDC,
        "gas_safety_multiplier": GAS_SAFETY_MULT,
        "clock_from_store": clock_from_store,
        "snapshot_available": available,
    }


def _fetch_base_block() -> Optional[int]:
    """Latest Base block number (one RPC per scan, never per request).

    Best-effort: on any failure returns None and the transparency field
    degrades to `block_number: null` instead of failing the scan.
    """
    try:
        resp = requests.post(
            BASE_RPC_URL,
            json={"jsonrpc": "2.0", "id": 1, "method": "eth_blockNumber",
                  "params": []},
            timeout=10,
        )
        if resp.status_code == 200:
            return int(resp.json().get("result", "0x0"), 16)
    except Exception as exc:
        log.debug("Base block fetch failed (non-fatal): %s", exc)
    return None


def _fetch_dexscreener_pairs(query: str) -> List[dict]:
    """Fetch pair data from DEXScreener for a search query."""
    try:
        url = f"https://api.dexscreener.com/latest/dex/search?q={query.replace(' ', '%20')}"
        resp = requests.get(url, timeout=15)
        if resp.status_code != 200:
            return []
        data = resp.json()
        pairs = data.get("pairs") or []
        result = []
        for p in pairs:
            if p.get("chainId") != "base":
                continue
            liq = (p.get("liquidity") or {}).get("usd", 0)
            if not liq or liq < MIN_LIQUIDITY_USD:
                continue
            result.append(p)
        return result
    except Exception as exc:
        log.warning("DEXScreener fetch failed for '%s': %s", query, exc)
        return []


def _scan_for_arbitrage() -> List[dict]:
    """Scan all monitored pairs and compute cross-DEX spreads."""
    all_opportunities = []
    # One eth_blockNumber per scan feeds the plan's `block_number` field;
    # failure degrades to null without stopping the scan.
    scan_block = _fetch_base_block()

    for query in SEARCH_QUERIES:
        pairs = _fetch_dexscreener_pairs(query)
        if len(pairs) < 2:
            continue

        # Group by base token address to find same pair on different DEXes
        by_token = {}
        for p in pairs:
            base_token = (p.get("baseToken") or {}).get("address", "")
            quote_token = (p.get("quoteToken") or {}).get("address", "")
            if not base_token or not quote_token:
                continue
            key = f"{base_token.lower()}/{quote_token.lower()}"
            price_usd = p.get("priceUsd")
            if not price_usd:
                continue
            by_token.setdefault(key, []).append({
                "dex": p.get("dexId", "unknown"),
                "pair_address": p.get("pairAddress", ""),
                "price_usd": float(price_usd),
                "liquidity_usd": (p.get("liquidity") or {}).get("usd", 0),
                "volume_24h": (p.get("volume") or {}).get("h24", 0),
                "symbol": (p.get("baseToken") or {}).get("symbol", "?"),
                "quote_symbol": (p.get("quoteToken") or {}).get("symbol", "?"),
            })

        # Compute cross-DEX spreads for each token pair
        for pair_key, listings in by_token.items():
            if len(listings) < 2:
                continue

            listings.sort(key=lambda x: x["price_usd"])
            cheapest = listings[0]
            highest = listings[-1]

            if cheapest["price_usd"] <= 0:
                continue

            spread_pct = (
                (highest["price_usd"] - cheapest["price_usd"])
                / cheapest["price_usd"]
            ) * 100

            if spread_pct < MIN_SPREAD_PCT:
                continue

            # Estimate max trade size (limited by lower liquidity side)
            max_liquidity = min(cheapest["liquidity_usd"],
                                highest["liquidity_usd"])
            est_trade_usd = max_liquidity * 0.02  # conservative 2% of pool

            # ── Net Edge (plan: "филтрирай spread > газ×3") ────────────────
            # Gross = trade × spread; the opportunity must clear gas×3,
            # otherwise the spread is noise a bot would lose money on.
            gross_profit_usd = est_trade_usd * (spread_pct / 100)
            # FIX #8: Use < instead of <= to include opportunities exactly at threshold
            if gross_profit_usd < GAS_COST_USDC * GAS_SAFETY_MULT:
                continue
            # est_profit_usd = NET after gas ("нет след газ", plan Product 1).
            est_profit_usd = gross_profit_usd - GAS_COST_USDC

            all_opportunities.append({
                "pair": f"{cheapest['symbol']}/{cheapest['quote_symbol']}",
                "buy_dex": cheapest["dex"],
                "sell_dex": highest["dex"],
                "spread_pct": round(spread_pct, 4),
                "buy_price_usd": cheapest["price_usd"],
                "sell_price_usd": highest["price_usd"],
                "est_trade_usd": round(est_trade_usd, 2),
                "est_profit_usd": round(est_profit_usd, 2),
                "gas_cost_usdc": GAS_COST_USDC,
                "liquidity_usd_buy": cheapest["liquidity_usd"],
                "liquidity_usd_sell": highest["liquidity_usd"],
                "pair_buy": cheapest["pair_address"],
                "pair_sell": highest["pair_address"],
                "volume_24h": max(cheapest["volume_24h"],
                                  highest["volume_24h"]),
                "block_number": scan_block,
                "scanned_at": datetime.now(timezone.utc).isoformat(),
            })

    # ── ONE TRADE, ONE ROW ───────────────────────────────────────────────────
    # `SEARCH_QUERIES` is eight queries and the same token pair answers several of
    # them, because `by_token` is rebuilt per query. So the same opportunity was
    # appended once per query that happened to return its pair.
    #
    # MEASURED 02.12.2026, and reported from the outside by 402reviews before it
    # was measured here: **20 rows and only 8 distinct (pair, buy_dex, sell_dex).**
    #
    #     PEPE/WETH  quickswap -> uniswap      x5
    #     cbBTC/WETH uniswap   -> pancakeswap  x6
    #     cbXRP/WETH aero      -> pancakeswap  x4
    #
    # A buyer paid $0.005 for twenty rows of which twelve were copies, and the
    # copies are indistinguishable from the originals: same pair, same two venues,
    # same profit. The payload is worth eight trades, not twenty.
    #
    # KEYED ON THE TRADE — the pair AND both venues — not on the pair name alone.
    # The same token pair on two DIFFERENT venue pairs is two real opportunities,
    # and collapsing those would be the opposite defect: telling a buyer there is
    # one trade where there are two. Where the same trade really does repeat, the
    # copy with the best `est_profit_usd` is kept, so the dedupe can never make a
    # row worse than the row it replaced.
    best: dict = {}
    for row in all_opportunities:
        key = (row["pair_buy"], row["pair_sell"], row["buy_dex"], row["sell_dex"])
        current = best.get(key)
        if current is None or row["est_profit_usd"] > current["est_profit_usd"]:
            best[key] = row
    all_opportunities = list(best.values())

    # Sort by estimated profit, keep top N
    all_opportunities.sort(key=lambda x: -x["est_profit_usd"])
    return all_opportunities[:MAX_OPPORTUNITIES]


def arb_radar_loop():
    """Background thread: continuously scan for arbitrage opportunities."""
    global _opportunities, _last_scan, _scan_count, _last_block
    log.info("Arb Radar thread started (interval=%ds, min_spread=%.2f%%, "
             "gas=%.2f USDC, min gross=gas×%d).",
             SCAN_INTERVAL, MIN_SPREAD_PCT, GAS_COST_USDC, GAS_SAFETY_MULT)

    while True:
        try:
            opps = _scan_for_arbitrage()
            with _lock:
                _opportunities = opps
                _last_scan = datetime.now(timezone.utc)
                _scan_count += 1
                _last_block = opps[0]["block_number"] if opps else None
                stamp, count = _last_scan, _scan_count
            # Persisted so the NEXT process can answer "has the producer run"
            # without waiting for its own first pass — with the rows, because a
            # clock on its own is what let the route sell an empty product. See
            # `_persisted_snapshot`.
            _persist_scan_clock(stamp, count, opps)
            log.info("Arb Radar scan #%d: %d opportunities found (block=%s).",
                     _scan_count, len(opps),
                     opps[0]["block_number"] if opps else "?")
        except Exception as exc:
            log.warning("Arb Radar scan failed (non-fatal): %s", exc)
        time.sleep(SCAN_INTERVAL)


def start_arb_radar_thread():
    """Start the Arb Radar daemon thread."""
    threading.Thread(
        target=arb_radar_loop, daemon=True, name="arb-radar"
    ).start()