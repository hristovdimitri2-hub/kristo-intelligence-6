"""Does the consolidated task list actually contain every task?

The owner's instruction of 29.12.2026 was that the consolidation must drop nothing, because the
droppings are what cost this project. A promise of completeness is worth nothing, so this script
turns the promise into a check:

  * `docs/TASK_INVENTORY_29DEC2026.md` is the evidence — 179 numbered rows, each citing a `file:line`.
  * `docs/OPEN_TASKS.md` is the priority order over those rows, and cites each one as ``# N``.
  * A contradiction in the inventory is cited as ``C N``.

This script reads both files and refuses when a row has no home in the list. It prints the two
counts side by side rather than only the verdict, because a counter that disagrees with the list
printed beside it is this project's most expensive recurring defect.

Run:  python scripts/check_task_coverage.py
      python scripts/check_task_coverage.py --show-missing
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
INVENTORY = ROOT / "docs" / "TASK_INVENTORY_29DEC2026.md"
CONSOLIDATED = ROOT / "docs" / "OPEN_TASKS.md"

# A row of the inventory table: "| 12 | item ... |". Anchored, so a "# 12" inside prose
# or a "| # |" header cannot be mistaken for a row.
ROW = re.compile(r"^\|\s*(\d+)\s*\|", re.MULTILINE)
# How the consolidated list cites rows: "-> #12" / "-> #12, #13, #47". The arrow is
# required, so a bare issue number such as "#1308" or "#19" is never mistaken for a row
# reference -- and this list itself names several issue numbers inside that range.
# The whole group after the arrow is taken, then the numbers out of it.
TAG_GROUP = re.compile(r"\u2192\s*((?:#\d+[\s,]*)+)")
TAG = re.compile(r"#(\d+)")
# A contradiction is cited as the first cell of its row in the list's table: "| C12 |".
CONTRA = re.compile(r"^\|\s*C(\d+)\s*\|", re.MULTILINE)
# The inventory's contradictions are numbered in a list under its own heading.
CONTRA_HEADING = re.compile(r"^##\s+Contradictions\s*$", re.MULTILINE)


def coverage(inventory_text: str, consolidated_text: str) -> dict:
    """Pure: both texts in, the coverage answer out. No files, so it is testable."""
    rows = sorted({int(n) for n in ROW.findall(inventory_text)})
    cited = {
        int(n)
        for group in TAG_GROUP.findall(consolidated_text)
        for n in TAG.findall(group)
    }

    # Rows are numbered from 1 without gaps; if that is not true the inventory itself is
    # malformed and the coverage answer below would be meaningless.
    expected = set(range(1, max(rows) + 1)) if rows else set()
    gaps = sorted(expected - set(rows))

    # Contradictions: counted from the numbered list that follows the heading, not from
    # every "C<digit>" in the file (prose mentions C1 in passing).
    contra_count = 0
    tail = inventory_text.split("## Contradictions", 1)
    if len(tail) == 2:
        contra_count = len(re.findall(r"^\d+\.\s+\*\*", tail[1], re.MULTILINE))
    contra_cited = {int(n) for n in CONTRA.findall(consolidated_text) if int(n) <= contra_count}

    return {
        "rows": len(rows),
        "rows_max": max(rows) if rows else 0,
        "gaps": gaps,
        "missing": sorted(expected - cited),
        "cited": len(cited & expected),
        "contradictions": contra_count,
        "contradictions_missing": sorted(set(range(1, contra_count + 1)) - contra_cited),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--show-missing", action="store_true")
    args = parser.parse_args()

    inventory_text = INVENTORY.read_text(encoding="utf-8")
    consolidated_text = CONSOLIDATED.read_text(encoding="utf-8")
    result = coverage(inventory_text, consolidated_text)

    print(f"inventory rows        : {result['rows']} (numbered 1..{result['rows_max']})")
    print(f"rows cited in the list: {result['cited']}")
    print(f"contradictions        : {result['contradictions']}")
    print(f"contradictions cited  : {result['contradictions'] - len(result['contradictions_missing'])}")

    # A zero has to be checked before it is printed: an empty read is a problem with the
    # question, not an answer about the work.
    if result["rows"] == 0:
        raise SystemExit(
            "the inventory yielded ZERO rows — that is a failure to read the table, not a "
            f"complete list. Check that {INVENTORY.name} still holds the '| n |' table."
        )
    if result["gaps"]:
        raise SystemExit(f"the inventory's numbering has gaps: {result['gaps']}")

    failures = []
    if result["missing"]:
        failures.append(
            f"{len(result['missing'])} inventory row(s) have NO home in the consolidated list: "
            + (", ".join(f"#{n}" for n in result["missing"]) if args.show_missing else
               ", ".join(f"#{n}" for n in result["missing"][:20]) +
               (" ..." if len(result["missing"]) > 20 else ""))
        )
    if result["contradictions_missing"]:
        failures.append(
            "contradiction(s) with no entry in the list: "
            + ", ".join(f"C{n}" for n in result["contradictions_missing"])
        )

    if failures:
        for line in failures:
            print("REFUSED — " + line)
        print("\nThe list does not contain every task yet.")
        raise SystemExit(1)

    print(
        f"\nOK — all {result['rows']} inventory rows and all "
        f"{result['contradictions']} contradictions have a home in {CONSOLIDATED.name}."
    )


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
