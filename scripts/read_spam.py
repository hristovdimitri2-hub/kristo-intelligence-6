"""READ THE SPAM FOLDER -- because the first inbound customer this project ever had was in it.

WHY THIS EXISTS AS A SCRIPT. On 19.12.2026 `Pharos x402 <contact@pharoscortex.com>` wrote asking to use
this service as the data provider for a financial-agent micropilot. **It is the first inbound commercial
interest in the project's history** -- every other letter in `docs/OUTREACH_DRAFTS.md` is us writing to
somebody who measures the market. *It arrived in SPAM and was read a day late, and the repository had
no way to read that folder at all: `scripts/inbox_digest.py` opens INBOX and nothing else.*

**So the habit "read the mail" was not enough, because the mail was not in the mailbox the habit read.**
*A rule that says "check the spam folder" is a rule that gets skipped; a script that prints it is not.*

READ-ONLY. It never marks, moves, unmarks or deletes anything. `\\Junk` is Gmail's own flag and this
script does not touch it.

USAGE
    python scripts/read_spam.py                 # the last 7 days
    python scripts/read_spam.py --hours 72
    python scripts/read_spam.py --all           # every message in the folder
    python scripts/read_spam.py --body 1200     # more of each body

WHAT IT REPORTS, and the split is the point: *spam is mostly bulk, and a reader who has to read every
"50% off" would stop reading the folder within a week.* **So it separates the messages that look like a
person, and prints those in full** -- and lists the rest by sender and subject so nothing is hidden.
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

#: Folders Gmail uses for spam, by locale. The account is Spanish, so the working one is `[Gmail]/Spam`.
SPAM_FOLDERS = ["[Gmail]/Spam", "[Gmail]/Junk", "[Gmail]/Correo no deseado", "[Gmail]/Spam"]

#: The same heuristic the digest uses, and it is deliberately SHOWN rather than applied silently --
#: every message it files as bulk is still listed, so a real one that lands there is visible.
BULK_HINTS = ("noreply", "no-reply", "notifications@", "newsletter", "marketing", "linkedin",
              "medium", "olx", "coinbase", "metamask", "arthelper", "microsoft", "mailchimp",
              "substack", "ifttt", "heygen", "vercel", "openrouter", "railway", "composio",
              "make.com", "yoona", "coingecko", "luma-mail", "theresanaiforthat", "sendibm",
              "convertbuilder", "klaviyo", "getresponse", "mlsend", "customer.io", "palmsbet",
              "biolek", "capital.bg", "profesorcbd", "thebigschool", "revolut", "gasstationeshop",
              "amarantbg", "notifier@", "webinar.", "trustpilot", "coursera", "klingai",
              "yogaface", "squarespace", "wix", "shopify", "stripe", "paypal", "binance",
              # MEASURED 19.12.2026, from the spam folder's own contents: seventeen messages in
              # total and SIXTEEN of them from one course vendor under three different display names.
              # *A heuristic that files none of them is a heuristic that prints the same six
              # messages as "looks like a person" every session, which is how a reader stops
              # reading the folder.*
              "lernejoai", "atoms.dev", "lerna", "convertkit", "beehiiv")


def dec(raw) -> str:
    if not raw:
        return ""
    out = []
    for part, enc in email.header.decode_header(raw):
        out.append(part.decode(enc or "utf-8", "replace") if isinstance(part, bytes) else part)
    return "".join(out)


def body_of(msg) -> str:
    best = ""
    for part in (msg.walk() if msg.is_multipart() else [msg]):
        if part.get_content_type() == "text/plain":
            try:
                t = part.get_payload(decode=True).decode("utf-8", "replace")
            except Exception:
                t = str(part.get_payload())
            if len(t) > len(best):
                best = t
    if not best:
        best = re.sub(r"<[^>]+>", " ", str(msg.get_payload()))
    return best


def main() -> int:
    ap = argparse.ArgumentParser(description="Read the spam folder. Read-only.")
    ap.add_argument("--hours", type=int, default=168)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--body", type=int, default=900)
    a = ap.parse_args()

    since = (datetime.now() - timedelta(hours=a.hours)).strftime("%d-%b-%Y")

    env = {}
    with open(os.path.join(ROOT, ".env"), encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")

    # ── IMAP NEEDS AN IMAP HOST, AND THIS READ THE SMTP ONE (fixed 01.01.2027) ──────────────────────
    # *The line below used to be `imaplib.IMAP4_SSL(env.get("SMTP_HOST") or "imap.gmail.com")`, and
    # `.env` sets `SMTP_HOST=smtp.gmail.com` — so the mailbox reader asked the SMTP server for IMAP and
    # died with `socket.gaierror: getaddrinfo failed`, on the one command whose whole purpose is to
    # check that nothing has been filed away where nobody looks.* **A reader that cannot open the folder
    # it exists to open is the same defect as a bounce nobody reads: the failure is inside the tool, and
    # the report it prints on success is worth nothing on the days it cannot run.**
    # `IMAP_HOST` is honoured first so a deployment can point it elsewhere without editing code.
    M = imaplib.IMAP4_SSL(env.get("IMAP_HOST") or "imap.gmail.com")
    M.login(env["SMTP_USER"], env["SMTP_APP_PASSWORD"])

    folder = None
    for f in SPAM_FOLDERS:
        typ, _ = M.select(f, readonly=True)          # READ-ONLY, deliberately
        if typ == "OK":
            folder = f
            break
    if not folder:
        print("could not open a spam folder; tried: %s" % ", ".join(SPAM_FOLDERS))
        M.logout()
        return 2
    print("spam folder: %s   (READ-ONLY: nothing is marked, moved or deleted)\n" % folder)

    typ, data = M.search(None, "ALL") if a.all else M.search(None, "SINCE", since)
    ids = data[0].split()

    msgs = []
    for i in ids:
        typ, dd = M.fetch(i, "(RFC822)")
        if not dd or not dd[0] or not isinstance(dd[0], tuple):
            continue
        m = email.message_from_bytes(dd[0][1])
        frm, subj = dec(m.get("From")), dec(m.get("Subject"))
        low = (frm + " " + subj).lower()
        msgs.append({
            "date": dec(m.get("Date")), "from": frm, "subject": subj, "body": body_of(m),
            "bulk": any(h in low for h in BULK_HINTS),
        })
    M.logout()

    msgs.sort(key=lambda x: x["date"], reverse=True)
    people = [m for m in msgs if not m["bulk"]]

    print("in the window: %d message(s)   looks-like-a-person: %d   bulk: %d"
          % (len(msgs), len(people), len(msgs) - len(people)))

    print("\n" + "=" * 78)
    print("THE ONES THAT LOOK LIKE A PERSON -- printed in full, because these are why the folder is read")
    print("=" * 78)
    if not people:
        print("   none")
    for n, m in enumerate(people, 1):
        print("\n[%02d] %s" % (n, m["date"][:31]))
        print("     FROM   : %s" % m["from"][:110])
        print("     SUBJECT: %s" % m["subject"][:150])
        print("     BODY   :")
        for line in re.sub(r"\n{3,}", "\n\n", m["body"]).strip().splitlines()[:60]:
            print("       " + line[:150])

    print("\n" + "=" * 78)
    print("AND EVERYTHING ELSE IN SPAM, BY SENDER AND SUBJECT (listed, not hidden)")
    print("=" * 78)
    for m in msgs:
        if not m["bulk"]:
            continue
        print("   %-34s %s" % (m["from"][:34], m["subject"][:80]))

    print("\nREMINDER: spam is where the first inbound customer was. A message here is not a message")
    print("that does not matter -- it is a message Gmail guessed at, and the guess is sometimes wrong.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
