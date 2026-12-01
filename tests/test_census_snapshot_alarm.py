"""The census-snapshot alarm, tested against a throwaway archive.

WHY THIS EXISTS. The demand census is a monthly product: the delta between two
snapshots IS what is sold, and a month that is never snapshotted can never be
measured again. The second snapshot is due on 20.12.2026 and it is the first one
that produces a delta at all, because November is the only month archived so far.

Like the label windows, the failure is silent — nothing on the site changes when
a month is skipped — so the alarm is an exit code, read daily by
`.github/workflows/label-windows.yml`. An exit code has to be right in both
directions, and `--today` plus `--archive` make both directions testable now
rather than in December.

The archive is a TEMPORARY directory in every test, so these do not depend on
which months the real repository happens to have archived — and they do not fail
the day December is taken.
"""
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "check_census_snapshot.py"


def run(today, archive):
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--today", today,
         "--archive", str(archive)],
        cwd=str(REPO), capture_output=True, text=True, encoding="utf-8",
        timeout=120)


def archive_with(tmp_path, *names):
    for name in names:
        (tmp_path / name).write_text("{}", encoding="utf-8")
    return tmp_path


def test_before_the_due_day_there_is_nothing_to_fail(tmp_path):
    """An alarm that fires early is an alarm nobody reads by the time it matters."""
    archive = archive_with(tmp_path, "demand_census_2026-11-24.json")
    result = run("2026-12-19", archive)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "not due until the 20th" in result.stdout, result.stdout


def test_the_due_day_itself_fails_when_the_month_is_missing(tmp_path):
    archive = archive_with(tmp_path, "demand_census_2026-11-24.json")
    result = run("2026-12-20", archive)
    assert result.returncode == 1, result.stdout + result.stderr
    assert "MISSING and overdue" in result.stdout, result.stdout
    assert "demand_census_2026-12-20.json" in result.stdout, result.stdout


def test_it_stays_red_until_the_month_is_archived(tmp_path):
    archive = archive_with(tmp_path, "demand_census_2026-11-24.json")
    assert run("2026-12-28", archive).returncode == 1
    (archive / "demand_census_2026-12-28.json").write_text("{}", encoding="utf-8")
    result = run("2026-12-28", archive)
    assert result.returncode == 0, result.stdout + result.stderr
    assert "present" in result.stdout, result.stdout


def test_a_snapshot_from_a_different_month_does_not_count(tmp_path):
    """The filename is the only thing that says which month was measured."""
    archive = archive_with(tmp_path, "demand_census_2026-10-20.json")
    result = run("2026-12-20", archive)
    assert result.returncode == 1, result.stdout
    assert "archived months: 2026-10" in result.stdout, result.stdout


def test_an_empty_archive_fails_rather_than_passing_vacuously(tmp_path):
    result = run("2026-12-20", tmp_path)
    assert result.returncode == 1, result.stdout
    assert "(none)" in result.stdout, result.stdout


def test_the_alarm_needs_no_network_or_credential():
    """The scheduled job installs nothing and holds no secrets."""
    source = SCRIPT.read_text(encoding="utf-8")
    for banned in ("urllib", "requests", "web3", "os.environ", "getenv"):
        assert banned not in source, (
            "%s appears in the census alarm; the scheduled job that runs it has "
            "no credentials and installs nothing" % banned)
