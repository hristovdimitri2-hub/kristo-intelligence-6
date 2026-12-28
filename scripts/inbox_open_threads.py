#!/usr/bin/env python3
"""Human threads with no reply from us, whatever their age.

WHY THIS EXISTS. Twice in two days a letter sat unread while work went on around it: a
26 November mail for five days, and a 2 November mail holding the direct answer to a
question this project had been re-deriving from the outside for a month. Both were missed
for the same reason and it was not inattention — **the reads were windows, and a window
answers "what arrived recently", not "what is still owed".** A 24-hour window is a sample
of a mailbox the same way a contiguous page is a sample of a catalogue.

So this asks the other question. For every human letter in a window, it looks in the Sent
folder for a message with the same normalised subject, and reports the ones that have no
reply. Age is a column, not a filter.

    python scripts/inbox_open_threads.py                 # 45 days, human mail only
    python scripts/inbox_open_threads.py --days 7
    python scripts/inbox_open_threads.py --all           # include bulk senders too

READ-ONLY, like every other reader here: nothing is marked read, moved, flagged or
deleted. Credentials come from the repository `.env` and are never printed.
"""
from __future__ import annotations

import argparse
import email
import imaplib
import os
import re
import sys
from datetime import datetime, timezone
from email.header import decode_header, make_header

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# A REPORT THAT DIES HALFWAY IS WORSE THAN NO REPORT. *Measured 28.12.2026: this script
# printed 45 of its 140 rows and then raised UnicodeEncodeError on a `→` in a subject line,
# because Windows hands Python a cp1251 stdout. The rows it had already printed looked like
# the whole answer.* Subject lines arrive in every language, so the stream is pinned to
# UTF-8 with replacement rather than left to the console's idea of an encoding.
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from inbox_digest import (  # noqa: E402
    credentials, flatten, header_text, is_bulk, body_text,
)

SENT_FOLDERS = ("[Gmail]/Enviados", "[Gmail]/Sent Mail", "[Google Mail]/Sent Mail")

#: Subjects that are a machine talking, never a person, so a missing reply is not owed.
MACHINE = re.compile(
    r"^(your .* (sign-in|verification|code)|.*is your verification code|"
    r"deploy failed|fixed pipeline|failed pipeline|run failed|"
    r"new (release|issue|pull request)|re: \[.*\]|"
    r".*newsletter.*|.*digest.*|receipt from|delivery status notification|"
    r"your receipt|server failure detected|important advisory|"
    r"security (update|disclosure)|.*is about to expire.*)$", re.I)

#: Local parts that are a machine by construction. `support@` and `hello@` are NOT here:
#: those are a person at a small company, and they were the two addresses that mattered
#: most this week — Glama's support and PayAPI's hello.
MACHINE_LOCAL = re.compile(
    r"^(no-?reply|do-?not-?reply|noreply|notifications?|notification|"
    r"mailer-daemon|postmaster|bounce[s]?|news|newsletter|updates?|alerts?|"
    r"pinbot|automated|system|donotreply|team-?no-?reply)$", re.I)

#: Domains that are a platform talking, whatever the local part.
MACHINE_DOMAIN = re.compile(
    r"(@|\.)("
    r"revolut\.com|discord\.com|github\.com|coinbase\.com|info\.coinbase\.com|"
    r"render\.com|openrouter\.ai|updates\.[a-z0-9\-]+\.|notify\.[a-z0-9\-]+\.|"
    r"news\.[a-z0-9\-]+\.|email\.[a-z0-9\-]+\.|mail\.[a-z0-9\-]+\.|"
    r"marketing\.[a-z0-9\-]+\.|intercom-mail\.com|hubspot\.com|"
    r"pinterest\.com|medium\.com|linkedin\.com|coursera\.org|"
    r"olx\.bg|mon\.bg|obmen\.bg|gpai\.app|arthelper\.com|"
    r"pisos\.com|metamask\.io|alchemy\.com|railway\.app|smithery\.ai|"
    r"mcprush\.com|wixsite\.com|mailchimp\.com|sendgrid\.net|"
    r"substack\.com|beehiiv\.com"
    r")$", re.I)


