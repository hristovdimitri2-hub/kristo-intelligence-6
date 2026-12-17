"""The x402apis claim file must serve the token at the exact path, and the neighbour route must survive.

**Two things are pinned here, and the second one is the reason the file exists.**

1. **The claim contract**: `/.well-known/x402apis.txt`, HTTP 200, no redirect, the token and nothing else —
   *x402apis says "HTTP 200, no redirect", and a 302 would fail their check while looking fine to a browser.*

2. **That the route added beside it did not eat its neighbour.** *This file was added by an edit whose
   `old_string` included the `@app.route("/.well-known/paycheck.json")` decorator and whose `new_string` did
   not — so the file still compiled, the new route worked, and the PayCheck declaration silently stopped
   being routed.* **A syntax check cannot see that; a test that calls the route can.**
"""

import pytest


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    import main

    return main.app.test_client()


def test_the_claim_file_serves_the_token_at_the_exact_path(client):
    r = client.get("/.well-known/x402apis.txt")
    assert r.status_code == 200
    # EXACTLY the token, no newline: their checker compares the body, and 33 bytes failed a 32-byte
    # token on the first attempt. *`.strip()` would have passed either way and could not catch it.*
    body = r.get_data(as_text=True)
    assert body == "44puwvQtnnsfeYjiEBmk-KxTyBJnU26b", repr(body)
    assert len(r.get_data()) == 32, "the body is %d bytes; the token is 32" % len(r.get_data())


def test_the_claim_file_is_plain_text_and_not_a_redirect(client):
    r = client.get("/.well-known/x402apis.txt")
    assert r.status_code == 200, "x402apis requires 200; a redirect fails their check"
    assert "text/plain" in (r.headers.get("Content-Type") or "")


def test_the_route_added_beside_it_did_not_remove_its_neighbour(client):
    """THE DEFECT THIS FILE EXISTS FOR. The edit that added the claim file deleted a decorator, and the
    module still imported — so only a request could tell."""
    r = client.get("/.well-known/paycheck.json")
    assert r.status_code == 200, (
        "the PayCheck declaration stopped being routed when the claim file was added beside it: "
        "a decorator was consumed by the edit and the module still compiled")
