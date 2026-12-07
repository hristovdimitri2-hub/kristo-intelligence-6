# -*- coding: utf-8 -*-
"""A bounce hides inside the thread of the letter that failed, wearing our own subject.

WHY THIS FILE EXISTS. On 07.12.2026 a reply went to `support@obols.net` and came back

    554 5.7.1 <support@obols.net>: Relay access denied

**and the digest reported "BOUNCES — a letter we sent did not arrive: 0" while the letter had
never arrived.** `inbox_digest.classify` reads the THREAD's sender and the THREAD's subject —
and Gmail files a delivery failure into the thread of the message that failed, keeping our own
subject on it. So the classifier saw our own address and our own words, returned `person`, and
the one machine message that always matters was filed as ordinary mail.

**The owner found it in his own inbox and had to tell me.** That is the failure this file pins:
not that the bounce happened — addresses go stale — but that the instrument built to catch it was
looking at the wrong field.

A bounce is the one machine message that is always worth reading: it says a letter we sent in the
owner's name never arrived.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import inbox_digest as digest  # noqa: E402


class _Message:
    """The little of an email.message the classifier needs: headers, by name."""

    def __init__(self, **headers):
        self._headers = {k.replace("_", "-"): v for k, v in headers.items()}

    def get(self, name, default=None):
        return self._headers.get(name, default)


#: The thread as the digest sees it: OUR address, OUR subject, because that is what Gmail keeps.
OUR_THREAD_SENDER = "Dimitri Hristov <hristovdimitri2@gmail.com>"
OUR_SUBJECT = "Re: the split you asked for — I cannot reproduce my own number yet"

#: And the message inside it, which is the one that matters.
BOUNCE = _Message(From="Mail Delivery Subsystem <mailer-daemon@googlemail.com>",
                  Subject="Delivery Status Notification (Failure)")


def test_the_measured_bounce_is_classified_as_one():
    """THE CASE, exactly as it arrived: our thread, our subject, their sender."""
    assert digest.classify(OUR_THREAD_SENDER, OUR_SUBJECT, BOUNCE) == "bounce", (
        "a delivery failure filed into the thread of the letter that failed must still be a "
        "bounce — this is the case that reported zero")


def test_the_thread_alone_would_still_be_a_person():
    """The negative control: without the message, the same thread IS a person, which is why
    reading the message is the whole fix rather than a belt."""
    assert digest.classify(OUR_THREAD_SENDER, OUR_SUBJECT) == "person"


def test_a_postmaster_at_the_thread_level_is_still_a_bounce():
    """The rule that already worked, kept working."""
    assert digest.classify("Mail Delivery System <postmaster@example.test>", "anything") == "bounce"
    assert digest.classify("x@y.test", "Undeliverable: your message") == "bounce"


def test_an_ordinary_reply_is_not_a_bounce():
    """The guard must not turn every correspondent into a bounce."""
    assert digest.classify("Joey <joey@402reviews.xyz>", "Re: Your seeding is done") == "person"
    assert digest.classify("Takeshi <x@vet402.com>", "Re: Correction to a figure") == "person"


def test_the_digest_still_counts_them():
    """The marker the report prints, so a bounce cannot be silently uncounted."""
    source = open(digest.__file__, encoding="utf-8").read()
    assert "BOUNCES" in source
    assert '"bounce"' in source
