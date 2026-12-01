"""Tests for the SLEEPING stdio bridge (scripts/mcp_stdio_bridge.py).

The bridge is deliberately not wired into any start command — it activates only
if Glama refuses a remote URL or if we ever want a Render-independent listing.
These tests keep it honest and ready:

* every payload must come from the REAL /mcp handler (no reimplementation),
* notifications and blank lines must never produce a frame,
* stdout stays protocol-only (one JSON line per request, nothing else),
* and the sleeping decision itself is asserted, so wiring it up is a conscious
  change rather than an accident.
"""

import importlib
import io
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture()
def client(monkeypatch, tmp_path):
    monkeypatch.setenv("ADMIN_API_TOKEN", "test-admin-token")
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.setenv("KRISTO_ALLOW_MOCK_PAYMENTS", "true")
    monkeypatch.delenv("STRIPE_API_KEY", raising=False)
    monkeypatch.delenv("STRIPE_WEBHOOK_SECRET", raising=False)
    import main
    from integrations.crm_store import CRMStore
    from integrations.stripe_checkout import StripeCheckoutService

    monkeypatch.setattr(main, "crm_store", CRMStore(tmp_path / "crm.db"))
    monkeypatch.setattr(main, "stripe_checkout", StripeCheckoutService())
    return main.app.test_client()


@pytest.fixture()
def bridge():
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    return importlib.import_module("scripts.mcp_stdio_bridge")


def _line(bridge, client, payload):
    # `public_base()` mirrors what `run()` does. Without it this helper would
    # exercise a path no real run takes and the endpoints would come back as
    # `http://localhost/...` — the defect that `test_the_tool_endpoints_are_not_
    # localhost` exists to catch, hidden inside the helper meant to find it.
    return bridge.handle_line(json.dumps(payload), client, bridge.public_base())


def test_initialize_reaches_the_real_handler(bridge, client):
    reply = _line(bridge, client, {
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": "2024-11-05"}})
    assert reply["jsonrpc"] == "2.0" and reply["id"] == 1
    assert reply["result"]["serverInfo"]["name"] == "kristo-intelligence"
    assert reply["result"]["protocolVersion"] == "2024-11-05"
    assert "tools" in reply["result"]["capabilities"]


def test_tools_list_advertises_the_paid_tools(bridge, client):
    reply = _line(bridge, client, {"jsonrpc": "2.0", "id": 2,
                                   "method": "tools/list"})
    tools = reply["result"]["tools"]
    assert {"get_market_stats", "get_onchain_sales", "get_bot_status"} <= {
        t["name"] for t in tools}
    for tool in tools:
        assert tool["x402"]["price_usdc"] > 0


def test_the_bridge_advertises_exactly_the_tools_the_app_serves(bridge, client):
    """EQUALITY, not a superset — and the difference is what let a drift hide.

    The assertion above is a superset check, so it kept passing while the app grew
    from three tools to eight. `Dockerfile.glama` said in its own comment that
    introspection returns "all 3 tools (get_market_stats, get_onchain_sales,
    get_bot_status)" long after that stopped being true, and a directory scores
    this server from the definitions it reads: **a stale count is a stale score.**

    The bridge FORWARDS to the real Flask app rather than holding a list, so the
    two cannot disagree by construction. That is an argument, and this is the
    measurement — the same rule the repository applies everywhere else.
    """
    from app.blueprints.discovery import _mcp_tools

    served = {tool["name"] for tool in
              _mcp_tools("https://kristo-intelligence-api.onrender.com")}
    reply = _line(bridge, client, {"jsonrpc": "2.0", "id": 20,
                                   "method": "tools/list"})
    advertised = {tool["name"] for tool in reply["result"]["tools"]}
    assert advertised == served, (
        "the bridge and the app disagree — only in the bridge: %s; only in the "
        "app: %s" % (sorted(advertised - served), sorted(served - advertised)))
    assert len(advertised) >= 8, (
        "the app serves fewer tools than the eight a directory was told about")


def test_the_tool_endpoints_are_not_localhost(bridge, client):
    """The defect the BUILT IMAGE showed, and reading the code did not.

    The bridge posts to `/mcp` through Flask's test client with no host, so the
    app builds each tool's `x402.endpoint` from a request that came from
    `localhost`. Running the built image returned

        http://localhost/api/stats      http://localhost/api/v1/demand-census

    for all eight tools — in the exact metadata a directory reads to decide
    whether the server works, and for a host no buyer can pay. `public_base()`
    reads `APP_PUBLIC_URL`, which the rest of the service already uses for its own
    public address, and falls back to the deployment the endpoints live on.
    """
    reply = _line(bridge, client, {"jsonrpc": "2.0", "id": 21,
                                   "method": "tools/list"})
    endpoints = [tool["x402"]["endpoint"]
                 for tool in reply["result"]["tools"]]
    assert endpoints, "no tool endpoints to check"
    offenders = [e for e in endpoints
                 if "localhost" in e or "127.0.0.1" in e or "0.0.0.0" in e]
    assert not offenders, (
        "these tool endpoints advertise a host nothing can pay: %s" % offenders)
    for endpoint in endpoints:
        assert endpoint.startswith("https://"), (
            "%s is not https, so a paying agent cannot use it" % endpoint)


def test_the_public_base_can_be_overridden_and_never_ends_with_a_slash(
        bridge, monkeypatch):
    """One knob, the same one the rest of the service uses."""
    monkeypatch.setenv("APP_PUBLIC_URL", "https://example.test/")
    assert bridge.public_base() == "https://example.test"
    monkeypatch.delenv("APP_PUBLIC_URL", raising=False)
    assert bridge.public_base() == bridge.DEFAULT_PUBLIC_BASE
    assert not bridge.public_base().endswith("/")


def test_tools_call_returns_x402_instructions_not_execution(bridge, client):
    reply = _line(bridge, client, {
        "jsonrpc": "2.0", "id": 3, "method": "tools/call",
        "params": {"name": "get_market_stats", "arguments": {}}})
    result = reply["result"]
    assert "x402" in result["content"][0]["text"]
    assert result["structuredContent"]["x402"]["endpoint"].endswith("/api/stats")


def test_unknown_method_is_answered_by_the_real_router(bridge, client):
    """A reimplementation would not know this code — the real router returns it."""
    reply = _line(bridge, client, {"jsonrpc": "2.0", "id": 4,
                                   "method": "bogus/method"})
    assert reply["error"]["code"] == -32601


def test_notifications_never_get_a_reply(bridge, client):
    assert bridge.handle_line(
        json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}),
        client) is None
    # A message without an id is a notification even with a normal method name.
    assert bridge.handle_line(json.dumps({"jsonrpc": "2.0",
                                          "method": "ping"}), client) is None


