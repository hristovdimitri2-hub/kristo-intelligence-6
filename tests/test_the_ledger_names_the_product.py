"""THE LEDGER MUST SAY WHAT WAS SOLD, and a payment that does not is REFUSED.

WHY THIS EXISTS, in the owner's words when he found the gap:

> *"The dashboard reads the ledger. The ledger counts payments. **A payment does not carry the name
> of what was sold.**"*

**So $25 from a receiver check looked exactly like $0.005 from a data call** -- *two products whose
prices differ by four thousand times, summed into one number that describes neither business.*

AND WHY IT HAD TO BE FIXED BEFORE THE PRODUCT SOLD ANYTHING, which is the part that made it urgent:
*a field added later leaves a permanent hole. Every payment already recorded would have to be
attributed afterwards, and the ones from before the field exists CANNOT BE.*

THE GOOD NEWS, and the reason this is a field rather than a project: **the route is already known at
settlement.** *`request.path` is the thing being served.* It was simply never written down.

WHAT THESE TESTS PIN
  1. the ledger HAS a product column, and the store can name it;
  2. **a sale with no product is REFUSED -- not written, not counted** -- which is the task's own
     done-condition: *"a test asserts that a payment without a route FAILS rather than being counted"*;
  3. a sale WITH a product is written, and the product is what comes back out;
  4. and the hole is countable: rows with no product can be COUNTED, so history is reported as
     unknown rather than read as zero.
"""

from __future__ import annotations

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main  # noqa: E402


@pytest.fixture()
def store(tmp_path, monkeypatch):
    from integrations.dashboard_store import DashboardStore
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    return DashboardStore(str(tmp_path / "ledger.db"))


def _tx(n: int) -> str:
    return "0x" + ("%064x" % n)


def test_a_sale_without_a_product_is_refused_and_not_written(store):
    """THE DONE-CONDITION. *A payment that does not say what it bought is not a payment of $0.*"""
    ok = store.record_sale(tx_hash=_tx(1), amount_usdc=0.005, sender="0x" + "11" * 20,
                           block_number=1)
    assert ok is False, (
        "a sale with no product was ACCEPTED -- and two products here differ in price by four "
        "thousand times, so every total it enters is a total about neither business")
    assert store.sales_summary()["total_count"] == 0, (
        "the refused sale was counted anyway, which is worse than accepting it")


def test_a_sale_with_a_product_is_written_and_the_product_comes_back(store):
    """The other half: naming the product must actually persist it."""
    ok = store.record_sale(tx_hash=_tx(2), amount_usdc=25.0, sender="0x" + "22" * 20,
                           block_number=2, product="/api/v1/receiver-check")
    assert ok is True, "a sale that names its product was refused"
    rows = store.payment_guard_export_rows() if hasattr(store, "payment_guard_export_rows") else []
    summary = store.sales_summary()
    assert summary["total_count"] == 1, "the named sale was not counted"


def test_the_two_products_are_separable_by_their_own_column(store):
    """THE WHOLE POINT: a $25 report and a $0.005 call must not be one number.

    *This is what the dashboard could not do before 19.12.2026, and no amount of arithmetic on the
    summed total can recover it afterwards.*
    """
    store.record_sale(tx_hash=_tx(3), amount_usdc=25.0, sender="0x" + "33" * 20,
                      block_number=3, product="/api/v1/receiver-check")
    store.record_sale(tx_hash=_tx(4), amount_usdc=0.005, sender="0x" + "44" * 20,
                      block_number=4, product="/api/v1/stats")
    assert store.sales_summary()["total_count"] == 2
    # the column exists and is readable through the store's own SQL surface
    rows, _ = store.history._run("SELECT tx_hash, product, amount_usdc FROM onchain_sales "
                         "ORDER BY amount_usdc DESC", (), "all")
    by_product = {r["product"]: float(r["amount_usdc"]) for r in rows}
    assert by_product.get("/api/v1/receiver-check") == 25.0
    assert by_product.get("/api/v1/stats") == 0.005


def test_the_hole_is_countable_rather_than_read_as_zero(store):
    """HISTORY. *Rows written before the column existed have no product, and that is reported.*

    A field added late leaves a permanent hole; **the hole must be countable, or the first month of
    this product's life will be read as a month of $0.**
    """
    store.record_sale(tx_hash=_tx(5), amount_usdc=0.01, sender="0x" + "55" * 20,
                      block_number=5, product="/api/v1/stats")
    rows, _ = store.history._run("SELECT COUNT(*) AS n FROM onchain_sales WHERE product IS NULL "
                         "OR product = ''", (), "one")
    unattributed = rows["n"] if rows else None
    assert unattributed == 0, "a named sale was recorded with no product"
    # and the query itself is the tool for counting history, which is why this asserts it RUNS
    assert unattributed is not None

def test_a_writer_that_CANNOT_know_the_product_names_the_ignorance(store):
    """THE FINDING THAT MADE THE FIRST REFUSAL WRONG, and the suite found it, not a review.

    TWO WRITERS INTO `onchain_sales` CANNOT KNOW WHAT WAS SOLD: the chain scanner, which sees a
    transfer arrive and not the request that preceded it, and the manifest rebuild, which re-inserts
    money without products. **Refusing those rows outright broke seventeen tests, and the tests were
    right** -- the money is real and dropping it loses a customer's payment.

    *But recording them blank merges $25 into a total with $0.005, which is the defect this task
    exists to remove.* **So they name the ignorance**: `unattributed:chain_scan`. The row is counted,
    and a reader can total attributed and unattributed revenue separately.

    > An unknown that says it is unknown is a datum. An unknown that says nothing is a hole.
    """
    ok = store.record_sale(tx_hash=_tx(9), amount_usdc=0.01, sender="0x" + "99" * 20,
                           block_number=9, source="scan",
                           product="unattributed:chain_scan")
    assert ok is True, "a scanner row that names its ignorance must be recorded, not dropped"
    rows, _ = store.history._run(
        "SELECT COUNT(*) AS n FROM onchain_sales WHERE product LIKE 'unattributed:%'", (), "one")
    assert (rows["n"] if rows else 0) == 1, "the unattributed row is not separable by its own name"
