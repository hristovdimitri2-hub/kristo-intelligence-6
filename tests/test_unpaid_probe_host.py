"""Guards for `scripts/unpaid_probe_host.py`, written the day its reader stopped reading.

WHAT THESE TESTS EXIST FOR. The tool's first run against another host reported **54 of 54
declared routes with no amount parsed**, and the host was clean: their authoritative terms
sit in a base64 `PAYMENT-REQUIRED` header while their body carries only a readable
`price_usdc`. *The tool had silently narrowed itself to one place where a price can live,
which is the §FD failure wearing a result -- a reader that stops reading still answers and
its answer looks like a reading.* So the header parser is tested directly, the body's
non-standard price is tested to stay a SEPARATELY LABELLED value rather than being
preferred or dropped, and the limit sentence is tested to exist and to name the paid path.

WHY IT LIVES IN `scripts/` AND NOT `_tools/`: *`_tools/` is gitignored, so a tool there is
invisible to CI and to anyone who clones this repository.* **§CW tells a third party to
re-run this measurement, and a re-run instruction pointing at a directory that exists only
on the machine that wrote the letter is not a re-run.** The first version of this test
imported the tool from `_tools/`, which would have failed on a fresh clone the moment CI
ran — the same defect as a documented command that cannot be run.*
"""
from __future__ import annotations

import base64
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import unpaid_probe_host as probe  # noqa: E402


def _header(accepts):
    doc = {"x402Version": 2, "accepts": accepts}
    raw = base64.b64encode(json.dumps(doc).encode("utf-8")).decode("ascii")
    return {"PAYMENT-REQUIRED": raw}


def test_the_amount_is_read_from_the_payment_required_header():
    """The defect that produced "54 of 54 with no amount parsed" was this, missing."""
    headers = _header([{"scheme": "exact", "amount": "1000", "asset": "USDC"}])
    amount, _ = probe.amount_from_headers(headers)
    assert amount == "1000"


def test_the_header_is_found_whatever_case_the_server_uses():
    """`payment-required` as sent by a real server, and PAYMENT-REQUIRED as documented."""
    headers = _header([{"amount": "2500"}])
    lowered = {k.lower(): v for k, v in headers.items()}
    assert probe.amount_from_headers(lowered)[0] == "2500"


def test_a_missing_header_is_reported_as_missing_and_not_as_a_price():
    assert probe.amount_from_headers({}) == (None, None)
    assert probe.amount_from_headers({"Content-Type": "application/json"}) == (None, None)


def test_an_unparsable_header_is_a_finding_and_not_a_crash():
    """A 402 whose terms cannot be decoded must not take the probe down with it."""
    assert probe.amount_from_headers({"PAYMENT-REQUIRED": "not base64 at all!!"}) == (None, None)


def test_the_body_price_is_kept_apart_from_the_atomic_amount():
    """`price_usdc: "0.001"` and `amount: "1000"` are the same price and not the same
    string, so a comparison that mixes them reports an overcharge as a match."""
    body = {"price_usdc": "0.001", "tool": "/v1/model-quote"}
    assert probe.price_string_of(body) == "0.001"
    assert probe.amount_of(body) is None  # a readable price is not an accepts[] amount


def test_the_atomic_amount_is_read_from_a_standard_body():
    body = {"accepts": [{"maxAmountRequired": "50000"}]}
    assert probe.amount_of(body) == "50000"


def test_the_run_always_states_what_it_cannot_say():
    """A clean 402 count quoted as a quality score is the failure this prevents."""
    text = probe.LIMIT.lower()
    assert "unpaid" in text
    assert "paid call delivers" in text


def test_the_modules_limit_is_the_one_printed():
    """The constant and the output must be the same string, or the test guards a
    sentence the tool no longer prints."""
    source = (ROOT / "scripts" / "unpaid_probe_host.py").read_text(encoding="utf-8")
    assert "print(LIMIT)" in source


def test_the_tool_is_somewhere_a_clone_can_run_it():
    """The defect this test exists for: the tool was written into `_tools/`, which is
    gitignored, while a letter was sent telling a stranger to re-run it."""
    assert (ROOT / "scripts" / "unpaid_probe_host.py").is_file()
    assert not (ROOT / "_tools" / "unpaid_probe_host.py").exists()
