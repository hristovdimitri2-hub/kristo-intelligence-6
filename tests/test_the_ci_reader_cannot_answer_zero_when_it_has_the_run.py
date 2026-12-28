"""The CI reader must not answer "0 runs" while printing the run.

WHY THIS FILE EXISTS. On 28.12.2026 `scripts/_ci_and_live.py` answered

    CI runs for d5ee655: 0

for a push whose run had **already completed green** — and the run was printed four
lines below, from a different key. GitHub's `head_sha` filter wants the **full
40-character SHA**, so a prefix returns an empty list, and the script reported the
emptiness as a fact about the pipeline.

*That is the defect class this repository keeps finding, in its purest form:* an answer
and its contradiction on the same screen, with a count that cannot be argued with. The
practical cost is that a session which asks "did my push get CI?" is told zero, and a
session told zero either pushes again or stops trusting the gate.

**The pair of assertions is what makes this a test rather than a preference:** the same
commit must be FOUND from a prefix (so the fix is real), and a commit that genuinely
never ran must still come back empty (so the fix is not "always say something").
"""
from __future__ import annotations

import importlib.util
import os

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET = os.path.join(ROOT, "scripts", "_ci_and_live.py")

#: The runs exactly as the API returned them on 28.12.2026, trimmed to the fields used.
#: `d5ee6553…` is the push that produced the false zero.
_RECENT = [
    {"head_sha": "d5ee6553" + "0" * 32, "name": "CI", "status": "completed",
     "conclusion": "success", "created_at": "2026-12-28T12:38:18Z"},
    {"head_sha": "8791a6ae" + "0" * 32, "name": "CI", "status": "completed",
     "conclusion": "success", "created_at": "2026-12-28T11:56:17Z"},
]


def _load():
    """Import the script WITHOUT importing its credentials.

    `secrets/` is gitignored and absent in CI, so a module-level token read would make
    this file unimportable — which is why the script reads lazily and why this loader
    exists at all.
    """
    spec = importlib.util.spec_from_file_location("_ci_and_live_under_test", TARGET)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_a_short_sha_finds_the_run_the_filter_could_not():
    """The 28.12 bug, exactly: the prefix is what a human types, so it must match."""
    mod = _load()
    found = mod.runs_for_commit(_RECENT, "d5ee655")
    assert len(found) == 1, (
        "a prefix must find the run: the API's own filter needs the full SHA, and "
        "answering 0 for a commit that ran is the false zero this test exists for")
    assert found[0]["conclusion"] == "success"


def test_a_full_sha_finds_the_same_run():
    """The other direction: the full SHA must not become a second way to miss."""
    mod = _load()
    full = "d5ee6553" + "0" * 32
    assert [r["head_sha"] for r in mod.runs_for_commit(_RECENT, full)] == [full]
    assert mod.runs_for_commit(_RECENT, full.upper()) == mod.runs_for_commit(_RECENT, full)


def test_a_commit_that_never_ran_is_still_empty():
    """*A fix that always finds something is not a fix, it is a new false positive.*"""
    mod = _load()
    assert mod.runs_for_commit(_RECENT, "deadbee") == []
    assert mod.runs_for_commit(_RECENT, "") == []
    assert mod.runs_for_commit(_RECENT, "d5e") == [], (
        "a two-character prefix is not a commit; matching it would be a guess")


def test_the_zero_is_annotated_rather_than_printed_alone(capsys, monkeypatch):
    """The printed answer must not be a bare zero when the run is on the list.

    This is the assertion the whole file is for: **the output, not the function.**
    """
    mod = _load()
    monkeypatch.setattr(mod, "tokens", lambda: ["unused", "unused"])
    monkeypatch.setattr(mod, "resolve", lambda sha, token: "d5ee6553" + "0" * 32)

    def fake_get(url, token=None):
        if "/actions/runs?head_sha=" in url:
            return {"workflow_runs": []}          # the filter that used to be believed
        if "/actions/runs" in url:
            return {"workflow_runs": _RECENT}
        return {"test_suite": {"passed": 2213, "total": 2213, "last_run": "2026-12-28"}}

    monkeypatch.setattr(mod, "get", fake_get)
    monkeypatch.setattr(mod.sys, "argv", ["_ci_and_live.py", "d5ee655"])

    assert mod.main() == 0
    out = capsys.readouterr().out
    assert "CI runs for d5ee655: 0" in out
    assert "the zero is a problem with the question" in out, (
        "a bare zero next to a run that exists is the defect this test pins")
    assert "d5ee6553" in out
