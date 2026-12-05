# -*- coding: utf-8 -*-
"""The published client must send a header a STRICT facilitator accepts.

WHY THIS FILE EXISTS. On 04.12.2026 this project paid a real seller 0.25 USDC with its own
money, and the first attempt was refused:

    base64url, padding stripped   -> 400 {"error":"invalid_payload"}
    standard base64, stripped     -> 400 {"error":"invalid_payload"}
    standard base64, WITH padding -> 200, settled on chain

`kristo_x402_client` emitted the first of those. **Our own server accepts both alphabets**,
so every test we had passed and the defect was invisible — right up to the first seller
who reads the spec strictly. A client that only sends the form its own server happens to
accept is a client that fails in the field, and nothing in the exchange explains why.

The fix is in `_to_base64url`, whose name is now the only thing url-safe about it. The
DECODER stays permissive on purpose: a seller may send a header in the old form, and a
client that refused to read it would break every caller written against the old release.
"""
from __future__ import annotations

import base64
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "packages",
    "x402-client-python"))

from kristo_x402_client import (  # noqa: E402
    _from_base64url, _to_base64url, build_payment_signature_header)

#: The exact shape that settled on chain, including a payload long enough to produce
#: `+` and `/` in the standard alphabet — which is the whole point: a short payload can
#: encode identically in both alphabets and would pass either way.
PAYLOAD = {
    "x402Version": 2,
    "accepted": {"scheme": "exact", "network": "eip155:8453",
                 "amount": "250000",
                 "asset": "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",
                 "payTo": "0x932f750F468988822a0c8490e1Bda503Bc7613cA",
                 "maxTimeoutSeconds": 300,
                 "extra": {"name": "USD Coin", "version": "2"}},
    "payload": {"signature": "0x" + "ab" * 65,
                "authorization": {"from": "0x" + "cd" * 20,
                                  "to": "0x" + "ef" * 20,
                                  "value": "250000",
                                  "validAfter": "0", "validBefore": "1796423461",
                                  "nonce": "0x" + "12" * 32}},
    # NOT part of the protocol: a one-character field that pushes the JSON to a byte
    # length whose base64 needs padding. Without it the fixture encodes IDENTICALLY in
    # both alphabets and no assertion about the alphabet can fail on it — which is how
    # the first version of this test passed against the defect it was written for. The
    # guard below asserts this property rather than trusting it.
    "note": "x",
}


def test_the_header_is_standard_base64_with_padding():
    """The three-line measurement, as an assertion.

    THE FIRST VERSION OF THIS TEST PASSED AGAINST THE DEFECT. It asserted "no `-` or `_`"
    and "padded or a multiple of four" — and the fixture happened to encode identically in
    both alphabets AND to a length divisible by four, so restoring the url-safe encoder
    left it green. **A test that passes against the defect is not a test**, and the comment
    warning about short payloads was already in this file when it happened.

    So the assertion is now exact: **the header must equal `base64.b64encode` of the same
    JSON**, byte for byte. That catches the padding, the alphabet, and anything else, with
    no luck involved.
    """
    raw = json.dumps(PAYLOAD, separators=(",", ":")).encode("utf-8")
    encoded = _to_base64url(raw.decode("utf-8"))

    assert encoded == base64.b64encode(raw).decode("ascii"), (
        "the header must be byte-for-byte standard base64; the url-safe form with padding "
        "stripped is what a strict facilitator refused with 400 invalid_payload")
    assert base64.b64decode(encoded) == raw


def test_the_fixture_actually_exercises_the_alphabet_difference():
    """The fixture must be capable of failing, or the test above proves nothing.

    A payload that encodes to the same string in both alphabets — no `+`, no `/`, length
    divisible by four — cannot distinguish the two forms at all.
    """
    raw = json.dumps(PAYLOAD, separators=(",", ":")).encode("utf-8")
    standard = base64.b64encode(raw).decode("ascii")
    urlsafe = base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")

    assert standard != urlsafe, (
        "this fixture encodes identically in both alphabets, so no assertion about the "
        "alphabet can fail on it — lengthen or vary PAYLOAD")


def test_the_public_builder_emits_the_standard_form():
    header = build_payment_signature_header(
        PAYLOAD["payload"]["signature"],
        PAYLOAD["payload"]["authorization"],
        PAYLOAD["accepted"])

    decoded = json.loads(base64.b64decode(header))
    assert decoded["x402Version"] == 2
    assert decoded["accepted"]["payTo"] == PAYLOAD["accepted"]["payTo"]

    # EXACT EQUALITY against the standard encoding of the same dict. An earlier version of
    # this assertion compared against the url-safe form and failed on the FIXED code —
    # because this payload's two encodings happen to coincide, so `!=` is false for a
    # correct header. The assertion has to be about the encoding, not about the difference
    # between two encodings that may not differ at all.
    expected = base64.b64encode(json.dumps({
        "x402Version": 2,
        "accepted": PAYLOAD["accepted"],
        "payload": {"signature": PAYLOAD["payload"]["signature"],
                    "authorization": PAYLOAD["payload"]["authorization"]},
    }, separators=(",", ":")).encode("utf-8")).decode("ascii")
    assert header == expected, (
        "the builder must emit byte-for-byte standard base64 with padding")


def test_the_decoder_still_reads_the_OLD_form():
    """Permissive on purpose: refusing it would break callers written for the old release."""
    raw = json.dumps(PAYLOAD, separators=(",", ":"))
    old = base64.urlsafe_b64encode(raw.encode()).decode().rstrip("=")

    assert json.loads(_from_base64url(old))["x402Version"] == 2
    # ...and the new form too, and without padding as well.
    assert json.loads(_from_base64url(base64.b64encode(raw.encode()).decode()))["x402Version"] == 2
    assert json.loads(_from_base64url(base64.b64encode(raw.encode()).decode().rstrip("=")))["x402Version"] == 2


def test_our_own_server_still_accepts_both_alphabets():
    """The fix must not break the pair we already ship.

    The server decodes both (see `tests/test_payment_recovery.py`, which pins the standard
    and url-safe forms side by side), and that leniency is why this defect was invisible
    here and visible on the first strict seller.
    """
    import main

    client = main.app.test_client()
    raw = json.dumps(PAYLOAD, separators=(",", ":"))
    for label, value in (
            ("standard padded", base64.b64encode(raw.encode()).decode()),
            ("urlsafe stripped", base64.urlsafe_b64encode(raw.encode()).decode().rstrip("=")),
    ):
        response = client.get("/api/stats", headers={"PAYMENT-SIGNATURE": value})
        assert response.status_code != 400, (
            "%s was rejected with 400 by our own server — the two alphabets are supposed "
            "to be tolerated here" % label)
