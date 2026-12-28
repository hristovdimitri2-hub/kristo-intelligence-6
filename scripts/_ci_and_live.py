"""Where the CI runs for one commit got to, and the live /validation facts.

Read-only. Uses the CLASSIC token (line 2): it answers for public repositories, and
`kristo-intelligence-6` is public while `foresight-oracle` is not.

    python scripts/_ci_and_live.py <sha>          # short or full

**THE SHORT SHA WAS THE BUG, FIXED 28.12.2026.** On that date this script answered

    CI runs for d5ee655: 0
    (none yet — Actions may still be starting)

for a push that had **already completed green**, and the proof was four lines further
down the same screen: `d5ee6553  CI  completed  success`. GitHub's `head_sha` filter
wants the **full 40-character SHA**, and a prefix matches nothing — so the filter
returned an empty list and the script reported the emptiness as a fact about the world.
*An answer that is on the same screen, printed from a different key, is the defect this
repository keeps finding: a count nobody can contradict.* The cost here is specific: a
future session asking "did my push get CI?" would be told zero, and a session told zero
either pushes again or stops trusting the gate.

Two changes, and the second is the one that matters:

1. **the prefix is RESOLVED** to a full commit SHA before the filter is used;
2. **a zero is checked before it is printed** — if the filtered query is empty while the
   recent list holds a run for the same commit, the script says *that*, because the
   zero is then a problem with the question rather than a fact about the pipeline.

`runs_for_commit()` is a pure function so the second rule can be tested without a
network; `tokens()` reads lazily, because a module-level credential read makes a file
unimportable on any machine that does not hold it — which is why this reader had no
test at all.
"""
from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

REPO = "hristovdimitri2-hub/kristo-intelligence-6"
LIVE = "https://kristo-intelligence-api.onrender.com"
TOKEN_FILE = Path("secrets/github_token.txt")


def tokens() -> list:
    """Read the two tokens on demand rather than at import.

    *A module-level read of a credential is a module that cannot be imported where the
    credential is not* — `secrets/` is gitignored, so the tests could not have touched
    this file even if one had existed.
    """
    return TOKEN_FILE.read_text(encoding="utf-8").split()


def runs_for_commit(recent: list, sha: str) -> list:
    """The runs in `recent` whose commit is `sha`, matched as a PREFIX.

    Pure, and separate from the request, because the rule it encodes is the whole
    point of this fix: **a filtered query that comes back empty is not evidence that
    nothing ran.** The API's own filter needs the full SHA; this matches what a human
    actually types.
    """
    want = (sha or "").strip().lower()
    if len(want) < 7:
        return []
    return [r for r in recent if str(r.get("head_sha", "")).lower().startswith(want)]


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


def resolve(sha: str, token: str) -> str:
    """A commit prefix to the full SHA, or the input unchanged if it will not resolve."""
    try:
        return get("https://api.github.com/repos/%s/commits/%s" % (REPO, sha), token)["sha"]
    except Exception:                                                           # noqa: BLE001
        return sha


def _line(run: dict, dated: bool = False) -> str:
    """One run, either by commit (the recent list) or by name (a filtered answer)."""
    if dated:
        return (f"  {run['head_sha'][:8]}  {run['name']:<28} {run['status']:<12} "
                f"{run.get('conclusion')}  {run['created_at']}")
    return (f"  {run['name']:<28} {run['status']:<12} {run.get('conclusion')}  "
            f"{run['html_url']}")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sha = sys.argv[1] if len(sys.argv) > 1 else ""
    token = tokens()[1] if len(tokens()) > 1 else tokens()[0]
    recent = get("https://api.github.com/repos/%s/actions/runs?per_page=50" % REPO,
                 token).get("workflow_runs", [])

    if sha:
        full = resolve(sha, token)
        data = get("https://api.github.com/repos/%s/actions/runs?head_sha=%s&per_page=10"
                   % (REPO, full), token)
        runs = data.get("workflow_runs", [])
        print(f"CI runs for {sha[:8]}: {len(runs)}")
        for run in runs:
            print(_line(run))
        if not runs:
            # A ZERO IS A CLAIM, SO IT IS CHECKED BEFORE IT IS PRINTED.
            same = runs_for_commit(recent, sha)
            if same:
                print("  NOTE: the filtered query returned nothing, but the recent list "
                      "holds a run for this commit — so the zero is a problem with the "
                      "question, not a fact about the pipeline:")
                for run in same:
                    print(_line(run, dated=True))
            else:
                print("  (none yet — Actions may still be starting)")

    print("\nmost recent runs in the repository:")
    for run in recent[:5]:
        print(_line(run, dated=True))

    facts = get(LIVE + "/validation", None)
    suite = facts["test_suite"]
    print(f"\nlive /validation: {suite['passed']}/{suite['total']} "
          f"last_run={suite['last_run']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
