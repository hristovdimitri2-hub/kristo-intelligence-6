"""The standard client must always be able to pay.

THE RULE, AND WHERE IT CAME FROM. On 11.12.2026 `@MagaShawn` described a real gap in x402 on Base: an
agent that owes three sellers has **one field for the payment and one for the recipient**, so a client
that speaks only the standard `exact` scheme pays everything to one address and the other two get
nothing. Their fix is an extension — one signature, up to nine recipients — and the part worth copying
is how they publish it:

    "Splits are standard on Solana via @x402. On Base this is our extension, listed BESIDE A PLAIN
     EXACT ENTRY so a standard-only client skips it."

**So the rule this file pins is not about splits at all: whatever we add to `accepts`, a client that
understands only the standard must always find an entry it can pay.** *A payment endpoint that requires
an extension is a payment endpoint that refuses every client which has not adopted it yet — which, on
the evidence of our own refusal log, is most of them.*
"""

import pytest


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("KRISTO_DEMO_SURFACES", raising=False)
    import main

    return main, main.app.test_client()


#: Keys a standard `exact` entry may carry. Anything outside this set is an extension by definition,
#: and an entry carrying one is not the entry a standard-only client can use.
STANDARD_KEYS = {
    "scheme", "network", "maxTimeoutSeconds", "extra", "asset", "payTo", "amount",
    "resource", "description", "mimeType", "maxAmountRequired",
}

#: One paid route per shape: a cheap one, the expensive one, and the MCP surface.
ROUTES = ("/api/stats", "/api/v1/verify-seller", "/api/arb/opportunities")


def test_every_paid_route_offers_a_plain_exact_entry(client):
    """At least one entry per challenge must be usable by a standard-only client.

    Not "the first entry" and not "every entry" — **at least one**, which is exactly the guarantee the
    split-payment extension preserves and the one a standard client depends on.
    """
    _, http = client
    for route in ROUTES:
        response = http.get(route)
        assert response.status_code == 402, "%s did not answer 402" % route
        body = response.get_json()
        accepts = body.get("accepts") or []
        assert accepts, "%s published an empty accepts array" % route

        plain = [entry for entry in accepts
                 if entry.get("scheme") == "exact" and not (set(entry) - STANDARD_KEYS)]
        assert plain, (
            "%s publishes no plain exact entry, so a client that speaks only the standard cannot pay "
            "it; entries were: %s" % (route, [sorted(entry) for entry in accepts]))
        assert len(plain) == len(accepts) or len(accepts) > 1, (
            "%s has a second entry that is not accompanied by a plain one" % route)


def test_the_plain_entry_carries_the_fields_a_client_needs(client):
    """A standard entry with a missing field is not usable either — the four that matter are checked.

    `amount` in atomic units, the `asset`, the `payTo`, and the `extra` domain: **the four things our
    own refusal log shows clients getting wrong**, so they are the four this guard insists on.
    """
    _, http = client
    response = http.get("/api/stats")
    assert response.status_code == 402
    entry = (response.get_json().get("accepts") or [{}])[0]

    for field in ("scheme", "network", "asset", "payTo", "amount", "maxTimeoutSeconds", "extra"):
        assert field in entry, "the standard entry is missing %r" % field
    assert entry["scheme"] == "exact"
    assert str(entry["amount"]).isdigit(), "amount must be atomic units as a string: %r" % entry["amount"]
    assert entry["extra"].get("name") and entry["extra"].get("version"), (
        "the EIP-712 domain must travel with the challenge: %r" % entry["extra"])
