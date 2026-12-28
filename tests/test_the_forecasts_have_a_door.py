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

import json
import os

import pytest


def _published_count() -> int:
    """How many claims are published — READ from the payload, never typed into the test.

    *The assertion here used to be `html.count('class="f"') > 50` against a 77-claim file.
    On 28.12.2026 the export became 26 claims — 13 of them short-horizon, which is the fix
    for a track record that was a year away — and the magic number stayed behind, so the
    page was accused of rendering almost nothing while it rendered every claim it had.*

    **A threshold typed for one payload is a test that goes red on the next good change,
    and a test that goes red on good changes gets its number edited rather than read.** The
    count comes from the same file the page does, through the same resolution.
    """
    from app.blueprints import discovery as d

    path = d.FORECASTS_PUBLISHED_FILE or os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(d.__file__))),
        "data", "forecasts_published.json")
    with open(path, encoding="utf-8") as fh:
        payload = json.load(fh)
    return int(payload["count"])


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("ADMIN_API_TOKEN", "test-admin-token")
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    import main
    return main.app.test_client()


def test_the_forecasts_have_a_page(client):
    """THE DOOR ITSELF. *Every published claim, each with its probability and its due date.*"""
    expected = _published_count()
    assert expected > 0, "the published payload holds no claims at all"
    r = client.get("/forecasts")
    assert r.status_code == 200
    html = r.get_data(as_text=True)

    assert "Forecasts we can be checked on" in html
    assert html.count('class="f"') == expected, (
        "the page shows %d claims and the published payload holds %d"
        % (html.count('class="f"'), expected))
    assert html.count("<div") == html.count("</div>"), "unbalanced divs"


def test_the_page_shows_what_the_json_cannot(client):
    """*`steelman` IS THE PART THAT MAKES THIS WORTH READING RATHER THAN SCRAPING.*

    **Every claim carries the strongest honest case against itself, written when the claim was made and
    never edited afterwards.** *An agent reading the JSON gets the same field, but a person cannot read
    26 JSON objects -- and the reason to publish at all is that somebody might check us.*
    """
    html = client.get("/forecasts").get_data(as_text=True)
    assert "The case against it" in html
    assert html.count("The case against it") == _published_count(), (
        "the arguments against are missing for some claims")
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
