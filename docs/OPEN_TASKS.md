# Open tasks

**The single list.** Everything still open, who owns it, and what it waits on.
`HANDOVER.md` is the record of what happened; `NEXT_ACTIONS.md` is the full work list.
**This file is what is still owed** — a closed item is removed rather than struck through, and
its history lives in `HANDOVER.md`. It is meant to be read in a minute, so it is rebuilt from
the current state rather than appended to.

**This file is the STATE; `HANDOVER.md` is the HISTORY. Where they disagree, this file is right** —
so it is the first thing touched when a task closes, and `HANDOVER.md` afterwards.

Last rebuilt: **2026-12-03.**

---

## Waiting on a third party (nothing to do but watch)

| task | filed | waits on |
|---|---|---|
| **Anansi Haven** — listed us free, entry accurate, **nothing to correct**; the claim is **done and verified live** 03.12 (`status: claimed`, `claimed_by: ag_0006a`), and `verify_disabled` was not hit | 02.12 | nothing — he asked for no money and no correction |
| **Hosannaith** — declined the census as a score input, correctly; may cite our figures with a link; named the shape he would accept (on-chain settlements to the address in the 402) | 02.12 | his word, and his Algorand coverage reaching Base |
| **Lumière PayCheck** — our paid-test queue for seven routes answers `why: "paused"`; a passed test is the whole difference between their **C** and **A** | 02.12 | their queue |
| **402reviews** — refund sent and verified on chain; false-replay fix live; correction sent | 02.12 | their retry of the three routes, and the tx hashes on the reviews |
| **PayAI** `docs#122` — remove 8 rows paying the retired address, and the `?payTo=` case bug | 01.12 | PayAI |
| **Glama** — an existing listing needs review; replied, do not resubmit | 01.12 | Glama |
| **PR #13219** — blocked on the Glama badge; a clean no was offered | 01.12 | the maintainer |
| **x402 WG #19** — the listing's ordering, so sampling is possible | 01.12 | the working group |
| **x402 #4127** — the measurement profile; our settled/delivered split is cited in it | — | the working group |
| **Blockchain IQ** — the listing is set for day one | 02.12 | their launch date |

## Ours to write, and the number is now in hand

| letter | the number it opens with | what it asks for |
|---|---|---|
| **Agent402** | **112,424 arrivals**, 2026-11-03T06:19:02Z → 2026-12-03T06:49:26Z, across the five user-agent strings it crawls us with (`snapshots/arrivals_2026-12-03.json`) | that a published count for us states its window — the same operator has three figures in the wild (151,318 / 115,162 / 114,896) |
| **x402station** | **96,348 arrivals**, same window (two strings) | the same, and that its own two figures for us (199,669 / 92,468) cannot both be dated |
| **CarbonMonitor** | **43,148 arrivals**, same window | the same |
| **x402-list-monitor** | **24,649 arrivals**, same window | the same |

## The owner's, and each is small

| task | where | what it needs |
|---|---|---|
| **The OAuth grants** — **Composio** on Google and on GitHub (with `repo` and `workflow`), and a **third one on Reddit** authorised 03.12 10:58Z; in progress: the Google removal dialog and the GitHub app page are both open | `myaccount.google.com/connections`, `github.com/settings/connections/applications/37beeaa7020925b04e40`, `reddit.com/settings/apps` | confirm and revoke all three |
| **Discord `#support`** — the two questions to Glama | `discord.com/channels/1263698833520562196/1333268445172863028` | paste and send; 1,598-char version in `_tools/discord_glama_short.txt` |
| **Four X posts** — `@aiagentsarchive` (215), `@x402` reply (253), the Base post (248), the Stripe post (266) | — | paste and send |
| **The Render dashboard** — the 4th deploy failure, 01.12 17:54Z | `…/deploys/dep-dc7gceek1f9s73a3fik0` | why the API does not return |
| **Explee** — sign up and decide on the card | `explee.com/app-auto-gtm` | no `/signup` page; decide on the card |
| **The CopilotKit plan** — OpenBot connects and cannot pay under its quota | `dashboard.operations.copilotkit.ai` | buy it for the demonstration, or stop here |

## Dated

| when | what |
|---|---|
| **05.12 15:00–19:00 UTC** | CDP maintenance — **the window is covered**: the fallback takes a v2 payload (measured), and settlement self-broadcasts first |
| **10.12 04:10 UTC** | Render maintenance on **kristo-db (Postgres)** — the database is unavailable for a few minutes. Nothing on our side to do, but the durable store, the dashboard and `/health` all read it, so the behaviour during a Postgres outage is worth one measurement |
| **06.12 · 12.12 · 29.12** | the label windows expire |
| **20.12** | the December demand-census snapshot — **take it on or after the 20th, not before**: an early one is a partial month, and archiving it would silence the alarm that exists to catch a skipped month |
| **25.12** | Blockchain IQ contest entries close |

## Open questions with no owner yet

| question | what would close it |
|---|---|
| **`request_log` has no retention and one table carries every aggregate** — ~1.1M rows in the 30-day window (2026-11-03T06:19:02Z → 2026-12-03T06:49:26Z, measured), and the dashboard's ten aggregates scan it. The shared-link starvation is fixed; the scan cost is not, and it grows every day | a rollup table (per hour or per day) that the dashboard reads instead of the raw table |
| **The Bazaar row a settled, delivered, CDP-routed call did not create** — candidate: `_requirements_for` documents the same symptom measured on 16.11 (*a route settled through the live server is never listed; a direct local call is, within 45 seconds*). **A candidate, not an answer** | settle the same tool by a direct local call and watch the index for 45 seconds |
| **The sales backfill is clamped to 3.47 days while 10 are requested** | raise `KRISTO_SALES_RETRO_MAX_BLOCKS`, or stop calling it ten days |
| **21 returned letters in the mailbox**, the newest on 27.11 | who they went to, and why — two are project letters (Ernest ×7, Ai-Agents-Archive ×1), the rest are the owner's own mail |
| **402reviews' three remaining findings** — whaleflow naming every counterparty `unknown` and its 50-row list covering ~6 h of a promised 24, and `stats` pairs on PulseChain | one measurement each |
| **Something in the suite decides whether to RUN a test from ambient state** — the skip count went 2 → 1 between two runs of the same code path (03.12.2026, `882e0e0`). Candidates: `test_settlement_export.py` ("the local ledger has no claims to shape-check", DB state) and `test_market_evaluator_markdown.py` (live DeFiLlama unreachable, network) | one `pytest -rs` run to name it, then the same treatment §EN gave the producer leak |
| **The three missing `payment_guards` rows** — one explanation was published and was wrong about the sequence | the row-level instrument, not another reading of the log |
| **Two tests whose result depends on the session, not on the code** — `test_health_never_blocks` is load-sensitive (1.19s worst-of-ten against a 1.0s budget while a second Python process ran; green idle), and the signal snapshot tests were poisoned by a live producer a sibling test started — **that second one is fixed**, see HANDOVER §EN | a budget measured against a stated load; and, for the class, a rule that no test may leave a background producer running |
