"""The Kristo dashboard carries a Foresight panel, and it says what it is for.

Owner request, 24.12.2026: *"when the Kristo Intelligence dashboard opens, there should be some
report from the Oracle in it. Are there any calls, are there none — just a report, so I can follow
something."*

**The number that panel exists to show is the READ COUNT of the free forecasts route**, because
every other product on that dashboard sits behind a 402 where "nobody bought it" and "nobody found
it" are the same observation. *The free route is the only thing we sell whose demand can be measured
rather than inferred.*
"""

from __future__ import annotations

import pytest


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("ADMIN_API_TOKEN", "test-admin-token")
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    import main
    return main.app.test_client()


def test_the_dashboard_renders_with_the_foresight_panel(client):
    """The template must still compile: it is 88 KB of Jinja-ish HTML and one bad brace breaks it."""
    r = client.get("/dashboard")
    assert r.status_code == 200, r.status_code
    html = r.get_data(as_text=True)
    assert 'id="foresight-cards"' in html, "the panel's cards container is gone"
    assert 'id="foresight-body"' in html, "the panel's table body is gone"
    assert "renderForesight" in html, "the panel has no renderer"
    assert "renderForesight(s)" in html, "the renderer is never called"


def test_the_panel_names_the_free_route_it_reads(client):
    """A panel that does not say where its number came from cannot be checked."""
    html = client.get("/dashboard").get_data(as_text=True)
    assert "/api/v1/forecasts" in html, "the panel does not name the route it reads"
    assert "Отваряния на безплатния адрес" in html, (
        "the read count is the measurement; the label for it is missing")


def test_the_route_the_panel_reads_actually_answers(client):
    """The panel would render an error card rather than fail, but the route must work."""
    r = client.get("/api/v1/forecasts")
    assert r.status_code == 200, r.status_code
    assert r.headers.get("PAYMENT-REQUIRED") is None, "the route the panel reads is no longer free"
    body = r.get_json()
    assert body.get("count", 0) >= 1, body
