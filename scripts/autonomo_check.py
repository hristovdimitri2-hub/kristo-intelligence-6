"""Our Autonomo card, and the two numbers it publishes about us: payers and calls.

WHY THESE TWO NUMBERS. Autonomo ranks by "the APIs that most wallets paid come first — test calls and fees
don't count", so `payers30d` is a third party's count of wallets that paid US, with their own canary rule
applied. `calls30d` is its volume figure. **Both are published about this service, and neither was known
here.** *A demand number somebody else computes is the only kind that can be quoted against us.*

READ-ONLY, no key, no payment.
"""
from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = "https://autonomo.fun"
UA = {"User-Agent": "kristo-read-only", "Accept": "application/json"}


def get(path, **params):
    url = BASE + path + ("?" + urllib.parse.urlencode(params) if params else "")
    last = None
    for _ in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA),
                                        timeout=90) as r:
                return r.status, json.loads(r.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            try:
                return e.code, json.loads(e.read().decode("utf-8", "replace"))
            except Exception:  # noqa: BLE001
                return e.code, {}
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(3)
    return None, {"transport": type(last).__name__}


def rows(payload):
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for source in (payload, payload.get("data") if isinstance(payload.get("data"), dict) else {}):
            for key in ("projects", "items", "results", "endpoints"):
                if isinstance(source.get(key), list):
                    return source[key]
    return []


print("== our card at /api/v1/projects/kristo-intelligence")
status, card = get("/api/v1/projects/kristo-intelligence")
body = card.get("data") if isinstance(card, dict) and "data" in card else card
if isinstance(body, dict):
    for key in sorted(body):
        value = body[key]
        if key in ("endpoints", "projects"):
            print("   %-14s %d item(s)" % (key, len(value) if hasattr(value, "__len__") else 0))
        else:
            print("   %-14s %s" % (key, json.dumps(value, ensure_ascii=False)[:220]))
    endpoints = body.get("endpoints") or []
    print("\n   first endpoints:")
    for item in endpoints[:8]:
        if isinstance(item, dict):
            print("      %-52s %-9s %s"
                  % (str(item.get("url") or item.get("path"))[:52],
                     item.get("minPriceUsd") or item.get("price") or item.get("amount"),
                     str(item.get("name"))[:40]))
    print("   total endpoints listed: %d" % len(endpoints))
else:
    print("   unexpected shape: %s" % json.dumps(card, ensure_ascii=False)[:400])

print("\n== their feedback endpoint for us")
status, feedback = get("/api/v1/feedback", api="kristo-intelligence")
print("   status=%s  %s" % (status, json.dumps(feedback, ensure_ascii=False)[:400]))

print("\n== other rows of ours, found by host scan")
status, payload = get("/api/v1/projects", limit=100, sort="payers")
ours = [r for r in rows(payload) if "onrender" in json.dumps(r).lower()]
for row in ours:
    print("   %-34s payers30d=%-5s calls30d=%-7s endpoints=%-5s min=%s"
          % (str(row.get("name"))[:34], row.get("payers30d"), row.get("calls30d"),
             row.get("endpointCount"), row.get("minPriceUsd")))
