# -*- coding: utf-8 -*-
"""A floor must say it is a floor, next to the number it qualifies.

WHY THIS FILE EXISTS. 402reviews paid for `/api/v1/verify-seller` and reported the
one defect the speed fix did not close:

    "the same route's own verdict says its 7-day window was not read end to end,
     so its totals are a MINIMUM and not a value"

**The verdict sentence was already correct** — it says *"these figures are a floor,
not a total"* — and that was exactly the problem. The caveat lived one field away
from the figures it qualifies, so a buyer reading `payer_analysis` could read every
number without ever meeting it. *A caveat the reader has to go looking for is a
caveat the number can be read without.*

WHAT WAS DONE, and the three ways it could have been done wrong:

  * the status is a **value**, not a sentence: `figures_are` at the top of the report
    and `counts_are_floors` INSIDE `payer_analysis`, which is the object the numbers
    are read from;
  * **one derivation, two placements** — `services.seller_audit.figure_status` — and
    a test below asserts the two placements agree, because two hand-written copies of
    one fact is how they drift;
  * **the marker is applied at SERVE time as well as build time.** A report cached
    before the field existed is replayed as-is, so without the serve-time stamp the
    caveat would be missing from exactly the answers produced before we learned to
    write it — the same replay defect the arbitrage rows had, in a second route.
"""
from __future__ import annotations

import os
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

import main  # noqa: E402
import services.seller_audit as sa  # noqa: E402

RECEIVER = "0x1111111111111111111111111111111111111111"


def _transfers():
    return [
        {"tx_hash": "0x" + "ab" * 32, "payer": "0x" + "22" * 20,
         "amount_usdc": 0.003, "block_number": 1},
        {"tx_hash": "0x" + "cd" * 32, "payer": "0x" + "22" * 20,
         "amount_usdc": 0.003, "block_number": 2},
    ]


def _report(read):
    """A report in each of the three states the engine can produce."""
    if read == "failed":
        return sa.build_audit([], None, receiver=RECEIVER, days=7,
                              failed_reason="no_rpc_configured")
    coverage = ({"complete": True, "scanned_blocks": 201_600, "failed_ranges": 0}
                if read == "clean" else
                {"complete": False, "scanned_blocks": 40_000, "failed_ranges": 16})
    return sa.build_audit(_transfers(), coverage, receiver=RECEIVER, days=7)


# ── the defect itself ──────────────────────────────────────────────────────

def test_a_partial_read_calls_its_figures_floors():
    report = _report("partial")
    assert report["read"] == "partial"
    assert report["figures_are"] == "floors", (
        "a report whose window was not read end to end must say so where the "
        "figures are, not only in prose: %r" % report["figures_are"])
    assert "FLOOR" in report["figures_are_note"].upper()


def test_the_marker_sits_inside_the_object_the_numbers_are_read_from():
    """THE PROMINENCE HALF. `payer_analysis` is where a buyer looks."""
    report = _report("partial")
    analysis = report["payer_analysis"]
    assert analysis["counts_are_floors"] is True
    assert "FLOOR" in analysis["counts_are_floors_note"].upper()
    # ...and the numbers are still numbers. The fix must not replace figures
    # with a warning; it must qualify them.
    for field in ("total_txs", "total_usdc", "unique_payers",
                  "external_unique_payers"):
        assert field in analysis, "%s disappeared behind the caveat" % field


def test_a_clean_read_says_the_figures_are_totals():
    """The other half: a marker that is always on says nothing."""
    report = _report("clean")
    assert report["figures_are"] == "complete"
    assert report["payer_analysis"]["counts_are_floors"] is False


def test_a_failed_read_says_there_are_no_figures_to_qualify():
    report = _report("failed")
    assert report["ok"] is False
    assert report["figures_are"] == "unknown"
    assert report["payer_analysis"]["counts_are_floors"] is False


