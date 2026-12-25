# The x402 Pulse — 2026-12-25

**Built 2026-12-25T12:36:41Z from the public data of everyone who already measures this market.** *Every figure names its source and the date that source reported it. Our own position is computed from the field, never typed.*

**Free, and meant to be.** *Re-run `scripts/build_pulse.py` to reproduce every line; it is read-only on every source it reads.*

## 1. Market size

### Three populations, three counts — and they are not interchangeable

| population | count | what it counts | source | as of |
|---|---|---|---|---|
| x402apis | **166,950 endpoints** from 3,081 providers | a MERGED claimed catalogue — the Bazaar, providers' OpenAPI documents and x402-list.com | x402apis homepage | no date published |
| CDP Bazaar | **54,381 rows** | one facilitator's discovery catalogue | CDP Bazaar `pagination.total` | 2026-12-25T12:36:41 |
| x402station | **6,236,897 claimed calls** over 30 days | CALLS, not endpoints, cross-checked against probes | x402station wash-adjusted | 2026-12-25T07:02:06 |

**They are three DIFFERENT populations, and a sum of them would be a fourth number nobody measured.** *They are not three estimates of one quantity: x402apis is larger than the Bazaar because it MERGES sources, not because the market is bigger; x402station counts calls rather than listings, so its number cannot be compared with either count above.* **This document will not add them, average them, or call any one of them "the market".**

*And the dates do not match, which is the second reason not to blend them:* **x402apis publishes no date at all** — *its two counts are live text on its own page and it states no as_of anywhere, so the document says **no date published** rather than leaving the cell empty, because an empty cell reads as fresh* — while the Bazaar was counted at 2026-12-25T12:36:41 by this run and x402station dates its own aggregate to 2026-12-25T07:02:06.

*Every figure below names the population it describes.*

### The market-size source is stale: nsgoods was built 5 days before this pulse

**nsgoods' `/health` was READABLE on this run — the source is not down — and its own `built_at` is 2026-12-20T11:29:42, which is 5 days old against the 2-day threshold this document sets for it.** *So the index count, the scan count and the scan-coverage percentage in the table below are **not today's market**: every one of them is 5 days old, and each row carries that age beside its date rather than leaving a reader to subtract two dates.*

*Why the threshold is 2 days: the pulse is daily and reads nsgoods daily, so one day of lag is tolerated because a periodic rebuild can cross a UTC midnight between two runs — and calling a healthy source stale on that basis would make the word fire at random. At more than 2 days the figure is no longer part of today's picture, and this document says so instead of presenting it as current.* **The figures are kept, not dropped:** they are the richest machine-readable index of this market, and *an old figure that says it is old is worth more than the same figure presented as new.*

| what | value | source | as of | age of that figure |
|---|---|---|---|---|
| resources indexed | 190,099 | nsgoods | 2026-12-20T11:29:42 | **5 days** — STALE |
| hosts indexed | 6,467 | nsgoods | 2026-12-20T11:29:42 | **5 days** — STALE |
| resources in the last full scan | 54,044 | nsgoods | 2026-12-20T11:29:42 | **5 days** — STALE |
| scan coverage of the index | 28.4% | nsgoods | 2026-12-20T11:29:42 | **5 days** — STALE |
| median observed price | $0.005 | nsgoods | 2026-12-20T11:29:42 | **5 days** — STALE |
| resources in the CDP Bazaar catalogue | 54,381 | CDP Bazaar | 2026-12-25 | **0 days** |
| …of which we walked (PARTIAL — see below) | 54,347 | CDP Bazaar | 2026-12-25 | **0 days** |
| distinct hosts in the Bazaar | 3,852 | CDP Bazaar | 2026-12-25 | **0 days** |

*The `age of that figure` column is not a decoration: it is the number that was missing, and it is read from each figure's own `as_of` rather than typed. **A source that publishes no build date is shown as such, not as fresh.** The nsgoods rows are the reason this document carries that column at all: they are 5 days old, past the 2-day threshold, and every one of them says so in words rather than being presented as current; the Bazaar rows show **0 days** because that catalogue is walked on this run.*

**The Bazaar is PAGINATED, and this document used to quote one page as the catalogue.** *`limit=1000` is a page size; the endpoint's own `pagination.total` reads **54,381** rows, and this run walked **55 pages** to count them.*

*Every figure this project published from this endpoint before 18.12.2026 — "3 of 1,000", "2 of 1,000", "581 distinct hosts" — was a count over the first page of a 54,381-row catalogue.* **It was found by accident, while looking for a duplicated row, because 1,000 is a suspiciously round number to find.**

