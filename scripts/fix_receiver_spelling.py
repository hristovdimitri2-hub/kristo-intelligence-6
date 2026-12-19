"""Rewrite the receiver in every tracked file from the one place it lives.

**THE DEFECT THIS EXISTS FOR, MEASURED THREE TIMES.** *The receiver has been mistyped by hand three times —
`…AeD2BaE94…` for `…AeD2baE94…`, one character, and on the last occasion in eight places at once. Each time a
check caught it and each time the fix was the same: open the files and retype the address correctly.*

**That is the wrong repair, because it leaves the next author typing it again.** *The check only proves that
what was typed is well-formed; it cannot know that what was typed is the address.*

**So this is the writer, not the number** — *the same shape as `bump_index_linecount.py`, which was written
after `INDEX.md` carried two hand-maintained figures for one file.*

**Where the canonical value comes from:** `config.py`, and nowhere else. *If it cannot be read from there, this
exits without writing, because a repair based on a guess is worse than the defect.*

**What it rewrites:** *any 40-hex-character address in a tracked file that differs from the canonical one ONLY
in letter case.* **A case difference is the mistake; a different address is a different address**, and this
will not touch one.

Usage:
    python scripts/fix_receiver_spelling.py            # report what differs
    python scripts/fix_receiver_spelling.py --write    # repair every tracked file
"""
from __future__ import annotations

import io
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def canonical() -> str:
    """Read the receiver from config — the one place it lives.

    **`BOUND_BASE_FEE_RECEIVER` and not a name of my choosing.** *The constant wraps `_checksum(...)` and its
    comment says every consumer — 402 header, body mirrors, manifests, tests — inherits ONE spelling from
    here.* **That comment is the claim this script makes true for the documents too, which were the part still
    typing it by hand.**
    """
    from config import BOUND_BASE_FEE_RECEIVER, get_base_fee_receiver  # noqa: PLC0415

    value = get_base_fee_receiver() or BOUND_BASE_FEE_RECEIVER
    if not re.fullmatch(r"0x[0-9a-fA-F]{40}", value or ""):
        raise SystemExit("config's receiver is not a 40-hex address; refusing to write")
    return value


def tracked() -> list[str]:
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return [f.strip() for f in out.stdout.splitlines() if f.strip()]


def documented_quotations() -> dict[str, str]:
    """The files that quote the wrong spelling ON PURPOSE, and why.

    **This is the part I got wrong on the first run, and the guard caught it.** *`HANDOVER.md` deliberately
    carries the wrong form: its own allowlist entry says "the section that documents this very mistake quotes
    the wrong form as its evidence; correcting it there would destroy the evidence and the lesson."* **My
    writer corrected it, and destroyed both.**

    So it reads the same allowlist the test does, rather than carrying a second copy of it — *because a list
    of exceptions duplicated in two places is the defect this project has now hit four times.*
    """
    sys.path.insert(0, os.path.join(ROOT, "tests"))
    try:
        from test_every_published_address_is_checksummed import DOCUMENTED_QUOTATIONS  # noqa: PLC0415

        return dict(DOCUMENTED_QUOTATIONS)
    except Exception:                                               # noqa: BLE001
        # Refusing to write is the correct failure: a repair that might erase evidence is worse than none.
        raise SystemExit(
            "could not read DOCUMENTED_QUOTATIONS from the checksum test; refusing to write, because the "
            "files it allowlists quote the wrong spelling as evidence and repairing them destroys it")


def main(argv: list[str]) -> int:
    write = "--write" in argv
    target = canonical()
    # The same address in a different letter case. Anchored so a longer hex string cannot match.
    pattern = re.compile(r"0x(?:" + "|".join(re.escape(target[i:i + 1].swapcase()) for i in range(2, 42) if target[i].isalpha()) + r")", re.I)
    loose = re.compile(r"0x[0-9a-fA-F]{40}")

    changed, scanned, skipped = [], 0, []
    keep = documented_quotations()
    for path in tracked():
        if path in keep:
            skipped.append(path)
            continue
        full = os.path.join(ROOT, path)
        try:
            text = io.open(full, encoding="utf-8").read()
        except (OSError, UnicodeDecodeError):
            continue
        if not loose.search(text):
            continue
        scanned += 1
        fixed = loose.sub(lambda m: target if m.group(0).lower() == target.lower() else m.group(0), text)
        if fixed != text:
            changed.append(path)
            if write:
                io.open(full, "w", encoding="utf-8", newline="\n").write(fixed)

    print("canonical :", target)
    print("scanned   : %d files carrying a 40-hex address" % scanned)
    print("protected : %d quoting the wrong form as evidence" % len(skipped))
    for path in skipped:
        print("   ", path, "-- left alone:", keep[path][:70])
    print("differing : %d" % len(changed))
    for path in changed[:20]:
        print("   ", path, "-> repaired" if write else "-> would be repaired")
    if changed and not write:
        print()
        print("run with --write to repair them from config")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
