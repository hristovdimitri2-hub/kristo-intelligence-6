"""Measure EVERY wallet we call external as a PAYER, and say which are not customers.

WHY THIS EXISTS. `0x171d8021b98c53dcbb3c9c30cbbbeb1b01850fca` was classified `external` — our
dashboard's word for a real customer — and it pays **396 distinct payees** and 89.42 USDC in
thirty days. It is a market-wide sampler, and our own `CRAWLER_MIN_RECEIVERS = 50` exists to
catch exactly that. It was applied **by hand, in September, to two wallets**, and never to the
rest.

So the headline "8 genuine third-party wallets, 0.101 USDC" may be counting samplers as
customers, and there was no way to tell without looking at what each wallet PAYS OUT rather
than what it pays US. `scripts/what_a_payer_pays.py` does one wallet; this does all of them and
prints the verdict, because a rule that has to be remembered is a rule that gets missed.

WHAT IT DOES NOT DO. It does not reclassify anything by itself — it prints what the fingerprint
says, so that a human (or a later, deliberate change) decides. Reclassification touches a
published number, and a published number is not changed by a scanner as a side effect.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

#: Our own threshold, taken from the code rather than retyped: `scripts/competitor_recon.py`
#: defines it and records why (17.09: "125 outgoing USDC transfers to 98 DISTINCT receivers in
#: 30 days — past our own CRAWLER_MIN_RECEIVERS=50 threshold, i.e. market crawl infrastructure,
#: not a customer").
from scripts.competitor_recon import CRAWLER_MIN_RECEIVERS  # noqa: E402


def external_wallets(since_days=120):
    """Every wallet in the ledger classed external, newest first."""
    import build_demand_census as census
    sql = """
        SELECT lower(sender) AS wallet, count(*) AS payments,
               round(sum(amount_usdc)::numeric, 6) AS usdc,
               min(ts) AS first_ts, max(ts) AS last_ts
        FROM onchain_sales
        WHERE payer_class = 'external' AND sender IS NOT NULL AND sender <> ''
        GROUP BY 1 ORDER BY 2 DESC
    """
    import os as _os
    sys.path.insert(0, _os.path.join(REPO, "scripts"))
    import importlib
    census = importlib.import_module("build_demand_census")
    return census._db({"w": sql}).get("w") or []


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--rpc", default=os.getenv("BASE_RPC_URL", ""))
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    sys.path.insert(0, os.path.join(REPO, "scripts"))
    import build_demand_census as census

    sql = """
        SELECT lower(sender) AS wallet, count(*) AS payments,
               round(sum(amount_usdc)::numeric, 6) AS usdc
        FROM onchain_sales
        WHERE payer_class = 'external' AND sender IS NOT NULL AND sender <> ''
        GROUP BY 1 ORDER BY 2 DESC
    """
    wallets = census._db({"w": sql}).get("w") or []
    if wallets and "error" in wallets[0]:
        print(wallets[0])
        return 2
    print("wallets our ledger calls external: %d" % len(wallets))
    print("our own sampler threshold: %d distinct payees in the window" % CRAWLER_MIN_RECEIVERS)
    print()

    rows = []
    for entry in wallets:
        wallet = entry["wallet"]
        print("--- %s   (%s payment(s) to us, %s USDC)" % (wallet, entry["payments"], entry["usdc"]))
        proc = subprocess.run(
            [sys.executable, os.path.join(REPO, "scripts", "what_a_payer_pays.py"),
             "--sender", wallet, "--days", str(args.days), "--rpc", args.rpc],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=3600)
        payees = transfers = total = None
        for line in proc.stdout.splitlines():
            if "DISTINCT PAYEES" in line:
                payees = int(line.split()[-1])
            elif "transfers sent" in line:
                transfers = int(line.split()[-1])
            elif line.strip().startswith("total "):
                total = float(line.split()[1])
        if payees is None:
            print("    could not measure (%s)" % (proc.stdout + proc.stderr)[-160:].replace("\n", " "))
            rows.append({"wallet": wallet, "distinct_payees": None})
            continue
        verdict = "SAMPLER, not a customer" if payees > CRAWLER_MIN_RECEIVERS else "consistent with a customer"
        print("    transfers %s  distinct payees %d  paid out %s USDC  ->  %s"
              % (transfers, payees, total, verdict))
        rows.append({"wallet": wallet, "to_us_payments": entry["payments"],
                     "to_us_usdc": float(entry["usdc"]), "transfers": transfers,
                     "distinct_payees": payees, "paid_out_usdc": total,
                     "verdict": "sampler" if payees > CRAWLER_MIN_RECEIVERS else "customer"})
        print()

    samplers = [r for r in rows if r.get("verdict") == "sampler"]
    customers = [r for r in rows if r.get("verdict") == "customer"]
    print("=== verdict")
    print("  %d wallet(s) pay more than %d distinct payees: %s"
          % (len(samplers), CRAWLER_MIN_RECEIVERS, [r["wallet"][:12] for r in samplers]))
    print("  %d wallet(s) are consistent with a customer" % len(customers))
    print("  of the %s USDC our ledger calls external, %s comes from the samplers"
          % (round(sum(float(e["usdc"]) for e in wallets), 6),
             round(sum(r["to_us_usdc"] for r in samplers), 6)))

    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
            json.dump({"days": args.days, "threshold": CRAWLER_MIN_RECEIVERS,
                       "wallets": rows}, handle, indent=2)
            handle.write("\n")
        print("\nwrote %s" % args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
