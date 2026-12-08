# -*- coding: utf-8 -*-
"""A transfer that moved nothing is not evidence that anyone paid.

WHY THIS FILE EXISTS. `wg-identity#59` — *"Planted payees: an address the agent never paid,
written into its own payment history"* — measures an attack that costs gas and nothing else:

    transferFrom(agent, planted, 0)

**needs no approval, because the amount is zero**, and the token still emits a normal `Transfer`
log with the agent as the sender. On a fake token the contract emits whatever log it likes. Their
measurement over 5 June – 3 December 2026: **123,432 planted transfers across 3,352 agent wallets,
18,528 planted addresses copying 8,161 real ones**, one transaction covering hundreds of wallets.

`build_endpoint_demand.build_document` counted every row it was given: each one incremented
`settlements`, each new address became a `distinct_payer`, and each added exactly 0.00 USDC — so
**the two headline numbers of a product that sells "is anyone paying this endpoint" were
inflatable for the price of gas, by anyone, and the honest third number hid it.**

These tests pin the rule and the disclosure that goes with it.
"""
from __future__ import annotations

import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "scripts"))

import build_endpoint_demand as scanner  # noqa: E402


def _row(payer, amount, block=100, ts="2026-12-01T00:00:00+00:00"):
    return {"tx": "0x" + "ab" * 32, "block": block, "payer": payer,
            "amount": amount, "ts": ts}


ENDPOINT = {"url": "https://example.test/api", "scanned_payTo": "0x" + "11" * 20}
WINDOW = {"block_from": 1, "block_to": 2, "first_ts": None, "last_ts": None}


def _build(rows):
    return scanner.build_document(rows, ENDPOINT, WINDOW, "2026-12-08T00:00:00+00:00",
                                 failures=0, unreadable=0)


def test_a_zero_value_transfer_is_not_a_settlement():
    """THE ATTACK, in one row: `transferFrom(agent, planted, 0)`."""
    doc = _build([_row("0x" + "aa" * 20, 0)])
    assert doc["totals"]["settlements"] == 0, (
        "a zero-value transfer was counted as a settlement — that is the whole attack")
    assert doc["totals"]["distinct_payers"] == 0, (
        "a zero-value transfer created a distinct payer")


def test_the_attack_cannot_inflate_the_two_headline_numbers():
    """200 planted zero-value rows must leave the payer count untouched."""
    real = [_row("0x" + "aa" * 20, 10_000)]
    planted = [_row("0x%040x" % (0xbb0000 + i), 0) for i in range(200)]
    doc = _build(real + planted)
    assert doc["totals"]["settlements"] == 1
    assert doc["totals"]["distinct_payers"] == 1
    assert doc["totals"]["usdc"] == 10_000


def test_the_rejection_is_counted_and_published():
    """A measurement that discards input without saying so is the defect, not the fix."""
    doc = _build([_row("0x" + "aa" * 20, 10_000)] + [_row("0x" + "bb" * 20, 0)] * 7)
    assert doc["coverage"]["zero_value_rows_rejected"] == 7, (
        "the document must say how much input it dropped, not drop it silently")


def test_real_settlements_are_untouched():
    """The guard must not eat the product.

    The amounts here are the values `build_document` receives, which are ALREADY USDC — the
    scanner divides the raw log value by 1e6 at the row level (`build_endpoint_demand.py:242`).
    The first version of this test passed atomic units and expected 0.015001, which failed
    against code that was right: **a fixture with the wrong units looks exactly like a defect in
    the thing under test**, the same trap as the `0x0x…` address in the route tests.
    """
    rows = [_row("0x" + "aa" * 20, 10_000), _row("0x" + "bb" * 20, 5_000),
            _row("0x" + "aa" * 20, 1)]
    doc = _build(rows)
    assert doc["totals"] == {"settlements": 3, "distinct_payers": 2, "usdc": 15_001}
    assert doc["coverage"]["zero_value_rows_rejected"] == 0
    assert len(doc["settlements"]) == 3
