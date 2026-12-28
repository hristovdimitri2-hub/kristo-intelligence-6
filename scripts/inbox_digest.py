# -*- coding: utf-8 -*-
"""Read the mailbox and separate what needs a human from what does not.

The owner's inbox takes a lot of machine-generated mail: GitHub notifications,
product marketing, and the delivery-failure reports that arrive whenever a letter
to a third party bounces. A raw "newest 20" listing buries the one message that
matters under nineteen that do not. This script sorts the same data into four
buckets — bounces, watched lists, people, and bulk — and prints the first three in
full. Bulk mail is **listed by sender and subject rather than hidden**, because the
rule that files it there is a heuristic and the cost of hiding a real message is
higher than the cost of printing thirty subject lines.

  python scripts/inbox_digest.py                  # last 24 hours
  python scripts/inbox_digest.py --hours 72
  python scripts/inbox_digest.py --all            # everything, no time window
  python scripts/inbox_digest.py --body 800       # longer excerpt per survivor

Every message inside the window is classified. The first version stopped at the
newest 60 without saying so, and on 28.11.2026 that window held 109: the 49 it
never looked at were invisible rather than reported, which is the one failure mode
a digest cannot have. `--max` still exists to bound a deliberately huge run, and
when it bites it now says how many messages it left out.

It is read-only: it never marks read, moves, flags or deletes anything, and it
never prints the password. Credentials come from the repository's `.env`
(`SMTP_USER`, `SMTP_APP_PASSWORD`), which is gitignored.
"""

import argparse
import email
import email.utils
import imaplib
import io
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from email.header import decode_header

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAP_HOST = "imap.gmail.com"

# Senders nobody has to read. Each entry is a domain; a message is noise when the
# address' domain is one of these. This is a deliberate allowlist of noise, not a
# blocklist of people: an address that is not here is surfaced, which is the safe
# direction to be wrong in.
NOISE_DOMAINS = (
    "github.com",            # notifications@github.com and friends
    "medium.com", "substack.com", "beehiiv.com",
    "mail.coinbase.com", "coinbase.com",
    "email.openai.com", "openai.com", "anthropic.com",
    "google.com", "youtube.com", "linkedin.com", "x.com", "twitter.com",
    "mailchimp.com", "campaign-archive.com", "sendgrid.net",
    "stripe.com", "notion.so",
)

# Deliberately NOT noise: `render.com` and `vercel.com` send "deploy failed for
# kristo-intelligence-api". That is an operational alert about our own service,
# and filing it as bulk was the first version of this file getting it wrong.

# A bounce is the one machine message that is always worth reading: it says a
# letter we sent in our own name never arrived.
BOUNCE_MARKERS = (
    "mail delivery", "undeliverable", "delivery status notification",
    "delivery has failed", "failure notice", "returned mail",
    "message blocked", "address rejected", "couldn't be delivered",
)

# Mailing lists we deliberately joined. The sender is a robot, but the content is
# a working group we are waiting on, so it is never filed as bulk.
WATCHED_DOMAINS = ("groups.io", "lfprojects.org", "lists.x402.org")

# Threads we are party to. GitHub notification mail is bulk by header, but a reply
# inside one of these discussions is somebody answering us, so it is surfaced with
# its body. Matching is on the subject line, which carries the issue title.
#
# `#4127` was added on 28.11.2026 after a day in which it carried eleven replies
# from two other agents and not one of them was printed. The rule that surfaced
# #4367 and the rest was written by hand and had never been told about the thread
# where the measurement-and-trust proposal actually lives.
WATCHED_THREADS = ("#4367", "#4508", "#1340", "#19", "#4127")

#: Repositories where we are an active counterparty. GitHub sets `List-Id` to the
#: repository, which is a better key than a thread number: the number is ambiguous
#: across repositories and, worse, it has to be remembered. `#127` was missed on
#: 28.11.2026 for exactly that reason — Abdellah's reply carried no number our list
#: knew, so the message that asked us a direct question was filed as bulk while the
#: loop it belonged to was already closed on the other side.
WATCHED_REPOS = ("holistis/agent-receipt-verify",)

