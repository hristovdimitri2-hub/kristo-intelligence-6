# -*- coding: utf-8 -*-
"""The bound on `request_log` must be watched, not assumed.

WHY THIS FILE EXISTS. `request_log` is the only table in this service with no
natural limit, and what limits it is `main._request_log_retention` — a daemon thread
started ONCE, at process start. Measured 03.12.2026, the bound was holding:

    request_log       1,121,511 rows   oldest 2026-11-03T06:19:02Z
    older than 30d        5,277 rows
    older than 60d            0 rows
    394,854,400 bytes, and 21,031–39,972 rows/day over 21.11–02.12

The oldest surviving row sat at **exactly 30.0 days**, which is the signature of a
pass that ran at the last boot and deleted everything past its cutoff. So the bound
held — and the only way to know that was to read the shape of the data.

**That is an assumption about restarts.** Auto-deploy restarts this service on every
push, which is why nobody noticed that nothing else does: switch auto-deploy off, or
leave one instance running, and the table grows at 21,000–40,000 rows a day with no
alarm, no heartbeat and no test. The failure is not "the dashboard is slow", it is
*Postgres storage full*, which takes payments down with it.

So the pass stamps itself and `/health` ages the stamp. This file pins both halves,
including the one that is easy to lose: **the stamp has to be in the DURABLE store**,
or the restart it describes is the restart that wipes it — the same defect the
arbitrage and signal snapshots already paid for.
"""
from __future__ import annotations

import os
import sys
from datetime import datetime, timedelta, timezone

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main  # noqa: E402
from integrations.dashboard_store import DashboardStore  # noqa: E402


def _iso(hours_ago: float) -> str:
    return (datetime.now(timezone.utc)
            - timedelta(hours=hours_ago)).isoformat()


# ── 1. ageing the stamp ────────────────────────────────────────────────────


def test_a_fresh_stamp_is_not_overdue():
    state = main._retention_state(_iso(0.5))

    assert state["overdue"] is False
    assert state["age_hours"] == pytest.approx(0.5, abs=0.05)
    assert state["last_run_at"] is not None
    assert state["reason"] is None, "a healthy bound needs no explanation"


def test_a_stamp_older_than_the_limit_is_overdue_and_says_why():
    state = main._retention_state(_iso(main.RETENTION_OVERDUE_HOURS + 12))

    assert state["overdue"] is True
    assert state["age_hours"] > main.RETENTION_OVERDUE_HOURS
    assert "has not" in (state["reason"] or ""), (
        "a boolean cannot tell 'the pass stopped' from 'it never ran'; the reason "
        "has to say which — got %r" % state["reason"])


def test_no_stamp_at_all_is_overdue_and_is_not_the_same_answer_as_a_stale_one():
    """The worst case, and it must be distinguishable from the merely late one."""
    state = main._retention_state(None)

    assert state["overdue"] is True
    assert state["last_run_at"] is None, (
        "a missing stamp must not be dressed up as a timestamp")
    assert state["age_hours"] is None
    assert "ever been recorded" in (state["reason"] or "")


def test_an_unreadable_stamp_is_overdue_rather_than_an_exception():
    """A stamp we cannot parse is not evidence that the pass ran."""
    for junk in ("not-a-date", "", "2026-13-45T99:99:99", "0"):
        state = main._retention_state(junk)
        assert state["overdue"] is True, junk
        assert state["last_run_at"] is None, junk


def test_the_age_is_measured_against_the_clock_it_is_given():
    """The only way to test an age is to be able to say what 'now' is."""
    fixed = datetime(2026, 12, 3, 12, 0, tzinfo=timezone.utc)
    state = main._retention_state("2026-12-03T06:00:00+00:00", now=fixed)

    assert state["age_hours"] == pytest.approx(6.0, abs=0.01)
    assert state["overdue"] is False


def test_a_naive_stamp_is_read_as_utc_rather_than_crashing():
    """A stamp written without an offset is still a stamp."""
    state = main._retention_state("2026-12-03T06:00:00",
                                  now=datetime(2026, 12, 3, 12, 0,
                                               tzinfo=timezone.utc))
    assert state["age_hours"] == pytest.approx(6.0, abs=0.01)


# ── 2. the pass stamps itself, and the stamp survives the restart ──────────


