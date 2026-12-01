"""The smallest Explee test that answers whether their database is worth $30.

WHY THIS EXISTS. `docs/NEXT_ACTIONS.md` measured Explee's API from its own spec
and priced the whole job: the 40 x402 member domains into company profiles is
about 20 credits (~$0.53), and three decision-makers with verified emails at each
is about 180 credits (~$4.80) — both inside the $30 of free credit. What it could
not do is RUN, because the key is issued behind a signup.

So this is written and waiting. The moment `secrets/explee_api_key.txt` exists (or
`EXPLEE_API_KEY` is set), one command answers the only question that matters:
**is their database any good on financial institutions?** If it is thin on those,
that costs pennies and closes the subject.

THE HOST MATTERS AND THE NOTE OMITS IT. The paths in the note are written without
a host. Measured 01.12.2026:

    POST https://explee.com/public/api/v1/...        -> HTTP 404, an HTML page
    POST https://api.explee.com/public/api/v1/...    -> HTTP 401 {"detail":
                                                        "Missing API key"}

and the spec is at `https://api.explee.com/public/api/openapi.json` (71 paths).
A script written against `explee.com` would 404 and look like a bad key.

WHAT IT DELIBERATELY DOES NOT DO. Search and enrich only — find the named person
at a named company. **Not** the campaign machinery: the letters are this project's
asset precisely because they are researched and honest, and a volume campaign
would spend the one credential we have. This script never sends mail.

Usage:
    python scripts/explee_lead_probe.py --dry-run     # show the request, send nothing
    python scripts/explee_lead_probe.py               # the three-domain test
    python scripts/explee_lead_probe.py --domains a.com,b.com --titles "Head of Payments"
"""
from __future__ import annotations

import argparse
import io
import json
import os
import sys
import urllib.error
import urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY_FILE = os.path.join(REPO, "secrets", "explee_api_key.txt")
BASE = "https://api.explee.com/public/api/v1"

#: The three the note names as the cold-write problem: a payments network, a card
#: network and a wallet. If a 105M-company database cannot describe these three,
#: it will not describe the 40 x402 members either.
DEFAULT_DOMAINS = ("circle.com", "visa.com", "paypal.com")

#: Payments and partnership, in the words a person would use. The API matches
#: semantically, so "Head of Payments" also reaches "VP Payments".
DEFAULT_TITLES = ("Head of Payments", "VP Partnerships",
                  "Head of Business Development")

#: Their published rate, from the note: 0.5 credits per company found, and 0 for
#: a domain they do not have. Quoted so the cost of a run is stated, not guessed.
CREDITS_PER_COMPANY = 0.5
CREDITS_PER_PERSON = 0.5
USD_PER_CREDIT = 0.04 / 1.5          # $30 for 750 emails at 1.5 credits each


def load_key(path: str = KEY_FILE) -> str:
    """The key, from the gitignored file or the environment. Never printed."""
    if os.path.isfile(path):
        with io.open(path, encoding="utf-8") as handle:
            key = handle.read().strip()
        if key:
            return key
    return (os.getenv("EXPLEE_API_KEY") or "").strip()


def companies_payload(domains) -> dict:
    return {"domains": list(domains)}


def people_payload(domains, titles, per_company: int = 3) -> dict:
    return {"domains": list(domains), "job_titles": list(titles),
            "people_per_company": int(per_company)}


def estimate_credits(companies_found: int, people_found: int) -> float:
    return (companies_found * CREDITS_PER_COMPANY
            + people_found * CREDITS_PER_PERSON)


