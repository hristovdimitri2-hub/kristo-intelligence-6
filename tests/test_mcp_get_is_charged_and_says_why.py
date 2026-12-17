"""GET /mcp is charged, POST /mcp is free, and the answer now says which and why.

WHY THIS EXISTS. Measured 17.12.2026 from the buyer's position: `GET /mcp` answers 402
for $0.005 and `POST /mcp` beside it answers 200 with the full tool list. An agent
probing with GET -- the default first move, and the one the buyer used -- is asked to
pay for a document that the POST hands over for nothing, and no surface said so.

TIER 2.5 of the task list asked for "either both charged or neither, and the reason
recorded". The reason, read from `main.py:517-522` and the transport's own contract:

  * GET must answer 402, because Coinbase's validator requires a bare GET of an
    INDEXED resource to challenge, and the eight `/mcp#tool#tool` Bazaar rows are
    indexed against this exact URL. Making GET free would break the listing.
  * POST must answer a TOOL RESULT rather than a 402, because it IS the MCP
    transport: a client that cannot complete a handshake cannot call anything.

Neither is a pricing decision, so "make them match" is the wrong fix and would break
one of the two. The defect was that a buyer could not TELL, so the rule is asserted in
the document itself.

These tests pin both halves: the rule is published, AND the protocol behaviour that
makes the rule necessary is still intact.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DISCOVERY = os.path.join(REPO, "app", "blueprints", "discovery.py")


def mcp_document():
    """The document, fetched the way a buyer can fetch it for nothing.

    NOTE, and it is the whole point of these tests: a plain `GET /mcp` through the
    test client answers **402**, because the route is charged -- that is the behaviour
    under test, not an obstacle. So the document's own content is read from the view
    function directly, and the charge is asserted separately below.
    """
    from app.blueprints import discovery
    with main.app.test_request_context("/mcp"):
        return discovery.mcp_info().get_json()


def test_the_mcp_document_states_the_charging_rule():
    doc = mcp_document()
    assert "charging" in doc, (
        "GET /mcp charges $0.005 and says nothing about why, while POST /mcp beside "
        "it is free; a buyer cannot tell which method to use")
    ch = doc["charging"]
    for key in ("GET /mcp", "POST /mcp", "how_to_use_both", "tools"):
        assert key in ch, "the charging block does not explain %r" % key
    assert "402" in ch["GET /mcp"], (
        "the GET half does not name the validator requirement that forces the charge")
    assert "free" in ch["POST /mcp"].lower(), (
        "the POST half does not say it is free, which is the half a buyer needs")


def test_the_get_half_really_is_charged():
    """The behaviour the document explains. If this ever goes free, the doc lies."""
    resp = main.app.test_client().get("/mcp")
    assert resp.status_code == 402, (
        "GET /mcp answered %d; the document says it is charged and Coinbase's "
        "validator requires the challenge" % resp.status_code)
    header = resp.headers.get("PAYMENT-REQUIRED") or resp.headers.get("payment-required")
    assert header, "a 402 without PAYMENT-REQUIRED is not a challenge"


def test_the_transport_is_still_free_by_method_but_not_by_tool():
    """The assertion that stops the fix from breaking the protocol.

    "Make them match" is the tempting wrong answer: charging POST would make every MCP
    client fail at handshake, and freeing GET would drop the Bazaar rows that make the
    tools discoverable. So POST must stay free at the TRANSPORT level while the TOOLS
    it lists remain priced -- and the document has to say both.
    """
    doc = mcp_document()
    assert "tools being free" in doc["charging"]["tools"], (
        "the document does not separate the free transport from the paid tools, "
        "which is the distinction a buyer would otherwise get wrong")

    # And the transport really is free: an unpaid tools/list must be a TOOL RESULT.
    resp = main.app.test_client().post(
        "/mcp", json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    assert resp.status_code == 200, (
        "POST /mcp answered %d; an unpaid MCP handshake must receive a tool result, "
        "not a challenge, or no MCP client can start" % resp.status_code)
    assert (resp.get_json() or {}).get("result", {}).get("tools"), (
        "POST /mcp answered 200 without a tools list")


def test_the_get_charge_is_deliberate_and_named_in_the_source():
    """A reader of the code must find the reason where the charge is decided.

    The assertions match on a phrase rather than a line, because the source wraps
    comments at 100 columns and a comment marker sits between any two long words --
    the first version of this test asserted unwrapped text and failed on our own
    line wrapping, which is a test measuring the formatter instead of the code.
    """
    src = open(os.path.join(REPO, "main.py"), encoding="utf-8").read()
    disc = open(DISCOVERY, encoding="utf-8").read()
    assert "/mcp" in main.X402_PRICE_MAP, "GET /mcp must stay priced"
    assert "/mcp" in main.X402_PAID_ENDPOINTS, "GET /mcp must stay charged"

    def prose(text):
        """The source with comment markers and newlines flattened to spaces."""
        return " ".join(text.replace("#", " ").split())

    code = prose(src)
    assert "Coinbase's validator requires a bare GET of an indexed resource" in code, (
        "the reason GET is charged is no longer recorded beside the charge")
    assert "the MCP transport must keep answering an unpaid tool call with a tool result" in code, (
        "the reason POST is free is no longer recorded beside the charge")
    assert "an agent probing with GET" in prose(disc), (
        "the reason the charging block exists is no longer recorded beside it")
