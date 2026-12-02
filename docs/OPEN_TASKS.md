# Open tasks

**The single list.** Everything still open, who owns it, and what it waits on.
`HANDOVER.md` is the record of what happened; `NEXT_ACTIONS.md` is the full work list.
**This file is what is still owed** — a closed item is removed rather than struck through, and
its history lives in `HANDOVER.md`. It is meant to be read in a minute, so it is rebuilt from
the current state rather than appended to.

Last rebuilt: **2026-12-02.**

---

## Waiting on a third party (nothing to do but watch)

| task | filed | waits on |
|---|---|---|
| **Anansi Haven** — listed us free, and the entry is accurate; **nothing to correct**. Claiming needs an agent registration first | 02.12 | his answer on whether a claim changes anything a buyer sees |
| **Hosannaith** — declined the census as a score input, correctly; may cite our figures with a link; was offered the on-chain shape he named | 02.12 | his word, and his Algorand coverage reaching Base |
| **Lumière PayCheck** — our paid-test queue for seven routes answers `why: "paused"`; a passed test is the whole difference between their **C** and **A** | 02.12 | their queue |
| **402reviews** — refund sent and verified on chain; false-replay fix live; correction sent | 02.12 | their retry of the three routes, and the tx hashes on the reviews |
| **PayAI** `docs#122` — remove 8 rows paying the retired address, and the `?payTo=` case bug | 01.12 | PayAI |
| **Glama** — an existing listing needs review; replied, do not resubmit | 01.12 | Glama |
| **PR #13219** — blocked on the Glama badge; a clean no was offered | 01.12 | the maintainer |
| **x402 WG #19** — the listing's ordering, so sampling is possible | 01.12 | the working group |
| **x402 #4127** — the measurement profile; our settled/delivered split is cited in it | — | the working group |
| **Blockchain IQ** — the listing is set for day one | 02.12 | their launch date |

## The owner's, and each is small

| task | where | what it needs |
|---|---|---|
| **The two OAuth grants** — **Composio** on Google (13:38Z) and on GitHub (13:53Z, with `repo` and `workflow`); Copilot Cloud at 09:15Z | `github.com/settings/connections/applications/37beeaa7020925b04e40` | confirm you authorised them, or revoke |
| **Discord `#support`** — the two questions to Glama | `discord.com/channels/1263698833520562196/1333268445172863028` | paste and send; 1,598-char version in `_tools/discord_glama_short.txt` |
| **Four X posts** — `@aiagentsarchive` (215), `@x402` reply (253), the Base post (248), the Stripe post (266) | — | paste and send |
| **The Render dashboard** — the 4th deploy failure, 01.12 17:54Z | `…/deploys/dep-dc7gceek1f9s73a3fik0` | why the API does not return |
| **Explee** — sign up and decide on the card | `explee.com/app-auto-gtm` | no `/signup` page; decide on the card |
| **The CopilotKit plan** — OpenBot connects and cannot pay under its quota | `dashboard.operations.copilotkit.ai` | buy it for the demonstration, or stop here |

## Dated

| when | what |
|---|---|
| **05.12 15:00–19:00 UTC** | CDP maintenance — **the window is covered**: the fallback takes a v2 payload (measured), and settlement self-broadcasts first |
| **06.12 · 12.12 · 29.12** | the label windows expire |
| **20.12** | the December demand-census snapshot |
| **25.12** | Blockchain IQ contest entries close |

## Open questions with no owner yet

| question | what would close it |
|---|---|
| **The arrival ledger is losing writes** — measured live 02.12: `request log write failed (TimeoutError)`, `requests_summary[funnel] unavailable (QueryCanceled)`, `/health` `degraded`. **The instrument now names the work**: `held 8.0s by dashboard-refresh — statement: SELECT path, SUM(CASE WHEN status_code …` — a full-table aggregate over `request_log` holding the ONE shared Postgres link and starving every other caller | take the slow read off the shared link — three other call sites already open their own connection |
| **One number, one date** — `x402station` reads 199,669 in one document and 92,468 in another; `Agent402` has three figures. **Each is right for its own date and none says which date** | one measurement with a stated window, then the four crawler letters |
| **The recovery path for a paid-but-undelivered settlement** — `_admit_undelivered_payment` had no test; 5 now pin it and 2 were proved to fail without their property | done — see HANDOVER §EJ |
| **The Bazaar row a settled, delivered, CDP-routed call did not create** — candidate: `_requirements_for` documents the same symptom measured on 16.11 (*a route settled through the live server is never listed; a direct local call is, within 45 seconds*). **A candidate, not an answer** | settle the same tool by a direct local call and watch the index for 45 seconds |
| **`/health` reports the sales retro-scan as never run while it runs every minute** — the two sources are now published separately, so the next read says which half is empty | one `/health` read after this deploy |
| **`_forensics/` and `_review_sdld/` read as project documentation** — an outside review reported their stale numbers as current | mark them unmistakably, or move them out of the public tree |
| **The sales backfill is clamped to 3.47 days while 10 are requested** | raise `KRISTO_SALES_RETRO_MAX_BLOCKS`, or stop calling it ten days |
| **21 returned letters in the mailbox**, the newest on 27.11 | who they went to, and why |
| **402reviews' three remaining findings** — whaleflow naming every counterparty `unknown` and its 50-row list covering ~6 h of a promised 24, and `stats` pairs on PulseChain | one measurement each |
| **`/api/v1/signal` refuses 503 for one pass after every deploy** | persist the signal snapshot the way the arbitrage one now is |
| **Token Kiosk** — offers free credits and agent-native x402 top-up; 24 days unanswered, and the top-up flow is the missing integration | a reply |
| **The three missing `payment_guards` rows** — one explanation was published and was wrong about the sequence | the row-level instrument, not another reading of the log |
