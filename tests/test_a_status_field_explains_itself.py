# -*- coding: utf-8 -*-
"""A timestamp whose meaning is not published is a number a buyer reads as the thing they wanted.

WHY THIS FILE EXISTS. `joey` at 402reviews called `/api/bot-status` and reported, in the public
record: *"last_heartbeat read 07:02 UTC, about five hours before the call."* It is the `stale` entry
in that record — **2 of 7 reviews** — and it is the top problem there.

**And it was never a fault. It was never a liveness signal.** `last_heartbeat` is written by
`_record_telegram_activity`, which runs when a Telegram UPDATE is handled — so it advances only while
somebody messages the bot, and otherwise sits at the process start. Two independent buyers read it as
"this service is five hours stale" because nothing in the payload said what it meant.

Three independent readings this week said the same thing about this class of defect: a number without
its window, a count without its value, a status without its definition. These tests pin the
explanation rather than the rename — callers depend on the field name, and what was missing was the
sentence beside it.
"""
from __future__ import annotations

import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

import main  # noqa: E402


@pytest.fixture()
def client():
    main.app.config["TESTING"] = True
    return main.app.test_client()


def _status():
    """Call the handler past the paywall, because `/api/bot-status` is a PAID route.

    **The first version of this file used `client.get("/api/bot-status").get_json()` and every
    assertion failed against a payload that was a 402 challenge** — the status handler is behind the
    paywall, so a plain GET never reaches it. Same shape as the route tests written earlier today,
    and the same fix: exercise the function, not the envelope.
    """
    with main.app.test_request_context("/api/bot-status"):
        response = main.api_bot_status()
    return response.get_json() if hasattr(response, "get_json") else response


def test_the_heartbeat_says_what_it_means():
    body = _status()
    assert "last_heartbeat_means" in body, (
        "the field that two buyers misread must carry its own definition")
    meaning = body["last_heartbeat_means"]
    assert "HANDLED" in meaning, "it must say what writes the value"
    assert "not a liveness signal" in meaning, "and must rule out the reading that misled them"


def test_a_real_liveness_value_travels_with_it():
    """A buyer looking for liveness must find something that actually is liveness."""
    body = _status()
    assert body.get("service_time"), "no service_time — the honest alternative is missing"
    assert body.get("uptime_started") is not None


def test_whether_the_bot_is_configured_is_stated():
    body = _status()
    assert "telegram_bot_configured" in body, (
        "a buyer cannot tell 'nobody has messaged us' from 'there is no bot' without this")
    assert isinstance(body["telegram_bot_configured"], bool)


def test_an_unconfigured_bot_says_so_rather_than_looking_broken(monkeypatch):
    """In this deployment there is no token, so the note must be present and must not alarm."""
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    body = _status()
    assert body["telegram_bot_configured"] is False
    note = body.get("last_heartbeat_note", "")
    assert "cannot advance" in note, "the note must explain why the value is old"
    assert "not a failure" in note, "and must not read as an alarm"
