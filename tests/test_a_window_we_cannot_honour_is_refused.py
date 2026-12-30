"""A window we cannot honour must be refused, never answered as if it were honoured.

THE DEFECT, measured 30.12.2026. `agenticrouter.io` publishes `payers30d` and `calls30d` for this service,
so the next move was to compare them with our own numbers — and our ledger endpoints answer
`window: all_time`. Asking for a window returned **HTTP 200 with the all_time figures**:

    GET /api/v1/settlement-classes?days=30        -> 200, window "all_time", 27 payers, 103 settlements
    GET /api/v1/settlement-classes?window=30d     -> 200, window "all_time", the same
    GET /api/v1/settlement-classes?since=…        -> 200, window "all_time", the same

*A caller who asked for thirty days got a number about every day since September, and nothing said the
parameter had been dropped.* **Any comparison built on that is between two different windows, and it would
look like a disagreement about the market rather than about the question.** These tests pin the refusal, and
the second one pins that the ordinary call still answers.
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

LEDGER_ROUTES = ("/api/v1/settlement-classes", "/api/v1/settlement-routes")


@pytest.fixture()
def client():
    main.app.config["TESTING"] = True
    return main.app.test_client()


@pytest.mark.parametrize("route", LEDGER_ROUTES)
@pytest.mark.parametrize("param", ("days=30", "window=30d", "since=2026-11-30", "to=2026-12-01"))
def test_a_window_request_is_refused_rather_than_answered_with_all_time(client, route, param):
    response = client.get("%s?%s" % (route, param))
    assert response.status_code == 400, (
        "%s?%s answered %s — a window we cannot honour must be refused, because a 200 would "
        "carry all_time figures under a thirty-day question"
        % (route, param, response.status_code))
    body = response.get_json()
    assert body["error"] == "unsupported_window"
    assert body["window"] == "all_time"
    assert param.split("=")[0] in body["asked_for"]
    assert "/api/v1/settlements/export" in body["message"]
    assert "NOT applied" in body["message"]


@pytest.mark.parametrize("route", LEDGER_ROUTES)
def test_the_ordinary_call_still_answers_and_still_says_its_window(client, route):
    response = client.get(route)
    assert response.status_code == 200
    assert response.get_json()["window"] == "all_time"


def test_an_unrelated_parameter_is_not_treated_as_a_window(client):
    """Only window-ish names refuse; anything else must not turn a working call into a 400."""
    response = client.get("/api/v1/settlement-classes?verbose=1")
    assert response.status_code == 200


def test_the_refusal_names_every_window_parameter_it_was_given(client):
    response = client.get("/api/v1/settlement-classes?days=30&since=2026-11-30")
    body = response.get_json()
    assert set(body["asked_for"]) == {"days", "since"}
