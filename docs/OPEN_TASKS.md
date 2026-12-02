# Open tasks

**The single list.** Everything still open, who owns it, and what it waits on.
`HANDOVER.md` is the record of what happened; `NEXT_ACTIONS.md` is the full work list.
**This file is what is still owed**, and it is meant to be short enough to read in a
minute — if it is not, it has stopped doing its job.

Last rebuilt: **2026-12-02.**

---

## The strategy, and the four moves in it

Full reasoning in `docs/OPENBOT_AND_AGENTCORE.md`. The short version, because the numbers
behind it are the point: **87 days live, 10 external payers, $0.206 of real revenue, 286,110
challenges met, 136 paid calls** — and the ten largest clients are all self-declared crawlers,
probers and liveness checks. Two of the ten payers are auditors probing the listing.

| # | move | owner | state |
|---|---|---|---|
| 1 | Add `/mcp` to OpenBot, fund its embedded wallet, buy one call of each route, keep the settlement receipts — **connection proven 02.12; the call reaches us and our requirement is delivered and understood; the payment is blocked by CopilotKit's cloud quota, which is a purchase decision, not a task** | owner + me | blocked on a plan decision |
| 5 | **OpenBot's job queue, for when the quota is raised** — (a) an independent buyer-side monitor that tries one call per route on a schedule and reports failures; (b) a directory check: does each listing show our price, receiver and route count correctly; (c) research: competitor pricing and new x402 directories | me | after the plan decision |
| 2 | Aim every listing submission at **humans who choose tools for their agents**, and describe a task rather than a price list | me | not started |
| 3 | The 19.6-second `verify-seller` read that returns `partial` — **an external verifier completed the call on 02.12 and read the partial coverage as a floor, so it does not kill a real buyer**; the remaining risk is a client whose read timeout is shorter, and the payment path's own 2.5-second fixed sleep is already fixed | me | downgraded, not closed |
| 4 | Lead with the two products that are not commodities (`/api/v1/verify-seller`, `/api/v1/demand-census`) instead of seven | owner | open |

## Waiting on a third party (nothing to do but watch)

