# -*- coding: utf-8 -*-
"""A restart must not sell an empty product, and must not refuse a real one.

WHY THIS FILE EXISTS. On 02.12.2026 `services/arb_radar.py` was changed to persist
its scan clock so that a deploy did not make `/api/arb/opportunities` answer 503
`no_opportunities_to_deliver` for the first minute of every release — a real
complaint from a paying third party. The change shipped with NO TEST, and it
shipped two defects that a test would have caught in a minute:

  1. IT PERSISTED ONLY THE CLOCK. The unready guard in `main.py` reads
     `bool(get_scan_info()["last_scan"])` as "has the producer run", so it stood
     down on a clock written by a PREVIOUS process whose rows had died with it,
     and the route sold `count: 0` for $0.005 — the exact failure the guard
     exists to prevent. Measured on the development machine:

         in-process `_last_scan`        : None
         in-process `_opportunities`    : 0 rows
         `get_scan_info()["last_scan"]` : '2026-12-02T10:06:44+00:00'
         `_x402_unready_payload(...)`   : None   <- NOT refused

  2. IT PERSISTED TO A STORE THAT IS WIPED BY THE DEPLOY IT WAS WRITTEN FOR.
     `arb_last_scan` was not in `DURABLE_META_KEYS`, so it went to the LOCAL
     SQLite file — on Render, the ephemeral disk. The clock could never be read
     by the process it was written for, so the fix could not work in production
     at all, and the 503 came back on every deploy exactly as before.

So the rule this file pins is: THE SNAPSHOT AND ITS CLOCK TRAVEL TOGETHER, AND
THEY TRAVEL TO A DURABLE STORE. A clock with no rows is not a product.
"""
from __future__ import annotations

import os
import sys
from datetime import datetime, timedelta, timezone

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from integrations.dashboard_store import DashboardStore  # noqa: E402
from services import arb_radar  # noqa: E402


def _row(pair="WETH/USDC", profit=1.23, age_seconds=0):
    return {
        "pair": pair,
        "buy_dex": "uniswap",
        "sell_dex": "aerodrome",
        "spread_pct": 0.42,
        "est_profit_usd": profit,
        "block_number": 55_000_000,
        "scanned_at": (datetime.now(timezone.utc)
                       - timedelta(seconds=age_seconds)).isoformat(),
    }


@pytest.fixture(autouse=True)
def _clean_process_state(monkeypatch):
    """No test here may inherit — or leave — process state it did not set.

    The last line is not tidiness, it is a bug that this file caused and then had
    to find. Calling the unready guard when the cache is empty makes the guard
    KICK THE PRODUCER, and the kick starts a real Arb Radar daemon thread: it
    hits DexScreener, sets `_last_scan`, and then keeps scanning for the rest of
    the pytest session. The next file that asked the same guard a question got
    "the producer has run" and a 402 where it expected a 503 — and it passed when
    run alone. Measured: 1502 tests green up to `test_signal_route.py`, whose
    arb assertion then read 402.

    A test that proves a refusal must not start the thing it refuses.
    """
    monkeypatch.setattr(arb_radar, "_opportunities", [])
    monkeypatch.setattr(arb_radar, "_last_scan", None)
    monkeypatch.setattr(arb_radar, "_scan_count", 0)
    monkeypatch.setattr(arb_radar, "_last_block", None)
    monkeypatch.setattr(arb_radar, "start_arb_radar_thread", lambda: None)


# ── 1. the clock alone is the dangerous state ───────────────────────────────


def test_a_clock_without_rows_is_not_an_available_snapshot(monkeypatch):
    """THE DEFECT, pinned. A persisted clock whose rows are gone must NOT be
    read as "there is a product here"."""
    monkeypatch.setattr(
        arb_radar, "_persisted_snapshot",
        lambda: (datetime.now(timezone.utc), 7, None))

    info = arb_radar.get_scan_info()

    assert info["last_scan"] is not None, "the clock is still reported — it is true"
    assert info["snapshot_available"] is False, (
        "a clock with no rows behind it is not a snapshot; reporting it as one is "
        "how the route came to sell count: 0 for $0.005")
    assert info["opportunity_count"] == 0
    assert arb_radar.get_opportunities() == [], (
        "there is nothing to serve, and inventing rows would be worse")


def test_the_guard_refuses_when_only_a_clock_survived(monkeypatch):
    """The consequence, driven through the real guard rather than reasoned about.

    `main._x402_unready_payload` is what decides whether a buyer is charged.
    """
    import main

    monkeypatch.setattr(
        arb_radar, "_persisted_snapshot",
        lambda: (datetime.now(timezone.utc), 7, None))

    # The refusal body carries a `free_sample` URL built from `request`, so the
    # guard has to be called the way a request calls it.
    with main.app.test_request_context("/api/arb/opportunities"):
        refusal = main._x402_unready_payload("/api/arb/opportunities")
    assert refusal is not None, (
        "an empty cache with only a stale clock must be refused: this is the "
        "route's only protection against charging for a non-answer")
    assert refusal["error"] == "no_opportunities_to_deliver"
    assert refusal["payment_taken"] is False


