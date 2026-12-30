"""Restart the Render web service, then wait until its ledger routes answer again.

WHY THIS EXISTS AS A TOOL RATHER THAN AS A ONE-OFF. On 30.12.2026 the three ledger
surfaces answered `503 ledger_unreadable` twice — 14:16Z for about fifteen minutes, and
again from 18:57Z — while `/health`, `/ready`, every paid route and `/api/dashboard/data`
stayed healthy. **The `cause` field added after the first outage named the second one:
`TimeoutError`, which the store raises when its ONE shared Postgres link stays busy past
`PG_LOCK_WAIT_SECONDS`.** A stalled holder never clears itself, so the operational action
is a restart, and doing it by hand a second time is how a fix becomes folklore.

The key is read from `secrets/render_api_key.txt` and is never printed.

    python scripts/restart_service.py --wait
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
KEY = (ROOT / "secrets" / "render_api_key.txt").read_text(encoding="utf-8").strip()
SERVICE = "srv-d9maroe7bikc73adkaug"
API = "https://api.render.com/v1"
PUBLIC = "https://kristo-intelligence-api.onrender.com"
LEDGER_PATHS = ("/api/v1/settlements/export", "/api/v1/settlement-classes",
                "/api/v1/settlement-routes")


def call(method: str, path: str, payload: dict | None = None):
    body = json.dumps(payload).encode() if payload is not None else None
    request = urllib.request.Request(API + path, data=body, method=method, headers={
        "Authorization": "Bearer " + KEY,
        "Accept": "application/json",
        "Content-Type": "application/json",
        "User-Agent": "kristo-operator"})
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            text = response.read().decode("utf-8", "replace")
            return response.status, (json.loads(text) if text.strip() else {})
    except urllib.error.HTTPError as exc:
        text = exc.read().decode("utf-8", "replace")
        try:
            return exc.code, json.loads(text)
        except Exception:  # noqa: BLE001
            return exc.code, {"raw": text[:300]}


def ledger_states() -> dict:
    states = {}
    for path in LEDGER_PATHS:
        request = urllib.request.Request(PUBLIC + path, headers={"User-Agent": "kristo-operator"})
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                states[path] = response.status
        except urllib.error.HTTPError as exc:
            cause = ""
            try:
                cause = json.loads(exc.read()).get("cause", "")
            except Exception:  # noqa: BLE001
                pass
            states[path] = "%s %s" % (exc.code, cause)
        except Exception as exc:  # noqa: BLE001
            states[path] = type(exc).__name__
    return states


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    parser = argparse.ArgumentParser()
    parser.add_argument("--wait", action="store_true", help="poll until every ledger route reads")
    parser.add_argument("--minutes", type=float, default=8.0)
    args = parser.parse_args()

    print("== before")
    for path, state in ledger_states().items():
        print("   %-32s %s" % (path, state))

    status, body = call("POST", "/services/%s/restart" % SERVICE)
    print("\n== POST /services/%s/restart -> HTTP %s" % (SERVICE, status))
    if status >= 300:
        print("   %s" % json.dumps(body)[:300])
        return 1

    if not args.wait:
        return 0
    deadline = time.time() + args.minutes * 60
    while time.time() < deadline:
        time.sleep(30)
        states = ledger_states()
        readable = [path for path, state in states.items() if state == 200]
        print("   %s  %s" % (time.strftime("%H:%M:%SZ", time.gmtime()),
                             ", ".join("%s=%s" % (p.rsplit("/", 1)[-1], s)
                                       for p, s in states.items())))
        if len(readable) == len(LEDGER_PATHS):
            print("\nALL LEDGER ROUTES READ")
            return 0
    print("\nSTILL NOT READING after %.0f minutes" % args.minutes)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
