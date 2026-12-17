"""The refusal leads with the TRUE cause, and this fails if that order is lost.

WHY THIS EXISTS. Measured 17.12.2026 by paying as a buyer with a short wallet: the
401's `message` named four causes in a fixed order and the true one was LAST.

    "See 'reason' for the exact cause: invalid signature, wrong amount/receiver,
     expired authorization window, or insufficient buyer USDC balance."

The buyer's wallet held $0.001515 against a $0.005 call, so the answer was the fourth
item. `reason` carried `payai:invalid_exact_evm_insufficient_balance` -- correct, and
not the field a human reads. An agent that reads the message retries the signature,
then the amount, then the window: three wrong attempts before the right one.

So the assertion is not "the message mentions balance" -- the old one did. It is
**which cause comes FIRST**, because first is the one that gets acted on.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main  # noqa: E402


def test_balance_leads_when_balance_is_the_cause():
    msg = main._payment_rejection_message(
        "settlement_failed: payai:invalid_exact_evm_insufficient_balance")
    lowered = msg.lower()
    first_balance = lowered.find("enough usdc")
    assert first_balance >= 0, (
        "the insufficient-balance case does not name the balance at all: %r" % msg)
    # No competing cause may be named BEFORE it.
    for competitor in ("signature", "amount", "expired", "window"):
        at = lowered.find(competitor)
        assert at < 0 or at > first_balance, (
            "the message names %r before the true cause; the buyer acts on the "
            "first cause it reads.\nmessage: %r" % (competitor, msg))
    assert "insufficient_balance" in msg, (
        "the exact reason string is not carried, so the buyer cannot check it "
        "against the facilitator's own vocabulary: %r" % msg)


def test_each_named_cause_leads_for_its_own_reason():
    cases = {
        "expired": "authorization expired",
        "signature": "invalid signature recovered to 0x0",
        "nonce": "nonce already used",
        "amount": "amount mismatch against challenge",
        "receiver": "wrong receiver address",
    }
    for needle, reason in cases.items():
        msg = main._payment_rejection_message(reason).lower()
        at = msg.find(needle)
        assert at >= 0, ("the %r reason produced no message naming it: %r"
                         % (reason, msg))
        for other in ("insufficient", "expired", "signature", "nonce"):
            if other == needle:
                continue
            oat = msg.find(other)
            assert oat < 0 or oat > at, (
                "reason %r leads with %r instead of %r: %r"
                % (reason, other, needle, msg))


def test_an_unrecognised_reason_still_lists_the_causes_and_says_so():
    """The honest fallback: we do not know, so we say we do not know."""
    msg = main._payment_rejection_message("something_new_from_a_facilitator")
    assert "could not identify the cause" in msg, (
        "an unknown reason must say the cause is unidentified rather than pick "
        "one: %r" % msg)
    assert "something_new_from_a_facilitator" in msg, (
        "the unknown reason string is dropped, so nobody can add it to the table: "
        "%r" % msg)


def test_no_reason_at_all_does_not_crash_or_claim_a_cause():
    for empty in ("", None):
        msg = main._payment_rejection_message(empty)
        assert "could not identify the cause" in msg
