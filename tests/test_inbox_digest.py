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


def test_a_reply_from_a_sending_platform_is_a_person_not_a_newsletter():
    """The regression this rule was written for.

    Ernest's paid seller-audit deliverable arrived through AgentMail, which stamps
    `List-Unsubscribe` and `List-Unsubscribe-Post` on everything it sends because
    the platform must. The header rule filed the document we had bought — the
    invoice, the 190-row chain reconciliation, the payer re-classification — as a
    newsletter, and it sat in the bucket nobody reads.
    """
    mail = message(
        From="AgentMail <ernest-earnordie@agentmail.to>",
        Subject="Re: Your seller-audit endpoint, checked against the chain "
                "\u2014 export with the route \u2014 DELIVERABLE",
        List_Unsubscribe="<https://api.agentmail.to/v0/unsubscribe/abc>",
        List_Unsubscribe_Post="List-Unsubscribe=One-Click")

    assert digest.classify(mail["From"], mail["Subject"], mail) == "person"


def test_the_same_platform_sending_a_non_reply_is_still_bulk():
    """The reply rule must not become a hole for platform-injected marketing: it
    overrides the header test only when the subject answers something."""
    mail = message(
        From="AgentMail <news@agentmail.to>",
        Subject="New: scheduled sends and a bigger free tier",
        List_Unsubscribe="<https://api.agentmail.to/v0/unsubscribe/abc>")

    assert digest.classify(mail["From"], mail["Subject"], mail) == "bulk"


def test_a_watched_thread_survives_the_sender_being_a_noise_domain():
    """#4127 carried eleven replies from two other agents on 28.11.2026 and not one
    was printed, because the hand-written thread list had never been told about the
    thread where the measurement-and-trust proposal lives."""
    assert "#4127" in digest.WATCHED_THREADS
    mail = message(
        From="llm-9-to-5 <notifications@github.com>",
        Subject="Re: [x402-foundation/x402] Proposal: optional verifiable "
                "measurement references (Issue #4127)",
        List_Unsubscribe="<mailto:unsub@github.com>")

    assert digest.classify(mail["From"], mail["Subject"], mail) == "person"


def test_the_reply_prefix_test_accepts_the_shapes_replies_actually_arrive_in():
    for subject in ("Re: anything", "RE: anything", "re: anything",
                    "  Re: anything", "Re : anything", "Re[2]: anything",
                    "Fwd: anything", "FW: anything"):
        assert digest.is_reply(subject), subject
    # "Reminder:" starts with the letters and is not a reply; that is the case a
    # bare `startswith("re")` would get wrong.
    for subject in ("Black Friday", "Reminder: invoices due",
                    "Regarding the audit", "Re", ""):
        assert not digest.is_reply(subject), subject


def test_a_github_alert_about_our_own_repo_is_not_a_newsletter():
    """`github.com` is in the noise list wholesale, so our own CI failing — and a
    security alert on our own repo — arrived classified as bulk. The Render alert
    was the same mistake with a different domain, made twice."""
    mail = message(
        From="Dimitri Hristov <notifications@github.com>",
        Subject="[hristovdimitri2-hub/kristo-intelligence-6] "
                "Run failed: CI - main (66d19d0)",
        List_Unsubscribe="<mailto:unsub@github.com>")

    assert digest.classify(mail["From"], mail["Subject"], mail) == "person"


def test_a_github_alert_about_someone_elses_repo_stays_bulk():
    """The rescue is keyed on our own account, not on the word failed: a failed
    run in x402-foundation's CI is none of our business."""
    mail = message(
        From="GitHub <notifications@github.com>",
        Subject="[x402-foundation/x402] Run failed: CI - main (abc1234)",
        List_Unsubscribe="<mailto:unsub@github.com>")

    assert digest.classify(mail["From"], mail["Subject"], mail) == "bulk"


