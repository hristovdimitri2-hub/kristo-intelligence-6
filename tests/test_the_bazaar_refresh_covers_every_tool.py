# -*- coding: utf-8 -*-
"""The Bazaar refresh must know every tool /mcp advertises, and call it correctly.

WHY THIS FILE EXISTS. `scripts/mcp_paid_refresh.py` holds its own `TOOLS` dict, and on
02.12.2026 that dict held SEVEN tools while /mcp advertised EIGHT. So `--all` refreshed
the same seven every time and **never created a Bazaar row for `get_demand_census`, the
dearest product we sell ($0.25)**. Nothing failed loudly: the script reported success on
seven, and the index showed exactly seven rows with the eighth simply absent.

Measured that day, from CDP's own discovery API:

    7 live MCP rows, one per tool, all last called 24-25.11
    get_demand_census  — NO ROW AT ALL

**A list in a script and a list in the server are two places for one fact, and only one
of them is checked by anything.** This compares them, and it compares the ARGUMENTS too:
a tool whose schema declares `additionalProperties: false` and no properties cannot be
called with any, and one that REQUIRES a property cannot be called without it.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.blueprints.discovery import _mcp_tools  # noqa: E402
from scripts import mcp_paid_refresh  # noqa: E402

BASE_URL = "https://kristo-intelligence-api.onrender.com"


def _advertised():
    return {tool["name"]: tool for tool in _mcp_tools(BASE_URL)}


def test_the_refresh_knows_every_tool_that_mcp_advertises():
    """The gap itself: seven refreshed, eight advertised."""
    advertised = set(_advertised())
    known = set(mcp_paid_refresh.TOOLS)

    missing = advertised - known
    assert not missing, (
        "%s advertised by /mcp but unknown to the Bazaar refresh, so `--all` can never "
        "create a row for them: %s" % (sorted(missing), sorted(missing)))
    assert known <= advertised, (
        "the refresh pays for tools /mcp does not serve: %s"
        % sorted(known - advertised))


def test_every_refresh_call_matches_the_tools_own_input_schema():
    """A wrong argument is a call the server refuses, and the money is not spent —
    but the row is never written either, and the failure looks like a payment problem.
    """
    advertised = _advertised()
    problems = []
    for name, arguments in mcp_paid_refresh.TOOLS.items():
        schema = advertised[name].get("inputSchema") or {}
        properties = set(schema.get("properties") or {})
        required = set(schema.get("required") or [])
        extra = set(arguments) - properties
        absent = required - set(arguments)
        if extra:
            problems.append("%s: passes %s, which the schema does not define"
                            % (name, sorted(extra)))
        if absent:
            problems.append("%s: omits required %s" % (name, sorted(absent)))
    assert not problems, "; ".join(problems)


def test_the_dearest_tool_is_in_the_refresh():
    """Named separately, because its absence was the whole defect and a set comparison
    would only say "one tool is missing" without saying which one matters."""
    assert "get_demand_census" in mcp_paid_refresh.TOOLS, (
        "the $0.25 route has no Bazaar row and this is the tool that would create one")
    assert mcp_paid_refresh.TOOLS["get_demand_census"] == {}, (
        "its schema is {\"type\": \"object\", \"properties\": {}} — it takes nothing")
