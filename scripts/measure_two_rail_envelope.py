"""Measure a two-entry `accepts[]` envelope: header size, agreement, one call per route.

Written 30.12.2026 for the question a public post asks — *"Who has tested one endpoint serving both
entries unpaid?"* — and it answers it with numbers from OUR service, which has published two rails since
last night (`eip155:8453` and `eip155:5042`).

WHY HEADER SIZE IS A REAL RISK AND NOT TRIVIA. The challenge travels twice: as a JSON body and as a
base64 `PAYMENT-REQUIRED` header. **Adding a rail grows the header and not the body's structure**, and an
HTTP header has limits — proxies, CDNs and servers cap them (8 KB is a common ceiling). *A service that
adds a third rail and crosses that line breaks every client at once, and the failure appears as a
truncated challenge rather than as a sizing error.*

READ-ONLY AND FREE: every call is unpaid, so nothing is spent and nothing is claimed.
"""
from __future__ import annotations

import base64
import json
import sys
import urllib.error
import urllib.request

BASE = "https://kristo-intelligence-api.onrender.com"
UA = {"User-Agent": "kristo-read-only-measure"}


def get(url):
    """(status, body, headers), retrying a transport failure rather than reporting it.

    *A cold Render instance answers the first request of a deploy slowly or not at all, and a measurement
    tool that reports that as a result is measuring the platform rather than the envelope.* The retry is
    three attempts with a pause, and an unresolvable failure still comes back as `None` so this can never
    be mistaken for a 402.
    """
    import time
    last = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA),
                                        timeout=90) as r:
                return r.status, r.read().decode("utf-8", "replace"), dict(r.headers)
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace"), dict(e.headers)
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(3 * (attempt + 1))
    print("  ! %s -> %s" % (url, type(last).__name__))
    return None, "", {}


def main() -> int:
    status, body, _ = get(BASE + "/.well-known/x402")
    card = json.loads(body)
    paths = [e["url"].replace(BASE, "") for e in (card.get("endpoints") or [])]

    print("%-34s %-6s %-4s %-9s %-9s %s" % ("route", "http", "rail", "hdr chars", "body chars", "agree"))
    sizes = []
    for path in paths:
        st, raw, headers = get(BASE + path)
        raw_header = headers.get("PAYMENT-REQUIRED") or headers.get("payment-required") or ""
        rails = 0
        agree = "-"
        if st == 402:
            doc = json.loads(raw)
            rails = len(doc.get("accepts") or [])
            try:
                pad = "=" * (-len(raw_header) % 4)
                decoded = json.loads(base64.b64decode(raw_header + pad).decode("utf-8", "replace"))
                agree = "yes" if decoded.get("accepts") == doc.get("accepts") else "NO"
            except Exception:
                agree = "unreadable"
        sizes.append((len(raw_header), path, rails, agree))
        print("%-34s %-6s %-4s %-9s %-9s %s"
              % (path, st, rails, len(raw_header), len(raw), agree))

    sizes.sort(reverse=True)
    biggest = sizes[0] if sizes else (0, "-", 0, "-")
    print("")
    print("routes measured      : %d" % len(sizes))
    print("largest header       : %d chars on %s (%d rail(s))"
          % (biggest[0], biggest[1], biggest[2]))
    print("base64 expands 4/3   : a %d-char header is ~%d bytes of JSON"
          % (biggest[0], int(biggest[0] * 3 / 4)))
    print("against an 8 KB cap  : %.1f%% used"
          % (100.0 * biggest[0] * 3 / 4 / 8192))
    print("")
    print("LIMIT: this measures ONE service with TWO rails, both in atomic units on EVM chains. It says "
          "nothing about a rail that quotes dollars and an iso4217 asset, which is the other half of the "
          "question that was asked.")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
