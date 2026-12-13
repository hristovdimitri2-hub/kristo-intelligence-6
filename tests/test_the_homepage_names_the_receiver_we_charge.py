"""The landing page must never again name a receiver we cannot spend from.

THE DEFECT, FOUND ON THE OWNER'S SCREENSHOT OF OUR OWN HOMEPAGE, 13.12.2026: the animated terminal demo
rendered

    { "accepts": [{ "amount": "5000", "asset": "0x833589fC...",
      "payTo": "0xd4cdA900...", "network": "eip155:8453" }] }
    $ sign 0.005 USDC → 0xd4cdA900... (Base mainnet)

while the live 402 said `0xB4FcF8ef52b5DC275924AeD2baE94FE6cb7fC844`. **`0xd4cdA900…` is the receiver
rotated out on 16.11 whose key was destroyed** — so the first page a visitor sees instructed them to pay an
address nobody controls, and a visitor who copied the demo would have sent USDC into a wallet with no key.

**Why no test caught it:** the address was typed into the template rather than read from the source the
route reads, so nothing compared the two. *A price or an address typed twice is a price or an address that
will diverge, and this one diverged on the page that asks for money.*
"""

import re

import pytest


@pytest.fixture()
def page(monkeypatch):
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("KRISTO_DEMO_SURFACES", raising=False)
    import main

    response = main.app.test_client().get("/")
    assert response.status_code == 200
    return main, response.get_data(as_text=True)


def test_the_homepage_never_names_the_retired_receiver(page):
    """The one that was wrong: the demo's `payTo` must not be the rotated-out address."""
    _, html = page
    retired = "0xd4cdA900"
    assert retired.lower() not in html.lower(), (
        "the landing page tells a visitor to pay %s, the receiver whose key was destroyed" % retired)


def test_the_homepage_names_the_receiver_the_live_challenge_uses(page):
    """And it must name the one the 402 actually charges — compared against the same source."""
    main, html = page
    live = main.X402_RECEIVER_ADDRESS
    assert live[:10] in html, (
        "the landing page does not name the live receiver %s" % live)
    # the prefix is what the template renders; the full address must not be mangled
    assert live[:10].lower() in html.lower()


def test_the_template_does_not_hardcode_a_receiver(page):
    """The mechanism, not only the instance: the template must render a variable, not a literal.

    *A guard on the value would pass the day somebody types a different wrong address; a guard on the
    shape fails the moment a literal comes back.*
    """
    import io
    import os

    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "templates", "landing.html")
    text = io.open(path, encoding="utf-8").read()
    literals = re.findall(r"0x[0-9a-fA-F]{6,}", text)
    # The USDC token contract is allowed: it is the same asset on every route and is not a receiver.
    allowed = {"0x833589fC"}
    unexpected = [lit for lit in literals if not any(lit.startswith(a[:10]) for a in allowed)]
    assert not unexpected, (
        "landing.html hardcodes an address again: %s — the receiver must come from the route's own "
        "source, or the page and the challenge can disagree" % unexpected)


def test_the_route_count_in_the_heading_counts_itself(page):
    """`All six paid routes` above a table of nine, found on the owner's screenshot of our own page.

    The count was typed; the table was generated. **A number typed beside a list is a number that will be
    wrong the next time the list changes**, and this one had been wrong for long enough that a visitor read
    it before we did.
    """
    _, html = page

    import main

    heading = re.search(r"All (\d+) paid routes", html)
    assert heading, "the heading no longer states a count at all"
    stated = int(heading.group(1))

    # The list the page renders is the vitrine, and the handler passes it straight through.
    rendered = len(main._real_routes_payload())
    assert rendered, "the vitrine is empty; this guard is not testing anything"
    assert stated == rendered, (
        "the heading says %d paid routes and the page renders %d — a number typed beside a list is a "
        "number that will be wrong the next time the list changes" % (stated, rendered))
    assert "All six paid routes" not in html
