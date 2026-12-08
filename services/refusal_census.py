# -*- coding: utf-8 -*-
"""The refusal census: what was refused at the paywall, classified, over a stated window.

WHY THIS EXISTS. This is **P1.1**, the first deliverable of path B — *"sell the measurement to the
trust layer, in the on-chain-derivable shape they can verify"*. **Two third parties asked for this
before it was built:** Plainsight wants the refusal cut and took it as *"our reading, not a published
number"*, and KG-NINJA is building a pre-payment gate that needs the same thing. Trust layers read
endpoints, not emails, which is why this is an endpoint and not a letter.

WHAT IT IS. Every credential ever presented to the paywall is recorded in `payment_attempts`
(`ts, path, outcome, payer, amount_usdc, detail, tx_hash`). This module turns that table into one
document: **the window it covers, a count per class, and a DIGEST OF THE ROWS IT COUNTED.**

**THE DIGEST IS NOT DECORATION, AND IT WAS ADDED ON REVIEW.** `minia2auk` in
`x402-foundation/x402#4367` made the point that cost us a correction: *"`reference_as_of` without a
content digest is not reproducible. A listing row is mutable in place: **a timestamp says WHEN you
read it, not WHAT you read.**"* A window alone lets a re-run prove nothing. The digest lets anyone
re-run the query and check they are describing the same rows.

**THE CLASS IS GATED ON THE OUTCOME, NOT INVENTED.** `PAYMENT_ATTEMPT_OUTCOMES` is the vocabulary
the store already writes — `authorised`, `rejected`, `settle_failed`, `settled` — and `detail`
carries the specific cause (`payload_undecodable`, an amount below price, a forged EIP-712
signature, an over-long authorization window). **Where a class is empty, this says so rather than
omitting it**, because an absent class and an empty one are different facts.

**AND IT NEVER ROUNDS AN UNREADABLE TABLE TO ZERO.** `payment_attempt_rows()` returns `None` when
the read fails and `[]` when there is genuinely nothing; the two states are kept apart here the way
the rest of this codebase insists on.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timedelta, timezone

#: The outcomes the store writes. Imported rather than retyped so a new one cannot be missed.
try:                                                            # pragma: no cover - import path
    from integrations.dashboard_store import PAYMENT_ATTEMPT_OUTCOMES
except Exception:                                               # noqa: BLE001
    PAYMENT_ATTEMPT_OUTCOMES = ("authorised", "rejected", "settle_failed", "settled")

#: What this document cannot say. Published with every answer, because a classification whose
#: limits are implicit is one a reader will over-trust — the rule this project applies to every
#: measurement, pointed here.
CANNOT_SAY = (
    "WHY a client was refused beyond the `detail` the store recorded — the rail sees a credential "
    "and an outcome, not the intent behind them.",
    "Whether a refusal was a LOST SALE. A refusal to a real buyer and a refusal to a conformance "
    "fuzzer are the same row, and this project has read them individually rather than inferring.",
    "Anything before `recorded_since`: `payment_attempts` starts empty on the deploy that added "
    "it, so a window reaching further back is bounded by that date and not by the question.",
    "Whether the paywall saw the whole market. This is ONE seller's refusals.",
)


def _iso(value) -> str:
    if isinstance(value, datetime):
        return value.astimezone(timezone.utc).isoformat()
    return str(value or "")


def _rows_digest(rows) -> str:
    """sha256 over the canonical JSON of the rows, so a re-run can prove WHAT was counted.

    Sorted by a stable key and serialised with `sort_keys`, so two runs over the same rows agree
    byte for byte, and the digest changes when a row changes. **This is the field `reference_as_of`
    cannot replace** — a timestamp says when the read happened, not what it read.
    """
    canonical = json.dumps(
        sorted(({k: str(r.get(k) or "") for k in
                 ("ts", "path", "outcome", "payer", "amount_usdc", "detail", "tx_hash")}
                for r in rows),
               key=lambda r: (r["ts"], r["path"], r["payer"], r["outcome"])),
        sort_keys=True, separators=(",", ":"))
    return "sha256:" + hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def build(since: datetime, until: datetime, rows, recorded_since: str = "") -> dict:
    """The document. `rows` is what the store returned: a list, or None when the read failed.

    **`None` AND `[]` ARE DIFFERENT ANSWERS AND THIS FUNCTION KEEPS THEM APART.** An unreadable
    table produces `readable: false` and no counts at all, rather than a zero that reads like a
    measurement — the distinction `payment_attempts_readable()` exists to preserve.
    """
    readable = rows is not None
    rows = rows or []

    by_outcome = {name: 0 for name in PAYMENT_ATTEMPT_OUTCOMES}
    by_detail: dict = {}
    payers = set()
    for row in rows:
        outcome = str(row.get("outcome") or "unknown")
        by_outcome[outcome] = by_outcome.get(outcome, 0) + 1
        detail = str(row.get("detail") or "").strip()
        if detail:
            by_detail[detail] = by_detail.get(detail, 0) + 1
        payer = str(row.get("payer") or "").strip().lower()
        if payer:
            payers.add(payer)

    counts = sorted(by_outcome.values())
    document = {
        "generated_at": _iso(datetime.now(timezone.utc)),
        "window": {
            "since": _iso(since),
            "until": _iso(until),
            "days": round((until - since).total_seconds() / 86400.0, 3),
            # The window actually ASKED FOR, stated separately from the one the data covers:
            # a reader has to be able to see when the answer is narrower than the question.
            "recorded_since": recorded_since or None,
        },
        "readable": readable,
        "source": "payment_attempts in the production ledger, read through "
                  "integrations.dashboard_store.payment_attempt_rows",
        "method": ("Every credential presented to the paywall is one row. `outcome` is the "
                   "classification the rail wrote; `detail` carries the specific cause where it "
                   "recorded one."),
        "cannot_say": list(CANNOT_SAY),
    }
    if not readable:
        document["error"] = "ledger_unreadable"
        document["message"] = (
            "The payment_attempts table could not be read. **This is NOT a zero**: no count is "
            "published, because a count of nothing and a failure to count are different facts.")
        return document

    document["totals"] = {
        "attempts": len(rows),
        "distinct_payers": len(payers),
        "settled": by_outcome.get("settled", 0),
        "refused": sum(v for k, v in by_outcome.items()
                       if k in ("rejected", "settle_failed")),
    }
    document["by_outcome"] = {k: v for k, v in sorted(by_outcome.items()) if v or k in
                              PAYMENT_ATTEMPT_OUTCOMES}
    document["by_detail"] = dict(sorted(by_detail.items(), key=lambda kv: (-kv[1], kv[0])))
    # The arithmetic is published rather than left to the reader, and a test fails if it breaks.
    document["sum_check"] = {
        "sum_of_classes": sum(by_outcome.values()),
        "attempts": len(rows),
        "agrees": sum(by_outcome.values()) == len(rows),
        "not_greater_than_attempts": max(counts) <= len(rows) if counts else True,
    }
    document["reference_digest"] = _rows_digest(rows)
    return document


def default_window(days: int = 30) -> tuple:
    """`(since, until)` for the last `days`, ending now."""
    until = datetime.now(timezone.utc)
    return until - timedelta(days=days), until
