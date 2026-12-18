# Where to look for us, and what our status is there

**Written 13.12.2026 at the owner's request:** *"help me with directories, because I only search in a few."*
**Refreshed 18.12.2026:** *every reachable row was re-measured on 18.12.2026 and the rows that changed carry
that date in place — **seven** of them had carried numbers the re-measurement contradicted, and one directory
that lists us was missing from the table altogether.* Every status below is a measurement, not a memory, and
the ones marked **UNCHECKED** are places we have never looked — *the list is worth more for those than for the
ones we already fixed.*

## The ones that list us

| where | what it is | our status, measured | next |
|---|---|---|---|
| **x402scan** (`x402scan.com`) | the ecosystem explorer, the reference for "who sells x402" | **RE-MEASURED 18.12.2026.** The issue is right and still open — **#1270, open since 2026-10-08, 6 comments, no labels** — **but the ROW COUNT is not verifiable from here:** `/server/<host>` answers **200** and renders client-side with **no rows in the response**, `/api/x402/resources` answers **HTTP 402 Payment Required**, and the **1,000-entry** `/server/` sitemap contains **no "kristo"** | claim/verify the rows — *an unverified row is a listing a buyer may discount*; **and do not carry `domain_verified` into this row — that is 402 Index's field, not x402scan's** |
| **x402apis** | x402 API directory, claimable per host | **ADDED 18.12.2026 — it was missing from this table entirely.** Live: **"✓ Claimed by its provider"**, **14 endpoints (14 healthy, 0 down)**, price per call **$0.005 to $0.25**, uptime **30 days 100%** from **252 checks**, **38 paid calls in 30 days** (settled through Coinbase CDP per the x402 Bazaar), listed since **2026-12-09**. *The claim page reads "Someone has already claimed this host".* **That the claim is OURS is documented in `docs/TASKS_SESSION_6.md`** — *the owner signed in as `hristovdimitri2-hub` and the page read "You've claimed this host (verified by file)"* — **but it is not provable from an anonymous fetch**, which is all the row itself can rest on | **the first listing surface we can correct ourselves** — keep the endpoint set and the prices true, *because the claim is worth exactly what the row says* |
| **x402 Trust** (`x402-trust.com`) | provider trust scores and a graded leaderboard | **RE-MEASURED AS A BUYER 18.12.2026.** Our row **EXISTS** at `/provider/kristo-intelligence-api.onrender.com` — **18 listed endpoints (+5 delisted), grade B, avg trust 79.3** (ecosystem average **49.6**), 30-day uptime **99.9%** (ecosystem **46.2%**), avg latency **1353 ms (EU)**, grades **A 6 · B 4 · 8 ungraded**, "**verified provider**", contact published — **and we are still correctly ABSENT from `/leaderboard`, `/providers` and `/cheapest`, where the string `kristo-intelligence` occurs 0 times.** *The earlier "23 endpoints, 78.7, 49.7, 99.7%, 1257 ms" is contradicted by the live row; the record's "grade A 80.7, 4th of 25, 0 D/F" was contradicted already; see `docs/BUYER_REPORT.md` §2d* | **the open question is a RANK, not a re-score:** *the row is live and unlisted, so the board does not read a row that exists.* **And the page is the buyer's first stop, where our absence is total** |
| **CDP Bazaar** (Coinbase, `/platform/v2/x402/discovery/resources`) | the catalogue every x402 client reads | **RE-MEASURED 18.12.2026 by walking EVERY page: `pagination.total` is 52,897 and we hold 17 rows** — **16 distinct URLs, of which 9 are HTTP paths** (`/api/sales`, `/api/arb/opportunities`, `/api/v1/whaleflow`, `/api/stats`, `/api/bot-status`, `/api/v1/signal`, `/api/v1/verify-seller`, `/api/v1/demand-census`, `/api/v1/endpoint-demand`) **plus 7 of our 8 `/mcp#<tool>` rows, with `/mcp#get_demand_census` duplicated**. *The earlier "3 of our 17 charged paths" and the aim "3 → 8" were both counts over ONE page of 1,000.* **None of the five buyer-worded aliases is in the Bazaar, and `/api/v1/verify-seller/cached` is absent** | publish the aliases; *the aliases exist to win this search and are listed nowhere in it* — the guard written before the run is in `docs/BUYER_REPORT.md` §6 |
| **Glama** (`glama.ai/mcp`) | MCP registry, the largest | **RE-MEASURED 18.12.2026.** **We are PRESENT in connector search** — for `defi` our card is **34 of 63**, for `signals` **60 of 66**; and the connector row is current and strong: **TDQS A 4.5/5.0**, scored **2026-12-09** across **8 tools**, **Status Healthy**, uptime **100% over 24 hours**, last tested **2026-12-18 18:43**, ownership verified, MCP URL `https://kristo-intelligence-api.onrender.com/mcp`. **BUT the description prose on that record is STILL STALE:** it names **three** tools (`get_bot_status`, `get_market_stats`, `get_onchain_sales`) where the record itself carries **eight** and grades **A** — `get_arbitrage_opportunities`, `get_bot_status`, `get_demand_census`, `get_market_stats`, `get_onchain_sales`, `get_trading_signal`, `get_whale_flow`, `verify_seller_receiver`. **And there is NO servers-index row:** `/mcp/servers/com.onrender.kristo-intelligence-api` returns **HTTP 301** into `/mcp/servers?query=author%3A...`, which renders **zero rows**, and `/mcp/servers/com.onrender.kristo-intelligence-api/kristo-intelligence` is a real **404** | **the stale prose** — contact routes are `support@glama.ai` (**promises 24 hours**) and `https://discord.gg/C3eCXhYWtJ`; *the earlier readings "search returns us ABSENT of 25" and "the servers record was removed" are both contradicted by the re-measurement* |
| **402reviews** (`providers.402reviews.xyz`) | paid reviews of x402 sellers | **RE-MEASURED 18.12.2026: 10 rows** — **7 HTTP paths** plus `/mcp#get_bot_status`, `/mcp#get_market_stats`, `/mcp#get_trading_signal` — **each with 7 reviews and 1 buyer**. *The earlier "7 of our 9 routes" counted routes only and missed the three MCP rows.* **The aggregate still counts "overstated" on 6 of the 10 rows, so "does not match the listing" is NOT closed** | the live 402 is the source their next review quotes — *the aggregate is theirs to recompute, not ours to argue* |
| **402 Index** | x402 directory | **RE-MEASURED 18.12.2026: 29 of our rows, `domain_verified = 1` on ALL 29, `uptime_30d = 1` on all 29** — **28 healthy and 1 degraded** (`/api/v1/demand-census`). *The 29 include all five aliases and four doubled `/mcp#tool#tool` URLs.* **The earlier "26 of our rows, `domain_verified = 0` for every one" is contradicted** | nothing — *the claim route this row shared with x402scan has been walked and every row is verified* |
| **Serverdex** (`serverdex.io`) | MCP directory, DR 52 | a page exists and is accurate; **the listing still reads "Unclaimed" and carries a `noindex` tag** — *but their own page now offers exactly the one thing this row was waiting on:* "**Claim with GitHub — free · Own the repo? One GitHub click**", *plus a free link-from-your-domain alternative* | **the condition the row was waiting on is answered** — the sign-in is one GitHub click, and it is now free |
| **x402-list** (`x402-list.com`) | directory with live status badges | listed and checked; **badge in the README since 10.12** | nothing |
| **Lumière PayCheck** | third-party paid testing | **RE-MEASURED 18.12.2026: Grade C, 74 of 100, verdict "caution", "Paid test: Not yet"** — *their own explanation: the listing changed on **2026-12-15** (the request fields added "cached"), so tests against the old listing no longer count; the points alone would give **99**, and **74 is a ceiling until a new paid test passes***. **A direct consequence of the cheap-tier work** — *the cached field that made the tier cheap is what invalidated their test* | a new paid test against the current listing — *the ceiling lifts only when one passes* |
| **x402 Doctor** (`x402-doctor.fizzl.eu`) | daily scan of the CDP Bazaar | **RE-MEASURED 18.12.2026: `days_checked 30`, `days_payable 30`, `payable_ratio 1`, streak 30**, history **30 consecutive good days (2026-11-19 to 2026-12-18)**, last scan verdict **"go"** | nothing — it rises on its own |
| **mcprush** | MCP directory | badge in the README | nothing |
| **agenteconomy.report** | publishes our catalogue with prices and descriptions | **prices accurate** — it checks our prices daily, snapshot **as_of 2026-12-18** — **and it now rates us tier CC, score 10.4, with 0 organic paying agents and $0.16 settled over 14 days** | nothing; it corrects itself — *the price snapshot is still accurate, and the rating is part of this row now* |
| **PayAI Bazaar** | the facilitator's catalogue | **indexed** — `PayAI-Bazaar/1.0` has read us **10,001 times** | the offer emailed 11.12 |
| **CDP Bazaar** (Coinbase) | Coinbase's catalogue | **indexed** — `CoinbaseBazaarDiscovery/1.0` reads us **9,252 times** | nothing yet |
| **awesome-mcp-servers** (punkpeye) | the largest MCP list, by PR | PR #13219 open since 30.08, **labels satisfied, merges clean**; the reference merged PR took **two months** | nothing — do not bump it |

