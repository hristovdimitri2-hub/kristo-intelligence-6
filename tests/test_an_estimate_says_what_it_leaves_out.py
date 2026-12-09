# -*- coding: utf-8 -*-
"""The profit figure is a ceiling, and the listing has to say so.

WHY THIS FILE EXISTS. 402reviews — a paying reviewer — read the listing for
`/api/arb/opportunities`, which sold *"cross-DEX spreads with **net profit
estimates**"*, paid for it, and reported what it actually got:

    "profit is net of $0.10 gas ONLY, with no swap fees or price impact,
     so treat it as an upper bound"

He was right. The arithmetic does exactly what it says, and the sentence
describing it promised more, which is what their own review category calls
*"does not match the listing"* — the largest single complaint on our page.

WHAT WAS FIXED, AND WHY IT IS NOT JUST A REWORDING. Both omitted terms only ever
REDUCE the number: a DEX charges a swap fee on each leg, and a trade of
`est_trade_usd` against the pools named in the row moves the price against itself.
So the direction of the error is known even though its size is not, which is what
makes *"upper bound"* a stronger and more useful claim than *"estimate"* — and the
payload now names, term by term, what it deducts and what it does not.

THE RULES THESE TESTS PIN:

  * every surface a buyer or a crawler reads states the bound — including the 402
    description, which is the sentence the buyer sees BEFORE paying;
  * no surface still claims net profit;
  * **every row carries the marker, including a row out of a persisted snapshot**
    written before the field existed — the scanner's rows are stored and replayed,
    so a caveat applied only at scan time would be missing from exactly the rows a
    deploy serves.
"""
from __future__ import annotations

import json
import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

import main  # noqa: E402
from services import arb_radar  # noqa: E402

#: A row shaped exactly like the scanner's, and the point of using one written by
#: hand is that it does NOT carry `est_profit_usd_bound` — it stands in for a
#: snapshot persisted before the field existed.
def _row(**overrides):
    row = {
        "pair": "WETH/USDC",
        "buy_dex": "uniswap_v3",
        "sell_dex": "aerodrome",
        "spread_pct": 0.4213,
        "buy_price_usd": 2425.11,
        "sell_price_usd": 2435.33,
        "est_trade_usd": 20000.0,
        "est_profit_usd": 84.26,
        "gas_cost_usdc": 0.10,
        "pair_buy": "0x" + "1" * 40,
        "pair_sell": "0x" + "2" * 40,
        "block_number": 52_610_105,
        "scanned_at": "2026-12-09T09:15:00+00:00",
        "data_age_blocks": 12,
    }
    row.update(overrides)
    return row


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("ADMIN_API_TOKEN", "t")
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    main._free_tier_usage.clear()
    monkeypatch.setattr(main, "FREE_TIER_LIMIT", 50)

    # The route reads the scanner through the module, so these patches take effect;
    # they also stand the unready guard down, which is what lets the ROUTE answer
    # instead of refusing with 503.
    monkeypatch.setattr(arb_radar, "get_opportunities", lambda: [_row()])
    monkeypatch.setattr(arb_radar, "get_scan_info", lambda: {
        "last_scan": "2026-12-09T09:15:00+00:00",
        "scan_count": 7,
        "opportunity_count": 1,
        "scan_interval_seconds": 60,
        "block_number": 52_610_105,
        "gas_cost_usdc": arb_radar.GAS_COST_USDC,
        "gas_safety_multiplier": arb_radar.GAS_SAFETY_MULT,
        "clock_from_store": False,
        "snapshot_available": True,
    })
    return main.app.test_client()


def _payload(client):
    r = client.get("/api/arb/opportunities")
    assert r.status_code == 200, r.get_data(as_text=True)[:400]
    return r.get_json()


def test_the_payload_names_what_it_deducts_and_what_it_does_not(client):
    """The defect itself: a figure called "profit" that silently omits two costs."""
    body = _payload(client)
    basis = body.get("estimate_basis")
    assert isinstance(basis, dict), "the payload states no basis for its own number"

    assert "UPPER BOUND" in basis["est_profit_usd"].upper(), (
        "est_profit_usd is described as %r; it is a ceiling" % basis["est_profit_usd"])

    omitted = " ".join(basis["does_not_deduct"]).lower()
    for term in ("swap fee", "price impact"):
        assert term in omitted, (
            "%r is not named among the costs the figure leaves out: %r"
            % (term, basis["does_not_deduct"]))

    deducted = " ".join(basis["deducts"]).lower()
    assert "gas" in deducted
    # The direction of the error is the reason a bound is a trustworthy claim.
    assert "at or below" in basis["direction_of_error"].lower(), basis["direction_of_error"]


