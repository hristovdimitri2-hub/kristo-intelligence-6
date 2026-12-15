"""Our descriptions must carry the words people actually search with.

**THE MEASUREMENT THAT PROMPTED THIS.** The x402 Trust provider console, 30 days: **762 searches, 0 clicks on
our endpoints.** And the largest theme on the platform is **"Network intelligence" (104 searches)**, ahead of
"weather data" (80) and "Web data" (79).

**Our own published vocabulary contained the word "network intelligence" nowhere.** We said *"market activity",
"cross-DEX arbitrage", "trading signal", "whale transfers"* — accurate, and not what anyone types. *A search
that never reaches us is either a vocabulary mismatch or a ranking problem, and only the first one is ours to
fix; this file fixes the first.*

These tests pin the vocabulary, not the exact wording, so the descriptions can still be edited — **but not
back into a language nobody searches in.**
"""

import pytest

#: The themes the console measured, with the searches they carry.
DEMAND_THEMES = {
    "network intelligence": 104,
    "wallet security": None,
}


@pytest.fixture()
def published(monkeypatch):
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    import main

    client = main.app.test_client()
    well_known = client.get("/.well-known/x402").get_json()
    spec = client.get("/openapi.json").get_json()
    blob = (str(well_known) + str(spec)).lower()
    return blob, well_known


def test_the_top_demand_theme_appears_in_what_we_publish(published):
    """`network intelligence` is the platform's largest theme. We published it nowhere."""
    blob, _ = published
    assert "network intelligence" in blob, (
        "the largest demand theme on the platform does not appear in our own descriptions, so a search "
        "for it cannot reach us")


def test_the_second_theme_we_actually_serve_appears_too(published):
    """`wallet security` is what our receiver audit IS. We described it without those words."""
    blob, _ = published
    assert "wallet security" in blob


def test_the_stats_resource_is_named_for_the_theme_not_for_us(published):
    """The resource NAME is what a catalogue lists; a searcher reads it before the description."""
    _, well_known = published
    names = [row.get("name", "") for row in (well_known.get("resources") or [])]
    assert any("Network Intelligence" in name for name in names), (
        "no resource is named for the theme a buyer searches: %s" % names)
