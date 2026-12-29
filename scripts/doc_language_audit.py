# -*- coding: utf-8 -*-
"""Audit the repository's documents for language and for facts lost in translation.

Two jobs, both mechanical:

1. LANGUAGE (default): count Cyrillic characters in every tracked text file and
   print the ones that still have any. The owner's rule is that every document
   in the repository is English; this is the command that enforces it. Exit 1 if
   any markdown file still contains Cyrillic, except the files addressed to the
   owner — see OWNER_FACING_GENERATED and OWNER_FACING_DIRS below.

2. FACTS (--diff): compare every modified markdown file against its HEAD version
   and report any identifier that vanished — hex tokens, URLs, numbers, code
   fences. A loss is a hard failure. This is the check used when the repository
   was translated on 24 November 2026; it caught one real loss (a gist comment
   id that lost a digit) among many false positives.

Usage:
    python scripts/doc_language_audit.py            # language audit
    python scripts/doc_language_audit.py --diff     # facts lost vs HEAD
    python scripts/doc_language_audit.py --all      # both

**STAGE A NEW FILE BEFORE RUNNING THIS, OR IT WILL NOT BE CHECKED.** *The audit reads
`git ls-files`, so an untracked document is invisible to it -- and "the check passed" then
means "the check did not look". Measured 21.12.2026: a new document passed locally, was
committed, and turned the language job red in CI on a single Cyrillic character inside a
third party's shop name.* **`git add <file>` first, then this.**

Exit 0 = clean, 1 = something to fix.
"""

import io
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CYRILLIC = re.compile("[\u0400-\u04FF]")
HEX = re.compile(r"0x[0-9a-fA-F]{4,}")
URL = re.compile(r"https?://[^\s\)\]\>\"'`]+")
NUM = re.compile(r"\b[\d,\.]{2,}\b")
FENCE = re.compile(r"^```", re.M)
HEAD = re.compile(r"^(#{1,6})\s", re.M)

BINARY = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".svg",
    ".woff", ".woff2", ".ttf", ".otf", ".eot",
    ".pdf", ".zip", ".gz", ".exe", ".dll", ".so", ".pyc",
}

# The acknowledged exceptions to the English rule.
#
# `docs/AP2_RADAR.md` is not a repository document that happens to be Bulgarian —
# it is generated from scratch by `scripts/ap2_radar.py` on every radar run, and
# it is a report to the owner, which the rule keeps in Bulgarian on purpose.
#
# It was translated on 24.11.2026, and the radar overwrote it 16 minutes past the
# next run on the same day: the generator's strings are Bulgarian, so the
# translation cannot survive. Recorded here instead of being translated a second
# time and lost again. The file is still counted and printed below, so it stays
# visible; it is only exempt from failing the exit code.
#
# AND `docs/DRAFTS_for_owner/` IS A DIRECTORY, ADDED 09.12.2026 FOR THE SAME REASON.
# The owner asked to be walked through his own tasks step by step: *"give me the steps
# one by one with all the links, so I can do everything you say."* **A set of
# instructions for a person is addressed to that person, and he reads Bulgarian** — so
# the file is Bulgarian by design, not by accident, and translating it would make it
# harder for the only reader it has. **Anything that is a repository document stays
# English; anything that is a message TO the owner is Bulgarian, which is the same
# split the reports follow.**
# AND `docs/PROMPT_FOR_NEXT_SESSION.md` BELONGS TO THE SAME CATEGORY, ADDED 17.12.2026.
# It is not a description of the project; it is the message the owner pastes into the next
# conversation, and it is written in his language because he is its reader. Committed at
# 2af1b6d without an exemption, which made this audit the only red check on that commit.
# The distinction is the one already recorded above: a repository document is English, a
# message TO the owner is Bulgarian. The prompt is the second kind.
OWNER_FACING_GENERATED = {
    "docs/AP2_RADAR.md",
    "docs/DRAFTS_for_owner/OWNER_STEPS.md",
    "docs/DRAFTS_for_owner/note_to_notorious_dev.md",
    "docs/PROMPT_FOR_NEXT_SESSION.md",
}

