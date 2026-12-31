"""The request_log rollup: the half of the traffic that has to outlive the rows.

WHY THIS EXISTS, 31.12.2026. The owner's brief for the day was that the thing we sell is data — and the
same day's page (`docs/DATA_INVENTORY_AND_EXPANSION.md`) had to admit the uncomfortable half: two of the
largest streams are deleted on a 30-day timer, and **`request_log` is the one of them that cannot be
re-read from anywhere.** ~38,000 rows a day, more than half of them the same internal noise.

*The 30-day horizon is right for the ROWS — no query reads further back than 24 hours, and the horizon is
what fixed the 07.11 memory kill, where aggregates over ~783K rows took 10–21 seconds each. Raising it to a
year would multiply those reads by twelve.* **So the fix is not to keep the rows; it is to keep the
information: one permanent row per day, path, source, status and traffic-class.**

The guards below are the claims that make the deletion honest, plus the one that makes failure visible:

1. the aggregate counts exactly the rows it says it counted;
2. running it twice does not count twice;
3. the aggregate SURVIVES the purge — that is the whole point of it existing;
4. **the FIRST run reaches the whole retained history** — *and this claim was added the same day the
   other four were, because the first version of the rollup looked three days back while the purge
   reaches thirty: it would have frozen a tenth of 1,159,242 rows and deleted the rest, with every
   other guard in this file green, since each of them inserted its rows inside the window it was
   testing.*;
5. a bound that was once too small does not leave the OLD days behind for ever, which is the half of
   the watermark that is easy to forget;
6. the pass rolls up BEFORE it deletes, read from the source, and **deletes nothing at all if the rollup
   failed** — *a deletion recorded only in a log line nobody reads is indistinguishable from a
   successful aggregate, which is the failure this change exists to prevent*;
7. the `/health` block says which of those happened.

**AND EVERY ONE OF THOSE CLAIMS IS MADE TWICE, because the whale feed is trimmed by the same pass.**
`whaleflow_events` is deleted at 30 days for the same reason and had the same hole; it is a weaker case
than the traffic ledger (the transfers are on Base and can be asked for again) but only because of the
chain, not because of us — *a re-read needs an RPC endpoint, a block range and an archive node we do not
pay for.* The one place the two halves differ is that "whale" is a property of a live-read threshold
rather than of a transfer, so the bar is part of the aggregate's key, and there is a guard for that too.
"""
from __future__ import annotations

import ast
import inspect
import pathlib
import sys
from datetime import datetime, timedelta, timezone

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import main  # noqa: E402
from integrations.dashboard_store import (  # noqa: E402
    DashboardStore, REQUEST_ROLLUP_DAYS_DEFAULT, REQUEST_LOG_RETENTION_DAYS_DEFAULT,
    WHALE_ROLLUP_DAYS_DEFAULT, WHALE_RETENTION_DAYS_DEFAULT,
)

THRESHOLD = 5_000_000.0


def _iso(days_ago: float, hour: int = 12) -> str:
    moment = datetime.now(timezone.utc) - timedelta(days=days_ago)
    return moment.replace(hour=hour, minute=0, second=0,
                          microsecond=0).isoformat()


