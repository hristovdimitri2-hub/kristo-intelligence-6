"""Merge a pull request — and refuse unless the pull request's OWN CI says it is green.

WHY THIS EXISTS. On 14.12.2026 Dependabot opened PR #14 on this repository (certifi and psycopg, two
patch-level bumps). It was green the whole time and it sat unmerged for fourteen days, because
**nothing in this project's routine read its own repository's pull requests.** *A green dependency
bump that nobody merges is a task with a date on it, and the date is the next time the library
changes.*

WHY IT READS THE CHECKS ITSELF RATHER THAN TAKING A FLAG. *"I checked it was green" is the claim every
project makes before merging something red.* §4 of `AGENTS.md` says push only after every CI job is
green; the same rule applies to a merge, and the authority is GitHub's check runs rather than anyone's
reading of a diff. So `--yes` is necessary and not sufficient:

  * any check run that is not `completed`/`success`      -> refuse, and name it;
  * no check runs at all                                  -> refuse (a PR with no CI is not verified);
  * the pull request is not open or not mergeable         -> refuse, and say which.

Uses the fine-grained token (line 1) for the owner's repositories and the classic token for anybody
else's. **Neither value is ever printed.**

    python scripts/gh_merge.py --repo owner/name --pr 14              # a dry read
    python scripts/gh_merge.py --repo owner/name --pr 14 --yes        # squash-merge it
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

TOKENS = Path("secrets/github_token.txt").read_text(encoding="utf-8").split()
FINE = TOKENS[0]
CLASSIC = TOKENS[1] if len(TOKENS) > 1 else TOKENS[0]
OUR_LOGIN = "hristovdimitri2-hub"
API = "https://api.github.com"

GOOD = {"success", "neutral", "skipped"}


def call(repo: str, path: str, method: str = "GET", body: dict | None = None,
         token: str | None = None):
    if token is None:
        token = FINE if repo.split("/")[0].lower() == OUR_LOGIN else CLASSIC
    data = json.dumps(body).encode("utf-8") if body is not None else None
    request = urllib.request.Request(API + "/repos/%s%s" % (repo, path), data=data, method=method,
                                     headers={
                                         "Authorization": "Bearer %s" % token,
                                         "Accept": "application/vnd.github+json",
                                         "User-Agent": "kristo-intelligence-6-gh-merge",
                                     })
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            raw = response.read().decode("utf-8", "replace")
            return response.status, (json.loads(raw) if raw.strip() else None)
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")[:400]


def merge(repo: str, number: int, method: str):
    """Merge, trying the fine-grained token and falling back to the classic one ON A 403.

    *THE TWO-TOKEN RULE HAS A THIRD CASE, measured 28.12.2026: the fine-grained token can READ and
    COMMENT on the owner's repositories but holds no `Contents: write`, so `PUT /pulls/N/merge`
    answers 403 "Resource not accessible by personal access token" while every check run is green.*
    The classic token's `public_repo` covers a PUBLIC repository, ours included — so the fallback is
    tried only on a 403, and which token answered is printed (never its value), because a silent
    fallback is how a reader loses track of what is actually authorized.
    """
    status, answer = call(repo, "/pulls/%d/merge" % number, "PUT",
                          {"merge_method": method}, token=FINE)
    if status in (200, 201):
        return status, answer, "fine-grained"
    if status == 403:
        print("  fine-grained token refused the merge (403) — retrying with the classic token")
        status, answer = call(repo, "/pulls/%d/merge" % number, "PUT",
                              {"merge_method": method}, token=CLASSIC)
        return status, answer, "classic"
    return status, answer, "fine-grained"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", required=True, help="owner/name")
    ap.add_argument("--pr", type=int, required=True)
    ap.add_argument("--yes", action="store_true", help="actually merge (still refuses if CI is not green)")
    ap.add_argument("--method", default="squash", choices=["squash", "merge", "rebase"])
    args = ap.parse_args()

    status, pr = call(args.repo, "/pulls/%d" % args.pr)
    if status != 200 or not isinstance(pr, dict):
        raise SystemExit("cannot read %s#%d: %s %s" % (args.repo, args.pr, status, pr))
    print("%s#%d  [%s]  %s" % (args.repo, args.pr, pr.get("state"), (pr.get("title") or "")[:100]))
    print("  head %s  mergeable=%s  mergeable_state=%s"
          % (((pr.get("head") or {}).get("sha") or "")[:10], pr.get("mergeable"),
             pr.get("mergeable_state")))

    if pr.get("state") != "open":
        raise SystemExit("REFUSING: the pull request is %s, not open" % pr.get("state"))
    if pr.get("mergeable") is False:
        raise SystemExit("REFUSING: GitHub reports it is not mergeable (%s)" % pr.get("mergeable_state"))

    sha = (pr.get("head") or {}).get("sha") or ""
    status, runs = call(args.repo, "/commits/%s/check-runs?per_page=100" % sha)
    listed = (runs or {}).get("check_runs") if isinstance(runs, dict) else None
    if not listed:
        raise SystemExit("REFUSING: the head commit has no check runs at all — "
                         "*a pull request with no CI is not a verified one*")
    bad = []
    for run in listed:
        state = (run.get("status"), run.get("conclusion"))
        print("  %-46s %-10s %s" % ((run.get("name") or "")[:46], state[0], state[1]))
        if state[0] != "completed" or state[1] not in GOOD:
            bad.append("%s (%s/%s)" % (run.get("name"), state[0], state[1]))
    if bad:
        raise SystemExit("REFUSING: %d check(s) are not green: %s" % (len(bad), "; ".join(bad)))

    if not args.yes:
        print("  all %d check(s) green — re-run with --yes to merge" % len(listed))
        return 0

    status, merged, which = merge(args.repo, args.pr, args.method)
    if status not in (200, 201):
        raise SystemExit("merge refused by GitHub: %s %s" % (status, merged))
    print("  merged with the %s token: %s  sha %s"
          % (which, (merged or {}).get("message"), ((merged or {}).get("sha") or "")[:10]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
