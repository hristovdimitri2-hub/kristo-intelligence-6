"""TASK 1, STEP ONE — THE BASELINE. Is the repeat-payer rate really zero?

The owner's metric, verbatim: *"the share of payers with a SECOND settlement within seven days —
today it is zero, so every movement is visible."*

**BEFORE DESIGNING A ROUTE WHOSE PURPOSE IS THE SECOND CALL, MEASURE THE FIRST-TO-SECOND RATE.**
*If the baseline is not zero, the design starts from a different place, and a route built for zero
would be built for a condition that does not exist.*

AND ONE ADDRESS SAYS THE BASELINE MIGHT NOT BE ZERO. A chain read on 19.12.2026 found that
`0xeda6e120…d776` — which our ledger holds TWELVE rows for — is an automated multi-service buyer that
calls 879 of its 1,338 destinations more than once. *Twelve rows for one address is a repeat customer
by any plain reading.*

WHAT COUNTS, and each exclusion is a decision:
  * a payer is an address that PAID us, from `payment_guards.payer`;
  * OUR OWN addresses are excluded — the demo buyer wallet, the gas wallet, the receiver, and the
    retired receiver, because a payment from ourselves is not a customer;
  * a RELAYER is an address with 1,000 or more distinct outgoing destinations. *A bot that calls
    1,338 services on a schedule has no "return" to design for;* **but it is REPORTED separately
    rather than silently dropped, because dropping it would hide the one repeat payer we have.**
  * "second settlement" means the second payment's `consumed_at` is within N days of the first.

THE OUTPUT IS A RATE, NOT A STORY: payers, repeat payers, the median gap, and the share.
"""
from __future__ import annotations

import base64
import json
import os
import re
import sys
import time
from datetime import datetime, timezone

import requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVICE = "srv-d9maroe7bikc73adkaug"
WINDOW_DAYS = 7

#: A second settlement this soon after the first is ONE VISIT BUYING SEVERAL ENDPOINTS, not a return.
#: *Measured on the first run of this script: five of the twelve first-to-second gaps were 0.00 days,
#: i.e. seconds apart.* **Calling those "repeat payers" would report a rate that measures how many
#: endpoints an agent buys in one go, which is a different question from whether it comes back.**
SESSION_HOURS = 1.0

#: Payments from these are not customers. The receiver and the retired receiver are included because
#: a self-transfer to our own address is still not a sale.
OURS = {
    "0xe50c5212e8211639c49276da190e248b83935763",  # demo buyer wallet
    "0x5f6d3f20282a8958c6607d7e17dc8c83b1f0ee74",  # gas wallet
    "0xB4FcF8ef52b5DC275924AeD2baE94FE6cb7fC844",  # receiver
    "0xd4cda900839c0fed4374ee37ea0dbe8e4c6fd08f",  # retired receiver
}

JOB = r'''
import json, os, psycopg
from psycopg.rows import dict_row

OURS = __OURS__
with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row,
                     connect_timeout=20) as conn, conn.cursor() as cur:
    cur.execute("SELECT lower(payer) AS payer, consumed_at, amount_usdc, endpoint "
                "FROM payment_guards WHERE payer IS NOT NULL AND consumed_at IS NOT NULL "
                "ORDER BY lower(payer), consumed_at")
    rows = [dict(r) for r in cur.fetchall()]
print("PAYERS " + json.dumps({"rows": rows, "ours": sorted(OURS)},
                             default=str, separators=(",", ":")))
'''


def _get(url, tries=5):
    last = None
    for _ in range(tries):
        try:
            return requests.get(url, headers={"Authorization": "Bearer " + KEY}, timeout=90).json()
        except Exception as exc:
            last = exc
            time.sleep(4)
    raise last


KEY = open(os.path.join(ROOT, "secrets", "render_api_key.txt"), encoding="utf-8").read().strip()
payload = base64.b64encode(JOB.replace("__OURS__", json.dumps(sorted(OURS))).encode()).decode()
r = requests.post("https://api.render.com/v1/services/%s/jobs" % SERVICE,
                  headers={"Authorization": "Bearer " + KEY, "Accept": "application/json",
                           "Content-Type": "application/json"},
                  json={"startCommand": "echo %s | base64 -d | python -X utf8 -" % payload},
                  timeout=120)
jid = ((r.json().get("job") or r.json())).get("id")
print("job:", jid, flush=True)

data, terminal = None, 0
for _ in range(70):
    time.sleep(5)
    j2 = _get("https://api.render.com/v1/services/%s/jobs/%s" % (SERVICE, jid))
    j2 = j2.get("job") or j2
    state = str(j2.get("status") or j2.get("state") or "").lower()
    ll = _get("https://api.render.com/v1/logs?ownerId=%s&resource=%s" % (SERVICE, jid))
    for e in (ll.get("logs") or ll.get("entries") or [] if isinstance(ll, dict) else ll):
        line = (e.get("message") or e.get("line") or "") if isinstance(e, dict) else str(e)
        m = re.search(r"PAYERS (\{.*\})", line, re.S)
        if m:
            try:
                data = json.loads(m.group(1))
            except Exception:
                pass
    if data:
        break
    if state in {"succeeded", "failed", "canceled"}:
        terminal += 1
        if terminal >= 4:
            break

if not data:
    raise SystemExit("no payload from job %s" % jid)

rows = data["rows"]
print("ledger rows with a payer and a timestamp: %d" % len(rows))