| task | filed | waits on |
|---|---|---|
| **Anansi Haven (Keith Burrus)** — **listed us, free, and the entry is accurate**; asked only that we say if any wording is wrong, and **nothing is**. Reply sent, including an offer to fund his paid check — he probed `/mcp` and got the 402 but did not pay, and said so. **Claiming the listing needs an agent registration first** (`claim_listing_start` → `missing or invalid api key (register_agent first)`), and he was asked whether a claim changes anything a buyer sees beyond the flag | 02.12 19:20Z | his answer on the claim, and the free `trade_postmortem` call he offered |
| **Hosannaith (Cameron Vickers)** — declined the census as a score input, correctly (a signed result cannot rest on a seller's unverifiable ledger); **may cite our public figures with a link**, and was sent the corrected numbers plus our own caveat; **we offered the shape he named** — on-chain settlements to the address an endpoint names in its 402, for Base, with the `payTo`-sharing and `sampler` limits stated. **Note 02.12: Lumière already publishes exactly that measurement, free, with `buyerIntegrity`** | 02.12 17:34Z | his word on whether he wants it, and his Algorand-only coverage reaching Base |
| **Fund one seller test for `/api/v1/demand-census`** — at $0.25 it is `why: "above_cap"` (their tester pays up to $0.05 from its own budget), so it stays C until the seller funds one. The money goes in a circle: the endpoint's own price back to its payout wallet | 02.12 18:40Z | me — needs the gas wallet key, and the endpoint's own price |
| **Lumière's paid-test queue for our seven cheaper routes answers `why: "paused"`** — they cost us nothing when it runs, and a passed test is the whole difference between grade **C** and grade **A** | 02.12 18:40Z | their queue |
| **`maxAmountRequired` in the 402 envelope** — **CLOSED 02.12: NOT NEEDED, measured.** Their prober has read our v2 quote in **100% of 250–253 checks a week**, and their vocabulary has a status for exactly the failure predicted — `invalid_402`, *"asked for payment, but the quote couldn't be read"* — which has never fired for us. The change would have been made on a belief, against evidence | done — see HANDOVER §EA |
| **402reviews** — the $0.06 refund was sent and verified on chain (three transfers, `0x8aef666a…`, `0x24bacb5f…`, `0xa2509753…`); the false-replay fix is live; and a correction was sent because the first explanation of their 401s was wrong about the sequence | 02.12 17:05Z | their retry of the three routes, and the tx hashes attached to the reviews |
| **PayAPI** — **CLOSED 02.12: both routes passed their paid retest**, confirmed on chain (two settlements at 12:42:39 and 12:42:52, $0.005 and $0.05). **All seven paid routes are now settlement-verified by an outside party**, up from five. The seller audit came back with partial coverage, disclosed in the response, and they read it as a floor — as intended | 02.12 14:53Z | done |
| **PayAI** `docs#122` — remove 8 rows paying the retired address, and the `?payTo=` case bug | 01.12 16:54Z | PayAI |
| **Glama** — an existing listing needs review; reply to their mail, do not resubmit | 01.12 12:42Z | Glama |
| **PR #13219** — blocked on the Glama badge; a clean no was offered | 01.12 17:30Z | the maintainer |
| **x402 WG #19** — the listing's ordering, so sampling is possible; `ymil` re-measured by hand, 72/28 not 60/40 | 01.12 17:00Z | the working group |
| **x402 #4127** — the measurement profile; our settled/delivered split is cited in it | — | the working group |
| **Blockchain IQ** — **they said yes and have the receiver and transport**; all seven routes plus the eight MCP tools, from day one | 02.12 06:07Z | their launch date |

## The owner's, and each is small

| task | where | what it needs |
|---|---|---|
| **Discord `#support`** — ask Glama the two questions | `discord.com/channels/1263698833520562196/1333268445172863028` | paste and send; **1,598-char version** in `_tools/discord_glama_short.txt` |
| **X post 1b** — reply to `@x402` | `x.com/x402/status/2127810975461986434` | paste and reply (253 chars) |
| **X post 1c** — reply to the Base post | the `@joydeepbarik12` post | paste and reply (248 chars) |
| **X post 1** — reply to `@aiagentsarchive` | their launch post | paste and reply (215 chars) |
| **The Render dashboard** | `…/deploys/dep-dc7gceek1f9s73a3fik0` (the 4th failure, 01.12 17:54Z) | the reason the API does not return |
| **Explee** | `explee.com/app-auto-gtm` | sign up (no `/signup` page) and decide on the card |
| ~~**The $0.06 refund**~~ | **DONE 02.12.** Three USDC transfers from the gas wallet, verified on chain: 0.05 / 0.005 / 0.005 to `0x26eb3Ad…` — `0x8aef666a…`, `0x24bacb5f…`, `0xa2509753…`, all `status 0x1`, sender and amounts checked against the Transfer event | ~~one word~~ — given, executed, verified |

## Dated

| when | what |
|---|---|
| **05.12 15:00–19:00 UTC** | CDP maintenance; the PayAI fallback reports **78.15% uptime** |
| **06.12 · 12.12 · 29.12** | the label windows expire |
| **20.12** | the December demand-census snapshot |
| **25.12** | Blockchain IQ contest entries close |

## Answered, and both were a clean no — recorded so they are not reopened

**OMA3** (01.12): *"What I think you are talking about is not the purpose of a signed
offer. So I guess we're not interested."*
**NLnet** (03.11): *"I don't believe that this has a fit with our current funds and so I
personally wouldn't invest more time in reapplying with us."*

## Found by the new reader, and never answered

`scripts/inbox_open_threads.py` lists human threads with no reply from us, whatever their
age. Its first real run found these, and none had ever been seen:

| who | what | age |
|---|---|---|
| **Hung Cheng, Token Kiosk (gaib.ai)** | wrote twice offering **free test credits** and describing **agent-native x402 payment flows** — an agent that can top itself up is an agent that can pay us | 24 and 20 days |
| **x402 Trust** | *"Confirm your contact email for kristo-intelligence-api.onrender.com"* | 43 days |
| **x402 Trust** | eight free endpoints are catalogued as paid x402 routes at score 30.9 and they drag the host grade down; the fix is probably our own metadata | 8 rows |
| **Keith Burrus, Anansi Haven** | *"Kristo Intelligence + a free trade_postmortem call"* | 27 days |
| **European Commission** | HORIZON-EIC-2026-ACCELERATOR reminders | 30 days |

## Open questions with no owner yet

| question | what would close it |
|---|---|
| **Publish `/.well-known/paycheck.json`** — declare our payout wallet, and **declare the `receiver` query that `/api/v1/verify-seller` requires**, because Lumière's paid test sends the listed input and would otherwise get `400 receiver_required` → their **D** grade (*"the listing's example input gets 'not found'"*). **Doing nothing is a D waiting for their queue to unpause** | the file, then `POST /v1/declaration` to have it read immediately |
| **`/health` reports the sales retro-scan as NEVER RUN while it runs every minute** — measured 02.12: `sales_scan_ok_at: null` and `sales_scan_block: 0` (both are the DEFAULTS in `main.py`) against four successful `Dashboard retro scan: …` lines in the same service's log window. **An outside reviewer read it as "possibly never scanned" and wrote it down.** `_note_sales_scan_ok()` runs on the line after that log, and `/health` does read the shared heartbeat before falling back to memory — **so the mechanism is not visible from here and is NOT to be guessed** | publish `shared_sales_scan_heartbeat_at` and the raw `meta` / `dashboard_meta` reads in the payload, so the next reader sees which half is empty |
| **`_forensics/` and `_review_sdld/` contain abandoned rewrite trees that read as project documentation** — an outside review reported their numbers (4,381 lines, §66, "v5, SQLite, Stripe") as this repository's current state. **The repository's shape misled a reader; that is ours to fix** | mark them unmistakably, or move them out of the public tree |
| **The sales backfill is clamped to 3.47 days while 10 are requested** — warned on every run (`Sales backfill: 10 days requested = 4320000 blocks … budget is 1500000 — scanning 3.47 days instead`). Being honest about it does not make the window any longer | raise `KRISTO_SALES_RETRO_MAX_BLOCKS`, or stop calling it ten days |
| **`get_demand_census` has no Bazaar row, and a settled `CDP`-routed paid call through it created none** — measured 02.12: HTTP 200 delivered, $0.25 settled via CDP (tx `0x9793337a…`, block 65134446), the echo sent, the challenge structurally identical to a tool that HAS a row, and the index unchanged at 21 rows across three reads over nine minutes. **Not index lag, not our declaration, and NOT to be guessed at** — two mechanisms have been proposed and both were killed by measurement | the open `coinbase/cdp-sdk` issue, or CDP directly |
| **The Bazaar refresh tool knew 7 tools while /mcp advertises 8** — CLOSED 02.12: the dict carries all eight now, and `tests/test_the_bazaar_refresh_covers_every_tool.py` compares it against `_mcp_tools()` **and against each tool's own `inputSchema`**; proved to fail without the entry (2 of 3) | done — see HANDOVER §DX |
| **The 2.5-second fixed sleep on the paid path** — CLOSED 02.12 and **confirmed on a real settlement: 0.4 s instead of 2.5 s** (`block 65134446, head 65134448 → 65134450`) | done — see HANDOVER §DV |
| **Meridian as a fallback facilitator** — CLOSED 02.12: it rejects a v2 payload outright (`503 invalid_network` for `eip155:8453`) and requires paying into its own contract. **And our rail does not need a facilitator to settle: `verify=local canonical; settle=self-broadcast → CDP → payai`** | done — stop looking |
| **The paid round trip was ~12 seconds and lost 402reviews' three calls** — measured again on 02.12 on a real payment after the fix: **settle 1.80 s total, depth wait 0.4 s**, so the fixed 2.5-second sleep was the largest single component and it is gone. What remains is CDP's own settle time plus whatever the link is doing | downgraded; watch the next few paid calls |
| **The Bazaar row that a settled, delivered, CDP-routed paid call did not create** — **candidate found**: `_requirements_for` documents the same symptom measured on 16.11 (*"a route settled through the live server is never listed while the same route settled by a direct local call is listed within 45 seconds"*), and today's call went through the live server. **Recorded as a candidate, not an answer** — the same docstring says the remaining difference is not findable by reading the code | **the named experiment: settle the same tool by a direct local call and watch the index for 45 seconds** |
| **Is the `payai` fallback leg usable by a v2 payload?** — **CLOSED 02.12: YES, measured.** `/verify` and `/settle` both parse a v2 payload through to the EIP-712 domain check (Meridian rejected ours outright with `503 invalid_network`), and `/supported` declares versions `['1','2']`. Our code already sends `x402Version: 2` to every leg, with `paymentHeader` added for the legacy ones | done — see HANDOVER §DZ |
| **Three `payment_guards` rows that did not exist** — **the reason is NOT settled, and this entry was WRONG once already.** The first version said "no claim was attempted"; the production log shows each of the three WAS claimed and its sale recorded at 07:27:45, and that the `REPLAY blocked` lines at 07:27:49 are the buyer's RETRIES. Why `recent_claims` then held no row for a claim that succeeded is still unexplained. `NEXT_ACTIONS.md` row 83 says a third guess is not allowed, and the third guess was spent anyway | the row-level instrument, not another reading of the log |
| **The access log's asymmetry: three refused, one served, in one batch** (`NEXT_ACTIONS.md` row 82) | unexplained, and not to be re-guessed |
| **Four deploy failures on 01.12** — each ~15 minutes, service healthy throughout | the dashboard's per-deploy reason |
| **The listing measurement script** — prints the withdrawn 60/40; `ymil`'s hand measurement says 72/28 | offset stratification before publishing |
| **`/api/v1/signal` refuses 503 for one pass after every deploy** — honest (no money is taken) and the other half of the complaint Chet's reports came from; `/api/arb/opportunities` is now served from a durable snapshot instead | persisting the signal snapshot the way the arbitrage one now is |
| **`/api/v1/verify-seller` takes ~20 s at the default 7-day window** and returns a `partial` read (`scanned_blocks` 500,000 of 3,024,001) | a shorter default window, or a budget that fits inside a probe's read timeout |
| **402reviews' three remaining smaller findings, recorded and NOT yet measured**: whaleflow names every counterparty `unknown` and its 50-row list covered ~6 h of a promised 24; `stats` lists 2 of 10 `dex_pairs_base` pairs on PulseChain | one measurement each, then a fix or a refusal |
| **arb duplicates** — CLOSED 02.12: 20 rows and only 8 distinct trades, now deduped on the trade key; measured 11 rows / 11 distinct after the fix | done — see HANDOVER §DT |
