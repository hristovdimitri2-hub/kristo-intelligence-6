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
| **External revenue, lifetime** | **0.326 USDC** | 2026-09-06 → 2026-12-07 (92 days) |
| External settlements, lifetime | 28, from **11 wallets** | same |
| **…and most of it is NOT customers. Measured 07.12 by pointing the scanner at the PAYERS:** | **4 of the 11 pay more than 50 distinct payees** (795, 396, 213, 193) — `0.148 USDC` of it. **1 more pays 28 sellers** — `0.150 USDC`. **What is left — customer-like — is `~0.028 USDC`** | same |
| The largest single external payer | `0x26eb3ad5…` — 10 payments / 0.15 USDC to us, **and 57 transfers to 28 distinct sellers** in 30 days. A repeat payer that is also a market-wide sampler. **Three of its payments arrived 07.12 12:18Z** | 30 days |
| Of the eleven wallets, **THREE were auditors we commissioned** | 402reviews (0.09), PayAPI probe (0.07), **vet402 re-measurement (0.01)** — these sit in `canary`, not `external` | lifetime |
| Own-key settlements (our own testing) | 144 sales, **2.510 USDC** | lifetime |
| All settlements, by class | **212 · 2.999 USDC** — own_key 144 / 2.510, external 28 / 0.326, canary 20 / 0.090, sampler 20 / 0.077 | lifetime |
| Requests served | **1,116,216** was published; **the table now holds 1,221,084 in total and 975,343 inside that same window**, because retention has deleted everything older than **2026-11-09T15:47:24Z** | 2026-11-03T17:20:15Z → 2026-12-03T17:19:44Z |
| Of those, challenges (a 402 returned) | **273,974** still in the table (294,039 was published) | same |
| Requests on paid routes | **260,613** — the eight canonical paths **plus the five aliases**, which is the set the paywall actually charges for | same |
| …of which a 200 ("delivered") | **125** | same |
| **`/mcp` is NOT a paid route** | its **80,796** status-200 responses are JSON-RPC protocol answers — handshakes, `tools/list`, initialize — not deliveries. Adding them is what produced the published *"434,202 of which 106,671 delivered"*, and **99.85% of that "delivered" figure was MCP handshakes** | same |
| **Conversion, with its denominator** | **0.0015%** of the 975,343 requests in the table · **0.0058%** of the 260,613 paid-route requests · **0.0055%** of the 273,974 challenges — **15 external settlements** over each denominator. *(The published version said 0.0013% / 0.0035% / 0.0051%, on denominators that included `/mcp` and six days of rows that no longer exist.)* | same |

**THE FUNNEL ROW WAS RE-DERIVED ON 09.12.2026 AND THE RULE BEHIND IT IS NOW KNOWN, and the old pair
"434,202 / 106,671" is kept above rather than deleted because it is what was published.** Two things
were wrong with it and only one of them was arithmetic:

1. **The paid-route set included `/mcp`.** 141,557 of the window's requests went to `/mcp`, of which
   **80,796 answered 200** — and a `/mcp` 200 is the JSON-RPC handshake, the capability list, or an
   initialize. **A protocol answer is not a delivery.** The eight canonical paths plus the five
   aliases give **260,613 requests and 125 deliveries**, which is the honest pair.
2. **The window can no longer be walked.** `request_log` starts at **2026-11-09T15:47:24Z**; the
   published window starts **2026-11-03**, and the retention pass of 03.12 deleted the difference.
   **So the old totals are not wrong so much as unreproducible — and a figure nobody can reproduce is
   not a measurement.** Exact counts from here on are quoted over windows the table can still serve,
   and the date the window starts is stated with them.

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

## 3b. The market, measured on three other sellers — 04.12.2026

Bought from Plainsight for **0.25 USDC**, paid by our own agent on Base
(`tx 0x84032bba…`, payer `0x5f6d3F20…`), then measured with `endpoint-demand` — the
scanner built the same day. Every figure below is settlements to the `payTo` each
endpoint names in its own 402, read from Base, **complete coverage, nothing refused and
nothing dropped.**

| endpoint | window | settlements | distinct payers | USDC |
|---|---|---|---|---|
| **agent402.tools/api/image-gen** | 2026-10-26T20:01:23Z → 2026-12-04T18:04:37Z | **14,883** | **275** | **365.494483** |
| **agent-data-tools.revmesh2074.workers.dev/weather** | 2026-11-07T14:45:59Z → 2026-12-04T18:00:25Z | **4,527** | **183** | **87.135058** |
| **stabletravel.dev/api/google-flights/search** | 2026-10-27T04:12:35Z → 2026-12-04T16:03:04Z | **1,122** | **85** | **18.730000** |
| **us** — all eight paid routes | 2026-11-03T17:20:15Z → 2026-12-03T17:19:44Z | **15** | **4** | **0.230000** |

**One image-generation endpoint earns 860× our thirty-day external revenue, from 68× the
payers, on the same rail, in the same window.** Weather earns 379×; a flight search earns
81×. **The market is not dead and the rail is not broken. We are in the wrong lane**, and
that is now a measurement rather than a suspicion.

**AND THE FIRST VERSION OF THIS TABLE WAS WRONG IN THE DIRECTION THAT FLATTERS THE
COMPARISON, which is the one direction this project is not allowed to be wrong in.** It
compared each seller's GROSS figure against OUR EXTERNAL figure — apples to oranges, the
same defect as a rate without its denominator:

