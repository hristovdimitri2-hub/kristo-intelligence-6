"""Guards for the SECOND settlement rail: Arc, added 29.12.2026 with owner approval.

WHAT THESE TESTS ARE PROTECTING, in one sentence: **the envelope is where every
dollar this service has ever earned is decided, and a second rail was added to it
at the end of a long day.**

So the properties are not "Arc works" but the four things that make adding a rail
safe at all:

1. **The Base entry is byte-identical to what it was before Arc existed.** *A test
   that compares the whole first entry against a literal is worth more than one
   that checks a field: it refuses any edit that reaches the entry a Base buyer
   sees, including one made while thinking about something else.*
2. **A second entry may exist, and it must agree with the first on price and
   receiver.** *One route, two prices is a defect however it is spelled.*
3. **The Arc entry's EIP-712 domain matches ITS asset, never Base's.** *The
   facilitator refuses a crossed pair before it reads the chain, and Base USDC is
   named `USD Coin` while Arc's is `USDC`.*
4. **The rail can be switched off in one place and everything follows** — the
   envelope stops offering it, and the settle side stops claiming it.
5. **A refusal is provable.** *An Arc settlement that the facilitator does not
   confirm must return no transaction hash: a rail that reports optimism is a
   service that gives data away for free.*

Nothing here touches the network: the facilitator is replaced by a fake, and every
assertion is about our own code and our own envelope.
"""
from __future__ import annotations

import os
import pathlib
import sys

# BEFORE `main` IS IMPORTED, because main.py starts its background threads on
# import and a test module must not leave a producer running — see tests/conftest.py.
os.environ.setdefault("KRISTO_DISABLE_BACKGROUND_THREADS", "true")

import pytest  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import config  # noqa: E402
import main  # noqa: E402
from services import connectors  # noqa: E402

#: The Base entry EXACTLY as it was published before Arc existed. If this literal
#: has to change, the change is to what a Base buyer is offered and must be a
#: deliberate decision with its own reason — which is what this constant is for.
BASE_ENTRY_BEFORE_ARC = {
    "scheme": "exact",
    "network": "eip155:8453",
    "amount": "5000",
    "payTo": config.get_base_fee_receiver(),
    "asset": "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",
    "maxTimeoutSeconds": 60,
    "extra": {"name": "USD Coin", "version": "2"},
}


def _challenge(endpoint="/api/sales"):
    """The envelope as it is actually built, without a store or a live request.

    `_x402_challenge_core` needs `request.host_url`, so a request context is the
    smallest honest way to call it — and calling the builder directly is stricter
    than fetching the route, because it is the same function the route calls.
    """
    price = float(main.X402_PRICE_MAP[endpoint])
    with main.app.test_request_context(endpoint):
        accepts, _resource, _ext = main._x402_challenge_core(endpoint, price)
    return main, accepts


def test_the_base_entry_is_byte_identical_to_what_it_was_before_arc():
    """Property 1, and the reason a second rail was safe to add at all."""
    main, accepts = _challenge()
    expected = dict(BASE_ENTRY_BEFORE_ARC)
    expected["payTo"] = main.X402_RECEIVER_ADDRESS
    # The price of /api/sales comes from the map, not from this literal.
    expected["amount"] = str(int(round(float(main.X402_PRICE_MAP["/api/sales"])
                                       * 1_000_000)))
    assert accepts[0] == expected


def test_the_second_entry_is_arc_and_agrees_on_price_and_receiver():
    """Property 2: two rails, one route, one price, one address."""
    _main, accepts = _challenge()
    assert len(accepts) == 2, "Arc should ride behind Base in accepts[]"
    base, arc = accepts
    assert arc["network"] == config.ARC_NETWORK == "eip155:5042"
    assert arc["scheme"] == base["scheme"]
    assert arc["amount"] == base["amount"]
    assert arc["payTo"] == base["payTo"]
    assert arc["maxTimeoutSeconds"] == base["maxTimeoutSeconds"]


