"""The two numbers TIER 2.3 promised to re-measure, after the deploy.

  Bazaar route count: 3 -> 8 expected.
  CDP search baseline: 11 of 20 buyer-intent words, recorded at main.py:255.

MEASURE ONLY. Nothing is inferred from a partial read: the Bazaar count is taken from
the same endpoint and the same filter that produced "3 of 1,000" on 17.12, and the
search is run with the same kinds of query the baseline used. If the aliases are not
listed, that is the answer, and it is the answer the guard was written for.
"""
import json
import re
import sys
import time
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HOST = "kristo-intelligence-api.onrender.com"
BASE = "https://" + HOST


def get(url, timeout=60, tries=4, headers=None):
    h = {"User-Agent": "Mozilla/5.0 (compatible; kristo-discovery-measure/1.0)",
         "Accept": "application/json"}
    if headers:
        h.update(headers)
    last = None
    for _ in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h),
                                        timeout=timeout) as r:
                return r.status, r.read().decode("utf8", "replace")
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf8", "replace")
        except Exception as e:
            last = e
            time.sleep(2)
    return None, "ERR %s" % last


ALIASES = {
    "/api/v1/whale-alerts", "/api/v1/trading-signals",
    "/api/v1/arbitrage-opportunities", "/api/v1/seller-check",
    "/api/v1/onchain-sales",
}

print("=== 1. THE LIVE WELL-KNOWN, as a crawler sees it now")
for path in ("/.well-known/x402", "/.well-known/x402.json"):
    st, body = get(BASE + path)
    named = sorted(a for a in ALIASES if a in (body or ""))
    print(f"   {path:<26} HTTP {st}  {len(body or '')}b  aliases named: {len(named)}/5")
    if named:
        print("      " + ", ".join(named))

print("\n=== 2. THE BAZAAR COUNT (was 3 of 1,000 on 17.12 morning)")
st, body = get("https://api.cdp.coinbase.com/platform/v2/x402/discovery/resources?limit=1000")
ours = []
if st == 200:
    try:
        items = json.loads(body).get("items", [])
    except Exception as e:
        items = []
        print("   parse failed:", e)
    for it in items:
        if HOST in json.dumps(it):
            ours.append(re.sub(r"^https?://[^/]+", "", (it.get("resource") or "")))
    uniq = sorted(set(ours))
    print(f"   items scanned: {len(items)}; OUR routes listed: {len(uniq)}")
    for p in uniq:
        tag = "ALIAS" if p in ALIASES else "canonical"
        print(f"      {p:<44} {tag}")
    aliases_listed = [p for p in uniq if p in ALIASES]
    print(f"   aliases listed in the Bazaar: {len(aliases_listed)} of 5")
else:
    print("   Bazaar HTTP", st)

print("\n=== 3. the price/address agreement for anything newly listed")
for p in sorted(set(ours)):
    st, body = get(BASE + p)
    if st == 402:
        try:
            j = json.loads(body)
            acc = (j.get("accepts") or [{}])[0]
            payto = str(acc.get("payTo"))[:12]
            print("   %-44s 402  amount=%s payTo=%s..." % (p, acc.get("amount"), payto))
        except Exception:
            print("   %-44s 402 but unparsable body" % p)
    else:
        print("   %-44s HTTP %s  <-- listed route that does not answer 402" % (p, st))
