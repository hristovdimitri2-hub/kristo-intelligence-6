"""CLAIM THE WORK BEFORE YOU DO IT -- because nothing catches a collision of EFFORT.

WHY THIS EXISTS, measured 19.12.2026. **Two sessions worked the same repository on the same day, and
twice they did the same work without knowing:**

  * the correction to Pharos was drafted as section `CA` -- and another session had already written a
    `CA` for Sipiteno. **`send_draft.py` refused, which is how it was caught.**
  * a `docs/PHAROS_PACKAGE.md` was prepared while the other session was **sending the sample and the
    licence**. *Nothing caught that one, and the prepared document is now partly redundant.*

**The pattern in both: an instrument that catches a collision of IDENTITY does not catch a collision
of EFFORT.** *A section code is an identity; "I am writing the Pharos reply" is effort.* **One is
checked in code and the other had nowhere to be said.**

SO THIS IS WHERE IT IS SAID. A claim is a row: what, who, when, and whether it is done. **It is not a
lock and it does not enforce anything** -- *a lock would be wrong, because two sessions SHOULD be able
to work in parallel, and the failure is not parallelism but silence.*

USAGE
    python scripts/claim_work.py --take "the receiver-check product" --as session-18
    python scripts/claim_work.py --list
    python scripts/claim_work.py --done "the receiver-check product"
    python scripts/claim_work.py --check "the receiver-check product"   # exit 1 if taken

WHAT IT REFUSES: *`--take` on something another session took less than `STALE_HOURS` ago.* **That is
the one case where a claim must be a refusal rather than a note** -- *because by the time you discover
the other session is doing it, the work is already half done twice.*

READ-ONLY IN ONE DIRECTION: it never touches the mailbox, and it never deletes a row -- a finished
claim stays, because the record of who did what is the thing that was missing.
"""
from __future__ import annotations

import argparse
import io
import os
import re
import sys
from datetime import datetime, timedelta, timezone

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(ROOT, "docs", "WORK_CLAIMS.md")

#: A claim older than this is treated as abandoned, because a session that has not finished in four
#: hours has either stopped or forgotten -- and *an abandoned claim that blocks work forever is worse
#: than no claim at all.*
STALE_HOURS = 4

HEADER = """# Work claims — who is doing what, right now

**Written 19.12.2026, after two sessions did the same work twice in one day without knowing.** *A
section code collision was caught by `send_draft.py`; a duplicated sample-and-licence package was not,
because nothing checks a collision of EFFORT.*

**This is a noticeboard, not a lock.** *Two sessions should be able to work in parallel — the failure
was never parallelism, it was silence.* **Take a claim before you start, mark it done when it is done,
and read the list before you begin anything that is not obviously yours.**

*Claims go stale after %d hours, because an abandoned claim that blocks work forever is worse than no
claim at all.*

| what | who | taken (UTC) | state |
|---|---|---|---|
""" % STALE_HOURS


def read_rows():
    if not os.path.exists(LEDGER):
        return []
    rows = []
    for line in io.open(LEDGER, encoding="utf-8"):
        if not line.startswith("| ") or line.startswith("| what |") or "|---" in line:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 4:
            rows.append({"what": cells[0].strip("*"), "who": cells[1],
                         "taken": cells[2], "state": cells[3].strip("*")})
    return rows


def write_rows(rows):
    body = HEADER
    for r in rows:
        body += "| %s | %s | %s | %s |\n" % (r["what"], r["who"], r["taken"], r["state"])
    with io.open(LEDGER, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(body)


def parse(ts):
    try:
        d = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
    except Exception:
        return None


def active(rows):
    """Claims that are not done and not stale."""
    now = datetime.now(timezone.utc)
    out = []
    for r in rows:
        if r["state"].lower().startswith("done"):
            continue
        t = parse(r["taken"])
        if t and (now - t) > timedelta(hours=STALE_HOURS):
            continue
        out.append(r)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Claim work so a parallel session can see it.")
    ap.add_argument("--take", help="claim this piece of work")
    ap.add_argument("--as", dest="who", default=os.getenv("DSH_SESSION", "a session"),
                    help="who is claiming it")
    ap.add_argument("--done", help="mark this claim finished")
    ap.add_argument("--check", help="exit 1 if this work is claimed by someone else")
    ap.add_argument("--list", action="store_true", help="show what is claimed")
    a = ap.parse_args()

    rows = read_rows()
    now = datetime.now(timezone.utc).isoformat()[:19]

    if a.list or not any([a.take, a.done, a.check]):
        act = active(rows)
        print("claims on record: %d   active: %d   (stale after %dh)"
              % (len(rows), len(act), STALE_HOURS))
        print()
        for r in act:
            print("   ACTIVE  %-46s %-14s %s" % (r["what"][:46], r["who"][:14], r["taken"][:19]))
        for r in rows:
            if r not in act:
                print("   done    %-46s %-14s %s" % (r["what"][:46], r["who"][:14], r["taken"][:19]))
        return 0

    if a.check:
        clash = [r for r in active(rows)
                 if a.check.lower() in r["what"].lower() and r["who"] != a.who]
        if clash:
            print("CLAIMED by %s at %s: %s"
                  % (clash[0]["who"], clash[0]["taken"], clash[0]["what"]))
            print("  -> say so to them, or claim something else. Nothing here blocks you; it")
            print("     tells you before you spend the hours, not after.")
            return 1
        print("not claimed: %s" % a.check)
        return 0

    if a.take:
        clash = [r for r in active(rows)
                 if a.take.lower() in r["what"].lower() or r["what"].lower() in a.take.lower()]
        clash = [r for r in clash if r["who"] != a.who]
        if clash:
            print("REFUSING: %s already claims '%s' (taken %s)."
                  % (clash[0]["who"], clash[0]["what"], clash[0]["taken"]))
            print("  -> if they have stopped, wait for it to go stale (%dh) or take something else."
                  % STALE_HOURS)
            return 1
        rows.append({"what": a.take, "who": a.who, "taken": now, "state": "**ACTIVE**"})
        write_rows(rows)
        print("claimed: %s  by %s  at %s" % (a.take, a.who, now))
        print("  -> and this is now visible to any session that runs --list.")
        return 0

    if a.done:
        hit = [r for r in rows if a.done.lower() in r["what"].lower()
               and not r["state"].lower().startswith("done")]
        if not hit:
            print("no active claim matching %r" % a.done)
            return 1
        for r in hit:
            r["state"] = "done"
        write_rows(rows)
        print("marked done: %s" % ", ".join(r["what"] for r in hit))
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