def test_the_arc_domain_matches_its_own_asset_and_never_bases():
    """Property 3: `USD Coin` on Base, `USDC` on Arc — a crossed pair is refused."""
    _main, accepts = _challenge()
    base, arc = accepts
    assert arc["asset"] == config.ARC_USDC_CONTRACT
    assert arc["asset"] != base["asset"]
    assert arc["extra"] == {"name": "USDC", "version": "2"}
    assert base["extra"] == {"name": "USD Coin", "version": "2"}
    assert arc["extra"] != base["extra"], (
        "the two domains must never be shared: the facilitator refuses a "
        "crossed asset/domain pair before it reads the chain")


def test_the_rail_leaves_the_envelope_when_it_is_switched_off(monkeypatch):
    """Property 4: one variable, and the offer disappears rather than going stale."""
    monkeypatch.setenv("X402_ARC_ENABLED", "0")
    _main, accepts = _challenge()
    assert len(accepts) == 1
    assert accepts[0]["network"] == "eip155:8453"


def test_a_payload_naming_arc_is_verified_against_arc_not_base():
    """The defect a hardcoded chain would have caused, in one line.

    `precheck_payment_payload` compared the buyer's network against the literal
    `eip155:8453` until this rail existed. **An Arc payment, correctly signed over
    the Arc domain, would have been refused with `network mismatch` — a refusal
    that names the buyer as the thing that is wrong.**
    """
    requirements = {"scheme": "exact", "network": config.ARC_NETWORK,
                    "amount": "5000", "payTo": config.get_base_fee_receiver(),
                    "asset": config.ARC_USDC_CONTRACT,
                    "extra": dict(config.ARC_TOKEN_DOMAIN_EXTRA),
                    "extra_name": "USDC", "extra_version": "2"}
    payload = {"x402Version": 2,
               "accepted": {"scheme": "exact", "network": config.ARC_NETWORK,
                            "amount": "5000", "asset": config.ARC_USDC_CONTRACT,
                            "payTo": config.get_base_fee_receiver(),
                            "extra": {"name": "USDC", "version": "2"}},
               "payload": {"signature": "0xdeadbeef",
                           "authorization": {"from": "0x" + "11" * 20,
                                             "to": config.get_base_fee_receiver(),
                                             "value": "5000",
                                             "validAfter": "0",
                                             "validBefore": "99999999999"}}}
    problems = connectors.precheck_payment_payload(payload, requirements)
    assert not any("network mismatch" in p for p in problems), problems


def test_a_base_payload_is_still_refused_when_it_claims_arc():
    """The other direction, so the check did not simply stop checking."""
    requirements = {"scheme": "exact", "network": "eip155:8453",
                    "amount": "5000", "payTo": config.get_base_fee_receiver(),
                    "asset": "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",
                    "extra": {"name": "USD Coin", "version": "2"},
                    "extra_name": "USD Coin", "extra_version": "2"}
    payload = {"x402Version": 2,
               "accepted": {"scheme": "exact", "network": config.ARC_NETWORK,
                            "amount": "5000",
                            "asset": "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",
                            "payTo": config.get_base_fee_receiver(),
                            "extra": {"name": "USD Coin", "version": "2"}},
               "payload": {"signature": "0xdeadbeef",
                           "authorization": {"from": "0x" + "11" * 20,
                                             "to": config.get_base_fee_receiver(),
                                             "value": "5000",
                                             "validAfter": "0",
                                             "validBefore": "99999999999"}}}
    problems = connectors.precheck_payment_payload(payload, requirements)
    assert any("network mismatch" in p for p in problems), problems


