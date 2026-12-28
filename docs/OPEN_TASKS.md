# Open tasks

**The single list, in the order they are done.** Everything still open, who owns it, and what it
waits on. `HANDOVER.md` is the record of what happened; `NEXT_ACTIONS.md` is the full work list.
**This file is what is still owed** — a closed item is removed rather than struck through, and its
history lives in `HANDOVER.md`. It is meant to be read in a minute, so it is rebuilt from the
current state rather than appended to.

**This file is the STATE; `HANDOVER.md` is the HISTORY. Where they disagree, this file is right** —
so it is the first thing touched when a task closes, and `HANDOVER.md` afterwards.

**There is one project and one list.** A finding that is not in this file or in `HANDOVER.md` is not
a finding this project can act on.

Last rebuilt: **2026-12-28** — *rebuilt, not amended: the previous rebuild was 17.12 and the
stopgap block that carried the work since then has been folded in and deleted, as that block asked.*

---

## WHERE THIS STOOD WHEN IT WAS REBUILT, so the numbers below have a date

* Measured 28.12.2026, live: **21 charged paths** — 14 products and 7 buyer-worded aliases — at
  **$0.005 / $0.01 / $0.05 / $0.25 / $25**.
* **17 paying strangers**; lifetime external revenue **$0.501** across 55 settlements, with the
  service's own test traffic separated rather than mixed in. *The same two endpoints read **16 / 53 /
  $0.491** at 10:18Z today, so a seventeenth stranger paid inside five hours.*
* Refusal census, 30 days: **35 attempts, 15 settled, 20 refused**. `/validation` **2219/2219**.
  Suite **2203 passed, 16 skipped** (2219 collected).
* **And the finding that matters more than any of them:** four threads sat open in *this*
  repository with no reply from us — a paid-pilot offer 19 days old, a free listing invitation, a
  free audit offer from a correspondent we write to daily, and a green dependency bump. **The
  mailbox had a reader and this tracker had none.** There is one now (`scripts/gh_threads.py`).
  *A letter we answer in an hour and an issue we never open are the same letter from the other side.*

---

## TIER 1 — THE PEOPLE WHO WROTE TO US. Nothing else outranks this.

**The owner's rule, 25.12.2026:** *"When someone writes to us, I consider it an obligation to answer
immediately."* Everything in this tier is an answer owed to a named person, and the age is in days.

1. **Ernest — an invoice, unpaid and unanswered, 4 days.** *His own letter of 24.12 15:12Z: 15.0001
   USDC on Base to `0xEe523a51…2A3a`, with an access code.* **Measured on chain: no such transfer
   exists in a 30-day window**, so the December order is not paid. The earlier invoice (15.0002, paid
   01.12) is a **different** invoice and is settled. *We promised him a later payment on 28.11 and
   then went quiet; the honest answer is either the payment or why not, today.*
   **`docs/PAYERS_MEASURED.md` also describes that earlier payment as if it were this one — fix the
   file even if he never reads it.**
2. **Sipiteno — a reply owed, 2 days** (their letter 26.12 12:42Z), *plus* the **5 January statement
   both ways**, which is now four days away and is the one dated deliverable with another party's
   name on it. *We owe the delivery half: 6 settled calls never delivered, one of them a real
   customer.* **Their free audit of us on 20.12 was acted on the same week — see TIER 2.**
