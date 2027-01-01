"""The Router's key opens one door: the tools we sell there, and nothing else.

Glama Router charges its own buyers out of their Glama balance and pays us 80% monthly, and it sends
`X-Glama-Key` with every call a buyer pays for. Its own requirement, from its seller instructions:

    Have the tools you sell check for it … Refuse the call if they differ, if the header is missing, or if
    GLAMA_KEY is not set. Refuse with a tool error (isError: true), never with an ordinary result.

**THE LEGS PINNED HERE, and each one is a way this could go wrong quietly:**

* a sold tool without the key is REFUSED, as a tool error, in Glama's own words — *not* told to pay;
* the same tool with a wrong key is refused identically, and with the key unset it refuses even when a
  header arrives;
* with the right key it is SERVED, and the call settles nothing: not a sale, not a charge, and it is
  labelled `glama` in the ledger so Router traffic is never mixed with traffic that came directly;
* a tool we do NOT sell is untouched — it still answers the x402 challenge it always did;
* `tools/list` still shows everything to everyone, without a key;
* and with nothing on sale the whole mechanism is inert, because a bound that starts refusing tools the
  day it ships is worse than no bound at all.

The keys here are TEST FIXTURES and never real credentials.

**AND THE FIXTURE'S SHAPE IS DELIBERATE: do not "improve" it into something that looks like a real token.**
The first version was `"glama-test-key-01-01-2027"` — *a dashed, token-shaped string* — and **gitleaks failed
the `Secret scan` job on it**, because a secret scanner cannot know that a value is a fixture: `generic-api-key`
matches an identifier containing `KEY` next to a long dashed value. *Measured locally, 01.01.2027: `"test-key"`,
`"not-a-real-router-key"` and `"x" * 24` all pass; anything shaped like a credential does not.*
"""

import json

import pytest

from app.blueprints import discovery

ROUTER_TEST_KEY = "not-a-real-router-key"
SOLD_TOOL = "get_trading_signal"
UNSOLD_TOOL = "get_bot_status"


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("ADMIN_API_TOKEN", "test-admin-token")
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv("GLAMA_KEY", ROUTER_TEST_KEY)
    # The sold set is a module constant read at import, so the fixture sets it where the code reads it.
    monkeypatch.setattr(discovery, "GLAMA_SOLD_TOOLS", frozenset({SOLD_TOOL}))
    import main
    main._free_tier_usage.clear()
    main._free_tier_usage["127.0.0.1"] = 999        # so a served call is served by the KEY, not the tier
    yield main.app.test_client()
    main._free_tier_usage.clear()


def _router(key=ROUTER_TEST_KEY):
    return {"X-Glama-Key": key}


