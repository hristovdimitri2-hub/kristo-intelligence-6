"""Their view of us, card by card — and whether our own ledger shows the calls they say they bought.

WHY BOTH SIDES AT ONCE. Their compact listing says **15 paid calls** across ten of our endpoints, which
would mean a third party has been buying from this service and grading the answers. **Our own pinned export
is the other half of that claim:** if the router paid us, rows for it exist, and if they do not, one of the
two records is wrong. *Reading one side and calling it a reconciliation is how a mismatch hides.*
"""
from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
UA = {"User-Agent": "kristo-read-only", "Accept": "application/json"}


def get(url):
    last = None
    for _ in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA),
                                        timeout=90) as r:
                return json.loads(r.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            try:
                return json.loads(e.read().decode("utf-8", "replace"))
            except Exception:  # noqa: BLE001
                return {"error": {"code": "HTTP %s" % e.code}}
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(3)
    return {"error": {"code": type(last).__name__}}


listing = get("https://agenticrouter.io/v1/catalog/endpoints?q=kristo&fields=compact")
items = listing.get("endpoints") or listing.get("items") or []
print("== their cards for us (%d)" % len(items))
ours = [i for i in items if (i.get("name") or "").startswith("Kristo")]
for item in ours:
    card = get("https://agenticrouter.io/v1/catalog/endpoints/%s" % item["id"])
    liveness = card.get("liveness") or {}
    history = card.get("check_history") or {}
    print("\n  %-28s %-8s callable=%s" % (item.get("name"), item.get("price"),
                                          card.get("callable")))
    print("     url            : %s" % card.get("url"))
    print("     last_seen      : %s   missed_runs: %s" % (card.get("last_seen"),
                                                         card.get("missed_runs")))
    print("     calls_30d/paid : %s / %s   last_called_at: %s"
          % (card.get("calls_30d"), item.get("paid_calls"), card.get("last_called_at")))
    print("     liveness       : %s" % json.dumps(liveness)[:200])
    print("     check_history  : %s" % json.dumps(history)[:300])
    if card.get("callable_reason") or card.get("not_callable_reason"):
        print("     reason         : %s" % (card.get("callable_reason")
                                            or card.get("not_callable_reason")))
    if card.get("declared"):
        print("     declared.input : %s" % json.dumps(card["declared"].get("input"))[:200])
    if card.get("observed_output"):
        print("     observed_output: %s" % json.dumps(card["observed_output"])[:200])

print("\n== our own pinned export, the same question from the other side")
export = get("https://kristo-intelligence-api.onrender.com/api/v1/settlements/export")
rows = export.get("rows") or []
print("rows: %d   as_of: %s" % (len(rows), export.get("as_of")))
print("counts: %s" % json.dumps({k: export.get(k) for k in
                                 ("settled_count", "delivered_count",
                                  "settled_not_delivered_count", "networks",
                                  "rows_without_a_network")}))
recent = sorted(rows, key=lambda r: r.get("settled_at") or "")[-15:]
print("last 15 settlements:")
for row in recent:
    print("   %s  %-28s %-9s %s"
          % (row.get("settled_at", "")[:19], row.get("route"),
             row.get("amount_atomic"), row.get("tx_hash", "")[:14]))
amounts = Counter(r.get("amount_atomic") for r in rows)
print("amount histogram (atomic): %s"
      % dict(sorted(amounts.items(), key=lambda kv: -(kv[1] or 0))))
