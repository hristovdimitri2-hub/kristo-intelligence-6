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
    name, started, ended, touches, still_open = rows[0]
    assert "Base" in name
    assert touches is True, "an incident naming Base must be flagged as touching our chain"
    assert still_open is False, (
        "this incident carries a resolved_at, so it is closed and judgeable")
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
    _name, _s, _e, touches, _open = cdp.windows(incidents, lookback_days=14, now=NOW)[0]
    assert touches is False, (
        "a bank-transfer incident is not a chain incident, and marking it as one would put "
        "it in front of a reader who then has to work out that it cannot matter")


def test_an_open_incident_runs_to_now():
    """`resolved_at` is null while an incident is live, and a null window cannot be measured."""
    incidents = [_incident("Degraded Performance - EFT Deposits",
                           datetime(2026, 12, 5, 17, 34, tzinfo=timezone.utc))]
    _name, started, ended, _touches, still_open = cdp.windows(
        incidents, lookback_days=14, now=NOW)[0]
    assert ended == NOW, "an unresolved incident must end at the clock, not at None"
    assert ended > started
    assert still_open is True, (
        "the window ends at the clock BECAUSE the incident is live, and a caller that cannot see "
        "that will judge a window the clock is still writing")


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
    _n, started, _e, _t, _o = cdp.windows([incident], lookback_days=14, now=NOW)[0]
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

# ── the red of 30.12.2026: a window the clock was still writing ────────────

def test_a_live_chain_incident_with_refusals_is_not_judged_yet():
    """**THE GUARD FOR THE 30.12 RED, AND IT IS A PAIR ON PURPOSE.**

    The daily run went red on 30.12 and by the next afternoon every window measured over its own
    recorded bounds was clean. The one class of window that can differ between those two readings is a
    window that had **not closed** at the first one: `resolved_at` is null while an incident is live, so
    `windows()` ends it at the clock — and any refusal inside it is our ordinary rate (about two a day)
    arriving, not the incident's effect. *The next daily run reads the same window once it has closed.*

    So the rule is asserted in BOTH directions, because "never fail on a live incident" is the
    wolf-crying failure in the other direction: **a closed window with the same counts must still fail.**
    """
    from scripts import cdp_incident_windows as cdp

    row = {"attempts": 9, "settled": 7, "refused": 2, "undetermined": 0}
    assert cdp.is_costly(row, touches_our_chain=True, still_open=True) is False, (
        "a window the clock is still writing was judged: its refusals are the baseline, and the red "
        "means something the incident's name does not describe")
    assert cdp.is_costly(row, touches_our_chain=True, still_open=False) is True, (
        "the same window, closed, stopped being costly — the rule is 'not yet', not 'never'")


def test_an_undetermined_attempt_is_not_counted_as_a_refusal():
    """*`authorised` means "credential arrived and verified; outcome undetermined".*

    The SQL counted `outcome <> 'settled'`, which folds that state into the refusals — **so a payment
    whose outcome is not yet known was evidence that an incident cost us a sale.** The store's own
    docstring for `record_payment_attempt` lists the four outcomes and says which one means a refusal;
    this pins the query to that list instead of to its complement.
    """
    from scripts import cdp_incident_windows as cdp

    # THE QUERY ITSELF, not the file: the file's comments quote the old predicate to explain why it
    # was wrong, and a guard that reads prose is a guard that trips on its own explanation.
    sql = cdp.SQL_TEMPLATE
    assert "outcome <> 'settled'" not in sql, (
        "refused is the complement of settled again, so the undetermined state is evidence once more")
    assert "outcome = 'settled'" in sql and "outcome NOT IN" in sql
    assert "AS undetermined" in sql, "the third state is not counted at all"
    source = open(cdp.__file__, encoding="utf-8").read()
    assert "%(undetermined)s" in source, (
        "the third state is counted but never printed — a category nobody can see is a category that "
        "decides a red")
    # the printed rows carry it on both sides, or the format string raises on the first real run
    assert source.count("undetermined %(undetermined)s") == 2


