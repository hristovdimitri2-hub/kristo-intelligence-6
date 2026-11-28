# -*- coding: utf-8 -*-
"""The inbox digest's one judgement call, pinned.

`scripts/inbox_digest.py` decides which mail a human has to read. Every other part
of it is mechanical — fetch, decode, print — but that decision is a heuristic, and a
heuristic that drifts silently buries the message it was written to surface. These
tests fix the four cases that matter: a bounce, a reply in a thread we are in, an
operational alert about our own service, and the shape a folded header arrives in.

The regression worth naming is the third one. The first version of the digest filed
`render.com` as noise, which put "deploy failed for kristo-intelligence-api" in the
bucket nobody reads. That is the failure mode this file exists to prevent.
"""
import email
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts import inbox_digest as digest  # noqa: E402


def message(**headers):
    raw = "".join("%s: %s\n" % (key.replace("_", "-"), value)
                  for key, value in headers.items())
    return email.message_from_string(raw + "\nbody\n")


def test_a_delivery_failure_is_a_bounce_whatever_the_sender_looks_like():
    classified = digest.classify(
        "Mail Delivery Subsystem <mailer-daemon@googlemail.com>",
        "Delivery Status Notification (Failure)")

    assert classified == "bounce"


def test_a_mailer_daemon_reply_is_a_bounce_by_address_too():
    classified = digest.classify(
        "postmaster@example.com", "Undelivered Mail Returned to Sender")

    assert classified == "bounce"


def test_reply_in_a_watched_thread_beats_the_bulk_headers_it_carries():
    """GitHub notification mail is bulk by every header it has, and the only mail
    here that is a person answering us."""
    mail = message(
        From="Brennan Zambo <notifications@github.com>",
        Subject="Re: [x402-foundation/x402] Buyer-side measurements (#4367)",
        List_Unsubscribe="<mailto:unsub@github.com>")

    assert digest.classify(mail["From"], mail["Subject"], mail) == "person"


def test_bulk_is_detected_from_headers_not_from_a_sender_list():
    """The domain list cannot name a sender nobody has seen yet; the header can."""
    mail = message(
        From="Someone Unseen <hello@a-domain-with-no-entry.example>",
        Subject="Black Friday",
        List_Unsubscribe="<https://example.com/unsub>")

    assert digest.classify(mail["From"], mail["Subject"], mail) == "bulk"


def test_an_operational_alert_about_our_own_service_is_never_bulk():
    mail = message(
        From="Render <no-reply@render.com>",
        Subject="deploy failed for kristo-intelligence-api")

    assert digest.classify(mail["From"], mail["Subject"], mail) == "person"


def test_a_folded_header_is_flattened_before_it_breaks_a_table():
    assert digest.flatten("Re: [x402-foundation/x402] something\n folded\n") == \
        "Re: [x402-foundation/x402] something folded"
    assert digest.flatten(None) == ""
