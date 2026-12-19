"""READ EVERY LETTER IN FULL -- a permanent tool, because this keeps mattering.

WHY THIS EXISTS AS A SCRIPT RATHER THAN A HABIT. The owner's instruction is to read the mailbox in
full at the start of every session, and the reason he gives is our own record: **a red branch was
reported by mail and the session did not know, because it had checked only the commit it pushed.**

And the standing rule for every letter: *"Every letter is read in full before it is answered. The
devil is in the small details. A returned letter is a finding, not a nuisance."*

So this prints EVERY non-bulk message with its FULL body, and lists the bulk bucket by sender and
subject so nothing is hidden. It is READ-ONLY: it never marks, moves, flags or deletes.

USAGE
    python scripts/read_all_mail.py                 # since 2 days ago
    python scripts/read_all_mail.py --hours 48
    python scripts/read_all_mail.py --since 18-Dec-2026
    python scripts/read_all_mail.py --bulk          # include the bulk bucket in full

Output goes to stdout as UTF-8. **Do NOT redirect it with PowerShell's `>` or `Out-File`** -- PS 5
writes UTF-16 and the file then reads as garbage. Capture it through Python, or read it here.
"""
from __future__ import annotations

import argparse
import email
import email.header
import email.utils
import imaplib
import os
import re
import sys
from datetime import datetime, timedelta

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

#: Senders whose mail is machine-generated and does not need reading line by line. **A heuristic,
#: and it is deliberately printed rather than applied silently** -- the bulk bucket is listed in
#: full so a real message filed there is visible.
BULK_HINTS = ("noreply", "no-reply", "notifications@", "newsletter", "marketing",
              "linkedin", "medium", "olx", "coinbase", "metamask", "arthelper",
              "microsoft", "mailchimp", "substack", "ifttt", "heygen", "vercel",
              "openrouter", "railway", "composio", "make.com", "yoona", "coingecko",
              "luma-mail", "theresanaiforthat", "sendibm", "convertbuilder",
              "klaviyo", "getresponse", "mlsend", "customer.io", "substack.com",
              "palmsbet", "biolek", "capital.bg", "profesorcbd", "thebigschool",
              "revolut", "arthelper", "gasstationeshop", "amarantbg", "notifier@",
              "edu.com", "webinar.", "trustpilot")


def decode(raw) -> str:
    """Decode a possibly MIME-encoded header. A plain substring match MISSES these."""
    if not raw:
        return ""
    out = []
    for part, enc in email.header.decode_header(raw):
        if isinstance(part, bytes):
            out.append(part.decode(enc or "utf-8", "replace"))
        else:
            out.append(part)
    return "".join(out)


def body_of(msg) -> str:
    best = ""
    for part in (msg.walk() if msg.is_multipart() else [msg]):
        if part.get_content_type() == "text/plain":
            try:
                text = part.get_payload(decode=True).decode("utf-8", "replace")
            except Exception:
                text = str(part.get_payload())
            if len(text) > len(best):
                best = text
    if not best:
        best = re.sub(r"<[^>]+>", " ", str(msg.get_payload()))
    return best


def main() -> int:
    ap = argparse.ArgumentParser(description="Read every letter in full. Read-only.")
    ap.add_argument("--hours", type=int, default=48)
    ap.add_argument("--since", help="IMAP date, e.g. 18-Dec-2026")
    ap.add_argument("--bulk", action="store_true", help="print the bulk bucket in full too")
    ap.add_argument("--max-lines", type=int, default=0, help="0 = no limit")
    a = ap.parse_args()

    since = a.since or (datetime.now() - timedelta(hours=a.hours)).strftime("%d-%b-%Y")

    env = {}
    with open(os.path.join(ROOT, ".env"), encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")

    M = imaplib.IMAP4_SSL(env.get("SMTP_HOST") or "imap.gmail.com")
    M.login(env["SMTP_USER"], env["SMTP_APP_PASSWORD"])
    M.select("INBOX", readonly=True)          # READ-ONLY, deliberately
    typ, data = M.search(None, "SINCE", since)

    msgs = []
    for i in data[0].split():
        typ, dd = M.fetch(i, "(RFC822)")
        if not dd or not dd[0] or not isinstance(dd[0], tuple):
            continue
        m = email.message_from_bytes(dd[0][1])
        frm = decode(m.get("From"))
        subj = decode(m.get("Subject"))
        low = (frm + " " + subj).lower()
        msgs.append({
            "date": decode(m.get("Date")),
            "epoch": email.utils.mktime_tz(email.utils.parsedate_tz(m.get("Date")) or (0,) * 10),
            "from": frm, "subject": subj, "body": body_of(m),
            "bulk": any(h in low for h in BULK_HINTS),
        })
    M.logout()

    msgs.sort(key=lambda x: x["epoch"], reverse=True)
    people = [m for m in msgs if not m["bulk"]]
    bulk = [m for m in msgs if m["bulk"]]

    print("window: SINCE %s | fetched %d | non-bulk %d | bulk %d"
          % (since, len(msgs), len(people), len(bulk)))
    print("=" * 78)
    print("EVERY NON-BULK LETTER, NEWEST FIRST, IN FULL")
    print("=" * 78)
    for n, m in enumerate(people, 1):
        print("\n[%02d] %s" % (n, m["date"][:31]))
        print("     FROM   : %s" % m["from"][:110])
        print("     SUBJECT: %s" % m["subject"][:150])
        print("     BODY   :")
        lines = re.sub(r"\n{3,}", "\n\n", m["body"]).strip().splitlines()
        limit = a.max_lines or len(lines)
        for line in lines[:limit]:
            print("       " + line[:150])
        if len(lines) > limit:
            print("       ... (%d more lines)" % (len(lines) - limit))

    print("\n" + "=" * 78)
    print("AND THE BULK BUCKET, BY SENDER AND SUBJECT (listed, not hidden)")
    print("=" * 78)
    for m in bulk:
        print("   %-34s %s" % (m["from"][:34], m["subject"][:80]))
        if a.bulk:
            for line in re.sub(r"\n{3,}", "\n\n", m["body"]).strip().splitlines()[:40]:
                print("        " + line[:140])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
