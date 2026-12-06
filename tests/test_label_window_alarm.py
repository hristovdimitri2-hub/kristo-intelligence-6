"""`scripts/remeasure_labels.py --check` is the label-window alarm.

WHY THIS EXISTS. A behavioural payer label is a published claim whose whole truth
is its window. Past the window it is not weaker, it is false — and nothing on the
site changes when a window lapses, so the failure mode is silence by
construction. Until 01.12.2026 the only reminder was a line in
`docs/ROLLING_10_DAYS.md` that a reader had to notice.

So the alarm is an exit code, read by `.github/workflows/label-windows.yml` on a
daily schedule, and an exit code has to be right in BOTH directions: silent while
every window is open, and loud on the morning one closes. `--today` fixes the
clock, which is what makes both directions testable in December's absence rather
than in December.

**AND THE DATES ARE DERIVED, NOT TYPED — WHICH IS THE SECOND VERSION OF THIS FILE.**
The first version hard-coded `2026-12-05`, `2026-12-06`, `2026-12-13` and
`2026-12-30`, all read off the label table as it stood on 29.11.2026. On 06.12.2026
`market_sampler_c59e` was re-measured — which is the thing this alarm exists to make
someone do — and **two of these tests failed, not because the alarm was wrong but
because the fixture was a snapshot of data that had legitimately moved.** The
temptation at that point is to edit the dates, and a test edited to match the data it
is supposed to check stops checking anything. So every date below is computed from
`PAYER_EVIDENCE` at run time, and a re-measurement can no longer break the alarm's
own tests. *The behaviour is pinned; the data is read.*
"""
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "remeasure_labels.py"

sys.path.insert(0, str(REPO))

from scripts.competitor_recon import PAYER_EVIDENCE  # noqa: E402


def run(today):
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--check", "--today", today],
        cwd=str(REPO), capture_output=True, text=True, encoding="utf-8",
        timeout=120)


def _behavioural():
    """(label, expiry) for every label whose truth is a window, oldest first."""
    out = []
    for record in PAYER_EVIDENCE.values():
        if record.get("basis") != "behaviour" or not record.get("measured_on"):
            continue
        window = record.get("window_effective_days") or record.get("window_days")
        if not window:
            continue
        measured = date.fromisoformat(record["measured_on"])
        out.append((record["label"], measured + timedelta(days=int(window))))
    return sorted(out, key=lambda pair: pair[1])


def test_there_is_something_to_check():
    """Guard for the fixture itself: with no behavioural labels every test below is vacuous."""
    assert _behavioural(), (
        "no behavioural labels found in PAYER_EVIDENCE — the tests below would pass "
        "against an empty set and prove nothing")


def test_the_alarm_is_silent_on_a_day_inside_every_window():
    first = _behavioural()[0][1]
    result = run((first - timedelta(days=1)).isoformat())
    assert result.returncode == 0, result.stdout + result.stderr
    assert "no expired behavioural labels" in result.stdout, result.stdout


def test_the_alarm_fires_on_the_morning_the_first_window_expires():
    """`>=`, not `>`: a window that ends on a date does not describe that date."""
    label, expiry = _behavioural()[0]
    result = run(expiry.isoformat())
    assert result.returncode == 1, result.stdout + result.stderr
    assert label in result.stdout, result.stdout
    assert "FAIL" in result.stdout, result.stdout


def test_the_alarm_names_how_overdue_each_label_is():
    """The count is what makes the line actionable, so it is derived too."""
    label, expiry = _behavioural()[0]
    overdue = 7
    result = run((expiry + timedelta(days=overdue)).isoformat())
    assert result.returncode == 1
    assert label in result.stdout, result.stdout
    assert "%d days overdue" % overdue in result.stdout, result.stdout


def test_the_alarm_names_the_whole_remedy_and_not_half_of_it():
    """Measured 06.12.2026: the message named only the script, and following it did
    not clear the check — the date and counts have to be written into the table by
    hand. A gate whose printed remedy does not clear it teaches the reader to
    ignore the gate, so the second step is pinned here."""
    label, expiry = _behavioural()[0]
    result = run(expiry.isoformat())
    assert "scripts/competitor_recon.py" in result.stdout, (
        "the FAIL message must name the second step — writing the measurement into "
        "PAYER_EVIDENCE — or a reader who follows it will see the same failure again")


def test_every_window_has_lapsed_after_the_last_one_expires():
    labels = _behavioural()
    last = max(expiry for _label, expiry in labels)
    result = run((last + timedelta(days=1)).isoformat())
    assert result.returncode == 1
    for label, _expiry in labels:
        assert label in result.stdout, (
            "%s has an expired window on this date but is not named" % label)


def test_the_check_returns_before_any_credential_is_needed():
    """The scheduled job installs nothing and holds no secrets.

    `--check` must return BEFORE `resolve_rpc` runs, or the alarm would depend on
    an RPC credential that a scheduled workflow must not have. The order of the
    two statements is the whole guarantee, so it is asserted rather than assumed.
    """
    source = SCRIPT.read_text(encoding="utf-8")
    check_at = source.index("if args.check:")
    rpc_at = source.index("rpc = resolve_rpc(args.rpc)")
    assert check_at < rpc_at, (
        "`--check` must return before the RPC is resolved; a scheduled job must "
        "not need a credential to raise the alarm")
