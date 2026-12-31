"""EVERY RECENT COMMIT WITH ITS CI CONCLUSION — the check that replaces my typed assumption.

The lesson from §69b, made into a tool: *"the last one was green, so the branch is green"* is a typed
assumption, and it hid two red pushes. This reads each commit's own CI result instead.
"""
import json
import sys
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
TOK = open("secrets/github_token.txt", encoding="utf-8").read().splitlines()[0]
REPO = "hristovdimitri2-hub/kristo-intelligence-6"


def gh(path):
    req = urllib.request.Request("https://api.github.com/repos/%s%s" % (REPO, path),
                                 headers={"Authorization": "Bearer " + TOK,
                                          "Accept": "application/vnd.github+json",
                                          "User-Agent": "kristo-ci"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


runs = gh("/actions/runs?per_page=40")
ci = {}
for r in runs["workflow_runs"]:
    if r["name"] != "CI":
        continue
    # A RUN WITHOUT A CONCLUSION IS STILL A RUN. *Measured 31.12.2026: this skipped every in-progress
    # run, so ten minutes after a push the table said "(no run yet)" for a commit whose `CI` run was
    # already running — and "no run yet" reads as "the workflow did not trigger", which is a different
    # and much worse fact.* The status is carried through for the same reason the conclusion is: **what
    # the tool is asked is "is this commit green", and "queued" is not an answer to it.**
    ci.setdefault(r["head_sha"][:7], set()).add(r.get("conclusion") or r.get("status") or "unknown")

commits = gh("/commits?per_page=8")
red = 0
pending = 0
print("%-9s %-52s %s" % ("sha", "message", "CI"))
print("-" * 84)
for c in commits:
    sha = c["sha"][:7]
    msg = c["commit"]["message"].splitlines()[0][:50]
    concl = ci.get(sha)
    shown = ",".join(sorted(concl)) if concl else "(no run yet)"
    if concl and "failure" in concl:
        red += 1
    elif concl and not (concl & {"success", "failure", "cancelled", "skipped", "timed_out"}):
        pending += 1
    print("%-9s %-52s %s" % (sha, msg, shown))

print("\nHEAD: %s" % commits[0]["sha"][:7])
print("commit(s) with a FAILED CI in the last 8: %d" % red)
if pending:
    print("commit(s) whose CI has not finished: %d — wait for the conclusion before reading this "
          "table as a verdict" % pending)
print()
print("AND THE RULE THIS REPLACES: checking only the newest commit answers 'is HEAD green',")
print("which is a different question from 'is the branch green'.")
