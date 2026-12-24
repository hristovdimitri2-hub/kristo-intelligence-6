"""The forecasts are free, discoverable, and carry nothing about who buys anything.

Owner decision, 24.12.2026: *"Let us put the forecasts out as a free address so agents can see them.
That is the visibility test: does anybody read them at all. If nobody reads them for free, nobody
will pay."*

**The four legs pinned here, because a free route that fails any of them measures nothing:** it must
answer 200 without payment, it must be advertised where an agent looks, it must say so honestly when
nothing has been published, and it must not leak the ledger.
"""

import json

import pytest

PUBLISHED = "app/data/forecasts_published.json"


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("ADMIN_API_TOKEN", "test-admin-token")
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    import main
    yield main.app.test_client()


def test_the_forecasts_answer_without_payment(client):
    r = client.get("/api/v1/forecasts")
    assert r.status_code == 200, r.status_code
    assert r.headers.get("PAYMENT-REQUIRED") is None, "a free route must not build a challenge"

    body = r.get_json()
    assert isinstance(body, dict) and body.get("count", 0) >= 1, body
    assert body.get("calibration") is not None, "the score field must exist even when null"


def test_every_forecast_carries_what_a_reader_needs_to_judge_it(client):
    """A crippled free tier would measure nothing but the crippling."""
    body = client.get("/api/v1/forecasts").get_json()
    for row in body["forecasts"]:
        for field in ("claim", "probability", "horizon_months", "due", "steelman", "status"):
            assert field in row, (field, sorted(row))
        assert 0.0 <= float(row["probability"]) <= 1.0, row
        assert row["steelman"], "the argument against the claim is the point, not a decoration"


def test_nothing_about_who_buys_anything_is_in_the_payload(client):
    """A free read is a read, not an inventory."""
    raw = json.dumps(client.get("/api/v1/forecasts").get_json())
    for needle in ("thread_id", "cluster_id", "payTo", "receiver", "payer", "wallet", "cost_usd"):
        assert needle not in raw, "%s leaked into the published forecasts" % needle


def test_llms_txt_tells_an_agent_where_the_free_forecasts_are(client):
    """A FREE ROUTE ADVERTISED NOWHERE IS A ROUTE NO TRUST LAYER CAN FIND.

    *The comment above `refusal_census_block` in `discovery.py` already said it, about a different
    free route. This is the same lesson with the same remedy.*
    """
    text = client.get("/llms.txt").get_data(as_text=True)
    assert "/api/v1/forecasts" in text, "the free route is not advertised anywhere an agent reads"
    assert "steelman" in text, "the terms of what is served must travel with the pointer"


def test_an_unpublished_deployment_says_so_rather_than_404(client, monkeypatch, tmp_path):
    """`Has not been published yet` and `does not exist` are different answers.

    *An agent that reads the first will come back; one that reads the second will not.* **And a 404
    would also be a lie, because the route does exist.**
    """
    from app.blueprints import discovery

    monkeypatch.setattr(discovery, "FORECASTS_PUBLISHED_FILE",
                        str(tmp_path / "nothing_here.json"))
    r = client.get("/api/v1/forecasts")
    assert r.status_code == 503, r.status_code
    body = r.get_json()
    assert body["error"] == "forecasts_not_published_yet", body
    assert "yet" in body["message"]
