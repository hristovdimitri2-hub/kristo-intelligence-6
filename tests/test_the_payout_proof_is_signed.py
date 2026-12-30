"""Guards for the x402 payout proof, and the one that matters is cryptographic.

WHAT THE PROOF IS FOR, in the draft's words: *a 402 names the `payTo` address and the client has no
independent way to know it belongs to the seller — if the response is rewritten in transit or on a
compromised server, the agent pays someone else.* `x402payto1` fixes that by having the seller publish
its address, signed by the address's own wallet, somewhere the HTTP response cannot reach.

WHAT THESE TESTS PROTECT, in order of how much they would cost to get wrong:

1. **The signature verifies, rebuilt from what the endpoint actually serves.** Not from a constant, not
   from a copy in this file: the test fetches the route, takes `domain`, `address` and `issued` out of
   the response, rebuilds section 4's message, and recovers the signer with `eth_account`. *A re-typed
   message or a lowercased address in the wrong place produces a signature that verifies nowhere, and
   this is the only check that notices.*
2. **The address is the receiver we actually use**, taken from `main.X402_RECEIVER_ADDRESS` rather than
   from a literal, so a rotation that forgets this file fails here.
3. **`domain` equals the host it is served from** — the spec makes a file naming another host
   `malformed`, and the whole point is that one file covers exactly one host.
4. **The path is FREE.** A proof behind a paywall is not a proof: a verifier that receives 402 has
   learned "no proof published", which is the outcome that makes a hijacked `payTo` look honest.
5. **No redirect and no pagination** — the draft says verifiers MUST NOT follow redirects and SHOULD
   read at most 64 KB and 20 entries.
6. **The file is bound to the production host, and says so elsewhere.** Serving the signature under a
   different host would hand a verifier a proof that cannot verify; the route answers with an empty
   list and a `note` instead, and the test asserts that too.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys

# BEFORE `main` IS IMPORTED: main.py starts background threads on import.
os.environ.setdefault("KRISTO_DISABLE_BACKGROUND_THREADS", "true")

import pytest  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import main  # noqa: E402
from app.blueprints import discovery  # noqa: E402

PROOF_PATH = "/.well-known/x402-payto.json"


@pytest.fixture()
def client():
    main.app.config["TESTING"] = True
    return main.app.test_client()


def test_the_path_is_free_because_a_proof_behind_a_paywall_is_not_a_proof(client):
    """Property 4, and it is the one that would look like success from inside."""
    assert PROOF_PATH in main.X402_FREE_ENDPOINTS
    response = client.get(PROOF_PATH)
    assert response.status_code == 200, response.status_code


def test_the_signature_verifies_when_rebuilt_from_what_is_served(client):
    """Property 1: the only check that notices a re-typed message or a moved field."""
    from eth_account import Account
    from eth_account.messages import encode_defunct

    served = client.get(PROOF_PATH, base_url="https://%s" % discovery.X402_PAYTO_PROOF_DOMAIN)
    doc = served.get_json()
    entry = doc["payTo"][0]

    message = discovery.x402_payto_proof_message(
        doc["domain"], entry["address"], entry["issued"])
    recovered = Account.recover_message(encode_defunct(text=message),
                                        signature=entry["signature"])
    assert recovered.lower() == entry["address"].lower(), (
        "the published signature does not recover to the published address; the message, the "
        "address or the signature has been changed since it was signed")


def test_the_published_message_is_the_one_the_spec_fixes():
    """Section 4's text, exactly — a different text is a different signature."""
    message = discovery.x402_payto_proof_message(
        discovery.X402_PAYTO_PROOF_DOMAIN, main.X402_RECEIVER_ADDRESS,
        discovery.X402_PAYTO_PROOF_ISSUED)
    assert message == (
        "x402 payout verification\n"
        "\n"
        "Domain: kristo-intelligence-api.onrender.com\n"
        "Pay-to: %s\n"
        "Issued: %s" % (main.X402_RECEIVER_ADDRESS.lower(),
                        discovery.X402_PAYTO_PROOF_ISSUED))
    assert not message.endswith("\n"), "the spec says no trailing newline"
    # Unscoped proofs carry no Network: line; adding one changes the signed text.
    assert "Network:" not in message


def test_the_proof_names_the_receiver_we_actually_use(client):
    """Property 2: read from main, never a literal, so a rotation cannot silently orphan it."""
    doc = client.get(PROOF_PATH,
                     base_url="https://%s" % discovery.X402_PAYTO_PROOF_DOMAIN).get_json()
    assert doc["payTo"][0]["address"] == main.X402_RECEIVER_ADDRESS


def test_the_domain_field_is_the_host_it_is_served_from(client):
    """Property 3: a file naming another host is `malformed` to a verifier."""
    doc = client.get(PROOF_PATH,
                     base_url="https://%s" % discovery.X402_PAYTO_PROOF_DOMAIN).get_json()
    assert doc["domain"] == discovery.X402_PAYTO_PROOF_DOMAIN
    assert doc["version"] == 1


def test_the_file_stays_inside_the_limits_the_draft_sets(client):
    """Property 5: no redirect, small body, one entry."""
    response = client.get(PROOF_PATH,
                          base_url="https://%s" % discovery.X402_PAYTO_PROOF_DOMAIN)
    assert response.status_code == 200
    assert not response.headers.get("Location")
    assert len(response.data) < 64 * 1024
    assert len(response.get_json()["payTo"]) <= 20


def test_another_host_gets_no_proof_rather_than_one_that_cannot_verify(client):
    """Property 6: the signature is bound to one host, so the file is honest elsewhere."""
    doc = client.get(PROOF_PATH, base_url="https://some-other-host.example").get_json()
    assert doc["payTo"] == []
    assert "does not verify" in doc["note"]
    assert doc["domain"] == "some-other-host.example"


def test_the_signing_script_and_the_route_build_the_same_message():
    """The offline signer and the server must not keep two copies of a signed text."""
    sys.path.insert(0, str(ROOT / "scripts"))
    import sign_payto_proof  # noqa: E402

    ours = sign_payto_proof.payout_message(discovery.X402_PAYTO_PROOF_DOMAIN,
                                           main.X402_RECEIVER_ADDRESS,
                                           discovery.X402_PAYTO_PROOF_ISSUED)
    theirs = discovery.x402_payto_proof_message(discovery.X402_PAYTO_PROOF_DOMAIN,
                                                main.X402_RECEIVER_ADDRESS,
                                                discovery.X402_PAYTO_PROOF_ISSUED)
    assert ours == theirs