# ── 2. a real past snapshot is served, with its age stated ─────────────────


def test_a_persisted_snapshot_is_served_when_the_process_has_not_scanned(monkeypatch):
    """The complaint that started this: after a deploy the route must still sell."""
    when = datetime.now(timezone.utc) - timedelta(seconds=30)
    rows = [_row("WETH/USDC", 1.23), _row("AERO/WETH", 0.44, age_seconds=30)]
    monkeypatch.setattr(arb_radar, "_persisted_snapshot", lambda: (when, 4, rows))

    served = arb_radar.get_opportunities()
    assert [r["pair"] for r in served] == ["WETH/USDC", "AERO/WETH"]
    # The rows must be copies: a caller must not be able to mutate the store's
    # list, and two callers must not share one dict.
    served[0]["pair"] = "MUTATED"
    assert arb_radar.get_opportunities()[0]["pair"] == "WETH/USDC"

    # The age is not hidden. 30 s at 0.2 s/block is 150 blocks.
    assert served[1]["data_age_blocks"] == pytest.approx(150, abs=5), (
        "a buyer judges staleness from this number, so it must be computed from "
        "the row's own scanned_at and not from the process's")


def test_the_guard_stands_down_when_a_real_snapshot_is_available(monkeypatch):
    import main

    rows = [_row()]
    monkeypatch.setattr(
        arb_radar, "_persisted_snapshot",
        lambda: (datetime.now(timezone.utc), 4, rows))

    assert main._x402_unready_payload("/api/arb/opportunities") is None, (
        "a snapshot that exists in the store IS something to sell, and refusing "
        "it for the first minute of every deploy is the complaint we set out to fix")


# ── 3. "found nothing" is an answer; "never ran" is not ────────────────────


def test_a_completed_pass_that_found_nothing_is_still_available(monkeypatch):
    """The rule is "has the producer run", NOT "is the list non-empty".

    An empty list from a completed pass is a real answer — "there is no spread
    right now" — and refusing it would make the route unbuyable in a quiet
    market. Only a snapshot that was never produced is a non-answer.
    """
    monkeypatch.setattr(arb_radar, "_persisted_snapshot", lambda: (None, 0, None))
    arb_radar._last_scan = datetime.now(timezone.utc)
    arb_radar._scan_count = 3

    info = arb_radar.get_scan_info()
    assert info["snapshot_available"] is True
    assert info["opportunity_count"] == 0

    import main
    assert main._x402_unready_payload("/api/arb/opportunities") is None


# ── 4. the store has to survive the deploy, or none of the above matters ───


def test_the_arbitrage_keys_are_named_as_durable():
    """Naming a key here is the ONLY thing that puts it in `dashboard_meta`.

    Measured 02.12.2026: `arb_last_scan` was absent, so it was written to the
    local SQLite file, which Render wipes on every deploy. The persistence could
    not be read by the process it was written for — the 503 it was written to
    prevent returned every time — and no test noticed, because no test looked at
    this tuple.
    """
    for key in ("arb_last_scan", "arb_scan_count", "arb_last_opportunities"):
        assert key in DashboardStore.DURABLE_META_KEYS, (
            "%s is written by services/arb_radar.py for the NEXT process to read; "
            "a key that is not named here lives on the ephemeral disk and is gone "
            "by then" % key)


def test_the_snapshot_round_trips_through_the_store(tmp_path, monkeypatch):
    """Write through the real store, read back through the real reader."""
    store = DashboardStore(tmp_path / "arb.db")
    import main
    monkeypatch.setattr(main, "dashboard_db", store, raising=False)

    when = datetime.now(timezone.utc).replace(microsecond=0)
    rows = [_row("cbBTC/USDC", 2.5)]
    arb_radar._persist_scan_clock(when, 9, rows)

    last, count, read_rows = arb_radar._persisted_snapshot()
    assert last == when
    assert count == 9
    assert read_rows == rows, "the rows must come back exactly as they went in"


def test_an_empty_snapshot_round_trips_as_an_empty_list_not_as_none(
        tmp_path, monkeypatch):
    """`[]` and `None` must stay distinguishable all the way through the store.

    Collapsing them would silently convert "the scanner ran and found nothing"
    into "no scanner ever ran" — one of which is sellable and one of which is not.
    """
    store = DashboardStore(tmp_path / "arb_empty.db")
    import main
    monkeypatch.setattr(main, "dashboard_db", store, raising=False)

    arb_radar._persist_scan_clock(datetime.now(timezone.utc), 2, [])

    last, count, read_rows = arb_radar._persisted_snapshot()
    assert last is not None
    assert read_rows == [], "an empty pass must not read back as 'never ran'"
    assert arb_radar.get_scan_info()["snapshot_available"] is True
