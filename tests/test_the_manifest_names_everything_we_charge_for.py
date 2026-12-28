# -*- coding: utf-8 -*-
"""The MCP manifest must name everything the paywall charges for — and be seen to refuse when it does not.

WHY THIS FILE EXISTS. `docs/OPEN_TASKS.md` asserted the manifest *"has named nine routes since 26.11"*.
Measured 28.12.2026: **the manifest named 12 of the 21 paths the paywall charges for.** The array
inside it is hand-written and the comment above it predicts the failure in its own words — *"a route
promoted into `REAL_X402_ROUTES` does not appear here by itself"* — which it then did twice, losing
`/mcp` (the whole MCP surface, and the product an MCP client is likeliest to buy) and
`/api/v1/endpoint-demand`.

*The finding came from an audit of our OWN outgoing claims, which is the right place to find it and the
wrong place to leave it.* **A catalogue that cannot count its own rows is the defect this project spent
December finding in other people's listings.**

THE GUARD IS TESTED AGAINST A POISONED COPY, deliberately. *A guard that has never been seen to refuse
is not a guard*: `check()` is a pure function here, so the negative control proves it reports a missing
route, an alias posing as a product and a price that is not the charged one — rather than trusting that
it would.
"""
import pytest

CHARGED = None  # filled by the fixture


def check(document, charged, prices, base_url=""):
    """Every way this manifest can lie about the catalogue, in one pure function.

    Returns a list of sentences. Empty means the document and the paywall agree.

    The alias rows are the same shape `/.well-known/x402` publishes (`url`, `canonical`,
    `price_usdc`), because **one builder for one list is the whole point** — so the path is read out
    of the URL here rather than the manifest inventing a second shape for the same fact.
    """
    problems = []
    endpoints = document.get("endpoints") or {}
    rows = endpoints.get("available") or []
    listed = {row.get("path"): row for row in rows}
    aliases = {}
    # The array sits inside `endpoints` beside `available`, and a reader that looks in only one of
    # the two places is how the earlier version of this check reported seven routes as unpublished
    # while it was printing them.
    for row in (endpoints.get("aliases") or document.get("aliases") or []):
        url = row.get("url") or ""
        alias = url[len(base_url):] if base_url and url.startswith(base_url) else url
        aliases[alias] = row

    for path in sorted(charged):
        if path in listed:
            continue
        if path in aliases:
            # An alias must name the route it fronts, and be priced from it.
            canonical = aliases[path].get("canonical")
            canonical = (canonical[len(base_url):]
                         if base_url and canonical and canonical.startswith(base_url)
                         else canonical)
            if canonical not in prices:
                problems.append("%s fronts %s, which is not a priced route"
                                % (path, canonical))
            elif aliases[path].get("price_usdc") != prices[canonical]:
                problems.append("%s advertises %s where %s costs %s"
                                % (path, aliases[path].get("price_usdc"), canonical,
                                   prices[canonical]))
            continue
        problems.append("%s is charged by the paywall and the manifest does not name it"
                        % path)

    for path, row in sorted(listed.items()):
        if not row.get("cost_usdc"):
            # A free endpoint is legitimately listed here — the manifest is also how an agent finds
            # the free documents — and it claims no price, which is the honest way to list one.
            continue
        if path not in charged:
            problems.append("%s is in the manifest's endpoint list with a price and is not "
                            "charged (cost_usdc=%r)" % (path, row.get("cost_usdc")))
        elif row.get("cost_usdc") != prices.get(path):
            problems.append("%s advertises %s and the paywall charges %s"
                            % (path, row.get("cost_usdc"), prices.get(path)))
    for path in sorted(aliases):
        if path in listed:
            problems.append("%s is published twice: as an endpoint and as an alias"
                            % path)
        if path not in charged:
            problems.append("%s is published as an alias and is not charged" % path)
    return problems


