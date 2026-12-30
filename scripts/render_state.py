"""What does Render say about our service right now? Deploys, status, and any log surface.

WHY: the three ledger surfaces began answering 503 minutes after a deploy, while every paid route and
/health stayed healthy. *That pattern has two candidate causes — the store, or the deploy — and guessing
between them is what this project does not do.* The Render API key in `secrets/` is the instrument.
Never prints the key.
"""
from __future__ import annotations

import json
import pathlib
import sys
import time
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = pathlib.Path(__file__).resolve().parents[1]
KEY = (ROOT / "secrets" / "render_api_key.txt").read_text(encoding="utf-8").strip()
SERVICE = "srv-d9maroe7bikc73adkaug"
API = "https://api.render.com/v1"


def call(path, params=None):
    url = API + path + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, headers={
        "Authorization": "Bearer " + KEY,
        "Accept": "application/json",
        "User-Agent": "kristo-read-only"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode("utf-8", "replace"))
        except Exception:  # noqa: BLE001
            return e.code, {"raw": e.read().decode("utf-8", "replace")[:300]}


import urllib.parse  # noqa: E402  (used by call)

print("== service")
status, service = call("/services/%s" % SERVICE)
if isinstance(service, dict):
    for key in ("name", "type", "suspended", "autoDeploy", "serviceDetails"):
        value = service.get(key)
        if key == "serviceDetails" and isinstance(value, dict):
            value = {k: value.get(k) for k in ("env", "plan", "region", "url",
                                               "healthCheckPath")}
        print("   %-16s %s" % (key, json.dumps(value, ensure_ascii=False)[:220]))
else:
    print("   HTTP %s %s" % (status, service))

print("\n== last deploys")
status, deploys = call("/services/%s/deploys" % SERVICE, {"limit": 6})
rows = deploys if isinstance(deploys, list) else []
for entry in rows:
    deploy = entry.get("deploy") if isinstance(entry, dict) and "deploy" in entry else entry
    if not isinstance(deploy, dict):
        continue
    commit = (deploy.get("commit") or {})
    print("   %-26s %-10s %-9s %s"
          % (str(deploy.get("id"))[:26], deploy.get("status"),
             (commit.get("id") or "")[:7], str(deploy.get("finishedAt") or deploy.get("createdAt"))[:19]))
    if deploy.get("status") not in ("live", "build_failed", "deactivated"):
        print("        detail: %s" % json.dumps(deploy.get("statusReason") or {})[:200])

print("\n== log surfaces this key can reach")
for path, params in (("/services/%s/logs" % SERVICE, {"limit": 5}),
                     ("/services/%s/events" % SERVICE, {"limit": 6})):
    status, body = call(path, params)
    print("   %-34s HTTP %s  %s" % (path, status, json.dumps(body, ensure_ascii=False)[:220]))

print("\n== the service's own read path, from outside")
UA = {"User-Agent": "kristo-read-only"}
for path in ("/ready", "/health", "/api/v1/settlements/export"):
    try:
        with urllib.request.urlopen(urllib.request.Request(
                "https://kristo-intelligence-api.onrender.com" + path, headers=UA),
                timeout=60) as r:
            print("   %-30s HTTP %s" % (path, r.status))
    except urllib.error.HTTPError as e:
        print("   %-30s HTTP %s  %s" % (path, e.code, e.read().decode()[:110]))
    except Exception as exc:  # noqa: BLE001
        print("   %-30s %s" % (path, type(exc).__name__))
