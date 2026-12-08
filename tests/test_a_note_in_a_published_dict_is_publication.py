# -*- coding: utf-8 -*-
"""A note-to-self in a published dict is a publication.

WHY THIS FILE EXISTS. `_real_routes_payload()` returns `{**route, "price_usdc": …}` — **so every key
in a `REAL_X402_ROUTES` entry is published** on `/api/v1/agents`, in the discovery document, and in
the 402's `resource`. On 08.12.2026 the canary transaction for `/api/v1/endpoint-demand` was written
into the vitrine entry as a `"canary"` key, as a note for whoever edits it next, and it rode into
every public payload. `test_dashboard_v2.py` caught it by walking the live dashboard payload for
exactly this class of leak:

    AssertionError: ['0xc2f59d1892b8884e68201cb66c15e6ea46224f49394e6c104dfd75a77fcc7b39']

The transaction now lives in `ROUTE_CANARIES`, which nothing serves. These tests pin both halves:
the canaries are kept, and they are not published from the vitrine.
"""
from __future__ import annotations

import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

import main  # noqa: E402

#: The seven surfaces a buyer or a crawler reads. A canary appearing on any of them is the leak.
PUBLIC_SURFACES = (
    "/api/v1/agents",
    "/.well-known/x402",
    "/.well-known/x402.json",
    "/llms.txt",
    "/openapi.json",
    "/api/mcp/manifest",
    "/mcp.json",
)


@pytest.fixture()
def client():
    main.app.config["TESTING"] = True
    return main.app.test_client()


def test_the_canary_is_recorded_where_it_can_be_read_by_us():
    """The record survives the fix — this is the half that must not be thrown away with the leak."""
    assert "/api/v1/endpoint-demand" in main.ROUTE_CANARIES, (
        "the endpoint-demand canary must be recorded; it is what proves the route takes money")
    assert "0x" in main.ROUTE_CANARIES["/api/v1/endpoint-demand"]


def test_no_vitrine_entry_carries_a_field_that_is_not_a_product_fact():
    """THE RULE, not just the one instance. Anything in a vitrine entry is PUBLIC."""
    published = {"id", "name", "description", "category", "endpoint", "method", "price_usdc"}
    extras = {}
    for route in main.REAL_X402_ROUTES:
        extra = set(route) - published
        if extra:
            extras[route.get("endpoint")] = sorted(extra)
    assert not extras, (
        "these vitrine entries carry keys that are not product facts, and `_real_routes_payload()` "
        "publishes every key it is given: %s. Put internal notes in a comment or in a module-level "
        "map that nothing serves." % extras)


@pytest.mark.parametrize("surface", PUBLIC_SURFACES)
def test_no_canary_transaction_reaches_a_public_surface(client, surface):
    response = client.get(surface)
    assert response.status_code == 200, "%s answered %s" % (surface, response.status_code)
    body = response.get_data(as_text=True)
    for endpoint, note in main.ROUTE_CANARIES.items():
        transaction = note.split(" ", 1)[0]
        assert transaction not in body, (
            "%s published the canary transaction for %s — an internal note rode into a public "
            "payload" % (surface, endpoint))
