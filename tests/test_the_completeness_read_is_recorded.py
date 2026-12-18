"""THE COMPLETENESS READ IS COMMITTED AS EVIDENCE, and these keep it true.

WHY. On 18.12.2026 the completeness read found **twenty settlements that reached our receivers with
no row in `payment_guards`** — thirteen of them from our own demo buyer wallet. Every demand figure
this project publishes comes from that table, so the finding changes what all of them mean: they are
floors, and now there is a measured reason rather than a cautious adjective.

The record lives at `docs/LEDGER_COMPLETENESS.json`. These tests keep four things true:

  * the counts stay internally consistent, so a later edit cannot quietly reduce the finding;
  * the gap count is not allowed to become zero without the record saying the gaps were closed;
  * the limits stay attached -- an RPC failure during the read is a gap in the READ, and a read
    with gaps cannot claim completeness;
  * and the honest limit of the finding stays stated: it says WHAT, not WHY.
"""

from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RECORD = os.path.join(ROOT, "docs", "LEDGER_COMPLETENESS.json")


def doc():
    with open(RECORD, encoding="utf-8") as fh:
        return json.load(fh)


def test_the_counts_are_internally_consistent():
    """matched + gaps == chain, and matched + ledger-only == ledger. Both directions."""
    d = doc()
    c = d["counts"]
    assert c["matched"] + c["chain_not_ledger"] == c["chain"], (
        "matched + gaps does not equal the chain count, so one of them was edited alone")
    assert c["matched"] + c["ledger_not_chain"] == c["ledger"], (
        "matched + ledger-only does not equal the ledger count")
    assert len(d["gaps"]) == c["chain_not_ledger"], (
        "the gap list length disagrees with the gap count")


def test_the_gaps_are_not_allowed_to_vanish_silently():
    """A finding this serious must be closed explicitly, never deleted.

    If the gaps were genuinely fixed -- the rows backfilled, the write bug repaired -- then say so
    in this file and this test should be changed deliberately. *A record that empties itself is a
    record nobody can audit.*
    """
    d = doc()
    assert d["counts"]["chain_not_ledger"] > 0, (
        "the record now reports zero gaps; if that is real, replace this assertion with the "
        "evidence that closed them rather than deleting the finding")


def test_the_reads_own_gaps_are_recorded():
    """An RPC failure is a gap in the READ, not an absence of transfers."""
    d = doc()
    assert "rpc_errors" in d["method"], (
        "the read does not state how many chunks failed, so a reader cannot tell a complete "
        "read from a lucky one")
    assert "rpc_errors" in d["limits"], "the limit is not restated where limits belong"


def test_the_finding_states_what_it_does_not_establish():
    """It says WHAT, not WHY. Naming the mechanism needs the request log, not the chain."""
    d = doc()
    text = (d.get("what_this_does_not_establish") or "").lower()
    assert text, "the record does not say what it fails to establish"
    assert "why" in text or "mechanism" in text, (
        "the record does not name the open question, so a reader will take it as a diagnosis")


def test_our_own_demo_wallet_is_named_among_the_gaps():
    """THE SHARPEST PART OF THE FINDING, and the easiest to lose.

    Thirteen of the twenty unrecorded settlements are from OUR OWN demo buyer wallet. *A lost
    external payment is a buyer we failed; a lost canary payment is our own instrumentation
    failing.* If a later edit drops this, the finding reads as a buyer problem when it is at
    least as much a book problem.
    """
    d = doc()
    by_payer = {p["payer"].lower(): p for p in d["the_decisive_check"]["by_payer"]}
    demo = "0xe50c5212e8211639c49276da190e248b83935763"
    assert demo in by_payer, (
        "our own demo wallet is no longer named among the gap payers, so the finding reads as "
        "a buyer problem")
    assert by_payer[demo]["chain_gaps"] >= 10, (
        "the demo wallet's gap count fell below ten without explanation")
    assert "demo" in by_payer[demo]["who"].lower(), "the payer is not identified as ours"
