# -*- coding: utf-8 -*-
"""The CDP incident instrument: which windows it picks, and what it refuses to call a pass.

WHY THIS EXISTS. Two CDP outages have been looked at by hand, and the second one was found
only because the owner happened to see it in a Discord channel. `Delayed Sends - Ethereum and
Base Networks`, 05.12 01:25-02:51 UTC, is an outage **on our settlement chain** that nobody
measured — while the window that *was* measured, the announced maintenance, was a different
window on the same day.

`status.coinbase.com/api/v2/incidents.json` makes the windows machine-readable. These tests
pin the two things that make the output trustworthy:

  * **which incidents it selects** — a lookback that drops an old one, and a chain hint that
    marks the ones touching Base or Ethereum;
  * **what it says about a window with no traffic.** A window where nobody tried to pay is
    **UNEXERCISED**, and the script prints that word. It is not a pass: a rail that was never
    asked to settle is a rail whose state is unknown, and the whole reason this file exists is
    that the previous failure was discovered *afterwards* because nothing had looked during it.

No network and no database: `windows()` is pure, and the measurement half is exercised against
the live service only when a human runs the script.
"""
from __future__ import annotations

import os
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import cdp_incident_windows as cdp  # noqa: E402

NOW = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)


def _incident(name, started, resolved=None):
    return {"name": name,
            "created_at": started.isoformat(),
            "resolved_at": resolved.isoformat() if resolved else None}


def test_the_real_incident_that_was_never_measured_is_selected():
    """The one that motivated the file, in the exact form the API returns it.

    **The timestamps are the raw API strings including the `-08:00` offset.** The first version
    of this test built them with `tzinfo=timezone.utc` and then asserted the conversion to UTC
    — so it asserted something its own fixture had already done, and failed on code that was
    right. A fixture that pre-applies the transformation under test cannot test it.
    """
    incidents = [{
        "name": "Delayed Sends - Ethereum and Base Networks",
        "created_at": "2026-12-04T17:25:01.155-08:00",     # 05.12 01:25:01 UTC
        "resolved_at": "2026-12-04T18:51:00.000-08:00",    # 05.12 02:51:00 UTC
    }]
    rows = cdp.windows(incidents, lookback_days=14, now=NOW)

    assert len(rows) == 1
    name, started, ended, touches = rows[0]
    assert "Base" in name
    assert touches is True, "an incident naming Base must be flagged as touching our chain"
    # The API's offsets are -08:00; the window must be normalised to UTC or every measurement
    # is taken over the wrong hours — eight of them. The API carries milliseconds, so the
    # comparison is at second resolution rather than pretending they are not there.
    assert started.replace(microsecond=0) == datetime(
        2026, 12, 5, 1, 25, 1, tzinfo=timezone.utc), started
    assert ended.replace(microsecond=0) == datetime(
        2026, 12, 5, 2, 51, 0, tzinfo=timezone.utc), ended


def test_a_fiat_incident_is_not_marked_as_ours():
    incidents = [_incident("Bank Payment Unavailable - Interac (Canada)",
                           datetime(2026, 12, 6, 10, 24, tzinfo=timezone.utc))]
    _name, _s, _e, touches = cdp.windows(incidents, lookback_days=14, now=NOW)[0]
    assert touches is False, (
        "a bank-transfer incident is not a chain incident, and marking it as one would put "
        "it in front of a reader who then has to work out that it cannot matter")


def test_an_open_incident_runs_to_now():
    """`resolved_at` is null while an incident is live, and a null window cannot be measured."""
    incidents = [_incident("Degraded Performance - EFT Deposits",
                           datetime(2026, 12, 5, 17, 34, tzinfo=timezone.utc))]
    _name, started, ended, _touches = cdp.windows(incidents, lookback_days=14, now=NOW)[0]
    assert ended == NOW, "an unresolved incident must end at the clock, not at None"
    assert ended > started


def test_the_lookback_drops_what_is_outside_it():
    incidents = [
        _incident("Old", datetime(2026, 11, 1, tzinfo=timezone.utc),
                  datetime(2026, 11, 1, 1, tzinfo=timezone.utc)),
        _incident("Recent", datetime(2026, 12, 6, tzinfo=timezone.utc),
                  datetime(2026, 12, 6, 1, tzinfo=timezone.utc)),
    ]
    names = [row[0] for row in cdp.windows(incidents, lookback_days=7, now=NOW)]
    assert names == ["Recent"], names


def test_the_script_prints_unexercised_rather_than_pass():
    """THE RULE THE WHOLE FILE TURNS ON, pinned in the source so a rewrite cannot lose it."""
    source = open(cdp.__file__, encoding="utf-8").read()
    assert "UNEXERCISED" in source, (
        "the word that distinguishes a quiet window from a passing one is gone")
    assert "it is not a pass" in source, (
        "the sentence that stops a zero being read as a result is gone")


