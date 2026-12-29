"""THE PHANTOM-PRICE SWEEP — the regression guard for the whole family.

Every price a machine or a human can read must equal X402_PRICE_MAP. This test
exists because the same phantom ($0.05 / $0.10 / "1 free call") has been found
and fixed FOUR separate times in FOUR different places — the storefront, the
API docs, the marketing kit and the landing page — and fixing it by hand each
time is how it kept coming back. Now it is checked mechanically:

  * every publicly SERVED text (landing, llms.txt, openapi, both discovery docs,
    quickstart, dashboard) is fetched through the real app;
  * every money-like number in them must be a price from X402_PRICE_MAP;
  * the six paid routes must each appear with their EXACT price;
  * the live 402 challenge of each route must carry the same atomic amount;
  * a banned list (the old flat prices, the free-tier promise) must not appear;
  * the Telegram VIP button must quote config.KRISTO_VIP_ANALYSIS_PRICE.

Deliberately NOT checked: historical notes that quote the old numbers while
explaining the bug (audit documents, commit messages, code comments). The guard
is about what we SERVE, not about what we remember.
"""
from __future__ import annotations

import json
import os
import re

import pytest


@pytest.fixture()
def client(monkeypatch, tmp_path):
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    # Production semantics: NO free tier. A public text promising a free call is
    # a phantom claim, and this fixture is what makes that checkable.
    monkeypatch.setenv("KRISTO_FREE_TIER_LIMIT", "0")
    import main
    from integrations.dashboard_store import DashboardStore

    # FREE_TIER_LIMIT is evaluated at IMPORT time, so setting the env var is not
    # enough when another test already imported main: patch the value itself, or
    # this test would judge the served texts against a different world than
    # production (which runs with 0).
    monkeypatch.setattr(main, "FREE_TIER_LIMIT", 0,
                        raising=False)
    monkeypatch.setattr(main, "dashboard_db",
                        DashboardStore(tmp_path / "dashboard_state.db"))
    return main.app.test_client(), main


SERVED_TEXTS = [
    "/",
    "/llms.txt",
    "/openapi.json",
    "/.well-known/x402",
    "/.well-known/x402.json",
    "/api/v1/quickstart",
    "/api/dashboard/data",
]

#: Prices that used to live on our public surfaces and must never come back.
#:
#: NOT a general ban on these numbers -- `$0.10` was removed from this list on
#: 07.11 when verify-seller was repriced TO $0.10, and the three numeric
#: patterns below were removed on 16.11 when the audit-driven revision made
#: $0.05 verify-seller's price and $0.01 signal's and whaleflow's. The old
#: entries meant "the flat price we used to advertise", a claim about EVERY
#: route; once a number becomes one route's real price, the pattern bans our own
#: published number and fails the suite while the surfaces are correct.
#:
#: The stronger guard is `test_no_served_text_quotes_a_price_outside_the_price_map`
#: below: it derives the allowed set from X402_PRICE_MAP, so a number is judged
#: by whether it is a real route price rather than by appearing on a hand-kept
#: list. What remains here is historical WORDING the derived check cannot see:
#: free-tier promises, which production does not honour.
BANNED = [
    (r"1 free call", "the free-tier promise (production gives none)"),
    (r"first call is free", "the free-tier promise (production gives none)"),
    (r"free call per client", "the free-tier promise (production gives none)"),
]


def test_the_ban_list_never_bans_a_real_route_price():
    """The meta-guard, added after the 07.11 near-miss.

    A hand-kept ban list drifts out of date the moment a price changes: this one
    still banned `$0.10` after $0.10 became verify-seller's real price, so the
    suite failed a correct build. Banning a number we legitimately publish is
    not a safety net, it is a trap. Any pattern that matches a live route price
    has to be reconsidered, not kept.
    """
    import re as _re

    from main import X402_PRICE_MAP

    live = ["$%.3f" % float(p) for p in X402_PRICE_MAP.values()]
    live += ["%.3f USDC" % float(p) for p in X402_PRICE_MAP.values()]
    collisions = [(pattern, label, text)
                  for pattern, label in BANNED
                  for text in live
                  if _re.search(pattern, text)]
    assert not collisions, (
        "the ban list forbids a price we actually serve:\n"
        + "\n".join("  %s (%s) matches %r" % c for c in collisions))


def _fetched(client):
    out = {}
    for path in SERVED_TEXTS:
        response = client.get(path)
        assert response.status_code == 200, "%s -> %s" % (path,
                                                          response.status_code)
        out[path] = response.get_data(as_text=True)
    return out


def test_no_served_text_quotes_a_price_outside_the_price_map(client):
    """Every money-like number on a public surface must be a real route price."""
    _test_client, main = client
    allowed = {round(float(p), 6) for p in main.X402_PRICE_MAP.values()}
    allowed |= {round(float(p), 6) for p in
                (r["price_usdc"] for r in main.REAL_X402_ROUTES)}
    offenders = []
    for path, body in _fetched(_test_client).items():
        for match in re.finditer(r"\$\s?(0\.\d{2,6})|(0\.\d{2,6})\s*USDC",
                                 body):
            value = float(match.group(1) or match.group(2))
            if round(value, 6) not in allowed:
                snippet = body[max(0, match.start() - 70):match.end() + 40]
                offenders.append((path, value, snippet.replace("\n", " ")[:130]))
    assert not offenders, (
        "a served text quotes a price that is not in X402_PRICE_MAP:\n"
        + "\n".join("  %s: $%s in …%s…" % o for o in offenders))


def test_no_served_text_revives_a_banned_phantom_string(client):
    """The exact old strings, banned outright."""
    _test_client, _main = client
    offenders = []
    for path, body in _fetched(_test_client).items():
        for pattern, label in BANNED:
            for match in re.finditer(pattern, body, re.I):
                snippet = body[max(0, match.start() - 60):match.end() + 60]
                offenders.append((path, label, snippet.replace("\n", " ")[:120]))
    assert not offenders, "banned phantom text is being served:\n" + "\n".join(
        "  %s: %s in …%s…" % o for o in offenders)


