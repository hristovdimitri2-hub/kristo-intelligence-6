"""
x402scan schema compliance tests.

Validates that the Kristo Intelligence 6 server meets the discovery and
registration requirements defined by x402scan:
https://github.com/Merit-Systems/x402scan/blob/main/docs/DISCOVERY.md

These tests run against the Flask test client and verify:
1. /.well-known/x402 endpoint exists (NO .json extension)
2. /.well-known/x402 returns the correct fan-out format (version, resources)
3. /openapi.json has required fields (openapi, info.title, info.version, paths)
4. /openapi.json has x-payment-info per paid operation
5. /openapi.json has x-discovery.ownershipProofs
6. /openapi.json paid operations have 402 response declared
7. Paid endpoints (/api/stats, /api/sales, /api/bot-status) return 402 after free tier
8. 402 response includes required payment headers
"""
import json
import pytest

from config import get_base_fee_receiver


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("ADMIN_API_TOKEN", "test-admin-token")
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    import main
    main._free_tier_usage.clear()
    return main.app.test_client()


# ── /.well-known/x402 (x402scan compatibility endpoint) ──────────────────────

def test_well_known_x402_endpoint_exists_without_json_extension(client):
    """x402scan expects /.well-known/x402 (NOT .json)."""
    r = client.get("/.well-known/x402")
    assert r.status_code == 200, f"Expected 200, got {r.status_code}"


def test_well_known_x402_returns_version_field(client):
    """x402scan spec: payload must include 'version' field."""
    r = client.get("/.well-known/x402")
    data = r.get_json()
    assert data is not None, "Response must be JSON"
    assert "version" in data, "Missing 'version' field"
    assert data["version"] == 1, f"Expected version=1, got {data['version']}"


def test_well_known_x402_returns_resources_array(client):
    """x402scan spec: payload must include non-empty 'resources' array."""
    r = client.get("/.well-known/x402")
    data = r.get_json()
    assert "resources" in data, "Missing 'resources' field"
    assert isinstance(data["resources"], list), "resources must be array"
    assert len(data["resources"]) > 0, "resources must be non-empty"
    # Each resource must be an absolute URL — entries are {url,name,
    # description} objects (x402 Doctor well-known-names), plain strings
    # still tolerated for forward/backward compatibility.
    for res in data["resources"]:
        url = res["url"] if isinstance(res, dict) else res
        assert url.startswith("http"), f"Resource URL must be absolute: {url}"


def test_well_known_x402_returns_ownership_proofs(client):
    """x402scan spec: optional ownershipProofs field (recommended)."""
    r = client.get("/.well-known/x402")
    data = r.get_json()
    assert "ownershipProofs" in data, "Missing 'ownershipProofs' field"
    assert isinstance(data["ownershipProofs"], list)
    assert len(data["ownershipProofs"]) > 0
    # EACH ENTRY IS A SIGNATURE, NOT AN ADDRESS — and that is a stricter check than it looks.
    #
    # This assertion used to demand 42 characters, i.e. an address, in a field named `ownershipProofs`.
    # SealKeeper's rule (13.12.2026): "Each entry of ownershipProofs is a signature over the origin of the
    # file's URL… the proof is 0x and 130 hex digits", and "a bare address proves nothing". A bare address
    # can be typed by anyone; a signature can only come from the key, and it recovers to the address.
    from eth_account import Account
    from eth_account.messages import encode_defunct

    import main

    for proof in data["ownershipProofs"]:
        assert proof.startswith("0x"), f"Invalid proof format: {proof}"
        assert len(proof) == 132, f"An EVM proof is 0x + 130 hex digits, not {len(proof)}: {proof[:20]}"
        recovered = Account.recover_message(
            encode_defunct(text="https://kristo-intelligence-api.onrender.com"), signature=proof)
        assert recovered.lower() == main.X402_RECEIVER_ADDRESS.lower(), (
            "the proof recovers to %s, not to the receiver" % recovered)


def test_well_known_x402_resources_match_paid_endpoints(client):
    """Resources array should list the actual paid endpoints."""
    r = client.get("/.well-known/x402")
    data = r.get_json()
    resources = [res["url"] if isinstance(res, dict) else res
                 for res in data["resources"]]
    # Should include /api/stats, /api/sales, /api/bot-status
    paths_in_resources = [r.split("/", 3)[-1] if "/" in r else r for r in resources]
    assert "/api/stats" in resources or any("api/stats" in r for r in resources), \
        f"resources must include /api/stats: {resources}"


