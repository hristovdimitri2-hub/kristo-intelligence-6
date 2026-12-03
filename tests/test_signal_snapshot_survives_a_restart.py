# -*- coding: utf-8 -*-
"""A deploy must not make `/api/v1/signal` refuse a product it still has.

WHY THIS FILE EXISTS. `/api/v1/signal` reads `_latest_signals`, an in-process
dict that starts at `generated_at: None`, and the unready guard in `main.py`
reads exactly that as "no producer has run here". So the route answered 503
`no_signal_to_deliver` for the first pass after EVERY deploy — one false refusal
per push, on a route that was working, and with auto-deploy on that is a refusal
that recurs on a schedule.

`/api/arb/opportunities` had the identical defect and was fixed by persisting its
snapshot. That fix shipped with no test and carried two defects a test would have
caught in a minute (see `tests/test_arb_snapshot_survives_a_restart.py`), so this
file pins the SIGNAL version of both rules from the start:

  1. THE CLOCK IS NOT THE PRODUCT. A persisted `generated_at` whose rows died
     with the process must not make the guard stand down while the route sells
     `signal_count: 0` — the paid non-answer the guard exists to prevent.
  2. THE STORE HAS TO SURVIVE THE DEPLOY. A meta key that is not named in
     `DashboardStore.DURABLE_META_KEYS` is written to the local SQLite file, which
     on Render is the ephemeral disk and is wiped by every deploy.

A test that proves a refusal must not start the thing it refuses: calling the
guard with an empty cache KICKS the producer, and for this route the kick starts
the real background agent loop. Every test here disarms that first.
"""
from __future__ import annotations

import os
import sys
from datetime import datetime, timezone

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main  # noqa: E402
from integrations.dashboard_store import DashboardStore  # noqa: E402


def _row(token="ETH", action="buy", confidence=0.8, price=2387.78):
    return {"token": token, "action": action, "confidence": confidence,
            "price_usd": price, "reasoning": "momentum", "note": ""}


@pytest.fixture(autouse=True)
def _clean_process_state(monkeypatch):
    """No test here may inherit — or leave — process state it did not set."""
    monkeypatch.setattr(main, "_latest_signals",
                        {"generated_at": None, "signals": []})
    # The kick, disarmed. `_kick_unready_producer` starts a real daemon thread
    # for this route; leaving it alive would make a later test read "the producer
    # has run" and get a 402 where it expected a 503.
    monkeypatch.setattr(main, "_background_agent_loop", lambda: None)
    monkeypatch.setattr(main, "_unready_kick_attempted", set())
    monkeypatch.setattr(main, "_record_track_record", lambda published: None)


# ── 1. the clock alone is the dangerous state ───────────────────────────────


def test_a_clock_without_rows_is_not_an_available_snapshot(monkeypatch):
    """THE DEFECT, pinned. A persisted clock whose rows are gone must NOT be read
    as "there is a product here"."""
    monkeypatch.setattr(
        main, "_persisted_signal_snapshot",
        lambda: (datetime.now(timezone.utc).isoformat(), None))

    snapshot = main._signal_snapshot()

    assert snapshot["generated_at"] is not None, "the clock is still reported"
    assert snapshot["snapshot_available"] is False, (
        "a clock with no rows behind it is not a snapshot; reporting it as one is "
        "how the route comes to sell signal_count: 0 for real money")
    assert snapshot["signals"] == [], (
        "there is nothing to serve, and inventing rows would be worse")


def test_the_guard_refuses_when_only_a_clock_survived(monkeypatch):
    """The consequence, driven through the real guard rather than reasoned about."""
    monkeypatch.setattr(
        main, "_persisted_signal_snapshot",
        lambda: (datetime.now(timezone.utc).isoformat(), None))

    with main.app.test_request_context("/api/v1/signal"):
        refusal = main._x402_unready_payload("/api/v1/signal")

    assert refusal is not None, (
        "an empty cache with only a stale clock must be refused: this is the "
        "route's only protection against charging for a non-answer")
    assert refusal["error"] == "no_signal_to_deliver"
    assert refusal["payment_taken"] is False


# ── 2. a real past snapshot is served, and stands the guard down ────────────


def test_a_persisted_snapshot_is_served_when_the_process_has_not_published(
        monkeypatch):
    """The complaint that started this: after a deploy the route must still sell."""
    when = datetime.now(timezone.utc).isoformat()
    rows = [_row("ETH"), _row("BTC", "sell", 0.55)]
    monkeypatch.setattr(main, "_persisted_signal_snapshot", lambda: (when, rows))

    snapshot = main._signal_snapshot()
    assert snapshot["generated_at"] == when
    assert [s["token"] for s in snapshot["signals"]] == ["ETH", "BTC"]
    assert snapshot["served_from_store"] is True

    # The rows must be copies: a caller must not be able to mutate the store's
    # list, and two callers must not share one dict.
    snapshot["signals"][0]["token"] = "MUTATED"
    assert main._signal_snapshot()["signals"][0]["token"] == "ETH"


