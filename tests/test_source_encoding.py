"""Repository hygiene: the actual bytes of every text file we commit.

WHY THIS EXISTS
On 29.11.2026 a two-line version bump was applied like this, from PowerShell:

    (Get-Content app/blueprints/discovery.py -Raw) -replace '1638', '1639' |
        Set-Content app/blueprints/discovery.py -NoNewline -Encoding utf8

On Windows PowerShell 5 `Get-Content -Raw` decodes the file using the console's
ANSI code page -- cp1251 on this machine -- and `Set-Content -Encoding utf8`
writes it back as UTF-8 **with a byte-order mark**. The round trip is silent and
total:

  * every em-dash (U+2014) became the three characters U+0432 U+0402 U+201D,
  * every accented letter was mangled the same way,
  * and the file gained a BOM.

Nothing failed at the time. The file still parsed, the diff still looked like a
version bump, and the damage only surfaced because five unrelated tests assert
on the *text* of `llms.txt` and `/validation` and started failing. `README.md`
had already been damaged the same way in commit `fb698df` and was published to
GitHub that way.

The two assertions below are the general form of that failure. They are cheap,
they name the offending file, and they hold for any future file -- which is the
point, because the next occurrence will be in a file nobody thought to check.

They run against the WORKING TREE -- tracked files **plus untracked files git
would not ignore** -- which is what a reviewer reads and what gets committed. In
CI that is exactly the committed content; locally it means the guard fires before
the commit rather than after the push. See `tracked_text_files` for why the
untracked half was added on 01.12.2026.

The companion check for the *other* half of the same accident -- Cyrillic text
in a committed document -- already exists as `scripts/doc_language_audit.py` in
the `language` CI job. This is the half that audit cannot see, because it only
looks at `.md` files and the file that was damaged worst was a `.py`.
"""

import os
import subprocess

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

#: The exact three-character string a UTF-8 em-dash becomes when it is read as
#: cp1251 and written back out: U+0432, U+0402, U+201D. The first two render as
#: Cyrillic letters and the third as a typographic quote, which is why the
#: damage reads as text rather than as noise.
#:
#: THIS COMMENT ITSELF WAS THE FIRST THING THIS TEST CAUGHT, and the way it
#: happened is worth keeping. The block originally spelled the three characters
#: out literally while claiming, in its own last line, that the file was written
#: in escapes so that it "cannot itself be the thing it is looking for". It was
#: exactly that thing. The test passed on the machine that wrote it and failed
#: on CI -- because `git ls-files` does not list an UNTRACKED file, so the local
#: run scanned 468 files and CI scanned 469. A scan built on tracked files
#: cannot check the file that is about to become one.
MOJIBAKE_EM_DASH = "\u0432\u0402"

#: The same accident applied to a four-byte UTF-8 character (an emoji).
MOJIBAKE_EMOJI = "\u0440\u045f"

BOM = b"\xef\xbb\xbf"

#: Extensions git would refuse to diff as text anyway. Kept in step with
#: `scripts/doc_language_audit.py` so the two audits agree on what a document is.
BINARY = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".svg",
    ".woff", ".woff2", ".ttf", ".otf", ".eot",
    ".pdf", ".zip", ".gz", ".exe", ".dll", ".so", ".pyc",
    ".mp4", ".mov", ".db", ".sqlite", ".jfif",
}


def tracked_text_files():
    """Every file we might commit that is meant to be text.

    TRACKED **AND UNTRACKED-BUT-NOT-IGNORED**. The first version was
    `git ls-files` alone, and the docstring below has recorded the consequence
    since 29.11.2026: *"a scan built on tracked files cannot check the file that
    is about to become one."* That was not a hypothetical — it had already bitten
    once, when this very module was committed.

    It bit again on 01.12.2026, in exactly the predicted way. A new test file was
    written cleanly, then rewritten once with a PowerShell pipeline that added a
    BOM. The full suite was run locally and passed **1685 green**, the guard
    included, because the file was still untracked; it was staged, committed and
    pushed minutes later, and CI failed on the one assertion that exists to catch
    this. The local green was real and blind at the same time.

    So the walk now includes paths git reports as untracked and not ignored.
    IN CI THE TWO SETS ARE THE SAME, so this changes nothing there. LOCALLY IT
    MEANS THE GUARD FIRES BEFORE THE COMMIT RATHER THAN AFTER THE PUSH, which is
    the entire point: a check that only runs once the damage is irreversible is a
    postmortem, not a guard. The cost is that a stray untracked file with a BOM
    will fail the local suite until it is fixed or ignored — and that is the
    correct direction to be wrong in.

    It bit a THIRD time on 01.12.2026, and this one was not about which files are
    read but about whether the reader exists. The GitLab pipeline in this
    repository runs on `python:3.12-slim`, and that image has no git: measured,
    `command -v git` prints nothing. Every pipeline since this module landed has
    therefore failed, and failed for a reason unrelated to the commit under test.
    The `returncode != 0` skip below cannot help, because the exception is raised
    by the missing binary rather than returned by it. Hence the `except OSError`
    around the call: it does not turn the failure into a skip, it turns it into a
    sentence that says what to install. `.gitlab-ci.yml` installs git and asserts
    it, so the job now fails at the top with one line if a future image drops it
    again.
    """
    paths = set()
    for args in (["git", "ls-files"],
                 ["git", "ls-files", "--others", "--exclude-standard"]):
        try:
            result = subprocess.run(args, cwd=REPO, capture_output=True,
                                    text=True, encoding="utf-8")
        except OSError as exc:
            # A MISSING BINARY IS NOT A MISSING TREE, and it must not be allowed
            # to read as one. `subprocess.run` raises FileNotFoundError when `git`
            # is not on PATH, and that happens BEFORE the `returncode != 0` branch
            # below -- so the skip written for a non-git tree never fires and the
            # four tests in this module die with a traceback naming subprocess.py
            # rather than the cause. Measured on 01.12.2026 twice: with git removed
            # from PATH (4 failed), and inside `python:3.12-slim`, which is the
            # image the GitLab job uses and which ships no git at all.
            #
            # The temptation is to make this a skip, because a skip is green and
            # green is comfortable. That would be the exact mistake
            # `test_the_repository_has_files_to_check` exists to prevent: the audit
            # would check nothing on precisely the machines where nobody is
            # watching it. So it FAILS, in one sentence that names the fix.
            pytest.fail(
                "cannot run %r: %s. This audit reads the repository through git, "
                "so an environment without git cannot run it. Install git -- the "
                "GitLab job installs it explicitly -- or run this module where it "
                "exists. A missing tool must not read as a passing check."
                % (args[0], exc))
        if result.returncode != 0:
            pytest.skip("not a git working tree")
        paths.update(line.strip() for line in result.stdout.splitlines()
                     if line.strip())
    for path in sorted(paths):
        if os.path.splitext(path)[1].lower() in BINARY:
            continue
        if os.path.isfile(os.path.join(REPO, path)):
            yield path