#: AND THE DIRECTORY ITSELF, ADDED 20.12.2026 — because the comment above describes a
#: DIRECTORY and the code below checked a SET OF FILENAMES. **The two had disagreed since
#: 09.12 and nothing could see it: every file in `docs/DRAFTS_for_owner/` happened to be
#: English except the two that were listed by name, so the audit was right by accident and
#: would have gone red on the next Bulgarian file written there.** *It did, on
#: `ai_lounge_post.md`, which is the kind of file the directory exists for.*
#:
#: **The rule the directory encodes is about the READER, not about the language:** anything
#: addressed to the owner is Bulgarian, because he reads Bulgarian; anything that is a
#: document OF the repository is English. *A filename list cannot express "addressed to the
#: owner" and the directory can, which is why the directory is the exemption and the two
#: names above are kept only so the older entries stay readable.*
#:
#: **Files here are still counted and printed in the table below, so nothing is hidden** —
#: only the exit code is spared.
OWNER_FACING_DIRS = ("docs/DRAFTS_for_owner/",)


def is_owner_facing(path):
    """Is this file addressed to the owner rather than a document of the repository?"""
    normalised = path.replace("\\", "/")
    return (normalised in OWNER_FACING_GENERATED
            or normalised.startswith(OWNER_FACING_DIRS))


