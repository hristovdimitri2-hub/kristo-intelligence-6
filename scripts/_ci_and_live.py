"""Where the CI runs for one commit got to, and the live /validation facts.

Read-only. Uses the CLASSIC token (line 2): it answers for public repositories, and
`kristo-intelligence-6` is public while `foresight-oracle` is not.

    python scripts/_ci_and_live.py <sha>
"""
from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

TOKENS = Path("secrets/github_token.txt").read_text(encoding="utf-8").split()
REPO = "hristovdimitri2-hub/kristo-intelligence-6"
LIVE = "https://kristo-intelligence-api.onrender.com"


def get(url: str, token: str | None = None) -> object:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "kristo-ci-check"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    elif "/validation" in url:
        # /validation answers HTML unless it is asked for JSON, and a JSON decoder handed
        # an HTML page raises exactly like a broken endpoint would.
        headers["Accept"] = "application/json"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers),
                                timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sha = sys.argv[1] if len(sys.argv) > 1 else ""
    if sha:
        data = get("https://api.github.com/repos/%s/actions/runs?head_sha=%s&per_page=10"
                   % (REPO, sha), TOKENS[1])
        runs = data.get("workflow_runs", [])
        print(f"CI runs for {sha[:8]}: {len(runs)}")
        for run in runs:
            print(f"  {run['name']:<28} {run['status']:<12} {run.get('conclusion')}  "
                  f"{run['html_url']}")
        if not runs:
            print("  (none yet — Actions may still be starting)")
    recent = get("https://api.github.com/repos/%s/actions/runs?per_page=5" % REPO,
                 TOKENS[1]).get("workflow_runs", [])
    print("\nmost recent runs in the repository:")
    for run in recent:
        print(f"  {run['head_sha'][:8]}  {run['name']:<28} {run['status']:<12} "
              f"{run.get('conclusion')}  {run['created_at']}")

    facts = get(LIVE + "/validation", None)
    suite = facts["test_suite"]
    print(f"\nlive /validation: {suite['passed']}/{suite['total']} "
          f"last_run={suite['last_run']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
