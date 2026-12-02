# -*- coding: utf-8 -*-
"""The discovery document must state EXACTLY what the live 402 states.

WHY THIS FILE EXISTS. `/.well-known/x402` carries `endpoints[].accepts[]` and its own
comment says it is built "with the amount in token atomic units **exactly as the 402
challenge states it**". Measured 02.12.2026: **all eight routes were missing `extra`** —
the EIP-712 token domain — while the live 402 carried it.

That omission is expensive and silent. `extra.name` and `extra.version` are part of the
signed EIP-712 domain, so a client that builds its payment from the discovery document —
the document's entire purpose — signs against the wrong domain and fails **before it
pays**. Nothing records it: no credential arrives, so there is no `payment_guards` row and
no refusal to count. It reads as *"an agent arrived and did not pay"*, which is how a
defect in one JSON file becomes evidence of absent demand.

**No test compared the two surfaces, and none could**, because the document was written to
look like the challenge rather than built from it. This compares them field by field, and
it fails on a difference rather than on a comment.
"""
from __future__ import annotations

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main  # noqa: E402

DOCUMENT = "/.well-known/x402"
#: The fields the two surfaces must agree on. Every one is read by a client.
SHARED = ("scheme", "network", "amount", "payTo", "asset", "maxTimeoutSeconds", "extra")


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.setenv("ADMIN_API_TOKEN", "t")
    monkeypatch.setattr(main, "FREE_TIER_LIMIT", 0)
    main._free_tier_usage.clear()
    return main.app.test_client()


def _document_endpoints(client):
    doc = client.get(DOCUMENT).get_json()
    endpoints = doc.get("endpoints") or []
    assert endpoints, "the discovery document carries no endpoints[] to compare"
    # `https://host/api/stats` -> `/api/stats`, leading slash kept: the keys must be
    # comparable with `X402_PAID_ENDPOINTS` and with a test-client GET.
    return {"/" + e["url"].split("://", 1)[1].split("/", 1)[1]: e
            for e in endpoints}


def test_the_document_covers_every_canonical_paid_route(client):
    """A canonical route missing here is a route a crawler cannot discover at all.

    CANONICAL, not `X402_PAID_ENDPOINTS`, and the difference is the assertion in
    the next test: five of those are buyer-worded ALIASES of routes already listed,
    and `/mcp` is an MCP transport whose paid half is not an HTTP resource. Listing
    an alias would count one product twice — the same defect as the arbitrage
    payload returning eight trades as twenty rows, and the same reason Chet's rule
    is "one product, one card".
    """
    documented = set(_document_endpoints(client))
    # `/mcp` is in the price map because its GET half answers a real 402, and it is
    # excluded here on purpose: the next test asserts it is not a document entry.
    canonical = set(main.X402_PRICE_MAP) - {"/mcp"}
    assert canonical, "the price map is the canonical route list; it is empty"
    missing = canonical - documented
    assert not missing, (
        "%s are canonical paid routes and are absent from %s, so no client can find "
        "them there" % (sorted(missing), DOCUMENT))


def test_the_document_lists_no_alias_and_not_the_mcp_transport(client):
    """The other half of the rule above, stated so it cannot drift into listing them."""
    documented = set(_document_endpoints(client))
    aliases = set(main.X402_PATH_ALIASES) & documented
    assert not aliases, (
        "%s are aliases of routes the document already lists; one product must not "
        "appear twice" % sorted(aliases))
    assert "/mcp" not in documented, (
        "the MCP transport is not an HTTP resource: its paid half is a GET for "
        "metadata and its product is the transport, so the x402scan fan-out is the "
        "wrong place for it")


def test_every_documented_accepts_matches_the_live_402(client):
    """THE DEFECT, and it fails on any difference rather than on a comment."""
    documented = _document_endpoints(client)
    problems = []
    for path, endpoint in sorted(documented.items()):
        documented_accepts = (endpoint.get("accepts") or [{}])[0]

        response = client.get(path)
        assert response.status_code == 402, (
            "%s answers %s unpaid; the document describes it as payable"
            % (path, response.status_code))
        live_accepts = (response.get_json().get("accepts") or [{}])[0]

        for field in SHARED:
            if field not in live_accepts:
                continue
            if field not in documented_accepts:
                problems.append("%s: document omits %r (= %r live)"
                                % (path, field, live_accepts[field]))
            elif documented_accepts[field] != live_accepts[field]:
                problems.append("%s: %s doc=%r live=%r"
                                % (path, field, documented_accepts[field],
                                   live_accepts[field]))
        unknown = set(documented_accepts) - set(live_accepts)
        if unknown:
            problems.append("%s: document invents %s" % (path, sorted(unknown)))
    assert not problems, (
        "the discovery document and the live 402 disagree, and a client building a "
        "payment from the document gets the live one's answer wrong:\n  "
        + "\n  ".join(problems))


def test_the_document_carries_the_eip712_domain(client):
    """Named separately because it is the field whose absence was invisible."""
    for path, endpoint in sorted(_document_endpoints(client).items()):
        accepts = (endpoint.get("accepts") or [{}])[0]
        assert accepts.get("extra") == main.X402_TOKEN_DOMAIN_EXTRA, (
            "%s: `extra` is the EIP-712 domain the signature commits to, and it must "
            "be the same object the live 402 serves: got %r"
            % (path, accepts.get("extra")))


def test_the_domain_is_defined_in_one_place(client):
    """The reason it drifted: it was a literal in two files and only one had it."""
    assert hasattr(main, "X402_TOKEN_DOMAIN_EXTRA"), (
        "the domain must live in one constant both surfaces read")
    response = client.get("/api/stats")
    live = (response.get_json().get("accepts") or [{}])[0]
    assert live.get("extra") == main.X402_TOKEN_DOMAIN_EXTRA
