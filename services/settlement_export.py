"""The pinned settle/deliver export, and the digest that makes it checkable.

WHY THIS EXISTS. In `x402-foundation/x402#4127` we published seller-side
measurements and were answered with the one thing the post was missing:
**a dataset has to be PINNED, not linked** — canonicalise the rows, publish the
sha256 of the canonical file, and a third party can recompute it independently
and cite the result. A link is a promise; a hash is a check.

WHAT WE COULD AND COULD NOT DO ABOUT THAT. `settled` lives on chain, but
`delivered` is stamped by the running service's `after_request` hook, so the
join between the two exists only inside the production database — which has no
external connection exposed and no route. Posting a hand-assembled export from
this machine would have been a file whose provenance is "trust the script",
which defeats the point of pinning it. So the pin is produced **by the process
that holds the ledger**, as a free endpoint, and a reader recomputes the hash
from the response alone.

THE DIGEST CARRIES ITS OWN SCOPE, and that is the lesson from §157, applied.
`corpus.json (sha256:4ea44dc0…)` in the AER-1 record read as the hash of that
file and was not — it was the digest of a larger evaluated set — so a reader
who verified it correctly got a mismatch and could not tell a broken corpus
from a shorthand citation. Here the document says, in the document, exactly
which bytes `rows_sha256` covers: the RFC 8785 canonical form of the `rows`
array, and nothing else. A reader canonicalises what they received, hashes it,
and either matches or has a finding.

WHERE THIS IS DELIBERATELY SILENT. The row shape carries no payer address. The
tx hash already identifies the transfer; publishing counterparties by address
would be a larger disclosure than the claim needs.
"""

from __future__ import annotations

import hashlib
from typing import Any, Dict, Iterable, List, Optional

import config

#: The digest scope, stated in the document itself rather than in prose beside
#: it — the §157 failure was precisely a scope that lived only in a reader's
#: assumption.
DIGEST_ALGORITHM = "sha256"
DIGEST_CANONICAL_FORM = "RFC 8785 (JCS): sorted keys, no insignificant whitespace, UTF-8 unescaped"
DIGEST_COVERS = "rows"

#: The row keys, in the order they are documented. The digest is taken over the
#: canonical form (sorted), so this order is for the reader, not the hash.
#: `network` was added 29.12.2026 — see `build_row` for why a hash needs a chain.
ROW_FIELDS = ("tx_hash", "network", "settled_at", "amount_atomic", "route",
              "settled", "delivered")

#: USDC on Base has six decimals, so an amount in atomic units is the decimal
#: times a million. Stated rather than assumed, because the field name says
#: "atomic" and a reader has to know which asset.
ATOMIC_DECIMALS = 6


def canonical_bytes(value: Any) -> bytes:
    """RFC 8785 (JCS) canonical JSON for the shapes this export can contain.

    For a payload built only from strings, integers, booleans, null, arrays and
    objects with string keys, canonical JSON is exactly `sort_keys=True` with
    compact separators and UTF-8 output — no float formatting rules are needed,
    and therefore none are guessed at. Anything else raises rather than being
    serialised approximately.
    """
    _reject_non_canonical(value)
    import json
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def _reject_non_canonical(value: Any, path: str = "$") -> None:
    """Refuse floats outright.

    JCS has a rule for floats and it is a hard one (shortest round-trip
    representation). Rather than implement it and hope, the export converts every
    amount to an integer in atomic units before it ever gets here — and a float
    that slips through is a bug that should be loud.
    """
    if isinstance(value, float):
        raise TypeError(
            f"{path} is a float; JCS float encoding is not implemented here, so "
            f"this is refused rather than serialised approximately")
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise TypeError(f"{path} has a non-string key {key!r}")
            _reject_non_canonical(item, f"{path}.{key}")
    elif isinstance(value, (list, tuple)):
        for index, item in enumerate(value):
            _reject_non_canonical(item, f"{path}[{index}]")


def rows_sha256(rows: Iterable[Dict[str, Any]]) -> str:
    """sha256 over the canonical bytes of the rows array — nothing else."""
    return hashlib.sha256(canonical_bytes(list(rows))).hexdigest()