def test_the_two_placements_cannot_drift():
    """One derivation, two placements — asserted, because two is where drift lives."""
    for read in ("clean", "partial", "failed"):
        report = _report(read)
        analysis = report["payer_analysis"]
        assert analysis["counts_are_floors_note"] == report["figures_are_note"], read
        assert (analysis["counts_are_floors"]
                == (report["figures_are"] == "floors")), read


def test_the_status_comes_from_one_function():
    """`figure_status` is the source; the report is not allowed to invent a third."""
    for read, expected in (("clean", "complete"), ("partial", "floors"),
                           ("failed", "unknown"), ("something-new", "complete")):
        label, note = sa.figure_status(read)
        assert label == expected, (read, label)
        assert note.strip()


# ── the replay case ────────────────────────────────────────────────────────

def test_an_old_cached_report_is_stamped_before_it_is_served():
    """A report cached BEFORE this field existed must not go out without it.

    This is the defect shape the arbitrage rows had: the scanner's rows are stored
    and replayed, so a caveat applied only at scan time is missing from exactly the
    answers a deploy serves. Here the stored object is a report, and the serve-time
    stamp is what makes the guarantee unconditional.
    """
    old = {"ok": True, "receiver": RECEIVER, "read": "partial",
           "coverage": {"complete": False},
           "payer_analysis": {"total_txs": 4, "unique_payers": 2},
           "verdict": "The window was not read end to end, so these figures are a floor."}
    assert "figures_are" not in old

    stamped = sa.stamp_figure_status(old)
    assert stamped["figures_are"] == "floors"
    assert stamped["payer_analysis"]["counts_are_floors"] is True
    # Idempotent: stamping twice cannot change the answer.
    again = sa.stamp_figure_status(dict(stamped))
    assert again["figures_are"] == stamped["figures_are"]
    assert (again["payer_analysis"]["counts_are_floors"]
            == stamped["payer_analysis"]["counts_are_floors"])


def test_the_route_stamps_the_cache_branch(monkeypatch):
    """The same guarantee through the ROUTE, which is where a buyer meets it."""
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.setattr(main, "FREE_TIER_LIMIT", 5)
    main._free_tier_usage.clear()

    old = {"ok": True, "receiver": RECEIVER, "read": "partial",
           "coverage": {"complete": False},
           "payer_analysis": {"total_txs": 4, "unique_payers": 2},
           "verdict": "floor, not a total"}
    monkeypatch.setattr(sa, "cached_audit", lambda receiver, days: dict(old))

    body = main.app.test_client().get(
        "/api/v1/verify-seller?receiver=%s" % RECEIVER).get_json()

    assert body["served_from_cache"] is True
    assert body["figures_are"] == "floors", (
        "the cached branch served a report whose figures were not marked: %r"
        % sorted(body))
    assert body["payer_analysis"]["counts_are_floors"] is True


# ── the promise, before the money ──────────────────────────────────────────

def test_the_listing_says_the_figures_can_be_floors():
    """The OpenAPI listing is what a buyer reads before paying $0.05."""
    doc = main.app.test_client().get("/openapi.json").get_json()
    desc = doc["paths"]["/api/v1/verify-seller"]["get"]["description"]
    assert "floor" in desc.lower(), (
        "the listing promises figures without saying they can be floors: %r" % desc)
    assert len(desc) < 400, (
        "the description entered the 400-500 band x402lint warns about: %d" % len(desc))


def test_the_free_sample_shows_the_marker_before_anyone_pays():
    """A buyer must be able to see the shape, including the caveat, for free."""
    example = main._BAZAAR_OUTPUT_EXAMPLES["/api/v1/verify-seller"]
    assert example["figures_are"] == "complete"
    assert example["payer_analysis"]["counts_are_floors"] is False
    # And the example cannot drift from the function that produces the real one.
    assert example["figures_are_note"] == sa.figure_status("clean")[1]
    assert (example["payer_analysis"]["counts_are_floors_note"]
            == sa.figure_status("clean")[1])

    body = main.app.test_client().get("/api/v1/verify-seller/sample").get_json()
    served = body["output_example"]
    assert served["figures_are"] == "complete"
    assert "counts_are_floors" in served["payer_analysis"]
