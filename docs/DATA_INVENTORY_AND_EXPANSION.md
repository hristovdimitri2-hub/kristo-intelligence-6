# What we sell is data — so where does it come from, what is actually ours, and what are we throwing away

**Written 31.12.2026 at the owner's request.** *His words, in translation: "the most important thing emerging
here is collecting data, so we could think about expanding data — I don't even know where we collect it from,
but it turns out the most important thing we will sell is data."* **That is correct and it has never been
written down, which is the first defect: a project that sells data without a page naming its sources, their
licences and their failure modes is selling something it cannot describe.** *This is that page, and the
measurements in it were read from the code and the live service today, not remembered.*

---

## 1. The supply chain, field by field

**The whole catalogue, and the table is the catalogue: 14 priced keys in `main.py:189`
(`X402_PRICE_MAP`), nothing priced outside it, and every one of them on a row below.**

| What we sell | Where it comes from | Whose it is | Freshness we publish |
|---|---|---|---|
| `/api/arb/opportunities` — cross-DEX spreads on Base | **DexScreener** `api.dexscreener.com/latest/dex/search`, fetched by a background scanner; the serve path does zero RPC | **third party, free, no key** | `data_age_blocks`, snapshot persisted |
| `/api/v1/signal` — a decision per asset | **CoinGecko** (`simple/price`, market charts, trending, global) + our own signal engine and its scored track record | **mixed: theirs for the prices, ours for the decision and the score** | `freshness.coingecko` state, `stale`/`live` |
| `/api/v1/whaleflow` — large USDC movements on Base | **Base RPC** (`eth_getLogs`), written by a scan loop into `whaleflow_events` | **chain: nobody's, and ours once we classify it** | scan clock, block height |
| `/api/v1/verify-seller` — the on-chain audit of a seller the caller names | **Base RPC** (the 63-request scan) + our ledger | **ours** | `coverage.complete`, `figures_are` |
| `/api/v1/verify-seller/cached` — the same verdict, cheap | our own stored verdict (`services.audit_store`); **no chain read at all** | **ours** | the verdict's own date |
| `/api/v1/receiver-check` — what happened to one address | **Base RPC** + our ledger | **ours** | per report |
| `/api/v1/demand-census` — who is calling this market | our own Postgres ledger (`payment_guards`), a per-payer table | **ours, and nobody else can have it** | live snapshot |
| `/api/v1/endpoint-demand` — demand for ANY x402 endpoint | that endpoint's own 402 for its `payTo`, then **Base RPC** for settlements to it | **the rail's, not the product's** | per call |
| `/api/v1/census-delta` — what changed since last month | our own ledger + the payer classifier | **ours** — the classifier is a judgement, not a chain fact | as-of, per report |
| `/api/v1/since` — everything since a moment the buyer names | our own ledger | **ours** | live |
| `/api/stats` — our counters and the market snapshot | our own durable request counters and product list, plus a snapshot built from **CoinGecko**, **DexScreener** and **alternative.me** (Fear & Greed, `services/market_data.py:33`; assembled at `main.py:9612`) | **mixed** | live |
| `/api/bot-status` — the bot's own state | our own bot state + wallet state, with `last_heartbeat_means` beside the field two buyers misread (`main.py:10033-10053`); **no market data at all** | **ours** | live |
| `/api/sales` — on-chain sales history | our own ledger | **ours, and nobody else can have it** | live |
| `/mcp` (GET) — the MCP summary | the same document that `/mcp.json` serves free | **ours** | live |

**Beside them, the free surfaces that read the same supplies, and they are not for sale:** the ledger
readings (`/api/v1/settlements/export`, `/api/v1/settlement-classes`, `/api/v1/settlement-routes`,
`/api/v1/refusal-census`), the forecast list (`/api/v1/forecasts` — a claim with a `due` date and a
`resolution` field that stays `null` until it resolves), the signal track record (**`signal_history` carries
`resolution_source` on every scored row — CoinGecko first, DexScreener second,
`integrations/dashboard_store.py:1472`** — *that column is on the SIGNAL rows, not on the forecast rows, and
the first draft of this page said otherwise*), and the operator surfaces (`/health`, `/ready`,
`/openapi.json`, `/mcp.json`, `/.well-known/x402.json`).

