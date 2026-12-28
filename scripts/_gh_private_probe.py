"""Can either token see the private repository's secrets and workflow runs?

WHY THIS EXISTS. `foresight-oracle` is private, and the standing note says both tokens are refused on
it -- *"403/404 on repository administration, Actions secrets, check-runs, and any private repo"*. **A
note is a pointer, not a measurement, and this one has a cost attached: it puts four deletions
(`GLM_*`, `OPENROUTER_*`, `WEEKLY_BUDGET_USD`) on the owner's list that this session might be able to
do itself.** *The owner's instruction is not to hand him work that a script can do.*

Names only, never values. Read-only: no writes, no deletions.
"""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

TOKENS = Path("secrets/github_token.txt").read_text(encoding="utf-8").split()
LABELS = ["fine-grained", "classic"]
REPO = "hristovdimitri2-hub/foresight-oracle"


def get(token: str, path: str):
    req = urllib.request.Request("https://api.github.com" + path, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "kristo-intelligence-6-probe",
    })
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")[:200]
    except Exception as exc:                                          # noqa: BLE001
        return 0, f"{type(exc).__name__}: {exc}"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    for label, token in zip(LABELS, TOKENS):
        print("=" * 70)
        print("token: %s (value never printed)" % label)
        code, body = get(token, f"/repos/{REPO}")
        print("  GET /repos/%s -> %s %s" % (
            REPO, code,
            body.get("full_name") if isinstance(body, dict) else str(body)[:120]))

        code, body = get(token, f"/repos/{REPO}/actions/secrets")
        if code == 200 and isinstance(body, dict):
            names = sorted(s.get("name", "") for s in body.get("secrets", []))
            print("  actions/secrets -> 200, %d secret(s):" % len(names))
            for name in names:
                print("      %-28s updated %s" % (name, ""))
            print("      (names only; values are not readable through any API)")
        else:
            print("  actions/secrets -> %s %s" % (code, str(body)[:140]))

        code, body = get(token, f"/repos/{REPO}/actions/runs?per_page=5")
        if code == 200 and isinstance(body, dict):
            print("  actions/runs -> 200, newest runs:")
            for run in body.get("workflow_runs", [])[:5]:
                print("      %-10s %-9s %-10s %s" % (
                    str(run.get("id")), run.get("status"), run.get("conclusion"),
                    str(run.get("name"))[:28]))
        else:
            print("  actions/runs -> %s %s" % (code, str(body)[:140]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
