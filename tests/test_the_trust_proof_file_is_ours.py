"""The x402 Trust proof file must carry OUR key, in the encoding they document.

**What this replaces, and why it is not cosmetic.** The file served a P-256 public key whose private half
lived *"OUTSIDE the repo"* — the docstring said so — and encoded in **standard base64 with `+` and `==`**,
while x402 Trust's own record uses **base64url without padding**. *Same key, two encodings: a reader who
compares the strings sees a mismatch while the key is identical, and a rotation was somebody else's to grant.*

These tests pin three things: the line format, the encoding, and **that the published key is the one whose
private half this project holds** — because a proof you cannot re-sign is a proof you do not own.
"""

import base64
import io
import os

import pytest
from cryptography.hazmat.primitives import serialization

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY_FILE = os.path.join(ROOT, "secrets", "x402_trust_key.pem")


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    import main

    return main.app.test_client()


def test_the_file_carries_exactly_one_verification_line(client):
    body = client.get("/.well-known/x402-trust.txt").get_data(as_text=True)
    lines = [line for line in body.splitlines() if line.strip()]
    assert len(lines) == 1, "the proof file must be one line, not %d" % len(lines)
    assert lines[0].startswith("x402-trust-verification=v1:"), lines[0][:60]


def test_the_key_is_base64url_without_padding_character_or_plus(client):
    """Their record is base64url; ours was standard base64. A `+` or a `=` is the difference."""
    key = client.get("/.well-known/x402-trust.txt").get_data(as_text=True).strip().split("v1:")[-1]
    assert "+" not in key and "/" not in key, "standard base64 characters in a base64url field"
    assert "=" not in key, "base64url is unpadded; a trailing '=' is a different string"
    assert "-" in key or "_" in key or key.isalnum(), (
        "an unpadded base64url key of 122 characters should be alphanumeric or carry - and _")


def test_the_published_key_is_the_one_we_can_sign_with(client):
    """THE ONE THAT MATTERS: a proof whose private half we do not hold is somebody else's proof."""
    published = client.get("/.well-known/x402-trust.txt").get_data(as_text=True).strip().split("v1:")[-1]
    if not os.path.isfile(KEY_FILE):
        import pytest

        pytest.skip("secrets/x402_trust_key.pem is not present on this machine")
    pem = io.open(KEY_FILE, "rb").read()
    key = serialization.load_pem_private_key(pem, password=None)
    der = key.public_key().public_bytes(serialization.Encoding.DER,
                                        serialization.PublicFormat.SubjectPublicKeyInfo)
    ours = base64.urlsafe_b64encode(der).decode().rstrip("=")
    assert published == ours, (
        "the file publishes a key this project cannot prove — rotate, then publish the key you hold")
