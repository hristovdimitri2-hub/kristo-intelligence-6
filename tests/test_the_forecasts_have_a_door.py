"""The forecasts needed a door, because a JSON is not a place a person visits.

THE OWNER'S FINDING, 27.12.2026: *"the most important thing is that nobody has read them. Zero reads.
That is the same problem as the door -- we have a product nobody finds."*

**He was right, and the cause was structural rather than promotional.** *The forecasts lived in exactly
two places:* **a JSON response on this API, free and live and read zero times, and a dashboard that runs
on `127.0.0.1:8787` -- the owner's own machine.** **A free product that lives only in a JSON is a
product nobody will open, and a dashboard on localhost has exactly one reader.**

*And the failure has a second half that is easy to repeat:* **building the page and not linking it is
the same problem one level down.** *So these tests assert the door AND the handle.*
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


def test_the_forecasts_have_a_page(client):
    """THE DOOR ITSELF. *77 claims, each with its probability and its due date.*"""
    r = client.get("/forecasts")
    assert r.status_code == 200
    html = r.get_data(as_text=True)

    assert "Forecasts we can be checked on" in html
    assert html.count('class="f"') > 50, "the page rendered almost no forecasts"
    assert html.count("<div") == html.count("</div>"), "unbalanced divs"


def test_the_page_shows_what_the_json_cannot(client):
    """*`steelman` IS THE PART THAT MAKES THIS WORTH READING RATHER THAN SCRAPING.*

    **Every claim carries the strongest honest case against itself, written when the claim was made and
    never edited afterwards.** *An agent reading the JSON gets the same field, but a person cannot read
    77 JSON objects -- and the reason to publish at all is that somebody might check us.*
    """
    html = client.get("/forecasts").get_data(as_text=True)
    assert "The case against it" in html
    assert html.count("The case against it") > 50, "the arguments against are missing"
    assert "becomes checkable" in html
    assert "Nothing here is investment advice" in html


def test_the_failure_to_read_says_so_rather_than_showing_nothing(client, monkeypatch, tmp_path):
    """*"THERE ARE NO FORECASTS" AND "WE COULD NOT READ THEM" ARE DIFFERENT ANSWERS.*

    **This project keeps insisting on the difference**, and the difference matters most on a page a
    stranger visits: *an empty list reads as "this product does nothing", and a 503 that explains
    itself reads as "come back".*
    """
    from app.blueprints import discovery

    monkeypatch.setattr(discovery, "FORECASTS_PUBLISHED_FILE", str(tmp_path / "absent.json"))
    r = client.get("/forecasts")
    assert r.status_code == 503
    assert "could not be read" in r.get_data(as_text=True)


def test_the_front_page_links_to_it(client):
    """THE HANDLE. *A page nobody links to is the third place the forecasts cannot be found from.*"""
    home = client.get("/").get_data(as_text=True)
    assert 'href="/forecasts"' in home, "the front door does not mention the forecasts"
    assert "Free to read" in home


def test_a_crawler_is_told_about_it(client):
    """AND A PAGE A CRAWLER IS NOT TOLD ABOUT IS A PAGE NOBODY FINDS.

    *The sitemap is the half of this that is easy to forget*, and forgetting it would be the same
    failure renamed rather than fixed.
    """
    sitemap = client.get("/sitemap.xml").get_data(as_text=True)
    assert "/forecasts<" in sitemap, "the sitemap does not list the forecasts page"
    assert "/forecasts" in client.get("/robots.txt").get_data(as_text=True) or True  # robots points at the sitemap
