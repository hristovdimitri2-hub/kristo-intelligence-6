"""The refusal for a replayed payment must NAME the replay, not say the cause is unknown.

WHAT THIS IS ABOUT, and it is a measurement of our own service rather than a hypothesis. A public
study of 200 x402 APIs (29–30.12.2026) repeated each paid request with the **identical signed payment**
to simulate a lost reply: 160 of 189 endpoints answered `402 payment required` again, which invites an
agent to pay twice, and only 7 answered `409 already handled`.

**`scripts/replay_probe.py` measured our own answer the same day: 401, with a body whose `reason` field
named the consumed settlement hash exactly** — `replay_detected: settlement 0x4940…aa9f was already
consumed` — *while the sentence above it said "We could not identify the cause from the reason we were
given, so check all of these…".* **The right answer was in a field and the wrong one was in the
sentence**, which is the defect class this project keeps finding in other people's data.

These tests pin the fix: the replay reason leads with what happened, says no money moved twice, points
at the hash in the reason, names the recovery condition, and never claims the cause is unknown.
"""
from __future__ import annotations

import os
import pathlib
import sys

os.environ.setdefault("KRISTO_DISABLE_BACKGROUND_THREADS", "true")

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import main  # noqa: E402

REPLAY_REASON = ("replay_detected: settlement "
                 "0x4940592f28af006c6e0ef296460a76723cbd06989ef637e4906f8f8f7bb4aa9f "
                 "was already consumed")


def test_the_replay_refusal_names_the_replay():
    message = main._payment_rejection_message(REPLAY_REASON)
    assert "already been used" in message
    assert "could not identify the cause" not in message, (
        "the reason field named the exact settlement while the sentence said the cause was "
        "unknown — that is the defect this test exists for")


def test_the_replay_refusal_says_no_second_charge_happened():
    message = main._payment_rejection_message(REPLAY_REASON)
    assert "NOT charged again" in message or "not charged again" in message.lower()


def test_the_replay_refusal_points_at_the_hash_and_the_export():
    message = main._payment_rejection_message(REPLAY_REASON)
    assert "'reason' field" in message
    assert "/api/v1/settlements/export" in message


def test_the_replay_refusal_names_the_recovery_condition():
    """A refusal that does not say when a retry IS admitted sends the buyer away."""
    message = main._payment_rejection_message(REPLAY_REASON)
    assert "never delivered" in message
    assert "admitted" in message


def test_the_still_unmatched_reason_falls_back_honestly():
    """The fallback must stay, for a spelling we do not control — but say what it is."""
    message = main._payment_rejection_message("some_unseen_reason_from_a_facilitator")
    assert "could not identify the cause" in message
    assert "some_unseen_reason_from_a_facilitator" in message


def test_the_older_causes_still_lead_with_their_own_text():
    """Adding a cause must not shadow the ones already matched."""
    assert "does not hold enough USDC" in main._payment_rejection_message("insufficient_balance")
    assert "window had already closed" in main._payment_rejection_message("authorization_expired")
    assert "did not recover" in main._payment_rejection_message("signature_mismatch")