@pytest.fixture()
def manifest_and_app(monkeypatch):
    monkeypatch.setenv("ADMIN_API_TOKEN", "test-admin-token")
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    import main
    main._free_tier_usage.clear()
    client = main.app.test_client()
    response = client.get("/api/mcp/manifest")
    assert response.status_code == 200, response.status_code
    return response.get_json(), main


def test_the_manifest_names_every_charged_path(manifest_and_app):
    document, main = manifest_and_app
    base = (document.get("endpoints") or {}).get("base_url", "")
    problems = check(document, set(main.X402_PAID_ENDPOINTS), dict(main.X402_PRICE_MAP), base)
    assert problems == [], (
        "the manifest and the paywall disagree about the catalogue:\n  " +
        "\n  ".join(problems))


def test_the_manifest_is_not_a_second_price_list(manifest_and_app):
    """Every number in it is the number the paywall charges, or it is a claim we cannot honour."""
    document, main = manifest_and_app
    tiers = (document.get("payment") or {}).get("tiers") or []
    micro = next((t for t in tiers if t.get("id") == "micro_request"), None)
    assert micro, "the micro_request tier disappeared from the manifest"
    prices = sorted(set(main.X402_PRICE_MAP.values()))
    assert micro["price_usdc"] == min(prices), (
        "the manifest advertises a floor of %s and the cheapest route costs %s"
        % (micro["price_usdc"], min(prices)))
    assert micro["price_max_usdc"] == max(prices), (
        "the manifest advertises a ceiling of %s and the dearest route costs %s"
        % (micro["price_max_usdc"], max(prices)))


def test_the_guard_refuses_a_manifest_with_a_route_removed(manifest_and_app):
    """THE NEGATIVE CONTROL. A reader that cannot be seen to fail is a reader nobody should trust."""
    document, main = manifest_and_app
    charged = set(main.X402_PAID_ENDPOINTS)
    prices = dict(main.X402_PRICE_MAP)
    base = (document.get("endpoints") or {}).get("base_url", "")

    poisoned = {**document, "endpoints": {**(document.get("endpoints") or {})}}
    poisoned["endpoints"]["available"] = [
        row for row in poisoned["endpoints"]["available"]
        if row.get("path") != "/api/v1/verify-seller"
    ]
    problems = check(poisoned, charged, prices, base)
    assert any("verify-seller" in p and "does not name it" in p for p in problems), problems

    # ...and a price that is not the charged one is refused too.
    poisoned2 = {**document, "endpoints": {**(document.get("endpoints") or {})}}
    poisoned2["endpoints"]["available"] = [
        ({**row, "cost_usdc": 0.0001} if row.get("path") == "/api/v1/signal" else row)
        for row in poisoned2["endpoints"]["available"]
    ]
    assert any("/api/v1/signal advertises" in p for p in check(poisoned2, charged, prices, base))

    # ...and an alias published as a product is refused, which is the rule `/.well-known/x402`
    # already enforces: one product must not appear twice.
    poisoned3 = {**document, "endpoints": {**(document.get("endpoints") or {})}}
    alias = sorted(set(main.X402_PATH_ALIASES))[0]
    poisoned3["endpoints"]["available"] = poisoned3["endpoints"]["available"] + [
        {"path": alias, "method": "GET", "cost_usdc": prices[main.X402_PATH_ALIASES[alias]]}
    ]
    assert any("published twice" in p for p in check(poisoned3, charged, prices, base))

    # ...and an alias whose price is not its canonical route's is refused.
    endpoints_now = document.get("endpoints") or {}
    poisoned4 = {**document, "endpoints": {**endpoints_now,
                                          "aliases": [dict(row) for row in (endpoints_now.get("aliases") or [])]}}
    poisoned4["endpoints"]["aliases"][0]["price_usdc"] = 99.0
    assert any("advertises 99.0" in p for p in check(poisoned4, charged, prices, base))
