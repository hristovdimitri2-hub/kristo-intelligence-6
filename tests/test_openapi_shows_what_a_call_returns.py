# -*- coding: utf-8 -*-
"""Every paid operation must show a buyer what it RETURNS, not only what it costs.

WHY THIS FILE EXISTS. Measured 04.12.2026: `/openapi.json` declared **16 paths and zero**
`example`, `examples` or `requestBody` fields anywhere in the document. It is the document
an agent reads before it pays, and it stated every price and no output. PayAPI Market is
charging **$49** to fill exactly these two fields into their copy of our listing, and
`docs/SCOREBOARD.md` carries the same defect one layer up: our own product sells the
distinction between *settled* and *delivered*, while our own API document did not say what
delivery looks like.

**The example is not written in the spec.** `main._BAZAAR_OUTPUT_EXAMPLES` is the one
source of truth — every `/sample` route serves it and `tests/test_bazaar_output_example.py`
pins each entry against the live handler — so these tests only check that the spec CARRIES
that map, path by path, for every paid operation it declares.
"""
from __future__ import annotations

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main  # noqa: E402


@pytest.fixture()
def spec(monkeypatch):
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    client = main.app.test_client()
    response = client.get("/openapi.json")
    assert response.status_code == 200
    return response.get_json()


def _paid_paths(spec):
    """Paths whose operation declares x-payment-info — i.e. a route that costs money."""
    return {path: operations for path, operations in spec["paths"].items()
            if any("x-payment-info" in op for op in operations.values())}


def test_every_paid_operation_carries_an_example(spec):
    """THE RULE. A paid operation with no example is a price with no product."""
    missing = []
    for path, operations in _paid_paths(spec).items():
        for method, operation in operations.items():
            example = (operation.get("responses", {})
                       .get("200", {})
                       .get("content", {})
                       .get("application/json", {})
                       .get("example"))
            if example is None:
                missing.append("%s %s" % (method.upper(), path))

    assert not missing, (
        "these paid operations show a price and no output, so a buyer cannot tell what "
        "it is buying: %s" % missing)


def test_the_example_is_the_one_source_of_truth(spec):
    """Not a copy written into the spec — the same object the /sample route serves."""
    for path, operations in _paid_paths(spec).items():
        expected = main._BAZAAR_OUTPUT_EXAMPLES.get(path)
        if expected is None:
            continue
        for method, operation in operations.items():
            got = (operation["responses"]["200"]["content"]["application/json"]
                   .get("example"))
            assert got == expected, (
                "%s %s carries an example that is not main._BAZAAR_OUTPUT_EXAMPLES[%r]; "
                "one fact in two places is how the two drift" % (method.upper(), path, path))


def test_a_paid_route_with_no_example_is_visible_rather_than_silent(spec):
    """The map must cover every paid path, or the rule above is vacuous for that path.

    This is the assertion that makes the loop in `openapi_spec` safe to trust: if a route
    is added to the spec and not to the map, this fails rather than the injection quietly
    skipping it.
    """
    uncovered = sorted(path for path in _paid_paths(spec)
                       if path not in main._BAZAAR_OUTPUT_EXAMPLES)

    assert not uncovered, (
        "these paid paths have no entry in main._BAZAAR_OUTPUT_EXAMPLES, so the spec "
        "injects nothing for them: %s" % uncovered)


def test_the_spec_now_has_examples_where_it_had_none(spec):
    """The measurement that started this, as an assertion over the served document."""
    import json

    body = json.dumps(spec)
    assert '"example"' in body, (
        "the served document must contain at least one example; on 04.12.2026 it "
        "contained none at all")
