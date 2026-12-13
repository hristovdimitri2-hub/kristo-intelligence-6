"""The proof in `ownershipProofs` must be a signature that recovers to the receiver.

SealKeeper's rule, from their own page: *"Each entry of `ownershipProofs` is a signature over the origin of
the file's URL… On an EVM network, sign the message with EIP-191 `personal_sign`, using the key of your
`payTo` wallet. The proof is `0x` and 130 hex digits."* And, in the same list: **"A bare address proves
nothing."**

**That is what this file served until 13.12.2026 — `[X402_RECEIVER_ADDRESS]`, a bare address in the field
that asks for a signature** — which is why SealKeeper reported *"Prove your pay-to wallet · Not proved yet"*
while every other Silver step was met. The test needs no private key: a signature is verified against the
public address, which is the whole point of shipping one.
"""

import pytest
from eth_account import Account
from eth_account.messages import encode_defunct

ORIGIN = "https://kristo-intelligence-api.onrender.com"
PROOF_LENGTH = 132          # 0x + 130 hex digits


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("KRISTO_DEMO_SURFACES", raising=False)
    import main

    return main, main.app.test_client()


def test_the_discovery_proof_is_a_signature_and_not_an_address(client):
    """The defect, pinned: a bare address in this field proves nothing."""
    _, http = client
    proofs = http.get("/.well-known/x402").get_json().get("ownershipProofs") or []
    assert proofs, "no ownership proof published at all"
    for proof in proofs:
        assert isinstance(proof, str) and proof.startswith("0x"), proof
        assert len(proof) == PROOF_LENGTH, (
            "%r is not a signature: an EVM proof is 0x and 130 hex digits, and a bare address proves "
            "nothing" % proof[:20])


def test_the_proof_recovers_to_the_receiver_the_challenge_pays(client):
    """And it must be *our* proof: recovered against the address the live 402 charges."""
    main, http = client
    proof = (http.get("/.well-known/x402").get_json().get("ownershipProofs") or [""])[0]
    recovered = Account.recover_message(encode_defunct(text=ORIGIN), signature=proof)
    assert recovered.lower() == main.X402_RECEIVER_ADDRESS.lower(), (
        "the proof recovers to %s, not to the receiver %s" % (recovered, main.X402_RECEIVER_ADDRESS))


def test_the_openapi_surface_carries_the_same_proof(client):
    """`x-discovery.ownershipProofs` is the location x402scan prefers, and it must not drift from the other."""
    _, http = client
    well_known = (http.get("/.well-known/x402").get_json().get("ownershipProofs") or [""])[0]
    spec = http.get("/openapi.json").get_json()
    in_spec = ((spec.get("x-discovery") or {}).get("ownershipProofs") or [""])[0]
    assert in_spec == well_known, (
        "the two published proofs differ, so one surface is wrong: %r vs %r" % (in_spec[:20], well_known[:20]))


def test_the_signed_message_is_the_origin_and_nothing_else(client):
    """The message is the origin with no path and no trailing slash — the one thing that invalidates it.

    *A proof signed over the wrong string is indistinguishable from no proof until a reader checks it, and
    then it is worse than none: it looks like an answer.*
    """
    main, http = client
    proof = (http.get("/.well-known/x402").get_json().get("ownershipProofs") or [""])[0]
    assert Account.recover_message(encode_defunct(text=ORIGIN), signature=proof).lower() == \
        main.X402_RECEIVER_ADDRESS.lower()
    # and the origin without its path is not a valid message for this proof
    for wrong in (ORIGIN + "/", ORIGIN + "/.well-known/x402", ORIGIN.replace("https://", "")):
        try:
            recovered = Account.recover_message(encode_defunct(text=wrong), signature=proof)
        except Exception:                                           # noqa: BLE001
            continue
        assert recovered.lower() != main.X402_RECEIVER_ADDRESS.lower(), (
            "the proof also verifies over %r, which means the message is not what the documentation says"
            % wrong)