3. **Argus Lab — a paid-pilot offer, 19 days** (issue #13). *Answered 28.12: declined with the
   arithmetic, and the reciprocal offer is the sealed record they can build from our free,
   digest-bearing surfaces without our cooperation.* **Waiting on them.**
4. **Handora — a free listing invitation, 9 days** (issue #15). *Answered 28.12 with a measurement
   rather than a request: **every actionable link in their own invitation returns 404** — `/llms.txt`,
   `/sell/x402` and `/.well-known/x402` — while the root answers 200 JSON.* **Waiting on them.**
5. **Sipiteno's audit offer — 8 days** (issue #16). *Answered 28.12: the audit was already run on
   20.12 and its findings are fixed and verified; the $99 Launch Sprint is declined with the
   arithmetic — **$99 against $0.491 of external revenue is ~200×, and even against the $3.743 the
   paywall has processed including its own test traffic it is ~27×**.* **The denominator is the
   whole answer here: the same $99 is 27× or 200× depending on which figure is called "what the
   market paid us", and only the external one is the market.**
6. **Tickspan — the free receiver report §CI promised, 9 days.** *They supplied the case unprompted
   (one receiver across six domains, 554 transfers, five domains at the same $0.05); the report was
   promised and never sent.*
7. **Pharos — the sample and the licence note, written and NOT SENT.** `docs/PHAROS_PACKAGE.md` says
   **"Status: PREPARED, NOT SENT"** against §CD's *"they go out the same day"*. *The free 402
   challenge was sent instead of the paid-call sample the package specifies.*
8. **Redzad / Workflow Alpha — a direct ask, 30 days** (x402scan #1340). *They asked for one unpaid
   probe of their route after fixing a settlement bug that reverted every payment, and said a
   one-line measurement would help. Nobody replied.*
9. **minia2auk — a substantive reply owed, 18 days** (wg-domain-discovery #19). *Their ingest-side
   argument is stronger than ours was, and it is checkable: a synthesized POST default drops exactly
   the GET services whose method nobody wrote down. **The reply is a number, not agreement** — probe
   a sample of GET rows with the default and count what it would have dropped.*
10. **Obols — a trial-end note of 18.12 with no letter in the record.** *Nothing owed if the trial
    simply ended; the record should say which.*

---

## TIER 2 — THE CATALOGUE, and it is the only number nobody else has published

1. **The stale-claim corrections, and there are still ~20 recipients.** *Measured 28.12 by an audit
   of our own outgoing claims (`docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md`):*
   * **"seven paid routes, $0.005 to $0.05"** went to nine trust vendors, HIVE402, three funds and
     the discovery working group. **False on both halves** — the surface is 21 paths and the ceiling
     is $25. *Only PayAPI was ever corrected.*
   * **"457 agents, twelve payments, 5.5 cents, 135 attempts"** — our own draft file admits it was
     stale the day after it was sent, and no correction ever went out.
   * **The refusal census figures** sent to PayAI (134 settled / 63 refused) read 15 / 20 live.
   * **DONE WHERE IT WAS BEING READ — 28.12.** Every public thread this project is party to was
     searched for the phrase itself rather than for the section it came from: **`x402scan` #1340**
     carried it, in our comment of 24.11 (*"the new host and the seven routes"*), and **is corrected
     in place** (comment `8149711821`, with the 24.11 → 28.12 table and the manifest as the
     authority). The working-group thread **#19** (0 of 8 comments) and **`x402#4127`** (0 of 95)
     never carried it — *the phrase was in our draft file far more often than on the page.*
   * **DECISION — no broadcast, and the reason is recorded rather than assumed.** The ten emailed
     recipients are cold (none has replied since 29.11), and **both** stale figures *understated* us:
     seven routes instead of 21, five and a half cents instead of the live `clean_number`. So no
     recipient was misled about what we are or about risk, and a correction that is an outreach
     upside rather than a truth repair **goes out attached to the next letter to each rather than as
     a broadcast to ten non-responders** — ten near-identical corrections buy nothing and spend the
     attention the one live thread needs.
   * **The rule that does not bend:** neither figure is quoted again, and every future letter carries
     the live number **with its window and its date**.
2. **A whole live thread is missing from the letter record.** *The Sipiteno / PaidByBots
   "Payment-conformance scorecard" exchange of 25–26.12 — six inbound replies, a **15% revshare on
   verified external calls we originate**, a live listing of 7 of our routes on PaidByBots, our 88/100
   score, and the 5 January statement.* **Only a session file records it**, so any reader of
   `OUTREACH_DRAFTS.md` alone does not know it happened. *Fix the record before it is relied on.*
3. **The two defects an outside audit found most expensive are CLOSED AND VERIFIED — 28.12.**
   * `/api/v1/whale-flow` and `/api/v1/arbitrage-radar` answered **404** while the routes behind them
     answered 402. **Now 402 at the right price**, and published on both well-known documents.
   * `/api/mcp/manifest` named **12 of the 21** charged paths — it had lost `/mcp` and
     `/api/v1/endpoint-demand`. **Now 21 of 21**, with the aliases published from the same builder.
   *Both have a guard that was proved against poisoned copies rather than assumed.*
4. **The AI-vendor dependency is gone and the monthly job is ours.** *The OpenRouter key was deleted
   28.12 and the deploy that followed is live; the report is built from our own numbers.* **Nothing
   outstanding — listed here only because the next reader will look for it.**
5. **The 20.12 census snapshot exists** (`demand_census_2026-12-20.json`, private archive, two months
   held), **so the December-vs-November delta is sellable.** *The alarm that checks this
   (`scripts/check_census_snapshot.py`) is strict and **runs in no scheduled job** — no runner has
   the private archive — so it is an operator duty with a date on it. That is a known, recorded
   weakness rather than an accident.*
6. **The foresight product's real gap is the embedder.** *A hashing embedder cannot merge on meaning:
   measured 28.12, the corpus holds 6,402 items, 2,806 of 2,808 clusters are single papers and the
   largest cluster is **2** — and those two are the same paper's title with "Do" in it. The weekly
   queue now drains to zero, so what remains is the model, and changing it re-clusters the corpus and
   expires most answers on file.* **A session, not an edit.**

---

## TIER 3 — DISTRIBUTION: what is waiting on somebody else, and what is ours to do

1. **Glama — narrowed to a human answer, ticket #175400017, 0 days.** *The connector page is live and
   complete (8 tools, grade A); the score badge still reads "not listed on Glama".* **The owner's move
   is one paste** — `docs/OUTREACH_DRAFTS.md` §CK2 replaces §CK post 2, because opening their
   Add-Server form showed the hosted tab produces a connector we already have and the source tab is
   for servers users run themselves. *It is one paste and it is the last thing standing between us and
   a clean answer.*
2. **PR #13219 (`awesome-mcp-servers`) — 122 days open, ours spoke last 28.12.** *The correction is
   posted and read back: the "three-minute step" that was never taken is struck through and the
   registry measurement is beside it.* **Decision already recorded: if Glama returns a clean no, we
   close this ourselves rather than leave it open for something that cannot happen.**
3. **`awesome-x402` PR #1308 — 126 days, zero reply.** *Open since 24.08 with CI green; our 28.09
   check-in is the only comment on it.* **A second nudge is warranted now, and it should ask for a
   decision rather than repeat the offer.**
4. **PayAI `docs#122` — no reply since 01.12.** *Eight rows paying the retired address, and the
   `?payTo=` case bug.* **Waiting on them; nothing to do but watch.**
5. **`x402scan` #1340 — waiting on us** (see TIER 1 item 8), *and the dead host in it is worth
   re-checking afterwards: the listing pointed at a 404 host and we asked for a delist.*
6. **Optitransfer's conformance attestation covers nine routes** and four paid routes were added
   after that run. *A badge claiming coverage of a surface that has since doubled is a claim that does
   not match what it is over.* **Re-run it, or say what it covers in its own words.**
7. **The x402 working group — two threads, one ours to answer.** *#4508 (ours spoke last 18.12,
   waiting on them), #4127 (the fixture they asked for was supplied by **DSHCorrectover**, not us, and
   nobody has replied to our refusal-census offer of 10.12).* **Our census endpoint is still the
   worked example we offered; the honest position is that the ask was satisfied by somebody else.**
8. **The directories that read us** — two other projects list us and neither publishes a page
   (`mcptry`, `mcpbeat`, `SentinelOracle`). *No letter is owed; recorded so the next reader does not
   re-derive it.*
9. **The Handora shelf is LIVE and verified — 28.12, and it took one POST.** *Listing
   `ol_8cd6b3c26ccd16a0`, $0.05, mode **direct** — buyers pay our own `payTo` and the marketplace takes
   no fee — and Handora's own probe of our 402 reports `last_probe.passed: true`.* **What makes it
   worth having is the instrument it brings: `GET /sellers/ol_8cd6b3c26ccd16a0` publishes
   `shown_to_buyers` for the last 24 hours and 7 days** — *the first place this project can read
   whether a shelf showed us to a buyer at all, rather than inferring it from a settlement that never
   came.* **Zero is the baseline, and it is a number rather than an impression.** *To add more
   endpoints: `python scripts/_handora_list.py --endpoint /api/v1/…`; to delist: the key in
   `secrets/handora_listing.json`.* **And the invitation that produced it is its own lesson:** every
   link in it returned 404 for nine days because it needed `www`.

---

## THE OWNER'S LIST — every task that needs his hands, and nowhere else

**These are bullets rather than table rows on purpose.** The tables below are for work that can be
read in a minute; these are handovers.

### 1. Credentials he has to rotate or mint

* **The production Base RPC key — it was published.** *Committed to this **public** repository on
  04.12.2026 in `84b44e8`, in three places. Gone from the working tree; **removal does not un-publish
  it and only rotation fixes it.*** → Coinbase Developer Platform → API keys, then `BASE_RPC_URL` on
  Render. *Worst case is somebody reading Base through our quota: it cannot sign, move funds, reach
  Render or touch `payTo`.*
* **A GitLab `read_api` token** so the second pipeline can be read instead of believed
  (`secrets/gitlab_feed_token.txt` is a feed token and the API answers 401 for it).
* **`DATABASE_URL` as a GitHub repository secret**, or the daily incidents job cannot check anything
  and says so with an exit code nobody can read.
* **The four retired secrets on the private `foresight-oracle`** — delete them; they are the ones a
  rotation superseded.
* **A domain, about $10.** *It now blocks three things: the `_x402-payto` DNS discussion we were
  invited into, a corporate address Microsoft recommends, and a name that is ours rather than a
  subdomain of Render's.* **And it decides item 4 of TIER 1: Handora's claim file may need a domain
  we own.**

### 2. Money and distribution — both need his browser session, and neither is a decision

* **Glama §CK2 — one paste** (TIER 3 item 1). *The text is written and measured.*
* **Four X posts** — `@aiagentsarchive`, an `@x402` reply, the Base post, the Stripe post. *Written,
  unposted, and the account used from a session cannot send.*
* **The credit applications** — Microsoft reached the form and stopped at "no subscription"; AWS and
  Google are open. *The application text is written in the 25.12 session record.*
* **402reviews seeding — still deferred, and the arithmetic has not changed.** *Their own page says
  **we pay them**: 0.50 per endpoint plus 0.12 for up to three calls, ≈$4.16 for nine — roughly ten
  times everything the market has ever paid this service. It is an audit fee, not revenue.*
* **Explee** — the key is issued at `explee.com/app-auto-gtm/api-keys` and the signup is **a new
  credential in his name**, which is where "do not ask, just do it" stops.

### 3. Dated, so a note becomes an alarm

* **29.12.2026 — the three 30-day payer labels expire.** *The alarm is
  `python scripts/remeasure_labels.py --check`, read daily by `.github/workflows/label-windows.yml`.*
* **05.01.2027 — the revenue statement, both ways, with Sipiteno** (TIER 1 item 2).
* **07.01.2027 — the AI Lounge Pro trial decision.** *Two reminders are set.*
* **08.01.2027 — x402's North America 2027 early registration closes** ($299, the event 8–9 February,
  San Francisco). *A decision rather than a task: $299 is ~85× everything this service has ever
  earned, and the only thing that makes it worth it is one paying stranger in the room.*
* **20.01.2027 — two things on one day.** *The January census snapshot is due (operator duty; the
  December one was taken on 20.12),* **and it is the date of the one measure: one payment from an
  address that is not ours, for something expensive.**
* **20th of each month — take the census snapshot.** *`python scripts/build_demand_census.py` from a
  Render one-off job, archived as `demand_census_YYYY-MM-DD.json` in the private data repository.*

---

## Waiting on a third party (nothing to do but watch)

| task | filed | waits on |
|---|---|---|
| **Argus Lab** — paid pilot declined with the arithmetic; the reciprocal free measurement offered | 09.12 · answered 28.12 | their decision, and a "no" is a complete answer |
| **Handora** — every link in their invitation returns 404; the working registration address asked for | 19.12 · answered 28.12 | them |
| **PR #13219** (`awesome-mcp-servers`) — correction posted, registry measurement beside it | 01.12 · last word 28.12 | the maintainer; *we close it ourselves on a clean no from Glama* |
| **`awesome-x402` #1308** — open since 24.08, our check-in the only comment | 24.08 | the maintainer; **a decision is now the ask** |
| **PayAI `docs#122`** — eight rows on the retired address, and the `?payTo=` case bug | 01.12 | PayAI |
| **`x402scan` #1340** — the delist request; **their question to us is the owed half** | 26.11 | their delist, and our reply (TIER 1.8) |
| **x402 #4508** — a catalogue row is a snapshot of the last settled echo, not a live view | 18.12 | the working group |
| **x402 #4127** — the measurement profile; our refusal census is the worked example we offered | 10.12 | the working group; *the fixture they asked for came from DSHCorrectover* |
| **wg-domain-discovery #19** — the method gap, with their ingest-side argument unanswered | 25.11 | us (TIER 1.9), then the group |
| **Glama** — ticket `#175400017`; the ask is one line about whether `mcp_stdio_bridge.py` counts as "runs from source" | 28.12 | Glama's ticket, and the owner's §CK2 paste |
| **Lumière PayCheck** — our paid-test queue answers `why: "paused"`; a passed test is the difference between their **C** and **A** | 02.12 | their queue |
| **SealKeeper (Carl)** — asked how Testbench should test paid endpoints: a free test key, real payments, or neither | 28.12 | **answered 28.12: "2", with the cap in cents and three conditions** (`OUTREACH_DRAFTS.md` §CM, 0 bounces) — *and the argument is our own worst number: a free key would have marked all six settled-but-never-delivered calls green* |
| **Anansi Haven · Agent Economy · Hosannaith · Plainsight · Stabledrop · Token Kiosk** — all answered, none owed | — | nothing |

## Dated

| when | what |
|---|---|
| **29.12** | the three 30-day payer labels expire — `scripts/remeasure_labels.py --check`, read daily |
| **05.01** | the Sipiteno revenue statement, both ways: their attributed calls against whether each returned a usable answer |
| **07.01** | the AI Lounge Pro trial decision |
| **08.01** | x402 North America 2027 early registration closes ($299; the event is 8–9 February) |
| **20.01** | **the January census snapshot is due**, and it is the date of the one measure |

## Open questions with no owner yet

| question | what would close it |
|---|---|
| **The manifest named 12 of 21 charged paths and nothing noticed for a month** — the same shape as the 17.12 finding that 0 of 6 surfaces published the aliases. *What else publishes a catalogue count that no test derives?* | a sweep that compares every published machine surface against `X402_PAID_ENDPOINTS`; `scripts/manifest_vs_catalogue.py` does it for one document, and the answer is whether the sweep should be a test |
| **The MCP manifest is free, the Registry's block is capped at 4,096 bytes, and the ninth tool still costs 65 bytes more than the cap allows.** *The trimmable repetition is measured exactly.* | the trim, or an 85-character description for the ninth row — *and a paid MCP call that arrives without its `input_schema` is a settlement followed by a 400, which is why it was not rushed* |
| **The `request_log` aggregates are full scans over ~1.12M rows, and five of our external settlements carry no route at all** (20% of external revenue unattributable) | a rollup table the dashboard reads instead of the raw table; and the path that settles without writing `payment_guards.endpoint` |
| **A hanging store makes every `/health` probe pay the full read budget** — a failed read never populates the cache, so ten probes leave ten blocked threads | cache the FAILURE too, with a short TTL |
| **The bulk/person split is still a heuristic, and the 28.12 fix only marks what it can see.** *Carl's letter was bulk by every header it carried and was rescued by a question mark in its subject; the same founder writing "Following up on Testbench" is still invisible.* | a signal that does not depend on punctuation — **or the honest admission that the bulk list has to be READ rather than skimmed**, which is what `AGENTS.md` already says and what was not done |
| **The CDP fallback has never been seen carrying live traffic.** *Four incident windows measured, all UNEXERCISED; no incident has cost us a sale* | a paid call **during** an incident — the instrument catches it automatically if one happens |
| **`docs/INDEX.md`'s "Last change" line has no writer** and was five weeks stale when this file was rebuilt. *The three facts it certifies are checked; the date is not* | a derived date, or delete the line — *a date nobody writes is the defect it warns about* |
| **Three different tests have each failed in a full local run and passed in isolation — so this is a property of the suite, not of three tests.** *28.12, run 1 of 2: `test_chain_readable_vs_monitor.py::test_a_healthy_monitor_alone_is_still_enough` (**1 failed, 2196 passed** — `monitor_ready` `False` while `ready` `True`); green in run 2, and **25/25** alone. Then, in a run that took **2h02m because the machine suspended mid-suite**: `test_price_sweep.py::test_no_served_text_revives_a_banned_phantom_string` and `test_public_ledger_says_whose::test_every_public_row_carries_its_payer_class` — both **40/40** alone. A clean re-run was **2201 passed**.* **The failures do not reproduce, which means "the suite is green" is today a claim about a run rather than about the code** — and this project has fixed that class at the root before (*production threads do not start under pytest*, 28.09) | the common factor, **named before the next green run is believed**: which of these three touch the network or a live service, and whether the suite should refuse to run those when the machine has just resumed |

## The strategic question, which is the owner's

**Measured 28.12.2026, 15:05Z: 17 paying strangers, 55 settlements, $0.501 of external revenue
lifetime — and it moved inside the day.** *The same two endpoints read **16 / 53 / $0.491** at 10:18Z,
so a seventeenth stranger paid us within those five hours and the total crossed fifty cents.* **The
market's median sale is twenty-one cents.** **That is not a defect in execution — it is the ceiling of
the inbound channel**, and no amount of seller-side polish moves it.

**The one measure, and it has a date: one payment from an address that is not ours, for something
expensive, by 20.01.2027.** *Everything in this file is either owed to a person, or it is the
catalogue being made countable, or it is a handover. None of it is a plan to be discovered later.*

**And the field is still filling up on one side only.** Three teams build the money side (Stabledrop,
x402r, zauth); Plainsight sells demand data from the buyer side. **Nobody is building the delivery
side** — whether a call that settled actually returned anything, published as a comparable fact.
*That is the lane, and it is the one thing here nobody else is standing in.*
