"""Ad-hoc: are we already in the OFFICIAL MCP Registry, and what does it hold?

WHY THIS EXISTS. Glama's own "Hosted endpoint" form says, in its blue note:

    "Publishing to the official MCP Registry? Skip this form: Glama imports Registry endpoints
     hourly, and you can claim the listing after."

**That is a third door to a Glama servers listing, and it is the only one of the three that does not
require winning an argument with a reviewer or resubmitting against a written instruction not to.**
Whether it is open depends on whether the official registry holds our server -- so this measures that
instead of assuming it.

Read-only against public endpoints.
"""
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
UA = {"User-Agent": "kristo-intelligence-6/1.0", "Accept": "application/json"}

CANDIDATES = [
    ("registry search: kristo",
     "https://registry.modelcontextprotocol.io/v0/servers?search=kristo"),
    ("registry list (page 1)",
     "https://registry.modelcontextprotocol.io/v0/servers?limit=5"),
    ("registry root", "https://registry.modelcontextprotocol.io/"),
]


def get(url: str) -> tuple[int, object]:
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            raw = resp.read().decode("utf-8", "replace")
            try:
                return resp.status, json.loads(raw)
            except json.JSONDecodeError:
                return resp.status, raw[:600]
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")[:300]
    except Exception as exc:                                          # noqa: BLE001
        return 0, f"{type(exc).__name__}: {exc}"


for label, url in CANDIDATES:
    status, body = get(url)
    print("=" * 78)
    print("%s -> %s" % (label, status))
    if isinstance(body, dict):
        keys = sorted(body.keys())
        print("  top-level keys: %s" % keys)
        servers = body.get("servers") or body.get("data") or []
        print("  servers returned: %d" % (len(servers) if isinstance(servers, list) else 0))
        if isinstance(servers, list) and servers:
            first = servers[0]
            print("  first record keys: %s" % (sorted(first.keys())
                                               if isinstance(first, dict) else type(first)))
            print("  first record: %s" % json.dumps(first)[:700])
        text = json.dumps(body).lower()
        print("  'kristo' anywhere in the payload: %s" % ("kristo" in text))
        print("  'x402' anywhere in the payload: %s" % ("x402" in text))
    else:
        print("  body: %s" % str(body)[:400])
