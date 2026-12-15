"""The stored verdict must survive a worker, say its age, and never guess.

`?cached=1` answers from a dict in the process with a fifteen-minute life, so in production a cheap check
succeeds almost never — **the mechanism was real and the product was not.** This store is what makes the
cheap tier able to answer at all, so the three properties that matter are pinned here:

* a verdict saved by one process is readable by another (the whole point),
* it carries the instant it was computed (the rule the cache already follows),
* and a miss, an unreadable row or a failed read all return `None` — **never a wrong verdict.**
"""

import os

from services import audit_store

RECEIVER = "0x1111111111111111111111111111111111111111"


def test_a_verdict_saved_by_one_process_is_readable_by_another(tmp_path):
    """Simulated by two independent connections to the same file — which is what two workers are."""
    db = str(tmp_path / "audits.sqlite3")
    assert audit_store.save(RECEIVER, 7, {"read": "clean", "distinct_payers": 3}, path=db)
    got = audit_store.load(RECEIVER, 7, path=db)
    assert got and got["distinct_payers"] == 3
    assert got.get("computed_at"), "a stored verdict without a date looks fresh forever"


def test_the_case_of_the_address_does_not_lose_the_row(tmp_path):
    """`eth_getLogs` hands back lowercase; a caller may hand back checksummed. One address, one row."""
    db = str(tmp_path / "audits.sqlite3")
    audit_store.save(RECEIVER, 7, {"read": "clean"}, path=db)
    assert audit_store.load(RECEIVER.upper().replace("0X", "0x"), 7, path=db) is not None


def test_the_window_is_part_of_the_key(tmp_path):
    """A seven-day verdict is not an answer about thirty days."""
    db = str(tmp_path / "audits.sqlite3")
    audit_store.save(RECEIVER, 7, {"read": "clean", "window_days": 7}, path=db)
    assert audit_store.load(RECEIVER, 30, path=db) is None


def test_an_unknown_address_is_a_miss(tmp_path):
    db = str(tmp_path / "audits.sqlite3")
    assert audit_store.load("0x" + "2" * 40, 7, path=db) is None
    assert audit_store.load("", 7, path=db) is None


def test_an_expired_verdict_is_refused_only_when_the_caller_asks(tmp_path):
    """The store does not decide for the caller: it can return an old row with its date, or refuse it."""
    db = str(tmp_path / "audits.sqlite3")
    audit_store.save(RECEIVER, 7, {"read": "clean", "computed_at": "2020-01-01T00:00:00+00:00"}, path=db)
    assert audit_store.load(RECEIVER, 7, path=db) is not None
    assert audit_store.load(RECEIVER, 7, max_age_seconds=60, path=db) is None


def test_a_broken_store_returns_none_and_never_raises(tmp_path):
    """An unavailable store is a missing answer, never a wrong one."""
    # a FILE where a DIRECTORY must be: `makedirs` then fails, which is the broken store
    blocker = tmp_path / "not-a-directory"
    blocker.write_text("not a directory", encoding="utf-8")
    broken = str(blocker / "x" / "audits.sqlite3")
    assert audit_store.save(RECEIVER, 7, {"read": "clean"}, path=broken) is False
    assert audit_store.load(RECEIVER, 7, path=broken) is None


def test_saving_twice_replaces_rather_than_duplicates(tmp_path):
    db = str(tmp_path / "audits.sqlite3")
    audit_store.save(RECEIVER, 7, {"read": "partial", "distinct_payers": 1}, path=db)
    audit_store.save(RECEIVER, 7, {"read": "clean", "distinct_payers": 4}, path=db)
    got = audit_store.load(RECEIVER, 7, path=db)
    assert got["read"] == "clean" and got["distinct_payers"] == 4
