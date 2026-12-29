"""Guards for the language audit's own scope, written after it lied by omission.

WHAT HAPPENED, AND WHY A DOCSTRING WAS NOT ENOUGH. `scripts/doc_language_audit.py` has
warned since 21.12.2026 that a new document must be `git add`-ed before the audit is run,
because the audit reads `git ls-files` and an untracked file is invisible to it. On
29.12.2026 it happened again: a new session document carried three Cyrillic words, the
local run printed `markdown files with Cyrillic: 0`, and the committed-tree job in CI
refused the push. *A warning that has been written down twice and fired twice is not a
guard.* So the audit now reports how many markdown files it did not examine, and refuses
an untracked, non-exempt document that holds Cyrillic — and these tests exercise both,
by running the real tool as a subprocess rather than by reading its source.

THE PROBE FILE IS CREATED INSIDE THE REPOSITORY ON PURPOSE. The behaviour under test is
what `git ls-files --others` reports, which cannot be simulated outside a working tree, and
the file is removed in a `finally` block so a failing assertion cannot leave it behind.
"""
from __future__ import annotations

import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROBE = ROOT / "docs" / "_pytest_language_scope_probe.md"


def _audit():
    return subprocess.run([sys.executable, str(ROOT / "scripts" / "doc_language_audit.py")],
                          cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                          errors="replace")


def test_the_audit_reports_how_many_documents_it_did_not_examine():
    """Without this line, "0 Cyrillic" reads as "everything is clean" when it means
    "everything I happened to look at is clean"."""
    result = _audit()
    assert "untracked markdown files not examined" in result.stdout


def test_an_untracked_document_with_cyrillic_is_refused_and_named():
    """The exact 29.12.2026 failure: the file existed, held Cyrillic, and the audit
    passed because nothing had staged it."""
    PROBE.write_text("# probe\n\n\u041c\u0435\u0436\u0434\u0443 \u043d\u0430\u0441\n",
                     encoding="utf-8")
    try:
        result = _audit()
    finally:
        PROBE.unlink(missing_ok=True)
    assert result.returncode == 1, result.stdout[-2000:]
    assert "not-English-untracked" in result.stdout
    assert PROBE.name in result.stdout


def test_the_probe_file_is_gone_afterwards():
    """A test that leaves a file in the repository would make the next run of the audit
    fail for a reason nobody could explain from the test's name."""
    assert not PROBE.exists()
