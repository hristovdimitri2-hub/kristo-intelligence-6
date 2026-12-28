"""Ad-hoc: does a Glama servers ROW exist for us under any of the names we are known by?

The search index returns nothing for "kristo-intelligence" but a row can exist and simply not be
findable by search -- *absence from a search result is not absence of a record, and this project has
been bitten by exactly that before.* So each plausible slug is asked for directly.

Read-only.
"""
import re
import sys
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
UA = {"User-Agent": "Mozilla/5.0 (compatible; kristo-intelligence-6/1.0)"}

PATHS = [
    "/mcp/servers/com.onrender.kristo-intelligence-api/kristo-intelligence",
    "/mcp/servers/hristovdimitri2-hub/kristo-intelligence-6",
    "/mcp/servers/io.github.hristovdimitri2-hub/kristo-intelligence",
    "/mcp/servers/onrender/kristo-intelligence",
    "/mcp/servers/kristo-intelligence-api/kristo-intelligence",
]

for path in PATHS:
    url = "https://glama.ai" + path
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=45) as resp:
            html = resp.read().decode("utf-8", "replace")
            title = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
            print("  %-72s %s  %s" % (path[-72:], resp.status,
                                      (title.group(1).strip()[:60] if title else "(no title)")))
    except urllib.error.HTTPError as exc:
        print("  %-72s HTTP %s" % (path[-72:], exc.code))
    except Exception as exc:                                          # noqa: BLE001
        print("  %-72s %s" % (path[-72:], type(exc).__name__))