def test_every_paid_route_appears_with_its_exact_price(client):
    """Every route, each with its own price — in the docs that list prices."""
    _test_client, main = client
    expected = {r["endpoint"]: round(float(r["price_usdc"]), 6)
                for r in main.REAL_X402_ROUTES}
    # TEN, NOT NINE, SINCE 18.12.2026. `/api/v1/verify-seller/cached` joined the vitrine at
    # $0.005 -- the cheap tier, promoted with its canary still to run, the same precedent
    # `/api/v1/endpoint-demand` set on 07.12. **The literal is what makes an accidental addition
    # visible, so it moves deliberately and names the route that moved it.**
        # ELEVEN, NOT TEN, SINCE 19.12.2026. /api/v1/since joined the vitrine at $0.005 -- the only
    # product here whose value comes from the caller having called before. It was built on a
    # MEASURED baseline rather than a hope: 20 external payers, 6 of whom make a genuine return
    # (30%), and one of those is a weekly subscriber that bought /api/v1/signal eleven times
    # over 90.4 days. **The literal makes an accidental addition visible, so it moves
    # deliberately and names the route that moved it.**
        # TWELVE, NOT ELEVEN, SINCE 19.12.2026. `/api/v1/receiver-check` joined the vitrine at
    # $25.00 -- **the first product here priced per REPORT rather than per call**, and the
    # first whose subject is the BUYER'S OWN address rather than the market or a seller.
        # THIRTEEN, NOT TWELVE, SINCE 20.12.2026. `/api/v1/census-delta` joined the vitrine at
    # $25.00 -- **the only product here that is a SERIES rather than a snapshot**, and the only
    # one whose answer is a comparison of two archived readings. *It shares the report band with
    # the receiver check because it is the same kind of product, not because it met the same
    # price; see test_demand_census.py's band assertion.*
    assert len(expected) == 13, "the live set is thirteen routes: %s" % sorted(expected)

    served = _fetched(_test_client)
    llms = served["/llms.txt"]
    for endpoint, price in expected.items():
        assert endpoint in llms, "llms.txt does not list %s" % endpoint
        line = [line for line in llms.splitlines() if endpoint in line][0]
        assert "$%.3f" % price in line, \
            "llms.txt lists %s without its price: %s" % (endpoint, line)

    discovery = json.loads(served["/.well-known/x402.json"])
    by_endpoint = {a["endpoint"]: round(float(a["price_usdc"]), 6)
                   for a in discovery.get("agents", [])}
    assert by_endpoint == expected

    landing = served["/"]
    for endpoint, price in expected.items():
        assert endpoint in landing, "landing page omits %s" % endpoint
    for price in sorted(set(expected.values())):
        assert "$%.3f" % price in landing, \
            "landing page never shows the real price $%.3f" % price

    spec = json.loads(served["/openapi.json"])
    for endpoint, price in expected.items():
        op = ((spec.get("paths") or {}).get(endpoint) or {}).get("get") or {}
        info = op.get("x-payment-info") or {}
        assert ((info.get("price") or {}).get("amount") == "%.3f" % price), \
            "%s: openapi price differs" % endpoint
        assert info.get("protocols") == [{"x402": {}}], \
            "%s: x402scan needs protocols == [{'x402': {}}]" % endpoint


# ── The OTHER half of the sweep: JSON price FIELDS, not prose ───────────────
#
# Everything above reads money-LIKE text ("$0.05", "0.05 USDC"). That regex
# cannot see `"price_per_call_usdc": 0.005` — a bare JSON number with no $ and no
# unit — and that blind spot is exactly how a flat price survived on four
# machine-readable surfaces while this sweep reported green. F-19: /mcp.json,
# /openapi.json, /agents.json and /.well-known/ai-plugin.json all quoted the
# DEAREST route's price for six routes at two prices, and one tier carried two
# different numbers inside a single object.

JSON_PRICE_SURFACES = [
    "/api/mcp/manifest",
    "/mcp.json",
    "/openapi.json",
    "/agents.json",
    "/.well-known/ai-plugin.json",
]


def _prices_in(node, key):
    """Every value stored under `key`, at any depth."""
    found = []
    if isinstance(node, dict):
        for k, value in node.items():
            if k == key:
                found.append(value)
            found.extend(_prices_in(value, key))
    elif isinstance(node, list):
        for item in node:
            found.extend(_prices_in(item, key))
    return found


def _endpoint_costs(node):
    """(endpoint, advertised cost) pairs, however the surface declares them."""
    pairs = []

    def walk(n):
        if isinstance(n, dict):
            cost = n.get("cost_usdc")
            endpoint = n.get("endpoint") or n.get("path")
            if cost is not None and endpoint:
                pairs.append((str(endpoint), float(cost)))
            for value in n.values():
                walk(value)
        elif isinstance(n, list):
            for item in n:
                walk(item)

    walk(node)
    return pairs


def test_every_json_price_field_matches_the_paywall(client):
    """F-19, the machine-readable half — cross-checked, not string-matched.

    The question is not "does the number appear" but "does it equal what the
    paywall charges", compared against X402_PRICE_MAP: the dict _x402_paywall
    itself reads to build the 402. A surface that stops declaring per-route
    prices would make this test go quiet, so the count is asserted too.
    """
    test_client, main = client
    checked = 0

    for path in JSON_PRICE_SURFACES:
        response = test_client.get(path)
        assert response.status_code == 200, (path, response.status_code)
        payload = response.get_json()
        assert payload, "%s served nothing parseable" % path

        for endpoint, advertised in _endpoint_costs(payload):
            route = endpoint
            for prefix in ("https://", "http://"):
                if route.startswith(prefix):
                    route = "/" + route.split("/", 3)[3]
                    break
            route = route.split("?")[0].rstrip("/") or "/"
            expected = main.X402_PRICE_MAP.get(route)
            if expected is None:
                assert advertised == 0.0, (
                    "%s advertises %s for %s, which is neither a priced route "
                    "nor free" % (path, advertised, route))
                continue
            assert advertised == round(float(expected), 6), (
                "%s advertises %s for %s but the paywall charges %s"
                % (path, advertised, route, expected))
            checked += 1

    assert checked >= 18, (
        "only %d endpoint prices were cross-checked — a surface stopped "
        "declaring per-route prices and this guard went quiet" % checked)


def test_a_single_price_field_never_overstates_the_routes(client):
    """One flat number cannot be true for six routes at two prices.

    Every surface quoting one headline for all routes must quote the CHEAPEST,
    because the two ways of being wrong are not symmetrical: understating earns
    an honest 401 with the buyer's money untouched, while overstating leaves them
    having sent too much — which is NOT refunded.
    """
    test_client, main = client
    # The advertised range is the VITRINE's range, not the whole price map's.
    # Every surface that quotes one computes it from REAL_X402_ROUTES (see
    # `_cheapest_route_price` / `_dearest_route_price` in the discovery
    # blueprint), and the price map also carries routes that are charged but not
    # catalogued yet — the demand census at $0.25 is one as of 24.11.2026. A
    # range taken from the map would advertise a price for a route the page
    # never lists.
    floor = min(float(r["price_usdc"]) for r in main.REAL_X402_ROUTES)
    ceiling = max(float(r["price_usdc"]) for r in main.REAL_X402_ROUTES)
    assert floor < ceiling, "this test only means something while prices differ"

    seen = 0
    for path in JSON_PRICE_SURFACES:
        payload = test_client.get(path).get_json()

        for value in _prices_in(payload, "price_per_call_usdc"):
            if value is None:
                continue
            assert round(float(value), 6) == round(floor, 6), (
                "%s quotes price_per_call_usdc=%s for all routes; it must be "
                "the cheapest (%s), never the dearest (%s)"
                % (path, value, floor, ceiling))
            seen += 1

        for key, expected in (("price_min_usdc", floor),
                              ("price_max_usdc", ceiling),
                              ("amount_max", ceiling)):
            for value in _prices_in(payload, key):
                if value is None:
                    continue
                assert round(float(value), 6) == round(expected, 6), (
                    "%s declares %s=%s but the real bound is %s"
                    % (path, key, value, expected))

    assert seen >= 4, (
        "only %d single-price headlines were found — a surface stopped "
        "declaring one and this guard went quiet" % seen)


