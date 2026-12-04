# Scoreboard

**One page, dated, and every number carries its window.** No targets, no projections, no
percentages without a denominator — the numbers here are measurements or they are not here.

**Why this file exists (04.12.2026).** After six months the owner said he could not account for the
progress — in his words, he can neither feel it nor give an account of it. The reason is not that
there was no progress. It is that **this project has never had a scoreboard.** The documents that
state goals are fiction — `docs/ARCHITECTURE.md` still carries *"Phase 2: Target $5K–10K MRR"* and
*"Phase 4: $100K+ MRR"* from an early lead-generation plan — and the documents that state
measurements are 18,000 lines long. A person cannot feel progress by reading a ledger, and he cannot
feel it by reading a target nobody revisited.

**Last measured: 04.12.2026, 18:30 EET.** Every window below is stated on the row it belongs to.

---

## 1. The money — the honest headline

| what | number | window |
|---|---|---|
| **External revenue, lifetime** | **0.261 USDC** | 2026-09-06 → 2026-12-02 (88 days) |
| External settlements, lifetime | 24, from **10 wallets** | same |
| External revenue, last 30 days | **0.230 USDC** from **4 wallets** | 2026-11-03T17:20:15Z → 2026-12-03T17:19:44Z |
| Of the ten wallets, **two were auditors we commissioned** | 402reviews (0.09 USDC), PayAPI probe (0.07 USDC) | lifetime |
| Own-key settlements (our own testing) | 138 sales, **2.810 USDC** | lifetime |
| Requests served | **1,116,216** | 2026-11-03T17:20:15Z → 2026-12-03T17:19:44Z |
| Of those, challenges (a 402 returned) | **294,039** | same |
| Requests on paid routes | 434,202, of which **106,671 delivered** | same |
| **Conversion, with its denominator** | **0.0013%** of all requests · **0.0035%** of paid-route requests · **0.0051%** of challenges | same |

**The four largest clients are catalog crawlers that have never paid**: Agent402 112,424 requests,
x402station 96,348, CarbonMonitor 43,148, x402-list-monitor 24,649 — **276,569 requests**, one
window, 2026-11-03T06:19:02Z → 2026-12-03T06:49:26Z.

**And the market we are in, for comparison** (Plainsight's digest from the CDP Bazaar discovery API,
snapshot 04.12.2026): the leading sellers by 30-day distinct payers are a **game shop with 809
payers** and a **weather API with 389**; the crypto-intelligence sellers sit at **11–63**. The
cut-off for 25th place is **ten payers in 30 days** and **we are not in the top 25.** Their own
trailing-24h figures, volunteered: 1,286 knocks, 19 settlements, **$3.95 of which $0.27 is external**
— about **93% of a competitor's settlements are its own testing.**

---

## 2. The rail — what exists and is measured

| what | state | measured when |
|---|---|---|
| Paid routes live | **8** (plus 16 paths in `openapi.json`, 8 MCP tools) | 04.12.2026 |
| 402 envelope | x402 **v2**, and `extra.name`/`extra.version` on **8 of 8** endpoints | 02.12.2026 |
| Settlement rails | 3, in order: local canonical → self-broadcast → CDP → payai fallback | 02.12.2026 |
| Delivery ledger | `payment_guards.delivered_at` on 165 of 190 live settlements; **9 consumed-and-undelivered**, of which **1 was a real external payer, 0.003 USDC, 21.10.2026** | 03.12.2026 |
| Recovery path for paid-but-undelivered | implemented, **5 tests** pinning it | 03.12.2026 |
| `request_log` retention | instrumented: the pass stamps itself, `/health` ages it, a daily job fails when overdue. **8,786 rows deleted** by the pass at 17:06Z | 03.12.2026 |
| Test suite | **1,838 tests**, 0 failing | 04.12.2026 |
| Uptime | `/health` ok, database postgresql ready | 04.12.2026 |
| The demand census | 1,774 agent rows over one stated window; sold at $0.25; refreshed 03.12 | 03.12.2026 |

---

