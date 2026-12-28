"""Ad-hoc: print the NEWEST comments on the third-party threads we are party to.

Read-only. Uses the CLASSIC token (line 2) because the fine-grained one is refused
outside the owner's own repositories.

    python scripts/_thread_slice.py x402-foundation/x402 4367 3

THE PAGINATION IS THE POINT. *The `/issues/<n>/comments` endpoint ignores
`sort`/`direction`; asking for them returns the OLDEST hundred comments and the
caller who wanted the newest reads November as if it were today. Measured
28.12.2026: the first attempt "fetched the newest two" and printed comments from
21.11. A truncated list is not evidence of absence, and a mis-sorted one is worse:
it is evidence of the wrong thing.* So the last page is found through the `Link`
header and the newest N are taken from its tail.
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request
from pathlib import Path

TOKENS = Path("secrets/github_token.txt").read_text(encoding="utf-8").split()
CLASSIC = TOKENS[1]


def get(url: str) -> tuple[object, str]:
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {CLASSIC}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "kristo-intelligence-6-thread-slice",
    })
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8")), resp.headers.get("Link", "")


def last_page(link: str) -> int:
    m = re.search(r'[?&]page=(\d+)>; rel="last"', link or "")
    return int(m.group(1)) if m else 1


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    repo, issue = sys.argv[1], sys.argv[2]
    want = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    base = f"https://api.github.com/repos/{repo}/issues/{issue}/comments?per_page=100"
    first, link = get(base + "&page=1")
    page = last_page(link)
    comments = first if page == 1 else get(f"{base}&page={page}")[0]
    print(f"{repo}#{issue}: page {page} of comments ({len(comments)} here), newest {want}")
    for c in comments[-want:]:
        body = c.get("body") or ""
        print("\n" + "=" * 78)
        print(f"@{c['user']['login']}  {c['created_at']}  id={c['id']}  "
              f"{len(body)} chars  {c['html_url']}")
        print("-" * 78)
        print(body)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