**THIS RUN'S WALK DID NOT COVER THE CATALOGUE: 54,347 rows of 54,381.** *Every figure derived from the walk — the rows walked, the distinct hosts, the largest host's share, our own row count — is a count over PART of the catalogue on this run and must not be used as a denominator without saying so. The catalogue total itself still comes from `pagination.total` and is unaffected; only the walk is short.*

**The offsets that came back SHORT, named rather than counted:** *each of these returned fewer rows than the `pagination.total` read on the same page said that offset owed.*

| offset | rows returned | rows owed there | rows missing |
|---|---|---|---|
| 54,000 | 347 | 381 | 34 |

*The walk STOPS at the first short page, which is correct for a stable list and is exactly what leaves the gap on a live one: this walk pages with `limit=1000` and a numeric `offset`, so a row added or removed between two pages shifts what a later offset returns.* **The gap is reported rather than patched on purpose — a second read of a short offset answers with whatever now sits there, not with the rows that were missed, so a patched walk would claim a coverage it still does not have.** *And the walked count is never used as the catalogue's size.*

### Read this before quoting any market percentage below

**Every rate in this document that comes from nsgoods is a rate over a SCAN, not over the catalogue.** *Their last full scan covered **28.4%** of the index — **54,044 of 190,099 resources** — and their own `/health` states both numbers beside each other.*

**AND THE SCAN IT IS MEASURED OVER IS 5 DAYS OLD.** *The coverage figure above, and every other nsgoods rate in this document, comes from a scan the source built on 2026-12-20T11:29:42 — 5 days before this pulse, past the 2-day threshold. So these are rates over a scan that is itself out of date, and the age travels with the percentage.*

*That matters because the shape of a scan is not the shape of the index: a scanner that reaches 28.4% of hosts preferentially reaches the hosts that ANSWER. **So a high scan coverage and a high payability rate are partly the same fact** — reachable hosts get scanned, and scanned hosts get counted — and neither number says anything about the 71.6% nobody reached.*

**Nobody else publishes this caveat**, and it applies to every market figure quoted in this ecosystem — including the ones this project itself used before it started measuring for itself.

### The wash-adjusted view, which is the control on every number above

**x402station cross-checks the catalogues' own claimed usage against independent 10-minute HTTP probes** — *the one source here that asks whether the stated demand is real rather than counting it.*

| what | value | as of |
|---|---|---|
| claimed calls over 30 days | **6,236,897** | 2026-12-25T07:02:06 |
| endpoints whose usage comes from **two or fewer payers** | **51,568** of 58,174 | 2026-12-25T07:02:06 |
| endpoints flagged wash-suspect | **24** | 2026-12-25T07:02:06 |
| …their share of claimed calls | **2.3%** | 2026-12-25T07:02:06 |
| paid but probe-dead endpoints | 3,173 | 2026-12-25T07:02:06 |

**What each of those figures is counted over, in x402station's own words** — *because a number carried without its denominator is a number a reader will take to mean something else:*

| figure | what it counts over, verbatim |
|---|---|
| `usage_from_two_or_fewer_payers` | *"counts endpoints whose declared thirty-day payers have two or fewer unique payers"* — **the denominator is “endpoints with any declared claims in thirty days”, and this is the subset of those at two payers or fewer** |
| `cdp_synced_endpoints` | *"counts active endpoints whose CDP Bazaar data synced in the last forty-eight hours"* — **this is the denominator the row above is printed against, and it is a 48-hour freshness window rather than a 30-day one** |
| `endpoints_with_claimed_usage_30d` | *"the subset with any declared claims"* — **a subset of the synced endpoints, and NOT the same set as the catalogue totals elsewhere in this document** |
| `wash_suspect_*` | **applies only from 1,000 or more declared payers over thirty days** — *"so small volumes are never flagged"*: a service with nine payers cannot be wash-suspect, however concentrated it looks |

*And every figure above carries **`generated_at` = 2026-12-25T07:02:06**, because their file recalculates roughly hourly and a figure without its moment is a figure that will be wrong by the time it is read.*

**Read the second row against the first.** *51,568 endpoints of 58,174 have claimed usage from **two or fewer payers** — which is not fraud and is the shape of this market: one operator, one wallet, one endpoint, repeated. The wash-suspect count is small (24 endpoints) and the share of calls it touches is not (2.3%).*

*Their method, in their own words, because a number without it is an opinion:* **"Cross-check of CDP Bazaar 30-day usage aggregates (calls, unique payers, last-called) against independent 10-minute HTTP probes. 'wash_suspect' = claimed volume >=1000 calls with <=2 unique payers, >=20k calls per payer, or recent payments recorded against an endpoint that answers no valid x402 handshake. Plausibility heuristic over public aggregates — not proof of wash trading; we cannot see wallet linkage. Full write-up: wash-methodology v0.1."**

