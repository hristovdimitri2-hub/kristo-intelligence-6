# -*- coding: utf-8 -*-
"""One message, whole. The digest truncates every line to keep its report readable; a letter that
asks for money needs reading in full before it is answered.

Usage: python scripts/read_one_message.py <substring-of-subject-or-sender> [hours]
"""
from __future__ import annotations

import email
import imaplib
import io
import os
import sys
from datetime import datetime, timedelta, timezone
from email.header import decode_header, make_header

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def credentials():
    with io.open(os.path.join(ROOT, ".env"), encoding="utf-8") as handle:
        env = {}
        for line in handle:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
    return env["SMTP_USER"], env["SMTP_APP_PASSWORD"]


def text_of(message) -> str:
    if message.is_multipart():
        for part in message.walk():
            if part.get_content_type() == "text/plain":
                payload = part.get_payload(decode=True) or b""
                return payload.decode(part.get_content_charset() or "utf-8", "replace")
        for part in message.walk():
            if part.get_content_type() == "text/html":
                payload = part.get_payload(decode=True) or b""
                return payload.decode(part.get_content_charset() or "utf-8", "replace")
        return ""
    payload = message.get_payload(decode=True) or b""
    return payload.decode(message.get_content_charset() or "utf-8", "replace")


def main() -> int:
    needle = sys.argv[1].lower()
    hours = int(sys.argv[2]) if len(sys.argv) > 2 else 48
    user, password = credentials()
    box = imaplib.IMAP4_SSL("imap.gmail.com")
    box.login(user, password)
    box.select("INBOX", readonly=True)
    since = (datetime.now(timezone.utc) - timedelta(hours=hours)).strftime("%d-%b-%Y")
    ok, data = box.search(None, "(SINCE %s)" % since)
    ids = data[0].split()
    found = 0
    for num in reversed(ids):
        ok, raw = box.fetch(num, "(RFC822)")
        if ok != "OK" or not raw or not raw[0]:
            continue
        message = email.message_from_bytes(raw[0][1])
        subject = str(make_header(decode_header(message.get("Subject", ""))))
        sender = str(make_header(decode_header(message.get("From", ""))))
        if needle not in (subject + " " + sender).lower():
            continue
        found += 1
        print("=" * 78)
        print("FROM   : %s" % sender)
        print("SUBJECT: %s" % subject)
        print("DATE   : %s" % message.get("Date"))
        print("=" * 78)
        print(text_of(message))
        print()
        if found >= 2:
            break
    box.logout()
    if not found:
        print("nothing matched %r in the last %d hours" % (needle, hours))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
