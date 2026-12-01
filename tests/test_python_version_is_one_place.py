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

WHY THIS READS THE WORKFLOWS AS TEXT, and it is not laziness. The first version of
this module imported `yaml`, passed locally, and **failed collection in CI** with
exit code 2 — because PyYAML is in neither `requirements.txt` nor
`requirements-dev.txt`, and this machine happens to have it. That is the same
"green locally, blind in CI" shape this repository has recorded four times, caught
this time by CI rather than by a reader. `tests/test_dependency_hygiene.py` reads
`ci.yml` as text for the same reason, and a test is not worth a runtime
dependency.
"""
import io
import os
import re

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VERSION_FILE = os.path.join(REPO, ".python-version")
WORKFLOW_DIR = os.path.join(REPO, ".github", "workflows")

#: A typed version is `python-version:` — and NOT `python-version-file:`, which
#: is the spelling that reads the file. The `-file` sits between the name and the
#: colon, so this pattern cannot match it by accident.
TYPED_VERSION = re.compile(r"^\s*python-version\s*:", re.M)


def read(path):
    with io.open(path, encoding="utf-8", errors="replace") as handle:
        return handle.read()


def workflows():
    return sorted(name for name in os.listdir(WORKFLOW_DIR)
                  if name.endswith((".yml", ".yaml")))


def test_the_version_file_exists_and_holds_one_plain_version():
    assert os.path.isfile(VERSION_FILE), (
        ".python-version is what Render reads to choose the interpreter, and "
        "without it Render picks the default for the service's creation date")
    lines = [line.strip() for line in read(VERSION_FILE).splitlines()
             if line.strip() and not line.strip().startswith("#")]
    assert len(lines) == 1, "expected exactly one version line, got %r" % lines
    version = lines[0]
    parts = version.split(".")
    assert parts[0] == "3" and len(parts) > 1 and parts[1].isdigit(), (
        "%r is not a Python version" % version)
    # A range or a specifier is not a version, and Render would reject it the way
    # the MCP registry rejects a version range in server.json.
    for banned in ("^", "~", ">", "<", "*", "x"):
        assert banned not in version, (
            "%r looks like a range; Render wants a version" % version)


def test_the_suite_job_reads_the_file_instead_of_typing_a_version():
    """THE point. A hardcoded version here is a second place that can drift."""
    text = read(os.path.join(WORKFLOW_DIR, "ci.yml"))
    assert 'python-version-file: ".python-version"' in text, (
        "the suite job must read .python-version; typing a version here is how "
        "the tested interpreter and the serving one drifted apart")
    assert not TYPED_VERSION.search(text), (
        "ci.yml also types a python-version, and the typed one wins — that is "
        "the drift coming back")


def test_no_workflow_types_a_python_version():
    """Every workflow, not just the one that was wrong.

    This is the assertion that caught `label-windows.yml`, added earlier the same
    day with its own `python-version: "3.12"` — a second place to drift, created
    within hours of the first one being fixed.
    """
    offenders = [name for name in workflows()
                 if TYPED_VERSION.search(read(os.path.join(WORKFLOW_DIR, name)))]
    assert not offenders, (
        "these workflows type a Python version instead of reading "
        ".python-version: %s" % ", ".join(offenders))


def test_the_scanner_actually_matches_a_typed_version():
    """A pattern that matches nothing would make the two tests above vacuous.

    This is the same rule the repository applies to its other guards: prove the
    instrument works on a case it must catch, not only on the cases it must pass.
    """
    assert TYPED_VERSION.search('        python-version: "3.12"\n'), (
        "the pattern no longer matches a typed version, so the assertions above "
        "prove nothing")
    assert not TYPED_VERSION.search('        python-version-file: ".python-version"\n'), (
        "the pattern matches the file-reading spelling, which would make every "
        "workflow look like an offender")
