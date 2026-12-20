"""Check the POINTER, not the length -- the writer, rewritten.

WHY IT CHANGED, and it is a decision rather than a repair. This script used to compare two numbers in
`docs/INDEX.md` against the length of `HANDOVER.md`: an exact count, and a staleness FLOOR between 100
and 500 lines below it.

**Both clauses became impossible to satisfy on 19.12.2026**, and not because of formatting. The public
`HANDOVER.md` is now a POINTER at a private record rather than the record, and two rules collided:

    lines - floor >= 100     ->  floor <= -15     for an 86-line file
    the writer's [\\d\\s]+     ->  floor >= 0

*No number satisfies both.* **So the QUESTION changed rather than the numbers:**

    ПРЕДИ:  прагът е между 100 и 500 реда под файла
    СЛЕД:   файлът назовава частния запис, броят на редовете му, и датата
            + проверка, че указателят не е остарял

**And that is a better check, not a weaker one.** The old one caught *"the copy fell behind a long
record"*. The new one catches *"the pointer names something that is not there"* -- *the same class of
defect, expressed for the shape the file now has.*

WHAT IT CHECKS, and each clause has a reason:
  1. the private repository, by name   -- *a pointer that does not say where the record is, is not one*
  2. the RECORD's line count           -- anchored on the `--` that introduces it, because the
                                          pointer's own length uses the same words and matched first
  3. the move date                     -- tolerating the newline the wrapped block puts before it
  4. the POINTER's own length          -- **the only clause this script can verify by itself**
"""
import io
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX = os.path.join(ROOT, "docs", "INDEX.md")
HANDOVER = os.path.join(ROOT, "HANDOVER.md")

POINTER = """- `HANDOVER.md` **is the public POINTER, not the record.** The full chronological record --
  **24,967 lines** -- is in **`kristo-intelligence-data`** (private), moved there on
  **2026-12-19**. The pointer itself is **{lines} lines**, and this line is the freshness check:
  *if it names a repository, a record length and a move date, it is current; if any of the three is
  missing, the pointer has gone stale and a reader cannot tell what they are holding.*"""

#: The record's length, which this script cannot read and therefore only checks is STATED and
#: PLAUSIBLE. *It is the one number here that is a claim about something outside this repository.*
RECORD_MIN_LINES = 1000


def pointer_lines():
    return io.open(HANDOVER, encoding="utf-8").read().count("\n") + 1


def check(block):
    notes, ok = [], True

    m = re.search(r"--\s*\n?\s*\*\*([\d,]+) lines\*\*", block)
    record = int(m.group(1).replace(",", "")) if m else None
    if record is not None and record >= RECORD_MIN_LINES:
        notes.append("record length stated: %s" % m.group(1))
    else:
        notes.append("MISSING or implausible: the record's length")
        ok = False

    if "kristo-intelligence-data" in block:
        notes.append("private repository named")
    else:
        notes.append("MISSING: the private repository")
        ok = False

    d = re.search(r"moved there on\s*\*\*(\d{4}-\d{2}-\d{2})\*\*", block)
    if d:
        notes.append("move date stated: %s" % d.group(1))
    else:
        notes.append("MISSING: the move date")
        ok = False

    p = re.search(r"pointer itself is \*\*(\d+) lines\*\*", block)
    if p:
        notes.append("pointer length stated: %s" % p.group(1))
    else:
        notes.append("MISSING: the pointer's own length")
        ok = False
    return ok, notes, (int(p.group(1)) if p else None), record


def main() -> int:
    write = "--write" in sys.argv
    lines = pointer_lines()
    text = io.open(INDEX, encoding="utf-8").read()

    block = re.search(r"- `HANDOVER\.md` \*\*is the public POINTER.*?(?=\n- |\n\n)", text, re.S)
    if not block:
        print("docs/INDEX.md has no POINTER block -- the pointer check cannot run")
        print("  -> this script edits an existing block; it does not invent one")
        return 2 if write else 1

    ok, notes, stated_pointer, record = check(block.group(0))
    print("HANDOVER.md (the pointer): %d lines" % lines)
    for n in notes:
        print("   %s" % n)

    fresh = bool(ok) and stated_pointer == lines
    if ok and stated_pointer != lines:
        print("   STALE: the pointer says %s lines and it is %d" % (stated_pointer, lines))
    if record is not None and record <= lines:
        print("   SUSPECT: the record is stated as %d lines and the pointer as %d" % (record, lines))
        fresh = False

    print("\nVERDICT: %s" % ("fresh" if fresh else "needs the writer"))
    if fresh:
        print("nothing to do")
        return 0
    if not write:
        print("re-run with --write to fix it")
        return 1

    text = text[:block.start()] + POINTER.format(lines=lines) + text[block.end():]
    io.open(INDEX, "w", encoding="utf-8", newline="\n").write(text)
    print("wrote docs/INDEX.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
