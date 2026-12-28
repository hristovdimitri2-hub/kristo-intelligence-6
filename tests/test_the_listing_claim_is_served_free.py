# -*- coding: utf-8 -*-
"""The Handora claim file is served, free, and it is not a paid route by accident.

WHY THIS FILE EXISTS. On 19.12.2026 a stranger invited this project to list on `gethandora.com` and
**every link in the invitation returned 404 because it needed `www`**, so the invitation could not be
acted on. They fixed it within the hour of being told, and their flow then asked for exactly one thing
from us: *serve the claim token at `/.well-known/a2a-marketplace-claim.txt`, and the host is proven to
be ours.*

**A proof file that cannot be read without paying is not a proof**, and a route that answers with the
wrong content type is a route a verifier may not read at all. Both are asserted here rather than
assumed, because the listing is only worth having if the check succeeds.
"""
import pytest


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("ADMIN_API_TOKEN", "test-admin-token")
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    import main
    main._free_tier_usage.clear()
    yield main.app.test_client(), main
    main._free_tier_usage.clear()


def test_the_claim_file_is_served_free_and_in_plain_text(client):
    app_client, main = client
    from app.blueprints.discovery import HANDORA_CLAIM_PATH, HANDORA_CLAIM_TOKEN
    response = app_client.get(HANDORA_CLAIM_PATH)
    assert response.status_code == 200, (
        "the claim file answered %s — Handora's verifier reads the body, so a 402 here is a "
        "listing that never verifies" % response.status_code)
    assert response.mimetype == "text/plain", response.mimetype
    # A verifier compares the body; a trailing newline is allowed and a missing token is not.
    assert response.get_data(as_text=True).strip() == HANDORA_CLAIM_TOKEN


def test_the_claim_file_is_declared_free_and_not_charged_for(client):
    """An unpriced route is invisible to the pricing guards, and a route in BOTH sets is worse."""
    _app_client, main = client
    from app.blueprints.discovery import HANDORA_CLAIM_PATH
    assert HANDORA_CLAIM_PATH in main.X402_FREE_ENDPOINTS, (
        "%s is not declared free, so nothing states which set it belongs to"
        % HANDORA_CLAIM_PATH)
    assert HANDORA_CLAIM_PATH not in main.X402_PAID_ENDPOINTS, (
        "%s is in the paid set — the host-ownership proof would cost money to read"
        % HANDORA_CLAIM_PATH)


def test_the_claim_token_is_not_the_delist_key(client):
    """The token is public by construction; the key that delists the listing is a credential.

    *This is the one place the two are side by side, and it is exactly where they get confused* — the
    listing API returns them in the same response, one line apart.
    """
    import re
    from pathlib import Path
    from app.blueprints.discovery import HANDORA_CLAIM_TOKEN
    source = Path(__file__).resolve().parents[1] / "app" / "blueprints" / "discovery.py"
    text = source.read_text(encoding="utf-8")
    assert HANDORA_CLAIM_TOKEN.startswith("handora_claim_")
    assert not re.search(r"hsk_[0-9a-f]{8,}", text), (
        "a Handora API key (hsk_…) is in the source tree — that is the delist credential and it "
        "belongs in secrets/, not in a public repository")
