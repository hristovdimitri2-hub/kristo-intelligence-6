"""The export must name its own population, because its digest cannot.

WHAT THIS FIXES, found by an outside reviewer on 30.12.2026. `0xelligator` (WITNESS) verified the pinned
`rows_sha256` independently — it reproduces — and then read the export from the other end: **from the block
of the first row to now, our two receivers took 248 USDC transfers while the document carries 224.** Twenty of
the difference are the gaps already listed in `docs/LEDGER_COMPLETENESS.json`, whose chain read stops at block
71973214; **four arrived after that block and were in no row and in no gap list** — verified on chain here,
0.01 USDC each from one payer, in blocks 73257662 to 73259248.

*So the document's digest protects the rows that are there and says nothing about the ones that are not, and
a reader could only discover that by scanning the chain themselves.* The `coverage` block now names the
receivers, the dated chain read, and the omissions — and the payer's address stays absent by the same rule
the rows keep.

These tests pin the block, and the most important one is that the coverage does NOT change `rows_sha256`:
the digest still covers `rows` and nothing else, which is what makes a third party able to recompute it.
"""
from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from services import settlement_export as se  # noqa: E402

CLAIMS = [
    {"tx_hash": "0xaa", "endpoint": "/api/stats", "amount_usdc": 0.005,
     "consumed_at": "2026-12-01T00:00:00Z", "delivered_at": "2026-12-01T00:00:01Z",
     "network": "eip155:8453"},
]

#: A later row, for the one test that checks a prefix of a later read still hashes to the earlier digest.
SECOND_CLAIM = {"tx_hash": "0xbb", "endpoint": "/api/stats", "amount_usdc": 0.005,
                "consumed_at": "2026-12-02T00:00:00Z", "delivered_at": "2026-12-02T00:00:01Z",
                "network": "eip155:8453"}


def _document():
    return se.build_document(CLAIMS, "2026-12-30T00:00:00Z", generated_by="test")


def test_the_document_names_the_receivers_it_covers():
    import config

    coverage = _document()["coverage"]
    joined = " ".join(coverage["receivers"])
    # Read from config rather than typed: the first version of the export's coverage block carried the
    # receiver with one capital letter in the wrong place, which the checksum guard refused. An address
    # is the one string in this document a wallet validates before signing.
    assert config.get_base_fee_receiver() in joined, "the current receiver is not named"
    assert "0xd4cdA900839c0feD4374EE37EA0dbe8E4C6fd08f" in joined, "the retired receiver is not named"
    assert "retired" in joined, "the retired receiver is not labelled as retired"


def test_the_document_says_what_it_leaves_out():
    coverage = _document()["coverage"]
    assert coverage["chain_read"]["blocks"].endswith("71973214")
    assert coverage["chain_read"]["in_chain_not_in_ledger"] == 20
    later = coverage["arrived_after_that_read"]
    assert later["count"] == 4 and len(later["transfers"]) == 4
    assert coverage["not_included_total"]["count"] == 24
    for entry in later["transfers"]:
        assert entry["tx_hash"].startswith("0x") and len(entry["tx_hash"]) == 66
        assert entry["block"] > 71973214, "a transfer from inside the chain read is listed as after it"


def test_the_omitted_payer_is_still_absent():
    """The rows publish no counterparty address, and neither does the coverage block."""
    text = str(_document()["coverage"])
    assert "0xf7e185e31a432909cfa73fc2985cbef112e71955" not in text, (
        "a payer address reached the document, against the rule the rows keep")


def test_the_coverage_block_does_not_move_the_rows_digest():
    """THE PROPERTY THAT KEEPS THE EXPORT CHECKABLE: the digest covers `rows`, and only `rows`."""
    import hashlib
    document = _document()
    assert hashlib.sha256(se.canonical_bytes(document["rows"])).hexdigest() \
        == document["digest"]["rows_sha256"]
    assert document["digest"]["covers"] == "rows"


def test_the_limits_are_stated_in_the_document_not_beside_it():
    limits = _document()["coverage"]["limits"]
    assert "subset" in limits
    assert "counted in no revenue figure" in limits


# ---------------------------------------------------------------------------------------------------
# ADDED 30.12.2026, from the reviewer's second reading of the coverage block. He did the arithmetic a
# reader does first and got a different number, and both numbers were right.
# ---------------------------------------------------------------------------------------------------


def test_the_coverage_arithmetic_can_be_done_from_the_block_alone():
    """223 transfers, 204 rows, and 20 unrowed — the subtraction that gives 19 needs the third number.

    `0xelligator`, 30.12.2026: *"223 transfers minus 204 rows is 19, and the block says 20. Both counts are
    right."* The ledger's first row settled below the chain read's first block, so it is in no subtraction
    against that read. The block now carries it rather than leaving the reader to find
    `counts.ledger_not_chain: 1` in another file.
    """
    chain_read = _document()["coverage"]["chain_read"]
    assert (chain_read["ledger_rows_before_the_read_started"]
            + chain_read["ledger_rows_inside_the_read"]) == chain_read["ledger_rows_then"], (
        "the rows before the read and inside it must be the rows the read had")
    assert (chain_read["chain_transfers_found"] - chain_read["ledger_rows_inside_the_read"]) \
        == chain_read["in_chain_not_in_ledger"], (
        "the unrowed count must follow from the two numbers printed beside it")


def test_the_row_outside_the_read_is_named_with_a_block_below_the_range():
    chain_read = _document()["coverage"]["chain_read"]
    outside = chain_read["row_outside_the_read"]
    first_block = int(chain_read["blocks"].split("..")[0])
    assert outside["block"] < first_block, (
        "the row named as outside the read must actually be below its first block")
    assert outside["tx_hash"].startswith("0x") and len(outside["tx_hash"]) == 66


def test_the_digest_says_which_read_it_belongs_to():
    """The count is what makes an older digest checkable against a later document."""
    document = _document()
    assert document["digest"]["rows_count"] == document["count"] == len(document["rows"])


def test_a_later_read_can_reproduce_an_earlier_digest_from_the_count_alone():
    """THE PROPERTY THE COUNT BUYS: rows are appended in a total order, so a prefix still hashes.

    This is the claim `checking_an_older_pin` makes in the document, and it is checked here rather than
    asserted, because a claim about what a stranger can reproduce is exactly the kind that is worth a test.
    """
    first = se.build_document(CLAIMS, "2026-12-30T00:00:00Z", generated_by="test")
    later = se.build_document(CLAIMS + [SECOND_CLAIM], "2026-12-30T01:00:00Z", generated_by="test")
    assert later["count"] == first["count"] + 1
    prefix = later["rows"][:first["digest"]["rows_count"]]
    assert se.rows_sha256(prefix) == first["digest"]["rows_sha256"], (
        "the first `rows_count` rows of a later read no longer reproduce the earlier digest")


def test_a_missing_row_does_not_claim_the_call_was_never_served():
    """The sentence this replaces said the omissions were unserved *by construction*.

    Our own completeness file refuses to say why, and one of the causes it names is a write that failed
    silently — in which case the call WAS served and only the row is missing. A document that settles that
    by implication puts a figure in front of a reader that our own evidence does not support.
    """
    coverage = _document()["coverage"]
    text = coverage["why_a_row_can_be_missing"]
    assert "does not record as consumed" in text
    assert "NOT established" in text
    assert "write that failed silently" in text