def test_the_micro_tier_does_not_contradict_itself(client):
    """The tier that carried two different numbers inside ONE object.

    `price_usdc: MICRO_FEE_USDC` (0.005, the dearest route) sat beside a
    description reading "from KRISTO_SIGNAL_PRICE" (0.003). An agent reading the
    machine field budgeted for the wrong one, and the field was the dearer.
    """
    test_client, main = client
    payload = test_client.get("/api/mcp/manifest").get_json()
    micro = next(t for t in payload["payment"]["tiers"]
                 if t["id"] == "micro_request")

    # Same source as the surfaces themselves: the catalogue's range. See the
    # note in test_a_single_price_field_never_overstates_the_routes.
    floor = min(float(r["price_usdc"]) for r in main.REAL_X402_ROUTES)
    ceiling = max(float(r["price_usdc"]) for r in main.REAL_X402_ROUTES)
    assert micro["price_usdc"] == floor
    assert micro["price_max_usdc"] == ceiling
    # The prose must agree with the fields in the same object.
    assert str(floor) in micro["description"]
    assert str(ceiling) in micro["description"]


def test_the_live_402_challenge_matches_the_price_map(client):
    """The challenge IS the price a paying agent sees — atomic units included."""
    _test_client, main = client
    for route in main.REAL_X402_ROUTES:
        endpoint = route["endpoint"]
        price = round(float(main.X402_PRICE_MAP[endpoint]), 6)
        response = _test_client.get(endpoint)
        assert response.status_code == 402, endpoint
        accepts = response.get_json()["accepts"]
        # `accepts[0]` IS STILL THE ONLY ENTRY THAT DECIDES WHAT A BASE BUYER
        # SEES, and it is what this test has always checked. The second rail
        # (Arc, added 29.12.2026) may ride along behind it; what must never
        # happen is a second entry that quotes a DIFFERENT price or pays a
        # DIFFERENT address, so every extra entry is checked to agree on both.
        assert accepts, endpoint
        assert accepts[0]["network"] == "eip155:8453", endpoint
        assert int(accepts[0]["amount"]) == round(price * 1_000_000), \
            "%s: the 402 asks %s but the map says %s" % (
                endpoint, accepts[0]["amount"], price)
        assert accepts[0]["payTo"].lower() == main.X402_RECEIVER_ADDRESS.lower()
        for extra in accepts[1:]:
            assert int(extra["amount"]) == int(accepts[0]["amount"]), (
                "%s: the %s rail quotes %s while Base quotes %s — one route, "
                "two prices is a defect however it is spelled"
                % (endpoint, extra.get("network"), extra["amount"],
                   accepts[0]["amount"]))
            assert extra["payTo"].lower() == accepts[0]["payTo"].lower(), endpoint
            assert extra["network"] != accepts[0]["network"], endpoint


def test_the_volume_discount_never_undercuts_a_report(client):
    """A fixed one-cent discount must not price a $25 report.

    Written 21.12.2026, because it was LIVE until the commit beside it:
    `/api/v1/receiver-check` at $25.00 was absent from the tuple
    `_get_dynamic_price` enumerates, so the 11th paid call from one address was
    quoted **$0.01** for a $25 report -- a 99.96% cut, on the dearest product we
    sell. *Measured, not suspected:* with a spent volume counter the function
    returned 0.01 for that route against 0.25 for the census.

    The fix was to stop enumerating names and test the PRICE, so the next dear
    route cannot be discounted by accident. **This asserts the rule rather than
    the five names**, and the `assert dear` below is the half that keeps it from
    going quietly vacuous -- a rule with nothing priced above the threshold is a
    rule no longer being tested.
    """
    _test_client, main = client
    ip = "198.51.100.7"
    with main._lock:
        main._paid_calls_usage[ip] = main.X402_VOLUME_THRESHOLD + 1
    try:
        dear = {endpoint: float(price)
                for endpoint, price in main.X402_PRICE_MAP.items()
                if float(price) > main.X402_FEE_USDC_DISCOUNT}
        assert dear, (
            "no route is priced above the %s discount, so this test asserts "
            "nothing" % main.X402_FEE_USDC_DISCOUNT)
        for endpoint, base in dear.items():
            charged = main._get_dynamic_price(ip, endpoint)
            assert charged == round(base, 6), (
                "%s is priced at $%s, but a caller past the %s-call volume "
                "threshold is quoted $%s" % (
                    endpoint, base, main.X402_VOLUME_THRESHOLD, charged))
    finally:
        with main._lock:
            main._paid_calls_usage.pop(ip, None)

    # The route the tuple forgot, and the route whose arrival proved the tuple
    # could not be trusted. Both are $25 and neither may ever be discounted.
    for endpoint in ("/api/v1/receiver-check", "/api/v1/census-delta"):
        assert float(main.X402_PRICE_MAP[endpoint]) == 25.0


def test_the_telegram_vip_button_quotes_the_config_price(client):
    """The bot's own product price comes from config, not from a literal."""
    _test_client, main = client
    from config import KRISTO_VIP_ANALYSIS_PRICE
    from services import telegram_sales

    assert telegram_sales.VIP_PRICE_USDC == KRISTO_VIP_ANALYSIS_PRICE
    keyboard = telegram_sales._build_vip_inline_keyboard()
    labels = [b["text"] for row in keyboard["inline_keyboard"] for b in row]
    amounts = [float(m) for label in labels
               for m in re.findall(r"0\.\d{2}", label)]
    for amount in amounts:
        assert amount == round(KRISTO_VIP_ANALYSIS_PRICE, 2), \
            "a VIP button quotes %s while config says %s" % (
                amount, KRISTO_VIP_ANALYSIS_PRICE)
    payment = telegram_sales.generate_payment_link()
    assert round(float(payment["amount_usdc"]), 6) == \
        round(KRISTO_VIP_ANALYSIS_PRICE, 6)


# ── The files we hand to REGISTRIES: same guard, no second price source ─────

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUBLISHER_KEY = "io.modelcontextprotocol.registry/publisher-provided"
LIVE_BASE = "https://kristo-intelligence-api.onrender.com"


