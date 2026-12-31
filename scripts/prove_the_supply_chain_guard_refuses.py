"""Make the supply-chain guard refuse, on purpose, four ways.

The project's rule: **a guard that has never been seen to refuse is not a guard.**
`tests/test_the_supply_chain_names_every_paid_route.py` reads a document, so a green run could
mean the document is right OR that the reader is broken. This proves the reader is not broken by
feeding it four doctored copies and requiring each to fail.

Run: python scripts/prove_the_supply_chain_guard_refuses.py
"""

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import test_the_supply_chain_names_every_paid_route as guard  # noqa: E402

REAL = guard._text()


def refuses(label, text, test):
    guard._text = lambda: text
    try:
        test()
    except AssertionError as exc:
        print("REFUSED  %-38s %s" % (label, str(exc).splitlines()[0][:90]))
        return True
    finally:
        guard._text = REAL
    print("PASSED   %-38s <- the guard did NOT refuse; it is not a guard" % label)
    return False


def main() -> int:
    failures = []

    # 1. A priced route disappears from the page.
    without_mcp = "\n".join(
        line for line in REAL.splitlines()
        if not line.strip().startswith("| `/mcp`"))
    if not refuses("a priced route has no row", without_mcp,
                   guard.test_every_priced_route_has_a_row):
        failures.append("missing route")

    # 2. A free route is sold on the page.
    sells_free = REAL.replace(
        "| `/api/sales` — on-chain sales history |",
        "| `/api/sales`, `/api/v1/forecasts` — on-chain sales history |", 1)
    if not refuses("a free route is called 'what we sell'", sells_free,
                   guard.test_no_row_claims_a_product_that_is_not_priced):
        failures.append("free route sold")

    # 3. The stated count drifts away from the map.
    wrong_count = REAL.replace("catalogue: 14 priced keys", "catalogue: 15 priced keys", 1)
    if not refuses("the stated count is wrong", wrong_count,
                   guard.test_the_count_the_page_states_is_the_count_the_code_holds):
        failures.append("count")

    # 4. A row loses its source column.
    lost_column = REAL.replace(
        "| our own ledger | **ours, and nobody else can have it** | live |\n| `/mcp`",
        "| | **ours, and nobody else can have it** | live |\n| `/mcp`", 1)
    if lost_column == REAL:
        lost_column = REAL.replace(
            "| our own ledger (`payment_guards`), a per-payer table |",
            "| |", 1)
    if not refuses("a row has an empty column", lost_column,
                   guard.test_every_row_keeps_all_four_columns):
        failures.append("empty column")

    print()
    if failures:
        print("NOT PROVEN: %s" % ", ".join(failures))
        return 1
    print("All four refusals observed. The guard reads the document it claims to read.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