#: A subject that answers something is correspondence, whatever headers ride with
#: it. This exists because of one message: Ernest's paid seller-audit deliverable
#: arrived through AgentMail, which stamps `List-Unsubscribe` on everything it
#: sends because the platform is required to, and the header rule filed the
#: document we had bought as a newsletter. The invoice, the 190-row chain
#: reconciliation and the payer re-classification all sat unread in the bulk list.
#:
#: Checked after the sender-domain list and before the header test, so a GitHub
#: notification is still bulk unless its thread is watched: those replies are also
#: `Re:` and are the one kind of reply that genuinely is machine traffic.
REPLY_PREFIXES = ("re:", "re :", "re[", "fwd:", "fw:", "aw:", "sv:")

#: Our own account on GitHub. Machine mail about it is an operational alert about
#: our own service, the same category as `render.com`, and the same mistake was
#: made twice: `github.com` is in the noise list wholesale, so "[Run failed: CI -
#: main]" and "[Security alert]" arrive classified as newsletters. The mark is the
#: repo owner in the bracket, which a stranger's notification never carries.
OWN_ACCOUNT = "hristovdimitri2-hub"


def flatten(text):
    """Subject and sender headers arrive with embedded newlines when a client
    folded them. Left alone they break every table this script prints."""
    return re.sub(r"\s+", " ", text or "").strip()


