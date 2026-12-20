# -*- coding: utf-8 -*-
"""A published arrivals figure must carry the window it was measured over.

WHY THIS FILE EXISTS. Four crawlers publish a number for this service, and
checking those numbers before quoting them back turned up the same defect three
times: `x402station` reads 199,669 in one document and 92,468 in another, and
`Agent402` has three figures — 151,318 / 115,162 / 114,896. **Each was true when
it was measured and none of them says when**, so no letter could be written
against any of them. `scripts/record_arrival_windows.py` is the fix: it reads the
demand census, whose window is computed from the rows actually found, and writes a
dated snapshot in which every row repeats the window.

The rule this file enforces is the reviewer's, made mechanical rather than
remembered: **a number without a window is not a number.** So there is a test that
no figure in the committed snapshot lacks one, and a test that the snapshot is
still the one taken from the census that is actually on disk — because the census
is refreshed on demand, and a snapshot that describes last month's census while
sitting beside this month's is exactly the stale copy this project keeps finding.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from datetime import datetime, timezone

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from scripts import record_arrival_windows as record  # noqa: E402

# ── THE FIXTURES, NOT THE PRIVATE DATA (20.12.2026) ───────────────────────
# `snapshots/` moved to `kristo-intelligence-data` on 19.12.2026 and a test that needs it
# fails in CI. **What this file protects is a STRUCTURE** -- that a published arrivals figure
# carries the window it was measured over -- *and that property does not need a real payer row
# to be true.* The fixture carries the same shape and the same window values the assertions
# already name.
_FIX = os.path.join(ROOT, "tests", "fixtures")
CENSUS = os.path.join(_FIX, "demand_census.json")
SNAPSHOTS = _FIX


def _census(agents, start="2026-11-03T06:19:02+00:00",
            end="2026-12-03T06:49:26+00:00", days=30.02):
    return {
        "generated_at": "2026-12-03T06:49:00+00:00",
        "window": {"requests": {"requests": sum(a["requests"] for a in agents),
                                "first_ts": start, "last_ts": end, "days": days}},
        "agents": agents,
    }


def _row(ua, requests, challenged=0, delivered=0):
    return {"user_agent": ua, "requests": requests, "challenged": challenged,
            "delivered": delivered, "ever_paid": False,
            "first_seen": "2026-11-03T06:25:08+00:00",
            "last_seen": "2026-12-03T06:40:53+00:00"}


def _committed():
    """The newest dated arrivals snapshot, and its bytes."""
    names = sorted(n for n in os.listdir(SNAPSHOTS)
                   if n.startswith("arrivals_") and n.endswith(".json"))
    assert names, ("no dated arrivals snapshot exists; take one with "
                   "python scripts/record_arrival_windows.py")
    path = os.path.join(SNAPSHOTS, names[-1])
    with open(path, encoding="utf-8") as handle:
        return path, json.load(handle)


# ── 1. the window is copied from the source, never invented ────────────────


def test_the_window_comes_from_the_census_and_not_from_the_clock():
    """`measured_at` is now; the window is the census's, and they are different facts."""
    census = _census([_row("Agent402/1.0", 10)])
    document = record.build(census, "2026-12-03T09:00:00+00:00", {"document": "x"})

    assert document["window_start"] == "2026-11-03T06:19:02+00:00"
    assert document["window_end"] == "2026-12-03T06:49:26+00:00"
    assert document["window_days"] == 30.02
    assert document["measured_at"] == "2026-12-03T09:00:00+00:00"


def test_every_crawler_row_repeats_the_window():
    """THE RULE, pinned where it is easiest to lose: a row quoted on its own.

    A letter, a chat message or a review quotes ONE row. If the window lives only
    at the top of the file, the quoted number is undated again and this whole
    exercise has bought nothing.
    """
    census = _census([_row("Agent402/1.0", 10), _row("CarbonMonitor/0.1", 4)])
    document = record.build(census, "2026-12-03T09:00:00+00:00", {"document": "x"})

    for row in document["crawlers"]:
        assert row["window_start"] == document["window_start"], row["crawler"]
        assert row["window_end"] == document["window_end"], row["crawler"]
        assert row["measured_at"] == document["measured_at"], row["crawler"]


# ── 2. a family is a sum of visible parts ─────────────────────────────────


