# Tasks after the buyer audit — 17.12.2026

**For the next session.** *Every task has a definition of done and, where possible, a number to check it with.*
**The order is: what happens BEFORE the buyer decides, then by cost of the fix, then by structure.**

---

## TIER 0 — THE PULSE (added 17.12.2026, second instruction of the day)

### 0. One document a day, built from everyone who already measures this market

**The owner's reasoning, and it is the point of the item:** *"the six fixes from the last audit
were correct and changed nothing measurable, because they fixed how we look instead of creating
something new."* **The pulse is the something new.**

**✅ BUILT AND LIVE 17.12.2026.** *`scripts/build_pulse.py` → `docs/PULSE.md`, `docs/PULSE.json`,
`docs/PULSE_SERIES.jsonl`, served FREE at `/pulse`, `/pulse.json`, `/api/v1/pulse`,
`/api/v1/pulse.json` (verified live: HTTP 200, 9 of 9 sources readable).*

**The four sections the brief asked for:** *market size · payer concentration · OUR PLACE · the
day's deltas.* **Nine sources, all readable on the first run:** *nsgoods (the catalogue index and
the weekly payability scan), the CDP Bazaar, x402 Trust, x402apis, CipherHouse, Agent Economy,
Obols, the payability report, and our own ledger.*

**Each of the brief's five rules is ENFORCED rather than intended:**

| rule | how |
|---|---|
| every number carries its source and its date | the guard walks every figure and refuses one without `source`/`as_of`/`method` |
| our place is COMPUTED, never typed | no `our_*` key may be assigned a bare literal — **and that guard was proved RED on the exact mutation it was written for** |
| published free on a stable path | four paths, all in `X402_FREE_ENDPOINTS`, none in the paid set, each asserted |
| daily, and the series is the product | `PULSE_SERIES.jsonl`, one append per run, a 05:40 UTC cron with `concurrency` |
| an unreadable source is reported, not omitted | every source emits a health row; a null must say whether it is `absent` or `unreadable` |

**AND TWO DEFECTS WERE FOUND BY RUNNING IT RATHER THAN READING IT:**
* the route answered **500** with `NameError: name 'app' is not defined` — *a blueprint has no
  module-level Flask instance; fixed with `current_app`;*
* the **first CI run of the guard died at collection** with `ModuleNotFoundError: No module named
  'flask'`, because the workflow installed only `pytest`. *A guard that cannot be collected is a
  guard that is not running — the same class as the note in `ci.yml` that a check which does not
  run is believed.*

**What the first day measured:** *182,004 resources across 6,274 hosts, **but the last full scan
covered 27.9% of the index** — so published "market rates" are rates over a scan, not over the
catalogue. Median price **$0.005**, which is exactly our floor. The Bazaar's 1,000 rows come from
581 hosts and **the largest single host holds 1.7%**, so the catalogue is long-tailed. And we are
**not on x402 Trust's graded board**, with 2 Bazaar rows of 1,000.*

**⚠️ OWED: the second run, which is what produces a real delta.** *Today's two points are both
today, so the series says `no previous pulse` and is honest about it.*

---

## TIER 1 — the first impression (it happens before the buyer pays)

### 1. The cold start: the first paid call took 15.56 s, the next ones 2.5 s

**Measured by the buyer:** *first paid call 15.56 s; three repeats of the same route in the same minute
2.52–2.74 s. And our row in x402 Trust publishes 1257 ms.* **Expected 1.3 s, delivered 15.6 s — a factor of
twelve, on the first purchase.**

**✅ ANSWERED 17.12.2026, AND THE ANSWER IS THAT IT WAS NOT A COLD START.**
*Checked before fixing, as instructed. **All three of the possibilities below are refuted by measurement.***

| possibility | verdict | the measurement |
|---|---|---|
| the loop does not start in production | **refuted** | `Render/1.0` on `/health`: **593,419 rows / 30 days, 27,595 in the last 32 h** |
| the interval exceeds the sleep window | **refuted** | 600 s interval, ~900 s window; **the worst real gap in 24 h is 5.31 s** |
| Render sleeps regardless of traffic | **refuted** | no silence long enough to sleep in — **5.3 s vs a 900 s threshold, 170× short** |

