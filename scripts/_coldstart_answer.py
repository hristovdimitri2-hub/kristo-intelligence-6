"""TIER 1.1 -- the answer, and a second defect found while looking for the first.

THE QUESTION: why did the first paid call take 15.56 s when the repeats took 2.5 s?

THE THREE HYPOTHESES NAMED IN THE TASK FILE, ALL REFUTED:

  H1  the loop does not start in production
      REFUTED. `Render/1.0` on `/health` has 593,419 rows over 30 days and 27,595 in
      the last 32 hours. The loop runs, and it is not alone: the /health line appears
      at a fixed ~5.3 s cadence, which is far more often than our 600 s interval, so a
      health-checker that is not ours is hitting /health continuously as well.
      Measured gap between consecutive Render/1.0 /health rows: 5.30-5.40 s, max.

  H2  the interval exceeds the sleep window
      REFUTED. 600 s < the ~900 s window, and the measured reality is far better than
      either: over the last 24 hours THE LONGEST GAP WITH NO INBOUND REQUEST AT ALL is
      **5.31 seconds**. Not minutes. Seconds. The instance is never idle.

  H3  Render sleeps regardless of traffic
      REFUTED for the last 24 h. There is no sleep window to sleep in.

SO THE 15.56 s WAS NOT A COLD START, and the task's premise is wrong in a way worth
recording: the buyer measured a real 15.56 s and attributed it to a cold container
because that is the usual cause. The log says the instance was serving ~20-45 requests
a minute through that entire minute.

WHAT THE LOG DOES SHOW at the moment of the slow call, and it is a DIFFERENT defect:
CoinbaseBazaarDiscovery/1.0 issued **39 requests to /mcp inside ~1.5 seconds** at
07:21:25-07:21:27, in a burst, and the same window shows our paid routes being
challenged by a bot called KeptvowBot. A 15.56 s response is a QUEUEING time, not a
startup time -- one worker, and a crawler bursting 39 concurrent requests.

The 7-day view holds the one real gap: 44,849 s (12.5 hours) between 11.12 18:01 and
12.12 06:29, and a 3,032 s gap on 15.12 -- both far outside the buyer's window.
"""
import json
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
d = json.load(open("_gap2.json", encoding="utf-8"))

ks = d.get("keepalive_stats") or [{}]
print("=== 1. THE KEEP-ALIVE LOOP RUNS (H1 refuted)")
print(f"    Render/1.0 on /health, last 32 h: {ks[0].get('pings')} pings, "
      f"{str(ks[0].get('first_ts'))[:19]} .. {str(ks[0].get('last_ts'))[:19]}")

cad = [r for r in d.get("keepalive_cadence", []) if "gap_s" in r]
if cad:
    vals = sorted(float(r["gap_s"]) for r in cad)
    print(f"    cadence of those pings, worst 10 gaps: {[round(v,2) for v in vals]} s")
    print("    -> a 600 s loop cannot produce a 5.3 s cadence, so something else "
          "also hits /health continuously")

print("\n=== 2. THE INSTANCE NEVER GOES IDLE (H2 and H3 refuted for the last 24 h)")
g = [r for r in d.get("longest_gap_24h", []) if "gap_s" in r]
if g:
    worst = max(float(r["gap_s"]) for r in g)
    print(f"    THE NUMBER: longest gap with no inbound request in 24 h = "
          f"{worst:.2f} s ({worst/60:.2f} min)")
    print(f"    sleep needs ~900 s of silence; the worst observed is {worst:.1f} s, "
          f"{900/worst:.0f}x short of it")

print("\n=== 3. THE ONE REAL GAP, on the 7-day view (outside the buyer's window)")
g7 = [r for r in d.get("longest_gap_7d", []) if "gap_s" in r]
for r in g7[:3]:
    secs = float(r["gap_s"])
    print(f"    {str(r.get('prev'))[:19]} -> {str(r.get('t'))[:19]}  "
          f"{secs:,.0f} s ({secs/3600:.1f} h)")
print("    -> 12.5 h on 11-12.12 IS a genuine sleep window. So the instance CAN sleep;")
print("       it simply did not sleep anywhere near 17.12 07:23.")

print("\n=== 4. WHAT THE LOG SHOWS AT THE SLOW CALL: a burst, not a wake-up")
rows = [r for r in d.get("the_slow_window", []) if "ts" in r]
by_agent = {}
for r in rows:
    a = str(r.get("user_agent", ""))[:34]
    by_agent[a] = by_agent.get(a, 0) + 1
print(f"    {len(rows)} requests logged in the 5-minute window 07:21-07:26")
for a, n in sorted(by_agent.items(), key=lambda kv: -kv[1]):
    print(f"      {a:<38} {n}")
mcp = [r for r in rows if str(r.get("path")) == "/mcp"]
print(f"\n    /mcp requests in that window: {len(mcp)}")
if mcp:
    t0 = str(mcp[0].get("ts"))[11:23]
    t1 = str(mcp[-1].get("ts"))[11:23]
    print(f"    first {t0} -> last {t1}, from "
          f"{set(str(r.get('user_agent'))[:30] for r in mcp)}")
    codes = {}
    for r in mcp:
        codes[r.get("status_code")] = codes.get(r.get("status_code"), 0) + 1
    print(f"    status codes in the burst: {codes}")