def test_well_known_x402_lists_flagship_signal_and_arb_routes(client):
    """/api/v1/signal (the 2x-verified flagship) and /api/arb/opportunities
    must be discoverable — missing from .well-known they are invisible to
    every agent that registers the server on x402scan, which is why the
    x402scan re-index of the signal route was stuck."""
    r = client.get("/.well-known/x402")
    data = r.get_json()
    resources = [res["url"] if isinstance(res, dict) else res
                 for res in data["resources"]]
    assert any("api/v1/signal" in r for r in resources), \
        f"resources must include /api/v1/signal: {resources}"
    assert any("api/arb/opportunities" in r for r in resources), \
        f"resources must include /api/arb/opportunities: {resources}"
    # Legacy rail reference must be gone: instructions point at the real rails.
    assert "X-Payment-Address header" not in data["instructions"]


# ── /openapi.json (OpenAPI-first discovery) ─────────────────────────────────

def test_openapi_has_required_top_level_fields(client):
    """x402scan spec: openapi, info.title, info.version, paths required."""
    r = client.get("/openapi.json")
    assert r.status_code == 200
    spec = r.get_json()
    assert "openapi" in spec, "Missing 'openapi' field"
    assert "info" in spec, "Missing 'info' field"
    assert "title" in spec["info"], "Missing 'info.title'"
    assert "version" in spec["info"], "Missing 'info.version'"
    assert "paths" in spec, "Missing 'paths' field"


def test_openapi_has_x_discovery_with_ownership_proofs(client):
    """x402scan spec: x-discovery.ownershipProofs (preferred location)."""
    r = client.get("/openapi.json")
    spec = r.get_json()
    assert "x-discovery" in spec, "Missing 'x-discovery' top-level field"
    assert "ownershipProofs" in spec["x-discovery"], \
        "Missing 'x-discovery.ownershipProofs'"
    proofs = spec["x-discovery"]["ownershipProofs"]
    assert isinstance(proofs, list) and len(proofs) > 0
    # Same rule as above: a proof is a signature that recovers to the receiver, not a typed address.
    from eth_account import Account
    from eth_account.messages import encode_defunct

    import main

    for proof in proofs:
        assert proof.startswith("0x") and len(proof) == 132, (
            "an EVM proof is 0x + 130 hex digits, not %d" % len(proof))
        recovered = Account.recover_message(
            encode_defunct(text="https://kristo-intelligence-api.onrender.com"), signature=proof)
        assert recovered.lower() == main.X402_RECEIVER_ADDRESS.lower()


def test_openapi_paid_operations_have_x_payment_info(client):
    """x402scan spec: each paid operation must declare x-payment-info."""
    r = client.get("/openapi.json")
    spec = r.get_json()
    paid_paths = [p for p in ["/api/stats", "/api/sales", "/api/bot-status"] if p in spec["paths"]]
    assert len(paid_paths) == 3, f"Expected 3 paid paths, found {paid_paths}"
    for path in paid_paths:
        op = spec["paths"][path].get("get", {})
        assert "x-payment-info" in op, \
            f"{path} missing 'x-payment-info' extension"
        pi = op["x-payment-info"]
        assert "protocols" in pi, f"{path}: x-payment-info missing 'protocols'"
        # x402scan parses an ARRAY OF PROTOCOL OBJECTS ([{"x402": {}}]), not a
        # plain ["x402"] string array — see the integration spec:
        # "Set x-payment-info.protocols (array of protocol objects)".
        assert isinstance(pi["protocols"], list) and pi["protocols"], \
            f"{path}: protocols must be a non-empty array"
        assert all(isinstance(p, dict) for p in pi["protocols"]), \
            f"{path}: protocols entries must be protocol objects: {pi['protocols']}"
        assert any("x402" in p for p in pi["protocols"]), \
            f"{path}: 'x402' not in protocols"
        assert "price" in pi, f"{path}: x-payment-info missing 'price'"
        assert pi["price"]["mode"] == "fixed", f"{path}: price.mode must be 'fixed'"
        assert pi["price"]["currency"] == "USD", f"{path}: price.currency must be 'USD'"
        assert "amount" in pi["price"], f"{path}: price.amount missing"


def test_openapi_paid_operations_declare_402_response(client):
    """x402scan spec: each paid operation must declare a 402 response."""
    r = client.get("/openapi.json")
    spec = r.get_json()
    for path in ["/api/stats", "/api/sales", "/api/bot-status"]:
        op = spec["paths"][path].get("get", {})
        assert "responses" in op, f"{path}: missing 'responses'"
        assert "402" in op["responses"], \
            f"{path}: missing '402' response declaration"