def _insert(store, rows) -> None:
    """Rows go in with an EXPLICIT timestamp.

    *`record_request` stamps `now()` and cannot express an old row* — the same reason
    `tests/test_request_log_retention.py` inserts directly, and the same trap this file fell into on its
    first run: every row landed on today, the complete-day window was empty, and the aggregate read 0.
    **A test that silently measures nothing passes for the wrong reason.**
    """
    for ts, path, source, status, agent in rows:
        store.history._run(
            """INSERT INTO request_log
                   (ts, method, path, source, status_code, user_agent, referer, funnel)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (ts, "GET", path, source, status, agent, "", path))


def _window_rows(days_old: int = 5, days_older: int = 4):
    """Two COMPLETE days that are unambiguously past any purge horizon, plus today.

    *Chosen at 4 and 5 days back on purpose*: a row "one day old at 01:00" is either 23 or 38 hours old
    depending on when the suite runs, so a purge assertion written against it would pass in the morning
    and fail after lunch. **The window is what is being tested, not the clock.**
    """
    return [
        # older complete day — inside the rollup window, outside a 1-day purge horizon
        (_iso(days_old, 3), "/api/v1/signal", "api", 402, "python-requests/2.31"),
        (_iso(days_old, 4), "/api/v1/signal", "api", 402, "python-requests/2.31"),
        (_iso(days_old, 5), "/health", "api", 200, "Render/1.0"),
        (_iso(days_old, 6), "/api/v1/signal", "api", 200, "python-requests/2.31"),
        # newer complete day — inside the window, and still older than a 1-day horizon
        (_iso(days_older, 1), "/api/stats", "api", 402, "some-agent/1.0"),
        (_iso(days_older, 2), "/api/stats", "api", 402, "some-agent/1.0"),
        (_iso(days_older, 3), "/health", "api", 200, "Render/1.0"),
        # TODAY — must NOT be frozen into the permanent table at a partial count
        (_iso(0, 1), "/api/v1/signal", "api", 200, "python-requests/2.31"),
    ]


def _day(days_ago: int) -> str:
    return (datetime.now(timezone.utc) - timedelta(days=days_ago)).date().isoformat()


def test_the_rollup_counts_the_rows_and_splits_the_noise(tmp_path):
    store = DashboardStore(tmp_path / "rollup.db")
    _insert(store, _window_rows())
    out = store.roll_up_requests(days=6)

    assert out["calls"] == 7, "seven complete-day rows plus today's row: got %s" % out
    assert out["first_day"] == _day(5)

    totals = {row["day"]: row for row in store.request_daily_totals()}
    assert _day(5) in totals and _day(4) in totals
    assert _day(0) not in totals, "a running day must not be frozen at a partial count"
    assert totals[_day(5)]["calls"] == 4
    assert totals[_day(5)]["internal_calls"] == 1, "the Render/ row is the internal one"
    assert totals[_day(4)]["calls"] == 3
    assert totals[_day(4)]["internal_calls"] == 1


def test_the_rollup_is_idempotent(tmp_path):
    """Run twice, count once. A double-counting aggregate looks like growth.

    *The second run is not the first run again*: it covers only the last frozen day, which is the
    overlap that heals a partial write. **The table total is what has to stay put, and it is read from
    the table rather than from the return value** — the return value is one window, and a guard written
    against it would be measuring the window instead of the double-counting.
    """
    store = DashboardStore(tmp_path / "rollup_twice.db")
    _insert(store, _window_rows())
    first = store.roll_up_requests(days=6)
    second = store.roll_up_requests(days=6)
    assert first["calls"] == 7 and first["backfill"] is True
    assert second["calls"] == 3, (
        "the second run should re-do only the last frozen day (3 rows): %s" % second)
    # `days` is the LENGTH OF THE WINDOW, not the number of days that had rows in it: the window here
    # runs from the last frozen day to today, which is four calendar days and one populated one.
    assert second["days"] >= 1 and second["backfill"] is False
    assert sum(row["calls"] for row in store.request_daily_totals()) == 7


def test_the_aggregate_survives_the_purge_that_deletes_the_rows(tmp_path):
    """THE ONE THAT MATTERS. If this fails, the deletion is destroying the only record."""
    store = DashboardStore(tmp_path / "rollup_survives.db")
    _insert(store, _window_rows())
    store.roll_up_requests(days=6)
    before = sum(row["calls"] for row in store.request_daily_totals())

    store.purge_old_requests(days=1)                 # deletes both older days' rows

    after = sum(row["calls"] for row in store.request_daily_totals())
    assert after == before == 7, (
        "the permanent aggregate changed when the raw rows were deleted: %s -> %s" % (before, after))
    raw_left = store.history._run("SELECT COUNT(*) AS n FROM request_log", (),
                                  "one")[0]["n"]
    assert raw_left == 1, (
        "the purge should have left exactly today's row and nothing else, left %s" % raw_left)


def test_the_noise_predicate_is_defined_once_and_used_on_both_sides():
    """Two definitions of "internal" would make the aggregate and the panel disagree forever.

    The predicate is a module constant now, and this reads BOTH sites: the rollup's default and the
    traffic summary's own source. *A second copy typed into either one is what drifts, and the drift
    would be invisible because both numbers would look right.*
    """
    import integrations.dashboard_store as store_module

    default = inspect.signature(
        DashboardStore.roll_up_requests).parameters["internal_sql"].default
    assert default == store_module.INTERNAL_TRAFFIC_SQL
    assert default == "user_agent LIKE 'Render/%'", (
        "the spelled-out predicate is what the live data was measured against")
    summary_source = inspect.getsource(store_module.HistoryStore._requests_summary_compute)
    assert "INTERNAL_TRAFFIC_SQL" in summary_source, (
        "the board's summary stopped using the shared predicate; the aggregate would split the "
        "traffic differently from the panel that reads it")
    assert "user_agent LIKE 'Render/%'" not in summary_source, (
        "the predicate is spelled out again in the summary — one copy only")


def test_the_pass_rolls_up_before_it_deletes_and_deletes_nothing_if_the_rollup_failed(tmp_path,
                                                                                    monkeypatch):
    """Both halves of the ordering, in one test, because either one alone is worthless."""
    source = inspect.getsource(main._request_log_retention)
    assert source.index("roll_up_requests") < source.index("purge_old_requests"), (
        "the pass deletes before it aggregates — the deletion would be the only record")
    assert "if rollup_error:" in source and "return" in source, (
        "a failed rollup must stop the deletion, not be logged beside it")

    store = DashboardStore(tmp_path / "rollup_fail.db")
    calls = {"purged": 0}

    def boom(days=REQUEST_ROLLUP_DAYS_DEFAULT, internal_sql=""):
        raise RuntimeError("the aggregate could not be written")

    def purge(days=REQUEST_LOG_RETENTION_DAYS_DEFAULT):
        calls["purged"] += 1
        return 0

    monkeypatch.setattr(main, "dashboard_db", store, raising=False)
    monkeypatch.setattr(main, "_isolated_store", lambda name: store, raising=False)
    monkeypatch.setattr(store, "roll_up_requests", boom, raising=False)
    monkeypatch.setattr(store, "purge_old_requests", purge, raising=False)

    main._request_log_retention()

    assert calls["purged"] == 0, (
        "rows were deleted while the aggregate failed — the information is gone and the log says "
        "'non-fatal'")
    assert store.get_meta(main.RETENTION_HEARTBEAT_KEY, "") in ("", None), (
        "a pass that deleted nothing must not stamp itself as a completed cleanup")


def test_a_healthy_pass_stamps_both_the_rollup_and_the_deletion(tmp_path, monkeypatch):
    store = DashboardStore(tmp_path / "rollup_ok.db")
    monkeypatch.setattr(main, "dashboard_db", store, raising=False)
    monkeypatch.setattr(main, "_isolated_store", lambda name: store, raising=False)
    _insert(store, _window_rows())

    main._request_log_retention()

    assert store.get_meta(main.ROLLUP_HEARTBEAT_KEY, ""), "the rollup did not stamp itself"
    assert store.get_meta(main.ROLLUP_ERROR_KEY, "") == "", "no error was recorded"
    assert store.get_meta(main.RETENTION_HEARTBEAT_KEY, ""), "the deletion did not stamp itself"
    state = main._rollup_state(store.get_meta(main.ROLLUP_HEARTBEAT_KEY, ""),
                               store.get_meta(main.ROLLUP_CALLS_KEY, ""), None, "")
    assert state["ok"] is True and state["overdue"] is False


def test_a_failed_rollup_is_published_rather_than_implied():
    """`ok: false` with the error's own words, and `overdue` is not the same question."""
    state = main._rollup_state("2026-12-31T06:00:00+00:00", 12, 3,
                               "the aggregate could not be written")
    assert state["ok"] is False
    assert "could not be written" in state["reason"]
    never = main._rollup_state(None)
    assert never["ok"] is False and never["last_run_at"] is None
    assert "not yet justified" in never["reason"], (
        "an absent rollup must say what it means for the deletion, not only that it is absent")


def test_a_missing_count_is_null_and_never_the_string_none():
    """*The meta store hands back strings, and `"None"` is a string that reads as a measurement.*

    **AND THE COUNT'S NOUN TRAVELS WITH IT.** The published key is `counted` and not `calls` for the
    reason `_rollup_state`'s own docstring gives: the same block is published for two different streams,
    and *a block that says `counted: 48211` without saying 48,211 of WHAT is the kind of number this
    project keeps finding in other people's dashboards.* So the unit is asserted here beside the number,
    and the whale half is asserted to carry its own noun further down this file.
    """
    state = main._rollup_state("2026-12-31T06:00:00+00:00", "", "", "")
    assert state["counted"] is None and state["buckets"] is None
    assert state["unit"] == "rows", "the traffic count is rows and has to say so"
    assert state["ok"] is True, "an empty error is not a failure"
    counted = main._rollup_state("2026-12-31T06:00:00+00:00", "48211", "74", "")
    assert counted["counted"] == 48211 and isinstance(counted["counted"], int)
    assert counted["unit"] == "rows"


def test_the_rollup_keys_are_named_as_durable():
    """The stamp describes the next process's deletion, so it must survive this one."""
    for key in (main.ROLLUP_HEARTBEAT_KEY, main.ROLLUP_CALLS_KEY,
                main.ROLLUP_BUCKETS_KEY, main.ROLLUP_ERROR_KEY):
        assert key in DashboardStore.DURABLE_META_KEYS, (
            "%s is written for the NEXT process to read; a key that is not named here lives on "
            "the ephemeral disk and is gone by then" % key)


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    return main.app.test_client()


def _dependency(monkeypatch, **blocks):
    import app.blueprints.discovery as discovery

    monkeypatch.setattr(
        discovery, "_cached_dependency_state",
        lambda budget=None: (True, True, True, dict(blocks), "postgresql"), raising=False)


def test_health_publishes_both_halves(client, monkeypatch):
    """The horizon and the aggregate in one place, because either alone reads as healthy."""
    _dependency(monkeypatch,
                retention_block={"last_run_at": "2026-12-31T06:36:52+00:00", "removed": 17268,
                                 "age_hours": 2.9, "overdue": False, "reason": None},
                rollup_block={"last_run_at": "2026-12-31T06:36:52+00:00", "counted": 38000,
                              "unit": "rows", "buckets": 74, "ok": True, "overdue": False,
                              "age_hours": 2.9, "reason": None})
    body = client.get("/health").get_json()
    assert body["retention"]["removed"] == 17268
    assert body["rollup"]["ok"] is True and body["rollup"]["buckets"] == 74
    assert body["rollup"]["unit"] == "rows", (
        "the injected block is what the route publishes, so it has to be the REAL shape — a double "
        "with `calls` in it would pass here and publish a key the live block never has")


def test_health_says_so_when_the_rollup_failed(client, monkeypatch):
    """THE STATE THAT MATTERS MOST: the deletion is NOT happening, and the endpoint says why.

    *A rollup failure that only reaches a log line is a failure that ends with the information
    deleted anyway the next time the rollup works by accident.*
    """
    _dependency(monkeypatch,
                rollup_block={"last_run_at": "2026-12-31T06:36:52+00:00", "counted": None,
                              "unit": "rows", "buckets": None, "ok": False, "overdue": False,
                              "age_hours": 2.9,
                              "reason": "the aggregate could not be written"})
    body = client.get("/health").get_json()
    assert body["rollup"]["ok"] is False
    assert "could not be written" in body["rollup"]["reason"]


def test_the_horizon_is_still_thirty_days():
    """This change keeps the INFORMATION, not the rows — and that decision is pinned here.

    *Raising the horizon would multiply the aggregates that took 10-21 seconds over ~783K rows by
    twelve; the ceiling is what fixed the 07.11 memory kill, and a data-expansion instinct that
    quietly undoes it would be the most expensive possible way to keep a log.*

    **AND THE ROLLUP'S REACH IS PINNED TO THAT SAME HORIZON.** The two numbers are not independent: a
    rollup that reaches back less far than the purge deletes is a pass that destroys what it never
    counted. This is asserted as an equality rather than a floor, because the failure mode is a smaller
    number on the left.
    """
    assert REQUEST_LOG_RETENTION_DAYS_DEFAULT == 30
    assert REQUEST_ROLLUP_DAYS_DEFAULT == REQUEST_LOG_RETENTION_DAYS_DEFAULT, (
        "the rollup reaches back less far than the purge deletes — the first run would delete days it "
        "never aggregated, and every guard in this file would still be green")


def test_the_first_run_reaches_the_whole_retained_history(tmp_path):
    """**THE GUARD THAT WOULD HAVE CAUGHT THE ORIGINAL THREE-DAY WINDOW.**

    *The first version of this rollup looked three days back. The purge reaches thirty. On 31.12.2026
    `request_log` held 1,159,242 rows across 30 days, so the first deploy would have frozen about a
    tenth of the history and then deleted the rest — the change would have destroyed the information
    it was written to save, and the twelve guards beside this one would all have passed, because every
    one of them inserted its rows inside the window it was testing.*

    So this one puts a row on every one of days 2..26 back, calls the pass with its DEFAULTS, and then
    runs the real purge and asks the aggregate what it still knows.

    *Days 2..26 and not 1..25*: a row "one day old at 12:00" is 22 or 28 hours old depending on when the
    suite runs, so a purge assertion written against it would pass before lunch and fail after — the
    same clock trap `_window_rows` exists to avoid.
    """
    store = DashboardStore(tmp_path / "rollup_backfill.db")
    _insert(store, [(_iso(d, 12), "/api/v1/signal", "api", 402, "python-requests/2.31")
                    for d in range(2, 27)])
    assert store.roll_up_requests()["backfill"] is True

    days = {row["day"] for row in store.request_daily_totals()}
    assert len(days) == 25, (
        "the first run froze %s of the 25 days present; a lookback shorter than the purge horizon "
        "loses the difference permanently" % len(days))

    store.purge_old_requests(days=1)          # takes every one of those days' rows
    left = store.history._run("SELECT COUNT(*) AS n FROM request_log", (), "one")[0]["n"]
    assert left == 0, "the purge was supposed to take every raw row, left %s" % left
    assert len({row["day"] for row in store.request_daily_totals()}) == 25, (
        "the purge took days the aggregate had already frozen — the aggregate is not the record")
    assert sum(row["calls"] for row in store.request_daily_totals()) == 25


def test_a_bound_that_was_once_too_small_does_not_leave_the_old_days_behind(tmp_path):
    """**THE WATERMARK'S OLD END, WHICH IS THE HALF THAT IS EASY TO FORGET.**

    *A watermark that only asked "what is the newest day I froze" would skip an old hole for ever:
    freeze three days once — with a small bound, or after a deploy that had one — and every later run
    starts at day 1, so days 4..30 are never aggregated and are deleted on schedule.* The fix is that
    the oldest day in the source is compared with the oldest day frozen, and this test walks exactly
    that history: a deliberately too-small bound first, then the real one.
    """
    store = DashboardStore(tmp_path / "rollup_old_end.db")
    _insert(store, [(_iso(d, 12), "/api/v1/signal", "api", 402, "python-requests/2.31")
                    for d in range(2, 27)])

    store.roll_up_requests(days=3)            # the bound this file used to ship with
    early = {row["day"] for row in store.request_daily_totals()}
    assert len(early) <= 3, "a three-day bound cannot have frozen more than three days: %s" % early

    out = store.roll_up_requests()            # the real bound
    assert out["backfill"] is True, (
        "the aggregate does not reach back as far as the rows do, and this run has to say so")
    assert len({row["day"] for row in store.request_daily_totals()}) == 25, (
        "the days older than the first bound were left behind and are now waiting to be deleted")


# ══════════════════════════════════════════════════════════════════════════════════════════════
# THE WHALE HALF (31.12.2026) — the same five claims about the other table we delete.
#
# `purge_old_whale_events` trims at 30 days for the same reason `purge_old_requests` does, and it had
# the same hole: it took the evidence with it. The whale feed CAN be re-read from Base — but that
# re-read needs an RPC endpoint, a block range and an archive node we do not pay for, while the row in
# front of us is the one that was already verified against chain when it arrived. **"It can be
# re-read from the chain" is an argument about the chain, not about us.**
#
# The one place the two halves DIFFER is the threshold: "whale" is not a property of a transfer, it is
# a property of a bar that is read live from the environment and has been moved once already ($50k →
# $5M, 18.09.2026). So the bar is part of the aggregate's KEY, and the guard for that is the third
# test below.
# ══════════════════════════════════════════════════════════════════════════════════════════════


def _insert_whales(store, rows) -> None:
    """Whale rows also go in with an EXPLICIT timestamp — `record_whale` stamps now()."""
    for i, (ts, amount) in enumerate(rows):
        store.history._run(
            """INSERT INTO whaleflow_events
                   (tx_hash, log_index, ts, token, amount_usdc, from_addr, to_addr,
                    block_number, recorded_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            ("0x%064x" % (i + 1), 0, ts, "USDC", amount,
             "0x" + "1" * 40, "0x" + "2" * 40, 1_000_000 + i, ts))


def _whale_window_rows():
    """Above the bar on two COMPLETE days, below it, and today — four distinct answers."""
    return [
        (_iso(5, 3), 6_000_000.0),       # complete day, above
        (_iso(5, 4), 7_500_000.0),       # complete day, above
        (_iso(5, 5), 4_000_000.0),       # complete day, BELOW the $5M bar
        (_iso(4, 1), 9_000_000.0),       # the newer complete day, above
        (_iso(0, 1), 8_000_000.0),       # TODAY — must not be frozen at a partial count
    ]


def test_the_whale_rollup_counts_movements_above_the_bar(tmp_path):
    store = DashboardStore(tmp_path / "whale_rollup.db")
    _insert_whales(store, _whale_window_rows())

    out = store.roll_up_whale_events(days=6, threshold=THRESHOLD)

    assert out["movements"] == 3, (
        "three movements are at or above $5M on complete days: got %s" % out)
    assert out["threshold"] == THRESHOLD, (
        "the bar has to travel with the count — 3 is a different fact at $1M")
    assert out["first_day"] == _day(5)
    assert out["usdc"] == pytest.approx(22_500_000.0), (
        "6M + 7.5M + 9M, and NOT the 4M below the bar: %s" % out["usdc"])

    totals = {row["day"]: row for row in store.whale_daily_totals()}
    assert _day(0) not in totals, "a running day must not be frozen at a partial count"
    assert totals[_day(5)]["movements"] == 2
    assert totals[_day(4)]["movements"] == 1
    assert totals[_day(5)]["threshold_usdc"] == THRESHOLD


def test_the_whale_rollup_is_idempotent(tmp_path):
    store = DashboardStore(tmp_path / "whale_twice.db")
    _insert_whales(store, _whale_window_rows())
    first = store.roll_up_whale_events(days=6, threshold=THRESHOLD)
    second = store.roll_up_whale_events(days=6, threshold=THRESHOLD)
    assert first["movements"] == 3 and first["backfill"] is True
    assert second["movements"] == 1, (
        "the second run re-does only the last frozen day, which holds one movement: %s" % second)
    assert second["days"] >= 1 and second["backfill"] is False
    assert sum(r["movements"] for r in store.whale_daily_totals()) == 3, (
        "a double-counting aggregate looks like a whale swarm")


def test_the_whale_aggregate_survives_the_purge_that_deletes_the_rows(tmp_path):
    """THE ONE THAT MATTERS, on the second table. If this fails, the deletion is destroying the record."""
    store = DashboardStore(tmp_path / "whale_survives.db")
    _insert_whales(store, _whale_window_rows())
    store.roll_up_whale_events(days=6, threshold=THRESHOLD)
    before = sum(r["movements"] for r in store.whale_daily_totals())

    store.purge_old_whale_events(days=1)             # deletes every row but today's

    after = sum(r["movements"] for r in store.whale_daily_totals())
    assert after == before == 3, (
        "the permanent whale aggregate changed when the rows were deleted: %s -> %s" % (before, after))
    left = store.history._run("SELECT COUNT(*) AS n FROM whaleflow_events", (), "one")[0]["n"]
    assert left == 1, "the purge should have left exactly today's row, left %s" % left


def test_the_bar_is_part_of_the_key_so_a_threshold_change_cannot_be_summed(tmp_path):
    """**THE ONE GUARD THAT DOES NOT EXIST FOR THE TRAFFIC LEDGER.**

    `whale_threshold()` is read live from the environment, and it was moved once already: at $50k the
    feed was ~227,000 movements a day of market noise, so on 18.09.2026 the owner raised it to $5M
    (~53/day). If the bar were not in the key, a day aggregated at both bars would hold two counts of
    different things under one row — and `SUM(movements)` over them would be **a number that answers
    no question at all**, while looking exactly like growth.

    Both directions are asserted: the two bars are two rows, and each bar's read sums only its own.
    *The counts are read back from the TABLE rather than from the return value, because the return
    value is one window — and the second call at the same bar deliberately covers one day, not six.*
    """
    store = DashboardStore(tmp_path / "whale_bar.db")
    _insert_whales(store, _whale_window_rows())

    high = store.roll_up_whale_events(days=6, threshold=5_000_000.0)
    low = store.roll_up_whale_events(days=6, threshold=1_000_000.0)
    assert high["backfill"] is True and low["backfill"] is True, (
        "the second bar had never been rolled up, so it must backfill too — a watermark taken across "
        "all thresholds would have skipped it")

    def _total(bar):
        return sum(r["movements"] for r in store.whale_daily_totals()
                   if r["threshold_usdc"] == bar)

    assert _total(5_000_000.0) == 3 and _total(1_000_000.0) == 4, (
        "a lower bar has to admit MORE movements: %s vs %s" % (_total(1_000_000.0), _total(5_000_000.0)))
    rows = [(r["day"], r["threshold_usdc"], r["movements"]) for r in store.whale_daily_totals()]
    days_with_two_bars = {d for d in (r[0] for r in rows)
                          if sum(1 for r in rows if r[0] == d) == 2}
    assert _day(5) in days_with_two_bars and _day(4) in days_with_two_bars, (
        "the two bars were folded into one row: %s" % rows)

    store.roll_up_whale_events(days=6, threshold=5_000_000.0)
    assert _total(5_000_000.0) == 3, (
        "the $5M read picked up the $1M buckets — the count now means nothing")
    assert _total(1_000_000.0) == 4


def test_the_whale_pass_rolls_up_before_it_deletes_and_deletes_nothing_if_it_failed(
        tmp_path, monkeypatch):
    """The ordering rule, on the whale feed — the same rule and the same reason.

    A whale rollout that threw and deleted anyway would take the only copy of events that were verified
    against chain when they arrived.
    """
    store = DashboardStore(tmp_path / "whale_fail.db")
    calls = {"purged": 0}

    def boom(days=WHALE_ROLLUP_DAYS_DEFAULT, threshold=None):
        raise RuntimeError("the whale aggregate could not be written")

    def purge(days=WHALE_RETENTION_DAYS_DEFAULT):
        calls["purged"] += 1
        return 0

    monkeypatch.setattr(main, "dashboard_db", store, raising=False)
    monkeypatch.setattr(store, "roll_up_whale_events", boom, raising=False)
    monkeypatch.setattr(store, "purge_old_whale_events", purge, raising=False)

    main._whale_rollup_and_purge()

    assert calls["purged"] == 0, "whale rows were deleted while the aggregate failed"
    assert store.get_meta(main.WHALE_ROLLUP_ERROR_KEY, "") != "", (
        "the failure has to be published, not only logged — a failure in a field nobody reads is "
        "indistinguishable from success")
    source = inspect.getsource(main._whale_rollup_and_purge)
    assert source.index("roll_up_whale_events") < source.index("purge_old_whale_events")
    assert "if error:" in source and "return" in source


def test_a_healthy_whale_pass_stamps_its_own_four_keys_and_not_the_traffic_ones(
        tmp_path, monkeypatch):
    """**TWO PASSES, TWO SETS OF STAMPS.** *One set shared between them would hold whichever pass wrote
    last, so `/health` would report a healthy whale rollup on the strength of a request-log success.*

    *The rows here sit one and two days back on purpose*: this test calls the pass with its DEFAULTS, and
    rows four days old would fall outside a rolled-up window even though they are inside the purge
    horizon — **which is the point of the backfill guard above, and the reason this one would otherwise
    have passed against a pass that counted nothing.**
    """
    store = DashboardStore(tmp_path / "whale_ok.db")
    monkeypatch.setattr(main, "dashboard_db", store, raising=False)
    _insert_whales(store, [(_iso(2, 3), 6_000_000.0),
                           (_iso(2, 4), 4_000_000.0),     # below the bar
                           (_iso(1, 2), 9_000_000.0),
                           (_iso(0, 1), 8_000_000.0)])    # today — never frozen

    main._whale_rollup_and_purge()

    assert store.get_meta(main.WHALE_ROLLUP_HEARTBEAT_KEY, ""), "the whale rollup did not stamp itself"
    assert store.get_meta(main.WHALE_ROLLUP_ERROR_KEY, "") == ""
    assert int(store.get_meta(main.WHALE_ROLLUP_MOVEMENTS_KEY, "0")) == 2, (
        "the movements count did not reach the shared store")
    for traffic_key in (main.ROLLUP_HEARTBEAT_KEY, main.ROLLUP_ERROR_KEY):
        assert store.get_meta(traffic_key, "") in ("", None), (
            "the whale pass wrote the TRAFFIC stamp %s — the two passes are not independent" % traffic_key)
    state = main._rollup_state(store.get_meta(main.WHALE_ROLLUP_HEARTBEAT_KEY, ""),
                               store.get_meta(main.WHALE_ROLLUP_MOVEMENTS_KEY, ""), None, "",
                               unit="movements")
    assert state["ok"] is True and state["counted"] == 2 and state["unit"] == "movements"


def test_the_whale_rollup_keys_are_named_as_durable():
    """The whale stamp describes the next process's deletion, so it must survive this one."""
    for key in main.WHALE_ROLLUP_KEYS:
        assert key in DashboardStore.DURABLE_META_KEYS, (
            "%s is written for the NEXT process to read and is not named durable" % key)
    assert len(set(main.WHALE_ROLLUP_KEYS)) == 4
    assert not (set(main.WHALE_ROLLUP_KEYS)
                & {main.ROLLUP_HEARTBEAT_KEY, main.ROLLUP_CALLS_KEY,
                   main.ROLLUP_BUCKETS_KEY, main.ROLLUP_ERROR_KEY}), (
        "the two rollups share a key; one of them will overwrite the other's evidence")


def test_health_publishes_the_whale_half_with_its_own_unit(client, monkeypatch):
    """`movements`, not `rows` — the same count under the wrong noun is a wrong number."""
    _dependency(monkeypatch,
                whale_rollup_block={"last_run_at": "2026-12-31T06:36:52+00:00",
                                    "counted": 53, "unit": "movements", "buckets": 74, "ok": True,
                                    "overdue": False, "age_hours": 2.9, "reason": None})
    body = client.get("/health").get_json()
    assert body["whale_rollup"]["counted"] == 53
    assert body["whale_rollup"]["unit"] == "movements"
    assert body["whale_rollup"]["ok"] is True


def test_health_says_so_when_the_whale_rollup_failed(client, monkeypatch):
    """The state that matters: the whale trim is NOT happening and the endpoint carries the reason."""
    _dependency(monkeypatch,
                whale_rollup_block={"last_run_at": "2026-12-31T06:36:52+00:00", "counted": None,
                                    "unit": "movements", "buckets": None, "ok": False,
                                    "overdue": False, "age_hours": 2.9,
                                    "reason": "the whale aggregate could not be written"})
    body = client.get("/health").get_json()
    assert body["whale_rollup"]["ok"] is False
    assert "whale aggregate" in body["whale_rollup"]["reason"]


def rollup_fallback_keys(source: str):
    """The key sets of the `/health` fallback blocks in `source` — a plain text in, plain data out.

    *Split out as a function of the SOURCE rather than of the module so the refusal can be proven*:
    `scripts/prove_the_rollup_guard_refuses.py` hands this the same text with `counted` typed back to
    `calls` and requires the check to fail. **A guard whose subject cannot be made to misbehave in a
    test is a guard nobody has ever seen refuse.**
    """
    import ast
    import textwrap

    tree = ast.parse(textwrap.dedent(source))
    return [{k.value for k in node.keys}
            for node in ast.walk(tree)
            if isinstance(node, ast.Dict)
            and any(getattr(k, "value", None) == "buckets" for k in node.keys)]


def test_the_health_fallback_has_the_same_shape_as_the_real_block():
    """*A fallback with different keys is a reader that breaks exactly when the read has not run.*

    `/health` publishes `wallet["rollup_block"] or {a literal}` — so when the dependency read has not
    happened yet, the caller gets the LITERAL instead of the block. **The literal was written with
    `calls` in it and the real block has published `counted` since the same day: a client reading
    `counted` would work all day and fail on the one response that means "we have not managed to look
    yet".** Nothing else in this suite could see it, because every other test injects a block.

    Checked against the real function's own output rather than against a copy of its keys, so the two
    cannot drift apart again.
    """
    import app.blueprints.discovery as discovery

    real = set(main._rollup_state("2026-12-31T06:00:00+00:00", 1, 1, "").keys())
    fallbacks = rollup_fallback_keys(inspect.getsource(discovery.health))
    assert len(fallbacks) == 2, (
        "expected one fallback block per rollup, found %d" % len(fallbacks))
    for keys in fallbacks:
        assert keys == real, (
            "a /health fallback block has keys %s and the real block has %s — a reader would break "
            "on the response that means 'we have not looked yet'" % (sorted(keys), sorted(real)))


def test_the_two_rollup_blocks_are_read_from_their_own_keys(tmp_path, monkeypatch):
    """**THE SLICE OFF-BY-ONE, END TO END.**

    `discovery._dependency_state` splits one tuple of thirteen heartbeat names into `[:5]`, `[5:9]` and
    `[9:13]`. Positional unpacking is exactly the construct that keeps working after a name is inserted
    in the middle — *and it would keep working while publishing the traffic counts under the whale
    heading, which is the kind of wrong answer nothing else in this suite would notice.* So the real
    function is called here against a real store with both sets of stamps written, and it has to put
    each number in its own block.
    """
    import types
    import app.blueprints.discovery as discovery

    store = DashboardStore(tmp_path / "both_rollups.db")
    store.set_meta(main.ROLLUP_HEARTBEAT_KEY, "2026-12-31T06:00:00+00:00")
    store.set_meta(main.ROLLUP_CALLS_KEY, "48211")
    store.set_meta(main.ROLLUP_BUCKETS_KEY, "74")
    store.set_meta(main.ROLLUP_ERROR_KEY, "")
    store.set_meta(main.WHALE_ROLLUP_HEARTBEAT_KEY, "2026-12-31T06:00:00+00:00")
    store.set_meta(main.WHALE_ROLLUP_MOVEMENTS_KEY, "53")
    store.set_meta(main.WHALE_ROLLUP_BUCKETS_KEY, "12")
    store.set_meta(main.WHALE_ROLLUP_ERROR_KEY, "")

    stub = types.ModuleType("__main__")
    stub.__file__ = "C:/app/main.py"
    stub._wallet_state = {}
    stub._lock = main._lock
    stub.crm_store = main.crm_store
    stub.dashboard_db = store
    monkeypatch.setitem(sys.modules, "__main__", stub)

    _crm, _chain, _monitor, wallet, _backend = discovery._dependency_state()

    assert wallet["rollup_block"]["counted"] == 48211, wallet.get("rollup_block")
    assert wallet["rollup_block"]["unit"] == "rows"
    assert wallet["whale_rollup_block"]["counted"] == 53, wallet.get("whale_rollup_block")
    assert wallet["whale_rollup_block"]["unit"] == "movements"
    assert wallet["whale_rollup_block"]["buckets"] == 12


def test_the_whale_horizon_is_thirty_days_and_the_window_reaches_it():
    """Same decision, same reason, and the same pin against a well-meant erosion of it."""
    assert WHALE_RETENTION_DAYS_DEFAULT == 30
    assert WHALE_ROLLUP_DAYS_DEFAULT == WHALE_RETENTION_DAYS_DEFAULT, (
        "the whale rollup reaches back less far than the whale purge deletes — the same hole as the "
        "traffic ledger had, on the other table")


# ---------------------------------------------------------------------------
# THE ROW TYPE. 31.12.2026: `row[0]` on a Postgres row cost a deploy.
#
# *The two rollups shipped, and on the deployed service both published `ok: false` with the reason
# `"0"` — while every test in this file was green.* The reason is a dialect difference that a suite
# running on SQLite cannot see:
#
#   * SQLite hands back `sqlite3.Row`, which supports `row[0]` AND `row["day"]`;
#   * PostgreSQL hands back a `dict` — `_pg_open` sets `row_factory=dict_row` so that panel readers can
#     index by column name — so `row[0]` raises `KeyError: 0`, whose `str()` is the string `"0"`.
#
# **`"0"` is also what `str(KeyError("0"))` is not**: the message of a numeric key error is the key
# itself, so the failure arrived in `/health` as a reason that names nothing at all. The guards below
# run the SAME SQL against the SAME data and change ONE thing — the row type — because *a guard for a
# dialect difference has to fake the dialect, not the data.*
# ---------------------------------------------------------------------------


def _as_postgres_rows(store, monkeypatch):
    """Make every read come back as a `dict`, the way psycopg's `dict_row` does in production."""
    real = store.history._run

    def _run(sql, params=(), fetch=""):
        rows, rowcount = real(sql, params, fetch)
        if fetch == "one" and rows is not None:
            rows = dict(rows)
        elif fetch == "all" and rows:
            rows = [dict(row) for row in rows]
        return rows, rowcount

    monkeypatch.setattr(store.history, "_run", _run)
    assert isinstance(store.history._run("SELECT 1 AS n", (), "one")[0], dict), (
        "the fake dialect did not take — this guard would be measuring SQLite and calling it Postgres")
    return store


def test_the_request_rollup_reads_its_row_by_name_like_postgres(tmp_path, monkeypatch):
    """The whole pass, run against dict rows. Under the positional read it raised `KeyError: 0`."""
    store = DashboardStore(tmp_path / "pg_rows.db")
    _insert(store, _window_rows())
    _as_postgres_rows(store, monkeypatch)

    out = store.roll_up_requests(days=6)

    assert out["calls"] == 7, "a Postgres row must be read by name: %s" % out
    assert isinstance(out["buckets"], int) and out["buckets"] > 0, out
    assert out["first_day"] == _day(5) and out["last_day"] == _day(4), out
    assert out["backfill"] is True, out
    assert sum(r["calls"] for r in store.request_daily_totals()) == 7


def test_the_whale_rollup_reads_its_row_by_name_like_postgres(tmp_path, monkeypatch):
    store = DashboardStore(tmp_path / "pg_whale.db")
    _insert_whales(store, _whale_window_rows())
    _as_postgres_rows(store, monkeypatch)

    out = store.roll_up_whale_events(days=6, threshold=THRESHOLD)

    assert out["movements"] == 3, "a Postgres row must be read by name: %s" % out
    assert out["usdc"] == pytest.approx(22_500_000.0), out
    assert out["first_day"] == _day(5) and out["last_day"] == _day(4), out
    assert out["threshold"] == THRESHOLD, out
    assert sum(r["movements"] for r in store.whale_daily_totals()) == 3


def test_the_watermark_reads_both_of_its_ends_by_name_like_postgres(tmp_path, monkeypatch):
    """The second run is where the watermark is read and the row has four columns to get wrong.

    `_rollup_start_day` asks for `MAX(day)`, `MIN(day)` and `MIN(ts)` — three values out of two
    single-row reads — and the FIRST run never touches the watermark at all, which is why a guard that
    only ran the pass once would have missed the read that failed in production.
    """
    store = DashboardStore(tmp_path / "pg_watermark.db")
    _insert(store, _window_rows())
    _as_postgres_rows(store, monkeypatch)

    first = store.roll_up_requests(days=6)
    second = store.roll_up_requests(days=6)

    assert first["backfill"] is True and first["calls"] == 7, first
    assert second["backfill"] is False, (
        "the second run is not a backfill, and the watermark is what says so: %s" % second)
    assert second["first_day"] == _day(4), (
        "the watermark must come back as a DAY, not as the name of the column it was read from: %s"
        % second)
    assert sum(r["calls"] for r in store.request_daily_totals()) == 7, "counted twice"


def _statements(store, monkeypatch):
    """Every statement the pass issues, with its parameters, in order.

    *The rollup's cost is a property of the STATEMENTS it builds, so the guard has to watch the
    statements rather than the answer.* A pass that returns the right numbers by reading thirty days at
    once is a pass that will be cancelled on the real table — see the two measurements in
    `HistoryStore.roll_up_requests`.
    """
    real = store.history._run
    seen = []

    def _run(sql, params=(), fetch=""):
        seen.append((" ".join(sql.split()), tuple(params)))
        return real(sql, params, fetch)

    monkeypatch.setattr(store.history, "_run", _run)
    return seen


def _rollup_writes(seen, table):
    """`[(start, end)]` for each rollup INSERT into `table` — its own WHERE bounds, parsed."""
    writes = []
    for sql, params in seen:
        if not sql.startswith("INSERT INTO %s" % table):
            continue
        bounds = [p for p in params if isinstance(p, str) and "T" in p and p[4] == "-"]
        assert len(bounds) >= 2, "the INSERT carried no time bounds: %s %s" % (sql[:80], params)
        writes.append((datetime.fromisoformat(bounds[-2]), datetime.fromisoformat(bounds[-1])))
    return writes


def test_no_rollup_statement_covers_more_than_one_day(tmp_path, monkeypatch):
    """THE FIX FOR THE LIVE FAILURE, AS A PROPERTY OF THE SQL RATHER THAN OF A NUMBER.

    *Measured in production on 31.12.2026, with the read-only job's 25-second floor removed by timing the
    statement on the server: the aggregate over the whole 30-day window — 1,163,048 rows — took **52.9
    seconds**, and the heaviest single day (2026-12-16, 44,627 rows) took **1.2 seconds**. This module's
    statements are cancelled after **8 seconds**, which is the error the deployed rollup actually
    died of: `canceling statement due to statement timeout`.*

    **So the claim is not "the rollup is fast" — it is "no statement this pass builds is bigger than a
    day".** *A guard written against the total runtime would pass on a fast machine and mean nothing on
    a slow one; the statement's own bounds are the same on every machine.*
    """
    store = DashboardStore(tmp_path / "day_sized.db")
    _insert(store, _window_rows())
    seen = _statements(store, monkeypatch)

    out = store.roll_up_requests(days=6)
    writes = _rollup_writes(seen, "request_log_daily")

    assert out["calls"] == 7, out
    # ONE STATEMENT PER DAY OF THE WINDOW — and the count is taken from the window the pass reports
    # rather than typed here, because the first run starts at the OLDEST RETAINED ROW (26.12 for rows
    # five days old) and not at the `days` floor. *A guard with a hand-typed 6 would have been a guard
    # about the clock.* The floor only has to hold when the rows reach back further than it.
    assert out["days"] >= 5, "the window collapsed — this guard would be measuring one statement: %s" % out
    assert len(writes) == out["days"], (
        "a %d-day window is %d statements, not %d — the day is not the unit: %s"
        % (out["days"], out["days"], len(writes), writes))
    assert (writes[0][0].date().isoformat(), writes[-1][1].date().isoformat()) == out["window"], (
        "the statements cover %s..%s and the pass reports %s"
        % (writes[0][0].date(), writes[-1][1].date(), out["window"]))
    for start, end in writes:
        assert end - start == timedelta(days=1), (
            "a rollup statement covered %s, not one day — on the real table that is the 52.9-second "
            "statement against an 8-second limit: %s..%s" % (end - start, start, end))
    for earlier, later in zip(writes, writes[1:]):
        assert later[0] == earlier[1], (
            "the day-sized statements are not contiguous, so a day could be skipped: %s" % (writes,))


def test_the_whale_rollup_is_day_sized_too(tmp_path, monkeypatch):
    """The table that did NOT fail gets the same shape, because the size is not a property of the design.

    *68,977 rows aggregate in about a second, so this pass never met the 8-second line. It gets the same
    treatment anyway: at the $50k bar this feed reached 427 MB in under five days — roughly 90,000 rows a
    day — and a 30-day window of that is the same failing statement waiting to happen.*
    """
    store = DashboardStore(tmp_path / "whale_day_sized.db")
    _insert_whales(store, _whale_window_rows())
    seen = _statements(store, monkeypatch)

    out = store.roll_up_whale_events(days=6, threshold=THRESHOLD)
    writes = _rollup_writes(seen, "whaleflow_daily")

    assert out["movements"] == 3, out
    assert len(writes) == out["days"], (
        "a %d-day window is %d statements, not %d: %s" % (out["days"], out["days"], len(writes), writes))
    for start, end in writes:
        assert end - start == timedelta(days=1), (
            "a whale rollup statement covered %s: %s..%s" % (end - start, start, end))


def test_the_rollup_days_are_single_days_and_they_stop_at_the_window(tmp_path):
    """`_rollup_days` is the unit the whole fix rests on, so it is checked directly.

    *It yields midnights one day apart, and it never yields the closing bound* — the window is half-open
    `[start, end)` so that today, which is not a complete day, is never frozen at a partial count.
    """
    from integrations.dashboard_store import HistoryStore

    start = datetime(2026, 12, 1, 13, 45, tzinfo=timezone.utc)     # a mid-day start, floored to midnight
    end = datetime(2026, 12, 5, tzinfo=timezone.utc)
    days = list(HistoryStore._rollup_days(start, end))

    assert days == [datetime(2026, 12, day, tzinfo=timezone.utc) for day in (1, 2, 3, 4)], days
    assert end not in days, "the closing bound is not a complete day and must not be rolled up"
    assert not list(HistoryStore._rollup_days(end, end)), "an empty window must yield nothing at all"


def single_row_positional_offenders(source: str):
    """`[(lineno, name)]` for every integer subscript of a name bound to a SINGLE-row read.

    *A function of the SOURCE rather than of the file*, for the reason the `/health` fallback helper is:
    a guard that can only read the live file cannot be shown to refuse, and **a guard never seen to
    refuse is not a guard.** `scripts/prove_the_rollup_guard_refuses.py` feeds it the shipped
    positional read.
    """
    tree = ast.parse(source)
    offenders = []

    def is_one_row_call(node):
        if not isinstance(node, ast.Call):
            return False
        func = node.func
        name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
        if name != "_run":
            return False
        for kw in node.keywords:
            if kw.arg == "fetch" and isinstance(kw.value, ast.Constant):
                return kw.value.value == "one"
        for arg in node.args[2:3]:
            if isinstance(arg, ast.Constant):
                return arg.value == "one"
        return False

    def bound_names(target):
        """Every plain name a target binds — `rows, _ = …` binds two, and the tuple is the usual shape."""
        if isinstance(target, ast.Name):
            return [target.id]
        if isinstance(target, (ast.Tuple, ast.List)):
            return [n for t in target.elts for n in bound_names(t)]
        return []

    def scope_nodes(scope):
        """One scope's own statements — never the scopes nested inside it.

        *A `comprehension` binds its own `row`, and the module's top level is not the inside of every
        function in it*: walking the whole module as one scope is what made the first version of this
        guard accuse `{row[1] for row in rows}` on a `PRAGMA` — a SQLite-only read, and not the defect.
        **A checker that fails everything is a checker to doubt before a service to accuse.**
        """
        for node in scope.body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue
            yield from ast.walk(node)

    def walk_scope(scope):
        """Names bound to a single row in this scope, to a fixed point (aliases included)."""
        nodes = list(scope_nodes(scope))
        single = set()
        for node in nodes:
            if not isinstance(node, ast.Assign):
                continue
            targets = [n for t in node.targets for n in bound_names(t)]
            value = node.value
            origin = False
            if isinstance(value, ast.Subscript) and is_one_row_call(value.value):
                origin = True                       # `row = self._run(..., "one")[0]`
            if is_one_row_call(value):
                origin = True                       # `rows, _ = self._run(..., fetch="one")`
            if not origin:
                names = (list(value.values) if isinstance(value, ast.BoolOp) else [value])
                origin = any(isinstance(n, ast.Name) and n.id in single for n in names)
            if origin:
                single.update(targets)
        for node in nodes:
            if (isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name)
                    and node.value.id in single and isinstance(node.slice, ast.Constant)
                    and isinstance(node.slice.value, int)):
                offenders.append((node.lineno, node.value.id))

    walk_scope(tree)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            walk_scope(node)

    return sorted(set(offenders))


def test_no_single_row_read_in_the_store_is_indexed_by_position():
    """A source guard over the whole module, so the next `row[0]` cannot arrive with no test at all.

    *The pass-level guards above only cover the reads that a test happens to execute.* This one walks
    the AST for every name bound to a SINGLE-row `_run` — including through the `row = rows or (None,)`
    alias that the shipped defect used — and refuses any integer subscript of it. `_run(…, fetch="all")`
    results are lists and are indexed positionally on purpose all over this module; only single rows
    are in scope, because a single row is the one thing whose type differs between the dialects.
    """
    offenders = single_row_positional_offenders(
        (ROOT / "integrations" / "dashboard_store.py").read_text(encoding="utf-8"))
    assert not offenders, (
        "a single-row read is indexed by position — that is a `dict` in production and a "
        "`KeyError: 0` whose message is the string \"0\": %s"
        % ", ".join("line %d: %s[...]" % site for site in offenders))


def test_the_row_type_guard_can_actually_see_the_shipped_defect():
    """The guard above is fed the code that shipped, so it cannot pass by seeing nothing at all.

    *The shipped read was not a bare `row[0]`*: it reached the column through `row = rows or (None,)`,
    an alias of a tuple-unpacked single-row read. A scanner that only understood the direct form would
    report nothing and look like a clean bill of health — **an absence of findings is only evidence if
    the checker has been shown to find the thing.**
    """
    shipped = (
        "def _rollup_start_day(self):\n"
        "    rows, _ = self._run(\"SELECT MAX(day) AS last_day\", (), fetch=\"one\")\n"
        "    row = rows or (None, None)\n"
        "    return str(row[0])[:10] if row[0] else None\n")
    assert single_row_positional_offenders(shipped), (
        "the scanner did not see a positional read of a single row — the guard in this file is "
        "measuring nothing")

    clean = (
        "def _rollup_start_day(self):\n"
        "    row = self._run(\"SELECT MAX(day) AS last_day\", (), \"one\")[0]\n"
        "    return str(row[\"last_day\"])[:10] if row else None\n")
    assert not single_row_positional_offenders(clean), (
        "the scanner accuses a row read by name — a checker that fails everything is a checker to "
        "doubt before a service to accuse")


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(pytest.main([__file__, "-v"]))
