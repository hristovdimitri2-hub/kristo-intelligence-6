# -*- coding: utf-8 -*-
"""`/health` must answer while the store is unreachable, and it must answer fast.

WHY THIS FILE EXISTS. Five Render deploys failed on 01–02.12.2026, each
`update_failed` about fifteen and a half minutes in, while `/health` answered 200
from outside the whole time. Render's own log for one of them says both
`==> Timed Out` and `==> Detected service running on port 10000` — a service that
started and was never accepted. `/health` called `_dependency_state()`, which does
a `SELECT 1` through the CRM store and three `get_meta` reads behind the shared
link; a platform probe waits for this route, this route waited for a database
another instance was holding, and the deploy failed for a reason unrelated to the
code.

**A test double proves the code you wrote, never the wiring you forgot** — so the
tests below do not assert that a helper was called. They make the store BLOCK, for
real, and then assert that `/health` still answers 200 inside a wall-clock bound.
That is the only assertion that would have caught the defect.
"""
import os
import sys
import threading
import time

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main as main_mod  # noqa: E402
from app.blueprints import discovery  # noqa: E402


@pytest.fixture()
def client():
    main_mod.app.config["TESTING"] = True
    return main_mod.app.test_client()


@pytest.fixture(autouse=True)
def _forget_the_cache():
    """Every test starts with no cached dependency read."""
    def _clear():
        with discovery._DEPENDENCY_CACHE_LOCK:
            discovery._DEPENDENCY_CACHE["state"] = None
            discovery._DEPENDENCY_CACHE["at"] = 0.0
    _clear()
    yield
    _clear()


def _blocking_store(monkeypatch, seconds=30.0):
    """Make the CRM store's health probe hang, the way a contended link does.

    This is the real failure mode: `is_healthy()` runs `SELECT 1` and a psycopg
    connect attempt can sit on it. The double blocks rather than raising, because
    an exception would take a different path through the code and prove less.
    """
    entered = threading.Event()
    release = threading.Event()

    def _hang():
        entered.set()
        release.wait(timeout=seconds)
        return True

    monkeypatch.setattr(main_mod.crm_store, "is_healthy", _hang, raising=False)
    return entered, release


def test_health_answers_while_the_store_hangs(client, monkeypatch):
    """The route the platform probes cannot be held open by the store.

    THE BOUND IS THE STORE'S HANG TIME, NOT THE SCHEDULER'S. The store double hangs
    for thirty seconds, so anything that answers in a small fraction of that proves
    the route did not wait for it — which is the property five failed deploys were
    about. A tight wall-clock bound (1.0s against a 0.3s read budget) was tried and
    is a different measurement: it is mostly the machine. Measured 03.12.2026, with
    a hanging store and a budget of 0.3s:

        alone on an idle machine    0.30s
        loaded                      1.19s   <- the old bound was red here
        loaded, ten probes          2.33s

    `Thread.join(timeout=0.3)` returns late when the process is not being scheduled,
    so a 1.0s assertion was reporting the load on the box, and it went red twice in
    one day on a route that had not changed. The budget itself is still asserted
    directly, against its constant, by
    `test_the_budget_is_short_enough_to_be_a_platform_probe`.
    """
    entered, release = _blocking_store(monkeypatch)
    started = time.monotonic()
    response = client.get("/health")
    elapsed = time.monotonic() - started
    release.set()

    assert response.status_code == 200, (
        "/health is a liveness check; it must answer 200 whatever the store does")
    assert elapsed < 5.0, (
        "/health took %.2fs with the store hanging for 30s (read budget %.2fs). "
        "The platform probe waits for this route, so a slow store becomes a failed "
        "deploy." % (elapsed, discovery.HEALTH_READ_BUDGET_SECONDS))


def test_health_stays_within_the_budget_repeatedly(client, monkeypatch):
    """Not a one-off: ten probes in a row must all be inside the bound.

    THE BOUND IS THE STORE'S HANG TIME, NOT THE SCHEDULER'S — see
    `test_health_answers_while_the_store_hangs` for the measurements that forced
    that. What this adds is CONSISTENCY: no probe among ten is the one that waits.

    AND IT FOUND SOMETHING. A failed read never populates the cache, so with the
    store hanging EVERY probe pays the full read budget and leaves one more blocked
    worker thread behind it — ten by the tenth probe. Measured 03.12.2026:
    0.30s per probe when the machine is idle, and 2.33s worst-of-ten under load.
    That is the route's behaviour, not the test's, and it is recorded as an open
    item rather than papered over here.
    """
    release = threading.Event()

    def _hang():
        release.wait(timeout=30.0)
        return True

    monkeypatch.setattr(main_mod.crm_store, "is_healthy", _hang, raising=False)
    worst = 0.0
    try:
        for _ in range(10):
            started = time.monotonic()
            response = client.get("/health")
            worst = max(worst, time.monotonic() - started)
            assert response.status_code == 200
    finally:
        release.set()

    assert worst < 5.0, (
        "worst of ten probes was %.2fs while the store hung for 30s (read budget "
        "%.2fs) — no probe may wait for the store"
        % (worst, discovery.HEALTH_READ_BUDGET_SECONDS))


def test_the_body_still_carries_the_dependencies(client):
    """The picture is not lost by making the route fast."""
    body = client.get("/health").get_json()
    assert body["service"] == "up"
    assert body["status"] in ("ok", "degraded")
    assert "database" in body and "ready" in body["database"]
    assert "backend" in body["database"]
    assert "blockchain" in body
    assert "monitor_ready" in body["blockchain"]


def test_a_stale_read_is_distinguishable_from_a_missing_one(client, monkeypatch):
    """`dependencies_read` is the difference between 'down' and 'not looked yet'.

    It sits OUTSIDE the `database` block, whose exact shape
    tests/test_integration.py::test_health_endpoint asserts — that contract is
    worth keeping, and freshness is a property of the response rather than of the
    database.
    """
    release = threading.Event()

    def _hang():
        release.wait(timeout=30.0)
        return True

    monkeypatch.setattr(main_mod.crm_store, "is_healthy", _hang, raising=False)
    try:
        body = client.get("/health").get_json()
        assert "dependencies_read" in body
        assert body["dependencies_read"]["source"] in ("store", "memory")
        # The database block keeps exactly the shape it always had.
        assert body["database"]["backend"]
        assert "ready" in body["database"]
    finally:
        release.set()


def test_ready_still_does_the_real_read(client, monkeypatch):
    """/ready is where the honest, blocking answer belongs — it must not be cached."""
    calls = {"n": 0}

    def _count():
        calls["n"] += 1
        return True

    monkeypatch.setattr(main_mod.crm_store, "is_healthy", _count, raising=False)
    client.get("/ready")
    client.get("/ready")
    assert calls["n"] >= 2, (
        "/ready must ask the store every time; caching it there would hide a "
        "dependency coming back")


def test_the_budget_is_short_enough_to_be_a_platform_probe():
    """A number, asserted, because a bound nobody checks is a comment."""
    assert discovery.HEALTH_READ_BUDGET_SECONDS <= 1.0
    assert discovery.HEALTH_READ_BUDGET_SECONDS > 0


def test_the_cache_default_is_zero_so_callers_see_their_own_writes():
    """Production opts into the TTL; tests and any other caller get fresh reads."""
    if "KRISTO_HEALTH_CACHE_TTL_SECONDS" not in os.environ:
        assert discovery.HEALTH_CACHE_TTL_SECONDS == 0.0