def test_a_red_run_names_the_window_it_judged():
    """**A RED THAT CANNOT SAY WHICH WINDOW IT JUDGED IS A RED NOBODY CAN ACT ON.**

    *The 30.12 failure could not be re-diagnosed from anything it left behind:* the job log needs admin
    rights on the repository (which this file already records as the reason a 09.12 red was unreadable),
    and the annotation carried only "Process completed with exit code 1". So the window, its bounds, its
    own counts and its control now go into the checks UI in words.
    """
    from scripts import cdp_incident_windows as cdp

    source = open(cdp.__file__, encoding="utf-8").read()
    assert "::error::" in source, "the failure's evidence never leaves the log"
    assert "refused settlement(s) in the window" in source, (
        "the annotation does not name the window and its bounds")
    assert "control (the same window one day" in source, (
        "the annotation omits the control, so a reader cannot tell an effect from the baseline")


def test_a_ledger_read_that_fails_is_not_a_lost_sale(monkeypatch, capsys):
    """**THE LIKELIEST EXPLANATION OF THE 30.12 RED, PINNED SO IT CANNOT HAPPEN SILENTLY AGAIN.**

    *The job failed with "Process completed with exit code 1", and exit 1 is what its name reserves for
    "an incident on our chain cost us a settlement". Its own timing says otherwise: 12:46:25 -> 12:51:17
    is four minutes and fifty-two seconds, which is the poll loop giving up.*
    `build_demand_census._db` fails by `raise SystemExit("no complete DC payload …")` — **and
    `SystemExit` is a `BaseException`, so `except Exception` does not catch it and Python exits 1.**

    Both halves are asserted: the return is 2 (the code that means "could not measure"), and the sentence
    that says so reaches an annotation, because the log needs admin rights.
    """
    import sys
    import types

    from scripts import cdp_incident_windows as cdp

    ledger = types.ModuleType("build_demand_census")
    ledger._key = lambda: "present"          # the credential step must pass

    def _db(sql, service=None):
        if "probe" in sql:
            return {"probe": [{"n": 1}]}     # the probe succeeds, as it did on 30.12
        raise SystemExit("no complete DC payload from job job-dcr6odlckfvc73beoep0 "
                         "(got 0 of None chunks)")

    ledger._db = _db
    monkeypatch.setitem(sys.modules, "build_demand_census", ledger)
    monkeypatch.setattr(cdp, "fetch_incidents", lambda: {"incidents": [
        {"name": "Delayed Sends - Ethereum and Base Networks",
         "created_at": "2026-12-30T07:20:00+00:00", "resolved_at": "2026-12-30T23:08:00+00:00"}]})
    monkeypatch.setattr(sys, "argv", ["cdp_incident_windows.py", "--check", "--days", "14"])

    assert cdp.main() == 2, (
        "a ledger read that failed returned something other than 2 — and 1 is the code that means an "
        "incident cost us a sale")
    out = capsys.readouterr().out
    assert "::error::" in out, "the reason never reaches the checks UI"
    assert "NOT an incident that cost us a settlement" in out
    assert "no complete DC payload" in out, "the annotation does not carry the transport's own words"


def test_an_incident_feed_that_fails_is_not_a_lost_sale(monkeypatch, capsys):
    """The third way: the alert source itself is unreachable. Same rule, same code."""
    import sys
    import types

    from scripts import cdp_incident_windows as cdp

    ledger = types.ModuleType("build_demand_census")
    ledger._key = lambda: "present"
    ledger._db = lambda sql, service=None: {"probe": [{"n": 1}]}
    monkeypatch.setitem(sys.modules, "build_demand_census", ledger)

    def _boom():
        raise OSError("the status page did not answer")

    monkeypatch.setattr(cdp, "fetch_incidents", _boom)
    monkeypatch.setattr(sys, "argv", ["cdp_incident_windows.py", "--check"])

    assert cdp.main() == 2
    assert "NOT an incident that cost us a settlement" in capsys.readouterr().out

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
             datetime(2026, 12, 5, 2, 51, tzinfo=timezone.utc), True, False),
            ("B", datetime(2026, 12, 6, 9, 24, tzinfo=timezone.utc),
             datetime(2026, 12, 6, 13, 57, tzinfo=timezone.utc), False, True)]

    queries, order = cdp.window_queries(rows)

    assert sorted(queries) == ["c0", "c1", "w0", "w1"], sorted(queries)
    assert order == [0, 1]
    for label, statement in queries.items():
        assert statement.lstrip().upper().startswith("SELECT"), label
    # the control window sits exactly one day before its own window
    assert "2026-12-04" in queries["c0"] and "2026-12-05" in queries["w0"]
