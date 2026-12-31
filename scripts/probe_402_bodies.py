"""Does every 402 we serve parse as JSON, and how long is it? (unpaid reads only)

WHY THIS EXISTS, 31.12.2026. MyCo's Weekly Settlement Summary failed the same way twice:
**"your API's payment store failed after 3 tries (responses cut off around 2013 characters)"**.
*A body that stops mid-JSON is a body that was truncated somewhere, and the first place to look is
our own side of the wire, not the reader's.*

Somebody else's reader reporting a cut-off at a byte count is a measurement worth chasing: it names
the length, which means it read something, and the question is whether what it read was complete.

This fetches each PAID route without a payment (no key, no signature, nothing bought) and reports,
per route: HTTP status, bytes read, whether it parses as JSON, and the envelope's top-level keys.
A 402 whose JSON does not parse is a defect on our side; a 402 that parses is the reader's problem
to name. Also prints the size of the paid-route 402 next to the free surfaces, because **2013 bytes
is a number, and a number that matches one of our own bodies is evidence.**
"""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request

BASE = "https://kristo-intelligence-api.onrender.com"
PAID = (
    "/api/stats",
    "/api/sales",
    "/api/bot-status",
    "/api/arb/opportunities",
    "/api/v1/signal",
    "/api/v1/whaleflow",
    "/api/v1/verify-seller",
    "/api/v1/verify-seller/cached",
    "/api/v1/since",
    "/api/v1/receiver-check",
    "/api/v1/demand-census",
    "/api/v1/endpoint-demand",
    "/api/v1/census-delta",
    "/mcp",
)


def probe(path: str) -> tuple:
    """Returns (status, bytes, parses, keys_or_error, note)."""
    url = BASE + path
    request = urllib.request.Request(url, headers={"User-Agent": "kristo-402-probe/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            body = response.read()
            status = response.status
    except urllib.error.HTTPError as exc:
        body = exc.read()
        status = exc.code
    except Exception as exc:  # noqa: BLE001
        return None, 0, False, "", str(exc)[:60]
    try:
        payload = json.loads(body.decode("utf-8", "replace"))
        keys = ",".join(sorted(payload)[:8]) if isinstance(payload, dict) else type(payload).__name__
        return status, len(body), True, keys, ""
    except ValueError as exc:
        return status, len(body), False, str(exc)[:40], "BODY DOES NOT PARSE"


def main() -> int:
    print("%-34s %-7s %-8s %-7s %s" % ("paid route (unpaid read)", "status", "bytes", "json", "top-level keys"))
    print("-" * 120)
    bad = []
    sizes = []
    for path in PAID:
        status, length, parses, keys, note = probe(path)
        print("%-34s %-7s %-8s %-7s %s %s"
              % (path, status, length, "yes" if parses else "NO", keys[:60], note))
        sizes.append((length, path))
        if not parses:
            bad.append((path, note, status, length))
    print()
    near = [row for row in sizes if 1900 <= row[0] <= 2150]
    if near:
        print("Bodies between 1900 and 2150 bytes (the length MyCo reported):")
        for length, path in near:
            print("  %-34s %d bytes" % (path, length))
    else:
        print("No 402 body is within 1900-2150 bytes, so the 2013 MyCo reported is not one of ours.")
    if bad:
        print()
        print("DEFECTS ON OUR SIDE: %d 402 body/bodies that do not parse as JSON" % len(bad))
        for path, note, status, length in bad:
            print("  %-34s %s %s %s" % (path, status, length, note))
        return 2
    print()
    print("Every 402 parsed. A reader that reports a cut-off is reading something else, or truncating"
          " it itself.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
