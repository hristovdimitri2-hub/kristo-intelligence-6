"""Read, and if told to, DELETE individual environment variables on a Render service.

WHY THIS EXISTS. The AI vendor was removed from this repository on 28.12.2026: `services/ai_engine.py`
is deleted, the eight `GLM_*`/`OPENROUTER_*` settings are gone from `config.py`, and
`tests/test_no_ai_provider_dependency.py` proves no code reads them. **The keys still sit in Render,
where they are a live credential for a service nothing calls.** *The owner asked not to depend on other
programs; a key left in a dashboard is a dependency waiting to be wired back up.* The owner was going
to delete them by hand — this does it instead, which is the point of the exercise.

WHAT IT WILL NOT DO.

* **It never prints a value.** Names, whether a value is present, and its length. *A length proves the
  value arrived and tells a reader almost nothing.*
* **It never writes.** There is no `--set`. `render_env_sync.py` next door does that, and it is a
  loaded gun: it pushes the working copy's `.env` straight to production. This one can only read and
  remove named keys.
* **It refuses to delete anything not named on the command line**, one key at a time, and it prints
  the service's own name and id first so the target is visible before anything is touched.
* **`--delete` needs `--yes`.** *A deletion flag that acts on its own is a deletion flag that acts by
  accident.*

    python scripts/render_env_vars.py --list
    python scripts/render_env_vars.py --find GLM --find OPENROUTER
    python scripts/render_env_vars.py --delete GLM_API_KEY --yes
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.render.com/v1"
ROOT = Path(__file__).resolve().parent.parent
SERVICE_NAME = "kristo-intelligence-api"


def _key() -> str:
    for candidate in (ROOT / "secrets" / "render_api_key.txt",):
        if candidate.exists():
            text = candidate.read_text(encoding="utf-8").strip()
            if text:
                return text.split()[0]
    raise SystemExit("no Render API key in secrets/render_api_key.txt")


def call(method: str, path: str, key: str, body: dict | None = None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, method=method, headers={
        "Authorization": f"Bearer {key}",
        "Accept": "application/json",
        "Content-Type": "application/json",
    })
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            raw = resp.read().decode("utf-8", "replace")
            return resp.status, (json.loads(raw) if raw.strip() else None)
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")


def resolve_service(key: str, wanted: str) -> tuple[str, str]:
    """Return (id, name) for the service whose name matches exactly. Never guesses."""
    status, data = call("GET", "/services?limit=100", key)
    if status != 200 or not isinstance(data, list):
        raise SystemExit("could not list services: %s %s" % (status, data))
    names = []
    for row in data:
        service = row.get("service") or row
        name = (service.get("name") or "").strip()
        names.append(name)
        if name == wanted:
            return service.get("id"), name
    raise SystemExit("no service named %r. Services visible to this key:\n  %s"
                     % (wanted, "\n  ".join(sorted(n for n in names if n))))


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--service", default=SERVICE_NAME, help="exact Render service name")
    ap.add_argument("--list", action="store_true", help="print names only; never values")
    ap.add_argument("--find", action="append", default=[], help="substring of a NAME to show")
    ap.add_argument("--delete", action="append", default=[], help="exact key to delete")
    ap.add_argument("--yes", action="store_true", help="required for --delete")
    ap.add_argument("--deploys", action="store_true",
                    help="print the newest deploys with their status, then stop")
    args = ap.parse_args()

    key = _key()
    service_id, name = resolve_service(key, args.service)
    print("service: %s" % name)
    print("id:      %s" % service_id)
    print("        (this is the only service this run will touch)\n")

    # ── A CHANGE HERE REDEPLOYS THE SERVICE, SO THE DEPLOY IS PART OF THE CHANGE ──
    #
    # *Deleting an environment variable is not finished when the API says 204: it is finished when the
    # service that redeployed around it is serving again.* Without this, a deletion that broke the
    # deploy would look exactly like a deletion that worked.
    if args.deploys:
        status, data = call("GET", f"/services/{service_id}/deploys?limit=5", key)
        if status != 200 or not isinstance(data, list):
            raise SystemExit("could not read deploys: %s %s" % (status, data))
        for row in data:
            deploy = row.get("deploy") or row
            print("  %-24s %-11s %s  %s" % (
                deploy.get("id"), deploy.get("status"),
                (deploy.get("finishedAt") or deploy.get("createdAt") or "")[:19],
                (deploy.get("commit") or {}).get("message", "").split("\n")[0][:60]))
        return 0

    status, data = call("GET", f"/services/{service_id}/env-vars?limit=100", key)
    if status != 200 or not isinstance(data, list):
        raise SystemExit("could not read env vars: %s %s" % (status, data))
    rows = []
    for row in data:
        var = row.get("envVar") or row
        rows.append((var.get("key") or "", var.get("value")))
    rows.sort()

    print("%d environment variable(s) on this service" % len(rows))
    for key_name, value in rows:
        hit = (not args.find) or any(term.lower() in key_name.lower() for term in args.find)
        if args.list or args.find:
            if hit:
                print("  %-34s %s" % (key_name, "%d chars" % len(value or "")))
    print("  (values are never printed, by design)")

    if not args.delete:
        return 0
    if not args.yes:
        raise SystemExit("--delete needs --yes; nothing was removed.")

    present = {k for k, _ in rows}
    print("\ndeleting %d named key(s)" % len(args.delete))
    failures = 0
    for target in args.delete:
        if target not in present:
            print("  -   %-34s not present, nothing to delete" % target)
            continue
        code, body = call("DELETE", f"/services/{service_id}/env-vars/{target}", key)
        if code in (200, 204):
            print("  ok  %-34s deleted (HTTP %s)" % (target, code))
        else:
            failures += 1
            print("  !!  %-34s refused (HTTP %s) %s" % (target, code, body))

    print("\nA Render env-var change REDEPLOYS the service. That is expected here:")
    print("  the code stopped reading these on 28.12.2026, and the deploy is the proof.")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