## The ones that do NOT list us, and are worth a look

| where | what it is | why it matters |
|---|---|---|
| **AWS Marketplace** | **agents on Bedrock AgentCore pay for x402 products listed there** (since November 2026) | *the largest platform agents are actually built on, and it is a marketplace* — **UNCHECKED: can a seller our size list at all?** |
| **AgentOS** (`agentos.services`) | 50 skills, x402 pricing, partners with PayAI | measured 11.12: **we are not in it**, and nothing x402-related is. *A catalogue of 50, so it is small — but its agents browse the PayAI Bazaar, where we are* |
| **Xona** (`xona_agent`) | paid resources on Incentiv (43 live) | **the sell side is opening** ("publish your own resource, set your own price") — *a new listing surface with a live integration* |
| **agent-tools.cloud** | "x402 · MCP · A2A discovery directory", live stats | appeared in a search; **UNCHECKED — is our endpoint in it?** |
| **thecolony.ai** | published "call counts of 40,231 x402 listings" | a measurement of our market by someone else; **UNCHECKED — are we one of the 40,231, and what does it say?** |
| **nohumans.directory** | the directory whose probe reads us **7,747 times** | it is building the buyer-side delivery report; **our reply is drafted** |
| **Sipiteno** | the census directory (92,549 listings) whose numbers we quote | **UNCHECKED — how do we appear in their listing, and are our prices right there?** |
| **lobehub.com/mcp**, **mcptry.com**, **mcpbeat.com** | MCP directories | all three appear in our logs as crawlers; **UNCHECKED whether any of them publishes a page about us** |

## How to search, when you look

* **Search the domain, not the brand:** `kristo-intelligence-api.onrender.com` finds our rows where
  "Kristo Intelligence" is translated, abbreviated or mis-spelled. *Every directory this week found us by
  domain and named us differently.*
* **Search the route, not the company:** `/api/v1/verify-seller` is unique enough to find pages that never
  mention us by name.
* **A directory that shows a price is showing a promise.** *The two defects this week — Glama's stale
  description and 402reviews' "does not match the listing" — were both wrong text on a page we did not
  control, and both were found by reading our own row rather than by searching for our name.*

## What this list says as a whole

**Fifteen surfaces already carry us — the sixteen rows above count CDP Bazaar twice — and seven of them
carried numbers that are measurably wrong.** *That is what the 18.12.2026 refresh found, and seven is the
count, not three.* *The problem has never been that nobody lists us; it is that we did not know what those
listings said.* **So the useful habit is not a wider search — it is reading our own row wherever we find it,
and the radar does the four that publish an API.**
