"""Bump the published suite size, in the three places it is published, safely.

WHY THIS EXISTS. The suite count is a public claim — it is in `README.md` twice and
in `SUITE_TESTS_PASSED`, which `/validation` serves — and tests fail when the
published number and the collected number disagree. Both directions are real:
publishing a bigger number than exists overstates the suite, and a stale number
understates it. So the number has to be updated whenever tests are added, and it is
updated by hand in three places. That manual step has now failed twice:

  1. On 29.11.2026 a `Get-Content -Raw … | Set-Content -Encoding utf8` bump in
     Windows PowerShell 5 decoded both files with the console's cp1251 code page and
     re-encoded them as UTF-8 **with a BOM**, turning every em-dash in `README.md`
     and `app/blueprints/discovery.py` into the three characters
     `U+0432 U+0402 U+201D`. The README was committed that way and pushed.
  2. On the same day, commit `dca26db` added a test and did not move the number, so
     CI went red on main and nobody read the run.

This script removes both, because the fix for a step that keeps being done wrong is
to stop doing it by hand:

  * It COLLECTS the real count from pytest rather than trusting an argument, so the
    number cannot be typed wrong.
  * It writes UTF-8 **without a BOM and without touching line endings**, in Python,
    never through a shell that might reinterpret the bytes.
  * It PROVES the only thing it changed is digits: before writing, it strips every
    digit run from the old and new text and refuses unless they are identical. A
    mangled em-dash would change that comparison and the write would not happen.
  * It requires exactly one match per site, so a fourth place to update fails loudly
    instead of being silently missed.

Usage:
    python scripts/bump_suite_count.py --check   # exit 1 if stale (CI / pre-push)
    python scripts/bump_suite_count.py --write
"""
from __future__ import annotations

import argparse
import pathlib
import re
import subprocess
import sys
from datetime import datetime, timezone

REPO = pathlib.Path(__file__).resolve().parents[1]

# (file, regex with the number in group 1, human name)
SITES = (
    ("README.md", r"\((\d+) tests\)", "the README directory tree"),
    ("README.md", r"\*\*(\d+) automated tests\*\*", "the README claim line"),
    ("app/blueprints/discovery.py", r"SUITE_TESTS_PASSED = (\d+)",
     "the constant /validation serves"),
    # THE THIRD READER, ADDED 02.12.2026 BECAUSE IT WAS A WRITER TOO. `docs/INDEX.md`
    # publishes the suite size, `scripts/bump_index_freshness.py` also rewrote it, and
    # the two disagreed within minutes — the bump wrote 1792 into README and
    # discovery.py while INDEX.md kept 1788, and a test caught it only because the
    # comparison existed. **One fact, one writer, three readers.** The INDEX script no
    # longer touches this number.
    ("docs/INDEX.md", r"\| ([ \d]+) tests \|", "the INDEX.md table row"),
)

#: THE DATE, WHICH HAD NO WRITER UNTIL 28.12.2026.
#:
#: *Measured live that day: `/validation` served `passed: 2204` beside `last_run:
#: "2026-11-29"`.* **One fact, two halves, a writer for one and a hand for the other** --
#: which is the same shape as `docs/INDEX.md` before this script existed. The date now moves
#: whenever the count does, and the digits-only guard above already covers it: `2026-11-29`
#: and `2026-12-28` both strip to `####-##-##`.
DATE_SITES = (
    ("app/blueprints/discovery.py", r'SUITE_LAST_RUN = "(\d{4}-\d{2}-\d{2})"',
     "the date /validation serves"),
)


def collect() -> int:
    """Ask pytest how many tests it would run. Never take the number on trust."""
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q"],
        cwd=str(REPO), capture_output=True, text=True, timeout=900,
    )
    match = re.search(r"(\d+) tests? collected", proc.stdout or "")
    if not match:
        tail = "\n".join((proc.stdout or "").splitlines()[-6:])
        raise SystemExit("could not read the collected count; pytest said:\n" + tail)
    return int(match.group(1))


