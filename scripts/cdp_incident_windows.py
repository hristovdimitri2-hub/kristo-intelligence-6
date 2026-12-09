# -*- coding: utf-8 -*-
"""Every CDP incident window, measured against our own ledger.

WHY THIS EXISTS. Two CDP outages have now been looked at by hand, and both times the window
was found the same way — the owner saw it in a Discord channel:

  * 05.12, the announced maintenance window 15:00-19:00Z. Measured; quiet.
  * **the incident that was NOT measured**: `Delayed Sends - Ethereum and Base Networks`,
    2026-12-04 17:25-18:51 PST = 05.12 01:25-02:51 UTC. Base is where every one of our
    settlements happens, and it arrived only as a Discord mention, so **the window that was
    checked and the window that happened were different windows.**

That is a gap in the instrument, not in the rail. `status.coinbase.com/api/v2/incidents.json`
is machine-readable and returns the incidents with their start and resolution times, so the
windows no longer have to come from a chat client.

WHAT IT ASKS, for every incident in the lookback: **during that window, did anybody try to
pay, and did any attempt fail?** Each window is measured against the same clock window one
day earlier, because traffic has a daily shape and a quiet window proves nothing on its own.

WHAT IT REFUSES TO SAY. A window with zero attempts is not a pass. It is an unexercised rail,
and this prints it that way — the same distinction the CDP maintenance window needed.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "scripts"))

INCIDENTS_URL = "https://status.coinbase.com/api/v2/incidents.json"
UA = "Mozilla/5.0 (compatible; kristo-intelligence/1.0; +https://kristo-intelligence-api.onrender.com)"

#: Incident titles that touch a chain we settle on. **Base is the only one we settle on, but
#: Ethereum is included because USDC liquidity and our own funding move through it, and a
#: `Delayed Sends` on Ethereum is a settlement risk for a Base-only seller too.
CHAIN_HINTS = ("base", "ethereum", "eth ", "erc-20", "erc20", "usdc", "sends", "receives")

#: SIX subqueries, each taking the same two boundaries — so the placeholders are POSITIONAL.
#: The first version used `%(f)s` named parameters and raised `KeyError: 'attempts'`, because
#: `build_demand_census._db` applies its own `%` formatting on the way in: **a helper that
#: formats a string cannot be handed a string that formats itself.** The same trap as the
#: `--days` block divisor earlier in this project — a layer doing something the caller assumed
#: it did not.
SQL_TEMPLATE = """
    SELECT
      (SELECT count(*) FROM payment_attempts
        WHERE ts::timestamptz >= '%s'::timestamptz
          AND ts::timestamptz <  '%s'::timestamptz)                  AS attempts,
      (SELECT count(*) FROM payment_attempts
        WHERE ts::timestamptz >= '%s'::timestamptz
          AND ts::timestamptz <  '%s'::timestamptz
          AND outcome = 'settled')                                    AS settled,
      (SELECT count(*) FROM payment_attempts
        WHERE ts::timestamptz >= '%s'::timestamptz
          AND ts::timestamptz <  '%s'::timestamptz
          AND outcome <> 'settled')                                   AS refused,
      (SELECT count(*) FROM onchain_sales
        WHERE ts::timestamptz >= '%s'::timestamptz
          AND ts::timestamptz <  '%s'::timestamptz)                  AS sales,
      (SELECT count(*) FROM request_log
        WHERE ts::timestamptz >= '%s'::timestamptz
          AND ts::timestamptz <  '%s'::timestamptz
          AND status_code = 402)                                      AS challenges,
      (SELECT count(*) FROM request_log
        WHERE ts::timestamptz >= '%s'::timestamptz
          AND ts::timestamptz <  '%s'::timestamptz
          AND status_code >= 500)                                     AS server_errors
"""


def fetch_incidents():
    request = urllib.request.Request(INCIDENTS_URL)
    request.add_header("User-Agent", UA)
    request.add_header("Accept", "application/json")
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.loads(response.read().decode("utf-8", "replace"))


def _when(value):
    """Coinbase's timestamps carry a -08:00 offset. Normalise to UTC, or return None."""
    if not value:
        return None
    try:
        return datetime.fromisoformat(value).astimezone(timezone.utc)
    except ValueError:
        return None


