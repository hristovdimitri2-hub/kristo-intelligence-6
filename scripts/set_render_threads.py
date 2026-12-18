"""TASK 5a -- `--threads 16`, changed where it RUNS.

The measurement that justifies it (HANDOVER 63f): gunicorn runs `--workers 1 --threads 8`,
and on 17.12.2026 at 07:21:26 FOURTEEN requests arrived inside one second against those eight
threads. The excess waited on a thread, and the buyer's first paid call took 15.56 s.

Why threads and not workers, restated because it is the whole decision: `_start_background_threads`
starts a blockchain monitor, an arb radar, a dashboard scan and a keep-alive, and every gunicorn
WORKER would run its own set. `KRISTO_DISABLE_BACKGROUND_THREADS` exists because a second
process doubles all of that. Threads share one interpreter, so raising them adds request slots
without multiplying background work.

WHAT THIS SCRIPT DOES AND DOES NOT DO. It changes the START COMMAND on the Render service --
a deploy-configuration field, not a plan or a price. It does not touch the plan, the instance
count, or any secret. The change is reversible with the same call.

--check    print the current command and what would change, change nothing
           (the default)
--apply    set the command
"""
import json
import sys
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
SERVICE = "srv-d9maroe7bikc73adkaug"
OLD = "--workers 1 --threads 8"
NEW = "--workers 1 --threads 16"


def key():
    with open("secrets/render_api_key.txt", encoding="utf-8") as fh:
        return fh.read().strip()


def call(url, method="GET", payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        url, data=data, method=method,
        headers={"Authorization": "Bearer " + key(),
                 "Accept": "application/json",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        body = r.read().decode()
        return r.status, (json.loads(body) if body.strip() else {})


st, d = call("https://api.render.com/v1/services/%s" % SERVICE)
s = d.get("service") or d
sd = s.get("serviceDetails") or {}
current = (sd.get("envSpecificDetails") or {}).get("startCommand") or ""
print("service :", s.get("name"))
print("plan    :", sd.get("plan"))
print("current :", current)

if NEW in current:
    print("\nalready on --threads 16. Nothing to do.")
    raise SystemExit(0)
if OLD not in current:
    print("\nthe current command does not contain %r -- refusing to guess." % OLD)
    print("set it by hand, or update this script to the value that is actually there.")
    raise SystemExit(2)

print("\nproposed: %s" % current.replace(OLD, NEW))
if "--apply" not in sys.argv:
    print("\nDRY RUN. add --apply to set it.")
    raise SystemExit(0)

new_cmd = current.replace(OLD, NEW)
st, resp = call("https://api.render.com/v1/services/%s" % SERVICE, "PATCH",
                {"serviceDetails": {"envSpecificDetails": {"startCommand": new_cmd}}})
print("\nPATCH -> HTTP %s" % st)

st, d2 = call("https://api.render.com/v1/services/%s" % SERVICE)
s2 = d2.get("service") or d2
sd2 = s2.get("serviceDetails") or {}
now = (sd2.get("envSpecificDetails") or {}).get("startCommand") or ""
print("read back:", now)
print("VERIFIED  : the service now runs --threads 16" if NEW in now
      else "NOT APPLIED -- read back does not match")