def read_bytes(path):
    with open(os.path.join(REPO, path), "rb") as fh:
        return fh.read()


def test_the_repository_has_files_to_check():
    """A test that silently checks nothing is worse than no test.

    This audit walks whatever git tracks, plus whatever is untracked and not
    ignored, so if the walk ever returns an empty list the tests below would pass
    while proving nothing.
    """
    files = list(tracked_text_files())
    assert len(files) > 100, "only %d text files found" % len(files)
    assert "README.md" in files, "README.md is not tracked?"
    assert "app/blueprints/discovery.py" in files


def test_no_tracked_text_file_is_a_cp1251_round_trip():
    """No file carries the signature of having been re-encoded through cp1251.

    The signature is not "contains Cyrillic": several files legitimately hold
    Bulgarian strings, and `docs/AP2_RADAR.md` is Bulgarian by design. It is the
    specific pair of characters that only this accident produces.
    """
    offenders = []
    for path in tracked_text_files():
        raw = read_bytes(path)
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            # A separate concern, and one the language audit also reports.
            continue
        found = text.count(MOJIBAKE_EM_DASH) + text.count(MOJIBAKE_EMOJI)
        if found:
            offenders.append((path, found))
    assert not offenders, (
        "these files were re-encoded through cp1251 and their em-dashes are "
        "now mojibake: %s. Do not fix this with a PowerShell text cmdlet -- "
        "that is what caused it. Reverse it with the Windows cp1251 table."
        % ", ".join("%s (%d)" % (p, n) for p, n in sorted(offenders)))


def test_no_tracked_text_file_starts_with_a_byte_order_mark():
    """No file we commit begins with a BOM.

    A UTF-8 BOM is the other half of the same accident. Python 3 tolerates one
    in a source file, which is exactly why it travels unnoticed; in a Markdown
    document it renders as nothing; and in a file whose SHA-256 we serve to a
    third party for verification it changes the hash.
    """
    offenders = [path for path in tracked_text_files()
                 if read_bytes(path).startswith(BOM)]
    assert not offenders, (
        "these files begin with a UTF-8 byte-order mark: %s. `Set-Content "
        "-Encoding utf8` in Windows PowerShell 5 adds one; write UTF-8 without "
        "it instead." % ", ".join(sorted(offenders)))


def test_every_tracked_text_file_is_valid_utf8():
    """A file that is not UTF-8 cannot be diffed, reviewed or served honestly."""
    offenders = []
    for path in tracked_text_files():
        try:
            read_bytes(path).decode("utf-8")
        except UnicodeDecodeError as exc:
            offenders.append("%s (%s)" % (path, exc))
    assert not offenders, "not valid UTF-8: %s" % ", ".join(offenders)


def test_a_missing_git_fails_loudly_rather_than_skipping(monkeypatch):
    """The regression test for the GitLab pipeline, which was red for a day.

    `python:3.12-slim` ships no git. `subprocess.run(["git", ...])` then raises
    FileNotFoundError, which escapes before the `returncode != 0` branch written
    to skip a non-git tree — so instead of skipping, or failing with a reason,
    the four tests above died with a traceback pointing at subprocess.py. Every
    pipeline since this module landed failed that way, including commits whose
    GitHub CI was green, because GitHub's runner has git and GitLab's image does
    not.

    The assertion is deliberately about the KIND of outcome and not the wording.
    A failure is a failure; a skip is a green that checked nothing. If someone
    later "tidies" the OSError branch into `pytest.skip`, this test goes red and
    says which of the two it got.
    """
    def git_is_not_installed(*_args, **_kwargs):
        raise FileNotFoundError(2, "The system cannot find the file specified",
                                "git")

    monkeypatch.setattr(subprocess, "run", git_is_not_installed)
    with pytest.raises(BaseException) as caught:
        list(tracked_text_files())
    assert type(caught.value).__name__ == "Failed", (
        "a missing git must FAIL this audit, not skip it: got %s (%s). A skip "
        "here is a green that read no files at all."
        % (type(caught.value).__name__, caught.value))
    assert "git" in str(caught.value), (
        "the failure must name the missing tool, or the reader has to guess: %s"
        % caught.value)
