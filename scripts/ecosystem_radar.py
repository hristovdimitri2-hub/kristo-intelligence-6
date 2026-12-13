"""The radar: what moved in the ecosystem that this project should know about.

WHAT IT COVERS, AND WHY ONLY THIS. Probed on 11.12.2026: `api.github.com` answers, the projects' own
pages answer, and **Reddit is hostile in three ways at once (403 JSON, 404 RSS, 429 on the second request)
while X has no credential and a paid API.** So the radar sweeps the half that answers — *a radar that
covers the readable half honestly is worth more than one that claims to cover everything and silently
misses the rest.*

WHAT IT PRINTS. The same three lines the mailbox report uses, because the owner reads both:
**what happened → is it for us → what we do.** "Is it for us" is decided by a small, explicit list of
terms, and anything it cannot decide is printed as `?` rather than guessed at.

USAGE
    python scripts/ecosystem_radar.py                 # last 3 days
    python scripts/ecosystem_radar.py --days 7
    python scripts/ecosystem_radar.py --json out.json
"""
from __future__ import annotations

import argparse
import datetime as dt
import io
import json
import os
import re
import sys

import requests

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKEN_FILE = os.path.join(REPO, "secrets", "github_token.txt")
CLASSIC = re.compile(r"ghp_[A-Za-z0-9]{20,}")

#: The repositories worth watching, and why each one is on the list.
WATCH = [
    ("x402-foundation/x402", "the standard this project contributes to"),
    ("coinbase/x402", "the reference implementation"),
    ("PayAINetwork/x402-commerce-checkout", "the facilitator whose crawler reads us 10,001 times"),
    ("vAPI-Network/vapi-network", "the buyer-side client our refusals would come from"),
    ("internet-court/internet-court-skill", "the trust layer verify-seller belongs to"),
]

#: Terms that make an item ours. Anything not matched is printed as undecided, not dropped.
OURS = ("x402", "402", "bazaar", "facilitator", "usdc", "agent payment", "agentic payment",
        "counterparty", "payee", "settle", "catalog", "catalogue", "discovery", "measurement")


def token():
    try:
        text = io.open(TOKEN_FILE, encoding="utf-8").read()
    except OSError:
        return None
    match = CLASSIC.search(text)
    return match.group(0) if match else None


def headers():
    head = {"Accept": "application/vnd.github+json", "User-Agent": "kristo-radar"}
    value = token()
    if value:
        head["Authorization"] = "Bearer " + value
    return head


def get(url, **params):
    try:
        r = requests.get(url, headers=headers(), params=params or None, timeout=45)
    except Exception as exc:                                        # noqa: BLE001
        return None, str(exc)[:80]
    if r.status_code != 200:
        return None, "HTTP %s" % r.status_code
    return r.json(), None


def ours(text):
    low = (text or "").lower()
    hits = [term for term in OURS if term in low]
    return "yes" if hits else "?"


def sweep(days):
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days)).isoformat()
    items, problems = [], []

    for full, why in WATCH:
        issues, error = get("https://api.github.com/repos/%s/issues" % full,
                            state="all", sort="updated", direction="desc", per_page=10)
        if error:
            problems.append("%s issues: %s" % (full, error))
        else:
            for issue in issues:
                if (issue.get("updated_at") or "") < since:
                    continue
                title = issue.get("title") or ""
                items.append({
                    "source": full, "why": why, "kind": "PR" if issue.get("pull_request") else "issue",
                    "what": "#%s %s" % (issue.get("number"), title[:110]),
                    "who": (issue.get("user") or {}).get("login"),
                    "when": (issue.get("updated_at") or "")[:16],
                    "url": issue.get("html_url"),
                    "ours": ours(title),
                })

        commits, error = get("https://api.github.com/repos/%s/commits" % full, per_page=5)
        if error:
            problems.append("%s commits: %s" % (full, error))
        else:
            for commit in commits:
                when = ((commit.get("commit") or {}).get("author") or {}).get("date") or ""
                if when < since:
                    continue
                message = ((commit.get("commit") or {}).get("message") or "").splitlines()[0]
                items.append({
                    "source": full, "why": why, "kind": "commit",
                    "what": message[:110],
                    "who": ((commit.get("commit") or {}).get("author") or {}).get("name"),
                    "when": when[:16],
                    "url": commit.get("html_url"),
                    "ours": ours(message),
                })

    items.sort(key=lambda row: row["when"], reverse=True)
    return items, problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--days", type=int, default=3)
    parser.add_argument("--json", default="", help="also write the raw sweep here")
    parser.add_argument("--all", action="store_true", help="print the undecided items too")
    args = parser.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    items, problems = sweep(args.days)
    print("ecosystem radar — last %d days — %d items from %d repositories"
          % (args.days, len(items), len(WATCH)))
    print()

    shown = [row for row in items if row["ours"] == "yes" or args.all]
    print("FOR US (%d of %d)" % (len(shown), len(items)))
    for row in shown[:20]:
        print("  %s  %-10s %-44s %s" % (row["when"], row["kind"], row["source"], row["what"]))
        print("      %s" % (row["url"] or ""))
    if not shown:
        print("  nothing matched the terms that make an item ours")

    if args.all:
        rest = [row for row in items if row["ours"] != "yes"]
        print()
        print("UNDECIDED (%d) — printed rather than dropped" % len(rest))
        for row in rest[:20]:
            print("  %s  %-10s %-44s %s" % (row["when"], row["kind"], row["source"], row["what"]))

    if problems:
        print()
        print("COULD NOT READ:")
        for line in problems:
            print("  ", line)

    if args.json:
        with io.open(args.json, "w", encoding="utf-8", newline="\n") as handle:
            json.dump({"generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
                       "days": args.days, "items": items, "problems": problems}, handle, indent=2)
            handle.write("\n")
        print()
        print("wrote", args.json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