def windows(incidents, lookback_days, now=None):
    """(name, from, to, touches_our_chain) for every incident inside the lookback."""
    now = now or datetime.now(timezone.utc)
    floor = now - timedelta(days=lookback_days)
    out = []
    for incident in incidents:
        started = _when(incident.get("created_at"))
        if started is None or started < floor:
            continue
        ended = _when(incident.get("resolved_at")) or now
        if ended < started:
            ended = started
        name = (incident.get("name") or "").strip()
        lowered = name.lower()
        touches = any(hint in lowered for hint in CHAIN_HINTS)
        out.append((name, started, ended, touches))
    return sorted(out, key=lambda row: row[1], reverse=True)


def measure(census, frm, to):
    args = (frm.isoformat(), to.isoformat()) * 6
    return (census._db({"w": SQL_TEMPLATE % args}).get("w") or [{}])[0]


def window_queries(rows):
    """ONE statement per window AND per control, so the whole check is ONE Render job.

    MEASURED 09.12.2026, and it is why the scheduled run took 15m35s. `measure()` opens a
    Render one-off job and polls it for up to five minutes, and the loop called it **twice
    per incident** — so eight incidents meant sixteen jobs, sixteen poll loops, and a
    fifteen-minute alarm for a computation that the database answers in seconds. A daily
    alarm that takes fifteen minutes is an alarm a runner will queue behind.

    This returns the same queries in one dict, which `_db` runs in a single job: measured
    that way, the eight windows of the last 14 days answered in one call.
    """
    sql, order = {}, []
    for index, (_name, started, ended, _touches) in enumerate(rows):
        control = (started - timedelta(days=1), ended - timedelta(days=1))
        for label, (frm, to) in (("w%d" % index, (started, ended)),
                                 ("c%d" % index, control)):
            sql[label] = SQL_TEMPLATE % ((frm.isoformat(), to.isoformat()) * 6)
        order.append(index)
    return sql, order


