"""Who spoke last in every thread this project is party to — and whether we are owed an answer.

WHY THIS EXISTS. §0 of the standing instructions says every session starts by reading GitHub, and
the question it asks is not "what is new" but **"has anyone answered us"**. *That is the same
question `scripts/inbox_open_threads.py` asks of the mailbox, and until now only the mailbox had a
reader.* Two surfaces, one question, and the GitHub half was being answered by opening a browser.

Measured 28.12.2026, the reason it matters: two letters and one pull-request comment sat unanswered
for weeks, and each time the discovery was that **nobody had asked the question, not that the answer
was missing.**

WHAT IT PRINTS, and what each column is for:

    last=them  -> somebody answered; read it, because a reply on our own PR is the same obligation
                  as a letter (AGENTS.md §0).
    last=us    -> we spoke last and the thread is WAITING. Age is a column, not a filter, because a
                  thread with no reply and a thread that is two days old look identical on a page.

TWO TOKENS, ONE RULE. `secrets/github_token.txt` holds the fine-grained token on line 1 (the
owner's repositories only; 403 everywhere else) and the classic token on line 2. This picks by the
repository's owner rather than by hand, because picking by hand is how a reader gets a 404 and calls
it "no answer". **Neither value is ever printed.**

READ-ONLY: GET requests only, nothing posted, nothing edited.

Usage:
    python scripts/gh_threads.py --own-open
    python scripts/gh_threads.py x402-foundation/x402#4127 punkpeye/awesome-mcp-servers#13219
    python scripts/gh_threads.py --threads-file threads.txt
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

TOKENS = Path("secrets/github_token.txt").read_text(encoding="utf-8").split()
FINE = TOKENS[0]
CLASSIC = TOKENS[1] if len(TOKENS) > 1 else TOKENS[0]
OUR_LOGIN = "hristovdimitri2-hub"
OUR_REPO = "hristovdimitri2-hub/kristo-intelligence-6"
API = "https://api.github.com"


def token_for(repo: str) -> str:
    return FINE if repo.split("/")[0].lower() == OUR_LOGIN else CLASSIC


def get(repo: str, path: str):
    req = urllib.request.Request(API + "/repos/%s%s" % (repo, path), headers={
        "Authorization": "Bearer %s" % token_for(repo),
        "Accept": "application/vnd.github+json",
        "User-Agent": "kristo-intelligence-6-gh-threads",
    })
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            raw = resp.read().decode("utf-8", "replace")
            return resp.status, (json.loads(raw) if raw.strip() else None)
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")[:300]


def last_comment(repo: str, number: int):
    """The newest comment on a thread, or None when nobody has spoken but the opener."""
    status, rows = get(repo, "/issues/%d/comments?per_page=100" % number)
    if status != 200 or not isinstance(rows, list) or not rows:
        return None
    return rows[-1]


def say(thread: str) -> None:
    repo, _, number = thread.partition("#")
    if not number.isdigit():
        print("  %-46s  NOT A THREAD (want owner/name#123)" % thread)
        return
    status, issue = get(repo, "/issues/%s" % number)
    if status != 200 or not isinstance(issue, dict):
        print("  %-46s  unreadable: %s %s" % (thread, status, issue))
        return
    comments = issue.get("comments", 0)
    is_pr = "pull_request" in issue
    kind = "PR  " if is_pr else "issue"
    print("  %s %-44s [%s] %d comment(s)" % (kind, thread, issue.get("state"), comments))
    print("      %s" % (issue.get("title") or "")[:110])
    newest = last_comment(repo, int(number))
    if newest is None:
        print("      last= NOBODY has replied since it was opened (%s)"
              % (issue.get("created_at") or "")[:10])
        return
    author = (newest.get("user") or {}).get("login", "?")
    when = (newest.get("updated_at") or newest.get("created_at") or "")[:10]
    ours = author.lower() == OUR_LOGIN
    verdict = "last=us  -> WAITING on them" if ours else "last=them -> SOMEONE ANSWERED"
    print("      %s   %s  %s" % (verdict, author, when))
    body = " ".join((newest.get("body") or "").split())
    print("      %s" % body[:220])


def own_open() -> None:
    """Everything open in our own repository, with the same two columns."""
    status, rows = get(OUR_REPO, "/issues?state=open&per_page=100")
    if status != 200 or not isinstance(rows, list):
        print("could not list %s: %s %s" % (OUR_REPO, status, rows))
        return
    print("=== OPEN IN %s: %d ===" % (OUR_REPO, len(rows)))
    for row in sorted(rows, key=lambda r: r.get("number", 0)):
        is_pr = "pull_request" in row
        print("  %s #%d [%s] %d comment(s)  %s"
              % ("PR  " if is_pr else "issue", row["number"], row.get("state"),
                 row.get("comments", 0), (row.get("title") or "")[:90]))
    if not rows:
        print("  (none open)")


def read_thread(thread: str, last: int, match: str = "") -> None:
    """The whole thread, because a subject line is not a message.

    *A one-line summary of a three-paragraph letter loses the answer*, which is the rule the mailbox
    reader already carries. It applies here for the same reason: what a stranger wants is rarely in
    the first sentence, and never in the title.

    `--match` exists because a 95-comment thread cannot be read whole to find the four comments that
    are about us, and **a reader that prints its own subset without saying so is the defect this
    project keeps finding.** So it prints the count it examined and the count it showed.
    """
    repo, _, number = thread.partition("#")
    status, issue = get(repo, "/issues/%s" % number)
    if status != 200 or not isinstance(issue, dict):
        print("%s: unreadable: %s %s" % (thread, status, issue))
        return
    print("=" * 100)
    print("%s  [%s]  %s" % (thread, issue.get("state"), issue.get("title")))
    print("opened by %s on %s   (updated %s)   %d comment(s)"
          % ((issue.get("user") or {}).get("login", "?"), (issue.get("created_at") or "")[:10],
             (issue.get("updated_at") or "")[:10], issue.get("comments", 0)))
    print("-" * 100)
    print((issue.get("body") or "").strip() or "(empty body)")
    status, rows = get(repo, "/issues/%d/comments?per_page=100" % int(number))
    if status == 200 and isinstance(rows, list) and rows:
        examined = len(rows)
        shown = rows[-last:] if last else rows
        if match:
            import re as _re
            pattern = _re.compile(match, _re.I)
            shown = [r for r in shown
                     if pattern.search(r.get("body") or "")
                     or pattern.search((r.get("user") or {}).get("login") or "")]
        if last and len(rows) > last and not match:
            print("\n(%d earlier comment(s) not shown)" % (len(rows) - last))
        if match:
            print("\n(--match %r: %d of %d comment(s) shown)" % (match, len(shown), examined))
        for row in shown:
            print("\n" + "-" * 100)
            print("comment %s by %s on %s" % (row.get("id"), (row.get("user") or {}).get("login", "?"),
                                              (row.get("created_at") or "")[:19]))
            print("-" * 100)
            print((row.get("body") or "").strip() or "(empty)")


def ci_state(thread: str) -> None:
    """Is a pull request's own CI green? A PR with no comment is not the same as a PR with no answer.

    *A dependency bump that is green and unmerged is a task with a date on it, and the date is the
    next time the library changes.* GitHub's own check runs are the authority, not our reading of a
    diff, so this asks them and prints every job with its conclusion.
    """
    repo, _, number = thread.partition("#")
    status, pr = get(repo, "/pulls/%s" % number)
    if status != 200 or not isinstance(pr, dict):
        print("%s: unreadable: %s %s" % (thread, status, pr))
        return
    sha = (pr.get("head") or {}).get("sha", "")
    print("  %-44s [%s] mergeable=%s  head=%s"
          % (thread, pr.get("state"), pr.get("mergeable_state"), sha[:10]))
    print("      %s" % (pr.get("title") or "")[:110])
    status, runs = get(repo, "/commits/%s/check-runs?per_page=100" % sha)
    if status != 200 or not isinstance(runs, dict):
        print("      check runs unreadable: %s %s" % (status, runs))
        return
    listed = runs.get("check_runs") or []
    if not listed:
        print("      NO CHECK RUNS AT ALL on the head commit")
        return
    for run in sorted(listed, key=lambda r: r.get("name") or ""):
        print("      %-46s %-10s %s" % ((run.get("name") or "")[:46],
                                        run.get("status"), run.get("conclusion")))


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("threads", nargs="*", help="owner/name#123")
    ap.add_argument("--threads-file", help="a file with one owner/name#123 per line")
    ap.add_argument("--own-open", action="store_true", help="everything open in our repository")
    ap.add_argument("--read", action="append", default=[], metavar="owner/name#123",
                    help="print the whole thread rather than the last line of it")
    ap.add_argument("--last", type=int, default=0, help="with --read, only the newest N comments")
    ap.add_argument("--match", default="", help="with --read, show only comments matching this regex")
    ap.add_argument("--ci", action="append", default=[], metavar="owner/name#123",
                    help="print a pull request's check runs")
    args = ap.parse_args()

    for thread in args.read:
        read_thread(thread, args.last, args.match)
    for thread in args.ci:
        ci_state(thread)
    if args.read or args.ci:
        return 0

    threads = list(args.threads)
    if args.threads_file:
        for line in Path(args.threads_file).read_text(encoding="utf-8").splitlines():
            line = line.split("#", 1)[0].strip() if line.strip().startswith("#") else line.strip()
            if line and not line.startswith("//"):
                threads.append(line)

    if args.own_open:
        own_open()
        print()
    if threads:
        print("=== THE THREADS WE ARE PARTY TO: %d ===" % len(threads))
        for thread in threads:
            say(thread)
    if not (args.own_open or threads):
        print(__doc__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