def test_the_registry_server_json_is_generated_from_the_price_map(client):
    """`server.json` goes to the OFFICIAL MCP Registry, where it replaces an entry
    (published 05.08) that still advertises the legacy product: a Vercel endpoint
    answering 405 to `initialize`, 15 tools and $0.10/call. That drift happened
    because the numbers were typed by hand — so this test pins every one of them
    to X402_PRICE_MAP, and pins the schema's own limits too (a 320-character
    description looks fine and would be REJECTED: `description` maxLength is 100).
    """
    _test_client, main = client
    with open(REPO_ROOT + "/server.json", encoding="utf-8") as handle:
        raw = handle.read()
    doc = json.loads(raw)

    # the schema's required fields, in the authenticated GitHub namespace
    assert doc["name"] == "io.github.hristovdimitri2-hub/kristo-intelligence"
    assert re.fullmatch(r"\d+\.\d+\.\d+", doc["version"]), "semver, never a range"
    assert 1 <= len(doc["description"]) <= 100
    assert 1 <= len(doc["title"]) <= 100
    assert len(doc["name"]) <= 200

    # the remote must point at OUR live MCP endpoint
    remotes = {r["type"]: r["url"] for r in doc["remotes"]}
    assert remotes["streamable-http"] == LIVE_BASE + "/mcp"
    assert remotes["sse"] == LIVE_BASE + "/mcp/sse"
    assert "vercel" not in raw.lower(), "the dead legacy endpoint must not return"

    # EVERY price comes from the map. The tools carry endpoint and price_usd, which
    # is where these numbers are read now: the block used to repeat them a second
    # time in a `paid_endpoints` list, and that repetition is what took the extension
    # past the registry's 4KB limit and silently blocked publishing (test_server_json_
    # registry_limits.py). The comparison is per advertised row rather than
    # against the whole map, because the registry cannot carry an eighth tool:
    # the extension has ~330 bytes of room left and a tool row does not fit, so
    # a route can be priced and paywalled without appearing here (the demand
    # census, 24.11.2026). What must still hold, and is what this test has
    # always been about, is that no row advertises a price the 402 refuses —
    # plus, immediately below, that the rows are exactly the tools /mcp serves,
    # which is where a dropped row is caught.
    meta = doc["_meta"][PUBLISHER_KEY]
    published = {row["endpoint"]: round(float(row["price_usd"]), 6)
                 for row in meta["tools"]}
    unknown = sorted(set(published) - set(main.X402_PRICE_MAP))
    assert not unknown, (
        "server.json advertises routes the paywall has no price for: %s" % unknown)
    expected = {endpoint: round(float(main.X402_PRICE_MAP[endpoint]), 6)
                for endpoint in published}
    assert published == expected, "server.json prices drifted from X402_PRICE_MAP"
    assert meta["pricing"]["min_usd"] == min(expected.values())
    assert meta["pricing"]["max_usd"] == max(expected.values())

    # the tools it advertises are the tools we SERVE, at their route's price
    from app.blueprints.discovery import _mcp_tools
    served = {tool["name"]: "/" + (tool["x402"]["endpoint"]
                                   .split(LIVE_BASE, 1)[-1].lstrip("/"))
              for tool in _mcp_tools(LIVE_BASE)}
    listed = {row["name"]: row["endpoint"] for row in meta["tools"]}
    assert listed == served, "server.json tools differ from the served /mcp tools"
    for row in meta["tools"]:
        assert round(float(row["price_usd"]), 6) == expected[row["endpoint"]], \
            "%s: tool price is not the route price" % row["name"]


def test_glama_server_ownership_file_is_served_verbatim(client):
    """Glama's SERVER schema requires exactly ONE key — `maintainers`, the GitHub
    usernames allowed to maintain the server. The connector Glama holds for us is
    `io.github.hristovdimitri2-hub/kristo-intelligence`, so this file is what
    proves the GitHub account may claim it. `/glama.json` serves it verbatim from
    the repo — one source of truth (the file their repo probe reads too).
    """
    _test_client, main = client
    with open(REPO_ROOT + "/glama.json", encoding="utf-8") as handle:
        doc = json.load(handle)

    assert doc["$schema"] == "https://glama.ai/mcp/schemas/server.json"
    assert "hristovdimitri2-hub" in doc["maintainers"], \
        "the repo owner must be in maintainers or the claim cannot be verified"

    served = main.app.test_client().get("/glama.json")
    assert served.status_code == 200, "/glama.json -> %s" % served.status_code
    assert served.get_json() == doc, "/glama.json differs from the file"


def test_glama_connector_claim_is_live_at_the_well_known_path(client):
    """Glama's CONNECTOR http challenge (their claim window, step 2) must be
    served at `/.well-known/glama.json` — the exact URL that window points at —
    carrying the EXACT document it shows. It is pure ownership proof: static, so
    no wallet address, price or endpoint can ever leak through this route.
    """
    _test_client, main = client
    path = REPO_ROOT + "/glama-connector-claim.json"
    with open(path, "rb") as handle:
        raw = handle.read()
    doc = json.loads(raw)

    assert doc == {
        "$schema": "https://glama.ai/mcp/schemas/connector.json",
        "claim": "glama_claim_e-w2Yrd4h6-G4ECF-YRdZ29lLHRQ7kpH",
    }, "the claim document must match Glama's window exactly"

    served = main.app.test_client().get("/.well-known/glama.json")
    assert served.status_code == 200, \
        "/.well-known/glama.json -> %s" % served.status_code
    assert served.mimetype == "application/json"
    assert served.get_data() == raw, "the claim must be served verbatim"

    text = raw.decode("utf-8").lower()
    for banned in ("0xd4cda900839c0fed4374ee37ea0db8e4c6fd08f", "payto", "price",
                   "usdc", "onrender"):
        assert banned not in text, "the claim file leaks %r" % banned
def test_the_whale_threshold_is_5m_on_every_public_surface(client):
    """18.09: the owner raised the whale threshold to $5M (at $50k the network-wide
    scan produced ~227k events/day — noise, not whales). Every surface the world
    can read must state the new number and no $50k remnant may survive, which is
    the same class of guard as the price sweep — checked on the SERVED bytes, not
    on the source, so historical comments cannot mask a stale advertisement.
    """
    from integrations import dashboard_store as ds

    assert ds.WHALE_THRESHOLD_DEFAULT == 5_000_000.0
    assert ds.WHALE_RETENTION_DAYS_DEFAULT == 30

    _test_client, main = client
    c = main.app.test_client()
    checked = descriptive = 0
    for path in ("/llms.txt", "/openapi.json", "/.well-known/x402.json",
                 "/.well-known/x402", "/api/mcp/manifest"):
        body = c.get(path).get_data(as_text=True)
        assert "$50k" not in body, "%s still advertises the old $50k threshold" % path
        if "whaleflow" not in body.lower():
            continue
        checked += 1
        if "USDC transfers" in body:          # surfaces that DESCRIBE the route
            descriptive += 1
            assert "$5M" in body, "%s does not state the $5M threshold" % path
    assert checked >= 4, "expected the whale route on at least four surfaces"
    assert descriptive >= 3, "the route description must state the threshold"

    # The paid challenge itself must describe the product the same way.
    challenge = c.get("/api/v1/whaleflow")
    assert challenge.status_code == 402
    text = challenge.get_data(as_text=True)
    assert "$50k" not in text
    assert "$5M" in text, "the 402 challenge does not state the new threshold"

    readme = open(REPO_ROOT + "/README.md", encoding="utf-8").read()
    assert "$50k" not in readme
    assert "≥ $5M" in readme

    # The `x402` security scheme is BACK (19.11, x402lint S2/S4) but the two
    # strings that made it harmful in October must never return: the flat
    # "send 0.005 USDC" (overpay on cheap routes) and the manual
    # "X-Payment-Address" retry flow. The scheme now describes the real 402
    # flow and states no amount of its own — per-op x-payment-info does.
    import json as _json
    spec = c.get("/openapi.json").get_json()
    flat = _json.dumps(spec, ensure_ascii=False)
    assert "send 0.005 USDC" not in flat
    assert "X-Payment-Address header set to the sender" not in flat
    assert "402 challenge" in flat
