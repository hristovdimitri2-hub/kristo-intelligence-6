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

The five labels re-measured on 29.11 expire on 06.12 (7-day), 12.12 (13-day) and
29.12 (three 30-day).
"""
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "remeasure_labels.py"


def run(today):
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--check", "--today", today],
        cwd=str(REPO), capture_output=True, text=True, encoding="utf-8",
        timeout=120)


def test_the_alarm_is_silent_on_a_day_inside_every_window():
    result = run("2026-12-05")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "no expired behavioural labels" in result.stdout, result.stdout


def test_the_alarm_fires_on_the_morning_the_first_window_expires():
    """`>=`, not `>`: a 7-day window measured on 29.11 does not describe 06.12."""
    result = run("2026-12-06")
    assert result.returncode == 1, result.stdout + result.stderr
    assert "market_sampler_c59e" in result.stdout, result.stdout
    assert "FAIL" in result.stdout, result.stdout


def test_the_alarm_names_how_overdue_each_label_is():
    result = run("2026-12-13")
    assert result.returncode == 1
    assert "market_sampler_c59e" in result.stdout
    assert "market_crawler_4c29ec" in result.stdout
    assert "7 days overdue" in result.stdout, result.stdout


def test_every_window_has_lapsed_by_the_end_of_december():
    result = run("2026-12-30")
    assert result.returncode == 1
    assert result.stdout.count("expired 20") >= 5, result.stdout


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