def test_the_window_boundaries_are_utc():
    """A `-08:00` timestamp compared against a UTC ledger measures the wrong hours."""
    incident = _incident("Delayed Sends - Ethereum and Base Networks",
                         datetime(2026, 12, 4, 17, 25, tzinfo=timezone.utc))
    incident["created_at"] = "2026-12-04T17:25:01.155-08:00"
    _n, started, _e, _t = cdp.windows([incident], lookback_days=14, now=NOW)[0]
    assert started.tzinfo is not None
    assert started.utcoffset() == timedelta(0), started

# ── the credential the SCHEDULED job needs, corrected 09.12.2026 ───────────

def test_the_render_key_comes_from_the_environment_when_a_runner_provides_it(monkeypatch):
    """THE RED ALARM'S REAL CAUSE, pinned.

    `label-windows.yml`'s `incidents` job was red every day since 07.12 and its own
    contract says a red run means *"an incident cost us a settlement"*. It meant
    *"this alarm has no credential"*: `_key()` opened `secrets/render_api_key.txt`,
    which is gitignored and therefore cannot exist on a runner.

    The environment now wins, like `scripts/listing_monitor.py` already does for the
    Glama key. Before this change the function returned the FILE's content and ignored
    the environment, so this assertion failed — which is what makes it a guard rather
    than a description.
    """
    from scripts import build_demand_census as census

    monkeypatch.setenv("RENDER_API_KEY", "RENDER-key-from-the-runner")
    assert census._key() == "RENDER-key-from-the-runner"


def test_an_empty_environment_variable_falls_back_to_the_file(monkeypatch):
    """A secret that is set but empty is the same as absent, not a key of "".

    THE FALLBACK IS STUBBED ON PURPOSE, and the first version of this test did not stub
    it: it let `_key()` read `secrets/render_api_key.txt`, which exists on a developer's
    machine and **cannot exist on a runner**, so it went red in CI three minutes after
    it went green here. *A test that needs a secret to be present is a test that tells
    you nothing on the machine that matters.*
    """
    from scripts import build_demand_census as census

    monkeypatch.setenv("RENDER_API_KEY", "   ")
    monkeypatch.setattr(census, "_file_key", lambda: "FILE-key-local-fallback")
    assert census._key() == "FILE-key-local-fallback"

# ── what counts as "this incident cost us a sale", corrected 09.12.2026 ────

def test_a_refusal_in_a_window_that_is_not_our_chain_is_not_a_lost_sale():
    """THE DEFECT THAT MADE THE MANUAL RUN RED.

    Run #8 failed on "Degraded Performance - EFT Deposits" — a fiat bank-transfer
    outage — because the window contained 7 refusals. That outage cannot cause a Base
    settlement to be refused, and 7 refusals in 3.3 days is our ordinary rate (~2/day;
    14 refused over the 7 days before the run), so the alarm was attributing the
    baseline to the incident.
    """
    from scripts import cdp_incident_windows as cdp

    row = {"attempts": 14, "settled": 7, "refused": 7}
    assert cdp.is_costly(row, touches_our_chain=False) is False


def test_a_refusal_in_a_window_on_our_chain_is_a_lost_sale():
    from scripts import cdp_incident_windows as cdp

    row = {"attempts": 3, "settled": 1, "refused": 2}
    assert cdp.is_costly(row, touches_our_chain=True) is True


def test_a_chain_window_with_no_refusal_is_not_costly():
    """UNEXERCISED is not a pass, but it is also not a lost sale."""
    from scripts import cdp_incident_windows as cdp

    assert cdp.is_costly({"attempts": 0, "refused": 0}, touches_our_chain=True) is False

def test_every_window_and_its_control_is_one_query_not_a_job():
    """THE 15-MINUTE ALARM.

    `measure()` opens a Render one-off job and polls it for up to five minutes, and the
    loop called it twice per incident — so eight incidents meant sixteen jobs and a
    scheduled run of 15m35s (measured 09.12). `window_queries` puts them all in one dict,
    which `_db` runs in one job. This pins the shape: two entries per window, and every
    statement is a SELECT.
    """
    from datetime import datetime, timezone

    from scripts import cdp_incident_windows as cdp

    rows = [("A", datetime(2026, 12, 5, 1, 25, tzinfo=timezone.utc),
             datetime(2026, 12, 5, 2, 51, tzinfo=timezone.utc), True),
            ("B", datetime(2026, 12, 6, 9, 24, tzinfo=timezone.utc),
             datetime(2026, 12, 6, 13, 57, tzinfo=timezone.utc), False)]

    queries, order = cdp.window_queries(rows)

    assert sorted(queries) == ["c0", "c1", "w0", "w1"], sorted(queries)
    assert order == [0, 1]
    for label, statement in queries.items():
        assert statement.lstrip().upper().startswith("SELECT"), label
    # the control window sits exactly one day before its own window
    assert "2026-12-04" in queries["c0"] and "2026-12-05" in queries["w0"]
