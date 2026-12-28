"""Post, or correct, a comment on GitHub. Read-modify-write, with the guards that matter.

WHY IT EXISTS. On 1.12.2026 this project told the maintainers of `punkpeye/awesome-mcp-servers`, in
public on PR #13219, that a step *"is being taken"*. **It was not taken, and it stood for four weeks.**
*A commitment made in somebody else's repository is not ours to leave standing, and the correction has
to happen where the claim was made rather than in a private file.*

WHY THE EDIT IS A READ-MODIFY-WRITE AND NOT A RE-TYPED COMMENT. **`PATCH` replaces the whole body, so
an edit means retyping a comment that was already correct everywhere else.** *Retyping is how a
correction quietly changes three other sentences.* So `--edit` fetches the body, replaces the named
passage EXACTLY ONCE, and refuses if the passage is absent or ambiguous:

* absent   -> the claim is already gone; nothing to correct, and we should know that rather than
              write a comment that says it was corrected;
* repeated -> we do not know which one was meant, and guessing is how the wrong sentence is edited.

The old text and the new text come from FILES, because a passage with quotes in it cannot survive a
Windows command line. *That rule is in this project's notes because it has already cost a round trip.*

    python scripts/gh_comment.py --repo owner/name --issue 13219 --body-file body.md
    python scripts/gh_comment.py --repo owner/name --edit 7308588694 \
        --old-file old.txt --new-file new.txt

Uses the CLASSIC token (line 2 of `secrets/github_token.txt`) because every repository this is for
belongs to somebody else. **Neither token is ever printed.**
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

TOKENS = Path("secrets/github_token.txt").read_text(encoding="utf-8").split()
CLASSIC = TOKENS[1] if len(TOKENS) > 1 else TOKENS[0]
API = "https://api.github.com"


def call(method: str, path: str, body: dict | None = None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(API + path, data=data, method=method, headers={
        "Authorization": f"Bearer {CLASSIC}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "kristo-intelligence-6-gh-comment",
    })
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            raw = resp.read().decode("utf-8", "replace")
            return resp.status, (json.loads(raw) if raw.strip() else None)
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")[:400]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", required=True, help="owner/name")
    ap.add_argument("--issue", type=int, help="issue or pull request number (new comment)")
    ap.add_argument("--body-file", help="file holding the comment to post")
    ap.add_argument("--edit", type=int, help="comment id to correct in place")
    ap.add_argument("--show", type=int, help="comment id to read back, with its length")
    ap.add_argument("--old-file", help="file holding the passage to replace (must appear once)")
    ap.add_argument("--new-file", help="file holding the replacement passage")
    args = ap.parse_args()

    # ── READ-BACK, BECAUSE A 200 IS NOT THE COMMENT ─────────────────────────────
    #
    # *A green "edited" line means the API accepted the request, which is not the same as the text
    # being right on the page.* **This project's own rule: read the Sent folder after sending.**
    if args.show:
        status, comment = call("GET", f"/repos/{args.repo}/issues/comments/{args.show}")
        if status != 200 or not isinstance(comment, dict):
            raise SystemExit("could not read comment %s: %s %s" % (args.show, status, comment))
        body = comment.get("body") or ""
        print("comment %s  %d chars  edited %s" % (args.show, len(body),
                                                   comment.get("updated_at")))
        print("  %s" % comment.get("html_url"))
        print("-" * 70)
        print(body)
        return 0

    if args.edit:
        if not (args.old_file and args.new_file):
            raise SystemExit("--edit needs --old-file and --new-file")
        status, comment = call("GET", f"/repos/{args.repo}/issues/comments/{args.edit}")
        if status != 200 or not isinstance(comment, dict):
            raise SystemExit("could not read comment %s: %s %s" % (args.edit, status, comment))
        before = comment.get("body") or ""
        old = Path(args.old_file).read_text(encoding="utf-8").strip("\n")
        new = Path(args.new_file).read_text(encoding="utf-8").strip("\n")
        found = before.count(old)
        print("comment %s: %d chars, the passage appears %d time(s)" % (args.edit, len(before), found))
        if found == 0:
            raise SystemExit(
                "REFUSING: the passage is not in the comment, so there is nothing to correct. "
                "*A correction written against a passage that is already gone is a second false "
                "claim.* Read the comment and decide what you actually mean to say.")
        if found > 1:
            raise SystemExit(
                "REFUSING: the passage appears %d times; which one is meant is a guess, and a guess "
                "is how the wrong sentence gets edited." % found)
        after = before.replace(old, new)
        if after == before:
            raise SystemExit("REFUSING: the replacement changed nothing")
        print("  replacing %d chars with %d chars -> %d chars total"
              % (len(old), len(new), len(after)))
        status, updated = call("PATCH", f"/repos/{args.repo}/issues/comments/{args.edit}",
                               {"body": after})
        if status != 200:
            raise SystemExit("edit failed: %s %s" % (status, updated))
        print("  ok  edited -> %s" % updated.get("html_url"))
        return 0

    if not (args.issue and args.body_file):
        raise SystemExit("give --issue and --body-file to post, or --edit to correct")
    body = Path(args.body_file).read_text(encoding="utf-8")
    status, created = call("POST", f"/repos/{args.repo}/issues/{args.issue}/comments",
                           {"body": body})
    if status not in (200, 201):
        raise SystemExit("post failed: %s %s" % (status, created))
    print("ok  posted %d chars as comment %s" % (len(body), created.get("id")))
    print("    %s" % created.get("html_url"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
