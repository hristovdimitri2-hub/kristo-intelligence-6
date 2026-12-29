"""Does this address actually receive mail? Ask the mail server, and send nothing.

Usage:
    python scripts/rcpt_probe.py circle.com support@circle.com developers@circle.com

WHY THIS EXISTS, AND WHY IT IS NOT A SECOND SEND. *A bounce is a fact about a moment,
and the expensive version of learning it is writing a letter first.* On 28.11.2026 this
project learned that `desk@aiagentsarchive.com` — an address published in its own
`security.txt` — was rejected at RCPT by both of its MX hosts, and the way it was
learned was **a server conversation, not another attempt to send**: `MAIL FROM` accepted,
`RCPT TO` refused with `554 5.1.1`, and `DATA` never issued. **Nothing was sent and
nothing was delivered, which is exactly the property that makes this safe to run before
deciding whether a channel exists at all.**

WHAT IT REPORTS, and the distinction matters:

* **`MAIL FROM` accepted + `RCPT TO` accepted** → the server will take mail for that
  address. It is NOT a promise that a human reads it.
* **`RCPT TO` refused (5.x.x)** → the address does not exist or will not accept mail.
  A letter sent to it would bounce, and this tool is why it never gets sent.
* **`4.x.x`** → a temporary refusal (greylisting, rate limit). *Sending now is a coin
  flip, so the tool says so rather than calling it a failure.*
* **Catch-all servers accept everything**, which makes a positive result weak evidence.
  The tool tries to detect that by also probing an address that is almost certainly
  bogus on the same domain: **if the nonsense address is accepted too, every address on
  that domain is accepted and the positive result proves nothing.**
"""
from __future__ import annotations

import argparse
import smtplib
import sys

#: Almost certainly not a real mailbox, used to detect a catch-all.
NONSENSE = "no-such-mailbox-kristo-probe-9f3a@%s"

SEND_FROM = "hristovdimitri2@gmail.com"


def mx_host(domain: str) -> str | None:
    """The domain's own MX, via DNS. Falls back to the domain itself."""
    try:
        import dns.resolver  # type: ignore
        answers = dns.resolver.resolve(domain, "MX")
        best = sorted(((r.preference, str(r.exchange).rstrip(".")) for r in answers))
        if best:
            return best[0][1]
    except Exception:
        pass
    return domain


def probe(host: str, address: str) -> tuple[str, str]:
    """(code_family, reply) for one RCPT TO, with no DATA ever issued."""
    server = smtplib.SMTP(host, 25, timeout=30)
    try:
        server.ehlo("kristo-intelligence-probe")
        server.mail(SEND_FROM)
        code, reply = server.rcpt(address)
    finally:
        try:
            server.quit()
        except Exception:
            pass
    family = "%sxx" % str(code)[0] if code else "none"
    return family, reply.decode("utf-8", "replace") if isinstance(reply, bytes) else str(reply)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("domain")
    parser.add_argument("addresses", nargs="+")
    parser.add_argument("--mx", help="override the MX host")
    args = parser.parse_args()

    host = args.mx or mx_host(args.domain)
    print("domain : %s" % args.domain)
    print("MX     : %s" % host)
    print("probe  : MAIL FROM %s, then RCPT TO only -- DATA is never issued" % SEND_FROM)
    print("")

    # Catch-all detection first, so a positive result can be judged.
    catch_all = False
    try:
        family, reply = probe(host, NONSENSE % args.domain)
        catch_all = family == "2xx"
        print("catch-all probe: %s %s" % (family, reply[:110]))
    except Exception as exc:  # noqa: BLE001
        print("catch-all probe failed (%s) -- treating results as unverified"
              % type(exc).__name__)
    print("")

    results = []
    for address in args.addresses:
        try:
            family, reply = probe(host, address)
        except Exception as exc:  # noqa: BLE001
            family, reply = "error", repr(exc)
        verdict = {"2xx": "ACCEPTS", "4xx": "TEMPORARY", "5xx": "REFUSES",
                   "error": "NO CONNECTION", "none": "NO REPLY"}.get(family, family)
        print("  %-34s %-4s %-13s %s" % (address, family, verdict, reply[:110]))
        results.append((address, family))

    print("")
    if catch_all:
        print("VERDICT: this domain ACCEPTS EVERYTHING (the nonsense address was "
              "accepted), so a 2xx here proves nothing about the mailbox.")
    else:
        good = [a for a, f in results if f == "2xx"]
        print("VERDICT: %d of %d likely real" % (len(good), len(results)))
        print("REMINDER: accepted at RCPT means the server will take it, not that a "
              "human reads it. A 5xx means do not send.")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
