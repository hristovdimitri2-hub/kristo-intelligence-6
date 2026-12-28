"""Why a CI run went red: the jobs, and the annotations that name the failing tests.

Read-only, classic token. Annotations are the part that matters: *a red cross is not a
finding, and the failing test's own words are.*

    python scripts/_ci_why.py 1c3da60          # most recent run for that sha
"""
from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

TOKENS = Path("secrets/github_token.txt").read_text(encoding="utf-8").split()
REPO = "hristovdimitri2-hub/kristo-intelligence-6"


def get(url: str, token: str) -> object:
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "kristo-ci-why",
    })
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sha = sys.argv[1] if len(sys.argv) > 1 else ""
    runs = get(f"https://api.github.com/repos/{REPO}/actions/runs?per_page=20",
               TOKENS[1])["workflow_runs"]
    run = next((r for r in runs if sha and r["head_sha"].startswith(sha)), None) or runs[0]
    print(f"run {run['head_sha'][:8]} {run['name']} {run['status']} {run.get('conclusion')}")
    print(f"  {run['html_url']}")
    jobs = get(f"https://api.github.com/repos/{REPO}/actions/runs/{run['id']}/jobs",
               TOKENS[1])["jobs"]
    for job in jobs:
        print(f"\n  JOB {job['name']}: {job['status']} {job.get('conclusion')} "
              f"(id {job['id']})")
        for step in job.get("steps", []):
            if step.get("conclusion") not in ("success", "skipped", None):
                print(f"    step {step['number']} {step['name']}: {step['conclusion']}")
        if job.get("conclusion") == "failure":
            try:
                ann = get(f"https://api.github.com/repos/{REPO}/check-runs/{job['id']}"
                          f"/annotations", TOKENS[1])
            except Exception as exc:                       # noqa: BLE001
                print(f"    (annotations unavailable: {exc})")
                continue
            for a in ann[:20]:
                path = a.get("path") or "-"
                print(f"    [{a.get('annotation_level')}] {path}:{a.get('start_line')} "
                      f"{a.get('title') or ''}")
                message = (a.get("message") or "").strip().replace("\n", "\n      ")
                print(f"      {message[:1500]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