**The number the item asked for:** *the longest gap with **no inbound request at all** over the last 24 hours
is **5.31 seconds**.* **And the instance CAN sleep** — *the 7-day view holds a **44,850 s (12.5 h)** gap on
11–12.12 and a 3,033 s one on 15.12* — *so the mechanism is real, it simply was not firing at 07:23.*

**What the log shows instead:** *`CoinbaseBazaarDiscovery/1.0` issued **30 requests to `/mcp` inside ~1.5 s**
at 07:21:25, and `KeptvowBot` challenged six paid routes.* **One worker means 15.56 s is QUEUEING, not
startup.** *If the first impression is to be defended, the lever is the worker count or a burst limit, not
the keep-alive.* **Closed with a number rather than a fix, which is what it asked for.**

**Also found:** *`Render/1.0` `/health` rows are **5.30–5.40 s apart**, which a 600 s loop cannot produce —
so a second checker hits `/health` continuously under the same user agent.* **"Is the keep-alive working"
cannot be answered by counting those rows.**

---

## TIER 2 — the defects the buyer found (all cheap)

### 2. We publish four different sizes of our own catalogue

```
the live service charges:   15 paths  (10 products + 5 aliases)
/.well-known/x402 says:      9 resources  + the 5 aliases now published
openapi.json says:          12 priced operations
docs/INDEX.md said:          8  and listed one ALIAS as a product
x402 Trust shows:           23
```

**✅ FIXED 17.12.2026, and the resolution is NOT "make them equal" — two of them were never wrong.**
*`X402_PRICE_MAP` is the product list (10). `X402_PATH_ALIASES` is the same products under a second name (5).
Together they are the 15 charged paths. **`docs/INDEX.md` was the defect:** it said 8, listed
`/api/v1/seller-check` — an ALIAS — as a product, and omitted the census, endpoint-demand and `/mcp`.*

**Done:** *`docs/INDEX.md` now names the 10 products, states that five answer under a second name, and says
why both counts are true.* **`tests/test_the_catalogue_has_one_size.py` (5 tests) holds INDEX equal to the
SOURCE rather than to a number**, *so adding a route breaks the test until the sentence is edited. The test
that matters most keeps the aliases OUT of the price map — "make the numbers agree" has a tempting wrong
answer that would advertise eleven products where six exist.* **Proved red first: the prose test failed on
the old INDEX naming exactly the three missing routes.**

### 3. Five working routes are published NOWHERE — and this is the test worth running

**`main.py:232` registers five aliases ON PURPOSE**, to carry the buyer's words into search, and
**`main.py:255` has already measured that CDP searches by words, not by path.** *Measured by the buyer:
**0 of 6 surfaces name any of the five.*** **We wrote the winning words and did not publish them.**

**✅ PUBLISHED 17.12.2026.** *They now travel in `/.well-known/x402` as an `aliases[]` block, **DERIVED from
`X402_PATH_ALIASES` and priced from `X402_PRICE_MAP`**, so the price cannot drift and adding an alias
publishes it automatically.*

**AND THEY ARE DELIBERATELY NOT IN `REAL_X402_ROUTES`** — *the vitrine is routes whose plumbing is proven by
a SETTLED CANARY, and no alias has one. `tests/test_the_aliases_are_published_and_still_not_products.py`
(5 tests) asserts both halves, because "publish the aliases" becomes "claim proven demand" if the second
half is lost.*

**⚠️ MEASURED AFTER THE DEPLOY, 17.12.2026, AND THE PREDICTION FAILED — WHICH IS THE USEFUL RESULT.**
*The aliases **are** published: verified live, **5/5 on both** `/.well-known/x402` and
`/.well-known/x402.json`. And the Bazaar went the **wrong way**.*

```
/.well-known/x402         5/5 aliases   <- the fix worked
/.well-known/x402.json    5/5 aliases   <- the fix worked
CDP Bazaar                2 of our routes (was 3), aliases 0/5
```

**WHY, AND THE TIMESTAMP SETTLES IT.** *Each Bazaar row carries `lastUpdated`; ours read
`2026-12-12T18:14:42` and `2026-12-07T14:00:28` — **settlement times, not deploy times**.*
**So the Bazaar does not read our well-known document at all: it indexes what a paying
client ECHOES at settlement**, *which is what `main.py:3761-3766` already says in its own
words ("the catalogue is populated by the settled payload").* **A route enters that
catalogue only by being PAID once, so no amount of publishing can list it.**