def test_the_guard_stands_down_when_a_real_snapshot_is_available(monkeypatch):
    when = datetime.now(timezone.utc).isoformat()
    monkeypatch.setattr(main, "_persisted_signal_snapshot",
                        lambda: (when, [_row()]))

    assert main._x402_unready_payload("/api/v1/signal") is None, (
        "a snapshot that exists in the store IS something to sell, and refusing "
        "it for the first minute of every deploy is the complaint we set out to fix")


def test_the_served_route_returns_the_persisted_signals(monkeypatch):
    """Through the route, not the helper: a paying caller must receive them."""
    when = datetime.now(timezone.utc).isoformat()
    monkeypatch.setattr(main, "_persisted_signal_snapshot",
                        lambda: (when, [_row("SOL", "buy", 0.9)]))
    monkeypatch.setattr(main, "_signal_track_record_summary", lambda: None)

    with main.app.test_request_context("/api/v1/signal"):
        response = main.api_signal()
    payload = response.get_json()

    assert payload["generated_at"] == when
    assert payload["signal_count"] == 1, (
        "a restart must not turn a full product into an empty one")


# ── 3. "found nothing" is an answer; "never ran" is not ────────────────────


def test_a_publish_that_found_nothing_is_still_available(monkeypatch):
    """The rule is "has the producer run", NOT "is the list non-empty"."""
    monkeypatch.setattr(main, "_persisted_signal_snapshot", lambda: (None, None))
    with main._lock:
        main._latest_signals["generated_at"] = datetime.now(
            timezone.utc).isoformat()
        main._latest_signals["signals"] = []

    snapshot = main._signal_snapshot()
    assert snapshot["snapshot_available"] is True
    assert snapshot["signals"] == []
    assert main._x402_unready_payload("/api/v1/signal") is None


# ── 4. the publisher writes, and the store has to survive the deploy ───────


def test_publishing_persists_the_clock_and_the_rows(tmp_path, monkeypatch):
    """The half that makes the fallback reachable at all."""
    store = DashboardStore(tmp_path / "signal.db")
    monkeypatch.setattr(main, "dashboard_db", store, raising=False)

    main._publish_agent_signals({"ETH": {"final_action": "buy",
                                         "confidence": 0.75,
                                         "price_usd": 2387.78,
                                         "reasoning": "momentum"}})

    written_at, rows = main._persisted_signal_snapshot()
    # The assertion explains itself. This test failed ONCE in three runs during the
    # session of 03.12.2026 with FOUR rows — real published signals — where it had
    # written one, and a bare `4 == 1` says nothing about which store answered.
    where = ("main.dashboard_db is the store: %s; the store itself says %r; "
             "DATABASE_URL set: %s"
             % (main.dashboard_db is store,
                store.get_meta(main.SIGNAL_ROWS_KEY, "")[:80],
                bool(os.environ.get("DATABASE_URL"))))
    assert written_at is not None, "the clock must reach the store — " + where
    assert rows is not None and len(rows) == 1, (
        "one row was published and %s came back — %s"
        % (len(rows) if rows is not None else "None", where))
    assert rows[0]["token"] == "ETH"
    assert rows[0]["action"] == "buy"
    # And the very next process — a fresh dict, no publish of its own — serves it.
    monkeypatch.setattr(main, "_latest_signals",
                        {"generated_at": None, "signals": []})
    assert main._signal_snapshot()["served_from_store"] is True


def test_the_signal_keys_are_named_as_durable():
    """Naming a key here is the ONLY thing that puts it in `dashboard_meta`."""
    for key in (main.SIGNAL_CLOCK_KEY, main.SIGNAL_ROWS_KEY):
        assert key in DashboardStore.DURABLE_META_KEYS, (
            "%s is written by main.py for the NEXT process to read; a key that is "
            "not named here lives on the ephemeral disk and is gone by then" % key)


def test_the_snapshot_round_trips_through_the_store(tmp_path, monkeypatch):
    store = DashboardStore(tmp_path / "signal_round.db")
    monkeypatch.setattr(main, "dashboard_db", store, raising=False)

    when = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    rows = [_row("cbBTC", "sell", 0.4)]
    main._persist_signal_snapshot(when, rows)

    read_at, read_rows = main._persisted_signal_snapshot()
    assert read_at == when
    assert read_rows == rows, "the rows must come back exactly as they went in"


def test_an_empty_snapshot_round_trips_as_an_empty_list_not_as_none(
        tmp_path, monkeypatch):
    """`[]` and `None` must stay distinguishable all the way through the store.

    Collapsing them would silently convert "the engine ran and published nothing"
    into "no engine ever ran" — one of which is sellable and one of which is not.
    """
    store = DashboardStore(tmp_path / "signal_empty.db")
    monkeypatch.setattr(main, "dashboard_db", store, raising=False)

    main._persist_signal_snapshot(datetime.now(timezone.utc).isoformat(), [])

    read_at, read_rows = main._persisted_signal_snapshot()
    assert read_at is not None
    assert read_rows == [], "an empty publish must not read back as 'never ran'"
    assert main._signal_snapshot()["snapshot_available"] is True