def test_openapi_paid_ops_declare_the_x402_scheme_and_no_manual_flow(client):
    """x402lint S2/S4 want the scheme; x402scan #1270 wanted the blurb gone.

    Both are satisfiable at once, and this test pins the combination. The
    October removal was blamed on the scheme's EXISTENCE, but what actually
    broke the classification was its CONTENT: an apiKey scheme named
    "X-Payment-Address" whose description told a human to send a flat amount
    and retry manually. The scheme is back, named for the header v2 clients
    really send, with no amount and no manual flow in its text.
    """
    r = client.get("/openapi.json")
    spec = r.get_json()

    schemes = (spec.get("components") or {}).get("securitySchemes") or {}
    assert "x402" in schemes, "components.securitySchemes.x402 must be declared"
    scheme = schemes["x402"]
    # `http` + a custom scheme name, not `apiKey`: measured against agentcash's
    # discovery tool, an apiKey declaration relabels every paid route
    # "apiKey+paid", while http keeps "paid" (see the comment in discovery.py).
    assert scheme.get("type") == "http", scheme
    assert scheme.get("scheme") == "x402", scheme
    assert "X-PAYMENT" in (scheme.get("description") or ""), scheme

    # The document-level default stays empty: a global requirement would make
    # every free route demand a payment proof.
    assert "security" not in spec, "top-level security must not be declared"

    paid_paths = [p for p, ops in spec["paths"].items()
                  if isinstance(ops, dict)
                  and isinstance(ops.get("get"), dict)
                  and "x-payment-info" in ops["get"]]
    assert len(paid_paths) >= 3, "expected the paid routes in the spec"
    for path in paid_paths:
        op = spec["paths"][path]["get"]
        assert op.get("security") == [{"x402": []}], \
            f"{path}: paid op must require the x402 scheme: {op.get('security')!r}"
        assert "402" in op.get("responses", {}), \
            f"{path}: paid op must keep its 402 response"
        # The wrong manual flow must be gone everywhere in the spec.
        assert "X-Payment-Address header set to the sender" not in \
            (op.get("description") or ""), path

    flat = str(spec)
    assert "X-Payment-Address header set to the sender" not in flat
    # ...and so must the flat amount the scheme used to quote.
    assert "send 0.005 USDC" not in flat


# ── Runtime 402 challenge behavior ──────────────────────────────────────────

def test_stats_endpoint_returns_402_after_free_tier(client, monkeypatch):
    """x402scan spec: probed endpoints must return 402 with parseable challenge."""
    # Exhaust the free tier first
    monkeypatch.setitem(client.application.__dict__, "_free_tier_usage", {"127.0.0.1": 1})
    import main
    main._free_tier_usage["127.0.0.1"] = 1
    r = client.get("/api/stats")
    assert r.status_code == 402, f"Expected 402, got {r.status_code}"


def test_402_response_includes_payment_headers(client, monkeypatch):
    """402 response must include X-Payment-Address and X-Payment-Amount-USDC headers."""
    import main
    main._free_tier_usage["127.0.0.1"] = 1
    r = client.get("/api/stats")
    assert r.status_code == 402
    # Check headers (case-insensitive)
    headers_lower = {k.lower(): v for k, v in r.headers.items()}
    assert "x-payment-address" in headers_lower, \
        f"Missing X-Payment-Address header. Headers: {list(headers_lower.keys())}"
    assert "x-payment-amount-usdc" in headers_lower, \
        f"Missing X-Payment-Amount-USDC header"
    # The address must be the configured receiver in canonical EIP-55 form.
    # Read from config rather than hardcoded: the receiver was rotated on
    # 16.11.2026 and a literal here would test a wallet we no longer use.
    from config import get_base_fee_receiver
    from eth_utils import is_checksum_address

    receiver = get_base_fee_receiver()
    assert is_checksum_address(receiver), (
        "the configured receiver must be canonical EIP-55, got %r" % receiver)
    assert headers_lower["x-payment-address"] == receiver


def test_402_response_body_includes_payment_details(client, monkeypatch):
    """402 JSON body must include receiver address, amount, and chain."""
    import main
    main._free_tier_usage["127.0.0.1"] = 1
    r = client.get("/api/stats")
    assert r.status_code == 402
    data = r.get_json()
    assert data is not None, "402 response must be JSON"
    # Look for payment details in any reasonable field
    json_str = json.dumps(data)
    assert get_base_fee_receiver() in json_str, \
        "402 body must include the configured receiver address"
    # Amount comes from the single source of truth (config.py price map)
    from config import KRISTO_STATS_PRICE
    expected_amount = f"{KRISTO_STATS_PRICE:g}"
    assert expected_amount in json_str, \
        f"402 body must include the configured payment amount ({expected_amount})"