*`tests/test_the_supply_chain_names_every_paid_route.py` holds this table equal to `X402_PRICE_MAP` in both
directions, so a route cannot be added without its source being named here — and this page cannot go on
calling something "what we sell" after it has stopped being priced. **The first draft of this table did
exactly that**: it sold `/api/v1/forecasts` and `/api/v1/settlements/export` on paper, both of which are
free, and left four paid routes out.*

**Two facts in that table are the whole strategic picture.**

1. **The market-data half of the catalogue is bought-in.** *Arbitrage spreads are DexScreener's; the prices
   behind the signal are CoinGecko's.* **Anyone can buy the same inputs, so the raw data is not a moat —
   what we add is the recombination, the scoring and the delivery record.** *That is not nothing: a scored
   track record is the only part of a signal product a buyer can check.*
2. **The CoinGecko key is a demo key.** *`services/market_data.py:137` sends the header
   `x-cg-demo-api-key`.* **Demo plans are generally not for commercial resale, and we sell the output at
   $0.01 a call — so before this gets bigger, that page has to be read and the answer written down.** *This
   is not a scare; it is an unanswered question in the supply chain of a product we already sell. The
   pricing and terms pages answer `403` to an automated reader (a bot challenge), so the licence reading is
   a browser job — theirs to click, or ours with a browser — not something this document can finish.*

### Two dated changes in that supply chain, both already published by the supplier

*Both were read from CoinGecko's own changelog today. They are the reason a supply-chain page is worth
keeping current: the inputs we borrow can change their terms on a date, and the date arrives whether or not
anyone is watching.*

- **20.01.2027, 02:00 UTC — CoinGecko cuts what the Demo (public) tier may read.** *Announced 21.12.2026:
  hourly history on `/coins/{id}/market_chart/range` drops to a **3-month** window on Demo, and on-chain
  pool lists are cut to the first 20 pools.* **Our signal resolution reads exactly that range endpoint, and
  reads it with no key at all** — `services/signal_track_record.py:199-208` is a bare `requests.get` with no
  `x-cg-demo-api-key` header, so it is on the Demo tier by construction. *In normal operation the target
  time is the signal's own 24-hour window (`main.py:2233`), so three months is a wide margin* — **but a
  re-resolution of anything older than three months comes back empty, and `fetch_price_at` returns
  `(None, "")` both for "the plan cannot see that far back" and for "no price inside the window", so the
  record will say `unresolved` (`main.py:2244`) without saying which of the two happened.** *The variance
  lookback and the shared price path use `/coins/{id}/market_chart` — the days variant,
  `services/market_data.py:247` — which the same notice leaves untouched, as it leaves `/simple/price`,
  `/search/trending` and `/global` untouched.*
- **11.01.2027, 02:00 UTC — CoinGecko accepts TLS 1.3 only.** *Announced 20.12.2026: anything older than
  TLS 1.3 stops connecting.* **Measured on this machine today: `TLSv1.3` negotiated with
  `api.coingecko.com` and with `api.dexscreener.com` (Python 3.12.10, OpenSSL 3.0.16,
  `scripts/tls_version_check.py`), so the client library we call is ready.** *Render is a different machine
  and is **not** verified; the check on the day is to read `freshness.coingecko` on `/api/v1/signal` after
  02:00 UTC and confirm it still reports a live read rather than a stale one.*

---

## 2. What is genuinely ours

*Ranked by how hard it is for anyone else to get.*

1. **Delivery.** `settled` and `delivered` on every row, with nine settled calls that produced no answer and
   a document that says a missing row does not prove nothing arrived. **No directory, no indexer and no
   chain can produce this column; only a seller can, and ours is the first one published with a digest.**
2. **Our own judgements, with their dates.** *Payer classes (crawler, canary, external), refusal reasons,
   the completeness read, the labels whose windows expired.* **A chain re-read gives you the transfers; it
   does not give you what we thought they were in November.**
