# -*- coding: utf-8 -*-
"""The slow summary read must not hold the ONE shared Postgres link.

WHY THIS EXISTS, measured live on 02.12.2026:

    15:38:54  requests_summary[funnel] unavailable (QueryCanceled)
    15:39:05  shared Postgres link busy for 2s; holder=arb-radar held=81s
    15:39:05  request log write failed (TimeoutError)
    16:00:19  shared Postgres link held 8.0s by dashboard-refresh —
              statement: SELECT path, SUM(CASE WHEN status_code …

These panels are full scans of `request_log`, and the module's own comment records them
taking 10-21 SECONDS over ~783K rows with no retention. Routed through `_run` they hold
`_pg_lock` for the whole statement and every other caller is refused after a two-second
wait — **including the write that records arrivals, which is the one asset this project
has.**

`_private_runner` already existed for exactly this and the snapshot pass already used it.
**The on-demand path did not, so the defect survived beside its own fix** — which is why
this test asserts the connection rather than the outcome: a future refactor can keep the
numbers identical and put the read back on the shared link.
"""
from __future__ import annotations

import contextlib
import os
import sys
import threading

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import integrations.dashboard_store as dashboard_store  # noqa: E402


def _store(backend):
    store = dashboard_store.HistoryStore(
        lambda: None, threading.Lock(),
        "postgresql://fake/db" if backend == "postgresql" else "",
        ensure_schema=False)
    return store


def _private(used):
    @contextlib.contextmanager
    def private():
        used.append(True)
        yield (lambda sql, params=(), fetch="": ([] if fetch == "all" else None, 0))
    return private


def test_the_summary_opens_its_own_connection_on_postgres(monkeypatch):
    store = _store("postgresql")
    monkeypatch.setattr(store, "_run", lambda *a, **k: pytest.fail(
        "the slow summary read went through the shared link again"))
    used = []
    monkeypatch.setattr(store, "_private_runner", _private(used))

    try:
        store._requests_summary_compute(panels=())
    except Exception:                                               # noqa: BLE001
        pass                                    # the shape of the result is not the point

    assert used, (
        "the summary must open its own connection: on the shared link it holds "
        "`_pg_lock` for a full-table scan and the arrival-ledger write is refused")


def test_the_sqlite_path_still_uses_the_ordinary_runner(monkeypatch):
    """No shared link exists there, so the change must not touch that path.

    `_private_runner` already yields `_run` on SQLite; this pins that the guard does not
    open a connection nobody needs.
    """
    store = _store("sqlite")
    used = []
    monkeypatch.setattr(store, "_private_runner", _private(used))
    monkeypatch.setattr(store, "_run", lambda *a, **k: ([], 0))

    try:
        store._requests_summary_compute(panels=())
    except Exception:                                               # noqa: BLE001
        pass

    assert not used, "SQLite has no shared link to contend for"


def test_an_explicit_runner_is_still_honoured(monkeypatch):
    """The snapshot pass hands in its own runner, and that must keep winning."""
    store = _store("postgresql")
    monkeypatch.setattr(store, "_run", lambda *a, **k: pytest.fail("shared link"))
    nominated = []
    monkeypatch.setattr(store, "_private_runner", _private(nominated))

    try:
        store._requests_summary_compute(
            panels=(), runner=lambda sql, params=(), fetch="": ([], 0))
    except Exception:                                               # noqa: BLE001
        pass

    assert not nominated, (
        "a caller that supplied a runner must not have another connection opened "
        "underneath it")