def test_a_crawler_is_the_sum_of_the_strings_it_lists():
    """One operator, several user agents — which is how one figure became three."""
    census = _census([_row("Mozilla/5.0 (compatible; Agent402/1.0; +u)", 100),
                      _row("Mozilla/5.0 (compatible; Agent402-Probe/1.0; +u)", 20),
                      _row("agent402-runner", 3),
                      _row("CarbonMonitor/0.1 healthcheck (+u)", 7)])
    document = record.build(census, "now", {"document": "x"})
    rows = {row["crawler"]: row for row in document["crawlers"]}

    assert rows["Agent402"]["arrivals"] == 123
    assert rows["Agent402"]["user_agent_count"] == 3
    assert sum(r["arrivals"] for r in rows["Agent402"]["user_agents"]) == 123, (
        "the sum must be checkable by the reader from the parts printed beside it")
    assert rows["CarbonMonitor"]["arrivals"] == 7


def test_a_family_that_matched_nothing_says_so_rather_than_reading_zero():
    """`0 arrivals` and `no string matched` are different claims.

    A letter that opens with a zero because a user-agent string was renamed is a
    letter that opens with a falsehood, and the difference is invisible in the
    number alone.
    """
    census = _census([_row("Agent402/1.0", 10)])
    document = record.build(census, "now", {"document": "x"})
    rows = {row["crawler"]: row for row in document["crawlers"]}

    assert rows["x402-list-monitor"]["arrivals"] == 0
    assert rows["x402-list-monitor"]["matched"] is False
    assert rows["Agent402"]["matched"] is True


def test_the_unmatched_agents_are_published_so_a_family_can_be_completed():
    """The script cannot know a crawler it was never told about; it can show it."""
    census = _census([_row("Agent402/1.0", 10), _row("BrandNewCrawler/2.0", 999)])
    document = record.build(census, "now", {"document": "x"})

    assert document["unmatched_top"][0] == {"user_agent": "BrandNewCrawler/2.0",
                                            "arrivals": 999}
    assert all(r["user_agent"] != "BrandNewCrawler/2.0"
               for row in document["crawlers"] for r in row["user_agents"])


# ── 3. the committed snapshot is the one taken from the census on disk ────


def test_the_committed_snapshot_names_the_census_it_was_taken_from():
    """The staleness guard. Refresh the census and this goes red until you re-record.

    `snapshots/demand_census.json` is refreshed on demand, and a dated arrivals
    snapshot that describes the previous census while sitting beside the current
    one is the same class of stale copy this project has already been bitten by
    three times.
    """
    path, document = _committed()
    with open(CENSUS, "rb") as handle:
        digest = hashlib.sha256(handle.read()).hexdigest()

    assert document["source"]["sha256"] == digest, (
        "%s was taken from a census whose sha256 is %s, and snapshots/"
        "demand_census.json is now %s — re-run "
        "python scripts/record_arrival_windows.py"
        % (os.path.basename(path), document["source"]["sha256"][:16], digest[:16]))


def test_no_published_figure_in_the_snapshot_lacks_a_window():
    """THE RULE, over the real file rather than a synthetic one."""
    _path, document = _committed()
    assert document["window_start"] and document["window_end"], (
        "the snapshot states no window at all")
    assert document["measured_at"]
    for row in document["crawlers"]:
        for field in ("crawler", "arrivals", "window_start", "window_end",
                      "measured_at"):
            assert row.get(field) not in (None, ""), (
                "%s has no %s; a number without a window is not a number"
                % (row.get("crawler"), field))
        assert isinstance(row["arrivals"], int)
    # And the top-level window must be the same window, not a second opinion.
    for row in document["crawlers"]:
        assert (row["window_start"], row["window_end"]) == (
            document["window_start"], document["window_end"])


def test_the_snapshot_is_dated_in_its_filename_and_inside_it():
    """Two clocks, one date: the name is for a human, the field is for a reader."""
    path, document = _committed()
    stamp = os.path.basename(path)[len("arrivals_"):-len(".json")]
    datetime.strptime(stamp, "%Y-%m-%d")
    assert document["measured_at"][:10] == stamp, (
        "the filename says %s and the document says %s"
        % (stamp, document["measured_at"][:10]))


def test_the_four_named_crawlers_are_all_present():
    """The four letters that wait on this each need their own row."""
    _path, document = _committed()
    names = {row["crawler"] for row in document["crawlers"]}
    for wanted in ("Agent402", "x402station", "CarbonMonitor", "x402-list-monitor"):
        assert wanted in names, (
            "%s is missing from the snapshot, so the letter to them has no number"
            % wanted)
