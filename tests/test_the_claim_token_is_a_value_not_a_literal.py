"""The claim-file token is a VALUE, and this fails if it becomes a literal again.

WHY THIS EXISTS. x402apis told us on 17.12.2026 that the token we serve is not the one issued
to our account -- and the reason we could not correct it is that the token was a STRING
LITERAL in `main.py`, so replacing it needed a code change and a deploy rather than a value in
the dashboard.

Three rounds were spent on the file, the caching and the trailing newline before they
answered. Every one of those was a real question, and none of them was the cause. The cause
was that a value nobody could change had been typed into code.

A challenge token is configuration. This test keeps it there.
"""

from __future__ import annotations

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main  # noqa: E402


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.setenv("ADMIN_API_TOKEN", "t")
    return main.app.test_client()


def test_the_claim_file_serves_the_configured_token(client, monkeypatch):
    """The value in the environment is the value served -- byte for byte."""
    monkeypatch.setenv("X402APIS_CLAIM_TOKEN", "a-token-issued-to-this-account")
    r = client.get("/.well-known/x402apis.txt")
    assert r.status_code == 200
    assert r.get_data(as_text=True) == "a-token-issued-to-this-account", (
        "the route did not serve the configured token; it is still reading a literal")


def test_the_claim_file_has_no_trailing_newline(client, monkeypatch):
    """A 33-byte answer to a 32-byte check fails, which is what happened first time."""
    monkeypatch.setenv("X402APIS_CLAIM_TOKEN", "x" * 32)
    body = client.get("/.well-known/x402apis.txt").get_data(as_text=True)
    assert len(body) == 32, "the body is %d bytes; a trailing newline is 33" % len(body)
    assert not body.endswith("\n"), "a trailing newline fails their byte comparison"


def test_the_fallback_is_named_as_wrong_rather_than_left_looking_right(client, monkeypatch):
    """With no environment value the old literal is served -- and the source says it is wrong.

    This is the honest half of a fallback: keeping it prevents an outage, and documenting it
    as NOT the issued token prevents the next reader from assuming it works.
    """
    monkeypatch.delenv("X402APIS_CLAIM_TOKEN", raising=False)
    r = client.get("/.well-known/x402apis.txt")
    assert r.status_code == 200, "removing the env value must not break the route"
    src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "main.py"), encoding="utf-8").read()
    assert "the fallback is the WRONG TOKEN" in src, (
        "the fallback no longer says it is the wrong token; the next reader will assume "
        "that a 200 means the claim works")


def test_the_token_is_read_from_the_environment():
    """A value that cannot be changed without a deploy is a value that stays wrong."""
    src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "main.py"), encoding="utf-8").read()
    start = src.find("def x402apis_claim_file")
    body = src[start:start + 4000]
    assert "X402APIS_CLAIM_TOKEN" in body, (
        "the claim route no longer reads X402APIS_CLAIM_TOKEN, so replacing the token needs "
        "a code change again")
