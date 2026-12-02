# -*- coding: utf-8 -*-
"""A 200 is not a sale on a route that answers 200 for free.

WHY THIS FILE EXISTS. The dashboard's funnel panel read `/mcp 1680 -> 663 (39.5%)` — the
largest and most flattering figure on the page, and the only one that suggested this service
was working — against 203 settlements in the whole service. The `paid` column is
`SUM(CASE WHEN status_code = 200 ...)` over `request_log`, and that rule is sound only for a
route that answers 402 to an unpaid request.

`/mcp` is not one and must not be: x402 v2 requires the MCP transport to answer an unpaid
tool call with a tool RESULT carrying `isError: true`, not an HTTP 402. Measured against the
live service on 02.12.2026:

    POST /mcp  initialize   (unpaid) -> HTTP 200,  474 bytes
    POST /mcp  tools/call   (unpaid) -> HTTP 200, 6231 bytes, body carries
                                        {"error": "payment_required", "accepts": [...]}

So every unpaid MCP call was counted as a sale, and that was the entire 89,280.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest  # noqa: E402


def _store(tmp_path):
    """The store as production builds it.

    Deliberately `DashboardStore`, not a bare `HistoryStore`: the funnel is
    computed by `HistoryStore._requests_summary_compute`, but the object the
    service actually holds — and the method the dashboard actually calls — is
    the one below. Constructing the inner store by hand would test a wiring
    production does not use.
    """
    from integrations.dashboard_store import DashboardStore
    return DashboardStore(tmp_path / "dashboard.db")


def test_an_unpaid_mcp_call_is_not_counted_as_paid(tmp_path):
    """The exact shape that produced 89,280: a 200 with no payment behind it."""
    store = _store(tmp_path)
    # 50 unpaid tool calls, which the transport answers 200 by specification.
    for _ in range(50):
        store.record_request("POST", "/mcp", "api", 200)
    # And 50 unpaid HTTP requests, which the paywall answers 402.
    for _ in range(50):
        store.record_request("GET", "/api/stats", "api", 402)

    summary = store.requests_summary()
    funnel = summary["funnel"]

    assert funnel["/mcp"]["paid_total"] is None, (
        "a route that answers 200 to an unpaid call cannot have its sales counted from "
        "status codes; reporting a number here is how 89,280 was produced")
    assert "paid_unmeasurable" in funnel["/mcp"], (
        "an unmeasurable count must carry its reason, or a reader sees a dash and cannot "
        "tell it from a route with no traffic")

    # The HTTP route keeps the rule, because an unpaid request there is a 402.
    assert funnel["/api/stats"]["paid_total"] == 0
    assert funnel["/api/stats"]["challenges_total"] >= 50


def test_the_reason_names_the_mechanism(tmp_path):
    """The note has to say why, not just that the number is missing."""
    store = _store(tmp_path)
    store.record_request("POST", "/mcp", "api", 200)
    note = store.requests_summary()["funnel"]["/mcp"]["paid_unmeasurable"]
    assert "200" in note and "unpaid" in note, (
        "the reason must state that the route answers 200 to an unpaid call, which is the "
        "fact that makes the status-code rule invalid here")


def test_every_other_route_still_reports_a_paid_count(tmp_path):
    """The fix must be narrow: only the route whose 200 is ambiguous loses its count."""
    store = _store(tmp_path)
    store.record_request("GET", "/api/stats", "api", 200)
    store.record_request("GET", "/api/v1/signal", "api", 200)
    funnel = store.requests_summary()["funnel"]
    for route in ("/api/stats", "/api/v1/signal"):
        assert funnel[route]["paid_total"] == 1, (
            "%s answers 402 when unpaid, so a 200 there IS a sale and the rule holds"
            % route)
