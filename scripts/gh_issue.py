"""Open ONE GitHub issue, then read it back. WRITES -- use deliberately.

Usage:
    python scripts/gh_issue.py <owner/repo> <title> <body-file> [--dry-run]

WHY THIS EXISTS AS A TRACKED TOOL RATHER THAN A ONE-OFF. *`_tools/gh_post.py` can write a
comment and cannot open an issue*, and on 29.12.2026 a defect report had to go to a
repository this project does not control — so the choice was a snippet typed once or a
small tool with the same discipline. **The snippet is how the project has already lost
things: the same discipline is what makes the result checkable.**

THE RULES IT ENFORCES, each of them paid for at least once:

  * **The body comes from a FILE.** A body typed on a command line is a body that lives in
    a shell history and gets mangled by quoting.
  * **Third-party repositories get the CLASSIC token (line 2).** The fine-grained token
    answers 403 on repositories the owner does not control, and a 403 reads like a
    permissions problem on the thread rather than a token choice.
  * **The issue is fetched back and its stored title and body length are printed.** *A
    claim that it was filed is not evidence that it was filed* — the same rule as
    `gh_post.py`, for the same reason.
  * **`--dry-run` is the default posture**: it prints the exact payload and opens nothing,
    so the destructive step is the one that has to be asked for.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import urllib.error
import urllib.request

API = "https://api.github.com"
TOKEN_FILE = (pathlib.Path(__file__).resolve().parent.parent
              / "secrets" / "github_token.txt")


def tokens():
    """(classic, fine) — empty strings when a line is missing."""
    lines = [l.strip() for l in TOKEN_FILE.read_text(encoding="utf-8").splitlines()
             if l.strip()]
    fine = next((l for l in lines if l.startswith("github_pat_")), "")
    classic = next((l for l in lines if l.startswith("ghp_")), "")
    return classic, fine


def call(method: str, path: str, token: str, payload: dict | None = None):
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        API + path, data=body, method=method,
        headers={"Authorization": "Bearer " + token,
                 "Accept": "application/vnd.github+json",
                 "User-Agent": "kristo-intelligence-issue-writer",
                 "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read().decode("utf-8", "replace") or "{}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", help="owner/name")
    parser.add_argument("title")
    parser.add_argument("body_file")
    parser.add_argument("--send", action="store_true",
                        help="actually open it; without this, nothing is sent")
    args = parser.parse_args()

    body = pathlib.Path(args.body_file).read_text(encoding="utf-8")
    classic, fine = tokens()
    ours = args.repo.lower().startswith("hristovdimitri2-hub/")
    token = fine if ours else classic
    which = "line 1 (fine-grained, our own repositories)" if ours else \
            "line 2 (classic, third-party repositories)"

    print("repo   : %s" % args.repo)
    print("token  : %s" % which)
    print("title  : %s" % args.title)
    print("body   : %d characters from %s" % (len(body), args.body_file))
    if not token:
        print("FAIL: no token of that kind in secrets/github_token.txt")
        return 2
    if not args.send:
        print("\nDRY RUN -- nothing was sent. Re-run with --send to open it.")
        print("---------------------------------------------")
        print(body[:1200])
        return 0

    status, created = call("POST", "/repos/%s/issues" % args.repo, token,
                           {"title": args.title, "body": body})
    if status not in (200, 201):
        print("FAIL: HTTP %s %s" % (status, created.get("message")))
        return 1
    number = created.get("number")
    url = created.get("html_url")
    print("\nopened #%s  %s" % (number, url))

    # READ IT BACK. The stored body is what a reader sees, and it is not always what
    # was sent — the same rule that made gh_post.py compare the two.
    status, stored = call("GET", "/repos/%s/issues/%s" % (args.repo, number), token)
    if status != 200:
        print("WARNING: could not read it back (HTTP %s)" % status)
        return 1
    same_title = stored.get("title") == args.title
    same_len = len(stored.get("body") or "") == len(body)
    print("read back: title matches %s, body length %d vs sent %d -> %s"
          % (same_title, len(stored.get("body") or ""), len(body),
             "MATCH" if (same_title and same_len) else "DIFFERENCE"))
    return 0 if (same_title and same_len) else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
