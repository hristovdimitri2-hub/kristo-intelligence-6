"""TASK 2, CORRECTED — the digest arrives by EMAIL, so the builder must not read a mailbox.

WHY THIS FIX, and the CI failure that forced it. The Obols source added on 18.12 read the
digest over IMAP using `SMTP_USER`/`SMTP_APP_PASSWORD` from `.env`. It worked locally and
**failed in CI with `no .env to read the mailbox from`** — because `.env` is gitignored, by
design, and the pulse workflow runs in GitHub Actions.

Three things were wrong with that design, and the third is the worst:

  1. **it made the pulse depend on a credential to build**, when the builder's whole promise is
     that anyone can reproduce it with no install step and no secret;
  2. **it made the daily job fail** on a step that has nothing to do with the market data;
  3. **it read a MAILBOX inside a market document's builder** — a credential-using side effect
     in the one script that is supposed to be a read-only observer of public pages.

THE RIGHT SHAPE: a digest that ARRIVES by email is DATA, not a live source. So it is fetched
once, by a small script whose job is exactly that, written to `docs/OBOLS_DIGEST.json`, and
COMMITTED. The pulse reads the committed file like every other source reads a public page —
except this one reads a file in its own repository, which is stated in its `method`.

**This is also more honest for a daily document:** an email that arrived on the 17th is a
dated artifact, and an artifact with a date is what the pulse's attribution rule wants.
"""
import io
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "OBOLS_DIGEST.json")


def main() -> int:
    import email as _email
    import imaplib

    env = {}
    with open(os.path.join(ROOT, ".env"), encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")

    M = imaplib.IMAP4_SSL(env.get("SMTP_HOST") or "imap.gmail.com")
    M.login(env["SMTP_USER"], env["SMTP_APP_PASSWORD"])
    M.select("INBOX", readonly=True)          # READ-ONLY: never mark, move or delete
    typ, data = M.search(None, "SINCE", "01-Dec-2026")

    body, date, subject = None, None, None
    for i in reversed(data[0].split()):
        typ, dd = M.fetch(i, "(RFC822)")
        if not dd or not dd[0]:
            continue
        msg = _email.message_from_bytes(dd[0][1])
        if "obols demand digest" not in str(msg.get("Subject", "")).lower():
            continue
        date, subject = str(msg.get("Date")), str(msg.get("Subject"))
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":
                    body = part.get_payload(decode=True).decode("utf-8", "replace")
                    break
        else:
            body = msg.get_payload(decode=True).decode("utf-8", "replace")
        break
    M.logout()

    if not body:
        raise SystemExit("no Obols Demand Digest found in the mailbox")

    rows = re.findall(r"^\s*(\d+)\.\s+(.+?)\s{2,}(\d+)\s+payers/30d\s+~\s+(\d+)\s+calls/payer",
                      body, re.M)
    header = re.search(r"Obols Demand Digest\s*[—-]\s*(\d{4}-\d{2}-\d{2})", body)

    doc = {
        "schema_version": "1.0",
        "what_this_is": (
            "The Obols Demand Digest, captured from the project mailbox and COMMITTED, because "
            "it arrives by email and a document that must be reproducible cannot read a mailbox "
            "at build time."),
        "digest_date": header.group(1) if header else None,
        "received": date,
        "email_subject": subject,
        "source_url": "https://shop.obols.net/feed (delivered by email)",
        "captured_by": "scripts/fetch_obols_digest.py",
        "captured_at": __import__("datetime").datetime.now(
            __import__("datetime").timezone.utc).isoformat(),
        "method": (
            "read READ-ONLY from the project mailbox over IMAP by a separate capture script; "
            "the pulse reads THIS FILE, never a mailbox, so the pulse needs no credential"),
        "rows_parsed": len(rows),
        "top_25": [{"rank": int(r), "category": n.strip(), "payers_30d": int(p),
                    "calls_per_payer": int(c)} for r, n, p, c in rows],
        "raw_excerpt": body[:4000],
    }
    if not rows:
        raise SystemExit("digest found but no rows parsed -- the format may have changed")

    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(doc, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    print("wrote %s: %d rows, digest %s" % (os.path.relpath(OUT, ROOT), len(rows),
                                            doc["digest_date"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