def test_the_registry_generator_takes_a_version_and_refuses_ranges(client):
    """Publishing the NEXT version must not require a code edit (`--version 6.0.1`),
    and a typo must be caught HERE rather than by `mcp-publisher publish` — the
    registry rejects version ranges outright ("^1.2.3", "~1.2.3", ">=1.2.3", "1.x").
    """
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "build_registry_server_json",
        os.path.join(REPO_ROOT, "scripts", "build_registry_server_json.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    assert module.build()["version"] == module.VERSION == "6.3.3"
    bumped = module.build("6.0.1")
    assert bumped["version"] == "6.0.1"
    assert module.validate(bumped) == [], module.validate(bumped)
    # the bump changes ONLY the version — prices, remotes and tools are the same
    assert {k: v for k, v in bumped.items() if k != "version"} == \
        {k: v for k, v in module.build().items() if k != "version"}

    for bad in ("^6.0.0", "~6.0.0", ">=6.0.0", "6.x", "6.0", ""):
        problems = module.validate(dict(bumped, version=bad))
        assert any("version" in p for p in problems), (bad, problems)


def test_every_version_we_report_about_ourselves_is_the_same_one(client):
    """Three surfaces used to disagree: openapi said 6.0.0, the MCP `initialize`
    handshake said 1.0.0, and the published server.json said 6.2.0.

    A registry, an MCP client or an agent that compares versions therefore saw
    us as OLDER than we are, and had no reason to re-read anything we had
    changed. That is a visibility bug, not cosmetics — a version string is one
    of the few signals a directory uses to decide whether to look again.

    The x402 PROTOCOL version ("1.0" in the manifest, right beside
    "protocol": "x402") is a different thing and is deliberately not tied to
    this, which is why the assertion is about these five numbers and not about
    "every string that looks like a version".
    """
    import importlib.util

    from app.blueprints import discovery

    test_client, _main = client
    spec = importlib.util.spec_from_file_location(
        "build_registry_server_json",
        os.path.join(REPO_ROOT, "scripts", "build_registry_server_json.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    handshake = test_client.post(
        "/mcp",
        data=json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                         "params": {"protocolVersion": "2025-03-26"}}),
        content_type="application/json").get_json()

    reported = {
        "app.blueprints.discovery.SERVICE_VERSION": discovery.SERVICE_VERSION,
        "scripts/build_registry_server_json.VERSION": module.VERSION,
        "generated server.json": module.build()["version"],
        "openapi info.version": test_client.get("/openapi.json")
        .get_json()["info"]["version"],
        "mcp initialize serverInfo.version":
            handshake["result"]["serverInfo"]["version"],
    }

    assert len(set(reported.values())) == 1, (
        "we report %d different versions of ourselves: %s"
        % (len(set(reported.values())), reported))


# ── VIP flow: the button a REAL buyer taps (18.09) ──────────────────────────

def test_the_vip_payment_payload_has_no_fabricated_link():
    """The owner, testing as a buyer, tapped "VIP анализ 0.10 USDC" and hit
    DNS_PROBE_FINISHED_NXDOMAIN: the payload carried
    `https://wallet.pay/base/<USDC>/transfer?address=…&uint256=…` — an EIP-681
    URI body with an invented HTTPS host glued on. No such product exists, and no
    HTTPS wallet-transfer URL exists either. The link is gone; what a buyer needs
    is the amount, the address, and a way to VERIFY the address — and the
    instructions must not promise what the code does not do.
    """
    import services.telegram_sales as telegram_sales

    payment = telegram_sales.generate_payment_link()
    assert "deep_link" not in payment, "the fabricated deep link came back"
    assert "wallet.pay" not in repr(payment)
    assert payment["explorer_link"] == (
        "https://basescan.org/address/" + payment["receiver_address"])

    instructions = payment["instructions"]
    assert "on-chain монитор" in instructions      # what actually detects it
    assert "tx хеша" in instructions               # the claim path, now real
    assert "x402 автоматично" not in instructions  # x402 never watched this
    assert "натиснете бутона отново" not in instructions   # tapping again only
    #                                                        re-sent this text


def test_the_vip_button_reply_has_no_dead_link(monkeypatch):
    """The exact message behind the button: no dead host, a link that exists."""
    import services.telegram_sales as telegram_sales

    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "test-token")
    sent = {}

    def _capture(token, chat_id, text, **kwargs):
        sent["chat_id"], sent["text"] = str(chat_id), text
        return {"ok": True}

    monkeypatch.setattr(telegram_sales, "_send_text", _capture)
    telegram_sales.handle_callback_query("unlock_vip_analysis", "123", 7)

    assert "wallet.pay" not in sent["text"]
    assert "basescan.org/address/" in sent["text"]
    assert "Инструкции за плащане" in sent["text"]
    # Every link in the message must be one we can stand behind.
    for url in re.findall(r"https?://[^\s`)]+", sent["text"]):
        assert url.startswith("https://basescan.org/"), url



def test_a_buyer_can_claim_with_a_tx_hash(client, monkeypatch):
    """Step 4 of the instructions is now real. Before this, a pasted tx hash got
    "Не разпознах командата" — a dead end for someone who had just sent money.
    The hash is checked against the durable sales record and a human is told; the
    code is NOT auto-issued, because a tx hash is public and the first claimer
    could be a stranger."""
    from datetime import datetime, timezone

    import services.telegram_sales as telegram_sales

    _test_client, main = client
    tx = "0x" + "ab" * 32
    assert main.dashboard_db.record_sale(
        tx_hash=tx, amount_usdc=0.10, sender="0x" + "cd" * 20, block_number=123,
        ts=datetime.now(timezone.utc), source="live", product="/api/v1/stats")

    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "test-token")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "@somechannel")
    monkeypatch.delenv("TELEGRAM_VIP_CHAT_ID", raising=False)
    sends = []
    monkeypatch.setattr(
        telegram_sales, "_send_text",
        lambda token, chat_id, text, **kw: sends.append((str(chat_id), text))
        or {"ok": True})

    result = telegram_sales.process_webhook_update(
        {"message": {"chat": {"id": 555}, "text": "Платих: " + tx}})
    assert result["type"] == "vip_claim" and result["found"] is True

    buyer = [text for chat, text in sends if chat == "555"][0]
    assert "Заявка за VIP покана" in buyer and "0.10" in buyer
    owner = [text for chat, text in sends if chat == "@somechannel"][0]
    assert tx in owner and "Заявка" in owner


