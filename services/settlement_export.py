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

#: The digest scope, stated in the document itself rather than in prose beside
#: it — the §157 failure was precisely a scope that lived only in a reader's
#: assumption.
DIGEST_ALGORITHM = "sha256"
DIGEST_CANONICAL_FORM = "RFC 8785 (JCS): sorted keys, no insignificant whitespace, UTF-8 unescaped"
DIGEST_COVERS = "rows"

#: The row keys, in the order they are documented. The digest is taken over the
#: canonical form (sorted), so this order is for the reader, not the hash.
ROW_FIELDS = ("tx_hash", "settled_at", "amount_atomic", "route", "settled",
              "delivered")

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


def build_row(claim: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """One `payment_guards` claim → one published row.

    A claim with no `tx_hash` is dropped rather than published with a null
    identifier, because a row nobody can check is not evidence. Everything else
    is carried through as it stands, including the separate `settled` and
    `delivered` booleans: they are the entire point of the export, and collapsing
    them into one field would destroy the finding.
    """
    tx = (claim.get("tx_hash") or "").strip()
    if not tx:
        return None
    settled_at = claim.get("consumed_at")
    delivered_at = claim.get("delivered_at")
    amount = claim.get("amount_usdc")
    try:
        amount_atomic = int(round(float(amount) * (10 ** ATOMIC_DECIMALS))) \
            if amount is not None else None
    except (TypeError, ValueError):
        amount_atomic = None
    return {
        "tx_hash": tx,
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
    return {
        "as_of": as_of,
        "asset": "USDC on Base (eip155:8453)",
        "amount_unit": f"atomic units, {ATOMIC_DECIMALS} decimals",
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
            "rows_sha256": rows_sha256(rows),
            "how_to_check": (
                "Canonicalise the `rows` array exactly as received (RFC 8785: "
                "sorted keys, no insignificant whitespace, UTF-8 unescaped), "
                "hash with sha256, and compare to `rows_sha256`. The digest "
                "covers `rows` and nothing else in this document."),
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