* **Agent402 told us themselves** that their largest payer — 7,449 settlements and
  167.643795 USDC — **is their own testing**. Their external figure is therefore
  **197.850688 USDC from 274 wallets**, and 197.85 / 0.23 = **860×**, not the 1,589× this
  page first claimed.
* For weather and flights, the operator's own testing is **not separable from the chain
  alone**: a USDC transfer does not say who is behind the wallet. Those two rows are
  **upper bounds**, and the table says so rather than letting a reader assume otherwise.

**So `endpoint-demand` gained a `cannot_say` line it did not have** — *whether a payer is
the seller's own testing.* The chain shows money moving; it does not show whose money it
is, and a demand figure published without that caveat is a number nobody can defend. The
gap was found by a competitor's differing count: **Plainsight reports weather at 1,389
calls where we measured 4,527 transfers**, and the difference is exactly this — their
figure comes from a facilitator's counters, ours from every transfer to the address.

*And the concentration inside those numbers is worth as much as the totals.* On
image-gen, **one wallet is 50.1% of the calls and 45.9% of the value** (7,449 settlements,
167.643795 USDC) — and that wallet is the seller's own, which they confirmed; the rest is
197.850688 USDC from 274 payers. On weather, **one single payment is 32.0% of the value**
(27.91 USDC). On flights, the top payer is 22.7% of calls and 29.2% of value. Each of
those three sellers was sent its own numbers, free, on 04.12.2026 — **and the letter to
Agent402 named their own wallet as the likely explanation before they confirmed it**, which
is why they answered at all.

---

## 3c. The whole x402 market, as one third party measured it — 07.12.2026

**The first figure anyone has given us for the market rather than for one seller**, from
**`@AgentRails` citing x402scan**, and recorded as a claim rather than a measurement:

| claimed | value |
|---|---|
| PayAI's share of all x402 payments | **11%** |
| PayAI's share of all x402 dollars | **1.4%** |
| PayAI's payments, this week | 222,000 (vs ~88,000 the prior 8 days) |
| PayAI's volume, this week | $5.7K (vs ~$5.1K) |
| **implied whole market** | **~2.0M payments and ~$407K per week** |

**AND ITS ARITHMETIC SPLITS IN TWO, which is why it is recorded this way.** The counts and the
dollars are consistent with each other; **the stated per-payment averages are wrong by almost
exactly ten times in both periods** — 222,000 × $0.0026 = $577, not $5,700, and 88,000 × $0.0058 =
$510, not $5,100. **So the counts and the split can be used and the average line cannot**, and the
implied market average is **~$0.20 per payment** against PayAI's own ~$0.026.

**Against that, our lifetime external revenue is 0.326 USDC.** We are not a small share of this
market; we are absent from it as a rounding error. *And the tweet's own honest second half is the
sentence to keep: "the dollars barely moved — gotta see volume follow the call count first."*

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

**And on the same day he sent three pieces of evidence that change what that improvement is.** Read
together, they say something the Plainsight digest could not:

| what he sent | what it measures |
|---|---|
| **PayAI's case study on Elfa** | Elfa sells real-time crypto market intelligence — **our category** — and added x402 **next to Stripe** in March 2026, then on their developer portal in July. **12% of consumer-app payments now go through x402**, settled by PayAI on Solana, Base and BNB Chain |
| **StableDomains** (`stabledomains.net`), praised publicly on X | domains for USDC/USDT across **8 chains**, REST API and an **MCP server for AI agents** — an x402-native seller in a category that is not ours |
| **AgentLayer** (`@agentlayer_ai`) | buys a domain **from inside an agent chat**, discovering and comparing prices, paying USDC on Base through an `/x402` slash command — **an agent that pays, demonstrated** |

**The inference to take from Elfa is the one that matters, and it is uncomfortable.** Their x402 works
**because it sits next to a card checkout and an existing customer base.** They added a *second door*,
not a first product — their own words in the case study are that fiat customers kept their existing
checkout. **We have no first door.** No card checkout, no user base, no existing customers to convert.
Every x402-native seller that leads Plainsight's list is in a category with natural repeat demand
(games 809 payers, weather 389); we are in a category that is crowded and small, with no second door
to attach to.

**So the improvement is not "add a non-DeFi tool to our catalogue."** It is this:

> **Sell the demand measurement for ANY x402 endpoint** — given an endpoint URL, resolve the `payTo`
> in its 402, read the settlements to that address on chain, and return a dated aggregate: settlements,
> distinct payers, per-route, with the window. Category-agnostic by construction: it measures a game
> shop, a weather API and a DeFi signal with the same code.

**Why this is the right one, and not a guess:**

* It is the shape **Hosannaith named** as the only form of our data he would accept — *settlements on
  chain to the address an endpoint names in its 402* — and he said it is *"weaker than your ledger, but
  it can be measured the same way for every endpoint"*.
* It is what **Plainsight sells a buyer-side version of** at $0.25, and they agreed a swap with us,
  which means the category is real and the price is known.
* It reuses machinery that already exists and is tested here: the receiver log scan behind
  `onchain_sales`, the envelope reader behind the 402 sweep, and the census windowing.
* **It has no licence problem and no upstream dependency** — the data is public chain state.
* And it is the only product on this list whose buyer does not have to be a DeFi customer.

**The next entry on this page is still one of two measurable things**: a sale from a wallet that is
not ours and not an auditor's, or this route live with its own price. **Both are dated, and neither is
a projection.**
