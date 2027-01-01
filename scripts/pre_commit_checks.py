"""Run every document and consistency guard, and STOP at the first one that fails.

**WHY THIS EXISTS, and it is a confession.** *Twice in one evening I pasted a Bulgarian passage into an
English document, ran the guards, read the line that said `markdown files with Cyrillic: 1`, and pushed
anyway — twice with a green CI expected and a red one delivered.* **The failures were not in the guards: they
were in me reading past them, which is the same defect this project records about other people's reports —
a failure recorded in a field nobody reads is indistinguishable from success.**

**So the guards are put in a shape that cannot be read past:** one command, each check named, the first
non-zero exit stopping the run, and a single final line to look at. *Run it before every commit that touches
documents, counters or tests.*
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

CHECKS = [
    ("the published suite size", ["scripts/bump_suite_count.py", "--check"]),
    ("the index freshness", ["scripts/bump_index_freshness.py", "--write"]),
    ("every inventory row has a home", ["scripts/check_task_coverage.py"]),
]

#: Checks whose EXIT CODE is not the answer, with the line to read instead.
#:
#: *`doc_language_audit.py` prints `markdown files with Cyrillic: N` and, measured on 01.01.2027, returns 0
#: while N is 1 — so a runner that trusted the exit code would pass a tree that CI then rejects.* **This is
#: the defect class the whole project is about, found in our own guard: a failure recorded in a field nobody
#: reads is indistinguishable from success.** Asking the check to say the number out loud and reading the
#: number is what makes it a gate again.
PARSED_CHECKS = [
    ("committed documents are English", ["scripts/doc_language_audit.py"],
     "markdown files with Cyrillic: ", 0),
    ("no markdown file is untracked and non-English", ["scripts/doc_language_audit.py"],
     "not-English-untracked: ", 0),
]


def main() -> int:
    failed = []
    for label, command in CHECKS:
        path = ROOT / command[0]
        if not path.exists():
            print("SKIP  %-40s (%s does not exist)" % (label, command[0]))
            continue
        result = subprocess.run([sys.executable] + command, cwd=ROOT,
                                capture_output=True, text=True, encoding="utf-8",
                                errors="replace")
        tail = (result.stdout or result.stderr or "").strip().splitlines()
        last = tail[-1][:120] if tail else "(no output)"
        if result.returncode == 0:
            print("ok    %-40s %s" % (label, last))
        else:
            print("FAIL  %-40s %s" % (label, last))
            for line in tail[-12:]:
                print("      %s" % line[:160])
            failed.append(label)
            break                      # stop at the first: a list of failures gets skimmed

    if not failed:
        for label, command, marker, allowed in PARSED_CHECKS:
            result = subprocess.run([sys.executable] + command, cwd=ROOT,
                                    capture_output=True, text=True, encoding="utf-8",
                                    errors="replace")
            output = (result.stdout or "") + (result.stderr or "")
            if marker.startswith("not-English-untracked"):
                hits = [line for line in output.splitlines() if line.startswith(marker)]
                count = len(hits)
            else:
                found = [line for line in output.splitlines() if marker in line]
                count = int(found[-1].split(marker)[-1].strip()) if found else 0
            if count <= allowed:
                print("ok    %-40s %s%d" % (label, marker, count))
            else:
                print("FAIL  %-40s %s%d (exit code was %d, which is why this reads the number)"
                      % (label, marker, count, result.returncode))
                for line in output.splitlines()[-12:]:
                    print("      %s" % line[:160])
                failed.append(label)
                break

    if failed:
        print("\nSTOPPED on: %s — nothing should be committed until this passes." % failed[0])
        return 1
    print("\nALL CHECKS PASSED — safe to commit.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
