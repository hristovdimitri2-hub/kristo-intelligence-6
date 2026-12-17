"""The buyer reputation record is internally consistent and honestly scoped.

WHY THIS EXISTS. `docs/BUYER_REPUTATION.json` is a published MEASUREMENT about
identifiable third parties (their payout breadth on a public chain), and it is the
first record of its kind this project has produced. Two things can go wrong with a
record like that, and both are worse than having none:

  1. **it can flatter us** -- by counting our own wallets as buyers, or by classifying a
     relayer as an organic customer;
  2. **it can overstate what it knows** -- a payer class published without the clauses
     the method cannot see reads as a verdict rather than a reading.

Both were live risks, and (1) actually happened: the first version called
`0x26eb3ad5...ebcea` a `narrow_sender` on 24 receivers, and `eth_getCode` then showed it
is a CONTRACT. Counting it as an organic payer would have produced the one finding this
project has spent a week refusing to produce.

So these tests pin the scoping, not the figures: the figures move with the chain, and a
test that froze them would be a test that has to be edited every time it is right.
"""

from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RECORD = os.path.join(ROOT, "docs", "BUYER_REPUTATION.json")


def record():
    with open(RECORD, encoding="utf-8") as fh:
        return json.load(fh)


def test_our_own_wallets_are_excluded_and_named():
    """A reputation that counts its author as a buyer is flattery, not a record."""
    doc = record()
    excluded = {a.lower() for a in doc["authors_excluded"]}
    assert excluded, "the record does not publish which addresses are the seller's own"
    # Every address we know to be ours must be in that list, or it counts as a buyer.
    assert main.X402_RECEIVER_ADDRESS.lower() in excluded, (
        "our own receiver is not excluded, so it would be counted as a payer")
    for p in doc["payers"]:
        if p["payer"] in excluded:
            assert p["is_the_seller"] is True, (
                "%s is in authors_excluded but is not flagged as ours" % p["payer"])
        else:
            assert p["is_the_seller"] is False


def test_the_organic_count_never_flatters_us():
    """THE ASSERTION WORTH HAVING.

    If the record claims an organic payer exists, that payer must not be a contract and
    must not be above the sweeper threshold. This is the check that would have caught
    the wrong classification on 17.12.2026 without a human reading the output.
    """
    doc = record()
    for p in doc["payers"]:
        oc = p.get("onchain") or {}
        if oc.get("class") != "narrow_sender":
            continue
        assert oc.get("is_contract") is False, (
            "%s is classified narrow_sender but is a contract; a relayer is "
            "infrastructure, not a customer" % p["payer"])
        assert oc.get("distinct_receivers", 0) < 30, (
            "%s is classified narrow_sender with %s receivers, above the sweeper "
            "threshold" % (p["payer"], oc.get("distinct_receivers")))


def test_the_record_states_what_it_cannot_say():
    """A class published without its blind spots reads as a verdict."""
    doc = record()
    cannot = doc["method"]["cannot_say"]
    assert len(cannot) >= 3, "the method block no longer lists its blind spots"
    joined = " ".join(cannot).lower()
    assert "customer of anybody else" in joined, (
        "the record does not say it cannot see whether a payer buys elsewhere, which "
        "is the clause that separates a customer from a sweeper")
    assert "one day" in joined, (
        "the record does not say that its window total cannot answer the per-day "
        "question Agent Economy's rule uses")


def test_both_windows_are_published():
    """An empty 30-day window must not read as 'nobody pays us'."""
    doc = record()
    assert doc.get("window"), "no 30-day window is stated"
    assert doc.get("all_time"), (
        "only the 30-day window is published; on a service this young that can be "
        "empty by construction and would read as no demand at all")
    assert doc["window_days"] == 30


def test_a_duplicate_log_count_is_never_silently_dropped():
    """The chunked read must report how many duplicates it saw.

    A count that has not been deduped cannot distinguish an artefact of chunking from a
    real number. Measured 0 duplicates on 17.12.2026 for the busiest payer -- which is
    what makes 853 receivers usable as a figure rather than a suspicion.
    """
    doc = record()
    measured = [p for p in doc["payers"]
                if isinstance(p.get("onchain"), dict) and "duplicate_logs_seen" in p["onchain"]]
    assert measured, (
        "no payer carries duplicate_logs_seen, so a chunking artefact could inflate "
        "every receiver count in this record")
    for p in measured:
        assert p["onchain"]["duplicate_logs_seen"] == 0, (
            "%s saw %s duplicate logs; the receiver count is inflated by that much"
            % (p["payer"], p["onchain"]["duplicate_logs_seen"]))
