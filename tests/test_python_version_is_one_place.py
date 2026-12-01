"""One Python version, in one file, read by both sides.

WHY THIS EXISTS. Until 01.12.2026 the repository had no Python version pinned
anywhere. GitHub Actions typed `python-version: "3.12"` into `ci.yml`, and Render
ran whatever it defaults to for a service created on 2026-07-31 — which, per
Render's own version table, is **3.14.3**. So every one of the 1697 tests ran on
one interpreter and every request was served by another, and nothing anywhere
compared them.

It was found from a deploy failure rather than from a test: the new instance
produced no log output for fifteen minutes and Render failed the deploy on its
start-command timeout. The version divergence is not proven to be that cause —
most deploys succeed on 3.14.3 — but a difference between the tested environment
and the serving one is a defect on its own terms, and it is the same defect class
as the GitLab job installing its own dependency set.

The fix is not "type 3.12 in one more place". It is **one file both sides read**,
which is what these tests pin.
"""
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[1]
VERSION_FILE = REPO / ".python-version"
CI = REPO / ".github" / "workflows" / "ci.yml"


def test_the_version_file_exists_and_holds_one_plain_version():
    assert VERSION_FILE.is_file(), (
        ".python-version is what Render reads to choose the interpreter, and "
        "without it Render picks the default for the service's creation date")
    lines = [line.strip() for line in
             VERSION_FILE.read_text(encoding="utf-8").splitlines()
             if line.strip() and not line.strip().startswith("#")]
    assert len(lines) == 1, "expected exactly one version line, got %r" % lines
    version = lines[0]
    parts = version.split(".")
    assert parts[0] == "3" and parts[1].isdigit(), (
        "%r is not a Python version" % version)
    # A range or a specifier is not a version, and Render would reject it the way
    # the MCP registry rejects a version range in server.json.
    for banned in ("^", "~", ">", "<", "*", "x"):
        assert banned not in version, (
            "%r looks like a range; Render wants a version" % version)


def test_the_ci_job_reads_the_file_instead_of_typing_a_version():
    """THE point. A hardcoded version here is a second place that can drift."""
    workflow = yaml.safe_load(CI.read_text(encoding="utf-8"))
    steps = workflow["jobs"]["tests"]["steps"]
    setup = [s for s in steps
             if str(s.get("uses", "")).startswith("actions/setup-python")]
    assert len(setup) == 1, "expected exactly one setup-python step"
    with_block = setup[0].get("with") or {}
    assert with_block.get("python-version-file") == ".python-version", (
        "the suite job must read .python-version; typing a version here is how "
        "the tested interpreter and the serving one drifted apart")
    assert "python-version" not in with_block, (
        "python-version and python-version-file both set — the typed one would "
        "win, and that is the drift coming back")


def test_no_workflow_types_a_python_version():
    """Every workflow, not just the one that was wrong."""
    offenders = []
    for path in sorted((REPO / ".github" / "workflows").glob("*.yml")):
        doc = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        for job_name, job in (doc.get("jobs") or {}).items():
            for step in (job or {}).get("steps") or []:
                with_block = step.get("with") or {}
                if "python-version" in with_block:
                    offenders.append("%s:%s" % (path.name, job_name))
    assert not offenders, (
        "these jobs type a Python version instead of reading .python-version: %s"
        % ", ".join(offenders))