#: WHAT THIS EXPORT DOES NOT INCLUDE, and why it is now written down (30.12.2026).
#:
#: `0xelligator`, who maintains WITNESS, verified the pinned digest independently — it reproduces — and then
#: read the export from the OTHER end: from the block of our first row to now, our two receivers took **248**
#: USDC transfers while the document carries **224**. **Twenty of the difference are the gaps already listed
#: in `docs/LEDGER_COMPLETENESS.json`, whose chain read stopped at block 71973214; four arrived after that
#: block and are in no row and in no gap list.** All four were verified here on chain: single USDC transfers to
#: the CURRENT receiver, 0.01 USDC each, all from one payer, in blocks 73257662 to 73259248 — and that payer
#: is the largest external payer this service has.
#:
#: **The digest protects the rows that are there and says nothing about the ones that are not** — *which is
#: the defect his reading found: a pinned document that does not name its population cannot be checked in both
#: directions.* The receivers, the dated chain read and the omissions are therefore in the document itself.
#: The payer's ADDRESS is still absent, by the same rule the rows keep: the transaction hash already
#: identifies the transfer, and publishing counterparties by address is a larger disclosure than the claim
#: needs.
COVERAGE = {
    # READ FROM CONFIG, NEVER TYPED — and the first draft of this block is why the rule exists: it
    # carried the current receiver with one capital letter in the wrong place
    # (`…AeD2BaE94…` where the canonical spelling is `…AeD2baE94…`), which
    # `test_no_tracked_file_carries_the_receiver_with_a_wrong_checksum` refused. **An address is the one
    # string in this document a wallet validates before it signs, and EIP-55 exists precisely so that a
    # single flipped letter is detectable — publishing a mis-cased one invites a strict client to refuse
    # to pay.**
    "receivers": [
        "%s (current)" % config.get_base_fee_receiver(),
        "0xd4cdA900839c0feD4374EE37EA0dbe8E4C6fd08f (retired 10.11.2026; a payment to it is a payment to us)",
    ],
    "chain_read": {
        "file": "docs/LEDGER_COMPLETENESS.json",
        "measured": "2026-12-18",
        "blocks": "51595461..71973214",
        "chain_transfers_found": 223,
        "ledger_rows_then": 204,
        # THE THIRD QUANTITY, ADDED 30.12.2026 BECAUSE ITS ABSENCE MADE TWO TRUE NUMBERS LOOK WRONG.
        # `0xelligator` did the subtraction a reader does first: 223 transfers minus 204 rows is 19, and
        # this block says 20. **Both are right and the block was the half that was incomplete:** the
        # ledger's first row settled in block 51395216, below the read's first block 51595461, so it is
        # outside the read and cannot appear in a subtraction against it. 223 - 203 = 20, and the row that
        # makes the other arithmetic look wrong is now named instead of being left in a file the reader
        # would have to open.
        "ledger_rows_before_the_read_started": 1,
        "ledger_rows_inside_the_read": 203,
        "in_chain_not_in_ledger": 20,
        "in_chain_not_in_ledger_atomic": 128000,
        "row_outside_the_read": {
            "tx_hash": "0x08bc09390d0a9c5563338a6a5eefdd9d44677ea3237f387da34c686a450eeb0f",
            "block": 51395216,
            "why": (
                "The first row of the ledger, and it settled before the chain read begins, so it is in "
                "no subtraction against that read. `docs/LEDGER_COMPLETENESS.json` records it as "
                "`counts.ledger_not_chain: 1`; this block now says it too, because a reader checking "
                "223 - 204 = 19 against a stated 20 needs the third number rather than an argument."
            ),
        },
    },
    "arrived_after_that_read": {
        "count": 4,
        # ATOMIC UNITS, like every other amount in this document. The first draft of this block carried
        # `0.04` and the export's own canonical-JSON guard refused it — `_reject_non_canonical` raises on
        # any float rather than serialising it approximately — *which is the schema rule catching the new
        # block before a reader could.*
        "amount_atomic": 40000,
        "verified_on_chain": "2026-12-30",
        "why_they_are_here": (
            "Found by an outside reviewer reading this export from the other end, then verified on chain "
            "here. They are in no row of this document and in no gap of the completeness file, because "
            "that file's chain read stops at a lower block. Naming them is the difference between a "
            "document that says what it contains and one that reads as complete."
        ),
        "transfers": [
            {"tx_hash": "0x610079f50c7b371c2faac98ffc0e1b3304c6707aa391f4cb976370a5ac314b95",
             "block": 73257662, "amount_atomic": 10000, "to": "current"},
            {"tx_hash": "0x80d4540f28ca1561719523f3d35aed3227d3728cba8db30ca96407d9bec4be50",
             "block": 73258220, "amount_atomic": 10000, "to": "current"},
            {"tx_hash": "0xacfc83c8a1f48130e90f446b3c71f8350bc784b2d1a293525a4de19058b4de0b",
             "block": 73258630, "amount_atomic": 10000, "to": "current"},
            {"tx_hash": "0xedbb3c603d14fe21b01e1b8a7bcadcf85a9adeffb77e18120f0e9d81305a1d93",
             "block": 73259248, "amount_atomic": 10000, "to": "current"},
        ],
    },
    "not_included_total": {"count": 24, "amount_atomic": 168000},
    # WHAT THE ABSENCE OF A ROW DOES AND DOES NOT ESTABLISH — *the sentence this replaces said the
    # omissions were unserved "by construction", and the reviewer who reads this export most closely
    # pointed out that our own completeness file refuses to say why.* **A row is written when the service
    # consumes a payment, so "no served call recorded" does follow in one direction; the other direction,
    # "therefore no call was served", does not, and it is the one a revenue figure would want.** The
    # candidates are listed in `docs/LEDGER_COMPLETENESS.json` and one of them — a write that failed
    # silently — means the call was served and only its row is missing. The payer is the only party who
    # could settle it, and this document must not settle it by implication.
    "why_a_row_can_be_missing": (
        "A row is written when the service CONSUMES a payment, so a transfer with no row is one this "
        "ledger does not record as consumed. That is all it establishes. Whether the call was served is "
        "NOT established by the missing row: `docs/LEDGER_COMPLETENESS.json` says the cause is unknown, "
        "and among the candidates it names is a write that failed silently -- in which case the call was "
        "served and only its row is missing. Only the payer of such a transfer could say whether the "
        "answer arrived, and no revenue figure here counts the money either way."
    ),
    "limits": (
        "This export is a subset of the transfers to the receivers above: one row per payment the SERVICE "
        "consumed, not one row per transfer that arrived. A transfer with no row is money that reached us "
        "without a served call recorded beside it, and it is counted in no revenue figure we publish -- the "
        "twenty and the four above are the ones currently known. The digest covers `rows` and nothing else, "
        "so it can never say whether the population is complete; this block is what says what the population "
        "is, and it is the part of the document a reader should check first."
    ),
}


