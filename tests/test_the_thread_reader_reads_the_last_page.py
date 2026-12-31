"""The thread reader must read the LAST page, because the busiest thread is past one page.

WHY THIS EXISTS, MEASURED 31.12.2026. `scripts/gh_threads.py` asked GitHub for
`/issues/N/comments?per_page=100` and took the last row of that page. On
`x402-foundation/x402#4367` — **137 comments, the busiest thread this project is party to** — that
returned the 100th comment, so the reader named a speaker from **25.12** and reported
"last=them -> SOMEONE ANSWERED" while **six newer comments sat unread**, including two addressed to
us by name and one reviewer asking for two changes.

*The tool was right about the direction and wrong about the person, the date, and everything in the
newest comments* — and a reader that truncates a list and presents the truncation as the end is the
defect this project has found in other people's tools four times. The same bug was in `--read`,
which fetched page 1 and called it the thread.

These tests feed the helpers a fake fetcher, so they pin the pagination without the network. The one
that matters most is the first: **a 137-comment thread must ask for page 2.**
"""
from __future__ import annotations

import ast
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import gh_threads  # noqa: E402

SOURCE = (ROOT / "scripts" / "gh_threads.py").read_text(encoding="utf-8")


def test_the_module_imports_without_a_credential():
    """The module must not require `secrets/` to be importable.

    **THIS IS THE GUARD FOR THE RED CI RUN OF 31.12.2026.** The pagination tests below passed locally
    and the run failed on CI with `FileNotFoundError: secrets/github_token.txt`, because this module
    read its tokens at import time and CI has no `secrets/`. *A module that cannot be imported
    without a credential is a module nobody can inspect* — so the tokens are read lazily now, and
    this asserts there is no import-time token global left to creep back.
    """
    assert callable(gh_threads.tokens)
    assert not hasattr(gh_threads, "FINE"), "an import-time token global came back"
    assert not hasattr(gh_threads, "CLASSIC"), "an import-time token global came back"
    assert not hasattr(gh_threads, "TOKENS"), "an import-time token global came back"


def test_no_module_level_statement_reads_a_secret():
    """No statement executed AT IMPORT may read a file — the class, not just the instance.

    Parsed rather than grepped, and function bodies are skipped on purpose: reading the token file
    inside `tokens()` is the whole point of the fix. What is refused is a read that happens while the
    module is being imported.
    """
    tree = ast.parse(SOURCE)
    offenders = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        for sub in ast.walk(node):
            if isinstance(sub, ast.Attribute) and sub.attr in ("read_text", "read_bytes", "open"):
                offenders.append((sub.lineno, sub.attr))
    assert not offenders, (
        "scripts/gh_threads.py reads a file at IMPORT time, so importing it needs that file to "
        "exist (this is exactly how the 31.12 CI run went red): %s" % offenders)


def fake_fetcher(total: int, record: list):
    """A GitHub that returns `total` comments, 100 to a page, and records the paths asked for."""
    made = [{"id": i, "body": "comment %d" % i, "user": {"login": "u"},
             "created_at": "2026-12-31T00:00:00Z"} for i in range(1, total + 1)]

    def fetch(path: str):
        record.append(path)
        page = int(path.rsplit("page=", 1)[1])
        start = (page - 1) * 100
        return 200, made[start:start + 100]

    return fetch


def test_a_137_comment_thread_is_two_pages_and_the_reader_asks_for_the_second():
    record: list = []
    comment, note = gh_threads.last_comment("x402-foundation/x402", 4367, 137,
                                            fetch=fake_fetcher(137, record))
    assert record == ["/issues/4367/comments?per_page=100&page=2"], record
    assert comment["id"] == 137, "the reader returned comment %s, not the newest" % comment["id"]
    assert note == "", note


def test_pages_for_never_returns_zero_and_rounds_up():
    assert gh_threads.pages_for(0) == 1
    assert gh_threads.pages_for(1) == 1
    assert gh_threads.pages_for(100) == 1
    assert gh_threads.pages_for(101) == 2
    assert gh_threads.pages_for(137) == 2


def test_all_comments_reads_every_page_and_says_it_is_complete():
    record: list = []
    rows, pages, complete = gh_threads.all_comments("x402-foundation/x402", 4367, 137,
                                                    fetch=fake_fetcher(137, record))
    assert len(rows) == 137, len(rows)
    assert rows[-1]["id"] == 137
    assert pages == 2 and complete is True
    assert record == ["/issues/4367/comments?per_page=100&page=1",
                      "/issues/4367/comments?per_page=100&page=2"], record


def test_all_comments_admits_when_a_cap_stopped_it():
    """A subset printed as the whole thread is the defect, so the cap has to be visible."""
    record: list = []
    rows, pages, complete = gh_threads.all_comments("x402-foundation/x402", 4367, 500,
                                                    cap=2, fetch=fake_fetcher(500, record))
    assert complete is False, "a capped read claimed to be complete"
    assert len(rows) == 200, len(rows)


def test_the_reader_notices_a_stale_comment_count():
    """A full last page means the count we were given was wrong; the note says so rather than silently."""
    def fetch(path: str):
        page = int(path.rsplit("page=", 1)[1])
        start = (page - 1) * 100
        rows = [{"id": i, "body": "b", "user": {"login": "u"},
                 "created_at": "2026-12-31T00:00:00Z"} for i in range(start + 1, start + 101)]
        return 200, rows

    comment, note = gh_threads.last_comment("x402-foundation/x402", 4367, 137, fetch=fetch)
    assert comment["id"] == 200
    assert "stale" in note, note
