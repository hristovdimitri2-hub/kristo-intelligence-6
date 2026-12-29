# Audit — claims about our own product in letters we sent, and commitments still outstanding

**Audited:** 28.12.2026. **Sources of truth:** live `/api/mcp/manifest`, `/validation`, `/llms.txt`,
`/api/v1/settlement-classes`, `/api/v1/settlement-routes`, `/api/v1/refusal-census`,
`/api/v1/pulse.json`, `/public/signals/history`, `main.py` `X402_PRICE_MAP` + `X402_PATH_ALIASES`,
`config.py` prices, the live 402 headers, and the Gmail mailbox (INBOX + all folders, read-only)
crossed against `docs/OUTREACH_DRAFTS.md` (5927 lines, read in full).

**Live catalogue today:** 14 canonical paid paths + 5 worded aliases = **19 charged paths** —
**corrected to 21 in the addendum below, which is the number to use** (`main.py:145-255`, `283-289`);
`/api/v1/pulse.json` publishes **13 products and 5 aliases**
from `/.well-known/x402`. Prices: `$0.005` (stats, sales, bot-status, arb, verify-seller/cached, since, /mcp),
`$0.01` (signal, whaleflow), `$0.05` (verify-seller), `$0.25` (demand-census, endpoint-demand),
`$25` (receiver-check, census-delta). Range **$0.005–$25**.

---

### ADDENDUM, later the same day — two findings have moved and one action is closed

**1. The charged-path count is 21, not 19.** After this audit ran, the two names an outside audit had
measured as **404** were added properly — `/api/v1/whale-flow` and `/api/v1/arbitrage-radar` — taking
the aliases from five to **seven** and the charged paths from **19 to 21**. Measured 28.12, 14:05: the
live `/api/mcp/manifest` **and** the local one both name **21 of 21**, and both new names answer
**402 at the price they advertise** from outside (`0.01` and `0.005`). *Every "19" in this document is
the count at the moment of its run rather than today's; it is left standing, because an audit that
edits its own dated findings is no longer a record of what it found.*

