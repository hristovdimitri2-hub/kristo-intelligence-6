"""Send a draft from docs/OUTREACH_DRAFTS.md, exactly as written there.

The body is extracted from the draft itself, so what is sent cannot drift from
what is documented. The recipient is never hardcoded: it is passed on the
command line, so an address chosen at send time is visible at send time.
Secrets are read from .env and never printed.

    python send_draft.py --section N --to someone@example.com            # dry run
    python send_draft.py --section N --to someone@example.com --send

A section is named by its letter. `--section O` matches the heading
`## O. ...` and takes everything up to the next `## ` heading. `--cc` may be
given more than once, which is how a person's address and the published
company inbox are both reached without choosing between them.

WHAT "sent" MEANS, AND WHAT IT DOES NOT. `smtplib.send_message` reports only that
the outgoing server ACCEPTED the message. A rejection at the far end arrives later
as a bounce, in a different mailbox, from a different sender — so a green "sent to
…" line is not evidence of delivery. That gap cost five messages on 25.11.2026:
every reply to `ernest@nolimbsfighting.com` was accepted here and rejected there
("554 5.7.1 : Recipient address rejected: user … does not exist"), and the
conversation carried on without them. **`python scripts/inbox_digest.py --hours 24` reads the
mailbox back over IMAP and prints a `BOUNCES` line** — run it after any batch of outreach, and
add anything that bounced to `BOUNCED` below. *The remedy printed by this script used to name
`_tools/check_mail_delivery.py`, which does not exist anywhere in this repository; a printed
remedy that cannot be followed is worse than no remedy, so it now names the command that runs.*
"""
import argparse
import os
import re
import smtplib
import sys
from email.message import EmailMessage

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DRAFT = os.path.join(REPO, "docs", "OUTREACH_DRAFTS.md")
ENV = os.path.join(REPO, ".env")

#: Addresses that are known to reject mail, with the reason and the replacement.
#: Checked before anything is sent, because a bounce is invisible from here.
BOUNCED = {
    "ernest@nolimbsfighting.com": (
        "554 5.7.1 Recipient address rejected: user ernest@nolimbsfighting.com "
        "does not exist (measured 24-25.11.2026, 7 bounces). He writes from "
        "ernest-earnordie@agentmail.to and replies there; send to that."),
}