## 3. What changed in the last seven days — the part that is easy to miss

This is the section the owner asked for without knowing it. All of it is measurable, none of it is
revenue:

* **The arrival ledger was losing writes and the cause was found**: a full-table aggregate over
  `request_log` held the ONE shared Postgres link for **8.0 seconds** while the write path waited two.
  The slow read now takes its own connection. **The instrument named the statement on its first
  occurrence.**
* **`docs/INDEX.md` had been certifying stale copies**: its freshness guard said *"over 8,400 lines,
  must reach §135"* against a live file of 16,891 lines reaching §EK — **the guard was 8,500 lines
  out of date.** It is now derived from the file, with a test.
* **The bound on `request_log` was an assumption**: a 30-day DELETE that runs only at process start
  and that nothing measured. Now instrumented, alarmed, and tested (13 tests, four defects proved red).
* **`/api/v1/signal` refused 503 for one pass after every deploy.** Now durable (10 tests).
* **Three disagreeing crawler figures became one dated measurement** with the window on every row
  (9 tests) — Agent402 112,424 across five user-agent strings, which is how one operator had three
  published numbers.
* **The payment book was reconciled**: of 190 live sales, 68 have no attempt row — 39 predate the
  attempt ledger, 9 have nothing recorded and all 9 are our own keys, 59 have a guard row or event.
  **No unexplained external payment.**
* **A real defect that took money was found by a third party and fixed**: our replay guard could not
  tell *"the same authorisation twice"* from *"three in the same second"*, refused three paid calls,
  and we refunded **0.060000 USDC** with the hashes.
* **A class of flaky tests was diagnosed rather than loosened**: one test was starting the very
  producer it was proving a refusal against, and poisoning every later test.
* **A wrong figure of our own was caught and corrected**: 0.047% → **0.002%**, twenty times worse,
  corrected with Plainsight (who accepted it) and by email to `takeshi`.
* **Third parties confirmed work unprompted**: PayAPI re-verified two routes (reliability 69.7 →
  81.3); Agent Economy Report accepted a correction (29 rows → 21); Keith Burrus checked every
  `trade_postmortem` finding and confirmed all of them; Anansi Haven's claim verified live.

---

## 4. What has NOT changed — and this is the part that decides the future

* **No paying customer who is not an auditor.** Not one.
* **No recurring revenue.** Nothing is subscribed to.
* **The inbound channel's ceiling is measured, not suspected**: 87 days, $0.261, and a market whose
  leading categories are a game shop and a weather API. Polish on the seller side does not move it.
* **The cost side has never been accounted in one place.** Render, the model API, the auditors and
  the outgoing payments are in receipts scattered across a mailbox. **That is a gap in this page, and
  it is named rather than hidden.**
* **The platform sells one category.** Eight DeFi tools. Nothing about the rail is DeFi-specific —
  the envelope, the guard, the delivery ledger, the settlement rails and the census are all
  category-agnostic — but the catalogue is not.

---

## 5. The next entry on this page

**The owner's condition, 04.12.2026, in his own words and in Bulgarian in the report that delivered
this page — here in English:** if within a few days there is no sale from this platform, he stops work
on it, unless we introduce or invent some improvement so that it can sell **not only DeFi signals but
anything.**

**So the next entry is one of two things, and both are measurable:**

1. **A sale from a wallet that is not ours and not an auditor's** — dated, on chain, in the
   `external` payer class.
2. **A non-DeFi SKU live on the rail**, with its own price and its own 402, so that "it can sell
   anything" stops being a claim and becomes a route.

The smallest version of (2) that is worth doing: **sell the measurement itself** — a route that takes
an endpoint URL, fetches its 402, checks the envelope against the x402 v2 shape, and returns a dated
verdict naming the fields that are wrong. It needs no upstream licence, it uses machinery that
already exists and is already tested (the envelope sweep, the discovery-vs-live-402 comparison), it
is category-agnostic by construction, and the buyer class is proven: 402reviews, Lumière PayCheck,
PayAPI, Agent Economy Report and Glama all do exactly this work today.