def _call(client, tool, headers=None):
    response = client.post("/mcp", headers=headers or {}, json={
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": tool, "arguments": {}}})
    envelope = response.get_json() or {}
    return response, (envelope.get("result") or {})


def _spy_counters(monkeypatch):
    import main
    rows, sales = [], []
    monkeypatch.setattr(main.dashboard_db, "record_request", lambda **kw: rows.append(kw))
    monkeypatch.setattr(main, "_record_real_sale", lambda *a, **k: sales.append(a))
    return rows, sales


# ── the refusal ──────────────────────────────────────────────────────────────

def test_a_sold_tool_without_the_key_is_refused_as_a_tool_error(client):
    """Glama's exact shape: `isError: true`, its own words, the tool's name at the end."""
    response, result = _call(client, SOLD_TOOL)

    assert response.status_code == 200, (
        "the MCP transport must answer 200 with a tool error, not an HTTP 402: %s" % response.status_code)
    assert result.get("isError") is True, result
    text = (result.get("content") or [{}])[0].get("text", "")
    assert text.startswith("This tool is paid per call. Get it at "), text
    assert text.endswith(SOLD_TOOL), (
        "the refusal must end with the name of the tool it refused: %r" % text)
    assert "/tools/" in text, text
    structured = result.get("structuredContent") or {}
    assert structured.get("error") != "payment_required", (
        "a sold tool told a keyless caller to pay us, which is the double charge this exists to stop")


def test_a_sold_tool_with_the_wrong_key_is_refused_the_same_way(client):
    _response, result = _call(client, SOLD_TOOL, _router("not-the-router-key"))
    assert result.get("isError") is True, result
    assert "This tool is paid per call" in (result.get("content") or [{}])[0].get("text", "")


def test_an_unset_key_refuses_even_when_a_header_arrives(client, monkeypatch):
    """Glama's requirement is explicit: if `GLAMA_KEY` is not set, the tool refuses."""
    monkeypatch.delenv("GLAMA_KEY", raising=False)
    _response, result = _call(client, SOLD_TOOL, _router("anything-at-all"))
    assert result.get("isError") is True, result
    assert "This tool is paid per call" in (result.get("content") or [{}])[0].get("text", "")


# ── the door it opens ────────────────────────────────────────────────────────

def test_a_sold_tool_with_the_key_is_served_and_charges_nothing(client, monkeypatch):
    """Served, not billed: no challenge, no sale, and the call says whose it was."""
    rows, sales = _spy_counters(monkeypatch)

    response, result = _call(client, SOLD_TOOL, _router())

    assert response.status_code == 200, response.status_code
    structured = result.get("structuredContent") or {}
    text = (result.get("content") or [{}])[0].get("text", "")
    assert "This tool is paid per call" not in text, (
        "the Router's own call was refused by our own guard, so the key opens nothing: %r" % text[:120])
    assert structured.get("error") != "payment_required", (
        "the Router's own call was told to pay us: %s" % structured)
    assert response.headers.get("PAYMENT-REQUIRED") is None, "a challenge leaked to the Router"
    assert sales == [], "a Router call must never be recorded as one of our sales"
    assert rows, "a Router call IS demand and must reach the ledger — with its own label"
    assert rows[-1].get("source") == "glama", (
        "Router traffic has to be its own labelled number, never mixed with calls that came directly: %s"
        % rows[-1])


def test_a_router_call_carries_no_payment_expectation_of_ours(client, monkeypatch):
    """The sentence a buyer reads must not promise a payment we did not take.

    *Modelled on the owner-key test that reproduced the 22.12 defect exactly:* the route answers its own
    error (503 `whaleflow_store_unavailable`) and the MCP result must carry THAT, with the Router named —
    not a `payment_required` challenge, which would turn a data problem into a fictional bill.
    """
    import main

    monkeypatch.setattr(discovery, "GLAMA_SOLD_TOOLS", frozenset({"get_whale_flow"}))

    def broken(**kwargs):
        raise RuntimeError("store is down, as it is on the live service today")

    monkeypatch.setattr(main.dashboard_db, "whaleflow_summary", broken)

    _response, result = _call(client, "get_whale_flow", _router())
    structured = result.get("structuredContent") or {}

    assert structured.get("error") != "payment_required", structured
    assert structured.get("charged") is False, structured
    assert structured.get("routed_by") == "glama", (
        "the answer must name the Router rather than claim the owner's key was accepted: %s" % structured)
    assert "Glama Router" in str(structured.get("message", "")), structured.get("message")


# ── and the doors it does not touch ──────────────────────────────────────────

def test_a_tool_we_do_not_sell_is_untouched(client):
    """It still answers the x402 challenge, for a caller with or without the Router's key."""
    _response, result = _call(client, UNSOLD_TOOL)
    structured = result.get("structuredContent") or {}
    assert structured.get("error") == "payment_required", structured

    _response, result = _call(client, UNSOLD_TOOL, _router())
    structured = result.get("structuredContent") or {}
    assert structured.get("error") != "payment_required", (
        "the Router's key did not open a door it is allowed to open: %s" % structured)


def test_tools_list_still_shows_everything_to_everyone(client):
    """Glama's instruction: `tools/list` shows all tools to everyone, without the key."""
    response = client.post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    names = [t.get("name") for t in ((response.get_json() or {}).get("result") or {}).get("tools", [])]

    assert SOLD_TOOL in names and UNSOLD_TOOL in names, names
    assert len(names) >= 8, "the tool list shrank: %s" % names


def test_with_nothing_on_sale_the_mechanism_is_inert(client, monkeypatch):
    """THE DEFAULT MUST NOT REFUSE ANYTHING.

    *An empty sold set means we sell nothing there, so nothing may start asking for a key* — otherwise the
    day this code shipped would be the day a working tool started refusing its own payers.
    """
    monkeypatch.setattr(discovery, "GLAMA_SOLD_TOOLS", frozenset())

    _response, result = _call(client, SOLD_TOOL)

    # *The unpaid challenge is itself delivered with `isError: true`* — that is the MCP spec's shape for a
    # priced tool, so the difference between "refused by the Router's rule" and "asked to pay" is the
    # CONTENT, not the flag. **A test that asserted on the flag here would have been testing the wrong
    # thing and passing for it.**
    structured = result.get("structuredContent") or {}
    assert structured.get("error") == "payment_required", (
        "with nothing on sale the tool must behave exactly as before: %s" % structured)
    text = (result.get("content") or [{}])[0].get("text", "")
    assert "This tool is paid per call" not in text, (
        "the Router's refusal leaked in while nothing was on sale: %r" % text[:120])


# ── the key itself ───────────────────────────────────────────────────────────

def test_the_key_is_never_echoed_and_never_reaches_a_log(client, monkeypatch, caplog):
    """A credential that appears in a response, a log line or a ledger row is a leaked credential."""
    rows, _sales = _spy_counters(monkeypatch)

    with caplog.at_level("DEBUG"):
        response, result = _call(client, SOLD_TOOL, _router())

    assert ROUTER_TEST_KEY not in response.get_data(as_text=True), "the key was echoed to the caller"
    assert ROUTER_TEST_KEY not in caplog.text, "the key reached a log line"
    assert all(ROUTER_TEST_KEY not in json.dumps(row) for row in rows), (
        "the key reached the request ledger")


def test_the_http_rail_honours_the_same_key(client, monkeypatch):
    """The Router may call the plain API too, and it must be served without settling."""
    import main
    rows, sales = _spy_counters(monkeypatch)

    response = client.get("/api/bot-status", headers=_router())

    assert response.status_code == 200, response.status_code
    assert response.headers.get("PAYMENT-REQUIRED") is None, "a challenge leaked to the Router"
    assert sales == [], "an HTTP call from the Router settled something"
    assert rows[-1].get("source") == "glama", rows[-1]
