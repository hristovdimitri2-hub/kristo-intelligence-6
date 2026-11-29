"""`/.well-known/402index-verify.txt` — 402 Index's domain-control claim.

WHY THIS FILE IS WORTH A TEST. It is a proof of control over our own hostname,
and the only thing a verifier does with it is compare the SHA-256 of the bytes
we serve against the hash 402 Index issued. A trailing newline, a BOM, or an
HTML wrapper would all still render as "roughly the right page" to a human and
all three would fail the check — and the failure is a 422 from an API we would
not be watching.

Measured 29.11.2026: 402 Index is the largest paid-API directory (118,332
endpoints, read from their own `/api/v1/health`), it held **26 rows for this
host** with every one of them `domain_verified = 0`, and their documented tiers
rank verified domains FIRST. Two of our rows reported `uptime_30d = 1`; the
other 24 reported no uptime and no reliability score at all.
"""

import hashlib
import pathlib
import re

import pytest

HASH = "836bea42da8317fc23c0bbe31fc5e250c4771e53447a58333b88ceb1b8cb9995"
PATH = "/.well-known/402index-verify.txt"


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("ADMIN_API_TOKEN", "test-admin-token")
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    import main
    main._free_tier_usage.clear()
    main._free_tier_usage["127.0.0.1"] = 999
    yield main.app.test_client()
    main._free_tier_usage.clear()


def test_the_claim_file_is_served_at_the_documented_path(client):
    response = client.get(PATH)
    assert response.status_code == 200, (
        "402 Index fetches exactly this URL; a 404 is a claim that never "
        "completes")
    assert response.mimetype == "text/plain"


def test_the_body_is_exactly_the_hash_and_nothing_else(client):
    """No newline, no whitespace, no wrapper — the check is over SHA-256."""
    body = client.get(PATH).get_data()
    assert body.decode().strip() == HASH
    assert body == HASH.encode(), (
        f"the served bytes hash to {hashlib.sha256(body).hexdigest()}; the "
        f"verifier compares the TEXT, so one stray byte fails it")


def test_the_served_bytes_are_the_committed_bytes(client):
    """The file on disk and the response must be the same bytes.

    The route streams a file from the repository root precisely so that this is
    checkable from a checkout — so it is checked here rather than assumed.
    """
    on_disk = (pathlib.Path(__file__).resolve().parent.parent
               / "402index-verify.txt").read_bytes()
    assert client.get(PATH).get_data() == on_disk


def test_the_claim_file_is_a_free_endpoint(client):
    """A paywall on a verification file is a verification that never runs."""
    response = client.get(PATH)
    assert response.status_code != 402
    assert "PAYMENT-REQUIRED" not in response.headers


def test_the_declared_hash_is_a_sha256(client):
    assert re.fullmatch(r"[0-9a-f]{64}", HASH)
