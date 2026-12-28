"""Does Handora's invitation point at anything that exists?

WHY THIS EXISTS. On 19.12.2026 a stranger opened issue #15 on our repository inviting us to list
our endpoints on `gethandora.com`, and named the address of the instructions: *"The full steps are
at gethandora.com/llms.txt."* **That URL returns 404.**

*This is the second invitation this project has received whose one actionable link does not resolve
-- the first was Glama's `/mcp/servers/add`, which is not a page but a search.* The rule that came
out of that one is the rule here: **read the destination before repeating it, and never repeat a
link that was only quoted to us.**

READ-ONLY: it fetches and prints status codes. Nothing is posted, nothing is signed, nothing is
registered.

    python scripts/_handora_probe.py
"""
from __future__ import annotations

import sys
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

URLS = [
    "https://gethandora.com/",
    "https://gethandora.com/llms.txt",
    "https://gethandora.com/sell/x402",
    "https://gethandora.com/.well-known/x402",
    "https://handora.com/",
]


def main() -> int:
    for url in URLS:
        request = urllib.request.Request(url, headers={
            "User-Agent": "Mozilla/5.0 (compatible; kristo-intelligence-6/1.0)",
            "Accept": "*/*",
        })
        try:
            with urllib.request.urlopen(request, timeout=40) as response:
                body = response.read(200000).decode("utf-8", "replace")
                print("%-46s %s  %d bytes  type=%s"
                      % (url, response.status, len(body), response.headers.get("Content-Type")))
                head = " ".join(body.split())[:300]
                print("    %s" % head)
        except urllib.error.HTTPError as exc:
            print("%-46s %s  %s" % (url, exc.code, exc.reason))
        except Exception as exc:                                        # noqa: BLE001
            print("%-46s unreachable: %s" % (url, exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
