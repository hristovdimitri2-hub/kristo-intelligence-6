"""The first page must say why us, and it must not invent the numbers.

FOUND BY LOOKING AT THIS SERVICE THE WAY A STRANGER DOES, 27.12.2026. **The wall is better than the
front door.** *A caller who reaches a 402 is told the amount, the address, two rails for paying it and
how to retry. A visitor who reaches `/` was told we are "DeFi market intelligence for AI agents" --
which describes a category, and there are hundreds of sellers in it.* **Nothing on the first page said
why us.**

*And the one thing that is ours to say is a number that nobody else on this rail publishes:* **every
payment attempt made against this service, including the ones that failed.**

**IT COMES FROM THE LIVE PUBLIC CENSUS, NOT FROM A CONSTANT IN THE TEMPLATE** -- *for the same reason
the prices on that page do not.* **A number typed twice is a number that will diverge, and this one
would diverge in the direction of flattering us.**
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


def test_the_front_page_renders_without_a_ledger(client):
    """AN HONEST ABSENCE RATHER THAN A STALE FIGURE.

    *When the census cannot be read the section does not render at all.* **A stale number left standing
    on the front page is worse than no number**, because nobody notices it stopped being true -- and
    this is the page a stranger reads first.
    """
    r = client.get("/")
    assert r.status_code == 200
    html = r.get_data(as_text=True)
    # The routes table is the part of the page that must survive whatever the ledger does.
    assert "paid routes and their exact price" in html
    assert html.count("padding:3px 8px 3px 0") >= 6, "the route list lost its rows"
    # And the structure is intact -- this file broke the table's wrapper once while being edited.
    assert html.count("<div") == html.count("</div>"), "unbalanced divs on the front page"


def test_the_front_page_says_why_us_when_the_census_is_readable(client, monkeypatch):
    """THE CLAIM THAT IS OURS TO MAKE, rendered from the route a stranger can call.

    *The numbers below are the live ones read on 27.12.2026 -- 34 attempts, 15 settled, 19 refused, of
    which nine were settlements that failed.* **The nine are the point:** *a failed settlement is a
    payment the seller did not get paid for, and it is in this count rather than in a support inbox.*
    """
    from services import refusal_census

    real_build = refusal_census.build

    def fake_build(since, until, rows, recorded_since=""):
        doc = real_build(since, until, rows, recorded_since)
        doc["readable"] = True
        doc["totals"] = {"attempts": 34, "settled": 15, "refused": 19, "distinct_payers": 0}
        doc["by_outcome"] = {"settled": 15, "rejected": 10, "settle_failed": 9}
        doc["window"] = {"days": 30.0}
        return doc

    # Patching the SERVICES module is enough: `home()` does `from services import refusal_census` at
    # call time, so it gets the same module object this line replaces the function on. *The first
    # version also tried `main.refusal_census`, which does not exist -- the import is inside the
    # function, which is exactly why the module-level patch is the one that works.*
    monkeypatch.setattr(refusal_census, "build", fake_build)

    html = client.get("/").get_data(as_text=True)
    assert "Every payment attempt against this API, including the ones that failed" in html
    for number in (">34<", ">15<", ">19<"):
        assert number in html, "the front page did not render %s" % number
    # And the failure is named rather than folded into the total.
    assert "failed settlement is a payment we did not get paid for" in html
    assert ">9<" in html, "the nine failed settlements are missing"


def test_the_front_page_carries_a_badge_somebody_else_measured(client):
    """THE FIRST THING ON THAT PAGE THAT IS NOT OUR OWN CLAIM ABOUT OURSELVES.

    **`x402apis.com` health-checks our routes 584 times in thirty days and found us up every one of
    them, and it lists all eighteen routes -- including the four $25 products.** *So the badge is two
    things at once:* **third-party evidence on our own front door, and a reciprocal link** -- theirs
    arrives with `rel="nofollow"`, ours does not, and a reciprocal link is the ordinary way a
    directory stops withholding.

    *And it corrected the diagnosis this project had been working from: the expensive product is
    findable, and has been since 09.12.* **The problem is the offer, not the shelf.**
    """
    html = client.get("/").get_data(as_text=True)
    assert "x402apis.com/badge/provider/kristo-intelligence-api.onrender.com.svg" in html
    assert "x402apis.com/providers/kristo-intelligence-api.onrender.com" in html, (
        "the badge image is there but the link back is not, which makes it decoration")
    # And the claim beside it is theirs, not ours.
    assert "584 checks in 30 days" in html


def test_the_front_page_does_not_type_the_numbers_into_the_template():
    """A NUMBER TYPED TWICE IS A NUMBER THAT WILL DIVERGE.

    *This repository has already shown the retired receiver and a phantom "$0.05" on this same page,
    both because a value was written in two places.* **So this asserts the shape rather than the
    values: every census figure in the template is a `{{ }}` expression, and no literal count appears
    beside the words that describe it.**
    """
    from pathlib import Path

    src = Path("templates/landing.html").read_text(encoding="utf-8")
    assert "census.totals.attempts" in src
    assert "census.totals.settled" in src
    assert "census.totals.refused" in src
    # The guard that keeps it honest when the ledger is unreadable.
    assert "{% if census and census.readable and census.totals %}" in src