**THE INSTRUMENT WAS WRONG, NOT THE IDEA.** *"Bazaar 3 → 8" cannot measure whether
publishing the aliases worked, because the Bazaar is downstream of PAYMENT. It was chosen
because it had a baseline, and the baseline was a coincidence rather than a mechanism.*
**Worse, the guard was untestable as written:** *"if the Bazaar count rises and no new
external payer appears"* — **the count cannot rise without a new payment, so both halves
were the same event.** *A metric that moves only when the outcome already happened cannot
test whether the cause worked.*

**WHAT CAN MEASURE IT, and it is owed:** *the **CDP search baseline of 11 of 20
buyer-intent words** at `main.py:255-278`.* **That search reads descriptions and tags —
exactly what changed — and does not depend on anyone having paid.**

**AND ONE REAL TASK FOLLOWS FROM 61a, stated as a decision rather than slipped in:**
*if the Bazaar is populated by settled payloads, the way to list the aliases is to PAY one
— our own gas wallet, recorded as proving plumbing and not demand, exactly as
`ROUTE_CANARIES` already does for `/api/v1/endpoint-demand`.* **Cost about $0.05.**

### 4. When a buyer cannot pay, we blame the wrong thing

**The 401 says "you are not authenticated" when the truth is "you cannot afford it".** *The message lists
**four** reasons and puts the correct one **last**.*

**✅ FIXED 17.12.2026.** *`_payment_rejection_message` reads the `reason` we were already given and **leads
with it**: balance first when the wallet is short, window first when expired, nonce first when reused.*
**The information was never missing** — *`reason` carried `payai:invalid_exact_evm_insufficient_balance`
correctly, and `reason` is the field no human reads. The fix is putting it where the reader looks.*

**Done:** *`tests/test_the_refusal_leads_with_the_true_cause.py` (4 tests) asserts **which cause comes FIRST**,
not merely that balance is mentioned — the old message mentioned it too.* **It caught a flaw in my own
wording on the first run:** *the expiry message ended "the signature itself was fine", naming a competitor
before the true cause.* **An unrecognised reason degrades to "we could not identify the cause" and quotes
the raw string, rather than guessing.**

**Still open, and it is a separate question:** *the status code is still **401**, which means "not
authenticated" for a funds failure. Changing it moves a contract other clients read, so it is recorded
rather than done.*

### 5. `GET /mcp` is charged $0.005 while `POST /mcp` beside it is free

**✅ ANSWERED 17.12.2026, and "both charged or neither" turned out to be the wrong choice — neither is right.**

*Read from the source rather than assumed:*
* **GET must answer 402**, because *Coinbase's validator requires a bare GET of an INDEXED resource to
  challenge, and the eight `/mcp#tool#tool` Bazaar rows are indexed against exactly this URL* — making GET
  free would drop the rows that make the tools discoverable.
* **POST must answer a TOOL RESULT, not a 402**, because *it IS the MCP transport: a client that cannot
  complete a handshake cannot call anything.*

**So the defect was not the charging — it was that a buyer could not TELL.** *Measured from the buyer's
position: an agent probing with GET, the default first move, is asked $0.005 for a document the POST beside
it hands over free, and no surface said so.* **`GET /mcp` now carries a `charging` block stating the rule for
both methods, why each is what it is, and how to use each.**

**Done:** *`tests/test_mcp_get_is_charged_and_says_why.py` (4 tests) pins the published rule **and** the
protocol behaviour that makes it necessary, so "make them match" cannot pass.* **One failed twice on my own
mistakes** — *asserting unwrapped prose against source that wraps at 100 columns, which is a test measuring
the formatter.*

---

## TIER 3 — the structural work that is waiting

### 6. The Render job (§56) — and it now has a fourth reason

**The question:** *why did a job that returned a full payload at 09:25 on 16.12 return nothing at 10:05, while
the service read the same database with `ready: true` throughout?*
**It unblocks three things:** reading our own ledger (`inbound_traffic_audit.py`), warming the cheap tier, and
moving the producers out of the web process.
**And it now has a fourth reason, with a number:** *warming the first call (TIER 1).*

