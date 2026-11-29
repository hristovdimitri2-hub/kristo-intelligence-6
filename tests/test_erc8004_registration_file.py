"""`/.well-known/agent-registration.json` — the ERC-8004 registration file.

WHAT THIS IS. ERC-8004 (*Trustless Agents*) is live on Base, and its registries
sit at deterministic CREATE2 addresses. The spec allows an agent to prove
control of an endpoint-domain by publishing this file, and this is the file an
`agentURI` points at once an identity is minted.

THE ONE TEST THAT MATTERS. We hold no agent identity — `balanceOf` is 0 for both
of our wallets, measured on chain 29.11.2026. A registration file is a claim
about an on-chain fact, and `registrations` naming an `agentId` we do not own
would be false, checkable in a single call, and exactly the kind of claim this
project exists to not make. So the list must stay empty until it is true, and
these tests are what stop a future edit from filling it in optimistically.

Spec: https://eips.ethereum.org/EIPS/eip-8004
"""

import pytest

PATH = "/.well-known/agent-registration.json"

#: The four fields the spec marks as top-level SHOULD/MUST for ERC-721
#: compatibility, plus the ones the registration structure requires.
REQUIRED = ("type", "name", "description", "image", "services",
            "x402Support", "active", "registrations")


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("ADMIN_API_TOKEN", "test-admin-token")
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    import main
    main._free_tier_usage.clear()
    main._free_tier_usage["127.0.0.1"] = 999
    yield main.app.test_client()
    main._free_tier_usage.clear()


def test_the_file_is_served_at_the_path_the_spec_names(client):
    response = client.get(PATH)
    assert response.status_code == 200
    assert response.mimetype == "application/json"


def test_every_field_the_registration_structure_requires_is_present(client):
    body = client.get(PATH).get_json()
    missing = [key for key in REQUIRED if key not in body]
    assert not missing, "registration file is missing: %s" % missing


def test_the_type_names_the_specs_registration_schema(client):
    assert client.get(PATH).get_json()["type"] == \
        "https://eips.ethereum.org/EIPS/eip-8004#registration-v1"


def test_it_declares_x402_support_because_we_have_it(client):
    assert client.get(PATH).get_json()["x402Support"] is True


def test_it_declares_the_registration_we_actually_hold(client):
    """The identity was minted on 29.11.2026; the file must say so, exactly.

    Until that day this test asserted the list was EMPTY, and it was right: a
    registration file is a claim about an on-chain fact, and an `agentId` we did
    not own would have been false and checkable in one call. The assertion has
    flipped, not weakened — it now pins the identity that exists, so a wrong
    number is still a failure.
    """
    body = client.get(PATH).get_json()
    assert len(body["registrations"]) == 1, body["registrations"]
    entry = body["registrations"][0]
    assert entry["agentId"] == 1231755
    assert entry["agentRegistry"] == \
        "eip155:8453:0x8004A169FB4a3325136EB29fA0ceB6D2e539a432"


def test_the_declared_registry_is_a_well_formed_agent_registry_string(client):
    """`{namespace}:{chainId}:{identityRegistry}`, per the spec."""
    import re
    entry = client.get(PATH).get_json()["registrations"][0]
    assert re.fullmatch(r"eip155:\d+:0x[0-9a-fA-F]{40}",
                        entry["agentRegistry"]), entry["agentRegistry"]
    assert entry["agentRegistry"].split(":")[1] == "8453", "not Base mainnet"


def test_the_advertised_endpoints_are_the_ones_that_answer(client):
    """Read every HTTPS endpoint out of the file and call it.

    A registration file is a promise about where an agent will be served. Two
    of these are cheap to get wrong (the A2A card, the MCP transport), and
    neither is caught by checking that the file parses.
    """
    import main
    body = client.get(PATH).get_json()
    base = client.get(PATH).get_json()["image"].split("/static/")[0]
    checked = 0
    for service in body["services"]:
        endpoint = service.get("endpoint") or ""
        if not endpoint.startswith(base):
            continue
        path = endpoint[len(base):] or "/"
        response = client.get(path)
        assert response.status_code in (200, 402, 405), (path, response.status_code)
        checked += 1
    assert checked >= 3, "expected web, A2A and MCP endpoints to be local"


def test_the_image_is_the_same_asset_the_402_advertises(client):
    """One icon constant, not two hand-written strings that drift."""
    from main import X402_ICON_PATH
    body = client.get(PATH).get_json()
    assert body["image"].endswith(X402_ICON_PATH)
    challenge = client.get("/api/v1/whaleflow").get_json()
    assert challenge["resource"]["iconUrl"].endswith(X402_ICON_PATH)


def test_only_the_trust_model_we_can_evidence_is_claimed(client):
    """`crypto-economic` and `tee-attestation` would both be unsupported here."""
    trust = client.get(PATH).get_json()["supportedTrust"]
    assert trust == ["reputation"]


def test_the_registration_file_is_free(client):
    response = client.get(PATH)
    assert response.status_code != 402
    assert "PAYMENT-REQUIRED" not in response.headers