def test_a_random_message_is_still_not_a_claim(client, monkeypatch):
    """Only a real tx hash triggers the claim path — everything else keeps the
    ordinary "unknown command" reply (no accidental VIP for chit-chat)."""
    import services.telegram_sales as telegram_sales

    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "test-token")
    sends = []
    monkeypatch.setattr(
        telegram_sales, "_send_text",
        lambda token, chat_id, text, **kw: sends.append(text) or {"ok": True})

    result = telegram_sales.process_webhook_update(
        {"message": {"chat": {"id": 555}, "text": "здравейте"}})
    assert result["type"] == "unknown_command"
    assert "Не разпознах командата" in sends[-1]



def test_a_gone_quoted_message_cannot_swallow_the_reply(monkeypatch):
    """Telegram rejects `reply_to_message_id` when the quoted message is gone
    (deleted or too old) — and the fallback used to KEEP the field, so both
    attempts failed and the buyer got nothing at all. Found live (18.09) while
    tapping the VIP button: "Bad Request: message to be replied not found" twice.
    The retry must drop the quote and still deliver."""
    import services.telegram_sales as telegram_sales

    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "test-token")
    calls = []

    def _api_call(method, token, payload, timeout=15):
        calls.append(payload)
        return None if "reply_to_message_id" in payload else {"message_id": 1}

    monkeypatch.setattr(telegram_sales, "_api_call", _api_call)
    result = telegram_sales._send_text("test-token", "123", "текст",
                                       reply_to_message_id=4242)
    assert result == {"message_id": 1}
    assert len(calls) == 2
    assert "reply_to_message_id" in calls[0]
    assert "reply_to_message_id" not in calls[1], "the retry kept the dead quote"


def test_the_vip_invite_code_is_never_posted_to_a_public_chat(monkeypatch):
    """OUR channel @Kristointeligent is public and TELEGRAM_VIP_CHAT_ID is unset,
    so the invite code — the product itself — was posted to the world along with
    the payer's wallet. The code may only travel to an explicitly configured VIP
    chat; the channel gets a redacted receipt."""
    import requests

    import main

    posted = []

    class _Resp:
        status_code = 200

    def _fake_post(url, json=None, timeout=None, **kwargs):
        posted.append(json)
        return _Resp()

    monkeypatch.setattr(requests, "post", _fake_post)
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "test-token")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "@Kristointeligent")
    monkeypatch.delenv("TELEGRAM_VIP_CHAT_ID", raising=False)

    wallet = "0x" + "ab" * 20
    main._send_telegram_vip_notification(wallet, "KRI-VIP-DEADBEEF",
                                         "0x" + "cd" * 32)
    assert posted, "the owner still needs to hear about a payment"
    public = posted[-1]
    assert public["chat_id"] == "@Kristointeligent"
    assert "KRI-VIP-DEADBEEF" not in public["text"]
    assert wallet not in public["text"]          # only a truncated form

    monkeypatch.setenv("TELEGRAM_VIP_CHAT_ID", "987654")
    main._send_telegram_vip_notification(wallet, "KRI-VIP-DEADBEEF",
                                         "0x" + "cd" * 32)
    private = posted[-1]
    assert private["chat_id"] == "987654"
    assert "KRI-VIP-DEADBEEF" in private["text"]

# ── Track record: the business clock (18.09) ────────────────────────────────

def test_the_track_record_clock_starts_at_the_first_external_payment(tmp_path):
    """The clock must start at the first payment from a STRANGER — not at today,
    not at our own canary. Seeded with the real shape of our data: canary first
    (02-03.09), then the two human payers (06.09 and 12.09), plus a crawler."""
    from datetime import datetime, timezone

    from integrations.dashboard_store import DashboardStore

    store = DashboardStore(tmp_path / "track.db")
    canary = "0x7e6b6556322c4e26c567a867964ac793f5ee2b1c"
    stranger_a = "0x4db7aafbe797a39cd6cc4e7aa64d970f7f6e02b7"
    stranger_b = "0x902dcf34e53695bdea2ffb354b1a2e58bd598256"
    crawler = "0x54e163e9b8edda194d83f46add921bfa5fc5f4e0"
    rows = [
        (canary, "2026-09-02T13:28:41+00:00"),
        (canary, "2026-09-03T10:11:15+00:00"),
        (stranger_a, "2026-09-06T06:41:03+00:00"),
        (crawler, "2026-09-08T08:28:49+00:00"),
        (stranger_b, "2026-09-12T17:05:27+00:00"),
    ]
    for index, (sender, ts) in enumerate(rows):
        store.record_sale(tx_hash="0x" + "%064x" % (index + 1), amount_usdc=0.003,
                          sender=sender, block_number=1000 + index,
                          ts=datetime.fromisoformat(ts), source="live", product="/api/v1/stats")

    record = store.track_record(now=datetime(2026, 9, 18, tzinfo=timezone.utc))
    assert record["started_date"] == "06.09.2026"   # NOT 02.09 (canary), NOT today
    assert record["started_payer"] == stranger_a
    assert record["days_live"] == 12
    assert record["months_live"] == 0.4             # 12 / 30.44
    assert record["paying_strangers"] == 2          # crawlers are not strangers
    assert [p["first_paid_date"] for p in record["payers"]] == \
        ["06.09.2026", "12.09.2026"]
    assert record["retention"] == "N/A"             # nobody has come back yet
    assert "втори път" in record["retention_note"]
    assert "06.09.2026" in record["sentence"]
    assert "0x4db7" in record["sentence"]



def test_the_track_record_numbers_are_derived_not_typed(tmp_path):
    """Sweep guard: change the DATA and the served numbers must change with it.
    A hardcoded "06.09.2026" / "2" / "N/A" would survive a different dataset."""
    from datetime import datetime, timezone

    from integrations.dashboard_store import DashboardStore

    store = DashboardStore(tmp_path / "derived.db")
    stranger = "0x1111111111111111111111111111111111111111"
    for index, ts in enumerate(("2026-07-01T00:00:00+00:00",
                                "2026-08-15T00:00:00+00:00")):
        store.record_sale(tx_hash="0x" + "%064x" % (index + 90), amount_usdc=0.005,
                          sender=stranger, block_number=2000 + index,
                          ts=datetime.fromisoformat(ts), source="live", product="/api/v1/stats")

    record = store.track_record(now=datetime(2026, 9, 18, tzinfo=timezone.utc))
    assert record["started_date"] == "01.07.2026"      # follows the data
    assert record["paying_strangers"] == 1
    # ONE payer, TWO payments → retention stops being N/A and becomes a ratio.
    assert record["retention"] == "1 от 1"
    assert record["repeat_payers"] == 1
    assert record["months_live"] == round(79 / 30.44, 1)