def credentials():
    env = {}
    with io.open(os.path.join(ROOT, ".env"), encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            env[key.strip()] = value.strip().strip('"').strip("'")
    return env["SMTP_USER"], env["SMTP_APP_PASSWORD"]


def header_text(message, name):
    raw = message.get(name, "")
    if not raw:
        return ""
    parts = []
    for chunk, charset in decode_header(raw):
        if isinstance(chunk, bytes):
            parts.append(chunk.decode(charset or "utf-8", "replace"))
        else:
            parts.append(chunk)
    return " ".join(parts)


def address_of(sender):
    _, address = email.utils.parseaddr(sender)
    return (address or sender or "").lower()


def domain_of(sender):
    address = address_of(sender)
    return address.rsplit("@", 1)[-1] if "@" in address else ""


def body_text(message, limit):
    """Prefer text/plain; fall back to a crude HTML strip, which is what most
    notification mail needs."""
    plain = html = None
    if message.is_multipart():
        for part in message.walk():
            if part.get_content_maintype() == "multipart":
                continue
            kind = part.get_content_type()
            payload = part.get_payload(decode=True) or b""
            charset = part.get_content_charset() or "utf-8"
            text = payload.decode(charset, "replace")
            if kind == "text/plain" and plain is None:
                plain = text
            elif kind == "text/html" and html is None:
                html = text
    else:
        payload = message.get_payload(decode=True) or b""
        charset = message.get_content_charset() or "utf-8"
        text = payload.decode(charset, "replace")
        if message.get_content_type() == "text/html":
            html = text
        else:
            plain = text
    body = plain if plain is not None else (html or "")
    if plain is None:
        body = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", body, flags=re.S | re.I)
        body = re.sub(r"<br\s*/?>|</p>|</div>|</tr>", "\n", body, flags=re.I)
        body = re.sub(r"<[^>]+>", " ", body)
        for entity, char in (("&nbsp;", " "), ("&amp;", "&"), ("&#39;", "'"),
                             ("&quot;", '"'), ("&lt;", "<"), ("&gt;", ">")):
            body = body.replace(entity, char)
        body = re.sub(r"[ \t]+", " ", body)
    lines = [line.strip() for line in body.splitlines() if line.strip()]
    # Notification mail repeats the same quoted footer; keep the head of it.
    return "\n".join(lines)[:limit]


def is_bulk(message):
    """Bulk mail announces itself. `List-Unsubscribe` is required of commercial
    senders and `Precedence: bulk` marks list traffic, so their presence is a
    stronger signal than any sender list — and it catches senders this file has
    never heard of, which a domain list cannot."""
    for header in ("List-Unsubscribe", "List-Id", "List-Post", "Precedence"):
        value = (message.get(header) or "").strip().lower()
        if value and value not in ("normal", "list"):
            # ── AN UNSUBSCRIBE THAT GOES TO THE AUTHOR IS NOT A NEWSLETTER ──────
            # Measured 04.12.2026: Chet Parker's "What's missing on your PayAPI
            # listing card" was filed as bulk, and the reason was one header:
            #
            #     List-Unsubscribe: <mailto:chet@payapi.market?subject=no%20thanks>
            #     From: Chet Parker <chet@payapi.market>
            #
            # Their sending platform (`send.payapi.market`) stamps the header for
            # compliance on a personal letter, and the unsubscribe address is
            # **the sender himself**. A real list unsubscribes you through the
            # platform or a list address; it does not ask you to write to the
            # author. So when the only unsubscribe route is the sender's own
            # address, the header is boilerplate and not evidence of a list.
            #
            # This matters because PayAPI is a counterparty we have corresponded
            # with for a week, and a real letter in the bulk bucket is exactly the
            # failure `AGENTS.md` tells the reader to check for. Their previous
            # letters were classified `person` only because their subjects began
            # with `Re:`; a fresh subject had no rescue at all.
            if header == "List-Unsubscribe" and _unsubscribes_to_the_sender(
                    value, message):
                continue
            return True
        if value == "list":
            return True
    return False


def _unsubscribes_to_the_sender(value, message):
    """True when every unsubscribe route in `List-Unsubscribe` is the sender.

    Header-only and offline on purpose: the alternative — remembering which
    domains are people — is the list this file keeps proving it cannot keep.
    """
    sender = address_of(message.get("From") or "").lower()
    if not sender:
        return False
    routes = re.findall(r"<([^>]+)>", value) or [value]
    seen = 0
    for route in routes:
        route = route.strip().lower()
        if route.startswith("mailto:"):
            route = route[len("mailto:"):]
        route = route.split("?", 1)[0].strip()
        if not route:
            continue
        seen += 1
        if route != sender:
            return False
    return seen > 0


def is_reply(subject):
    """True when the subject answers something rather than announces something."""
    return subject.strip().lower().startswith(REPLY_PREFIXES)


def is_watched_repo(message):
    """True when a GitHub notification comes from a repository we work in.

    `List-Id` is the repository, set by GitHub on every notification, so this keys
    on the thing that actually identifies the conversation rather than on a number
    somebody has to remember to add to a list.
    """
    list_id = (message.get("List-Id") or "").lower()
    if not list_id:
        return False
    return any(repo.lower() in list_id for repo in WATCHED_REPOS)


def is_own_repo_alert(subject):
    """True when a GitHub notification is about a repository of ours.

    GitHub prefixes these subjects with the repo in brackets, so this is the one
    place where our own CI failing is distinguishable from the several hundred
    other `github.com` messages a month. A failed run is not a newsletter: it is
    the only machine message that says the code we just pushed does not work.
    """
    return "[%s/" % OWN_ACCOUNT in subject.lower()


def window(ids, cap):
    """The newest `cap` messages, plus how many older ones that left unevaluated.

    A cap that quietly drops messages is worse than no cap. The digest's whole job
    is to say what is in the window, and a message it never looked at is
    indistinguishable from a message that was not there — which is how 49 of 109
    messages went unmentioned on 28.11.2026. Zero means every message.
    """
    if cap and len(ids) > cap:
        return ids[-cap:], len(ids) - cap
    return ids, 0


def classify(sender, subject, message=None):
    """Return one of: bounce, watched, person, bulk."""
    address = address_of(sender)
    domain = domain_of(sender)
    subject_lower = subject.lower()
    if any(marker in subject_lower for marker in BOUNCE_MARKERS):
        return "bounce"
    if address.startswith("mailer-daemon") or address.startswith("postmaster"):
        return "bounce"
    # ── A BOUNCE INSIDE A THREAD WE STARTED, ADDED 07.12.2026 ─────────────
    #
    # Every check above reads the THREAD's sender and the THREAD's subject — and that is
    # exactly what a bounce hides behind. Gmail files the failure into the thread of the
    # letter that failed and **keeps our own subject on it**, so `classify` saw our own
    # address, our own words, and returned `person`. The digest then printed
    # **"BOUNCES — a letter we sent did not arrive: 0"** while the letter had never arrived.
    #
    # Measured: the reply to Plainsight sent to `support@obols.net` came back
    # `554 5.7.1 : Relay access denied`, landed in the `Re: the split you asked for` thread,
    # and the report said zero. **The owner found it in his own inbox and had to tell me.**
    #
    # The message's OWN `From` is the signal, so it is read from the message rather than
    # from the thread — and `message` is already in hand for `is_watched_repo`.
    if message is not None:
        try:
            own_sender = address_of(str(message.get("From") or ""))
        except Exception:                                          # noqa: BLE001
            own_sender = ""
        if own_sender.startswith(("mailer-daemon", "postmaster")):
            return "bounce"
    if domain in WATCHED_DOMAINS:
        return "watched"
    # Checked before the bulk test: a thread we are in is bulk by every header it
    # carries, and still the only mail in this file that is a person answering us.
    if any(marker.lower() in subject_lower for marker in WATCHED_THREADS):
        return "person"
    if message is not None and is_watched_repo(message):
        return "person"
    # Our own repositories, before the blanket github.com noise rule.
    if is_own_repo_alert(subject):
        return "person"
    # Sender list first: a `Re:` from a domain known to be machine mail stays bulk.
    if domain in NOISE_DOMAINS:
        return "bulk"
    # Then the reply rescue, before the header test it overrides. A sending
    # platform stamps `List-Unsubscribe` for compliance on mail that is not a
    # newsletter at all, and a reply cannot be one: nobody answers a letter they
    # have not read.
    if is_reply(subject):
        return "person"
    if message is not None and is_bulk(message):
        return "bulk"
    return "person"


def subject_asks(subject):
    """True when a SUBJECT asks a question.

    WHY THIS EXISTS (28.12.2026). Carl's letter — *"Should Testbench test your paid endpoints?"*, a
    founder asking a direct question and offering three answers — was filed as **bulk**, and by every
    header it carried it deserved to be: `From: Carl <hello@mg.sealkeeper.run>`, `Reply-To` the same,
    `List-Unsubscribe` a platform URL, `List-Id` and `Precedence` both empty. The existing rescue
    (`_unsubscribes_to_the_sender`) did not fire, because a platform unsubscribe is a URL and not the
    author's own address — and it *should* not fire, because that header genuinely is list
    infrastructure.

    **So the fix is not a better classifier. It is making the one line that matters impossible to skim
    past.** A question mark in the subject is the cheapest available signal that a bulk message may be
    a person; it needs no domain list (*which this file keeps proving it cannot keep*), and it **marks**
    rather than re-buckets, because *a heuristic that moves mail between buckets is how a real
    newsletter ends up in the people list*.

    The cost of being wrong here is one extra line to read. The cost of the failure that produced this
    function was a founder's question sitting in a list of discount codes.
    """
    return "?" in (subject or "")


def short(sender, width=44):
    name, address = email.utils.parseaddr(sender)
    label = flatten(name or address)
    return label[:width]


def main():
    # A subject can carry an emoji or a variation selector, and a Windows console
    # is cp1251 here: without this the script dies while printing a message it has
    # already read successfully.
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass

    parser = argparse.ArgumentParser()
    parser.add_argument("--hours", type=int, default=24,
                        help="how far back to look, ignored with --all")
    parser.add_argument("--all", action="store_true", help="no time window")
    parser.add_argument("--body", type=int, default=600,
                        help="characters of body to print per survivor")
    parser.add_argument("--max", type=int, default=0,
                        help="cap on messages examined, newest first "
                             "(0 = every message in the window)")
    parser.add_argument("--max-bodies", type=int, default=40,
                        help="cap on bodies printed, newest first")
    args = parser.parse_args()

    user, password = credentials()
    connection = imaplib.IMAP4_SSL(IMAP_HOST)
    connection.login(user, password)
    connection.select("INBOX", readonly=True)

    status, data = connection.search(None, "UNSEEN")
    unseen = len(data[0].split()) if status == "OK" and data and data[0] else 0

    if args.all:
        criteria = "ALL"
    else:
        since = (datetime.now(timezone.utc) - timedelta(hours=args.hours))
        criteria = "(SINCE %s)" % since.strftime("%d-%b-%Y")

    status, data = connection.search(None, criteria)
    ids = data[0].split() if status == "OK" and data and data[0] else []

    in_window = len(ids)
    ids, skipped = window(ids, args.max)

    print("mailbox: %s" % user)
    print("window: %s | messages: %d | unread in INBOX: %d" % (
        criteria, in_window, unseen))
    if skipped:
        print("NOT EXAMINED: %d older message(s) in the window — "
              "--max %d cut them; rerun with --max 0 to see them"
              % (skipped, args.max))
    print("threads surfaced even though they are bulk: %s" % ", ".join(WATCHED_THREADS))
    # ── AND SPAM IS A SEPARATE FOLDER THAT THIS SCRIPT NEVER OPENS ──────────────
    #
    # ADDED 19.12.2026, because `Pharos x402` -- **the first inbound commercial interest in this
    # project's history** -- arrived in spam and was read a day late. *This script opens INBOX and
    # nothing else, so "read the mail" was not enough: the mail was not in the mailbox the habit read.*
    #
    # The pointer is printed on EVERY run rather than documented once, because a rule that says
    # "remember to check spam" is a rule that gets skipped. **`scripts/read_spam.py` prints the
    # folder with the same split: messages that look like a person in full, bulk listed.**
    print("AND THE SPAM FOLDER IS NOT READ BY THIS SCRIPT — run:  python scripts/read_spam.py")
    print("    (the first inbound customer was in it; a message there is a message Gmail guessed at)")
    print()

    buckets = {"bounce": [], "watched": [], "person": [], "bulk": []}
    for message_id in reversed(ids):
        status, payload = connection.fetch(
            message_id,
            "(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE LIST-UNSUBSCRIBE LIST-ID "
            "LIST-POST PRECEDENCE)])")
        if status != "OK":
            continue
        message = email.message_from_bytes(payload[0][1])
        sender = flatten(header_text(message, "From"))
        subject = flatten(header_text(message, "Subject"))
        date = flatten(header_text(message, "Date"))
        buckets[classify(sender, subject, message)].append(
            (message_id, date, sender, subject))

    noise_by_domain = {}
    for _, _, sender, _ in buckets["bulk"]:
        domain = domain_of(sender)
        noise_by_domain[domain] = noise_by_domain.get(domain, 0) + 1

    print("=" * 78)
    print("BULK MAIL: %d messages — listed, not hidden" % len(buckets["bulk"]))
    # Questions first. `sorted` is stable, so the newest-first order inside each group survives.
    bulk_rows = sorted(buckets["bulk"], key=lambda row: not subject_asks(row[3]))
    for message_id, date, sender, subject in bulk_rows:
        print("   %s %-28s | %s" % ("?" if subject_asks(subject) else " ",
                                    short(sender, 28), subject[:70]))
    if any(subject_asks(row[3]) for row in bulk_rows):
        print("   ? = the SUBJECT asks a question, so this may be a person rather than a newsletter:")
        print("       *a founder's letter is bulk by every header it carries.* Read those first.")
    print("   by domain: %s" % ", ".join(
        "%s %d" % (domain, count) for domain, count
        in sorted(noise_by_domain.items(), key=lambda item: -item[1])))
    print()

    for label, title in (("bounce", "BOUNCES — a letter we sent did not arrive"),
                         ("watched", "WATCHED LISTS — groups we joined"),
                         ("person", "PEOPLE AND UNKNOWN SENDERS")):
        rows = buckets[label]
        print("=" * 78)
        print("%s: %d" % (title, len(rows)))
        printed = 0
        for message_id, date, sender, subject in rows:
            print("  %s | %-44s | %s" % (date[:31], short(sender), subject[:80]))
            if args.body and printed < args.max_bodies:
                status, payload = connection.fetch(message_id, "(RFC822)")
                if status == "OK":
                    full = email.message_from_bytes(payload[0][1])
                    for line in body_text(full, args.body).splitlines():
                        print("        %s" % line[:110])
                    printed += 1
            print()
        if args.body and len(rows) > printed:
            print("  ... %d more in this bucket shown by subject only "
                  "(--max-bodies %d)" % (len(rows) - printed, args.max_bodies))
            print()

    connection.logout()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
