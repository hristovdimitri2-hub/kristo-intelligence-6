# -*- coding: utf-8 -*-
"""Rewrite `docs/INDEX.md`'s state-of-the-tree numbers from the tree itself.

WHY. `docs/INDEX.md` opens by telling an external auditor how to check whether their copy
is live, and the check it gave them was:

    "HANDOVER.md must be over 8 400 lines and must reach §135."

Measured 02.12.2026: the live file is **16,854 lines reaching §EK**. So the guard certified
a copy that was 8,400 lines and ninety sections out of date — and that guard is the reason
`docs/INDEX.md` complains, four lines earlier, that *"three independent audits so far were
performed against stale copies"*. **The instrument that was supposed to catch stale copies
was itself stale.**

Every number below is therefore DERIVED, never typed. Same principle as
`X402_TOKEN_DOMAIN_EXTRA` and `PLAN_PRICES`: one place, two readings, and a test that fails
when they disagree (`tests/test_index_is_not_stale.py`).

    python scripts/bump_index_freshness.py            # report only
    python scripts/bump_index_freshness.py --write    # rewrite INDEX.md
"""
import argparse
import pathlib
import re
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parent.parent
HANDOVER = REPO / "HANDOVER.md"
INDEX = REPO / "docs" / "INDEX.md"

#: Approximations carry a tilde in the table, so they are rounded to the nearest 50.
SIZED = {
    "main.py": REPO / "main.py",
    "config.py": REPO / "config.py",
    "services/connectors.py": REPO / "services" / "connectors.py",
    "services/verifier.py": REPO / "services" / "verifier.py",
    "integrations/dashboard_store.py": REPO / "integrations" / "dashboard_store.py",
    "app/blueprints/discovery.py": REPO / "app" / "blueprints" / "discovery.py",
    "redaction.py": REPO / "redaction.py",
}


def handover_facts():
    text = HANDOVER.read_text(encoding="utf-8")
    lines = text.count("\n") + 1
    sections = re.findall(r"^## (§[A-Z]{2,3})\b", text, re.M)
    return lines, (sections[-1] if sections else "?")


def counted_tests():
    """The collected count, read the same way `bump_suite_count.py` reads it.

    NOT RE-IMPLEMENTED. A second way to count the same suite is a second place for one
    fact, which is the defect this whole file is about — and within five minutes of
    writing it the two methods disagreed by one (1788 here, 1789 there) for reasons
    neither of them explained. One collector, two readers.
    """
    sys.path.insert(0, str(REPO / "scripts"))
    try:
        import bump_suite_count
        return bump_suite_count.collect()
    except Exception as exc:                                        # noqa: BLE001
        print("could not reuse the suite collector (%s: %s)" % (type(exc).__name__, exc))
        return None


def rounded(path):
    return int(round((path.read_text(encoding="utf-8").count("\n") + 1) / 50.0) * 50)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()

    lines, last_section = handover_facts()
    tests = counted_tests()
    sizes = {name: rounded(path) for name, path in SIZED.items()
             if path.exists()}

    print("HANDOVER.md      : %d lines, last section %s" % (lines, last_section))
    print("tests collected  : %s" % tests)
    for name, value in sorted(sizes.items()):
        print("   %-34s ~%d" % (name, value))

    text = INDEX.read_text(encoding="utf-8")
    before = text

    # 1. THE FRESHNESS THRESHOLD — the guard, and the reason this script exists.
    #    Stated as a floor rather than an exact figure, so it stays true between runs
    #    while still refusing a copy that is thousands of lines behind.
    floor = (lines // 500) * 500
    text = re.sub(
        r"- `HANDOVER\.md` must be \*\*over [\d\s]+lines\*\* and must reach \*\*§\w+\*\*\.",
        "- `HANDOVER.md` must be **over %s lines** and must reach **%s**."
        % ("{:,}".format(floor).replace(",", " "), last_section),
        text, count=1)

    # 2. THE TEST COUNT IS NOT WRITTEN HERE, ON PURPOSE. It was, for about ten minutes,
    #    and that made two writers for one number: this script and
    #    `scripts/bump_suite_count.py`, which disagreed immediately (1792 against 1788)
    #    and were caught only because a test compared them. `bump_suite_count.py` owns
    #    it and now lists `docs/INDEX.md` among its sites, so the suite size has one
    #    writer and three readers. **One fact, one writer.**
    tests = counted_tests()
    if tests is not None:
        stated = re.search(r"\| ([ \d]+) tests \|", text)
        if stated and int(stated.group(1).replace(" ", "")) != tests:
            print("   note: INDEX.md says %s tests and the suite collects %d — run "
                  "scripts/bump_suite_count.py --write (that script owns this number)"
                  % (stated.group(1), tests))

    # 3. The line count quoted in prose, which is a THIRD place the same fact lived:
    #    `HANDOVER.md — chronological record, 4300+ lines`. Found by grepping the file
    #    for the fact after the first two were fixed, rather than by trusting that two
    #    was all of them.
    text = re.sub(r"chronological record, [\d,]+\+? lines",
                  "chronological record, %s lines" % ("{:,}".format(lines)),
                  text, count=1)

    # 4. The file sizes, matched by their leading backticked path.
    for name, value in sizes.items():
        text = re.sub(r"(\| `%s` \| )~?[\d\s]+( \|)" % re.escape(name),
                      r"\g<1>~%d\g<2>" % value, text, count=1)

    # 5. THE POINTER'S OWN LENGTH — the fourth place the same fact lived, and the one
    #    that had a reader and no writer until 28.12.2026.
    #
    #    `tests/test_index_is_not_stale.py` asserts this exact clause, and its docstring
    #    says of this script: *"scripts/bump_index_freshness.py rewrites the numbers; this
    #    test is what makes running it non-optional."* **For this one number that was
    #    false: the test read a fact the script never wrote.** *Measured 28.12.2026 — one
    #    bullet added to `HANDOVER.md`'s habits turned the suite red, `--write` answered
    #    "INDEX.md already agrees with the tree", and the only way through was to edit the
    #    number by hand, which is precisely the hand-typed value this project keeps
    #    deleting.* **A test that promises a writer must have one.** So the clause is
    #    derived here, from the same `lines` the test derives, because two derivations of
    #    one number are two chances to disagree.
    text = re.sub(r"The pointer itself is \*\*[\d,]+ lines\*\*",
                  "The pointer itself is **%d lines**" % lines, text, count=1)

    changed = text != before
    if args.write and changed:
        # LF ONLY, ON EVERY PLATFORM. `Path.write_text` translates "\n" to "\r\n" on Windows, so this
        # `--write` used to flip the file's line endings while git's `eol=lf` attribute kept the change
        # out of the diff — *the committed blob stayed LF and the working copy did not.* **A difference
        # a diff cannot show is a difference nobody reviews.** Measured 31.12.2026: one run was enough
        # for `git ls-files --eol docs/INDEX.md` to answer `w/crlf`, and nothing in the suite noticed.
        raw_before = INDEX.read_bytes()
        INDEX.write_text(text, encoding="utf-8", newline="\n")
        raw_after = INDEX.read_bytes()
        if (b"\r\n" in raw_after) != (b"\r\n" in raw_before):
            INDEX.write_bytes(raw_before)          # put it back rather than leave a half-write
            print("\nREFUSING to write %s — the rewrite changed the line endings"
                  % INDEX.relative_to(REPO))
            return 1
        print("\nwrote %s" % INDEX.relative_to(REPO))
    elif changed:
        print("\nINDEX.md is STALE — run with --write")
    else:
        print("\nINDEX.md already agrees with the tree")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