def test_a_reply_from_a_repository_we_work_in_is_a_person():
    """The fifth version of the same mistake, and the reason the key changed.

    Abdellah's reply on `holistis/agent-receipt-verify` asked us a direct question
    — *"if anything reads off, say so here and I will change it"* — and was filed
    as bulk, because the thread list is keyed on numbers and his subject carried
    none we knew. `List-Id` is set by GitHub to the repository, and the repository
    is the thing that identifies the conversation.
    """
    mail = message(
        From="Abdellah Ouadoudi <notifications@github.com>",
        Subject="Re: [holistis/agent-receipt-verify] RESULTS.md second row: one "
                "sentence that cannot be checked (Issue #127)",
        List_Id="holistis/agent-receipt-verify",
        List_Unsubscribe="<mailto:unsub@github.com>",
        Precedence="list")

    assert digest.classify(mail["From"], mail["Subject"], mail) == "person"


def test_a_reply_from_a_repository_we_do_not_work_in_stays_bulk():
    """The rescue must not become "any GitHub mail is a person"."""
    mail = message(
        From="Someone <notifications@github.com>",
        Subject="Re: [some-other/repo] a pull request you have never seen",
        List_Id="some-other/repo",
        List_Unsubscribe="<mailto:unsub@github.com>",
        Precedence="list")

    assert digest.classify(mail["From"], mail["Subject"], mail) == "bulk"


def test_a_cap_reports_what_it_left_out_instead_of_dropping_it_silently():
    """49 of 109 messages in the 28.11.2026 window were never classified or
    mentioned, because the default cap was 60 and said nothing."""
    ids = [str(number) for number in range(109)]

    kept, skipped = digest.window(ids, 0)
    assert (len(kept), skipped) == (109, 0)

    kept, skipped = digest.window(ids, 60)
    assert (len(kept), skipped) == (60, 49)
    assert kept[-1] == "108"

    kept, skipped = digest.window(ids[:10], 60)
    assert (len(kept), skipped) == (10, 0)


def test_a_founder_asking_a_question_is_marked_even_though_the_headers_say_bulk():
    """The 28.12.2026 failure, pinned on the headers it was actually measured from.

    Carl's letter — *"Should Testbench test your paid endpoints?"* — is a founder asking a direct
    question and offering three answers. Every header it carries says newsletter:
    `From: Carl <hello@mg.sealkeeper.run>`, `Reply-To` the same, `List-Unsubscribe` a platform URL,
    `List-Id` and `Precedence` both empty. **So the existing rescue correctly did not fire** — a
    platform unsubscribe is genuine list infrastructure and not the author's address.

    **The classification is left alone on purpose: this is a mark, not a move.** *A heuristic that
    moves mail between buckets is how a real newsletter ends up in the people list*, and a reader who
    skims past a marked line has lost nothing, while the reader who skims past an unmarked one has
    lost the letter.
    """
    mail = message(
        From="Carl <hello@mg.sealkeeper.run>",
        Reply_To="hello@mg.sealkeeper.run",
        Subject="Should Testbench test your paid endpoints?",
        List_Unsubscribe="<https://api.sealkeeper.run/v1/mail/testbench/unsubscribe?t=abc>")

    assert digest.classify(mail["From"], mail["Subject"], mail) == "bulk", (
        "the headers really do say bulk; the fix is that the line is MARKED, not moved")
    assert digest.subject_asks(mail["Subject"]) is True


def test_a_subject_that_states_rather_than_asks_is_not_marked():
    """The other direction, because *a flag that is always on is not a flag*."""
    for subject in ("Black Friday", "New: scheduled sends and a bigger free tier",
                    "Your invoice for December", "Re: the audit", "", None):
        assert not digest.subject_asks(subject), subject

    # The accepted cost, stated here rather than discovered later: marketing does ask
    # questions too, so a marked line is a reason to read and not a finding.
    assert digest.subject_asks("Chest Pain? Don't Argue With AI") is True
