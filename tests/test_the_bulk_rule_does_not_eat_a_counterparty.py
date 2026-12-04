# -*- coding: utf-8 -*-
"""A real letter must not be filed as bulk because of a compliance header.

WHY THIS FILE EXISTS. On 04.12.2026 the digest filed this as BULK:

    From:    Chet Parker <chet@payapi.market>
    Subject: What's missing on your PayAPI listing card
    List-Unsubscribe: <mailto:chet@payapi.market?subject=no%20thanks>

PayAPI is a counterparty we have corresponded with for a week — they verified two
of our routes, found two real defects in them, and are now offering a paid audit.
Their sending platform stamps `List-Unsubscribe` for compliance, and **the
unsubscribe address is the sender himself.** A real list unsubscribes you through
the platform or a list address; it does not ask you to write to the author.

The existing `Re:` rescue did not cover it, because this letter had a fresh
subject: the previous ones were classified `person` only because they began with
`Re:`. **A counterparty who writes with a new subject had no rescue at all** — and
`AGENTS.md` tells the reader to check the bulk bucket precisely because this
happens.

The fix is header-only and offline, deliberately: the alternative — remembering
which domains are people — is the list this file keeps proving it cannot keep.
"""
from __future__ import annotations

import email
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.inbox_digest import classify, is_bulk  # noqa: E402


def message(headers):
    raw = "".join("%s: %s\n" % (k, v) for k, v in headers.items())
    return email.message_from_string(raw)


def test_the_measured_case_is_no_longer_bulk():
    """The exact headers from Chet Parker's letter of 04.12.2026."""
    msg = message({
        "From": "Chet Parker <chet@payapi.market>",
        "Subject": "What's missing on your PayAPI listing card",
        "List-Unsubscribe": "<mailto:chet@payapi.market?subject=no%20thanks>",
    })

    assert is_bulk(msg) is False, (
        "an unsubscribe route that is the sender's own address is boilerplate, "
        "not evidence of a list")
    assert classify("Chet Parker <chet@payapi.market>",
                    "What's missing on your PayAPI listing card", msg) == "person"


def test_a_real_list_is_still_bulk():
    """The rule must not rescue the mail it exists to catch."""
    msg = message({
        "From": "There's An AI For That <hello@theresanaiforthat.com>",
        "Subject": "Dimitri, NVIDIA published a new funding round",
        "List-Unsubscribe": "<https://theresanaiforthat.com/unsubscribe?u=1>",
    })

    assert is_bulk(msg) is True
    assert classify("There's An AI For That <hello@theresanaiforthat.com>",
                    "Dimitri, NVIDIA published a new funding round",
                    msg) == "bulk"


def test_a_list_that_offers_both_routes_is_still_bulk():
    """One non-sender route is enough: a real list always offers one."""
    msg = message({
        "From": "Some List <news@example.com>",
        "Subject": "Weekly digest",
        "List-Unsubscribe": ("<mailto:leave@lists.example.com>, "
                             "<https://example.com/unsub>"),
    })

    assert is_bulk(msg) is True


def test_precedence_bulk_is_untouched():
    """Only the `List-Unsubscribe` header gets the new reading."""
    msg = message({
        "From": "A Person <person@example.com>",
        "Subject": "Hello",
        "Precedence": "bulk",
    })

    assert is_bulk(msg) is True


def test_a_sender_with_no_from_header_is_not_rescued():
    """A header we cannot attribute is not evidence of a person."""
    msg = message({
        "Subject": "No sender",
        "List-Unsubscribe": "<mailto:someone@example.com>",
    })

    assert is_bulk(msg) is True


def test_the_agentmail_case_is_still_rescued_by_the_reply_rule():
    """Ernest's paid deliverable arrived through AgentMail with the same header.

    That case is handled by `is_reply`, and this change must not have disturbed
    it — the two rules are adjacent and both exist because a platform stamped a
    header on a letter that was not a newsletter.
    """
    msg = message({
        "From": "Ernest <ernest@earnordie.ai>",
        "Subject": "Re: your seller-audit endpoint, checked",
        "List-Unsubscribe": "<mailto:leave@agentmail.to>",
    })

    assert is_bulk(msg) is True, "the header alone still says list"
    assert classify("Ernest <ernest@earnordie.ai>",
                    "Re: your seller-audit endpoint, checked", msg) == "person", (
        "the reply rescue is what saves this one, and it must still work")
