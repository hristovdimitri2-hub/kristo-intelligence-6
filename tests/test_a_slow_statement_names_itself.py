# -*- coding: utf-8 -*-
"""A long hold on the shared Postgres link must name the STATEMENT, not only the thread.

WHY THIS EXISTS, measured live on 02.12.2026:

    shared Postgres link busy for 2s; holder=arb-radar held=81s;
    refusing instead of queueing every caller behind it
    request log write failed (TimeoutError)
    requests_summary[funnel] unavailable (QueryCanceled)

The log named the THREAD. The thread is a loop that scans every 60 seconds and writes
three small keys, and its payload is capped at `ARB_MAX_OPPORTUNITIES = 20` — a few
kilobytes — so "arb-radar held it for 81s" is not an explanation, and the payload cannot
be the cause. **A guess about which query is slow is worth nothing; the next occurrence
has to name it.** That is what this pins.

The failure this guards against is not the slow query itself. It is that a slow query on
ONE shared link refuses every other caller, including the write that records arrivals —
so the ledger the whole project depends on silently stops.
"""
from __future__ import annotations

import logging
import os
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import integrations.dashboard_store as dashboard_store  # noqa: E402


class _SlowCursor:
    def __init__(self, delay):
        self.delay = delay
        self.rowcount = 1

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def execute(self, sql, params=()):
        time.sleep(self.delay)

    def fetchall(self):
        return []

    def fetchone(self):
        return None


class _SlowConnection:
    def __init__(self, delay):
        self.delay = delay

    def cursor(self):
        return _SlowCursor(self.delay)

    def commit(self):
        pass

    def close(self):
        pass


def _store(delay):
    """A `HistoryStore` on the Postgres path, with a statement that takes `delay`.

    `HistoryStore` is the class that owns `_run` and the shared link; `DashboardStore`
    is the facade over it and exposes `backend` as a read-only property, which is how
    the first version of this test failed — on the harness rather than on the code.
    """
    store = dashboard_store.HistoryStore(
        lambda: None, threading.Lock(), "postgresql://fake/db", ensure_schema=False)
    store._pg_lock = threading.Lock()
    store._pg_conn = None
    store._pg_lock_owner = None
    store._pg_lock_since = None
    store._pg_connection = lambda *a, **k: _SlowConnection(delay)
    return store


def test_a_long_hold_names_the_statement(caplog, monkeypatch):
    """The instrument. Without it the next incident is another named thread."""
    monkeypatch.setattr(dashboard_store, "SLOW_STATEMENT_SECONDS", 0.01)
    store = _store(delay=0.05)

    with caplog.at_level(logging.WARNING, logger="integrations.dashboard_store"):
        store._run("SELECT 1 FROM request_log WHERE path = ?")

    named = [r.getMessage() for r in caplog.records if "held" in r.getMessage()]
    assert named, "a hold past the threshold must be logged at all"
    assert any("SELECT 1 FROM request_log" in message for message in named), (
        "the warning must carry the statement, or the next incident names a thread "
        "again: %r" % named)


def test_a_fast_statement_is_not_logged(caplog, monkeypatch):
    """A diagnostic that fires on every statement is noise, and noise gets filtered."""
    monkeypatch.setattr(dashboard_store, "SLOW_STATEMENT_SECONDS", 5.0)
    store = _store(delay=0.0)

    with caplog.at_level(logging.WARNING, logger="integrations.dashboard_store"):
        store._run("SELECT 1")

    assert not [r for r in caplog.records if "held" in r.getMessage()], (
        "an ordinary statement must not be reported as a stalled holder")


def test_the_lock_is_released_even_when_the_statement_fails(monkeypatch):
    """The hold is released in a `finally`, and that must survive an exception."""
    monkeypatch.setattr(dashboard_store, "SLOW_STATEMENT_SECONDS", 0.01)
    store = _store(delay=0.0)

    class _Boom(_SlowCursor):
        def execute(self, sql, params=()):
            raise RuntimeError("statement failed")

    class _BoomConnection(_SlowConnection):
        def cursor(self):
            return _Boom(0.0)

    store._pg_connection = lambda *a, **k: _BoomConnection(0.0)
    try:
        store._run("SELECT 1")
    except RuntimeError:
        pass
    assert not store._pg_lock.locked(), (
        "a failed statement must not leave the one shared link held for ever")