def build_row(claim: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """One `payment_guards` claim → one published row.

    A claim with no `tx_hash` is dropped rather than published with a null
    identifier, because a row nobody can check is not evidence. Everything else
    is carried through as it stands, including the separate `settled` and
    `delivered` booleans: they are the entire point of the export, and collapsing
    them into one field would destroy the finding.

    `network` JOINED THE ROW ON 29.12.2026, the day a second settlement network
    went live, and it is there for the reader rather than for us: **the pin invites
    a stranger to check our rows against a chain, and a transaction hash does not
    name one.** *An Arc hash looked up on Base returns nothing, and "returns
    nothing" is what a fabricated row also looks like — so the chain is part of the
    claim now.* **Rows written before that date carry `None`**, which the document
    explains once with its date instead of leaving a reader to guess.
    """
    tx = (claim.get("tx_hash") or "").strip()
    if not tx:
        return None
    settled_at = claim.get("consumed_at")
    delivered_at = claim.get("delivered_at")
    amount = claim.get("amount_usdc")
    network = (claim.get("network") or "").strip() or None
    try:
        amount_atomic = int(round(float(amount) * (10 ** ATOMIC_DECIMALS))) \
            if amount is not None else None
    except (TypeError, ValueError):
        amount_atomic = None
    return {
        "tx_hash": tx,
        "network": network,
        "settled_at": settled_at,
        "amount_atomic": amount_atomic,
        "route": claim.get("endpoint"),
        # The row exists BECAUSE a payment was consumed; a ledger that reads
        # back cannot contain an unconsumed claim.
        "settled": True,
        "delivered": bool(delivered_at),
    }


def build_document(claims: Iterable[Dict[str, Any]], as_of: str,
                   generated_by: str = "") -> Dict[str, Any]:
    """The full pinned document: the rows, the digest, and the digest's scope."""
    rows: List[Dict[str, Any]] = []
    for claim in claims:
        row = build_row(claim)
        if row is not None:
            rows.append(row)
    delivered = sum(1 for row in rows if row["delivered"])
    networks = sorted({row["network"] for row in rows if row["network"]})
    unlabelled = sum(1 for row in rows if not row["network"])
    return {
        "as_of": as_of,
        # THE ASSET LINE USED TO SAY "on Base", AND THAT WAS TRUE UNTIL THIS
        # SERVICE ACCEPTED A SECOND NETWORK. *A document that names one chain
        # while its rows come from two is the defect this project keeps finding in
        # other people's data: a true sentence that has stopped being the whole
        # truth.* The unit is still the same USDC, so the unit is stated and the
        # chain moved to the row, where it belongs.
        "asset": "USDC (6 decimals); the settlement network is named per row",
        "amount_unit": f"atomic units, {ATOMIC_DECIMALS} decimals",
        # WHAT THIS DOCUMENT IS A SUBSET OF, stated before the counts rather than after them.
        "coverage": COVERAGE,
        "networks": networks,
        "rows_without_a_network": unlabelled,
        "network_note": (
            "`network` was added to this export on 29.12.2026, the day a second "
            "settlement network went live. Rows written before that date carry "
            "null and every one of them settled on Base (eip155:8453) -- that is "
            "a fact about this project's history with its date on it, not an "
            "inference for the reader to make. A row's `tx_hash` is checkable only "
            "together with its `network`: the same hash looked up on another chain "
            "returns nothing, which is also what a fabricated row looks like."),
        "count": len(rows),
        "settled_count": len(rows),
        "delivered_count": delivered,
        # The gap between those two numbers is the finding this export exists
        # to publish, so it travels with them rather than being left to be
        # subtracted by hand.
        "settled_not_delivered_count": len(rows) - delivered,
        "digest": {
            "algorithm": DIGEST_ALGORITHM,
            "canonical_form": DIGEST_CANONICAL_FORM,
            "covers": DIGEST_COVERS,
            # THE COUNT TRAVELS WITH THE DIGEST, added 30.12.2026. *The reviewer pointed out what this
            # export had been asking a reader to do without saying so: the digest covers the rows in THIS
            # response, so it changes the moment a sale is written, and a third party holding yesterday's
            # digest has no way to say which read it belongs to.* **Two facts make the count sufficient.**
            # The rows are ordered by `consumed_at`, then `tx_hash` — a total order, so a later read
            # appends and never reorders — and that means hashing the first `rows_count` rows of a later
            # document reproduces the older digest exactly. Verified on 30.12.2026 against the live export:
            # the first 224 rows of the 225-row document hash to `9e7f1af5…`, the value published at 18:06
            # when the count was 224, and the row that moved it to `1b8846f1…` was this project's own
            # $0.05 sample purchase at 18:15:23Z.
            "rows_count": len(rows),
            "rows_sha256": rows_sha256(rows),
            "how_to_check": (
                "Canonicalise the `rows` array exactly as received (RFC 8785: "
                "sorted keys, no insignificant whitespace, UTF-8 unescaped), "
                "hash with sha256, and compare to `rows_sha256`. The digest "
                "covers `rows` and nothing else in this document."),
            "checking_an_older_pin": (
                "This digest belongs to the read above, so it moves whenever a row is added. Quote "
                "`rows_count` beside it: a reader holding an older digest can canonicalise the first "
                "`rows_count` rows of a later document and reproduce it, because rows are ordered by "
                "settlement time and only appended. Without the count the older digest is checkable "
                "against nothing."
            ),
        },
        "row_fields": list(ROW_FIELDS),
        "payer_addresses": (
            "deliberately absent: the tx hash identifies the transfer, and "
            "publishing counterparties by address is a larger disclosure than "
            "this claim needs"),
        "generated_by": generated_by,
        "rows": rows,
    }


def document_sha256(document: Dict[str, Any]) -> str:
    """sha256 over the canonical bytes of the WHOLE document.

    Offered beside `rows_sha256` because the two answer different questions: the
    protocol agreed in the thread is about the rows, and this one lets a reader
    pin the response they were served, including its `as_of`.
    """
    return hashlib.sha256(canonical_bytes(document)).hexdigest()