**We take the aggregates and nothing else.** *Their per-endpoint scores ship in paid endpoints (`/api/v1/preflight`, `/api/v1/forensics`); nothing here is bought, and nothing per-endpoint is inferred. Their file does not mention our host.*

### Which payment schemes these counts read

**Every settlement figure in this document comes from our own 402 rail: EIP-3009 `TransferWithAuthorization` on Base USDC.** *We do not count `upto`, we do not count exact-Permit2, and we cannot see either.* **So a reader comparing our numbers with a rater's must know that the raters' scope is wider than ours in one direction and narrower in another.**

*The scheme a rater counts, as each of them states it:*

| who | what their settlement counts include |
|---|---|
| **our ledger** | **EIP-3009 only** — the rail our own 402 uses |
| CipherHouse | **EIP-3009 and `upto`, not exact-Permit2** (their method 2.1.0, since 18 Dec 2026) |

**And this is the reason to print it rather than assume it:** *CipherHouse measured that exact-Permit2 is **under 0.1%** of the settlements they cover and `upto` is **0.4%**, so no seller they publish reads zero because of a scheme they skip. Their words, and the sentence that closes the question:* **"Any 'settled $0' figure should say which schemes it reads."**

### The market's own daily series, and the first real delta

**Agent Economy publishes a daily catalogue series as CSV** — *`day, resources, hosts, paid_calls_30d, payers_30d`, 145 rows from 2026-08-02 to 2026-12-25.* **It is the only time-based source in this document, so it is the only place a market delta exists today rather than once we have two runs of our own.**

| metric | today | 30 days earlier | change |
|---|---|---|---|
| hosts | **5,866** | 4,661 | +1205 |
| paid calls, 30d | **6,240,042** | 3,679,270 | **+69.6%** |

**Two of their four columns are NOT carried, and the reason is measured rather than stylistic.** *`resources` steps by up to 95% between consecutive days — -69.5%, +94.2%, -61.1%, +91.4%, -41.7% across the series — **while `paid_calls_30d` moves by 0.1% on those same days.** `payers_30d` steps -30% on 2026-12-08, the same day as a `resources` step.*

*A catalogue does not gain and lose 90,000 endpoints in a day, twice, in opposite directions, while its calls hold steady. Those columns depend on a rule that changed mid-series, and a series whose definition moves is two series spliced.* **`hosts` and `paid_calls_30d` are smooth across every one of those days, so they are the two taken** — *and the choice is stated here rather than left to a reader to discover.*

**And it gives the first independent agreement on a market total in this document:** *their `paid_calls_30d` and x402station's claimed calls are **0.05% apart**, COMPUTED from the two totals published above rather than typed — two sources that do not share a method, compared and never blended.* *(the gap as of 2026-12-25T07:02:06; it is recomputed on every run because both totals move.)*

### The demand side: who agents actually pay

**Obols ranks routes by 30-day distinct payers** — *"what agents actually pay for, not looping volume."* **This is the only figure in this document about DEMAND rather than supply**, and it is the one that says whether anybody is buying.

| rank | category | payers / 30d | calls per payer |
|---|---|---|---|
| 1 | X Pay | **338** | ~464 |
| 2 | api.loyalspark.online | **67** | ~10 |
| 3 | Laso Finance | **44** | ~1 |
| 4 | Bitrefill | **38** | ~5 |
| 5 | API recommendation | **20** | ~114 |
| 6 | Weather forecast by city | **19** | ~9 |
| 7 | Token Price | **18** | ~104 |
| 8 | Currency Exchange Rate | **18** | ~65 |
| 9 | StableTravel | **17** | ~18 |
| 10 | Market News | **17** | ~14 |

*Digest of 2026-12-18, read from the project mailbox. Ranks 11–25 fall to **8 payers**, so the public demand curve is one leader at **338**, a steep fall, and a long floor of eight-to-ten-payer services.*

**Our absence, measured and dated: Thu, 17 Dec 2026 22:39:25 -0800 (PST).** *Not in the top 25 by 30-day distinct payers.* **An absent row with a date is a fact where a missing row is a hope** — and it agrees with our own buyer record from the other direction: *ten external payers, and every one classified as a sweeper or a contract rather than a customer.*

*And it is worth stating what the floor means, because it cuts both ways: the 25th place is eight payers, so a board this shallow does not need ten customers to admit us — it needs eight, of which at least one actually behaves like a customer.*

**Concentration of the catalogue:** *the largest single host holds **2.89%** of the **54,347 rows** this run walked — **not** of the 54,381 in the catalogue. **The walk did NOT cover the catalogue's own total** on this run, so these two denominators are different numbers and the share above is over the walked set only — *it must never be quoted as a share of the 54,381-row catalogue*.*

### Two payabilities, and why they are not one number