**2. A1's correction is closed where it was being read, and declined as a broadcast.** Every public
thread this project is party to was searched for the phrase itself: only
**`Merit-Systems/x402scan#1340`** carried it (our comment of 24.11, *"the new host and the seven
routes"*), and it is **corrected in place** (comment `8149711821`). `wg-domain-discovery#19` and
`x402-foundation/x402#4127` returned **0 matches** — *the phrase lived in our draft file far more
often than on the page.* The ten emailed recipients are cold, and **both stale figures understated us
rather than overstating us**, so the correction is an outreach upside and not a truth repair: it goes
into the next letter to each, and no broadcast is sent. *The part that matters is the prohibition —
neither figure is quoted again.*

---

## A. FALSE PRICES AND BROKEN PROMISES — deal with these first

### A1. "seven paid routes, $0.005 to $0.05" — false on both halves, and never corrected to most recipients
- **Letters:** §A (r/x402 comment, 24.11) · §B (Ernest, 24.11) · §C (Virtuals, 24.11) · §D (Olas, 24.11)
  · §E (x402scan, 24.11) · §J1 (PayAPI, 24.11) · §L2 (Ernest, 24.11) · §N (Ernest, 24.11)
  · §O (HIVE402, 25.11) · §P (Hosannaith, 25.11) · **§P2–§P9 (x402r, Tanilo, Teppi, zauth, PEAC,
  OMATrust, AffixIO, Elara, 25–26.11)** · §Z2 (wg-domain-discovery issue #19, 25.11) · §Z3 (the list, 25.11)
- **Quote:** *"I run a paid x402 service on Base since August: seven paid routes from $0.005 to $0.05,
  plus a $0.25 dataset."* (§P, and near-verbatim in nine more)
- **True now / measured:** **14 canonical paid paths (+5 aliases)**; the advertised range in every 402
  moved to `$0.005–$0.25` on 26.11 (recorded at `main.py:216-224`), and the two `$25` products
  (receiver-check, census-delta) landed 19–20.12, taking the real range to **$0.005–$25**.
  Measured: live manifest has 11 paid entries incl. `cost_usdc 25.0`; `/.well-known/x402` publishes 13 products.
- **Why this is the top finding:** the price half was already false **the day after** several of these
  went out, and the count half has been wrong for a month. The one recipient who *was* told
  (PayAPI, §J1/§M) had the defect fixed *for* him; everyone else still holds the old numbers.
- **Action:** one short correction to each live thread — the nine trust vendors, HIVE402, the three funds,
  and the working-group list — stating the current product count, the current range, and the date it changed.

### A2. "1,246,641 requests / 457 agents / twelve payments from nine wallets / five and a half cents" — a self-description we cannot still stand behind, corrected in one thread only
- **Letters:** §N, §O, §P, §P2, §P3, §P4, §P5, §P6, §P7, §P8, §P9 (24–26.11)
- **Quote:** *"In the last thirty days it answered 1,246,641 requests and was reached by 457 distinct
  user agents. It was paid twelve times, by nine wallets that are not mine. Lifetime external revenue:
  five and a half cents. I read all 135 recorded payment attempts one at a time."*
- **The file admits the middle figure was already stale:** §P's own 26.11 correction says the measured
  truth is *"thirteen payments, ten wallets, $0.064"* — so nine letters went out understating external
  revenue, and **no correction was sent to any of them** (the correction exists only inside our own draft file).
- **True now / measured:** `/api/v1/settlement-classes` at 2026-12-28T10:18Z — `external` **16 distinct
  payers / 53 settlements / $0.491**; `clean_number` **250 settlements / $3.743**; third-party total
  **25 payers / 99 settlements / $0.703**. The 1,246,641 and 457 figures were a 30-day request-log window
  that `request_log` retention has since rolled past; they cannot be re-derived (`OPEN_TASKS.md`, section
  **P1 — the record and the numbers**, row **C9**, records the same class of loss: the published window's
  rows are gone).
- **Action:** do not re-quote 457/1,246,641/135 in any follow-up; quote the live `clean_number` with its date,
  and send the one-line correction to the recipients still in play.

### A3. The refusal census: "134 settled, 63 refused" is a different number now
- **Letter:** §AS (PayAI Network, 11.12). **Quote:** *"The same source also carries a public refusal
  census - 134 settled, 63 refused, every refusal named."*
- **True now / measured:** `GET /api/v1/refusal-census` (28.12) returns **attempts 35, settled 15,
  refused 20**, window `recorded_since 2026-11-07`, `reference_digest sha256:c4788b70…`.
  The figure is a rolling 30-day window over `payment_attempts`, so it moves by design — but the letter
  states it as a property of "the same source", and the source now says something five times smaller.
- **Action:** never quote that count again without its window and date; if PayAI replied on it, correct it.

### A4. Ernest's split-sheet invoice of 24.12 — **unpaid and unanswered**, and I could not find the money on chain
- **Letter:** §AM (28.11) promised a **later** payment; the operative request is **Ernest's own letter of
  24.12 15:12Z**: *"Payment request: send exactly 15.0001 USDC on Base to
  0xEe523a5145cfaEa8cCEc34Fb364a2A92fad62A3a … your access code is REDACTED."*
- **Measured:** a 30-day `eth_getLogs` read of that address (USDC on Base, topic2 = receiver, 60×40k
  blocks) returns **three transfers, all 0.010000 USDC, all from `0x679ecda1…`, none from us**. No
  15.0001 transfer exists in the window, so the December order is **not paid**. The earlier invoice
  (15.0002, tx `0x56373299…5eb51fc6`, block 64599773) was paid 01.12 and Ernest confirmed it in writing
  on 03.12 — these are **two different invoices** and only the first is settled.
- **Also wrong in our own record:** `docs/PAYERS_MEASURED.md:28-29` says *"`0xee523a…2a3a` is Ernest,
  the auditor we paid $15.0001"* — a figure that matches only the **unpaid December** invoice, in a file
  dated 19.11. The document has been edited to describe a later payment as an earlier one.
- **Action:** send the 15.0001, or say plainly why not, and fix `PAYERS_MEASURED.md` to name the 15.0002
  invoice that actually settled.

### A5. The joint note with Sipiteno: agreed in writing 19.12, still not published
- **Letters:** §BT (*"THE JOINT NOTE, AGREED. One page…"*), §BV (*"THE JOINT NOTE, THEN."*), §BW, §CC;
  §CH *"a joint note that is written and waiting on your v3 numbers"*.
- **True now:** `docs/JOINT_NOTE_DRAFT.md` exists with our column filled and theirs pending;
  `OPEN_TASKS.md` item 7 (**last amended 28.12**) lists it open; Sipiteno's last letter (26.12)
  promises their numbers with the 5 January statement. **Matthew Brace is waiting to read it.**
- **Action:** date it — publish our column with theirs marked pending, with the DISPUTED line as agreed.

### A6. The 5 January revenue statement, both ways — a dated commitment that is now four days out
- **Evidence:** Sipiteno 26.12: *"On the 5th you get every attributed call: what it cost the buyer,
  whether it settled, and the hashes. In return I'd value your number on whether each one returned a
  usable answer."* Our reply accepted it. `OPEN_TASKS.md` item 8: *"The number we owe them is the
  delivery half, and we already know it: 6 settled calls never delivered, one of them a real customer."*
- **Superseded 29.12.2026, and by our own public endpoint rather than by a memory:** the free pinned
  `/api/v1/settlements/export` reads `count 220 / delivered 211 / settled_not_delivered_count 9` at
  15:40Z. **The nine rows run 16.09→27.11 and six of them are on or after 09.11** — so "6" was a
  windowed count of a nine-row fact, and the sentence owed to Sipiteno is *"nine since 16 September,
  six since 9 November"*. *The "one of them a real customer" half cannot be read from the export at all,
  because it carries no payer address: that claim has to be re-derived from the local ledger before it
  goes in the statement, or dropped.*
- **Action:** nothing to decide — prepare the delivered/not-delivered column before 5 January, **reading
  the count from the export on the day.**

### A7. The funding trace we promised CipherHouse, never finished, never sent
- **Letter:** §CG (20.12). **Quote:** *"You asked how many of the seven unmeasured payers land in
  'another payer'… When the trace finishes, the count and the method go to you first."*
- **True now:** `DEMO_CAVEAT_AND_ORDER_20DEC.md:77` and `TASKS_20DEC_PRICES_APPROVED.md:79` still carry
  *"re-run the funding trace on the seven"*. Our only published number (PULSE.md) is the **old three-of-ten**
  result. No completion is recorded anywhere.
- **Action:** run it or tell them it is not coming; a promise with a named recipient is a debt.

### A8. Pharos — the sample and the licence note are prepared and explicitly not sent
- **Letters:** §CD (*"the two things I can give you cost me nothing"*… the licence given in full),
  §CB/§CD promise the **sample delivery with its exact output digest, timestamp and settlement transaction**.
- **True now:** `docs/PHAROS_PACKAGE.md:3` — *"**Status: PREPARED, NOT SENT.** The promise in section CB
  was verbatim: 'they go out the same day you tell me where to send them.'"* What §CD actually sent was the
  live 402 challenge, which is not the sample the package specifies (one real paid call, body digest, tx hash).
- **Action:** the sample costs us $0.01 to produce — send it, or record that the promise was narrowed.
- **RESOLVED 29.12.2026, ten days late.** *`docs/PHAROS_SAMPLE.json` is a real settled call —
  `/api/v1/since` at $0.005, tx `0xf7dedbd9…88f1`, block 76798784, EIP-3009 `AuthorizationUsed` nonce
  `0xfdd9f1cb…74f0`, `sha256 e6ae28ff…fd66` re-derived from the stored body before the file was written —
  and it went out as **§CQ**.* **The $0.01 in that action line was itself the reason for the delay:** the
  buyer and gas wallets held **$0.008807** between them, and the package's named route was the expensive
  one. *The route was changed to the one the package's own arithmetic is about, and the second defect this
  audit class exists to catch was found by doing it: two documents each called themselves "the licence
  note" and granted different rights — one internal use, one commercial use inside the licensee's own
  product. Only §CD was ever sent, so the wider grant governs; the unsent draft is withdrawn.*

### A9. Tickspan — the free receiver report we offered and never ran
- **Letters:** §CF (19.12) *"if you want to see the shape first, say so and I will send one real report
  for a receiver you pick, free"*; §CI (21.12) *"If you send me the receiver from your 554-transfer
  sample and the window, I will run the real report against it and send it to you before you pay anything."*
- **True now:** they told us exactly what it is — **one receiver, six domains, 554 native USDC transfers,
  five domains at the same 0.05 price** (their letter of 19.12 05:18). No report has been sent;
  §CI says two days of silence followed the previous ask.
- **Action:** they gave us the case; run §CI's promise on a receiver of our choosing and send it.

### A10. PayAI Network — a bounded daily audit offered "free" on a figure that has since changed
- **Letter:** §AS (11.12). **Quote:** *"Name up to 100 addresses from your catalog. We audit them daily
  and publish one machine-readable file at one URL, with a digest of the document each figure came from.
  … Free, no contract, no exclusivity."*
- **True now:** no URL exists in the repository or in any later letter — the artefact was never built.
  And the letter's own evidence figure (**"134 settled, 63 refused"**, A3) has moved to 15/20.
- **Action:** either build the file or withdraw the offer; an unbuilt free artefact on a stale number is a debt twice.

### A11. Optitransfer — the conformance attestation covers nine routes; we now charge on nineteen
- **Letters:** §AT (13.12) *"nine routes, one unpaid GET each, all checks passed"*; §AV (15.12) his
  independent run *"72 of 72 checks passing on all nine routes"*.
- **True now / measured:** four canonical paid routes were added **after** that run —
  `/api/v1/verify-seller/cached` (15.12), `/api/v1/since` (19.12), `/api/v1/receiver-check` (19.12),
  `/api/v1/census-delta` (20.12) — plus 5 aliases. Charged paths now **19**. The badge in the README
  dates from a suite run over a catalogue that no longer exists.
- **Action:** re-run `x402conf resource` over all 19 and republish; no letter needed unless asked.

### A12. The Sipiteno/PaidByBots thread is **absent from the letter record** — and it carries live commitments
- **Not in `OUTREACH_DRAFTS.md` at all.** It contains, from the mailbox (all folders):
  * a scorecard thread with **six** inbound replies from Maryan Kondratyuk (25–26.12);
  * acceptance of a **15% revshare** on "verified external paid calls we originate" and an agreement to
    be listed on **PaidByBots** — live and verified, 7 routes listed, hero route `/api/v1/verify-seller`;
  * our own 7/8 score (88/100) *"the only criterion that flags in our 8-point x402-readiness-verdict"*;
  * a *"statement on 5 January"*.
- **Why it matters:** the file the task calls *"the record of what we told people"* does not contain it,
  so any audit that trusts the file alone will miss it. Only `docs/SESSION_2026-12-25_THE_OUTSIDE_ANSWERED.md`
  §6 records it, summarised.
- **Action:** move this thread into `OUTREACH_DRAFTS.md` with both `To:` lines, and add PaidByBots to
  `OPEN_TASKS.md` — it is a live commercial agreement with a monthly payout.

### A13. "The nine vendors were asked and none replied" — true on 28.11, not verifiable as a standing claim
- Ten letters were sent (§O + §P–§P9). `ROLLING_10_DAYS.md` records the check on **29.11**: *"not one reply"*.
  No later check exists in any document. **Action:** re-check before repeating it; none of the ten
  business threads (Hosannaith, x402r, Tanilo, Teppi, zauth, PEAC, OMATrust, AffixIO, Elara, HIVE402)
  is in `OPEN_TASKS.md`'s waiting list.

---

## B. CLAIMS ABOUT OUR OWN PRODUCT THAT NO LONGER HOLD (lower stakes, still owed)

| # | letter | quoted claim | true now / measured |
|---|---|---|---|
| B1 | §K (Glama, 24.11) | *"Our server is a hosted x402 endpoint (7 tools…)"*; *"tools/list returns all 7 tools"* | **8 tools** (connector, grade A, verified); our own §AC/§CJ/§CK use 8. Three letters understated our own surface. |
| B2 | §AC (26.11) | *"it was 7 when this draft was written; the demand-census promotion added the eighth"* | correct at the time; superseded by B1's correction in the same thread — no action |
| B3 | §AW (16.12) | *"December in full: 34 settlements, $1.12"* | December is now 34+ and lifetime gross `$3.743` / 250 settlements (28.12) |
| B4 | §AZ, §BA (17.12) | *"83 settlements from 12 payers … ten of those are not ours"* | `external` = **16 payers / 53 settlements / $0.491** (28.12). The letter's *"10 external payers, $0.335"* is also superseded. |
| B5 | §BL (18.12) | *"15 paid paths from $0.005 to $0.25"* | **19 charged paths, $0.005–$0.25**; the `$25` products landed the next day |
| B6 | §CF (19.12) | *"$25 once for one receiver and one window. $50 a month for up to five receivers"* | matches `config.py` (`KRISTO_RECEIVER_CHECK_PRICE 25.00`) — **still true**, listed for completeness |
| B7 | §P4–§P9 | *"1 hit against 12 misses across 99 scored calls"*; §P/§P2/§P3 say **97** | `/public/signals/history` (28.12): ETH 5 hits/11 misses/43 flats, DEGEN 1/4/89 — **not the published 1/12 pair**; the two letters also disagree with each other. Say "the record at /public/signals/history, read <date>" instead of a count. |
| B8 | §U/§R/§S/§T | *"457 agents, 12 paying wallets"* | the same stale self-description as A2, quoted back to Ernest three times |
| B9 | §AA, §AB, §AC (Glama) | *"TDQS A 4.4/5.0, last tested 2026-11-25/26"* | a point-in-time reading; the score and the last-tested date both move. Fine as written with its date. |
| B10 | §J1 (PayAPI) | *"The prose description is correct: seven paid routes, $0.005 to $0.050"* | we asked them to fix **their** field while our own text was already stale (A1) |

---

## C. WHO IS WAITING ON US, WITH NO REPLY

| who | what they sent | when | what we owe |
|---|---|---|---|
| **Ernest** (`ernest@nolimb…` → he writes from `ernest-earnordie@agentmail.to`) | split-sheet order cleared, payment request 15.0001 USDC, access code **REDACTED before this file was committed** — *it is a credential and this repository is public* | 24.12 15:12Z | the payment (unpaid on chain), or a reply |
| **Maryan Kondratyuk / Sipiteno** | final terms accepted, all three wording fixes in, statement scheduled | 26.12 12:42Z | a reply — and the 5 January statement both ways |
| **Tickspan** (`tjxoals455@gmail.com`) | the 554-transfer receiver case, sent unprompted | 19.12 05:18 | the free report §CI promised |
| **Pharos** | *has not answered* since 19.12 | — | the sample + licence note are ready in `PHAROS_PACKAGE.md`; send on their reply or at our own initiative |
| **Glama** ticket #175400017 | auto-ack only | 28.12 09:15Z | nothing owed by us; `#support` posts (§CK) are the owner's to paste |
| **Obols** | trial-end note, *"a $0.50 way to keep it"* | 18.12 | no letter exists in the record; decide keep/drop |
| **Savings on our side:** x402apis | told us they are fixing the dead `mail.x402apis.com` MX | 19.12 | nothing owed; no reply needed |
| **Owner's own queue** | §CK Discord posts, four X posts (§AO), Explee key, rotating the published CDP RPC key | — | none is correspondence, all are overdue |

**Not waiting on us (checked, no reply needed):** Agent Economy Report (answered twice, then the 22.12
rating notice is automated), x402station (answered 18–19.12), CipherHouse/ratingplay (answered 18–20.12),
Optitransfer (answered 15.12), Redzad/Workflow Alpha (paid 01.12, receipt sent and read back),
Abdellah (closed 25.11), AI Agents Archive (bounced, no working channel), mcptry/mcpbeat (mirrors).

---

## D. WHAT I COULD NOT VERIFY, AND WHY

1. **The 1,246,641 / 457 / 135 figures.** `request_log` retention has rolled past the window, and the
   demand-census row count (1,494) is only served as a **paid** `$0.25` route; the free `/sample` is a schema
   example with no counts. Neither can be re-derived from outside.
2. **The full 30-day history of transfers to our receiver beyond ~30 days, and every transfer over 1 USDC.**
   `base.drpc.org` refuses ranges over 100 blocks on its free plan; `base-rpc.publicnode.com` served 60
   chunks of 40,000 blocks; the project's own keyed RPC URL is not in the repository `.env`. So the
   chain read here is a 30-day, receiver-side window and nothing older.
3. **Whether the 15.0001 was paid from a third address of ours.** I read the receiver side of Ernest's
   address only. A sender-side read of every wallet we hold would need keys I must not use, or a paid RPC.
4. **Sipiteno's v3 audit numbers** — not sent yet; the joint note's "pending" column is therefore genuine.
5. **Whether the six trust vendors and HIVE402 ever replied.** No check after 29.11 exists in any
   document, and I read the mailbox only from 01.12. A pre-December search for those six domains would
   settle it.
6. **The MCP manifest is itself inconsistent with the price map:** it omits `/api/v1/endpoint-demand`,
   `/api/v1/census-delta` and `/api/v1/refusal-census` (all of which are live, and two of which charge
   $0.25/$25). I could not determine whether that is deliberate (MCP-surface-only) or drift; the claim
   that the manifest "has named nine routes since 26.11" is carried in **`OPEN_TASKS.md`, section P2
   item 1** as an open question, and the live bytes do not show it.
7. **x402apis' claim of "46 paid calls in 30 days"** (§BB) is unverifiable from our side by their own
   admission, and their figure is above what our ledger can produce — recorded, not resolved.
8. **The "paying strangers: 16" figure** (`SESSION_2026-12-25`) versus the live `external 16` — close
   enough to be the same count with a different exclusion, but I cannot confirm the identity without the
   production ledger, which is not in this workspace.

---

## E. ONE-LINE ORDER OF WORK

1. Pay or answer **Ernest** (24.12 invoice) and **Sipiteno** (26.12 letter) — both are live commercial
   relationships with money on them.
2. Send the **A1 + A2 correction** to the recipients still holding the old figures, or decide once and for
   all to stop quoting them.
3. Publish the **joint note** (A5) and fix `PAYERS_MEASURED.md` (A4).
4. Send the two artefacts we already have written: **Pharos' sample** (A8) and **Tickspan's report** (A9).
5. Fix the **manifest** so our own surfaces agree on the catalogue count before anyone else counts it for us.
