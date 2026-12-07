# -*- coding: utf-8 -*-
"""The audit must try every RPC candidate, not just the first.

WHY THIS FILE EXISTS. A paying third party's probe on 02.12.2026 found
`/api/v1/verify-seller` returning `read: partial`, `scanned_blocks: 0` and sixteen failed
ranges after a 21-second wait. The cause was that `audit_receiver` used `candidates[0]`
alone, and the first candidate — `mainnet.base.org` — refuses `eth_getLogs` with a topic
filter at every range measured:

    endpoint                     50000  10000   5000   2000   1000    500    100
    mainnet.base.org               ERR    ERR    ERR    ERR    ERR    ERR    ERR
    base.drpc.org                  ERR    ERR    ERR    ERR    ERR    ERR     0L
    base-rpc.publicnode.com         3L     0L     0L     0L     0L     0L     0L

So the adaptive halving spent the whole budget descending toward a size that endpoint would
never accept, and the endpoint that could answer was never dialled.

**These tests assert the WIRING and not the shape of a transfer.** They give the engine a
candidate list whose first entry scans nothing and whose second does, and assert that the
second was dialled and that its coverage is what the report carries. That is the assertion
that would have caught the defect, and it does not depend on the scanner's internal record
format.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services import seller_audit  # noqa: E402

#: The canonical EIP-55 form. Carried the wrong checksum (uppercase `B` at position 26) until
#: 07.12.2026, written by hand rather than read from the one place it lives.
RECEIVER = "0xB4FcF8ef52b5DC275924AeD2baE94FE6cb7fC844"
SCANNED = 432001


def _patch(monkeypatch, candidates, scanned_by_host, raise_for=()):
    """Point the engine at a candidate list and decide what each endpoint reports."""
    import config
    import scripts.competitor_recon as recon

    monkeypatch.setattr(config, "base_rpc_candidates", lambda: tuple(candidates),
                        raising=False)
    calls = []

    def fake_fetch(url, receiver, **kwargs):
        calls.append(url)
        host = url.split("://", 1)[-1].split("/")[0]
        stats = kwargs.get("stats")
        if host in raise_for:
            raise RuntimeError("endpoint refused the query")
        if stats is not None:
            stats.update({"scanned_blocks": scanned_by_host.get(host, 0),
                          "complete": scanned_by_host.get(host, 0) > 0,
                          "reason": None if scanned_by_host.get(host, 0) else "time_budget",
                          "chunks": 9, "split_retries": 0, "failed_ranges": []})
        return []

    monkeypatch.setattr(recon, "fetch_incoming_transfers", fake_fetch, raising=True)
    return calls


def test_a_dead_first_endpoint_does_not_end_the_read(monkeypatch):
    """The second candidate must be dialled when the first scans nothing."""
    candidates = ["https://dead.example", "https://good.example"]
    calls = _patch(monkeypatch, candidates,
                   {"dead.example": 0, "good.example": SCANNED})

    report = seller_audit.audit_receiver(RECEIVER, days=1)
    coverage = report.get("coverage") or {}

    assert "https://dead.example" in calls, "the first candidate must be tried"
    assert "https://good.example" in calls, (
        "a candidate that scanned zero blocks must not end the read; the next one has "
        "to be dialled, and that is the defect this file exists for")
    assert coverage.get("scanned_blocks") == SCANNED, (
        "the report must carry the reading that actually worked, not the failed one")


def test_an_endpoint_that_raises_is_followed_by_the_next(monkeypatch):
    """An exception from one endpoint is a reason to try the next, not to give up."""
    candidates = ["https://broken.example", "https://good.example"]
    calls = _patch(monkeypatch, candidates,
                   {"broken.example": 0, "good.example": SCANNED},
                   raise_for=("broken.example",))

    report = seller_audit.audit_receiver(RECEIVER, days=1)
    coverage = report.get("coverage") or {}

    assert calls == ["https://broken.example", "https://good.example"]
    assert coverage.get("scanned_blocks") == SCANNED


def test_the_report_says_how_many_endpoints_were_tried(monkeypatch):
    """When nothing scanned, the coverage must say how many were tried.

    Without it a reader cannot tell a dead chain from dead endpoints, and that
    distinction is the whole reason this defect took a paid probe to find.
    """
    candidates = ["https://a.example", "https://b.example"]
    _patch(monkeypatch, candidates, {"a.example": 0, "b.example": 0})

    report = seller_audit.audit_receiver(RECEIVER, days=1)
    coverage = report.get("coverage") or {}
    assert coverage.get("endpoint_attempts") == 2
    assert coverage.get("endpoints_tried") == ["a.example", "b.example"]


def test_an_explicit_endpoint_is_used_alone(monkeypatch):
    """A caller that names an endpoint is giving an instruction, not a hint."""
    calls = _patch(monkeypatch, ["https://configured.example"],
                   {"configured.example": SCANNED})
    seller_audit.audit_receiver(RECEIVER, days=1, rpc_url="https://only.example")
    assert calls == ["https://only.example"], (
        "an explicitly named endpoint must not be joined by the configured candidates")


def test_no_candidate_at_all_is_reported_not_raised(monkeypatch):
    """A configuration with no RPC answers honestly; it does not raise at a payer."""
    import config
    monkeypatch.setattr(config, "base_rpc_candidates", lambda: (), raising=False)
    report = seller_audit.audit_receiver(RECEIVER, days=1)
    assert report.get("read") in ("failed", "partial")
    assert "no_rpc" in str(report)