def tracked():
    r = subprocess.run(["git", "ls-files"], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8")
    return [f.strip() for f in r.stdout.splitlines() if f.strip()]


def untracked_documents():
    """Markdown files in the working tree that `git ls-files` cannot see.

    ADDED 29.12.2026, THE SECOND TIME THE SAME TRAP FIRED. The docstring above has warned
    since 21.12 that a new file must be staged or this audit will not check it — and a
    warning is not a guard, so on 29.12 a new session document carried three Cyrillic
    words, the local run printed "markdown files with Cyrillic: 0", and the committed-tree
    job in CI refused the push. *The audit's exit code was true about the files it read and
    false about the file it never opened, which is the §FD failure exactly: a reader that
    silently narrows itself and says nothing.*

    So the scope is reported and the case is refused rather than warned about: an untracked
    markdown file outside the owner-facing exemptions that holds Cyrillic now fails the
    local run too, naming the file. Files that are not documents (gitignored scratch, the
    owner's drafts) are printed as a count so "0" can never be read as "everything".
    """
    r = subprocess.run(["git", "ls-files", "--others", "--exclude-standard"],
                       cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    out = []
    for name in (f.strip() for f in r.stdout.splitlines()):
        if not name or not name.lower().endswith(".md"):
            continue
        full = os.path.join(ROOT, name)
        if not os.path.isfile(full):
            continue
        text = read_text(name)
        if text is None:
            continue
        out.append((name, len(CYRILLIC.findall(text))))
    return out


def read_bytes(path):
    with open(os.path.join(ROOT, path), "rb") as fh:
        return fh.read()


def read_text(path):
    try:
        return read_bytes(path).decode("utf-8")
    except UnicodeDecodeError:
        return None


def language_audit():
    """Every tracked text file: how many Cyrillic characters does it hold?"""
    by_ext = {}
    not_utf8 = []
    for path in tracked():
        ext = os.path.splitext(path)[1].lower()
        if ext in BINARY:
            continue
        full = os.path.join(ROOT, path)
        if not os.path.isfile(full):
            continue
        raw = read_bytes(path)
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            not_utf8.append(path)
            continue
        n = len(CYRILLIC.findall(text))
        if n:
            by_ext.setdefault(ext or "(none)", []).append((n, path))

    total = sum(len(v) for v in by_ext.values())
    print("=== files that still contain Cyrillic: %d ===" % total)
    for ext in sorted(by_ext, key=lambda e: -sum(n for n, _ in by_ext[e])):
        rows = by_ext[ext]
        print("\n--- %s: %d files, %d characters ---"
              % (ext, len(rows), sum(n for n, _ in rows)))
        for n, path in sorted(rows, reverse=True)[:40]:
            print("%7d  %s" % (n, path))

    md_bad = [p for rows in by_ext.values() for _, p in rows
              if p.lower().endswith(".md") and not is_owner_facing(p)]
    if not_utf8:
        print("\n=== files that are not valid UTF-8: %d ===" % len(not_utf8))
        for p in not_utf8:
            print("  " + p)
    print("\nmarkdown files with Cyrillic: %d" % len(md_bad))
    # One machine-readable line per real offender. The per-file table above also
    # lists exempt files, so CI must not scrape that table — it would annotate a
    # file the rule deliberately allows.
    for p in sorted(md_bad):
        print("not-English: %s" % p)
    exempt = sorted(p for rows in by_ext.values() for _, p in rows
                    if is_owner_facing(p))
    if exempt:
        print("exempt (addressed to the owner, Bulgarian by design): %s"
              % ", ".join(exempt))

    # ── THE FILES THIS AUDIT COULD NOT SEE, SAID OUT LOUD ────────────────────────
    #
    # A count of zero above is a fact about the tracked tree and nothing else. On
    # 29.12.2026 an untracked session document held Cyrillic while this audit printed
    # "0", and CI refused the push — so the scope line is mandatory from now on and an
    # untracked, non-exempt markdown file with Cyrillic fails here too.
    invisible = untracked_documents()
    blind = sorted(p for p, n in invisible if n and not is_owner_facing(p))
    print("untracked markdown files not examined: %d" % len(invisible))
    for p, n in sorted(invisible):
        if n:
            print("  %7d  %s%s" % (n, p, "" if is_owner_facing(p) else "   <- NOT TRACKED"))
    for p in blind:
        print("not-English-untracked: %s" % p)

    return 1 if (md_bad or not_utf8 or blind) else 0


def git_show(path):
    r = subprocess.run(["git", "show", "HEAD:" + path], cwd=ROOT,
                       capture_output=True)
    if r.returncode != 0:
        return None
    return r.stdout.decode("utf-8", "replace")


def modified_md():
    r = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8")
    out = []
    for line in r.stdout.splitlines():
        if not line.strip():
            continue
        path = line[3:].strip().strip('"')
        if path.lower().endswith(".md") and os.path.isfile(os.path.join(ROOT, path)):
            out.append(path)
    return out


def tokens(text):
    return {
        "hex": set(HEX.findall(text)),
        "url": set(URL.findall(text)),
        "num": set(NUM.findall(text)),
    }


def facts_audit():
    """Modified markdown vs HEAD: did any identifier vanish?"""
    files = modified_md()
    bad = []
    for path in files:
        old = git_show(path)
        if old is None:
            continue
        new = read_text(path)
        if new is None:
            continue
        to, tn = tokens(old), tokens(new)
        lost = []
        for kind in ("hex", "url", "num"):
            missing = to[kind] - tn[kind]
            if missing:
                lost.append((kind, sorted(missing)[:6]))
        fo, fn = len(FENCE.findall(old)), len(FENCE.findall(new))
        if fo != fn:
            lost.append(("fences", ["%d -> %d" % (fo, fn)]))
        if lost:
            bad.append((path, lost))

    print("=== modified markdown files: %d ===" % len(files))
    print("=== files with a lost identifier: %d ===" % len(bad))
    for path, lost in bad:
        print("\n" + path)
        for kind, items in lost:
            print("    %-6s %s" % (kind, ", ".join(items)))
    return 1 if bad else 0


def main(argv):
    if "--diff" in argv:
        return facts_audit()
    if "--all" in argv:
        return max(language_audit(), facts_audit())
    return language_audit()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
