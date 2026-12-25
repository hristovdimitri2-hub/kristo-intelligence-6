"""External verifications are visible in the product, not only in the threads where they happened.

OWNER REQUEST, 25.12.2026: *"why not put these into the platform, so whoever opens the dashboard sees
what measurements external audits have made, and which routes work. And every time something like
this happens, it gets added."*

**The complaint underneath it was exact.** Six independent verifications had accumulated in one
month -- a live probe of all seven routes, a conformance review that quoted RFC 9110 back at us, two
independent replays of our own code by strangers -- and **not one of them was anywhere a user could
see.** *They lived in GitHub threads and in letters, which is where a finding goes to be forgotten.*

**A FINDING THAT EXISTS ONLY IN A CONVERSATION IS A FINDING NOBODY CAN ACT ON, and a stranger
deciding whether to pay us cannot read our inbox.** So the list lives in a data file, behind a free
route, and is rendered on the dashboard.
"""

from __future__ import annotations

import pytest

PUBLISHED = "app/data/external_verifications.json"


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("ADMIN_API_TOKEN", "test-admin-token")
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    import main
    return main.app.test_client()


def test_the_verifications_route_is_free_and_answers(client):
    r = client.get("/api/v1/verifications")
    assert r.status_code == 200, r.status_code
    assert r.headers.get("PAYMENT-REQUIRED") is None, "this list must not be behind a paywall"
    body = r.get_json()
    assert body.get("verifications"), body
    assert body.get("how_to_read"), "the terms must travel with the list"


def test_every_entry_names_who_measured_it_and_when(client):
    """A verification with no author is an assertion."""
    for v in client.get("/api/v1/verifications").get_json()["verifications"]:
        for field in ("who", "measured_on", "what", "found", "url", "verdict"):
            assert v.get(field), (field, v)
        assert v["url"].startswith("http"), v


def test_the_list_carries_the_finding_that_cost_us_marks(client):
    """A PAGE OF GREEN TICKS IS READ AS ADVERTISING AND SKIPPED.

    *The 88/100 is published with the missing point named and the reason for it.* **If this entry is
    ever removed because it is unflattering, the list loses the only thing that makes the other
    entries worth believing.**
    """
    rows = client.get("/api/v1/verifications").get_json()["verifications"]
    imperfect = [v for v in rows if "pass" not in str(v["verdict"]) or "/" in str(v["verdict"])]
    assert imperfect, (
        "every recorded verification is a clean pass, so the list can no longer be checked against "
        "a disagreement -- the entry that costs us marks is the one that makes the rest credible")
    assert any("88" in str(v.get("found", "")) or "7 of 8" in str(v.get("found", ""))
               for v in rows), "the 88/100 finding is gone"


def test_the_dashboard_renders_the_panel(client):
    html = client.get("/dashboard").get_data(as_text=True)
    for needle in ('id="verif-cards"', 'id="verif-body"', "renderVerifications",
                   "/api/v1/verifications"):
        assert needle in html, needle
    assert "await renderVerifications();" in html, "the renderer is never called"


def test_an_unrecorded_deployment_says_so_rather_than_404(client, monkeypatch, tmp_path):
    """`Nothing recorded yet` and `this does not exist` are different answers."""
    from app.blueprints import discovery

    monkeypatch.setattr(discovery, "VERIFICATIONS_PUBLISHED_FILE",
                        str(tmp_path / "nothing_here.json"))
    r = client.get("/api/v1/verifications")
    assert r.status_code == 503, r.status_code
    assert r.get_json()["error"] == "verifications_not_published_yet"
