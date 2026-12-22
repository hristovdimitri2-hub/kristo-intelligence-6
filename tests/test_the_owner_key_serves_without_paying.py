"""The owner's bearer key serves the paid rail without payment — and is never counted.

Owner instruction 22.12.2026: a request carrying `Authorization: Bearer
<OWNER_API_KEY>` is served without payment on every paid HTTP route and on MCP
`tools/call`, and it must NOT count as a sale, a settlement, a free-tier slot
or a payer. Unset or empty OWNER_API_KEY changes nothing for anyone.

The legs pinned here: served (200, no payment headers, no request_log row, no
sale, no free-tier slot), refused (wrong key -> 402, no key -> 402), unchanged
(env var absent -> a bearer gets the same 402), and the MCP forward (tool data
without a settlement; a wrong key still gets the challenge).

The key in this file is a TEST FIXTURE and never a real credential.
"""

import json

import pytest

OWNER_TEST_KEY = "owner-test-key-22-12-2026"


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("ADMIN_API_TOKEN", "test-admin-token")
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("OWNER_API_KEY", OWNER_TEST_KEY)
    import main
    main._free_tier_usage.clear()
    # Exhaust the free tier for this test IP -> without the owner key: 402.
    main._free_tier_usage["127.0.0.1"] = 999
    yield main.app.test_client()
    main._free_tier_usage.clear()


def _bearer(key):
    return {"Authorization": "Bearer %s" % key}


def _spy_counters(monkeypatch):
    """Replace the two ledger writers with recorders; returns (rows, sales)."""
    import main
    rows, sales = [], []
    monkeypatch.setattr(main.dashboard_db, "record_request",
                        lambda **kw: rows.append(kw))
    monkeypatch.setattr(main, "_record_real_sale",
                        lambda *a, **k: sales.append(a))
    return rows, sales


# ── the HTTP leg ─────────────────────────────────────────────────────────────

def test_owner_bearer_gets_the_data_not_a_challenge(client, monkeypatch):
    """200 on a paid route, without payment headers, rows, sales or a slot."""
    import main
    rows, sales = _spy_counters(monkeypatch)

    r = client.get("/api/bot-status", headers=_bearer(OWNER_TEST_KEY))
    assert r.status_code == 200, r.status_code

    assert r.headers.get("PAYMENT-REQUIRED") is None, (
        "a challenge leaked to the owner")
    assert r.headers.get("PAYMENT-RESPONSE") is None, (
        "an owner call must not settle")

    body = r.get_json()
    assert isinstance(body, dict) and body.get("service_time"), body

    assert main._free_tier_usage.get("127.0.0.1") == 999, (
        "the owner call consumed a free-tier slot")
    assert rows == [], "an owner call must not become a request_log row"
    assert sales == [], "an owner call must not become a sale"


def test_a_wrong_bearer_key_still_gets_the_402(client):
    r = client.get("/api/bot-status", headers=_bearer("not-the-owner-key"))
    assert r.status_code == 402, r.status_code


def test_no_key_at_all_still_gets_the_402(client):
    r = client.get("/api/bot-status")
    assert r.status_code == 402, r.status_code


def test_without_the_env_var_a_bearer_changes_nothing(client, monkeypatch):
    """Unset OWNER_API_KEY -> nothing changes for anyone, bearer or not."""
    monkeypatch.delenv("OWNER_API_KEY", raising=False)
    r = client.get("/api/bot-status", headers=_bearer(OWNER_TEST_KEY))
    assert r.status_code == 402, (
        "with the env var absent the paywall must treat this as any other caller")


# ── the MCP leg ──────────────────────────────────────────────────────────────

def _mcp_call(client, key=None):
    headers = _bearer(key) if key else {}
    return client.post("/mcp", headers=headers, json={
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "get_bot_status", "arguments": {}}})


def test_mcp_tools_call_with_the_owner_key_returns_data(client, monkeypatch):
    """The tool answers with the route's data and no settlement happened."""
    rows, sales = _spy_counters(monkeypatch)

    r = _mcp_call(client, OWNER_TEST_KEY)
    assert r.status_code == 200, r.status_code
    envelope = r.get_json() or {}
    assert "error" not in envelope, envelope.get("error")
    result = envelope.get("result") or {}
    assert not result.get("isError"), "an owner tool call must not be an error"

    structured = result.get("structuredContent")
    assert isinstance(structured, dict) and structured.get("service_time"), structured
    text = (result.get("content") or [{}])[0].get("text")
    assert json.loads(text) == structured, "the text mirror must carry the same data"

    assert rows == [], "an owner MCP call must not become a request_log row"
    assert sales == [], "an owner MCP call must not become a sale"


def test_mcp_tools_call_with_a_wrong_key_still_gets_the_challenge(client):
    """The forward is the owner's path only; anyone else still reads terms first."""
    r = _mcp_call(client, "not-the-owner-key")
    envelope = r.get_json() or {}
    structured = (envelope.get("result") or {}).get("structuredContent") or {}
    assert structured.get("error") == "payment_required", structured