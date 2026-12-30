"""The 503 on a ledger route must name the CAUSE, or the next outage costs the same twenty minutes.

WHAT HAPPENED. On 30.12.2026, for about fifteen minutes, the three ledger routes
(`/api/v1/settlements/export`, `/api/v1/settlement-classes`, `/api/v1/settlement-routes`) answered 503
while `/health`, `/ready`, `/api/dashboard/data` and every paid route were healthy. **The cause was
unknowable from outside:** one route caught the exception and logged it, the export route's store function
logged it and returned `None`, and Render's public API exposes no logs for this service (the logs endpoint
answers 404). So the response said the ledger was unreadable and nothing about why — *and twenty minutes went
into guessing at a failure whose class name would have settled it.*

These tests pin the smallest honest fix: the exception CLASS NAME travels in the 503 payload. A class name is
not a message, carries no data from the database, and separates two opposite diagnoses — an operational
fault is the connection, a programming fault is our own SQL.
"""
from __future__ import annotations

import os
import pathlib
import sys

os.environ.setdefault("KRISTO_DISABLE_BACKGROUND_THREADS", "true")

import pytest  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import main  # noqa: E402
from integrations import dashboard_store  # noqa: E402

LEDGER_ROUTES = ("/api/v1/settlements/export", "/api/v1/settlement-classes",
                 "/api/v1/settlement-routes")


@pytest.fixture()
def client():
    main.app.config["TESTING"] = True
    return main.app.test_client()


@pytest.mark.parametrize("route", LEDGER_ROUTES)
def test_a_broken_ledger_read_names_the_cause(monkeypatch, client, route):
    """Force the read to fail the way the store reports failure, and require the class name.

    TWO SHAPES, because the two halves of the ledger report failure differently and that is exactly why
    one of them was undiagnosable: `payment_guard_export_rows` **swallows** the exception and returns
    None, while the two summary functions **raise**. A test that only exercised one shape would have
    missed the route that could not name a cause at all.
    """
    def swallow(*_args, **_kwargs):
        return None        # the export store's contract: log, keep the class name, return None

    def raise_it(*_args, **_kwargs):
        raise ConnectionError("the link is gone")

    monkeypatch.setattr(main.dashboard_db, "payment_guard_export_rows", swallow)
    monkeypatch.setattr(main.dashboard_db, "settlement_class_summary", raise_it)
    monkeypatch.setattr(main.dashboard_db, "settlement_route_summary", raise_it)
    monkeypatch.setattr(main.dashboard_db, "last_ledger_error", lambda: "OperationalError")

    response = client.get(route)
    assert response.status_code == 503, route
    body = response.get_json()
    assert "cause" in body, "%s answered 503 without a cause" % route
    # The two summary routes see the exception themselves, so they name ITS class; the export route
    # reads the class the store kept. Both must be a real name, never empty and never a guess.
    assert body["cause"] in ("OperationalError", "ConnectionError"), body.get("cause")


def test_the_export_route_reports_the_class_the_store_kept(monkeypatch, client):
    """The export route cannot see the exception, so it must publish what the store kept."""
    monkeypatch.setattr(main.dashboard_db, "payment_guard_export_rows", lambda *a, **k: None)
    monkeypatch.setattr(main.dashboard_db, "last_ledger_error", lambda: "ProgrammingError")
    body = client.get("/api/v1/settlements/export").get_json()
    assert body["cause"] == "ProgrammingError"


def test_the_export_route_reports_unknown_rather_than_inventing_a_cause(monkeypatch, client):
    """A store that kept no reason must say `unknown`, not guess."""
    monkeypatch.setattr(main.dashboard_db, "payment_guard_export_rows", lambda *a, **k: None)
    monkeypatch.setattr(main.dashboard_db, "last_ledger_error", lambda: "")
    body = client.get("/api/v1/settlements/export").get_json()
    assert body["cause"] == "unknown"


def test_the_store_keeps_the_class_name_when_a_read_fails(monkeypatch):
    """The other half: the class name has to be kept somewhere to travel at all."""
    store = dashboard_store.HistoryStore.__new__(dashboard_store.HistoryStore)
    store.backend = "test"          # `__new__` skips __init__, and the log line names the backend

    def explode(*_a, **_k):
        raise RuntimeError("nope")

    monkeypatch.setattr(store, "_run", explode)
    store._last_ledger_error = ""
    assert store.payment_guard_export_rows() is None
    assert store._last_ledger_error == "RuntimeError"


def test_a_good_read_clears_a_previous_error(monkeypatch):
    """A stale cause on a working ledger is a lie about the present."""
    store = dashboard_store.HistoryStore.__new__(dashboard_store.HistoryStore)
    store.backend = "test"
    monkeypatch.setattr(store, "_run", lambda *a, **k: ([], 0))
    store._last_ledger_error = "OperationalError"
    assert store.payment_guard_export_rows() == []
    assert store._last_ledger_error == ""


def test_a_healthy_ledger_still_answers_200_and_carries_no_cause(client):
    """The ordinary path is untouched: no cause field on a working response."""
    response = client.get("/api/v1/settlements/export")
    assert response.status_code == 200
    assert "cause" not in response.get_json()
