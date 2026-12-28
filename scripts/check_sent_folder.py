"""READ THE SENT FOLDER, because the script's "sent" is not delivery.

THE INSTRUCTION, verbatim: *"After sending, read the Sent folder -- the script's 'sent' means the
server accepted it, which is not the same as delivered. `[Gmail]/Enviados` is the folder; it is
Spanish."*

So this looks in the Sent folder for what we just sent, and reports whether it is there and WHO it
went to. **It cannot report delivery** -- only a reply or an absence of a bounce can -- so it says
exactly what it checked.

ADDED 28.12.2026 -- THE FILTER WAS THE DEFECT. This script asked for the Glama letter and printed
`(no output)`, and that looked like evidence the letter was never sent. It was not: line 65 of the
first version read `if "sipiteno" in (to + subj).lower() or "twenty" in subj.lower()`, so **the
script examined every message and printed only the two it had been written for.** *A tool that
silently narrows its own output to a subset, and then says nothing, is indistinguishable from a
tool that found nothing -- the same defect as a guard that never refuses.*

So the filter is now `--match` and it is **printed**, and with no `--match` the script lists
everything it found instead of hiding it. Ask a narrow question, get told how narrow it was.

    python check_sent_folder.py --match glama            # every message, To or Subject, matching
    python check_sent_folder.py --since 25-Dec-2026
"""
import argparse
import email
import email.header
import imaplib
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
env = {}
with open(os.path.join(ROOT, ".env"), encoding="utf-8") as fh:
    for line in fh:
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")


def dec(raw):
    if not raw:
        return ""
    out = []
    for part, enc in email.header.decode_header(raw):
        out.append(part.decode(enc or "utf-8", "replace") if isinstance(part, bytes) else part)
    return "".join(out)


ap = argparse.ArgumentParser(description=__doc__,
                             formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--match", action="append", default=[],
                help=("substring to look for in To, Cc or Subject; may be repeated. "
                      "Without it every message is listed."))
ap.add_argument("--since", default="19-Dec-2026",
                help="IMAP SINCE date, e.g. 25-Dec-2026. Default: %(default)s")
ARGS = ap.parse_args()
MATCH = [t.strip().lower() for t in ARGS.match if t.strip()]
SINCE = ARGS.since

M = imaplib.IMAP4_SSL(env.get("SMTP_HOST") or "imap.gmail.com")
M.login(env["SMTP_USER"], env["SMTP_APP_PASSWORD"])

# The account is Spanish, so the Sent folder is "[Gmail]/Enviados" and not "[Gmail]/Sent Mail".
FOLDERS = ["[Gmail]/Enviados", "[Gmail]/Sent Mail"]
found = None
for folder in FOLDERS:
    typ, _ = M.select(folder, readonly=True)
    if typ == "OK":
        found = folder
        break
if not found:
    print("could not open a Sent folder; tried: %s" % ", ".join(FOLDERS))
    raise SystemExit(1)
print("Sent folder: %s" % found)

typ, data = M.search(None, "SINCE", SINCE)
ids = data[0].split()
print("messages in it since %s: %d" % (SINCE, len(ids)))
if MATCH:
    print("showing only those whose To/Cc/Subject contains: %s" % ", ".join(MATCH))
    print("** THAT FILTER IS WHY A MISSING LINE IS NOT PROOF THE LETTER WAS NEVER SENT. **")
else:
    print("no --match given, so every message found is listed below.")
print()

shown = 0
for i in reversed(ids):
    typ, dd = M.fetch(i, "(RFC822.HEADER)")
    if not dd or not dd[0]:
        continue
    m = email.message_from_bytes(dd[0][1])
    to = dec(m.get("To"))
    subj = dec(m.get("Subject"))
    date = dec(m.get("Date"))
    cc = dec(m.get("Cc"))
    hay = (to + cc + subj).lower()
    if MATCH and not any(term in hay for term in MATCH):
        continue
    shown += 1
    print("   %s" % date[:31])
    print("      To     : %s" % to[:90])
    if cc:
        print("      Cc     : %s" % cc[:90])
    print("      Subject: %s" % subj[:100])
if shown == 0:
    print("   (nothing matched)")
print("\nlisted %d of %d messages." % (shown, len(ids)))
M.logout()

print("\nWHAT THIS PROVES AND WHAT IT DOES NOT:")
print("   proven    : the message exists in the account's own Sent folder, with that recipient")
print("   NOT proven: delivery. Only a reply, or the absence of a bounce, shows that.")
print("   and check the bounce bucket separately -- agent@sipiteno.com bounced on 19.12 with")
print("   550 5.1.1, so an address on this domain can send and not receive.")
