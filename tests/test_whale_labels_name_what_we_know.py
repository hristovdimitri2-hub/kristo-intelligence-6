# -*- coding: utf-8 -*-
"""Whale labels must name what we know, and must keep saying `unknown` where we do not.

WHY THIS FILE EXISTS. `joey` at 402reviews measured our whale feed and reported two things about the
labels and one about the rows:

* **"Morpho and mint/burn (zero address) unlabelled"** — both read `unknown`. The zero address is
  neither unknown nor a counterparty: a `Transfer` FROM it is a mint, TO it is a burn.
* **"flash-loan legs listed as whale moves"** — a flash loan is atomic, so a large borrow, its use
  and its repayment sit inside ONE transaction. Each leg is a real transfer above the threshold and
  the net position change is nothing, so counted separately one operation reads as several moves.

**AND THE GUARD HERE IS TWO-SIDED ON PURPOSE.** The value of `unknown` is that it means something;
a label map that grows without a source erodes it. So one test proves the zero address and the known
contracts are NAMED, and another proves a random address still is not.
"""
from __future__ import annotations

import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

from integrations.dashboard_store import (  # noqa: E402
    KNOWN_CONTRACTS,
    ZERO_ADDRESS,
    _label_address,
)

MORPHO = "0xbbbbbbbbbb9cc5e90e3b3af64bdaf62c37eeffcb"


def test_the_zero_address_is_named_and_is_not_a_party():
    """`unknown` about the zero address is a WRONG ANSWER dressed as caution."""
    label = _label_address(ZERO_ADDRESS)
    assert label != "unknown", "the zero address is perfectly well known"
    assert "mint" in label.lower() or "burn" in label.lower(), (
        "the label must say what it IS — a mint or a burn — not merely that it is special")


def test_a_known_contract_gets_its_name():
    assert _label_address(MORPHO) == "Morpho Blue (lending)"
    assert _label_address(MORPHO.upper().replace("0X", "0x")) == "Morpho Blue (lending)", (
        "the lookup is case-insensitive, as every address comparison in this repository is")


def test_an_unknown_address_still_reads_unknown():
    """THE OTHER SIDE. A label map that grows without a source makes `unknown` meaningless."""
    assert _label_address("0x" + "aa" * 20) == "unknown"
    assert _label_address("") == "unknown"
    assert _label_address("not-an-address") == "unknown"


def test_every_known_contract_is_lowercase_so_lookup_cannot_miss():
    """The map is compared against a lowercased address; a mixed-case key would never match."""
    for address in KNOWN_CONTRACTS:
        assert address == address.lower(), "%s is not lowercase" % address
        assert address.startswith("0x") and len(address) == 42, "%s is not an address" % address


def test_the_feed_flags_legs_that_share_a_transaction():
    """A flash loan cannot be told from a genuine multi-leg move — so the legs are published."""
    import main
    with main.app.test_request_context("/api/v1/whaleflow"):
        response = main.api_whaleflow()
    body = response.get_json() if hasattr(response, "get_json") else response
    assert "many_legs_in_one_transaction" in body
    assert "legs_note" in body, "the feed must say what it can and cannot tell apart"
    assert "cannot tell" in body["legs_note"]
    for whale in body.get("whales") or []:
        assert "legs_in_this_transaction" in whale
        assert isinstance(whale["atomic_legs"], bool)