def is_costly(row, touches_our_chain):
    """Did this incident window cost us a settlement?

    A REFUSAL INSIDE AN INCIDENT ON **OUR** CHAIN, and nothing else. The first version
    failed on any window containing a refusal, and on 09.12.2026 that made it wrong in
    the direction that matters: the run failed on **"Degraded Performance - EFT
    Deposits"** — a fiat bank-transfer outage, which cannot cause a Base settlement to
    be refused — because it contained 7 refusals. Our own refusal rate is about 2 a day
    (14 refused over 7 days), so 7 in a 3.3-day window is the ordinary rate, not an
    effect; the control window simply happened to be quiet.

    *A guard that fails for a reason its name does not describe is the wolf-crying
    failure this alarm was built to avoid, one layer down.* A refusal in a window that
    does not name Base or Ethereum is printed as context and is **not** evidence about
    that incident.
    """
    return bool(touches_our_chain and row.get("refused"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--days", type=int, default=14,
                        help="how far back to look for incidents")
    parser.add_argument("--check", action="store_true",
                        help="exit 1 if any incident window contains a REFUSED settlement — "
                             "i.e. an incident that actually cost us a sale")
    parser.add_argument("--json-out", default="", help="write the report here")
    args = parser.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    import build_demand_census as census

    # A CHECK THAT CANNOT RUN MUST SAY SO, AND MUST NOT PASS.
    #
    # This reads the production ledger. **The credential a RUNNER needs is `RENDER_API_KEY`**
    # — corrected 09.12.2026. The comment here used to say "DATABASE_URL as a repository
    # secret", and that was wrong twice: the SELECT runs inside a Render one-off job, where
    # Render supplies the database URL itself, and `build_demand_census._key()` opened
    # `secrets/render_api_key.txt`, a **gitignored file that cannot exist on a runner**. So
    # the scheduled job was red every day since it was added, its contract says a red run
    # means an incident cost a settlement, and its actual reason was printed to stdout that
    # the mail does not carry. *That is the wolf-crying failure `label-windows.yml` exists to
    # avoid, and it is why the workflow now has a step whose NAME says the credential is
    # missing.*
    #
    # THE CHECK TESTS THE CAPABILITY, NOT A PROXY. The first version read `os.getenv`, which is
    # **unset at this point even locally**, because `build_demand_census` loads `.env` on its
    # way in. So it reported CANNOT CHECK on a machine where the ledger was perfectly readable —
    # a guard that fires on the wrong condition is worse than none, because the next reader
    # believes it. This asks the ledger a question small enough to fail fast and real enough to
    # mean something.
    try:
        census._db({"probe": "SELECT count(*) AS n FROM payment_attempts"})
    except Exception as exc:                                       # noqa: BLE001
        # THE REASON GOES INTO AN ANNOTATION, NOT ONLY INTO THE LOG. The scheduled job ran this
        # on 07.12.2026 and failed with two annotations that said only "Process completed with
        # exit code 2" — while the sentence explaining it went to stdout, **and the job log needs
        # admin rights on the repository.** So the failure was unreadable by exactly the reader
        # most likely to fix it: the same defect as "read the job log" in `ci.yml`, one job over.
        # `::error::` in stdout is how a message reaches the checks UI.
        message = ("CANNOT CHECK: the production ledger is not reachable (%s). Every incident "
                   "window would be reported as unmeasured, which is not the same as clear. "
                   "**This is not an incident that cost a settlement.** The scheduled job needs "
                   "RENDER_API_KEY as a repository secret — the SELECT runs inside a Render "
                   "one-off job, so the database URL is not the credential a runner needs; by "
                   "hand, run this from the project root where secrets/ provides the key."
                   % type(exc).__name__)
        print(message)
        print("::error::" + message)
        return 2

    incidents = fetch_incidents().get("incidents") or []
    rows = windows(incidents, args.days)
    print("CDP incidents in the last %d days: %d" % (args.days, len(rows)))
    print()

    # ONE JOB FOR EVERY WINDOW. See `window_queries` — sixteen Render jobs is fifteen
    # minutes of a daily alarm for a computation the database answers in seconds.
    queries, order = window_queries(rows)
    measured = census._db(queries) if queries else {}

    report, costly = [], []
    for index, (name, started, ended, touches) in enumerate(rows):
        row = (measured.get("w%d" % index) or [{}])[0]
        control = (measured.get("c%d" % index) or [{}])[0]
        minutes = int((ended - started).total_seconds() // 60)
        flag = "CHAIN" if touches else "     "
        print("%s  %s" % (flag, name))
        print("        window  %s -> %s  (%d min)"
              % (started.isoformat(timespec="minutes"), ended.isoformat(timespec="minutes"),
                 minutes))
        print("        ours    attempts %(attempts)s  settled %(settled)s  refused %(refused)s  "
              "sales %(sales)s  402s %(challenges)s  5xx %(server_errors)s" % row)
        print("        control attempts %(attempts)s  settled %(settled)s  refused %(refused)s  "
              "sales %(sales)s  402s %(challenges)s  5xx %(server_errors)s" % control)
        if is_costly(row, touches):
            print("        ** REFUSED SETTLEMENTS DURING A CHAIN INCIDENT — this incident "
                  "cost us a sale **")
            costly.append(name)
        elif row.get("refused"):
            print("        (refusals in this window are OUR ordinary rate, not this "
                  "incident: it does not name Base or Ethereum, so it cannot explain a "
                  "refusal on our rail — context, not a failure)")
        elif not row.get("attempts"):
            print("        (no payment attempt was made, so this window is UNEXERCISED — "
                  "it is not a pass)")
        report.append({"name": name, "touches_our_chain": touches,
                       "from": started.isoformat(), "to": ended.isoformat(),
                       "minutes": minutes, "ours": row, "control": control})

    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8", newline="\n") as handle:
            json.dump({"generated_at": datetime.now(timezone.utc).isoformat(),
                       "lookback_days": args.days, "incidents": report}, handle, indent=2)
            handle.write("\n")
        print("\nwrote %s" % args.json_out)

    if args.check:
        if costly:
            print("\nFAIL: %d incident window(s) ON OUR CHAIN contain a refused settlement: %s"
                  % (len(costly), costly))
            return 1
        print("\nno incident on our chain contains a refused settlement")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
