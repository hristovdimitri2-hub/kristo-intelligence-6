# Open tasks

**The single list.** Everything still open, who owns it, and what it waits on.
`HANDOVER.md` is the record of what happened; `NEXT_ACTIONS.md` is the full work list.
**This file is what is still owed**, and it is meant to be short enough to read in a
minute — if it is not, it has stopped doing its job.

Last rebuilt: **2026-12-01 17:45 UTC.**

---

## Waiting on a third party (nothing to do but watch)

| task | filed | waits on |
|---|---|---|
| **PayAI** `docs#122` — remove 8 rows paying the retired address, and the `?payTo=` case bug | 01.12 16:54Z | PayAI |
| **PayAPI** listing correction — the four route tests, the reliability window, the three deletions | 01.12 17:09Z + 17:17Z | Chet Parker |
| **Glama** — `/mcp/servers/` record: reopen or refuse, and is resubmission the path | 01.12 12:42Z | Glama |
| **PR #13219** — blocked on the Glama badge; a clean no was offered | 01.12 17:30Z | the maintainer |
| **x402 WG issue #19** — the listing's ordering, so sampling is possible | 01.12 17:00Z | the working group |
| **OMA3** — does an authorization layer want a demand number beside the signature | 01.12 16:56Z | Alfred Tom |
| **Blockchain IQ** — ask to be listed in their Marketplace | 01.12 15:52Z | Jeremy Green |

## The owner's, and each is small

| task | where | what it needs |
|---|---|---|
| **Discord `#support`** — ask Glama the two questions | `discord.com/channels/1263698833520562196/1333268445172863028` | paste and send; **1,598-char version** in `_tools/discord_glama_short.txt` |
| **X post 1b** — reply to `@x402` | `x.com/x402/status/2127810975461986434` | paste and reply (253 chars) |
| **X post 1c** — reply to the Base post | the `@joydeepbarik12` post | paste and reply (248 chars) |
| **X post 1** — reply to `@aiagentsarchive` | their launch post | paste and reply (215 chars) |
| **The $0.06 refund** | three USDC transfers on Base to `0x26eb3Ad54c12fc7133a2b2b6eddc0692D94EbCEa` | **the receiver is on the do-not-touch list**, so it needs one word from him |
| **The Render dashboard** | `dashboard.render.com/web/srv-d9maroe7bikc73adkaug/deploys/dep-dc7aq1sipgvc738jekt0` | read the failure reason the API does not return |
| **Explee** | `explee.com/app-auto-gtm` | sign up (no `/signup` page — it is inside the app) and decide on the card; the free credits need billing set up |

## Dated — the alarms fire, and one needs watching

| when | what |
|---|---|
| **02.12 05:10 UTC** | **first scheduled run of `label-windows.yml`** — confirm it fires; a scheduled workflow that has never run is unverified |
| **05.12 15:00–19:00 UTC** | CDP maintenance; the PayAI fallback reports **78.15% uptime** |
| **06.12** | the 7-day `market_sampler_c59e` label window expires |
| **12.12** | the 13-day label window expires |
| **20.12** | the December demand-census snapshot is due |
| **25.12** | Blockchain IQ contest entries close |
| **29.12** | the three 30-day label windows expire |

## Open questions with no owner yet

| question | what would close it |
|---|---|
| **The three missing `payment_guards` rows** — three refused hashes are absent from all 171 rows, and nothing in the code deletes them | the external database URL from Render's dashboard, or Render support |
| **The deploy failures** — three on 01.12, each ~15 minutes, service healthy throughout | the dashboard's per-deploy reason |
| **The listing measurement script** — prints the withdrawn 60/40 | offset stratification before it can be published |

## Done, for contrast — so the list above can be trusted

Redzad's $0.02 and its receipt; SealKeeper; the GLM balance (it was never empty); the
GitLab pipeline; the Python version pin; the label and census alarms (built and verified
end to end); the Glama image's `localhost` endpoints; the receiver's checksum; the PayAI
row refresh; the contest entry (verified against the judges' own procedure).