# ── Free endpoints remain free ──────────────────────────────────────────────

def test_discovery_endpoints_are_free(client):
    """Discovery endpoints must NOT return 402."""
    for path in ["/.well-known/x402", "/.well-known/x402.json", "/openapi.json",
                 "/llms.txt", "/api/mcp/manifest", "/mcp.json"]:
        r = client.get(path)
        assert r.status_code == 200, \
            f"{path} should be free (200), got {r.status_code}"


# ── Canonical x402 v2 challenge (x402scan parseX402Response / v2 zod schema) ─
# Mirrors apps/scan/src/lib/x402/v2/schema.ts + schema.test.ts fixtures:
#   x402Version: literal(2) | accepts: array(PaymentRequirementsV2) with
#   CAIP-2 network ("eip155:8453") and `amount` in TOKEN ATOMIC UNITS |
#   resource: {url, description, mimeType?} | extensions.bazaar (invocability)

def test_402_body_parses_as_canonical_x402_v2(client, monkeypatch):
    """The 402 JSON body must satisfy the x402scan v2 zod schema."""
    import main
    main._free_tier_usage["127.0.0.1"] = 1
    r = client.get("/api/stats")
    assert r.status_code == 402
    d = r.get_json()

    # Top-level: x402Version must be the integer 2 (the v2 probe checks
    # literal(2); v1 responses are rejected with "migrate to v2 spec").
    assert d.get("x402Version") == 2, \
        "x402Version must be integer 2 for the v2 parser"
    assert isinstance(d.get("error"), str)

    accepts = d.get("accepts")
    assert isinstance(accepts, list) and len(accepts) > 0, \
        "Accepts must contain at least one valid payment requirement"
    req = accepts[0]
    assert req["scheme"] == "exact"
    assert req["network"] == "eip155:8453", \
        "v2 network must be CAIP-2 form (eip155:8453 = Base)"
    assert isinstance(req["amount"], str) and req["amount"].isdigit(), \
        "amount must be a numeric STRING in token atomic units"
    assert int(req["amount"]) == 5000, \
        "0.005 USDC must be encoded as 5000 atomic units (6 decimals)"
    assert req["payTo"].startswith("0x") and len(req["payTo"]) == 42
    assert req["asset"].startswith("0x") and len(req["asset"]) == 42
    assert isinstance(req["maxTimeoutSeconds"], int)

    # v2 top-level resource object
    res = d.get("resource")
    assert isinstance(res, dict)
    assert res["url"].startswith("http"), "resource.url must be an absolute URL"
    assert isinstance(res.get("description"), str)
    assert res.get("mimeType") == "application/json"

    # extensions.bazaar input structure makes the route invocable, not skipped
    bazaar = d.get("extensions", {}).get("bazaar")
    assert isinstance(bazaar, dict)
    inp = bazaar.get("info", {}).get("input", {})
    assert inp.get("type") == "http"
    assert inp.get("method") in ("GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD")

    # agentcash audit (used by x402scan registration) extracts the input
    # schema from extensions.bazaar.schema.properties.input.properties
    # .body|.queryParams — missing => SCHEMA_INPUT_MISSING (error).
    schema = bazaar.get("schema")
    assert isinstance(schema, dict), "extensions.bazaar.schema is required"
    props = schema.get("properties")
    assert isinstance(props, dict)
    in_props = (props.get("input") or {}).get("properties") or {}
    assert isinstance(in_props.get("queryParams"), dict) or isinstance(in_props.get("body"), dict), \
        "input schema must expose queryParams or body properties"
    # ...and the output schema from schema.properties.output.properties.example
    # — missing => SCHEMA_OUTPUT_MISSING (error).
    out_props = (props.get("output") or {}).get("properties") or {}
    assert isinstance(out_props.get("example"), dict), \
        "output schema must expose an example property"


def test_402_accepts_amount_matches_configured_price(client, monkeypatch):
    """accepts[].amount (atomic units) must equal the configured decimal price."""
    import main
    from config import KRISTO_STATS_PRICE
    main._free_tier_usage["127.0.0.1"] = 1
    r = client.get("/api/stats")
    assert r.status_code == 402
    d = r.get_json()
    atomic = int(d["accepts"][0]["amount"])
    assert atomic == int(round(KRISTO_STATS_PRICE * 1_000_000)), \
        "atomic units must equal price * 10^6 (USDC has 6 decimals on Base)"


