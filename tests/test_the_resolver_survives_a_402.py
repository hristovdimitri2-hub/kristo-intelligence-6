"""The resolver must survive the ONE status it exists for: 402.

WHY THIS FILE EXISTS. `resolve_pay_to` read `response.headers` AFTER its try block. That works for a
200 and raises `NameError: name 'response' is not defined` for **every 402** — because 402 is an
error status, so `urlopen` raises `HTTPError` and the `response` name is never bound.

**Measured in production on 08.12.2026, on the canary that was supposed to prove the route worked:**
`HTTP 500` with `paid=False`. No money moved, and the route could not serve a single caller.

**And it passed every test**, because the route tests replace `resolve_pay_to` with a stub — *the
resolver was mocked by the tests written to exercise the thing that calls it*, so the one path that
only exists against a live endpoint never ran. These tests drive the REAL function against a fake
opener, which is the only way this class of bug is visible.
"""
from __future__ import annotations

import io
import json
import os
import sys
import urllib.error

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "services"))

import endpoint_demand as ed  # noqa: E402

CHALLENGE = {
    "x402Version": 2,
    "accepts": [{
        "scheme": "exact",
        "network": "eip155:8453",
        "payTo": "0x8a05505f85e312815aff9b4166101d0879baa33a",
        "asset": "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",
        "amount": "10000",
    }],
}


class _FakeResponse:
    def __init__(self, status, body, headers):
        self.status = status
        self._body = body.encode()
        self.headers = headers

    def read(self, _n=None):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def _patch_opener(monkeypatch, status, body, headers):
    """Replace only `urlopen`, so the code under test is the real resolver."""
    import base64

    def fake_urlopen(request, timeout=None):
        if status >= 400:
            raise urllib.error.HTTPError(request.full_url, status, "err",
                                         headers, io.BytesIO(body.encode()))
        return _FakeResponse(status, body, headers)

    monkeypatch.setattr(ed.urllib.request, "urlopen", fake_urlopen)
    # The cache would hide a second call; each test starts clean.
    ed._CACHE.clear() if hasattr(ed, "_CACHE") else None
    return base64


def test_a_402_in_the_header_is_read_without_a_name_error(monkeypatch):
    """THE PRODUCTION FAILURE: 402 rides the header, and 402 is the status we need."""
    import base64
    header = base64.b64encode(json.dumps(CHALLENGE).encode()).decode()
    _patch_opener(monkeypatch, 402, "{}", {"PAYMENT-REQUIRED": header})

    pay_to, problem = ed.resolve_pay_to("https://example.test/api/paid")

    assert problem is None, "a readable 402 must not be reported as a problem: %r" % problem
    assert pay_to == "0x8a05505f85e312815aff9b4166101d0879baa33a"


def test_a_402_in_the_body_is_read(monkeypatch):
    """The other carrier, because the challenge may ride in either."""
    _patch_opener(monkeypatch, 402, json.dumps(CHALLENGE), {})

    pay_to, problem = ed.resolve_pay_to("https://example.test/api/body")

    assert problem is None
    assert pay_to == "0x8a05505f85e312815aff9b4166101d0879baa33a"


def test_a_200_is_not_a_paid_endpoint(monkeypatch):
    _patch_opener(monkeypatch, 200, '{"ok": true}', {})
    pay_to, problem = ed.resolve_pay_to("https://example.test/api/free")
    assert pay_to is None
    assert problem == "not_a_paid_endpoint"


def test_an_unreachable_host_is_reported_rather_than_raised(monkeypatch):
    def explode(request, timeout=None):
        raise OSError("no route to host")

    monkeypatch.setattr(ed.urllib.request, "urlopen", explode)
    pay_to, problem = ed.resolve_pay_to("https://nobody.test/api")
    assert pay_to is None
    assert problem == "unreachable"


def test_a_402_with_no_readable_pay_to_says_so(monkeypatch):
    _patch_opener(monkeypatch, 402, "not json at all", {})
    pay_to, problem = ed.resolve_pay_to("https://example.test/api/garbage")
    assert pay_to is None
    assert problem in ("no_pay_to_in_the_challenge", "payload_undecodable"), problem