**Done when:** *there is an answer, and `inbound_traffic_audit.py --set2` returns data.*

**⚠️ HALF-ANSWERED 17.12.2026, AND THE CLAIM IS NOW PARTLY WRONG.** *The reader **works**:
`inbound_traffic_audit.py` returned a full payload — 10 sections, 1,174,127 rows, the span
17.11 06:38 → 17.12 08:32 — **on the first attempt**, and two further jobs (`_gap_probe.py`,
`_gap_probe2.py`) also returned payloads.* **So "three blocked items are one missing piece" is no longer
true: the missing piece is not the ability to RUN a job.** *What is missing is a reason to RELY on it — it
failed once on 16.12 for reasons still unnamed, and a reader that works on three of four attempts is not a
foundation.* **That is a different task and a smaller one: catch the next occurrence rather than predict it.**
*Two environment traps cost a run each, both now recorded: PowerShell 5 wrote the audit output as **UTF-16**
through a redirect, and `request_log.ts` is **TEXT, not `timestamptz`**, so an interval subtraction needs an
explicit cast.*

### 7. The $0.005 price for the cached verdict — five surfaces

*The mechanism (`?cached=1`) and the persistent store are built and tested; the price was decided by the
owner.* **The route is NEW** (a different price on the same route is impossible without the paywall charging by
mode), so it needs: the 402 challenge, `/.well-known/x402`, `openapi.json`, the declared-input map, and the
catalogue lists. **`test_visibility_seo.py` walks every machine spec and fails if one is missing.**

**Done when:** *the route answers 402 with the right amount and the live `payTo`, passes `x402conf resource`,
and all five surfaces name it.*

### 8. A reputation for the BUYER (§57f) — the idea

*Every instrument on this rail grades the SELLER. We are the only party that sees the payer from the inside,
and we already have `payer_class`, `distinct_agents_challenged` (501) and `distinct_agents_delivered` (163).*
**The first step is not a new product — it is publishing what we already know, in a shape another seller can
add to.**

**✅ THE FIRST RECORD EXISTS, 17.12.2026 — and it says we have no customers.**
*`scripts/buyer_reputation.py` → `docs/BUYER_REPUTATION.json`.* **Two halves that can
disagree, which is the point:** the seller's own ledger, and an independent chain read
(`eth_getLogs` on USDC by `from` topic, deduped by `(tx_hash, log_index)`, with
`eth_getCode` for whether the address is a contract). *A third party with any Base RPC
endpoint can repeat both.*

**WHAT IT MEASURED:**

```
window 17.11-17.12   83 settlements, 12 payers, $2.065
                     of which 2 payers and $1.730 are OURS
external             10 payers, $0.335
all time             193 settlements, 19 payers, $3.084, 15 routes
```

**0 OF 10 EXTERNAL PAYERS ARE ORGANIC** by the only clause the record can see. *Nine sent
USDC to between 193 and 1,644 distinct receivers in 30 days; the tenth is a CONTRACT.*