def load_env(path):
    env = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def extract(path, section):
    """Return (subject, body, intended_recipients) for the named draft section."""
    with open(path, encoding="utf-8") as fh:
        text = fh.read()

    # ── A SECTION CODE MUST NAME EXACTLY ONE LETTER ─────────────────────────────
    #
    # ADDED 19.12.2026 AFTER A MIS-SEND, and this is the defect rather than the habit. **A letter
    # written for `sales@sipiteno.com` -- containing our twenty-row reconciliation with them and
    # their half of a joint note that is not published -- was sent to `contact@pharoscortex.com`,
    # because `--section BX` resolved to that heading and nothing checked whose letter it was.**
    #
    # THE CAUSE, measured: a TASK FILE RESERVED THE CODE `BX` FOR A PHAROS REPLY THAT WAS NEVER
    # WRITTEN to this file. `extract` took the first `^## BX.` -- the Sipiteno letter -- and the send
    # went through. *The tool resolved a name to the wrong letter and said nothing.*
    #
    # So the paragraph below is not a nicety: **two headings with one code, or a code a task file
    # mentions but the file does not hold, are both how a letter reaches the wrong party.**
    headings = re.findall(r"^## (%s)\.\s*(.*)$" % re.escape(section), text, re.M)
    if not headings:
        raise SystemExit(
            "no heading '## %s.' in %s\n"
            "  -> if a TASK FILE names a section that this file does not hold, the section was never\n"
            "     written. Write it before sending; do not send an older section with the same code."
            % (section, path))
    if len(headings) > 1:
        raise SystemExit(
            "section %s appears %d times in %s -- refusing, because one code must name one letter:\n%s"
            % (section, len(headings), path,
               "\n".join("  ## %s. %s" % (a, b[:70]) for a, b in headings)))

    heading = re.search(r"^## %s\." % re.escape(section), text, re.M)
    start = heading.start()
    following = text.find("\n## ", start + 1)
    chunk = text[start:following if following != -1 else len(text)]

    subj = re.search(r"\*\*Subject:\*\*\s*`([^`]+)`", chunk)
    if not subj:
        raise SystemExit("no **Subject:** line in section %s" % section)
    body = re.search(r"```\n(.*?)\n```", chunk, re.S)
    if not body:
        raise SystemExit("no fenced body in section %s" % section)

    # Every address the section itself says it is for. `**To:** \`a@b\`` may name several.
    to_line = re.search(r"\*\*To:\*\*\s*(.+)$", chunk, re.M)
    recipients = []
    if to_line:
        recipients = [a.strip().strip("`*_") .lower()
                      for a in re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
                                          to_line.group(1))]
    return subj.group(1), body.group(1), recipients


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--section", required=True,
                    help="draft letter as it appears in '## <letter>.'")
    ap.add_argument("--to", required=True, help="recipient address")
    ap.add_argument("--cc", action="append", default=[],
                    help="carbon copy; may be repeated")
    ap.add_argument("--send", action="store_true", help="actually send")
    ap.add_argument("--allow-recipient-mismatch", action="store_true",
                    help=("send even when the section's own **To:** line names a different address. "
                          "DELIBERATELY AWKWARD: this overrode a real mis-send on 19.12.2026."))
    args = ap.parse_args()

    subject, body, intended = extract(DRAFT, args.section)

    # ── AND THE SECTION MUST BE FOR THE ADDRESS ON THE COMMAND LINE ─────────────
    #
    # The check that would have stopped the 19.12 mis-send dead. *The Sipiteno letter's own `**To:**`
    # line said `sales@sipiteno.com`; the command said `--to contact@pharoscortex.com`; the tool sent
    # it anyway.* **A tool that is told two contradictory things and picks one silently is the
    # defect, not the operator.**
    #
    # It refuses rather than warns, because a warning printed above a body that is then sent is a
    # warning nobody reads. Use `--allow-recipient-mismatch` to override -- *and the flag exists so
    # that overriding is a visible, typed decision rather than the default.*
    if intended and args.to.strip().lower() not in intended and not args.allow_recipient_mismatch:
        raise SystemExit(
            "refusing: section %s says it is for %s, but --to is %s.\n"
            "  -> either the section code names a different letter than you think, or you are\n"
            "     sending somebody else's letter. Check '## %s.' in %s.\n"
            "  -> if the mismatch is deliberate, pass --allow-recipient-mismatch."
            % (args.section, ", ".join(intended), args.to, args.section, DRAFT))

    for address in [args.to] + list(args.cc):
        reason = BOUNCED.get(address.strip().lower())
        if reason:
            raise SystemExit(
                "refusing to send to %s — this address is known to reject mail:\n  %s"
                % (address, reason))

    print("to:      %s" % args.to)
    if args.cc:
        print("cc:      %s" % ", ".join(args.cc))
    print("subject: %s" % subject)
    print("chars:   %d" % len(body))

    # Build the real message even on a dry run, so what is printed in the
    # header dump is what smtplib would put on the wire.
    msg = EmailMessage()
    msg["From"] = "draft@localhost"
    msg["To"] = args.to
    if args.cc:
        msg["Cc"] = ", ".join(args.cc)
    msg["Subject"] = subject
    msg.set_content(body, charset="utf-8")

    print("-" * 70)
    print(body)
    print("-" * 70)

    if not args.send:
        raw = msg.as_bytes().decode("utf-8", "replace")
        print("--- encoded headers as they would go on the wire ---")
        print(raw.split("\n\n", 1)[0])
        print("dry run: nothing sent.")
        return 0

    env = load_env(ENV)
    user = env.get("SMTP_USER", "")
    password = env.get("SMTP_APP_PASSWORD", "")
    if not user or not password:
        raise SystemExit("SMTP_USER / SMTP_APP_PASSWORD missing from .env")

    msg.replace_header("From", user)

    with smtplib.SMTP(env.get("SMTP_HOST") or "smtp.gmail.com",
                      int(env.get("SMTP_PORT") or 587), timeout=45) as s:
        s.starttls()
        s.login(user, password)
        s.send_message(msg)
    print("sent to %s as %s" % (", ".join([args.to] + args.cc), user))
    print("NOTE: the server accepted it; that is not proof of delivery. A rejection "
          "at the far end arrives later as a bounce — read the mailbox back with "
          "`python scripts/inbox_digest.py --hours 24` (its BOUNCES line) before "
          "trusting this one.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