def test_blank_lines_are_ignored(bridge, client):
    assert bridge.handle_line("   \n", client) is None


def test_parse_error_envelope(bridge, client):
    reply = bridge.handle_line("not json at all", client)
    assert reply["error"]["code"] == -32700 and reply["id"] is None


def test_non_object_message_is_invalid_request(bridge, client):
    reply = bridge.handle_line("[1, 2, 3]", client)
    assert reply["error"]["code"] == -32600


def test_run_writes_exactly_one_line_per_request(bridge, client):
    stream = io.StringIO()
    payload = "\n".join([
        json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize"}),
        json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}),
        "",
        json.dumps({"jsonrpc": "2.0", "id": 2, "method": "ping"}),
        json.dumps({"jsonrpc": "2.0", "id": 3, "method": "tools/list"}),
        "   ",
    ]) + "\n"
    rc = bridge.run(in_stream=io.StringIO(payload), out_stream=stream,
                    client=client)
    assert rc == 0
    lines = [ln for ln in stream.getvalue().splitlines() if ln.strip()]
    assert len(lines) == 3
    assert [json.loads(ln)["id"] for ln in lines] == [1, 2, 3]


def test_importing_the_bridge_does_not_hijack_stdout(bridge, client):
    """The fd duplication must stay lazy: tests (and imports) keep stdout."""
    bridge.run(in_stream=io.StringIO(""), out_stream=io.StringIO(), client=client)
    assert bridge._PROTOCOL_OUT is None


def test_bridge_is_not_wired_into_any_start_command():
    """SLEEPING ASSET: wiring it into a CMD must be a deliberate change."""
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    procfile = (ROOT / "Procfile").read_text(encoding="utf-8")
    assert "mcp_stdio_bridge" not in dockerfile
    assert "mcp_stdio_bridge" not in procfile
    # …and the HTTP entrypoints are the ones actually declared.
    assert "main:app" in dockerfile and "main:app" in procfile
