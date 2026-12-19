"""READ THE SENT FOLDER, because the script's "sent" is not delivery.

THE INSTRUCTION, verbatim: *"After sending, read the Sent folder -- the script's 'sent' means the
server accepted it, which is not the same as delivered. `[Gmail]/Enviados` is the folder; it is
Spanish."*

So this looks in the Sent folder for what we just sent, and reports whether it is there and WHO it
went to. **It cannot report delivery** -- only a reply or an absence of a bounce can -- so it says
exactly what it checked.
"""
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

typ, data = M.search(None, "SINCE", "19-Dec-2026")
ids = data[0].split()
print("messages in it since 19 Dec: %d\n" % len(ids))
for i in reversed(ids):
    typ, dd = M.fetch(i, "(RFC822.HEADER)")
    if not dd or not dd[0]:
        continue
    m = email.message_from_bytes(dd[0][1])
    to = dec(m.get("To"))
    subj = dec(m.get("Subject"))
    date = dec(m.get("Date"))
    if "sipiteno" in (to + subj).lower() or "twenty" in subj.lower():
        print("   %s" % date[:31])
        print("      To     : %s" % to[:90])
        print("      Subject: %s" % subj[:100])
M.logout()

print("\nWHAT THIS PROVES AND WHAT IT DOES NOT:")
print("   proven    : the message exists in the account's own Sent folder, with that recipient")
print("   NOT proven: delivery. Only a reply, or the absence of a bounce, shows that.")
print("   and check the bounce bucket separately -- agent@sipiteno.com bounced on 19.12 with")
print("   550 5.1.1, so an address on this domain can send and not receive.")
