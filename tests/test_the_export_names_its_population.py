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
