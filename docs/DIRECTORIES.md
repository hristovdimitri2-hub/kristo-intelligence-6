# Where to look for us, and what our status is there

**Written 13.12.2026 at the owner's request:** *"help me with directories, because I only search in a few."*
Every status below is a measurement from this week, not a memory, and the ones marked **UNCHECKED** are
places we have never looked — *the list is worth more for those than for the ones we already fixed.*

## The ones that list us

| where | what it is | our status, measured | next |
|---|---|---|---|
| **x402scan** (`x402scan.com`) | the ecosystem explorer, the reference for "who sells x402" | listed; **26 of our rows with `domain_verified = 0`**; issue #1270 submitted 08.10 | claim/verify the rows — an unverified row is a listing a buyer may discount |
| **x402 Trust** (`x402-trust.com`) | provider trust scores and a graded leaderboard | **MEASURED AS A BUYER 17.12.2026.** Our row **EXISTS** at `/provider/kristo-intelligence-api.onrender.com` — **23 endpoints, grade B, avg trust 78.7** (ecosystem avg 49.7), uptime 99.7%, avg latency **1257 ms**, contact address published — **and we are ABSENT from `/leaderboard`, `/providers` and `/cheapest`, where the string `kristo-intelligence` occurs 0 times.** *The record's "grade A 80.7, 4th of 25, 0 D/F" is contradicted by the live row; see `docs/BUYER_REPORT.md` §2d* | **the open question is a RANK, not a re-score:** *the row is live and unlisted, so the board does not read a row that exists.* **And the page is the buyer's first stop, where our absence is total** |
| **CDP Bazaar** (Coinbase, `/platform/v2/x402/discovery/resources`) | the catalogue every x402 client reads | **MEASURED 17.12: holds 3 of our 17 charged paths** (`/api/sales`, `/api/arb/opportunities`, `/api/v1/whaleflow`) — **all three canonical**; the five buyer-worded aliases that exist to win this search are listed **nowhere** | publish the aliases; the measure is **3 → 8**, with the guard written before the run in `docs/BUYER_REPORT.md` §6 |
| **Glama** (`glama.ai/mcp`) | MCP registry, the largest | connector listed, ownership verified, **TDQS A**; **search returns us ABSENT of 25 for `defi` and `signals`**; the `/mcp/servers/` record was removed at our request and not restored | the Discord question (`#support`) — parked since ~02.12 |
| **402reviews** (`providers.402reviews.xyz`) | paid reviews of x402 sellers | **7 of our 9 routes**; 7 reviews, "does not match the listing" closed on 09.12 | nothing — the live 402 is the source their next review quotes |
| **402 Index** | x402 directory | **26 of our rows, `domain_verified = 0` for every one** | the same claim route as x402scan |
| **Serverdex** (`serverdex.io`) | MCP directory, DR 52 | a page exists and is accurate; **the claim has not flipped** — our side is done (link served from our domain) | abandoned unless their sign-in is one GitHub click |
| **x402-list** (`x402-list.com`) | directory with live status badges | listed and checked; **badge in the README since 10.12** | nothing |
| **Lumière PayCheck** | third-party paid testing | **grade A, 100/100, "proceed"** | nothing |
| **x402 Doctor** (`x402-doctor.fizzl.eu`) | daily scan of the CDP Bazaar | **"payable 3/3 days"** | nothing — it rises on its own |
| **mcprush** | MCP directory | badge in the README | nothing |
| **agenteconomy.report** | publishes our catalogue with prices and descriptions | **accurate** — it checks our prices daily | nothing; it corrects itself |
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

**Fourteen surfaces already carry us and three of them are wrong in a way we can fix.** *The problem has
never been that nobody lists us; it is that we did not know what those listings said.* **So the useful
habit is not a wider search — it is reading our own row wherever we find it, and the radar does the four
that publish an API.**
