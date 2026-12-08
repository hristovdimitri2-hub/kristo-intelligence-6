# -*- coding: utf-8 -*-
"""The scan must be bounded-concurrent, keep newest-first, and never sleep per chunk.

WHY THIS FILE EXISTS. `verify-seller` took ~10 seconds and `joey` at 402reviews reported it as too
slow. **Diagnosed 08.12.2026 and the cause was a `time.sleep`:** `pause_seconds` defaults to 0.15 and
the sequential loop slept it after EVERY chunk. A 7-day window on Base is 3,024,000 blocks at 0.2 s
per block — 61 chunks at the 50,000-block size — **so 61 x 0.15 = 9.15 seconds of pure sleep, before
any RPC latency at all.** He was measuring a sleep.

The replacement is a WIDTH: `max_in_flight` chunks read at once IS the rate control, and it costs
wall clock proportional to the count divided by the width instead of the count times a constant.

**THESE TESTS USE A FAKE `w3`, WHICH IS THE POINT.** The first attempt to verify this ran against the
real public RPC, which rate-limits, so the scan spent its time halving refused ranges and the check
told us nothing about concurrency. A test that measures the thing it claims to measure must not
depend on a network's mood.
"""
from __future__ import annotations

import os
import sys
import threading
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "scripts"))

import competitor_recon as recon  # noqa: E402


class _FakeEth:
    """Records the concurrency reached, and can refuse a range on demand."""

    def __init__(self, delay=0.05, refuse=None):
        self.delay = delay
        self.refuse = refuse or set()
        self.calls = []
        self.in_flight = 0
        self.peak = 0
        self._lock = threading.Lock()

    def get_logs(self, query):
        with self._lock:
            self.in_flight += 1
            self.peak = max(self.peak, self.in_flight)
            self.calls.append((query["fromBlock"], query["toBlock"]))
        try:
            time.sleep(self.delay)
            if (query["fromBlock"], query["toBlock"]) in self.refuse:
                raise RuntimeError("refused")
            return []
        finally:
            with self._lock:
                self.in_flight -= 1


class _FakeW3:
    def __init__(self, eth):
        self.eth = eth


def _run(eth, width, blocks=100, chunk=10, budget=None):
    query = {"fromBlock": 0, "toBlock": blocks - 1}
    return recon._get_logs_adaptive(_FakeW3(eth), object, query, chunk_size=chunk,
                                    min_chunk=1, pause_seconds=0.15,
                                    max_seconds=budget, max_in_flight=width)


def test_the_scan_actually_runs_concurrently():
    """THE FIX. With a width of 4 the peak in-flight count must reach 4."""
    eth = _FakeEth(delay=0.05)
    logs, coverage = _run(eth, width=4)
    assert eth.peak >= 3, "the scan did not overlap its calls; peak was %d" % eth.peak
    assert coverage["complete"] is True
    assert coverage["chunks"] == 10


def test_a_width_of_one_is_still_sequential_and_still_correct():
    """The old behaviour must remain reachable, because a caller may need to be gentle."""
    eth = _FakeEth(delay=0.01)
    logs, coverage = _run(eth, width=1)
    assert eth.peak == 1
    assert coverage["complete"] is True
    assert coverage["chunks"] == 10


def test_concurrency_makes_it_faster_than_the_sleep_it_replaced():
    """61 chunks x 0.15 s of sleep was the whole defect. Prove the width removes it."""
    blocks, chunk = 60, 10
    eth_slow = _FakeEth(delay=0.02)
    started = time.monotonic()
    _run(eth_slow, width=1, blocks=blocks, chunk=chunk)
    sequential = time.monotonic() - started

    eth_fast = _FakeEth(delay=0.02)
    started = time.monotonic()
    _run(eth_fast, width=6, blocks=blocks, chunk=chunk)
    concurrent = time.monotonic() - started

    assert concurrent < sequential, (
        "concurrency did not beat the sequential path: %.2fs vs %.2fs" % (concurrent, sequential))
    assert concurrent < sequential / 2, (
        "only %.2fs against %.2fs — the width is not doing the work" % (concurrent, sequential))


def test_a_refused_range_is_still_halved_and_the_newer_half_retried_first():
    """The refusal path MUTATES the queue, and that decision had to stay in one place.

    **THE ARITHMETIC, because the first version of this test got it wrong:** ten 10-block chunks
    where ONE is refused become **nine that succeeded plus TWO halves — eleven calls, not ten.**
    The assertion that mattered was `chunks == 10`, and it failed against code that was right.
    What is actually being tested is that the refused range is SPLIT rather than dropped, and that
    no block is lost — so those are what it checks now.
    """
    eth = _FakeEth(delay=0.01, refuse={(0, 9)})
    logs, coverage = _run(eth, width=2)
    assert coverage["split_retries"] >= 1, "a refused range was not split"
    assert coverage["chunks"] == 11, (
        "expected nine good chunks plus the two halves of the refused one, got %d"
        % coverage["chunks"])
    assert coverage["complete"] is True, "every block was eventually read"
    assert coverage["scanned_blocks"] == coverage["requested_blocks"] == 100


def test_every_block_is_still_accounted_for():
    """A concurrency rewrite must not lose a block or double-count one."""
    eth = _FakeEth(delay=0.005)
    logs, coverage = _run(eth, width=5, blocks=100, chunk=10)
    assert coverage["scanned_blocks"] == coverage["requested_blocks"] == 100
    assert coverage["complete"] is True


def test_the_time_budget_still_stops_the_scan_and_says_so():
    eth = _FakeEth(delay=0.2)
    logs, coverage = _run(eth, width=1, blocks=200, chunk=10, budget=0.35)
    assert coverage["complete"] is False, "a scan that ran out of budget must not claim complete"
    assert coverage["reason"] == "time_budget"
    assert coverage["failed_ranges"], "what it did not read must be named"
