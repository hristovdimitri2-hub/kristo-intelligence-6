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
| 1 | Add `/mcp` to OpenBot, fund its embedded wallet, buy one call of each route, keep the settlement receipts | owner (GUI) + me (verification) | not started |
| 2 | Aim every listing submission at **humans who choose tools for their agents**, and describe a task rather than a price list | me | not started |
| 3 | Fix the 19.6-second `verify-seller` read that returns `partial` — the one friction that silently kills an arriving buyer | me | needs one decision |
| 4 | Lead with the two products that are not commodities (`/api/v1/verify-seller`, `/api/v1/demand-census`) instead of seven | owner | open |

## Waiting on a third party (nothing to do but watch)

| task | filed | waits on |
|---|---|---|
| **402reviews** — three parallel settlements answered `401 replay_detected`; the false-replay fix is live, and they offered to retry those three | 01.12 12:27Z | their retry, and a reply that says the fix is live |
| **PayAPI** — `/api/v1/verify-seller` retest ($0.05 taken, body measured at 3 KB and 19.6 s, so the empty body was a read timeout) and `/api/arb/opportunities` retest after the durable-snapshot fix | 02.12 15:10Z | Chet Parker |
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
| **The $0.06 refund** | three USDC transfers on Base to `0x26eb3Ad54c12fc7133a2b2b6eddc0692D94EbCEa` | **one word** — the receiver is on the do-not-touch list |
| **The Render dashboard** | `…/deploys/dep-dc7gceek1f9s73a3fik0` (the 4th failure, 01.12 17:54Z) | the reason the API does not return |
| **Explee** | `explee.com/app-auto-gtm` | sign up (no `/signup` page) and decide on the card |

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
| **Three `payment_guards` rows that did not exist** — CLOSED 02.12: 402reviews' three parallel calls were refused as replays, which is why no row was written; a lock failure was being reported as a replay, and that is now fixed | done — see HANDOVER §DS |
| **Four deploy failures on 01.12** — each ~15 minutes, service healthy throughout | the dashboard's per-deploy reason |
| **The listing measurement script** — prints the withdrawn 60/40; `ymil`'s hand measurement says 72/28 | offset stratification before publishing |
| **`/api/v1/signal` refuses 503 for one pass after every deploy** — honest (no money is taken) and the other half of the complaint Chet's reports came from; `/api/arb/opportunities` is now served from a durable snapshot instead | persisting the signal snapshot the way the arbitrage one now is |
| **`/api/v1/verify-seller` takes ~20 s at the default 7-day window** and returns a `partial` read (`scanned_blocks` 500,000 of 3,024,001) | a shorter default window, or a budget that fits inside a probe's read timeout |
| **402reviews' three remaining smaller findings, recorded and NOT yet measured**: whaleflow names every counterparty `unknown` and its 50-row list covered ~6 h of a promised 24; `stats` lists 2 of 10 `dex_pairs_base` pairs on PulseChain | one measurement each, then a fix or a refusal |
| **arb duplicates** — CLOSED 02.12: 20 rows and only 8 distinct trades, now deduped on the trade key; measured 11 rows / 11 distinct after the fix | done — see HANDOVER §DT |
