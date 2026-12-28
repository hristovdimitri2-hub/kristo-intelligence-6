"""Does our own MCP manifest name everything we sell?

WHY THIS EXISTS. On 28.12.2026 an audit of our outgoing claims found the defect this project spends its
time finding in other people's work, in our own house: **the manifest and the price map disagree about
the catalogue.** `OPEN_TASKS.md` asserted the manifest "has named nine routes since 26.11" while the
live bytes named a different set, and the array inside it is hand-written — *so a route promoted into
the paid surface does not appear there by itself.*

WHAT IT COMPARES, in the only three places the truth can come from:
  1. `X402_PAID_ENDPOINTS` — what the paywall actually charges for (source);
  2. the manifest the LOCAL app serves (source, rendered);
  3. the manifest PRODUCTION serves (what a buyer reads today).

*A source that agrees with itself and not with what is deployed is still a defect a buyer meets*, which
is why the third reading is here and not left to a deploy log.

READ-ONLY. It fetches one public document and renders one locally; it charges nothing.

    python scripts/manifest_vs_catalogue.py
"""
from __future__ import annotations

import json
import sys
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, ".")

LIVE = "https://kristo-intelligence-api.onrender.com/api/mcp/manifest"


def paths_in(document: dict) -> tuple[set, set]:
    """The paths the manifest names, split into the ones it charges for and the free ones.

    An alias is charged (the price is resolved from the route it fronts), so it belongs on the paid
    side — *and it is counted separately here only because the manifest carries it in its own array,
    the same shape `/.well-known/x402` uses so one product is not counted twice.*
    """
    endpoints = document.get("endpoints") or {}
    rows = endpoints.get("available") or []
    paid = {row.get("path") for row in rows if row.get("cost_usdc")}
    free = {row.get("path") for row in rows if not row.get("cost_usdc")}
    base = endpoints.get("base_url") or ""
    for row in (endpoints.get("aliases") or document.get("aliases") or []):
        url = row.get("url") or ""
        paid.add(url[len(base):] if base and url.startswith(base) else url)
    return paid, free


def main() -> int:
    import main as app_module
    app_module._free_tier_usage.clear()
    client = app_module.app.test_client()
    local = client.get("/api/mcp/manifest").get_json()

    with urllib.request.urlopen(urllib.request.Request(
            LIVE, headers={"User-Agent": "kristo-intelligence-6/manifest-check"}), timeout=45) as resp:
        live = json.loads(resp.read().decode("utf-8", "replace"))

    charged = set(app_module.X402_PAID_ENDPOINTS)
    local_paid, local_free = paths_in(local)
    live_paid, live_free = paths_in(live)

    print("charged by the paywall           %2d" % len(charged))
    print("named by the LOCAL manifest      %2d paid, %d free" % (len(local_paid), len(local_free)))
    print("named by the LIVE manifest       %2d paid, %d free" % (len(live_paid), len(live_free)))
    print()
    for label, found in (("LOCAL", local_paid), ("LIVE", live_paid)):
        missing = sorted(charged - found)
        extra = sorted(found - charged)
        print("%s manifest: charges %d of %d" % (label, len(charged & found), len(charged)))
        if missing:
            print("   MISSING from it: %s" % ", ".join(missing))
        if extra:
            print("   claims a price for, but not charged: %s" % ", ".join(extra))
    stale = sorted(live_paid ^ local_paid)
    if stale:
        print()
        print("SOURCE AND PRODUCTION DISAGREE on: %s" % ", ".join(stale))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