3. **The scored track record.** *Signals with their outcomes, forecasts with their resolutions.*
4. **The agent-economy census as a cross-seller view.** *Three days of thread work — WITNESS on the buyer
   side, Sarmad's provider dataset, Ansinger's comparator, x402apis's missing column — point at one artefact:
   **who sells what to agents, at what price, and whether it arrived.*** *We hold the machinery
   (`settlement-classes`, `demand-census`, `endpoint-demand`, `refusal-census`) and we are the party the
   directories have already asked to read.*

---

## 3. What we throw away, which is the part that should be uncomfortable

**Two of the largest streams are deleted on a 30-day timer, and the live service says so out loud.**

- `WHALE_RETENTION_DAYS_DEFAULT = 30` — *whale events older than 30 days are deleted, at boot
  (`integrations/dashboard_store.py:482`, purged in `main.py:1061`).*
- `REQUEST_LOG_RETENTION_DAYS_DEFAULT = 30` — *the request log likewise, on a schedule whose own heartbeat
  flags it overdue past `RETENTION_OVERDUE_HOURS` (48).*
- **Measured on the live service today:** `/health` returns
  `retention {"last_run_at": "2026-12-31T06:36:52Z", "removed": 17268, "age_hours": 2.79}` — **17,268 rows
  out of the request log in one pass.** *The same block read 684 removed yesterday at 18:57Z and 522 at
  19:29Z, so the figure moves by an order of magnitude between passes, which is its own small finding about
  how much traffic this service sees from crawlers.*

**The distinction that decides how bad this is.** *Anything that lives only on Base can be re-read from Base:
the transfers, the blocks, the receivers.* **What can never be re-created is the other kind — the things we
fetched from someone else's "now", and our own judgements about them:**

- *DexScreener's spreads at 14:00 on 12 November — their free endpoint shows now, and their history is not
  ours to buy back.*
- *CoinGecko's prices at that minute, if we only hold a cache.*
- *Which wallets we classified as crawlers that week, before the labels were re-measured.*
- *What our own request log said about who asked for what, in the week the ledger lost twenty rows — and the
  request log is the stream with the largest deletion figure of the three.*

**A data business is an inventory of the past. We currently sell the present and delete the past on a
schedule, and the deletion is the one operation in this project that cannot be undone by re-running it.**

### What changed within hours of that sentence being written (31.12.2026, 16:00Z, and 16:20Z)

**The rows are still deleted at 30 days, and the INFORMATION no longer is — on BOTH of the streams that
were named above.** *The same day this page was committed, `request_log_daily` was added: one permanent row
per day, path, source, status and traffic-class — a few dozen rows a day instead of ~38,000 — written
**before** the deletion and never deleted itself.* **`main._request_log_retention` now aggregates first and
trims second, and if the aggregate fails it deletes nothing at all**, with the outcome published in
`/health` under `rollup` (`ok: false` means the deletion is NOT happening, which is a storage risk nobody
would otherwise see).

**An hour later the other deleted stream got the same treatment, and its row in this page had been
"whale events and their classes".** `whaleflow_daily` now keeps one permanent row per day **and per
threshold**: *"whale" is not a property of a transfer but of a bar that is read live from the environment
and was moved once already ($50k → $5M on 18.09.2026), so a day counted at two bars is two rows — and a
sum across them would answer no question at all while looking exactly like growth.* `/health` publishes it
as `whale_rollup`, and the count carries its own noun (`unit: "movements"`).

**And building that second half found a defect in the first one, which is the part of this page worth
keeping.** *The rollup's first version looked **three days** back while the purge reaches **thirty**. Its
twelve guards were all green, because every one of them inserted its rows inside the window it was testing.
On the real table — 1,159,242 rows across 30 days — the first deploy would have frozen about a tenth of the
history and then deleted the rest: the change destroying the information it was written to save.* **The fix
is a watermark rather than a fixed lookback** (every complete day not yet frozen, thirty of them on the
first run), **and attacking the fix found a second defect in it**: *a watermark that only asked what the
newest frozen day was would skip an old hole for ever.* **Both are now guarded, and both guards were watched
refusing.**