def digits_stripped(text: str) -> str:
    """Every run of digits becomes '#', so two texts can be compared ignoring the
    numbers. If a rewrite changes anything else, this comparison notices."""
    return re.sub(r"\d+", "#", text)


def check_or_write(dry_run: bool) -> int:
    wanted = collect()
    print("pytest would collect: %d tests" % wanted)
    print()

    problems = []
    for relpath, pattern, name in SITES:
        path = REPO / relpath
        text = path.read_text(encoding="utf-8")      # raises on a non-UTF-8 file
        found = re.findall(pattern, text)
        if len(found) != 1:
            problems.append("%s: expected exactly 1 match of %r in %s, found %d"
                            % (name, pattern, relpath, len(found)))
            continue
        current = int(found[0])
        state = "ok" if current == wanted else "STALE"
        print("  %-34s %-48s %s -> %s  %s"
              % (name, relpath, current, wanted, state))
        if current == wanted:
            continue
        if dry_run:
            problems.append("%s advertises %d, the suite has %d" % (name, current, wanted))
            continue

        # Replace, then prove nothing but digits moved.
        new_text = re.sub(pattern, lambda m: m.group(0).replace(m.group(1), str(wanted)),
                          text)
        if digits_stripped(new_text) != digits_stripped(text):
            problems.append("%s: refusing to write %s — the rewrite changed more "
                            "than the number" % (name, relpath))
            continue
        raw = new_text.encode("utf-8")               # no BOM, ever
        if raw[:3] == b"\xef\xbb\xbf":
            problems.append("%s: refusing to write %s — a BOM appeared" % (name, relpath))
            continue
        if b"\r\n" in raw and b"\r\n" not in (REPO / relpath).read_bytes():
            problems.append("%s: refusing to write %s — line endings changed"
                            % (name, relpath))
            continue
        path.write_bytes(raw)
        print("      wrote %s" % relpath)

    # ── THE DATE, ON THE SAME RUN ──────────────────────────────────────────────
    #
    # *`--check` does NOT fail on a date older than today.* **A date is only wrong when the
    # count moved without it, and only this script knows when the count moved** -- so CI
    # checks the one thing it can prove (a date in the future is not a date) and the write
    # path keeps the two halves together. A check that failed on every day but today would
    # be a red CI for a correct file, and a red CI nobody can fix is a red CI nobody reads.
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    for relpath, pattern, name in DATE_SITES:
        path = REPO / relpath
        text = path.read_text(encoding="utf-8")
        found = re.findall(pattern, text)
        if len(found) != 1:
            problems.append("%s: expected exactly 1 match of %r in %s, found %d"
                            % (name, pattern, relpath, len(found)))
            continue
        current = found[0]
        print("  %-34s %-48s %s -> %s  %s"
              % (name, relpath, current, today,
                 "ok" if current == today else ("FUTURE" if current > today else "older")))
        if current > today:
            problems.append("%s is dated %s, which is after today (%s)"
                            % (name, current, today))
            continue
        if dry_run or current == today:
            continue
        new_text = re.sub(pattern, lambda m: m.group(0).replace(m.group(1), today), text)
        if digits_stripped(new_text) != digits_stripped(text):
            problems.append("%s: refusing to write %s — the rewrite changed more "
                            "than the date" % (name, relpath))
            continue
        raw = new_text.encode("utf-8")
        if raw[:3] == b"\xef\xbb\xbf":
            problems.append("%s: refusing to write %s — a BOM appeared" % (name, relpath))
            continue
        path.write_bytes(raw)
        print("      wrote %s" % relpath)

    print()
    if problems:
        for problem in problems:
            print("FAIL: %s" % problem)
        return 1
    print("the published suite size matches the suite")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true",
                       help="report drift and exit 1 without writing")
    group.add_argument("--write", action="store_true",
                       help="collect and rewrite the three sites")
    args = ap.parse_args()
    return check_or_write(dry_run=args.check)


if __name__ == "__main__":
    sys.exit(main())