def test_402_claims_v2_version_explicitly(client, monkeypatch):
    """x402Version must be 2 so the v2 parser (not the deprecated v1) runs."""
    import main
    main._free_tier_usage["127.0.0.1"] = 1
    r = client.get("/api/sales")
    assert r.status_code == 402
    assert r.get_json()["x402Version"] == 2


# ── The challenge text is the machine's first impression (F-43) ──────────────
# CHALLENGE_DESCRIPTIONS is hand-written and covered only three of the six
# routes, so the other three published "Kristo Intelligence - paid API data
# (/api/sales)" — measured on 05.11 at 48, 60 and 48 characters, against 110-192
# for the covered ones. Every index that crawls us copies that string verbatim
# (PayAI's Bazaar, x402-list, x402scan), so for half the catalogue the only
# sentence an agent read before deciding to pay said nothing about the product.
#
# The fix reads the route's own entry in REAL_X402_ROUTES instead of retyping
# three more strings, which is what makes these guards meaningful rather than
# a snapshot of today's six: a route added later cannot publish the placeholder.

PLACEHOLDER_MARKER = "paid API data"


def test_no_paid_route_publishes_a_placeholder_description(client, monkeypatch):
    """Every sellable route must describe itself, not say "paid API data"."""
    import main

    routes = [r["endpoint"] for r in main.REAL_X402_ROUTES]
    assert len(routes) >= 6, \
        "expected at least the six known paid routes, got %r" % (routes,)

    offenders = []
    for path in routes:
        main._free_tier_usage["127.0.0.1"] = 1
        r = client.get(path)
        assert r.status_code == 402, \
            "%s should demand payment, got %s" % (path, r.status_code)
        desc = r.get_json()["resource"]["description"]
        if PLACEHOLDER_MARKER in desc:
            offenders.append((path, desc))

    assert offenders == [], (
        "these routes advertise themselves with a placeholder, and every "
        "directory that crawls us copies it verbatim: %r" % (offenders,))


def test_the_challenge_description_is_long_enough_to_sell_anything(client,
                                                                  monkeypatch):
    """A description an agent cannot learn from is the placeholder again."""
    import main

    for route in main.REAL_X402_ROUTES:
        path = route["endpoint"]
        main._free_tier_usage["127.0.0.1"] = 1
        r = client.get(path)
        assert r.status_code == 402
        desc = r.get_json()["resource"]["description"]
        # The three covered routes measured 110-192 characters. Anything at or
        # below the placeholder's own length (60) carries no more information.
        assert len(desc) > 60, \
            "%s publishes only %d characters: %r" % (path, len(desc), desc)


def test_the_description_helper_prefers_what_it_is_given():
    """An explicit description must still win over the route's own entry."""
    import main

    assert main._x402_challenge_description("/api/sales", "hand-written") == \
        "hand-written"
    # No explicit description: the route's own text, which is not a placeholder.
    derived = main._x402_challenge_description("/api/sales")
    assert PLACEHOLDER_MARKER not in derived
    assert derived == next(r["description"] for r in main.REAL_X402_ROUTES
                           if r["endpoint"] == "/api/sales")
    # An endpoint in neither source still gets a named, honest fallback.
    unknown = main._x402_challenge_description("/api/not-a-route")
    assert unknown == ("Kristo Intelligence - paid API data (/api/not-a-route)")


def test_fixing_the_wording_did_not_move_the_money(client, monkeypatch):
    """Only the description changed: the price and the wallet must be identical.

    This is the boundary the fix had to respect — x402 prices, payTo, fee and
    commission are not ours to touch while making the copy truer. Comparing the
    two routes whose text changed against one whose text did not proves the
    change landed in the string and nowhere else.
    """
    import main

    seen = {}
    for path in ("/api/sales", "/api/stats", "/api/arb/opportunities",
                 "/api/v1/signal"):
        main._free_tier_usage["127.0.0.1"] = 1
        r = client.get(path)
        assert r.status_code == 402
        req = r.get_json()["accepts"][0]
        seen[path] = (req["amount"], req["payTo"], req["asset"],
                      req["network"], req["scheme"])

    assert seen["/api/sales"][1:] == seen["/api/v1/signal"][1:], \
        "the untouched route and a retitled one must agree on the receiver"
    for path, money in seen.items():
        assert money[0].isdigit(), "%s amount must stay atomic" % path
        assert money[1] == main.X402_RECEIVER_ADDRESS, \
            "%s must still pay the same receiver" % path
        assert money[3] == "eip155:8453"
        assert money[4] == "exact"

