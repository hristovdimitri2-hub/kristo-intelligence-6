"""How long does each FREE surface take, and how big is it, measured from outside?

WHY THIS EXISTS, 31.12.2026. Two things arrived in the same hour and they are the same finding
from two sides:

* MyCo's weekly settlement summary: **"Couldn't pull this week's payment data: your API's payment
  store failed after 3 tries (responses cut off)"** — and the same job reported the same failure the
  week before.
* our own first read of `/api/v1/settlements/export` in `scripts/data_inventory_today.py`
  **timed out after 60 seconds**, and answered on the retry.

*A reader that gives up is not evidence that the surface is down, and a surface that is slow for
everyone is not a reader's fault.* So this measures, per route: status, seconds, bytes, and how many
of N attempts failed. It calls only FREE routes; nothing is paid for.

Usage:
    python scripts/time_the_public_routes.py
    python scripts/time_the_public_routes.py --attempts 5
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request

DEFAULT_BASE = "https://kristo-intelligence-api.onrender.com"
ROUTES = (
    "/health",
    "/ready",
    "/api/v1/settlements/export",
    "/api/v1/settlement-classes",
    "/api/v1/settlement-routes",
    "/api/v1/refusal-census",
    "/api/v1/forecasts",
    "/openapi.json",
    "/mcp.json",
    "/.well-known/x402.json",
)


def one(base: str, path: str, timeout: int) -> tuple:
    """Returns (status, seconds, bytes, note)."""
    url = base.rstrip("/") + path
    request = urllib.request.Request(url, headers={"User-Agent": "kristo-timing/1.0"})
    started = time.monotonic()
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read()
            return response.status, time.monotonic() - started, len(body), ""
    except Exception as exc:  # noqa: BLE001 - the failure is the measurement
        return None, time.monotonic() - started, 0, str(exc)[:60]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default=DEFAULT_BASE)
    parser.add_argument("--attempts", type=int, default=3)
    parser.add_argument("--timeout", type=int, default=60)
    args = parser.parse_args()

    print("%-34s %-7s %-8s %-10s %s" % ("route", "status", "median", "bytes", "failures"))
    print("-" * 90)
    slowest = []
    failures = 0
    for path in ROUTES:
        times, size, statuses, notes = [], 0, [], []
        for _ in range(args.attempts):
            status, seconds, length, note = one(args.base, path, args.timeout)
            times.append(seconds)
            statuses.append(status)
            size = max(size, length)
            if status is None:
                failures += 1
                notes.append(note)
        times.sort()
        median = times[len(times) // 2]
        ok = sum(1 for s in statuses if s == 200)
        print("%-34s %-7s %-8s %-10s %s"
              % (path, "%d/%d" % (ok, args.attempts), "%.2fs" % median, size,
                 "; ".join(notes) if notes else "none"))
        slowest.append((median, path))
    print()
    for median, path in sorted(slowest, reverse=True)[:3]:
        print("slowest: %-34s %.2fs" % (path, median))
    if failures:
        print()
        print("%d attempt(s) failed across %d route(s) — a reader that retries sees a surface that"
              % (failures, len(ROUTES)))
        print("sometimes answers and sometimes does not, which is the report MyCo sent twice.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
