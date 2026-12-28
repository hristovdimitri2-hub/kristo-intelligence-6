"""Ad-hoc: do the Glama links we are about to hand the owner still resolve?

A dead link in a handoff costs the owner a trip to a page that is not there. *Measured rather than
assumed, because two of these were last checked on 28.12 and one of them (`/add`) comes from a
third party's own notes about their flow rather than from us.*

Read-only, status codes only.
"""
import sys
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

URLS = [
    ("glama connector page",
     "https://glama.ai/mcp/connectors/com.onrender.kristo-intelligence-api/kristo-intelligence"),
    ("glama servers path (ours)",
     "https://glama.ai/mcp/servers/hristovdimitri2-hub/kristo-intelligence-6"),
    ("glama servers score badge (ours)",
     "https://glama.ai/mcp/servers/hristovdimitri2-hub/kristo-intelligence-6/badges/score.svg"),
    ("glama Add Server (needs his session)", "https://glama.ai/mcp/servers/add"),
    ("glama discord invite", "https://discord.gg/C3eCXhYWtJ"),
    ("repo", "https://github.com/hristovdimitri2-hub/kristo-intelligence-6"),
    ("PR 13219", "https://github.com/punkpeye/awesome-mcp-servers/pull/13219"),
    ("PR 1308", "https://github.com/xpaysh/awesome-x402/pull/1308"),
]

UA = {"User-Agent": "Mozilla/5.0 (compatible; kristo-intelligence-6/1.0)"}
for label, url in URLS:
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            body = resp.read(4000).decode("utf-8", "replace")
            print("  %-38s %s  %d bytes" % (label, resp.status, len(body)))
    except urllib.error.HTTPError as exc:
        print("  %-38s HTTP %s" % (label, exc.code))
    except Exception as exc:                                          # noqa: BLE001
        print("  %-38s %s: %s" % (label, type(exc).__name__, exc))