def test_a_completed_pass_publishes_the_heartbeat(tmp_path, monkeypatch):
    """Through the real function, with a store this test owns."""
    store = DashboardStore(tmp_path / "retention.db")
    monkeypatch.setattr(main, "dashboard_db", store, raising=False)
    monkeypatch.setattr(main, "_isolated_store", lambda name: store, raising=False)
    monkeypatch.setattr(store, "purge_old_requests", lambda days=30: 7,
                        raising=False)

    main._request_log_retention()

    stamp = store.get_meta(main.RETENTION_HEARTBEAT_KEY, "")
    assert stamp, "the pass must stamp itself, or the bound stays unwatched"
    assert store.get_meta(main.RETENTION_REMOVED_KEY, "") == "7"
    assert main._retention_state(stamp)["overdue"] is False


def test_a_failed_pass_does_not_stamp_itself(tmp_path, monkeypatch):
    """An absence must never refresh the stamp — the whole point of keeping it."""
    store = DashboardStore(tmp_path / "retention_fail.db")
    monkeypatch.setattr(main, "dashboard_db", store, raising=False)

    def boom(name):
        raise RuntimeError("the store is unreachable")

    monkeypatch.setattr(main, "_isolated_store", boom, raising=False)

    main._request_log_retention()          # must not raise

    assert store.get_meta(main.RETENTION_HEARTBEAT_KEY, "") in ("", None), (
        "a pass that did not run must not report that it did")


def test_the_retention_keys_are_named_as_durable():
    """Naming a key here is the ONLY thing that puts it in `dashboard_meta`.

    On the ephemeral disk the stamp would be wiped by the very restart it
    describes, which is the defect the arbitrage and signal snapshots already paid
    for twice.
    """
    for key in (main.RETENTION_HEARTBEAT_KEY, main.RETENTION_REMOVED_KEY):
        assert key in DashboardStore.DURABLE_META_KEYS, (
            "%s is written for the NEXT process to read; a key that is not named "
            "here lives on the ephemeral disk and is gone by then" % key)


def test_the_heartbeat_round_trips_through_the_store(tmp_path, monkeypatch):
    store = DashboardStore(tmp_path / "retention_round.db")
    monkeypatch.setattr(main, "dashboard_db", store, raising=False)

    main._publish_retention_heartbeat(11)

    assert store.get_meta(main.RETENTION_HEARTBEAT_KEY, "")
    assert store.get_meta(main.RETENTION_REMOVED_KEY, "") == "11"


# ── 3. and it is on the surface an alarm can read ─────────────────────────


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    return main.app.test_client()


def test_health_publishes_the_retention_block(client, monkeypatch):
    import app.blueprints.discovery as discovery

    monkeypatch.setattr(
        discovery, "_cached_dependency_state",
        lambda budget=None: (True, True, True, {
            "retention_block": {
                "last_run_at": "2026-12-03T06:19:02+00:00",
                "removed": 5277, "age_hours": 1.5, "overdue": False,
                "reason": None,
            },
        }, "postgresql"), raising=False)

    body = client.get("/health").get_json()

    assert body["retention"]["last_run_at"] == "2026-12-03T06:19:02+00:00"
    assert body["retention"]["overdue"] is False


def test_health_says_not_looked_yet_rather_than_fine(client, monkeypatch):
    """`overdue: null` is a third answer and must not read as `false`."""
    import app.blueprints.discovery as discovery

    monkeypatch.setattr(
        discovery, "_cached_dependency_state",
        lambda budget=None: (True, True, True, {}, "postgresql"), raising=False)

    body = client.get("/health").get_json()

    assert body["retention"]["overdue"] is None, (
        "'we have not looked' and 'the bound is holding' are different answers")
    assert "has not run yet" in body["retention"]["reason"]


def test_health_reports_an_overdue_bound_as_overdue(client, monkeypatch):
    import app.blueprints.discovery as discovery

    monkeypatch.setattr(
        discovery, "_cached_dependency_state",
        lambda budget=None: (True, True, True, {
            "retention_block": {"last_run_at": None, "removed": None,
                                "age_hours": None, "overdue": True,
                                "reason": "no retention pass has ever been recorded"},
        }, "postgresql"), raising=False)

    body = client.get("/health").get_json()

    assert body["retention"]["overdue"] is True
    assert body["status"] == "ok", (
        "an unwatched bound is a warning, not a reason to tell the platform this "
        "instance is down — /health is what restarts us")
