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
WATCHED_THREADS = ("#4367", "#4508", "#1340", "#19")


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
            return True
        if value == "list":
            return True
    return False


def classify(sender, subject, message=None):
    """Return one of: bounce, watched, person, bulk."""
    address = address_of(sender)
    domain = domain_of(sender)
    subject_lower = subject.lower()
    if any(marker in subject_lower for marker in BOUNCE_MARKERS):
        return "bounce"
    if address.startswith("mailer-daemon") or address.startswith("postmaster"):
        return "bounce"
    if domain in WATCHED_DOMAINS:
        return "watched"
    # Checked before the bulk test: a thread we are in is bulk by every header it
    # carries, and still the only mail in this file that is a person answering us.
    if any(marker.lower() in subject_lower for marker in WATCHED_THREADS):
        return "person"
    if domain in NOISE_DOMAINS:
        return "bulk"
    if message is not None and is_bulk(message):
        return "bulk"
    return "person"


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
    parser.add_argument("--max", type=int, default=60,
                        help="cap on messages examined, newest first")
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

    print("mailbox: %s" % user)
    print("window: %s | messages: %d | unread in INBOX: %d" % (
        criteria, len(ids), unseen))
    print("threads surfaced even though they are bulk: %s" % ", ".join(WATCHED_THREADS))
    print()

    buckets = {"bounce": [], "watched": [], "person": [], "bulk": []}
    for message_id in reversed(ids[-args.max:]):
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
    for message_id, date, sender, subject in buckets["bulk"]:
        print("   %-28s | %s" % (short(sender, 28), subject[:70]))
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
        for message_id, date, sender, subject in rows:
            print("  %s | %-44s | %s" % (date[:31], short(sender), subject[:80]))
            if args.body:
                status, payload = connection.fetch(message_id, "(RFC822)")
                if status != "OK":
                    continue
                full = email.message_from_bytes(payload[0][1])
                text = body_text(full, args.body)
                for line in text.splitlines():
                    print("        %s" % line[:110])
            print()

    connection.logout()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