**Why not simply keep the rows, which is what "stop deleting" sounds like.** *Measured 31.12.2026:
`request_log` holds 1,159,242 rows inside the 30-day window — ~38,000 a day, of which **~53% is the same
internal noise** (Render's own checks and keep-alives, a flat 840 rows an hour).* **The horizon is not
what makes the data disposable; it is what fixed the 07.11 memory kill, where the board's aggregates over
~783K rows took 10–21 seconds each against an 8-second statement timeout. Raising the horizon to a year
would multiply exactly those reads by twelve.** *So the ceiling stays and the fact survives: the answer to
"we cannot re-read this" is to write down the part worth keeping, not to hoard the part that costs.*

**And the guards for it were watched refusing, not assumed to work:** *`tests/test_the_rollup_outlives_the_rows.py`
(31 guards) includes the claim that each aggregate survives the purge, that the first run reaches the whole
retained history, and that every single-row read is read by NAME; and `scripts/prove_the_rollup_guard_refuses.py`
injects seven defects — a purge that wipes the aggregate, a pass that deletes after a failed rollup, a
three-day lookback, a watermark that ignores its old end, a `/health` fallback literal written with the key
the real block stopped using, a row read by position, and a scanner that would have been blind to it — and
requires each to go red. All seven did.* **One of the existing guards had already caught a real defect in
the new SQL before any of this ran: `GROUP BY day, path, …` on the new INSERT grouped by the *input* columns
of the same names, so PostgreSQL would have raised a `GroupingError` on the first NULL while SQLite accepted
it silently** — *the dialect split `test_group_by_survives_both_dialects` was written for on 14.09, catching
it a second time.*

**And then the deployed service found a third defect that no local test could have seen, because it is not a
property of the data but of the DIALECT.** *Hours after the push, `/health` on the live service published
`rollup: {ok: false, reason: "0"}` and `whale_rollup: {ok: false, reason: "0"}`.* **A single-row read was
indexed by position — `row[0]` — and the row is a `sqlite3.Row` on SQLite but a `dict` under psycopg's
`dict_row` in production (the factory is set so panel readers can read columns by name), so it raised
`KeyError: 0`, whose `str()` is the string `"0"`.** *So the failure arrived in the one field meant to describe
it naming nothing at all.* **The deletion did not happen while the aggregate was broken — the ordering of the
two steps is what made this a stopped rollup rather than a lost history** — *and the fix is name access at
every single-row read, three guards that hand the reader `dict`s instead of `sqlite3.Row`s, and a source
scanner over the whole module that is fed the code that actually shipped. The other three Postgres-backed
stores were checked the same day and contain no positional row read at all.* **This is the page's own point
arriving a second time: a fact you cannot re-read is a fact you must have written down — and a field that
cannot say what went wrong is very nearly as bad.**

**And a fourth, found an hour later by the deploy that fixed the third: the aggregate was one statement over
the whole thirty days, and it was 6.6 times too slow for the database's own limit.** *Timed on the server
(31.12.2026, through a read-only job, with the job's own 25-second floor removed): the whole 30-day window —
1,163,048 rows — takes **52.9 seconds**, and the heaviest single day — 44,627 rows — takes **1.2 seconds**,
against a `statement_timeout` of **8**. The deployed pass was cancelled with exactly that error.* **So both
rollups now build one statement per day.** *The point of writing it here is not the speed: it is that the
aggregate is the thing that lets the deletion be honest, so a pass that cannot reach the aggregate deletes
nothing at all — which is what the live service did for the hours between the two deploys.*

---

## 4. Three expansion directions, ranked by what they cost and who buys

**A. Keep the series — cheapest, and a prerequisite for everything else.**
*Persist what we already fetch, with timestamps: spreads and pool states, prices, whale events and their
classes, the censuses.* **Cost: a table and a retention decision, no new sources, no new routes. What it
buys: in ninety days we own a ninety-day history that the free sources do not sell.** *Measured first step:
count rows per day per stream and publish that as the inventory.* **If we do nothing else from this
document, do this — and if we do only one thing, make it "stop deleting, start accumulating".**

**And the stock is now measured rather than assumed** — `scripts/data_inventory_today.py` reads only the free
surfaces and prints the inventory as of the moment it runs. **Measured 31.12.2026 at 09:31Z:**
*settlements 227 rows over 55 days with rows (2.1 a day), and the export's own published counts —
`count`, `settled_count`, `delivered_count`, `settled_not_delivered_count`, `digest.rows_count` — all agreed
with the rows when recomputed from them; forecasts 26 rows, **all made on one day** (28.12.2026), every one
still open; refusals 38 attempts over a 30-day window (22 refused, 16 settled), with `recorded_since`
07.11.2026 and the payload naming four things it cannot say; classes 18 external payers / 57 settlements /
0.516 USDC against 2 own-key payers / 156 settlements / 3.115 USDC.* **So the honest reading of "our data" is
this: one real series of 227 settlements, one forecast batch from a single day, and two large streams whose
size nobody can read because they are deleted on a timer.** *A ninety-day history cannot be bought back
later, and the forecast column shows what a series with no accumulation looks like: 26 rows, one day, and
nothing before them.*

**B. Own the market data instead of borrowing it — medium cost, direct fit with o11's market-data category.**
*Read Base pools with our own RPC (`eth_getLogs`, pool reserves, swaps) and compute spreads, depth, volume,
fees, new pools and migrations ourselves.* **Then the route is ours to license and to keep selling at scale,
the DexScreener dependency on the arb path becomes a cross-check rather than the source, and the same reads
feed `/api/v1/whaleflow`.** *Cost: RPC volume and a scanner; we already run scanners with a CDP key and
already know the trap — one RPC per scan, never per request.* **Who buys: exactly the agents o11 says they
want — trading agents that call repeatedly.**

**C. Sell the agent-economy census — highest defensibility, different customer, different price shape.**
*The cross-seller view: routes, prices, settlement counts, refusals, and delivery wherever a seller publishes
it.* **Nobody else has delivery, and every directory in this ecosystem is missing that column. This is a
subscription or a dated report, not a per-call route** — *the buyer is a directory, a seller, a fund or a
researcher, not a trading agent.* **Cost: the collection is mostly built; what is missing is the choice to
publish it as a product with a period and a price.**

---

## 5. What not to do

- **Do not rebuild CoinGecko, Binance or Chainlink price feeds.** *We would lose to them on latency,
  coverage and cost, and we would be paying for the privilege.*
- **Do not resell third-party data at a larger scale before the licence question is answered.** *The demo key
  is the specific thing to check, and the answer goes on this page.*
- **Do not add routes to look bigger.** *Twenty thin routes fed by someone else's free API is a shop window
  with nothing behind it, and this project has already decided that endpoints are not the product — the
  measure is a payment from an address that is not ours.*

---

## 6. The first step, and it is small

1. **Write the supply-chain page** (this document, kept current): every field, its source, its licence, its
   freshness, its failure mode.
2. **Read CoinGecko's demo-plan terms and record the answer** — one page, and it either clears the biggest
   legal question in the catalogue or it changes what we list.
3. **Turn on accumulation**: persist the streams we already fetch, with timestamps, and print rows-per-day
   per stream. *One table, one retention decision, no new dependency.* **The measuring half of this already
   exists — `scripts/data_inventory_today.py`, run against the live service** (it also re-derives the
   export's published counts from its own rows and exits non-zero when they disagree, *because the first
   version of that script printed a confident `delivered 0` for all 227 rows by reading a field the document
   does not have*). **And the first two tables are built: `request_log_daily` and `whaleflow_daily`, both
   permanent, both written before the deletion** — *see §3, and the three streams that still have no permanent
   aggregate: DexScreener's spreads, the price series we serve, and the censuses.*
4. **Then pick one of A, B or C** — *and only one* — with the money and the customer named before the code is
   written.

*Nothing in this document requires the owner's hands except the decision in step 4 and the licence reading
in step 2, if it turns out to need a paid plan.*
