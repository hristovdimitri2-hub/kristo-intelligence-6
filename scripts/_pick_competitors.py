"""Pick the strongest direct market-data competitors from the Bazaar payload."""
import json, re, sys, urllib.parse
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = r"C:\Users\AlienWare\Desktop\проекти\kristo-intelligence-6\scripts"
data = json.load(open(HERE + r"\_bazaar.json", encoding="utf-8"))
items = data["items"]

# Most direct competitor language: whale flow, dex arbitrage, trading signals.
STRONG = re.compile(r"whale|arbitrage|\barb\b|trading signal|signal|dex|"
                    r"liquidity|order ?book|sell pressure|buy pressure|flow|"
                    r"momentum|alpha|smart money|wallet track", re.I)
DIRECT = re.compile(r"whale|arbitrage|\barb\b|trading signal|smart money|"
                    r"momentum|alpha|sell pressure", re.I)

print("=== STRONG DIRECT-COMPETITOR CANDIDATES ===")
rows = []
for i in items:
    blob = json.dumps(i)
    if DIRECT.search(blob):
        rows.append(i)

for i in rows:
    acc = i.get("accepts") or []
    amts = sorted({a.get("amount") for a in acc})
    nets = sorted({a.get("network") for a in acc})
    pay = sorted({a.get("payTo") for a in acc})
    print("\nRESOURCE:", i.get("resource"))
    print("  desc:", re.sub(r"\s+", " ", str(i.get("description", "")))[:400])
    print("  amounts:", amts, " networks:", nets)
    print("  payTo:", pay)
    for k in ("name", "tags", "type", "version", "lastUpdated", "extensions"):
        if k in i:
            print(f"  {k}:", json.dumps(i[k])[:300])
