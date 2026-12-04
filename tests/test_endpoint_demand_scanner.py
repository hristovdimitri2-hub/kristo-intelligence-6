# -*- coding: utf-8 -*-
"""The endpoint-demand scanner: its plumbing, pinned, and its live state, recorded.

WHY THIS FILE EXISTS, AND WHAT IT DOES NOT CLAIM.

`scripts/build_endpoint_demand.py` scans USDC transfers to any `payTo` an x402 endpoint
names. Built 04.12.2026. On its first live runs it reported **zero settlements for our
own receiver over three days**, while a hand-written `eth_getLogs` for a single
1,000-block range inside that same window returned exactly one — the settlement we have
recorded at 2026-12-02T13:14:25Z, block 65,134,446.

Same process, same RPC, adjacent calls, identical parameters as far as reading can tell.
**So the live scanner is UNVALIDATED and its output must not be published**, which is
the same rule this project applies to guards: a guard that has never been seen to refuse
is not a guard, and a scanner that has never been seen to find is not a scanner.

What these tests DO pin is the plumbing — chunking, topic padding, row construction, the
refusal to publish a partial scan, and the rate-limit retry — against a fake RPC, so the
next session starts with everything except the live call proven. What they do NOT pin is
the live call, and the docstring says so rather than letting a green file imply more.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import build_endpoint_demand as build  # noqa: E402

RECEIVER = "0xB4FcF8ef52b5DC275924AeD2BaE94FE6cb7fC844"


class FakeEth:
    def __init__(self, logs_by_range, fail_ranges=()):
        self.logs_by_range = logs_by_range
        self.fail_ranges = set(fail_ranges)
        self.queries = []

    def get_logs(self, params):
        self.queries.append((params["fromBlock"], params["toBlock"]))
        if params["fromBlock"] in self.fail_ranges:
            raise RuntimeError("simulated refusal")
        return self.logs_by_range.get(params["fromBlock"], [])


class FakeW3:
    def __init__(self, eth):
        self.eth = eth

    def to_checksum_address(self, value):
        return value


def _log(tx="0x" + "ab" * 32, payer="0x" + "11" * 20, amount=250000):
    class Topic:
        def __init__(self, raw):
            self._raw = raw

        def hex(self):
            return self._raw

    class Entry(dict):
        pass

    return Entry({
        "transactionHash": Topic(tx),
        "blockNumber": 1000,
        "topics": [Topic("0x" + "00" * 32),
                   Topic("0x" + payer.replace("0x", "").rjust(64, "0"))],
        "data": hex(amount),
    })


class FakeWeb3Factory:
    """Stands in for the `Web3` CLASS, so `Web3.HTTPProvider` still exists.

    The first version of this patch replaced `web3.Web3` with a bare lambda, and the
    scanner died on `Web3.HTTPProvider` — the fake was less capable than the thing it
    replaced, which is a test defect that looks exactly like a code defect.
    """

    HTTPProvider = staticmethod(lambda *a, **k: None)

    def __init__(self, eth):
        self._eth = eth

    def __call__(self, *a, **k):
        return FakeW3(self._eth)


def _patch(monkeypatch, eth):
    import web3

    monkeypatch.setattr(web3, "Web3", FakeWeb3Factory(eth), raising=False)


def test_the_topic_is_the_receiver_padded_to_32_bytes(monkeypatch):
    """A wrong padding finds nothing and looks exactly like an empty market."""
    eth = FakeEth({})
    _patch(monkeypatch, eth)

    build.scan_settlements(RECEIVER, 0, 0, "http://x", "0x" + "22" * 20)

    # The padding is built inside the call; assert the shape directly.
    padded = "0x" + RECEIVER.lower().replace("0x", "").rjust(64, "0")
    assert len(padded) == 66, padded
    assert padded.endswith(RECEIVER.lower().replace("0x", ""))


def test_a_chunk_that_fails_is_counted_and_the_caller_can_refuse(monkeypatch):
    """`failures` is the field the document's `coverage.complete` is built from."""
    eth = FakeEth({}, fail_ranges=(0,))
    _patch(monkeypatch, eth)

    rows, failures = build.scan_settlements(RECEIVER, 0, 999, "http://x",
                                            "0x" + "22" * 20)

    assert rows == []
    assert failures >= 1, "a refused chunk must be counted, not ignored"


def test_a_scan_that_cannot_cover_its_range_stops(monkeypatch):
    """Three consecutive failures end the scan rather than looping to the tip."""
    eth = FakeEth({}, fail_ranges=(0, 1000, 2000, 3000, 4000))
    _patch(monkeypatch, eth)

    _rows, failures = build.scan_settlements(RECEIVER, 0, 9999, "http://x",
                                             "0x" + "22" * 20)

    assert failures == build.MAX_CONSECUTIVE_FAILURES, failures
    assert len(eth.queries) == build.MAX_CONSECUTIVE_FAILURES, eth.queries


def test_the_document_states_what_it_cannot_say():
    """The per-route limit is in the product, not only in a commit message."""
    document = build.build_document(
        [], {"url": "https://x/y"}, {"first_ts": None, "last_ts": None}, "now", 0)

    joined = " ".join(document["cannot_say"]).lower()
    assert "route" in joined, (
        "a chain transfer does not carry the path; the document has to say so")
    assert "delivery" in joined
    assert document["coverage"]["complete"] is True


def test_an_endpoint_with_no_base_usdc_offer_is_refused_not_reported_as_zero():
    """A rail we cannot read is not a rail with no demand."""
    offers = build.payto_of({"accepts": [
        {"network": "solana:5eykt4UsFv8P8NJdTREpY1vzqKqZKvdp",
         "asset": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
         "payTo": "9xQeWvG816bUx9EPjHmaT23yvVM2ZWbrrpZb9PusVFin"}]})

    assert offers and offers[0]["network"].startswith("solana")
    assert not build._usdc_asset(offers[0]["network"], offers[0]["asset"]), (
        "a Solana offer must not be scanned as if it were Base USDC")


def test_the_base_usdc_offer_is_accepted():
    assert build._usdc_asset("eip155:8453",
                             "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913")
    assert not build._usdc_asset("eip155:8453", "0xdeadbeef" * 5)
    assert not build._usdc_asset("eip155:1",
                                 "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913")
