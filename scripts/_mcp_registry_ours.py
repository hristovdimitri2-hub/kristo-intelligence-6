"""Ad-hoc: is OUR server in the official MCP Registry, and who else is there from x402?

The generic search for "kristo" returns 23 records and the first is somebody else's Cloudflare worker
called `kristo-ac9`, so a name collision is guaranteed and a loose search proves nothing. This asks
for our own identifiers specifically, and prints every x402 record it can find -- *the neighbours are
worth knowing because if other x402 sellers are in the registry, the door is open and the only
question is whether we have walked through it.*

Read-only.
"""
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
UA = {"User-Agent": "kristo-intelligence-6/1.0", "Accept": "application/json"}
BASE = "https://registry.modelcontextprotocol.io/v0/servers"


def search(term: str, limit: int = 50) -> list:
    url = "%s?search=%s&limit=%d" % (BASE, urllib.parse.quote(term), limit)
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            body = json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        print("  %-26s HTTP %s" % (term, exc.code))
        return []
    except Exception as exc:                                          # noqa: BLE001
        print("  %-26s %s: %s" % (term, type(exc).__name__, exc))
        return []
    return body.get("servers", []) or []


for term in ("kristo-intelligence", "hristovdimitri2", "onrender", "x402",
             "kristo-intelligence-api"):
    rows = search(term)
    names = []
    for row in rows:
        server = row.get("server", {}) if isinstance(row, dict) else {}
        name = server.get("name", "?")
        remotes = server.get("remotes") or []
        url = remotes[0].get("url") if remotes else ""
        names.append((name, url))
    ours = [n for n in names
            if "kristo-intelligence" in n[0].lower() or "hristovdimitri2" in n[0].lower()
            or "onrender" in (n[1] or "").lower()]
    print("=" * 78)
    print("search %-24r -> %d record(s); OURS: %s" % (term, len(names), ours or "none"))
    for name, url in names[:6]:
        print("     %-58s %s" % (name[:58], (url or "")[:60]))