def test_the_dashboard_serves_the_track_record_with_the_real_date(client):
    """The public surface: the sentence, the three numbers, and an honest N/A —
    with a date that comes from the store rather than from the wall clock."""
    from datetime import datetime

    _test_client, main = client
    stranger = "0x2222222222222222222222222222222222222222"
    main.dashboard_db.record_sale(
        tx_hash="0x" + "cd" * 32, amount_usdc=0.003, sender=stranger,
        block_number=3000, ts=datetime.fromisoformat("2026-09-06T06:41:03+00:00"),
        source="live", product="/api/v1/stats")

    section = _test_client.get("/api/dashboard/data").get_json()[
        "sections"]["track_record"]
    assert section["started_date"] == "06.09.2026"
    assert section["paying_strangers"] == 1
    assert section["retention"] == "N/A" and section["retention_note"]
    assert "Public track record started: 06.09.2026" in section["sentence"]
    # The anti-"today" guard: a clock that started at the first external payment
    # can never report the day the dashboard was loaded.
    assert datetime.now().strftime("%d.%m.%Y") not in section["sentence"]

    # And the dashboard page itself must render the section (not just the API).
    page = _test_client.get("/dashboard").get_data(as_text=True)
    assert "track-cards" in page and "Track record" in page


def test_the_store_reads_survive_postgres_dict_rows(tmp_path, monkeypatch):
    """Postgres returns `dict_row`, SQLite returns `sqlite3.Row`. Code that reads
    rows POSITIONALLY works on SQLite and breaks on production — found on 18.09
    while wiring the track record: `sale_by_tx` zipped column names with a dict,
    so on Postgres it returned {column: column} and the VIP claim path would have
    answered "not found" for every real sale. Both reads must work either way."""
    from datetime import datetime, timezone

    from integrations.dashboard_store import DashboardStore

    store = DashboardStore(tmp_path / "dictrows.db")
    history = store.history
    store.record_sale(tx_hash="0x" + "ee" * 32, amount_usdc=0.003,
                      sender="0x" + "33" * 20, block_number=1,
                      ts=datetime.fromisoformat("2026-09-06T06:41:03+00:00"),
                      source="live", product="/api/v1/stats")

    real_run = history._run

    def _dict_run(sql, params=(), fetch=""):
        rows, rowcount = real_run(sql, params, fetch)
        if rows is None:
            return None, rowcount
        if fetch == "one":
            return (dict(rows) if rows else None), rowcount
        return [dict(r) for r in rows], rowcount

    monkeypatch.setattr(history, "_run", _dict_run)

    sale = store.sale_by_tx("0x" + "ee" * 32)
    assert sale and sale["amount_usdc"] == 0.003
    assert sale["tx_hash"] == "0x" + "ee" * 32          # not {col: col}
    record = store.track_record(now=datetime(2026, 9, 18, tzinfo=timezone.utc))
    assert record["started_date"] == "06.09.2026"
    assert record["paying_strangers"] == 1


def test_the_whale_watermark_survives_a_deploy(tmp_path, monkeypatch):
    """Auto-deploy is ON, so every push used to reset the whale watermark: the
    scanner re-walked 24h of chain (~900 getLogs on the free RPC) and the PAID
    feed lagged reality for ~35 minutes. Watermarks now live in the durable
    store — the same numbers the owner expected when they said "resume from the
    saved watermark". A fresh local file (a deploy) must find them."""
    from integrations.dashboard_store import DashboardStore, HistoryStore

    durable = {}                     # Postgres in production, a dict here
    monkeypatch.setattr(
        HistoryStore, "set_durable_meta",
        lambda self, key, value: durable.__setitem__(key, str(value)))
    monkeypatch.setattr(
        HistoryStore, "get_durable_meta",
        lambda self, key, default=None: durable.get(key, default))

    first = DashboardStore(tmp_path / "local1.db")
    first.set_meta("whaleflow_last_block", "51470299")
    first.set_meta("whaleflow_safe_scanned_block", "51470299")
    first.set_meta("whaleflow_state", "live_data")        # not whitelisted

    second = DashboardStore(tmp_path / "local2.db")       # a deploy: new disk
    assert second.get_meta("whaleflow_last_block") == "51470299"
    assert second.get_meta("whaleflow_safe_scanned_block") == "51470299"
    # Everything outside the whitelist keeps its old, local-only behaviour.
    assert second.get_meta("whaleflow_state") is None
    assert second.get_meta("whaleflow_effective_chunk", "50") == "50"


def test_the_whale_reply_survives_telegram_markdown(client, monkeypatch):
    """"live_data" carries a single `_`, an UNBALANCED italic marker in Telegram's
    legacy Markdown: the send failed with "can't parse entities" and every /whale
    silently fell back to plain text (seen live on 18.09). The state is data, not
    formatting — and the fresh watermark must be in the text."""
    import services.telegram_sales as telegram_sales

    _test_client, main = client
    monkeypatch.setattr(
        main.dashboard_db, "whaleflow_summary",
        lambda **kwargs: {
            "whales": [], "count": 0, "all_time_count": 326,
            "threshold_usdc": 5_000_000.0, "state": "live_data",
            "scanned_until_block": 51470299,
            "last_event_at": "2026-09-18T11:00:00+00:00",
        })

    text = telegram_sales._whale_reply()
    assert "live data" in text
    assert "live_data" not in text
    assert "51470299" in text          # the watermark the buyer reads
def test_the_boot_backfill_resumes_from_the_durable_watermark(tmp_path, monkeypatch):
    """The backfill exists to fill the rolling window on a COLD start. After a
    deploy it must CONTINUE from the durable watermark — otherwise the durable
    watermark is decorative and every push still re-walks 24h of chain (~900
    getLogs on the free RPC, ~35 minutes of a stale PAID feed)."""
    import sys
    import types

    from integrations.dashboard_store import DashboardStore, blocks_for_seconds

    fake = types.ModuleType("web3")

    class FakeEth:
        block_number = 1_000_000

    class FakeWeb3:
        HTTPProvider = staticmethod(lambda url, request_kwargs=None: ("p", url))

        def __init__(self, provider):
            self.eth = FakeEth()

        def is_connected(self):
            return True

    fake.Web3 = FakeWeb3
    monkeypatch.setitem(sys.modules, "web3", fake)

    store = DashboardStore(tmp_path / "resume.db")
    seen = {}
    monkeypatch.setattr(store, "scan_whale_window",
                        lambda f, t, rpc_url="": seen.update(f=f, t=t) or 0)

    # COLD start: no watermark anywhere → the whole window is walked once.
    # 24 hours = 432,000 blocks at the measured 0.2 s/block (09.11), not 43,200.
    store.whaleflow_backfill(hours=24)
    assert seen["f"] == 1_000_000 - blocks_for_seconds(24 * 3600)
    assert seen["t"] == 1_000_000

    # WARM start (a deploy): the watermark is near the head → only the gap.
    store.set_meta("whaleflow_last_block", "999950")
    store.whaleflow_backfill(hours=24)
    assert seen["f"] == 999950
    assert seen["t"] == 1_000_000

# ── VIP: private chat, durable invites, owner confirmation (18.09) ──────────

