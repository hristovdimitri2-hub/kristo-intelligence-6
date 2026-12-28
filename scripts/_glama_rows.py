"""Ad-hoc: the ACTUAL rows Glama returns for our name, not a substring count.

The previous probe reported "'hristovdimitri2' in page: True" for a search whose QUERY STRING was
`io.github.hristovdimitri2-hub` -- **so the page may simply be echoing the search term back, and a
substring match would then mean nothing at all.** *That is the same trap as a reader that filters its
own output: presence of the word proves nothing about presence of the record.*

This extracts the real server rows -- the `/mcp/servers/<owner>/<name>` links -- and prints them.

Read-only.
"""
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
UA = {"User-Agent": "Mozilla/5.0 (compatible; kristo-intelligence-6/1.0)"}


def page(term: str) -> str:
    url = "https://glama.ai/mcp/servers?query=" + urllib.parse.quote(term)
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.read().decode("utf-8", "replace")
    except Exception as exc:                                          # noqa: BLE001
        return "ERROR %s: %s" % (type(exc).__name__, exc)


for term in ("kristo", "kristo-intelligence", "io.github.hristovdimitri2-hub",
             "onrender.kristo-intelligence-api"):
    html = page(term)
    rows = sorted(set(re.findall(r'href="(/mcp/servers/[^"?#]+)"', html)))
    echo = urllib.parse.quote(term)
    print("=" * 78)
    print("query %-38r -> %d server row link(s)" % (term, len(rows)))
    for row in rows[:25]:
        mark = "  <-- OURS?" if ("hristovdimitri" in row.lower()
                                 or "kristo-intelligence" in row.lower()) else ""
        print("     %s%s" % (row, mark))
    print("     (page also contains the raw query %r: %s; that is an echo, not a record)"
          % (echo, echo.lower() in html.lower()))

    # The visible result count, if the page states one.
    count = re.search(r"([\d,]+)\s+(?:servers|results|matching)", html)
    if count:
        print("     page states: %s" % count.group(0)[:60])