def is_machine(sender: str) -> bool:
    """True when the address itself says a machine sent this.

    Read from the address rather than from the body, because a transactional sender
    writes like a person and a small company writes like a machine.
    """
    address = (sender or "").lower()
    match = re.search(r"<([^>]+)>", address)
    if match:
        address = match.group(1)
    local = address.split("@")[0] if "@" in address else address
    if MACHINE_LOCAL.match(local.strip()):
        return True
    return bool(MACHINE_DOMAIN.search("@" + address.split("@")[-1]))


def normalise(subject: str) -> str:
    """Strip the reply/forward prefixes so a reply matches the letter it answers."""
    text = (subject or "").strip()
    for _ in range(4):
        stripped = re.sub(r"^\s*(re|fwd|fw|aw|sv|vs)\s*(\[\d+\])?\s*:\s*", "",
                          text, flags=re.I)
        if stripped == text:
            break
        text = stripped
    # Also drop a leading ticket number, which Intercom and friends add.
    text = re.sub(r"^\s*#?\d{6,}\s*[-:]\s*", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip().lower()[:120]


def read_folder(conn, folder, since, pattern="ALL"):
    try:
        status, _ = conn.select(folder, readonly=True)
        if status != "OK":
            return []
    except imaplib.IMAP4.error:
        return []
    status, data = conn.search(None, "SINCE", since, pattern)
    ids = data[0].split() if data and data[0] else []
    out = []
    for message_id in ids:
        status, payload = conn.fetch(message_id, "(RFC822)")
        if status != "OK" or not payload or not payload[0]:
            continue
        out.append(email.message_from_bytes(payload[0][1]))
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--days", type=int, default=45)
    parser.add_argument("--all", action="store_true",
                        help="include senders the bulk heuristic files as bulk")
    parser.add_argument("--limit", type=int, default=60)
    args = parser.parse_args()

    user, password = credentials()
    conn = imaplib.IMAP4_SSL("imap.gmail.com")
    conn.login(user, password)

    since = datetime.now(timezone.utc).strftime("%d-%b-%Y")
    if args.days > 1:
        from datetime import timedelta
        since = (datetime.now(timezone.utc)
                 - timedelta(days=args.days)).strftime("%d-%b-%Y")

    received = read_folder(conn, "INBOX", since)

    sent_subjects = set()
    for folder in SENT_FOLDERS:
        for message in read_folder(conn, folder, since):
            sent_subjects.add(normalise(
                str(make_header(decode_header(
                    flatten(header_text(message, "Subject")) or "")))))
    conn.logout()

    print("mailbox: %s" % user)
    print("window:  since %s (%d days) | received %d | distinct sent subjects %d"
          % (since, args.days, len(received), len(sent_subjects)))
    print()

    rows = []
    for message in received:
        sender = flatten(header_text(message, "From"))
        subject = str(make_header(decode_header(
            flatten(header_text(message, "Subject")) or "")))
        date = flatten(header_text(message, "Date"))
        if not args.all and is_bulk(message):
            continue
        if MACHINE.match(subject.strip()):
            continue
        if is_machine(sender):
            continue
        key = normalise(subject)
        answered = key in sent_subjects
        try:
            stamp = email.utils.parsedate_to_datetime(date)
            age = (datetime.now(timezone.utc) - stamp).days
        except Exception:                                          # noqa: BLE001
            age = -1
        rows.append((answered, age, date, sender, subject))

    owed = [r for r in rows if not r[0]]
    done = [r for r in rows if r[0]]
    owed.sort(key=lambda r: -r[1])

    print("=== NO REPLY FROM US: %d ===" % len(owed))
    for _answered, age, date, sender, subject in owed[:args.limit]:
        print("  %2s days  %-38s  %s" % (age, sender[:38], subject[:70]))
    if not owed:
        print("  (none)")

    print()
    print("=== answered: %d ===" % len(done))
    for _answered, age, _date, sender, subject in done[:12]:
        print("  %2s days  %-38s  %s" % (age, sender[:38], subject[:70]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
