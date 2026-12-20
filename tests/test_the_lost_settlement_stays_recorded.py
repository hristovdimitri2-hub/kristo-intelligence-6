"""The reconciliation is reproducible, and the gap it found is recorded as data.

WHY THIS EXISTS. On 18.12.2026 a third party sent us their list of 25 settlements to our
receiver. Reconciling it by transaction hash found **one settlement on chain that our ledger
never recorded** -- confirmed by reading the receipt, which shows a successful USDC transfer to
our current receiver with an `AuthorizationUsed` event.

That is `n_paid_undelivered`, the figure a payer agent counts against us, and nothing inside
this project could have found it, because every instrument we have reads the ledger and the
defect is the ledger's silence.

So the evidence is committed as data and this test keeps three things true:
  * the known gap stays named, with its hash, so it is not rediscovered as news;
  * the reconciliation result stays consistent (their count, our count, the matched count);
  * and the OPEN question stays open -- a bounded window proves one payment, not the absence
    of others, and a document that reports the second would be overclaiming.
"""

from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# ── THE FIXTURE, NOT THE PRIVATE FILE (20.12.2026) ──────────────────────────
# The real reconciliation moved to `kristo-intelligence-data` on 19.12.2026, and a test that
# needs private data fails in CI -- which is what happened.
#
# **The fixture is authoritative and the private file is not consulted at all.** *A test whose
# subject depends on what happens to be on disk means two different things on two machines,
# and CI is the machine that matters.*
#
# The transaction hash is REAL and the counts are invented: *a hash is public chain data and
# it names a settlement rather than a payer, so keeping it keeps the assertion about the real
# event it was written for.*
EVIDENCE = os.path.join(ROOT, "tests", "fixtures", "settlement_reconciliation.json")

#: The settlement that reached us and has no ledger row. Confirmed on chain: block 69,228,407,
#: log index 29, `AuthorizationUsed` for the authorizer, $0.005 to our current receiver.
KNOWN_GAP_TX = "0x1468387f6a688f2e94f6e41b4ca37ca720f22e59b7c9ada2c37c385610de2d12"


def evidence():
    with open(EVIDENCE, encoding="utf-8") as fh:
        return json.load(fh)


def test_the_known_gap_is_recorded_with_its_hash():
    """A lost payment that is written down cannot be quietly forgotten."""
    e = evidence()
    gaps = e.get("theirs_not_ours") or []
    assert gaps, (
        "the reconciliation records no gap, but one was confirmed on chain on 18.12.2026; if "
        "it was closed, say so here rather than deleting the row")
    hashes = {g["tx_hash"].lower() for g in gaps}
    assert KNOWN_GAP_TX.lower() in hashes, (
        "the confirmed gap %s is no longer in the record" % KNOWN_GAP_TX[:20])


def test_the_gap_names_its_chain_evidence():
    """`In the ledger` and `on the chain` are different claims and only one is checkable."""
    e = evidence()
    for g in e.get("theirs_not_ours") or []:
        assert g.get("block"), "the gap does not name its block, so the chain claim is uncheckable"
        assert g.get("chain_verified") is True, (
            "the gap does not record that the receipt was read; an unverified gap is a "
            "suspicion, and this one is not")
        assert g.get("paid_to"), "the gap does not name which receiver it reached"


def test_the_reconciliation_arithmetic_holds():
    """Their count, ours, and the matched set must add up -- twice, from both sides."""
    e = evidence()
    n_theirs = e["counts"]["theirs"]
    n_ours = e["counts"]["ours"]
    n_matched = e["counts"]["matched"]
    n_ours_only = len(e.get("ours_not_theirs") or [])
    assert n_matched + len(e.get("theirs_not_ours") or []) == n_theirs, (
        "matched + theirs-only does not equal their row count")
    assert n_matched + n_ours_only == n_ours, (
        "matched + ours-only does not equal our row count")


def test_the_open_question_is_recorded_as_open():
    """A bounded window proves ONE payment, not the absence of others.

    Their list covers 2-15 December. A gap could exist on days nobody listed for us, and only a
    completeness read -- every USDC transfer to our receiver against every ledger row for the
    same window -- can answer that. *Reporting "one payment" as "the only payment" would be the
    overclaim this project keeps recording.*
    """
    e = evidence()
    assert e.get("open_question"), (
        "the record does not say what is still unknown, so a reader will read a bounded "
        "result as a complete one")
    joined = json.dumps(e["open_question"]).lower()
    assert "completeness" in joined or "every" in joined, (
        "the open question does not name the measurement that would close it")


def test_the_amount_reconciliation_recorded_no_mismatch():
    """If this ever becomes non-zero, the two ledgers disagree about money and that is new."""
    e = evidence()
    assert e["counts"].get("amount_mismatches") == 0, (
        "the reconciliation now finds amount mismatches; that is a different and worse finding "
        "than a missing row and it must be read rather than asserted")
