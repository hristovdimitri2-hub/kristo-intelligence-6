"""The supply-chain page must name every priced route, and must not sell what is free.

WHY THIS EXISTS, 31.12.2026. The owner asked where our data actually comes from, and the answer
(`docs/DATA_INVENTORY_AND_EXPANSION.md`) is a table with one row per product. **The first draft of that table
was wrong in both directions**: it listed `/api/v1/forecasts` and `/api/v1/settlements/export` as "what we
sell" — both are free — and it left four of the fourteen priced routes out entirely (`/api/bot-status`,
`/api/v1/since`, `/api/v1/verify-seller/cached`, `/mcp`).

*That is the defect class this project names repeatedly: a page that answers a question partially reads as a
page that answered it.* A reader of the first draft would have concluded we sell fifteen things, two of which
anyone can have for nothing, and would not have seen the cheap tier or the MCP surface at all.

So the table is held equal to `main.X402_PRICE_MAP` in BOTH directions, and the count it states is held to
the map's length. **A route cannot arrive without a row; a row cannot claim a product that is not priced.**
"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import main  # noqa: E402

DOC = ROOT / "docs" / "DATA_INVENTORY_AND_EXPANSION.md"
HEADER = "| What we sell"


def _text() -> str:
    return DOC.read_text(encoding="utf-8")


def _paid_table_rows() -> list:
    """The rows of the one table under the `| What we sell` header."""
    lines = _text().splitlines()
    start = None
    for index, line in enumerate(lines):
        if line.strip().startswith(HEADER):
            start = index
            break
    assert start is not None, "the supply-chain page no longer has a '| What we sell' table"
    rows = []
    for line in lines[start + 2:]:  # +2 skips the header and the |---|---| rule
        if not line.strip().startswith("|"):
            break
        rows.append(line)
    assert rows, "the '| What we sell' table has no rows"
    return rows


def _first_cell(row: str) -> str:
    return row.split("|")[1]


def _paths_in_first_cell(row: str) -> list:
    return re.findall(r"`(/[^`]+)`", _first_cell(row))


def _documented_paid_routes() -> set:
    found = set()
    for row in _paid_table_rows():
        found.update(_paths_in_first_cell(row))
    return found


def test_every_priced_route_has_a_row():
    """A priced route with no row is a product whose source nobody has written down."""
    priced = set(main.X402_PRICE_MAP)
    documented = _documented_paid_routes()
    missing = sorted(priced - documented)
    assert not missing, (
        "these routes are priced in X402_PRICE_MAP and have no row in "
        "docs/DATA_INVENTORY_AND_EXPANSION.md: %s" % missing)


def test_no_row_claims_a_product_that_is_not_priced():
    """A free surface listed as sold is a page that misdescribes the catalogue."""
    priced = set(main.X402_PRICE_MAP)
    extra = sorted(_documented_paid_routes() - priced)
    assert not extra, (
        "these paths are on a 'What we sell' row but are NOT in X402_PRICE_MAP (free): %s"
        % extra)


def test_the_count_the_page_states_is_the_count_the_code_holds():
    """The page states a number; the map is the authority. They are held equal."""
    match = re.search(r"catalogue: (\d+) priced keys", _text())
    assert match, "the page no longer states how many priced keys the catalogue has"
    assert int(match.group(1)) == len(main.X402_PRICE_MAP), (
        "the page says %s priced keys; X402_PRICE_MAP holds %d"
        % (match.group(1), len(main.X402_PRICE_MAP)))


def test_the_two_routes_the_first_draft_sold_are_free_and_stay_named_as_free():
    """The correction stays true, and is written down where the error was."""
    for route in ("/api/v1/forecasts", "/api/v1/settlements/export"):
        assert route not in main.X402_PRICE_MAP, (
            "%s is priced now — the page's 'free surfaces' sentence needs rewriting, "
            "and this test is the reminder" % route)
        assert route in _text(), "%s is not named on the page at all" % route
    free_sentence = _text().split("Beside them, the free surfaces", 1)
    assert len(free_sentence) == 2, "the 'free surfaces' paragraph has been deleted"
    paragraph = free_sentence[1].split("\n\n", 1)[0]
    assert "/api/v1/forecasts" in paragraph
    assert "/api/v1/settlements/export" in paragraph


def test_every_row_keeps_all_four_columns():
    """A row that silently lost a column is a source or a freshness nobody wrote."""
    for row in _paid_table_rows():
        cells = row.strip().strip("|").split("|")
        assert len(cells) == 4, "a row has %d cells, not 4: %s" % (len(cells), row)
        for index, cell in enumerate(cells):
            assert cell.strip(), (
                "column %d of this row is empty, so the row does not answer its own "
                "question: %s" % (index + 1, row))