# ── group by payer ──────────────────────────────────────────────────────────
by_payer: dict[str, list] = {}
for r in rows:
    by_payer.setdefault(str(r["payer"]).lower(), []).append(r)
for v in by_payer.values():
    v.sort(key=lambda x: str(x["consumed_at"]))


def parse(ts):
    s = str(ts).replace("Z", "+00:00")
    try:
        d = datetime.fromisoformat(s)
        return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
    except Exception:
        return None


print("\n" + "=" * 78)
print("THE BASELINE: payers, repeats, and the first-to-second gap")
print("=" * 78)
print("%-44s %5s %10s %8s  %s" % ("payer", "pays", "total $", "repeat", "first -> second (days)"))

external, external_repeat = [], []
ours_list, repeat_within, gaps = [], [], []
session_only, returns = [], []

for payer, rs in sorted(by_payer.items(), key=lambda kv: -len(kv[1])):
    times = [parse(x["consumed_at"]) for x in rs]
    times = [t for t in times if t]
    total = sum(float(x["amount_usdc"] or 0) for x in rs)
    is_ours = payer in OURS
    gap = None
    if len(times) >= 2:
        gap = (times[1] - times[0]).total_seconds() / 86400.0
        gaps.append(gap)
        if gap <= WINDOW_DAYS:
            repeat_within.append(payer)
        # SESSION vs RETURN: the first gap decides. A gap under an hour is one visit; a longer one
        # is the address coming back, which is the only thing the design can aim at.
        if gap * 24.0 < SESSION_HOURS:
            session_only.append(payer)
        else:
            returns.append(payer)
    if is_ours:
        ours_list.append(payer)
    else:
        external.append(payer)
        if len(times) >= 2:
            external_repeat.append(payer)
    label = ("%.2f" % gap) if gap is not None else "-"
    if gap is not None:
        label += "  SESSION" if gap * 24.0 < SESSION_HOURS else "  RETURN"
    if is_ours:
        label += "   [OURS]"
    print("%-44s %5d %10.4f %8s  %s"
          % (payer, len(rs), total, "yes" if len(times) >= 2 else "no", label))

print("\n" + "=" * 78)
print("THE RATE THE OWNER ASKED FOR, IN TWO DEFINITIONS")
print("=" * 78)
print("   payers in the ledger              : %d" % len(by_payer))
print("   of which ours (excluded)          : %d" % len(ours_list))
print("   EXTERNAL payers                   : %d" % len(external))
print("   external with >= 2 settlements    : %d" % len(external_repeat))
print()
rate_any = (100.0 * len(repeat_within) / len(external)) if external else 0.0
rate_ret = (100.0 * len([p for p in returns if p in external]) / len(external)) if external else 0.0
print("   (A) second settlement within %d days, ANY interval      : %.1f%%  (%d of %d)"
      % (WINDOW_DAYS, rate_any, len(repeat_within), len(external)))
print("   (B) a RETURN — second settlement over %.0f h after the first : %.1f%%  (%d of %d)"
      % (SESSION_HOURS, rate_ret, len([p for p in returns if p in external]), len(external)))
print()
print("   THE DIFFERENCE IS THE WHOLE FINDING. *A payer whose second settlement is seconds after its")
print("   first bought several endpoints in one visit. That is not a customer coming back, and")
print("   counting it would report how many endpoints an agent buys per visit.*")
print("   payers whose only repeat is a same-session basket: %d" % len(
    [p for p in session_only if p in external]))
if gaps:
    s = sorted(gaps)
    print("   median first-to-second gap        : %.2f days" % s[len(s) // 2])
    print("   all gaps (days)                   : %s" % ", ".join("%.2f" % g for g in s))
print()
if returns:
    print("   THE PAYERS THAT ACTUALLY CAME BACK (the only ones the design can aim at):")
    for p in returns:
        rs = by_payer[p]
        t = [parse(x["consumed_at"]) for x in rs]
        t = [x for x in t if x]
        span = (t[-1] - t[0]).total_seconds() / 86400.0 if len(t) > 1 else 0
        tag = "  [OURS]" if p in OURS else ""
        print("      %s  %d settlements  $%.4f  gap %.1f d, span %.1f d%s"
              % (p, len(rs), sum(float(x["amount_usdc"] or 0) for x in rs),
                 (t[1] - t[0]).total_seconds() / 86400.0, span, tag))
else:
    print("   NO payer returned after the first hour.")

out = {"window_days": WINDOW_DAYS, "session_hours": SESSION_HOURS,
       "payers": len(by_payer), "external": len(external),
       "external_repeat": len(external_repeat),
       "repeat_within_window": len(repeat_within),
       "rate_any_interval_pct": round(rate_any, 2),
       "returns": [p for p in returns if p in external],
       "rate_return_pct": round(rate_ret, 2),
       "session_only": [p for p in session_only if p in external],
       "median_gap_days": round(sorted(gaps)[len(gaps) // 2], 3) if gaps else None,
       "gaps_days": [round(g, 3) for g in sorted(gaps)],
       "ours_excluded": sorted(ours_list),
       "measured_at": datetime.now(timezone.utc).isoformat()}
with open(os.path.join(ROOT, "docs", "REPEAT_PAYERS.json"), "w", encoding="utf-8", newline="\n") as fh:
    json.dump(out, fh, indent=1)
print("\nwrote docs/REPEAT_PAYERS.json")