| test | what it asks | value | denominator | who |
|---|---|---|---|---|
| structural | reachable + a well-formed 402 (+ Solana ATA existence) | **95.3%** | 54044 resources | nsgoods |
| functional | can it actually be PAID as listed | **24.5% unpayable** | 400 endpoints | x402check (our own, published separately) |

*An endpoint can answer a perfect 402 and still be unpayable: a wrong payTo, an asset the facilitator does not settle, an expired facilitator. The structural test cannot see any of those, and the functional test cannot see the rest of the catalogue.*

## 2. Payer concentration

*CipherHouse is the only source whose subject is the payer rather than the seller, which makes it the closest thing to a buyer-side instrument on this rail.*

| what | value | source | as of |
|---|---|---|---|
| classified payer addresses | 2,514 | CipherHouse | 2026-12-23 00:20:14 UTC |
| share behaving like scripts | 66.5% | CipherHouse | 2026-12-23 00:20:14 UTC |
| top-10 hosts' share of Bazaar rows | 20.07% | CDP Bazaar | 2026-12-25 |

**A correction they published about themselves, carried here because it is the same defect class this project keeps finding:** *their window math assumed 2 s blocks until 6 Dec, so figures published before then covered ~3 days, not 30*

### The one payer figure that a seller cannot see

**27.1% of classified payer addresses are *operator test* — payers whose public Base USDC funding traces back to the seller they pay.** *(their definition; 682 of 2,514 classified addresses, as of 2026-12-23 00:20:14 UTC)*

*The same sample, all four classes:* **140 agent · 682 operator test · 19 human** — *so the addresses that look human are 19 of 2,514, which is a different order of magnitude from every other class.*

*Their own words for why it matters:* **"Seller-side counts such as settlements, paying wallets or 'organic' filters see these payers as customers, because nothing in the payment itself says otherwise."**

**This is the dimension our own payer record does not have.** *That record classifies a payer by how widely it SENDS; this asks who FUNDED it. A payer funded by the seller it pays is an operator test on every seller-side measure, however narrowly it sends — the two tests are independent, and a seller cannot run this one from its own ledger.*

**Added on their recommendation** — *they read our letter, verified the two figures we quoted of theirs, and named this as the line that answers the organic question most directly.* **Their confound is carried with it:** *exchanges, x402 facilitators and high-volume routers fund many unrelated users, so a shared funder of that kind is recorded on the payer as a confound and never moves it into operator test or script on its own.*

## 3. Our place

*Computed from the field above at 2026-12-25T12:36:41Z. A null is ABSENT, which is not the same as being last.*

* **x402 Trust:** **not on the graded board** — *absent from the graded board.*
* **CDP Bazaar:** **10 rows** listed of 54,347 resources from 3,852 distinct hosts (**0.018%**).
  * Our listed paths: `/api/arb/opportunities`, `/api/bot-status`, `/api/sales`, `/api/stats`, `/api/v1/demand-census`, `/api/v1/endpoint-demand`, `/api/v1/signal`, `/api/v1/verify-seller`, `/api/v1/whaleflow`, `/mcp#get_demand_census`
* **Price:** our floor is **$0.005** against a market median of **$0.005** — *at or below the median.* *— but that median is **5 days old** (2026-12-20T11:29:42, past the 2-day threshold); our floor is read live, the median is not.*

* **As others rate us:** *Agent Economy reports **$0.16 settled (14d)** and **1 organic paying agents** of **8 paying wallets** — *the same conclusion our own chain read reached independently, from the other side.*
* Their rating for us: **CCC**.

## 4. The day's deltas

*Against the pulse of 2026-12-24:*

| what | was | now | change |
|---|---|---|---|
| `field.bazaar_rows_returned` | 53820 | 54347 | 527 |
| `field.bazaar_distinct_hosts` | 3733 | 3852 | 119 |
| `sellers.our_settlement_14d_usd` | 0.17 | 0.16 | -0.01 |

*The series is the product: this document is regenerated daily and each run appends one point.*

## Sources

| source | read | why not, if not |
|---|---|---|
| nsgoods | yes |  |
| cdp_bazaar | yes |  |
| x402station | yes |  |
| x402apis | yes |  |
| populations | yes |  |
| agent_economy_series | yes |  |
| obols_digest | yes |  |
| x402_trust | yes |  |
| cipherhouse | yes |  |
| agent_economy | yes |  |
| obols | yes |  |
| payability_report | yes |  |
| our_ledger | yes |  |

*A source that could not be read is reported rather than omitted: an absent source and a zero are indistinguishable in a finished document, and only one of them is true.*

---

*Built by `scripts/build_pulse.py`. Every figure carries `source`, `as_of` and `method` in `docs/PULSE.json`. Nothing here is POSTed anywhere and no credential is sent to any source.*