**AND THE PAYER A THIRD PARTY NAMED AS OUR CUSTOMER IS THE WIDEST SENDER OF ALL.**
*`Agent Economy Report` called `0x7722…5e4a` our one organic payer ("$0.005 on 2
December, at most 29 wallets a day since"). Measured over 30 days: **853 distinct
receivers**.* **The antithesis was tested rather than assumed:** *953 raw logs, 953
unique, **0 duplicates**, so it is not a chunking artefact; `eth_getCode` returns `0x`, so
it is an EOA and not a router forwarding for others; and their per-day figure and this
window total can both be true, so the disagreement is narrower than it looked.*

**THE RECORD FOUND ONE DEFECT IN ITSELF AND A GUARD NOW CATCHES IT:** *the first version
called a CONTRACT a `narrow_sender` — the organic class — on 24 receivers.
`classify()` now takes `is_contract`.* **`tests/test_the_buyer_record_does_not_flatter_us.py`
(5 tests) pins the scoping, and was proved RED by relabelling the contract as an organic
payer before it was trusted.**

**What this changes:** *the honest answer to "would the buyer pay a second time" is now a
number, and it is no. The problem was never that we cannot count our buyers.* **And the
record is the instrument TIER 2.3's discovery experiment was missing — a new payer
would be an eleventh address, visible on the next run.**

---

## TIER 4 — waiting

**`x402apis` — THE ADDRESS THAT WORKS IS `hello@`, AND THIS SECTION USED TO SAY THE OPPOSITE.**
*⚠️ CORRECTED 18.12.2026. The earlier record here read "the reply to `hello@x402apis.com` also bounced
(16.12 22:57)" and "**Every letter to them bounces**". **Both statements are false**, and the false one made us
avoid the only address that works. What is actually in the mailbox, measured 18.12.2026:*

| the letter we sent | when | what happened |
|---|---|---|
| to `mail@mail.x402apis.com` (**a Reply on their letter**) | Wed, 16 Dec 2026 22:57:18 -0800 | **the only x402apis failure** — Google's notice at 22:57:19 |
| to `hello@x402apis.com` | Wed, 16 Dec 2026 23:06:58 -0800 | **DELIVERED** — their reply of Thu, 17 Dec 2026 21:33:11 +0000 quotes it back to us verbatim |

*The failure belongs to **`mail@mail.x402apis.com` only**, not to `hello@`. Google's notice reads "no se ha
encontrado el dominio mail.x402apis.com", and its DNS lines show the `mx`, `aaaa` and `a` lookups for
`mail.x402apis.com` **all returning NOERROR with no answers**. **There is no bounce notice for
`hello@x402apis.com` anywhere in the account.***

**WHY, AND IT IS NOW MEASURED RATHER THAN GUESSED.** *Their letters carry `From: x402apis Team
<mail@mail.x402apis.com>` and **`Reply-To: hello@x402apis.com`**, with a `Return-Path` at
`rsend.mail.x402apis.com`. **`mail.x402apis.com` is a send-only subdomain: it does not resolve at all** —
*`socket.getaddrinfo` fails on **both port 25 and port 443**, and DNS returns NoAnswer for its MX, A and TXT
records (18.12.2026).* *The parent `x402apis.com` resolves normally — Cloudflare **104.21.10.17 /
172.67.162.29**, MX **route1/2/3.mx.cloudflare.net** — so the parent receives mail and serves the site.*
**The earlier explanation, that the alias was "not being configured", was the wrong one.**

**THE RULE, so the next reader cannot repeat it:**
* **Write to `hello@x402apis.com` — it is the address that works**, *proved by their reply of 17.12.2026 to
  the letter sent 16.12.2026 23:06:58.*
* **Never use `mail@mail.x402apis.com`, and never press Reply on one of their letters.** *Reply addresses the
  `From` field, which is the send-only subdomain with no inbound DNS. **That was the whole trap: the 16.12
  22:57 failure was a reply, not a hand-typed wrong address.***

**What survives from the 17.12 check, re-verified 18.12.2026:** *`https://github.com/x402apis` exists — a real
account, **6 repositories**, issues enabled on all six, `twitter_username: x402apis` — so an issue is a second
channel; the repository whose subject is the registry that lists us is `x402apis/x402-api-registry`. Their
site still publishes no address: **`/about` and `/contact` are 404**. And their domain is split — the site is
`.com`, the GitHub blog is **`https://x402apis.io/`**, and `.io` has no MX at all.*

**The claim is still unfinished, and their reply now says why:** *their checker gets HTTP 200 and exactly the
same 32 bytes we measured (verified: exact body, no redirect), and the token is tied to the signed-in account
and the host — so their fix is to sign in as `hristovdimitri2-hub`, copy the token from the claim page into
`/.well-known/x402apis.txt` and press Verify.* **The address never blocked this: the letter reached them.**

**`Xona`** — the letter is sent; waiting on whether x402 services on Base are planned.
**`Agent Economy Report`** — they answered with numbers and offered the list (25 transfers, 9 wallets, $1.01);
**ask for it**, if it has not been asked for yet.

**The owner has to paste:** `CipherHouse` (`docs/DRAFTS_for_owner/reply_to_cipherhouse_case_study.md`).

---

## The rule that came out of this audit

**A week of measuring from the inside found nothing on our own page. The buyer found five defects in one
morning — not because the numbers were hidden, but because a seller never has to search for us, read our own
row, and hear "no".**

**So before any new task, ask: would the buyer pay a second time?**