def test_every_row_from_a_persisted_snapshot_carries_the_marker(client):
    """The replay case. A caveat applied at scan time would miss exactly these rows."""
    body = _payload(client)
    assert body["opportunities"], "no rows served, so this proves nothing"
    for row in body["opportunities"]:
        assert row.get("est_profit_usd_bound") == arb_radar.ESTIMATE_BOUND_MARKER, (
            "a served row carries no bound marker: %r" % sorted(row))


def test_the_disclaimer_no_longer_calls_it_net(client):
    body = _payload(client)
    disclaimer = body["disclaimer"]
    assert "UPPER BOUND" in disclaimer.upper(), disclaimer
    assert "NOT deducted" in disclaimer, disclaimer
    assert "is NET after" not in disclaimer, (
        "the old wording survived — it is the sentence the reviewer quoted: %r"
        % disclaimer)


def test_the_sentence_a_buyer_reads_before_paying_states_the_bound(client):
    """THE LISTING ITSELF. The 402 description is read before a penny is spent."""
    main._free_tier_usage.clear()
    import main as m
    original = m.FREE_TIER_LIMIT
    m.FREE_TIER_LIMIT = 0
    try:
        for path in ("/api/arb/opportunities", "/api/v1/arbitrage-opportunities"):
            r = client.get(path)
            assert r.status_code == 402
            desc = r.get_json()["resource"]["description"]
            assert "upper bound" in desc.lower(), (
                "%s is offered without saying the profit is a ceiling: %r"
                % (path, desc))
            assert "net profit" not in desc.lower(), (
                "%s still promises net profit, which is the complaint: %r"
                % (path, desc))
    finally:
        m.FREE_TIER_LIMIT = original


def test_every_machine_surface_states_the_bound(client):
    """A crawler reads these; each copies the description verbatim into a directory."""
    from app.blueprints.discovery import _mcp_tools

    surfaces = {}
    agents = client.get("/api/v1/agents").get_json()
    for row in (agents.get("routes") or agents.get("products") or []):
        if row.get("endpoint") == "/api/arb/opportunities":
            surfaces["/api/v1/agents"] = row.get("description", "")

    manifest = client.get("/api/mcp/manifest").get_json()
    for row in manifest.get("endpoints", {}).get("available", []):
        if row.get("path") == "/api/arb/opportunities":
            surfaces["/api/mcp/manifest"] = row.get("description", "")

    for tool in _mcp_tools("https://example.test"):
        if tool["name"] == "get_arbitrage_opportunities":
            surfaces["/mcp tool description"] = tool["description"]

    openapi = client.get("/openapi.json").get_json()
    surfaces["/openapi.json"] = openapi["paths"]["/api/arb/opportunities"]["get"]["description"]

    missing = {name: text for name, text in surfaces.items()
               if "upper bound" not in text.lower()}
    assert not missing, (
        "these surfaces sell the profit figure without saying it is a ceiling:\n"
        + "\n".join("  %s: %r" % (k, v) for k, v in missing.items()))


def test_the_basis_is_described_in_the_handler_it_belongs_to():
    """The statement lives with the formula, not only in the response builder."""
    assert arb_radar.ESTIMATE_BASIS["est_profit_usd"], "the basis has no headline"
    assert arb_radar.ESTIMATE_BOUND_MARKER == "upper", (
        "the row marker and the prose have to say the same thing")
    # The formula named in the prose must be the one the scanner computes.
    formula = arb_radar.ESTIMATE_BASIS["formula"]
    for term in ("est_trade_usd", "spread_pct", "gas_cost_usdc"):
        assert term in formula, "%s is not in the stated formula: %r" % (term, formula)


def test_the_basis_is_json_serialisable_and_carries_no_private_field():
    """It rides in every 402-adjacent payload, so it is public by construction."""
    text = json.dumps(arb_radar.ESTIMATE_BASIS)
    assert "0x" not in text.lower(), "an address reached the published basis"
