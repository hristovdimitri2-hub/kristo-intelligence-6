"""Ad-hoc: our registry record, and whether Glama has imported it yet.

Glama's own Add-Server form says: *"Publishing to the official MCP Registry? Skip this form: Glama
imports Registry endpoints hourly, and you can claim the listing after."* **We are in that registry**
-- `io.github.hristovdimitri2-hub/kristo-intelligence` -> `https://kristo-intelligence-api.onrender.com/mcp`.

So the two things worth measuring are: which of our registry records is the live one (a search returns
seven, which is either versions or duplicates), and whether Glama already holds a page for it -- *the
claim step needs a page to claim, and if the page exists the owner's action is one click rather than a
submission that risks the "do not resubmit" instruction.*

Read-only.
"""
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
UA = {"User-Agent": "Mozilla/5.0 (compatible; kristo-intelligence-6/1.0)"}
REG = "https://registry.modelcontextprotocol.io/v0/servers"
NAME = "io.github.hristovdimitri2-hub/kristo-intelligence"


def fetch(url: str, accept: str = "application/json"):
    req = urllib.request.Request(url, headers={**UA, "Accept": accept})
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")[:200]
    except Exception as exc:                                          # noqa: BLE001
        return 0, "%s: %s" % (type(exc).__name__, exc)


print("=" * 78)
print("OUR REGISTRY RECORDS")
status, raw = fetch("%s?search=%s&limit=50" % (REG, urllib.parse.quote(NAME)))
rows = json.loads(raw).get("servers", []) if status == 200 else []
seen = set()
for row in rows:
    server = row.get("server", {})
    meta = (row.get("_meta") or {}).get("io.modelcontextprotocol.registry/official", {})
    key = (server.get("version"), meta.get("status"), meta.get("publishedAt"))
    if key in seen:
        continue
    seen.add(key)
    print("  %-22s %-9s %s" % (server.get("version"), meta.get("status"),
                               meta.get("publishedAt")))
    print("      name   : %s" % server.get("name"))
    print("      title  : %s" % server.get("title"))
    print("      repo   : %s" % ((server.get("repository") or {}).get("url")))
    print("      remotes: %s" % [r.get("url") for r in (server.get("remotes") or [])])
print("  (%d record(s) returned, %d distinct version/status)" % (len(rows), len(seen)))

print("\n" + "=" * 78)
print("HAS GLAMA IMPORTED IT? (three searches of their servers index)")
for term in ("io.github.hristovdimitri2-hub", "kristo-intelligence",
             "kristo-intelligence-api.onrender.com"):
    url = "https://glama.ai/mcp/servers?query=" + urllib.parse.quote(term)
    status, html = fetch(url, accept="text/html")
    hits = len(re.findall(r"kristo-intelligence", html, re.I))
    ours = "hristovdimitri2" in html.lower()
    print("  %-40s HTTP %s  'kristo-intelligence' x%d  'hristovdimitri2' in page: %s"
          % (term, status, hits, ours))

print("\n" + "=" * 78)
print("DOES A DIRECT PAGE EXIST FOR THE REGISTRY NAME?")
for slug in (NAME, NAME.replace("/", "%2F")):
    status, html = fetch("https://glama.ai/mcp/servers/" + slug, accept="text/html")
    title = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
    print("  /mcp/servers/%-50s HTTP %s  title: %s"
          % (slug[:50], status, (title.group(1).strip()[:70] if title else "(none)")))