def test_only_the_seven_documented_fields_go_to_the_arc_facilitator():
    """The 16.11 lesson applied before the defect: our helper keys stop facilitators.

    Two of our own keys once made a facilitator index nothing while the settlement
    succeeded, so an unknown field is a refusal rather than a silent omission. For
    a facilitator whose published example is seven keys, send seven.
    """
    requirements = {"scheme": "exact", "network": config.ARC_NETWORK,
                    "amount": "5000", "payTo": config.get_base_fee_receiver(),
                    "asset": config.ARC_USDC_CONTRACT,
                    "extra": dict(config.ARC_TOKEN_DOMAIN_EXTRA),
                    "extra_name": "USDC", "extra_version": "2",
                    "resource": "https://example.test/api",
                    "resource_object": {"url": "https://example.test/api"},
                    "description": "x", "mimeType": "application/json"}
    sent = connectors.arc_requirements(requirements)
    documented = {"scheme", "network", "asset", "amount", "payTo",
                  "maxTimeoutSeconds", "extra"}
    assert set(sent) <= documented, set(sent) - documented
    assert set(sent) == {"scheme", "network", "asset", "amount", "payTo", "extra"}
    assert "extra_name" not in sent
    assert "extra_version" not in sent
    assert "resource_object" not in sent
    assert "resource" not in sent
    assert sent["extra"] == {"name": "USDC", "version": "2"}


def test_a_facilitator_that_does_not_confirm_returns_no_transaction(monkeypatch):
    """Property 5: the refusal is provable, and it is the default."""
    def fake_post(base_url, endpoint, body, token=None):
        return 200, {"success": False, "errorReason": "invalid_transaction_state"}, "", {}

    monkeypatch.setattr(connectors, "_facilitator_post", fake_post)
    tx, detail, receipt = connectors.settle_arc_payment(
        {"x402Version": 2}, {"network": config.ARC_NETWORK})
    assert tx is None
    assert "invalid_transaction_state" in detail
    assert receipt is None


def test_a_facilitator_that_confirms_returns_the_transaction(monkeypatch):
    def fake_post(base_url, endpoint, body, token=None):
        return 200, {"success": True, "transaction": "0x" + "ab" * 32}, "", {}

    monkeypatch.setattr(connectors, "_facilitator_post", fake_post)
    tx, detail, _receipt = connectors.settle_arc_payment(
        {"x402Version": 2}, {"network": config.ARC_NETWORK})
    assert tx == "0x" + "ab" * 32
    assert detail == "settled_arc"


def test_a_confirmed_settle_without_a_hash_is_still_a_refusal(monkeypatch):
    """`success: true` is not a payment. A rail that read it as one would serve
    data for nothing, and the row it wrote would name no transaction."""
    def fake_post(base_url, endpoint, body, token=None):
        return 200, {"success": True, "transaction": None}, "", {}

    monkeypatch.setattr(connectors, "_facilitator_post", fake_post)
    tx, detail, _receipt = connectors.settle_arc_payment(
        {"x402Version": 2}, {"network": config.ARC_NETWORK})
    assert tx is None
    assert "without_transaction" in detail


def test_the_arc_rail_is_never_asked_for_on_a_base_payment():
    """The switch is the requirement, so Base cannot be diverted by Arc existing."""
    assert connectors.arc_rail_requested({"network": config.ARC_NETWORK})
    assert not connectors.arc_rail_requested({"network": "eip155:8453"})
    assert not connectors.arc_rail_requested({})
    assert not connectors.arc_rail_requested(None)


def test_the_endpoint_the_settle_path_calls_is_the_published_facilitator():
    """If this drifts, settlements go somewhere else and nothing says so."""
    assert config.ARC_FACILITATOR_URL == "https://x402.arclight.finance"
    assert connectors.ARC_FACILITATOR_URL == config.ARC_FACILITATOR_URL
    assert connectors.ARC_NETWORK == config.ARC_NETWORK


@pytest.mark.parametrize("value,expected", [
    ("1", True), ("true", True), ("on", True), ("", False), ("0", False),
    ("false", False), ("no", False), ("off", False),
])
def test_one_variable_decides_and_it_is_read_the_same_way_everywhere(
        monkeypatch, value, expected):
    monkeypatch.setenv("X402_ARC_ENABLED", value)
    assert config.arc_enabled() is expected
    assert main.x402_arc_enabled() is expected
