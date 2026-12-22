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


def test_mcp_tools_call_owner_key_is_not_told_to_pay_for_a_tool_that_is_not_ready(client):
    """An owner call gets the route's own answer, never a bill.

    MEASURED 22.12.2026, after `a86e5dc` was live: `get_whale_flow` still answered
    `payment_required` with the owner's key, while the other six tools answered free. *The bypass
    was reached and DID forward the call -- and then fell through to the challenge builder because
    the route had not answered 200. The whale-flow route answers 503 while its store is empty.*

    **A 402 means "pay me and you will get it".** Answering it to the one caller who is never
    charged turns a data problem into a fictional bill, and it is the exact failure the bypass was
    written to remove -- it just removed it from six tools out of seven.
    """
    r = client.post("/mcp", headers=_bearer(OWNER_TEST_KEY), json={
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "get_whale_flow", "arguments": {}}})
    assert r.status_code == 200, r.status_code
    envelope = r.get_json() or {}
    result = envelope.get("result") or {}
    structured = result.get("structuredContent") or {}
    assert structured.get("error") != "payment_required", (
        "the owner was told to pay for a tool he is never charged for: %s" % structured)
    assert r.headers.get("PAYMENT-REQUIRED") is None, "a challenge leaked to the owner"


def test_mcp_tools_call_whale_flow_without_a_key_still_gets_the_challenge(client):
    """And the same tool must still ask anybody else to pay."""
    r = client.post("/mcp", json={
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "get_whale_flow", "arguments": {}}})
    envelope = r.get_json() or {}
    structured = (envelope.get("result") or {}).get("structuredContent") or {}
    assert structured.get("error") == "payment_required", structured


def test_mcp_tools_call_whale_flow_with_a_wrong_key_still_gets_the_challenge(client):
    r = client.post("/mcp", headers=_bearer("not-the-owner-key"), json={
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "get_whale_flow", "arguments": {}}})
    envelope = r.get_json() or {}
    structured = (envelope.get("result") or {}).get("structuredContent") or {}
    assert structured.get("error") == "payment_required", structured


def test_mcp_owner_call_gets_the_route_error_when_its_store_is_down(client, monkeypatch):
    """THE LIVE DEFECT, REPRODUCED EXACTLY.

    On the live service `/api/v1/whaleflow` answers **503 `whaleflow_store_unavailable`** while its
    store is not available, and the owner's MCP call for `get_whale_flow` was answered with a
    `payment_required` challenge instead of that 503. *Measured 22.12.2026 with the real owner key,
    against the deployment of `a86e5dc`.* The route's 503 comes from the exception below, so
    raising it here reproduces the live condition rather than approximating it.
    """
    import main

    rows, sales = _spy_counters(monkeypatch)

    def broken(**kwargs):
        raise RuntimeError("store is down, as it is on the live service today")

    monkeypatch.setattr(main.dashboard_db, "whaleflow_summary", broken)

    r = client.post("/mcp", headers=_bearer(OWNER_TEST_KEY), json={
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": "get_whale_flow", "arguments": {}}})
    assert r.status_code == 200, r.status_code
    result = (r.get_json() or {}).get("result") or {}
    sc = result.get("structuredContent") or {}

    assert sc.get("error") != "payment_required", (
        "the owner was told to pay for a store outage: %s" % sc)
    assert sc.get("error") == "whaleflow_store_unavailable", sc
    assert sc.get("owner_call") is True, sc
    assert sc.get("charged") is False, sc
    assert result.get("isError") is True, "a failed owner call must say it is an error"
    assert "nothing is charged" in str(sc.get("message", "")), sc.get("message")
    # The route answers a BUYER, so its own sentence says a payment was recorded and is not lost.
    # That sentence must not survive as the top-level message -- it is false for this caller --
    # but it is kept for the record rather than deleted.
    assert "route_message" in sc, "the route's own wording was dropped instead of kept"
    assert "payment is recorded" in sc["route_message"], sc["route_message"]
    assert rows == [], "an owner MCP call must not become a request_log row"
    assert sales == [], "an owner MCP call must not become a sale"


# ── the second challenge builder, which is not the paywall ───────────────────

def test_the_catalog_playground_does_not_charge_the_owner(client, monkeypatch, tmp_path):
    """THE OTHER PLACE A 402 IS BUILT, found by enumerating them rather than by being told.

    `/api/v1/agents/<id>/playground` raises its own challenge through
    `_catalog_x402_payment_required_response`, outside `_x402_paywall` -- so the owner bypass in the
    paywall never sees it, and an owner session testing his own catalogue was throttled as a
    stranger. *The same defect as `get_whale_flow`, in the one other spot that produces a 402 on its
    own; the search that found it is `status_code = 402` plus the three challenge builders.*
    """
    import main
    from integrations.catalog_store import CatalogStore

    monkeypatch.setattr(main, "catalog_store", CatalogStore(tmp_path / "catalog.db"))
    # The demo itself is not what this test is about; the gate in front of it is.
    monkeypatch.setattr(main, "_run_catalog_agent_demo",
                        lambda agent, text: {"echo": text})

    def playground(key=None):
        headers = _bearer(key) if key else {}
        return client.post("/api/v1/agents/demand-census/playground",
                           headers=headers, json={"input": "hello there"})

    first = playground()
    assert first.status_code == 200, first.status_code  # the free one is spent here

    second = playground()
    assert second.status_code == 402, (
        "the free playground request was not actually exhausted, so this test proves nothing")

    with_key = playground(OWNER_TEST_KEY)
    assert with_key.status_code != 402, (
        "the owner was asked to pay for his own catalogue's playground")
    assert with_key.status_code == 200, with_key.status_code
    assert with_key.get_json().get("access") == "owner_key", with_key.get_json().get("access")