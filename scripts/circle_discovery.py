"""Circle's Agent Marketplace, read from the outside. Read-only, no key, nothing paid.

Usage:
    python scripts/circle_discovery.py --are-we-in-it
    python scripts/circle_discovery.py --shape
    python scripts/circle_discovery.py --find kristo
    python scripts/circle_discovery.py --provider Orthogonal

WHY THIS EXISTS. `GET https://api.circle.com/v2/x402/discovery/resources` is a public,
unauthenticated, machine-readable catalogue of x402 services that accept USDC, run by the
company that issues USDC. On 29.12.2026 it held **3,829 listings from 57 providers**, and
this project was in none of them — measured, not assumed. *The measurement took four
one-off snippets in a shell, which is how a fact becomes unreproducible: nobody can check
"we are not listed" next week without retyping the query.*

WHAT IT CAN AND CANNOT SAY. Discovery tells you what a service **declares**: its price, its
network, its payout wallet, its category, and — for 3% of listings — a JSON Schema for the
response. It says nothing about whether a paid call **delivers**, because no field in the
catalogue carries that. *This tool is therefore a presence check and a shape measurement,
never a quality score, and it prints that limit rather than leaving it to the reader.*

The catalogue is curated and sanctions-screened on the seller side: a service appears only
after the intake form is reviewed, and it is dropped when it stops answering. So "absent"
here means "not submitted or not approved", not "not discoverable elsewhere".
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

ENDPOINT = "https://api.circle.com/v2/x402/discovery/resources"
AGENT = {"User-Agent": "kristo-intelligence-read-only"}

#: Printed by every run, and asserted by a test, because this catalogue is easy to
#: mistake for a quality signal and it is not one.
LIMIT = (
    "LIMIT: this reads what a service DECLARES -- price, network, wallet, category, and\n"
    "for 3% of listings a response schema. No field here says whether a PAID call\n"
    "delivered anything, so a listing is presence and never a quality score."
)


def fetch(**params):
    url = ENDPOINT + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=AGENT)
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as exc:
        return {"error": "HTTP %s" % exc.code,
                "body": exc.read().decode("utf-8", "replace")[:400]}
    except Exception as exc:  # noqa: BLE001
        return {"error": repr(exc)}


def provider_of(item):
    return ((item.get("metadata") or {}).get("provider") or {})


def are_we_in_it(pay_to: str, host: str) -> int:
    """Three independent ways of looking for ourselves, because one is not a search."""
    print("looking for our own service three ways")
    found = 0
    for label, params in (("by our payout wallet", {"payTo": pay_to, "limit": 5}),
                          ("by our host name in free text", {"query": host, "limit": 5}),
                          ("by our product name", {"query": "kristo", "limit": 5})):
        data = fetch(**params)
        total = (data.get("pagination") or {}).get("total")
        print("  %-32s total=%s" % (label, total if total is not None else data.get("error")))
        if total:
            found += total
            for item in (data.get("items") or []):
                print("      %s | %s" % (item.get("resource"),
                                         provider_of(item).get("name")))
    print("")
    print("VERDICT: %s" % ("present" if found else "NOT in Circle's catalogue"))
    print(LIMIT)
    return 0


def shape() -> int:
    """The catalogue's own shape: how many, from how many, and how thin the schemas are."""
    offset = 0
    providers = collections.Counter()
    categories = collections.Counter()
    total = None
    listings = 0
    with_output = 0
    with_named_fields = 0
    while True:
        data = fetch(limit=200, offset=offset)
        items = data.get("items") or []
        if not items:
            break
        if total is None:
            total = (data.get("pagination") or {}).get("total")
        for item in items:
            listings += 1
            prov = provider_of(item)
            providers[prov.get("name")] += 1
            categories[prov.get("category")] += 1
            out = (item.get("metadata") or {}).get("output")
            if isinstance(out, dict) and out:
                with_output += 1
                if out.get("properties") or out.get("required"):
                    with_named_fields += 1
        offset += 200
        if offset > 20000:
            break
    print("pagination says      : %s listings" % total)
    print("counted              : %d listings from %d providers"
          % (listings, len([p for p in providers if p])))
    top = providers.most_common(3)
    share = 100.0 * sum(n for _, n in top) / max(listings, 1)
    print("most listings        : %s" % ", ".join("%s %d" % (p, n) for p, n in top))
    print("their share          : %.1f%% of all listings" % share)
    print("carrying an output schema : %d (%.1f%%)"
          % (with_output, 100.0 * with_output / max(listings, 1)))
    print("  of those, naming fields : %d (%.1f%%)"
          % (with_named_fields, 100.0 * with_named_fields / max(listings, 1)))
    print("categories returned  : %s" % ", ".join(
        "%s %d" % (c, n) for c, n in categories.most_common()))
    print("")
    print(LIMIT)
    return 0


def find(text: str) -> int:
    data = fetch(query=text, limit=50)
    print("query=%s total=%s" % (text, (data.get("pagination") or {}).get("total")))
    for item in (data.get("items") or []):
        prices = [a.get("amount") for a in (item.get("accepts") or [])]
        print("  %-64s %-18s %s" % (item.get("resource"), provider_of(item).get("name"),
                                    prices))
    print("")
    print(LIMIT)
    return 0


def by_provider(name: str) -> int:
    """Every listing whose provider name matches, by scanning — there is no such filter."""
    offset = 0
    hits = 0
    while True:
        data = fetch(limit=200, offset=offset)
        items = data.get("items") or []
        if not items:
            break
        for item in items:
            if (provider_of(item).get("name") or "").lower() == name.lower():
                hits += 1
                if hits <= 10:
                    prices = [a.get("amount") for a in (item.get("accepts") or [])]
                    print("  %-64s %s" % (item.get("resource"), prices))
        offset += 200
        if offset > 20000:
            break
    print("%s: %d listings" % (name, hits))
    print("")
    print(LIMIT)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--are-we-in-it", action="store_true",
                        help="look for this project by wallet, host and name")
    parser.add_argument("--shape", action="store_true",
                        help="how big the catalogue is and how thin its schemas are")
    parser.add_argument("--find", metavar="TEXT", help="free-text search")
    parser.add_argument("--provider", metavar="NAME", help="every listing by one provider")
    parser.add_argument("--pay-to", default=None,
                        help="wallet to look for; defaults to the configured receiver")
    parser.add_argument("--host", default="kristo-intelligence-api.onrender.com")
    args = parser.parse_args()

    if args.are_we_in_it:
        pay_to = args.pay_to
        if pay_to is None:
            sys.path.insert(0, ".")
            import config  # noqa: PLC0415 -- read, never typed, per the project's rule
            pay_to = config.get_base_fee_receiver()
        print("receiver read from config, ending ...%s" % pay_to[-6:])
        return are_we_in_it(pay_to, args.host)
    if args.shape:
        return shape()
    if args.find:
        return find(args.find)
    if args.provider:
        return by_provider(args.provider)
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
