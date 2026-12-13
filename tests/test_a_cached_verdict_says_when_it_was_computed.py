"""The cached verdict must carry the date it was computed — the cheap tier's prerequisite.

The design is measured (§51, §52): one `verify-seller` call makes **63 RPC requests**, so a check that runs
before every payment cannot scan. It has to be a lookup of a verdict already computed, **and the first thing
that lookup needs is for the verdict to say when it was computed** — *a cached answer that cannot state its
age is worse than no answer, because it looks like a fresh one.*

These tests pin the contract before the route that serves it exists.
"""

from services.seller_audit import cached_audit, store_audit

RECEIVER = "0x1111111111111111111111111111111111111111"


def test_a_stored_verdict_says_when_it_was_computed():
    store_audit(RECEIVER, 7, {"read": "clean", "distinct_payers": 2})
    payload = cached_audit(RECEIVER, 7)
    assert payload, "the audit was not cached"
    assert payload.get("computed_at"), (
        "a cached verdict without a date is a number that looks fresh forever")
    # and it is a parseable instant, not a label
    from datetime import datetime

    stamp = payload["computed_at"].replace("Z", "+00:00")
    parsed = datetime.fromisoformat(stamp)
    assert parsed.year >= 2026, payload["computed_at"]


def test_the_stamp_does_not_overwrite_a_computed_one():
    """A re-stored payload keeps its original instant: the age is of the READ, not of the write."""
    store_audit(RECEIVER, 7, {"read": "clean", "computed_at": "2026-12-01T00:00:00+00:00"})
    payload = cached_audit(RECEIVER, 7)
    assert payload["computed_at"] == "2026-12-01T00:00:00+00:00"


def test_the_caller_cannot_mutate_what_the_next_caller_reads():
    """The copy is what makes a cached verdict safe to serve to more than one buyer."""
    store_audit(RECEIVER, 7, {"read": "clean"})
    first = cached_audit(RECEIVER, 7)
    first["read"] = "tampered"
    second = cached_audit(RECEIVER, 7)
    assert second["read"] == "clean", "a caller mutated the cached verdict"