def post(endpoint: str, payload: dict, key: str):
    data = json.dumps(payload).encode()
    request = urllib.request.Request(
        "%s/%s" % (BASE, endpoint), data=data, method="POST",
        headers={"Content-Type": "application/json",
                 "Accept": "application/json",
                 "X-API-Key": key,
                 "User-Agent": "kristo/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            return response.status, json.loads(response.read().decode())
    except urllib.error.HTTPError as error:
        raw = error.read().decode("utf-8", "replace")
        try:
            return error.code, json.loads(raw)
        except ValueError:
            return error.code, {"raw": raw[:300]}
    except Exception as exc:                                       # noqa: BLE001
        return None, {"error": str(exc)}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--domains", default=",".join(DEFAULT_DOMAINS))
    parser.add_argument("--titles", default="|".join(DEFAULT_TITLES))
    parser.add_argument("--per-company", type=int, default=3)
    parser.add_argument("--dry-run", action="store_true",
                        help="print the two requests and send nothing")
    args = parser.parse_args(argv)

    domains = [d.strip() for d in args.domains.split(",") if d.strip()]
    titles = [t.strip() for t in args.titles.replace(",", "|").split("|")
              if t.strip()]

    first = companies_payload(domains)
    second = people_payload(domains, titles, args.per_company)
    print("host      : %s" % BASE)
    print("domains   : %s" % ", ".join(domains))
    print("titles    : %s" % ", ".join(titles))
    print()
    print("POST search/companies-by-domains  %s" % json.dumps(first))
    print("POST search/people-by-domains     %s" % json.dumps(second))
    print()
    print("ceiling   : %.1f credits (~$%.2f) if every domain and every person is "
          "found; a domain they do not have costs nothing"
          % (estimate_credits(len(domains), len(domains) * args.per_company),
             estimate_credits(len(domains),
                              len(domains) * args.per_company) * USD_PER_CREDIT))

    if args.dry_run:
        print()
        print("dry run: nothing sent, no key needed")
        return 0

    key = load_key()
    if not key:
        print()
        print("no key. Put it in %s (gitignored) or set EXPLEE_API_KEY."
              % os.path.relpath(KEY_FILE, REPO))
        print("It is issued at explee.com/app-auto-gtm/api-keys and carries $30 "
              "of free credit.")
        return 2

    print()
    print("key       : %d characters, prefix %s... (never printed in full)"
          % (len(key), key[:4]))
    print()
    print("=== companies by domains ===")
    status, body = post("search/companies-by-domains", first, key)
    print("HTTP %s" % status)
    if status != 200:
        print(json.dumps(body, indent=2)[:600])
        return 1
    found = body.get("companies") or body.get("results") or body.get("data") or []
    print("companies returned: %s" % (len(found) if isinstance(found, list)
                                      else "?"))
    if isinstance(found, list):
        for company in found[:10]:
            if isinstance(company, dict):
                print("   %-24s %-34s %s"
                      % (str(company.get("domain") or company.get("name"))[:24],
                         str(company.get("name") or "")[:34],
                         str(company.get("industry") or
                             company.get("employee_count") or "")[:30]))
        missing = [d for d in domains
                   if not any(str((c or {}).get("domain", "")).lower() == d.lower()
                              for c in found if isinstance(c, dict))]
        if missing:
            print("   NOT FOUND: %s" % ", ".join(missing))

    print()
    print("=== people by domains ===")
    status, body = post("search/people-by-domains", second, key)
    print("HTTP %s" % status)
    if status != 200:
        print(json.dumps(body, indent=2)[:600])
        return 1
    people = body.get("people") or body.get("results") or body.get("data") or []
    print("people returned: %s" % (len(people) if isinstance(people, list) else "?"))
    if isinstance(people, list):
        for person in people[:15]:
            if isinstance(person, dict):
                print("   %-26s %-34s %s"
                      % (str(person.get("full_name") or
                             person.get("name") or "")[:26],
                         str(person.get("job_title") or
                             person.get("title") or "")[:34],
                         str(person.get("linkedin_url") or
                             person.get("company_domain") or "")[:46]))
    print()
    print("Nothing was enriched and nothing was sent. Emails cost 1.5 credits "
          "each and are a separate decision.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
