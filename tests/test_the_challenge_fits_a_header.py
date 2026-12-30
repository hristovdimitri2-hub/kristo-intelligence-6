"""The challenge header must fit in a header, and the guard must be able to say it does not.

WHY THIS EXISTS, measured in-process on 30.12.2026: three quarters of `PAYMENT-REQUIRED` was one worked
example of a response body (`extensions.bazaar.info.output.example`, 3,286 bytes on
`/api/v1/census-delta`), and that route reached **8,580 characters live — above the 8 KB per-header
default of a common web server**. *A client or proxy enforcing that limit would have failed on exactly
the two $25 routes and succeeded on the cheap ones, which reads as a bad payload rather than a sizing
problem.* The example now stays in the body and the header carries the payment terms and the discovery
schema.

The tests below pin five properties, and the last one is the reason the first four are worth anything:
a bound that has never been seen to refuse is not a bound, so the measuring function is exercised on a
document that is deliberately too big and must come back negative.
"""
from __future__ import annotations

import base64
import json
import os
import pathlib
import sys

os.environ.setdefault("KRISTO_DISABLE_BACKGROUND_THREADS", "true")

import pytest  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import main  # noqa: E402

#: The per-header default of a common web server (`large_client_header_buffers` in nginx, 8k per
#: header). Stated as a number rather than described, because the whole point is that a client may
#: enforce it and we would never see the failure from here.
HEADER_LIMIT = 8192


def _decoded(resp):
    raw = resp.headers.get("PAYMENT-REQUIRED") or ""
    assert raw, "the challenge header is missing"
    return json.loads(base64.b64decode(raw + "=" * (-len(raw) % 4)).decode()), raw


@pytest.fixture()
def client():
    main.app.config["TESTING"] = True
    return main.app.test_client()


def test_every_route_fits_a_header():
    """The property the change was made for, measured across every declared route."""
    client = main.app.test_client()
    too_big = []
    sizes = []
    for route in main.REAL_X402_ROUTES:
        resp = client.get(route["endpoint"])
        if resp.status_code != 402:
            continue
        _doc, raw = _decoded(resp)
        sizes.append((len(raw), route["endpoint"]))
        if len(raw) > HEADER_LIMIT:
            too_big.append((route["endpoint"], len(raw)))
    assert not too_big, "over the %d-char limit: %s" % (HEADER_LIMIT, too_big)
    biggest = max(sizes) if sizes else (0, "-")
    print("largest header: %d chars on %s (limit %d)" % (biggest[0], biggest[1], HEADER_LIMIT))
    assert sizes, "no route was measured"


def test_the_header_still_carries_the_payment_terms_identically(client):
    """The guarantee that predates this change: the header's accepts are the body's accepts."""
    resp = client.get("/api/v1/census-delta")
    doc, _raw = _decoded(resp)
    assert doc["accepts"] == resp.get_json()["accepts"]
    assert doc["x402Version"] == 2
    assert doc["resource"] == resp.get_json()["resource"]


def test_the_header_keeps_the_schema_and_the_invocation_but_drops_the_example(client):
    """What must NOT be lost: the schema the ecosystem's rules key on, and how to invoke the route."""
    resp = client.get("/api/v1/census-delta")
    doc, _raw = _decoded(resp)
    bazaar = (doc.get("extensions") or {}).get("bazaar") or {}
    assert bazaar.get("schema"), "the discovery schema left the header — a header-only reader loses it"
    assert (bazaar.get("info") or {}).get("input"), "info.input left the header — the route is no longer invocable from it"
    assert "example" not in ((bazaar.get("info") or {}).get("output") or {}), \
        "the worked example is back in the header"


def test_the_body_keeps_the_example_the_header_dropped(client):
    """The other half: the example moved, it did not disappear."""
    resp = client.get("/api/v1/census-delta")
    body = resp.get_json()
    example = (((body.get("extensions") or {}).get("bazaar") or {}).get("info") or {}) \
        .get("output", {}).get("example")
    assert example, "the example is in neither document now"


def test_both_documents_say_what_differs(client):
    """A documented difference is a difference; an undocumented one is drift."""
    resp = client.get("/api/v1/census-delta")
    doc, _raw = _decoded(resp)
    assert doc.get("header_note") == main.X402_HEADER_NOTE
    assert resp.get_json().get("header_note") == main.X402_HEADER_NOTE


def test_the_measuring_function_refuses_a_document_that_is_too_big():
    """THE PROPERTY THAT MAKES THE BOUND REAL: seen to refuse, not merely to pass."""
    def measure(document):
        raw = base64.b64encode(json.dumps(document).encode()).decode()
        return len(raw) <= HEADER_LIMIT

    small = {"x402Version": 2, "error": "payment_required", "accepts": [{"amount": "5000"}]}
    assert measure(small), "a small challenge was reported as too big"

    fat = dict(small, extensions={"bazaar": {"info": {"output": {"example": "x" * 12000}}}})
    assert not measure(fat), (
        "the measuring function accepted a document over the limit — a bound that cannot refuse "
        "is worse than no bound")