def test_a_vip_invite_is_durable_not_ram(tmp_path):
    """Invites used to live in RAM and died with every deploy — an invite issued
    minutes before a deploy vanished while the sale that paid for it stayed. They
    now follow the money: Postgres (SQLite here), same store, same rules."""
    from integrations.dashboard_store import DashboardStore

    store = DashboardStore(tmp_path / "vips.db")
    assert store.record_vip_invite("KRI-VIP-TEST0001", "0x" + "ab" * 20,
                                   "0x" + "cd" * 32, chat_id="777",
                                   source="manual") is True
    assert store.record_vip_invite("KRI-VIP-TEST0001", "0x" + "ab" * 20) is False

    # A fresh process on the same durable DB still sees it.
    again = DashboardStore(tmp_path / "vips.db")
    invite = again.vip_invite_by_code("KRI-VIP-TEST0001")
    assert invite and invite["chat_id"] == "777" and invite["used"] == 0
    assert again.vip_invite_for_wallet("0x" + "ab" * 20)["code"] == "KRI-VIP-TEST0001"
    assert again.vip_invites_summary() == {"total": 1, "used": 0, "wallets": 1}
    assert again.mark_vip_invite_used("KRI-VIP-TEST0001") is True
    assert again.mark_vip_invite_used("KRI-VIP-TEST0001") is False   # idempotent
    assert again.vip_invites_summary()["used"] == 1


def test_only_the_owner_can_issue_an_invite(client, monkeypatch):
    """`/invite` is the human confirmation step of the claim path: a stranger who
    sends it gets nothing, the owner gets a delivery receipt, and the buyer gets
    the code in a PRIVATE message (durably stored first)."""
    import services.telegram_sales as telegram_sales
    from datetime import datetime

    _test_client, main = client
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "test-token")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "@Kristointeligent")
    monkeypatch.setenv("TELEGRAM_VIP_CHAT_ID", "999")     # the owner's private chat
    sends = []
    monkeypatch.setattr(
        telegram_sales, "_send_text",
        lambda token, chat, text, **kw: sends.append((str(chat), text)) or {"ok": True})

    tx = "0x" + "ef" * 32
    main.dashboard_db.record_sale(tx_hash=tx, amount_usdc=0.10,
                                  sender="0x" + "77" * 20, block_number=5,
                                  ts=datetime.fromisoformat("2026-09-18T10:00:00+00:00"),
                                  source="live", product="/api/v1/stats")

    denied = telegram_sales.process_webhook_update(
        {"message": {"message_id": 1, "text": "/invite 555", "chat":
                     {"id": 555, "type": "private"}}})
    assert denied["type"] == "invite_denied"
    assert main.dashboard_db.vip_invites_summary()["total"] == 0
    sends.clear()                                   # keep the two calls apart

    issued = telegram_sales.process_webhook_update(
        {"message": {"message_id": 2, "text": "/invite 555 " + tx,
                     "chat": {"id": 999, "type": "private"}}})
    assert issued["type"] == "invite_issued" and issued["durable"] is True
    code = issued["code"]
    buyer_text = [t for c, t in sends if c == "555"][0]
    assert code in buyer_text and "VIP достъп отключен" in buyer_text
    owner_text = [t for c, t in sends if c == "999"][0]
    assert code in owner_text                      # private chat: full receipt
    assert main.dashboard_db.vip_invite_by_code(code)["chat_id"] == "555"
    assert main.dashboard_db.vip_invite_by_code(code)["wallet"] == "0x" + "77" * 20



def test_the_invite_code_never_lands_in_the_public_channel(client, monkeypatch):
    """With TELEGRAM_VIP_CHAT_ID unset our only chat IS the public channel, so the
    owner's receipt must not carry the code — the buyer still gets it privately."""
    import services.telegram_sales as telegram_sales

    _test_client, main = client
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "test-token")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "@Kristointeligent")
    monkeypatch.delenv("TELEGRAM_VIP_CHAT_ID", raising=False)
    sends = []
    monkeypatch.setattr(
        telegram_sales, "_send_text",
        lambda token, chat, text, **kw: sends.append((str(chat), text)) or {"ok": True})

    issued = telegram_sales.process_webhook_update(
        {"message": {"message_id": 3, "text": "/invite 555",
                     "chat": {"id": "@Kristointeligent", "type": "channel"}}})
    assert issued["type"] == "invite_issued"
    code = issued["code"]
    public = [t for c, t in sends if c == "@Kristointeligent"][0]
    assert code not in public
    assert "не се публикува" in public
    assert code in [t for c, t in sends if c == "555"][0]


def test_the_vip_button_answers_in_a_private_chat(client, monkeypatch):
    """The button lives in the public channel; the payment steps belong to the
    person who tapped. Private first, and when Telegram refuses the DM the channel
    gets a HINT instead of the instructions (never someone's payment steps)."""
    import services.telegram_sales as telegram_sales

    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "test-token")
    sends = []
    monkeypatch.setattr(
        telegram_sales, "_send_text",
        lambda token, chat, text, **kw: sends.append((str(chat), text)) or {"ok": True})

    telegram_sales.handle_callback_query("unlock_vip_analysis",
                                         "@Kristointeligent", 7, user_id=777)
    assert [c for c, _ in sends] == ["777"], "the instructions went to the channel"
    assert "Инструкции за плащане" in sends[0][1]

    # Telegram refuses (the user never started the bot): the DM returns None.
    sends.clear()

    def _dm_fails(token, chat, text, **kwargs):
        sends.append((str(chat), text))
        return None if str(chat) == "777" else {"ok": True}

    monkeypatch.setattr(telegram_sales, "_send_text", _dm_fails)
    telegram_sales.handle_callback_query("unlock_vip_analysis",
                                         "@Kristointeligent", 7, user_id=777)
    assert [c for c, _ in sends] == ["777", "@Kristointeligent"]
    hint = sends[-1][1]
    assert "насаме" in hint and "Инструкции за плащане" not in hint
    assert "basescan.org" not in hint


def test_the_claim_tells_the_owner_how_to_deliver(client, monkeypatch):
    """The claim path stays human-in-the-loop: the owner gets the claim AND the
    exact command that delivers it (no auto-issue — a tx hash is public)."""
    import services.telegram_sales as telegram_sales
    from datetime import datetime

    _test_client, main = client
    tx = "0x" + "ab" * 32
    main.dashboard_db.record_sale(tx_hash=tx, amount_usdc=0.10,
                                  sender="0x" + "33" * 20, block_number=9,
                                  ts=datetime.fromisoformat("2026-09-18T10:00:00+00:00"),
                                  source="live", product="/api/v1/stats")
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "test-token")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "@Kristointeligent")
    monkeypatch.setenv("TELEGRAM_VIP_CHAT_ID", "999")
    sends = []
    monkeypatch.setattr(
        telegram_sales, "_send_text",
        lambda token, chat, text, **kw: sends.append((str(chat), text)) or {"ok": True})

    result = telegram_sales.process_webhook_update(
        {"message": {"message_id": 4, "text": "платих " + tx,
                     "chat": {"id": 555, "type": "private"}}})
    assert result["type"] == "vip_claim" and result["found"] is True
    owner_text = [t for c, t in sends if c == "999"][0]
    assert "/invite 555 " + tx in owner_text
    assert main.dashboard_db.vip_invites_summary()["total"] == 0   # NOT auto-issued
