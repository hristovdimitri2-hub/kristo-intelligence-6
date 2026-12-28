"""What does each published route answer right now?

WHY THIS EXISTS. On 20.12.2026 Sipiteno ran a free audit of this service from buyer behaviour alone and
found the defect that costs most: **two names we advertise return 404.** *A buyer agent that follows our
documentation and gets a 404 does not conclude "two routes are misnamed" — it concludes the seller is
unreliable, and it is right to.*

Their own fix is the one this project already uses: `X402_PATH_ALIASES` carries the words a buyer
searches with, so the advertised name should answer 402 with the right price and the live payTo.
**This is the instrument that says whether it does** — because "we fixed it" and "it answers" are two
different claims, and only the second one can be read from outside.

It prints one line per name: the status, and for a 402 the price the challenge carries. **A 200 where a
402 is expected is a defect too** — a paid route that answers for free is worse than one that 404s.

READ-ONLY: GET requests only. It writes nothing, signs nothing and pays nothing.

    python scripts/route_status.py                       # every name in the list below
    python scripts/route_status.py /api/v1/whale-flow
"""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = "https://kristo-intelligence-api.onrender.com"

#: The advertised names, the working ones they should resolve to, and the free documents.
DEFAULT = [
    "/api/v1/whale-flow",
    "/api/v1/arbitrage-radar",
    "/api/v1/whaleflow",
    "/api/arb/opportunities",
    "/api/v1/whale-alerts",
    "/api/v1/arbitrage-opportunities",
    "/api/v1/verify-seller",
    "/api/v1/receiver-check",
    "/api/v1/demand-census",
]


def price_of(body: str) -> str:
    """The amount out of an x402 challenge, without printing the challenge itself."""
    try:
        payload = json.loads(body)
    except Exception:                                                   # noqa: BLE001
        return ""
    for key in ("accepts", "paymentRequirements"):
        rows = payload.get(key) if isinstance(payload, dict) else None
        if isinstance(rows, list) and rows and isinstance(rows[0], dict):
            row = rows[0]
            amount = row.get("maxAmountRequired") or row.get("amount")
            if amount is not None:
                try:
                    return " price=%.4f USDC" % (int(amount) / 1_000_000)
                except (TypeError, ValueError):
                    return " price=%s" % amount
    return ""


def main() -> int:
    paths = sys.argv[1:] or DEFAULT
    for path in paths:
        url = BASE + path
        request = urllib.request.Request(url, headers={
            "User-Agent": "kristo-intelligence-6/route-status",
            "Accept": "application/json",
        })
        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                body = response.read(40000).decode("utf-8", "replace")
                print("%-34s %s%s" % (path, response.status, price_of(body)))
        except urllib.error.HTTPError as exc:
            body = exc.read(40000).decode("utf-8", "replace")
            note = price_of(body)
            print("%-34s %s%s%s" % (path, exc.code,
                                    "" if exc.code == 402 else "  <- NOT A 402",
                                    note))
        except Exception as exc:                                        # noqa: BLE001
            print("%-34s unreachable: %s" % (path, exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
