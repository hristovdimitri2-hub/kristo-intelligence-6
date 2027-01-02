# Open tasks — the consolidated list

**The single list, in the order they are done.** Everything still open, who owns it, and what it waits
on. `HANDOVER.md` is the record of what happened; `docs/NEXT_ACTIONS.md` is the full history of the work.

**This file is the STATE; `HANDOVER.md` is the HISTORY. Where they disagree, this file is right** — so it
is the first thing touched when a task closes, and `HANDOVER.md` afterwards.

**There is one project and one list.** A finding that is not in this file or in `HANDOVER.md` is not a
finding this project can act on.

**How "nothing was dropped" is guaranteed rather than promised.** The owner's instruction of 29.12.2026,
translated from the Bulgarian he said it in: *"when you finish all the tasks, you consolidate absolutely
all of them without dropping anything — these droppings cost us everything; check everything backwards
for what it was."* So this rebuild was driven from an exhaustive, cited inventory —
**`docs/TASK_INVENTORY_29DEC2026.md`, 179 numbered rows, each with a `file:line`** — and **every row
number appears in this file as `→ #N`**. `scripts/check_task_coverage.py` reads both files and refuses if
a row has no home here, printing the two counts side by side. *A list that claims completeness and a
guard that has never refused are both worth nothing; the guard was run red before it was believed.*

Last rebuilt: **2026-12-29** — *a consolidation, not an amendment: the 179-row inventory was folded in
whole, and the 24 contradictions it found are carried below with an owner each.*

---

## WHERE THIS STOOD WHEN IT WAS REBUILT, so the numbers below have a date

* Measured 29.12.2026, live: **21 charged paths** — 14 products and 7 buyer-worded aliases — at
  **$0.005 / $0.01 / $0.05 / $0.25 / $25**. `/validation` **2225/2225**. Suite **2209 passed, 16 skipped**
  (2225 collected) — *six tests were added today: five for this file's coverage guard and one for the
  plan bound, which is why the published number moved from 2219.*
* **External revenue, lifetime: 17 payers / 55 settlements / $0.501.** The paywall's own `clean_number`
  is **252 settlements / $3.753**; the third-party figure is **26 payers / 101 settlements / $0.713**.
  *Three figures for three different questions, and the external one is the market.* **The five documents
  that state this differently are reconciled below, because a number that lives in five places is a
  number that is wrong in four of them** → C9.
* Refusal census, 30 days: **35 attempts / 15 settled / 20 refused**.
* **The four expired payer labels were re-measured today** and written back into
  `scripts/competitor_recon.py`: `c59e` dormant for a fifth window; `54e1` fell on both halves at once
  for the first time; `a19f`'s acceleration was real and November was its top; **`e3ba` now measures
  3 receivers / 3 transfers / 0.022 USDC, which our own classifier reads as `human`** — its label is
  kept for recognition, and the consequence is an open question below, not a decision taken quietly.
* **And the standing finding:** the mailbox has had a reader since 28.11 and the *tracker* did not. There
  is one now, and this file is it. *A letter we answer in an hour and an issue we never open are the same
  letter from the other side.*

---

## FINISHED TODAY — 29.12.2026, so tomorrow does not start with them

* **The four expired payer labels, re-measured and committed** (`00eb0f6`, suite read green first:
  2203 passed / 16 skipped) → #47.
* **The bulk-mail question mark**: a message that is bulk by every header but whose subject asks a
  question is now marked rather than hidden — the fix that would have caught Carl's letter a day earlier,
  with two tests, one of which pins the accepted cost → #25.
* **Argus Lab closed** at issue #13 with the arithmetic, and the issue **closed** → #6.
* **Redzad / Workflow Alpha answered** (`x402scan` #1340, comment `8185086183`) and their reply read in
  full: the dead dispatcher route is confirmed gone, and **their 402 carries a real
  `extensions.bazaar` output schema** — the first seller we have measured who does → #11, #33.
* **Abdellah's thread is CLOSED on both sides** (`holistis/agent-receipt-verify#127`, completed): he
  confirmed the run was 25.11 and the row's date stays, both of our corrections are in his `RESULTS.md`
  verbatim, and every hash he publishes for our files matches. **This file has said otherwise for a day,
  and that is exactly the class of mangled record the sweep exists to catch.**
  *His date claim was checked against the repository rather than accepted on his word — the whole
  discipline in that thread was reading bytes instead of messages, and a confirmation from the author of
  the file is still a claim: **`RESULTS.md` gained the second row in `cc986dd2` at 25.11 15:35Z**, the
  wording fix landed in **`d48eaa1e` at 18:13Z the same day**, and the later correction about whose
  decision logic it was in `8199c3cd` on 28.11 at 19:51Z. The date holds.***
* **PR #4508's six red checks are NOT ours — and the correction to this very paragraph is that the
  answer was in a field this file had never read.** *The six "jobs" are six separate runs, each with
  **zero jobs and no log at all**; none of those workflows reads `docs/`, which is the only thing our
  patch touches; and four unrelated forks sit in the identical state. That half stands.* **But "the
  correct action is nothing on the branch and nothing on the thread" was wrong, and it was wrong
  because every reader this project owns reads *comments* and nobody read *reviews*:** a maintainer
  (`mialbu`) had put **`CHANGES_REQUESTED`** on the pull request on **15.12** asking for two changes,
  and the newer `updated_at` was a CI event, not a comment — so the thread's last word really was ours
  and the pull request was still waiting on us. **And the sharper half: item 1 of that review had been
  announced as done on 18.12 and never committed.** *The comment quoted the exact wording "as added to
  item 5"; the branch still carried only the original +12/−0.* **Both items are now in the branch as
  the signed `e7312cbbea` — the trim the reviewer asked for and the dropped-field line agreed with
  `@axveritasprotocol` — and the reply that answers him by name is posted (`8188031224`), with a
  one-line correction (`8188083500`) because the first attempt went in unsigned and was replaced.**
  *The first attempt went through the contents API, which does not sign, and this repository requires
  signed commits* → #35, #64, C5.
* **The owner's report for 28.12 was written, and the four expired payer labels were the last alarm it
  raised** → #47.
* **The list's own top item was half wrong, and the Sent folder said so.** *Ernest was answered on 28.12;
  the list still asked for the letter, so the owner would have written one that had already gone. That is
  the third instance of the same thing in one day, so the class is named in `HANDOVER.md` §FD rather than
  only the instance being fixed* → #1.
* **Four contradictions were closed by deriving the numbers instead of arguing about them:** the
  charged-path count (**14 canonical + 7 aliases = 21**, enforced by
  `tests/test_the_catalogue_has_one_size.py`), the MCP tool count (**eight**, which is why `README.md`
  now lists the census tool it had been omitting), the published test count (**2225**, derived by
  `scripts/bump_suite_count.py`), and the pointer length in `docs/INDEX.md`, which is now stated once
  instead of twice with two different values. *And the sweep's own row 2 turned out to be the stale
  half: `docs/PAYERS_MEASURED.md` had already been corrected, and the task list was still asking for
  the fix — which is the same defect one layer up* → C3, C4, C12, C20, #2.
* **`scripts/competitor_recon.py`'s label alarm is clean**: `remeasure_labels.py --check` passes on all
  five labels for the first time since 22.12.
* **The 179-row inventory itself** (`docs/TASK_INVENTORY_29DEC2026.md`) and the coverage guard — *the
  first time this project can say "every task" and point at the evidence.*

---

## TOMORROW — 30.12.2026, in the order they are done

**One day, ten things, and the order is the order of who is waiting.** The rest of this file is the
standing state; this block is the plan.

1. **Ernest — the payment decision, because the letter has already gone.** *He was answered on 28.12 with
   the reason and three ways forward, read back out of the Sent folder; the invoice is five days old, and
   he is the third party who has done the most for this project for the least money* → #1.
2. **`x402-foundation/x402` #4508 — DONE 29.12: the maintainer's review was answered and both changes
   are in the branch.** *The six failing runs are still not ours (no jobs, no log, no `docs/`), but the
   blocker was a `CHANGES_REQUESTED` review from 15.12 that no reader here had ever fetched, and the
   first of the two changes it asked for had been announced in a comment on 18.12 and never
   committed.* **Signed commit `e7312cbbea`; comments `8188031224` and `8188083500`; review re-request
   refused by the API (404 — a non-collaborator cannot request reviewers), so the `@`-mention is the
   notification** → #35, #64, C5.
3. **The nine mechanical contradictions that put a false number in a document somebody will read or
   paste** — the charged-path count, the MCP tool count, the test count, the two `OPEN_TASKS` section
   citations that point at sections that do not exist, the `INDEX.md` pointer length, and the Ernest
   invoice identity in `PAYERS_MEASURED.md`. *Each is a five-minute fix and each is currently a lie with
   a `file:line`* → C3, C4, C8, C12, C18, C20, #2, #27, #99.
4. **Tickspan — the free receiver report, written from data we already hold.** *Promised in §CI on 21.12
   and not sent; the case was theirs, unprompted* → #9.
5. **Pharos — DONE 29.12: the sample is produced and sent.** *`docs/PHAROS_SAMPLE.json` holds one real
   settled call on Base with its body, digest, tx and EIP-3009 nonce, sent as §CQ. The package named the
   wrong route at twice the price we held, and two documents both called themselves "the licence" — both
   corrected in `PHAROS_PACKAGE.md`. Producing it found the clock-skew and needle defects on the money
   path, fixed the same day* → #10.
6. **minia2auk — DONE 29.12: the ingest-side number measured and posted.** *21 charged paths: 20 dropped
   by a POST default, 0 false-admitted, 1 neither (`/mcp`). The reply is a number with the per-row
   record beside it, not agreement* → #12.
7. **Sipiteno — prepare the 05.01 statement, both ways, with the settled-never-delivered calls named
   individually, and the count read from the pinned export on the day rather than from any document.**
   *Doing it on 30.12 rather than 04.01 is the difference between a statement and an excuse.* **29.12:
   the number this list carried — "six" — is a WINDOWED count of a nine-row fact.** *`/api/v1/settlements/
   export` (free, pinned) reads `count 220 / delivered 211 / settled_not_delivered_count 9` at 15:40Z, and
   the nine rows run 16.09→27.11 with six of them on or after 09.11.* **So the statement says "nine since
   16 September, six since 9 November" and never "six" alone** → #3, #4.
8. **The two external verifications that change decisions**: whether `402reviews` pays us or we pay them
   (C2), and whether the `x402apis` listing is claimed (C14). *Both flip a decision from cost to channel,
   and both are one page read* → #45, #79.
9. **The owner's pastes, in one sitting**: Glama §CK2, the AI Lounge launch form (free until 31.12),
   the reply to AurelSon Husson's comment on his own AI Lounge post (drafted 29.12), the feed question
   with a real number that §CT promised, **the Circle Agent Marketplace intake form** (three fields plus
   the receiver address, which is his decision and not mine), and the three replies that are already
   written (Discord, `@xpayllc`, Reddit) → #29, #52, #55, #57, #58, #59, #175, #176.
10. **The GitHub sweep of every related repository** — the §0 duty, and the one that has twice found an
    unanswered question a day late → #144.

---

## P0 — THE PEOPLE WHO WROTE TO US, AND THE THINGS WITH A DATE ON THEM

**The owner's rule, 25.12.2026:** *"When someone writes to us, I consider it an obligation to answer
immediately."* Everything here is an answer owed to a named person or a clock already running.

1. **Ernest — the invoice is unpaid; the silence is over.** *His letter of 24.12 15:12Z asks for 15.0001
   USDC on Base to `0xEe523a51…2A3a`, with an access code. **Measured on chain: no such transfer exists
   in a 30-day window.** The earlier invoice (15.0002, paid 01.12) is a different invoice and is settled.*
   **He was answered on 28.12 — the reason and three ways forward, read back out of `[Gmail]/Enviados` —
   so what is left is the payment itself, which is the owner's money decision and not a letter** → #1.
   *And `docs/PAYERS_MEASURED.md` was already corrected in place; the line asking for that fix was the
   stale half* → #2, C8. **This list said "unpaid and unanswered" until 29.12 and would have had the
   owner write a letter that had already gone — the third time in one day that the mailbox knew something
   the tracker did not.**
2. **Sipiteno — the 05.01.2027 revenue statement, both ways, with the settled-never-delivered calls
   named individually and the count taken from the pinned export that day.** *The one dated deliverable
   with another party's name on it, and the half we owe is the delivery half.* **29.12: "six" was
   superseded in our own mail — the pinned export says nine, six of them since 9 November** →
   #3, #4.
3. **Tickspan — the free receiver report §CI promised, 10 days.** *They supplied the case unprompted (one
   receiver across six domains, 554 transfers, five domains at the same $0.05); the report was promised
   and never sent* → #9.
4. **Pharos — DONE 29.12, ten days after the promise and with the reason.** *§CD sent the challenge and
   called it the sample; the settled sample is now real and sent as §CQ. **The delay was our own
   arithmetic:** the package named a $0.01 route while the buyer and gas wallets held $0.008807, so it
   could not have been produced without an unexplained outflow from the published receiver* → #10.
5. **minia2auk — DONE 29.12: the measurement was run and the reply is posted.** *`wg-domain-discovery`
   #19, comment `8187604371`. The run is on our own 21 charged paths: **20 dropped by a POST default
   (405), 0 false-admitted, 0 admitted-and-matching, 1 neither** (`/mcp` answers POST 400 because it
   wants a JSON-RPC body), published per-row at `docs/INGEST_METHOD_MEASUREMENT.json` so anyone can
   re-run it. **The second bucket is empty because we answer 405 rather than a catch-all 402** — a
   property of our rows, and the reply says so rather than claiming his mechanism failed* → #12.
6. **The 30-day stop rule was due to be evaluated on 19.12.2026 and no evaluation exists anywhere.**
   *The owner adopted the rule himself: fewer than 3 distinct wallets in 30 days and we stop building new
   endpoints. **Four canonical paid routes were added after the check date** — `/api/v1/verify-seller/cached`
   (15.12), `/api/v1/since` (19.12), `/api/v1/receiver-check` (19.12), `/api/v1/census-delta` (20.12) — so
   the rule was either met or broken and we did not look* → #169, C19.
7. **`x402-foundation/x402` #4508 — MERGED 30.12.2026 at 14:41:18Z, and it is the first pull request of
   ours that a repository we do not own has accepted.** *The maintainer (`mialbu`) had put
   `CHANGES_REQUESTED` on it on 15.12, item 1 of that review had been announced as done on 18.12 and never
   committed, and the six failing jobs named against `421c570` were fork-permission noise — zero jobs, no
   log, and none of those workflows reads `docs/`, which is the only thing the patch touches.* **Both
   review items were committed as the signed `e7312cbbea` on 29.12, the reply that answers him by name is
   comment `8188031224`, and the merge landed with no further ask.** *What is worth keeping from it is the
   defect, not the win: **every reader this project owned read comments and nobody read reviews**, so a
   `CHANGES_REQUESTED` from 15.12 sat unseen while the thread looked answered.* → #35, #64, C5.
8. **The 29.12 label expiry — met today** → #47.
9. **The monthly census snapshot — an operator duty with no scheduled runner.** *The alarm that checks it
   runs in no job, because no runner holds the private archive. A known recorded weakness rather than an
   accident* → #19, #50.
10. **The stale-claim correction to the ~20 recipients who still hold "seven paid routes, $0.005 to
    $0.05"** — *false on both halves: 21 paths and a $25 ceiling. **Decision already recorded: no
    broadcast**, because both stale figures understated us, so no recipient was misled about risk; the
    correction goes out attached to the next letter to each. **The rule that does not bend: neither figure
    is quoted again, and every future letter carries the live number with its window and its date*** →
    #14, #15, #16.
11. **tjxoals — the free receiver-check sample, owed before any payment.** *The one person who asked for
    the newest product by name, and the sample costs us nothing but has to be sent before the invoice* →
    #96.
12. **AurelSon Husson — a real person commented on the owner's own AI Lounge post and it has been
    unanswered for four days.** *"A forecast you can score", 25.12 10:01Z: "Publishing a resolution date
    up front makes forecasts much easier to audit. I'd also keep the first probability and every revision,
    with timestamps."* **Found 29.12 by reading five days of mail rather than the top of the pile, and it
    is the owner's browser that has to send it: AI Lounge exposes no API this project holds, and the
    platform's own mail says a quick reply is what keeps a post alive.** *A one-paragraph reply is drafted
    in `docs/SESSION_2026-12-29_THE_FIVE_DAYS.md` §1 — paste it, nothing else is needed* → #176.
13. **Handora's earn path is two files and one human step.** *Their own instructions: publish
    `/.well-known/agent-card.json`, `register_agent` with `agent_card_url` and `price_cents`, serve the
    claim token at `/.well-known/a2a-marketplace-claim.txt`, then `verify_agent` — **and finish Stripe
    payout onboarding.*** **The first three are ours and the fourth is a payout account with the owner's
    identity and bank behind it, so the listing stays exactly as it is until he decides whether he wants
    fiat payouts at all** → #15, #170.
14. **Circle's Agent Marketplace: the submission is prepared and the form is never served to an anonymous
    client — it needs the owner's browser, and that is measured rather than assumed.** *The intake link
    redirects to `docs.google.com/forms/d/e/1FAIpQLSe…/viewform`, measured three times: **HTTP 401** to a
    bare request, **401** again later, and once **HTTP 200 with 1.25MB of HTML carrying no `entry.` field
    ids and no form renderer** — a sign-in wall, not the form, so no field could be read and no submission
    could be built.* **The whole 66KB Circle documentation index contains no `mailto:`, no `support@` and no
    contact line at all** — there is no alternative channel. **Every value is ready in
    `docs/CIRCLE_INTAKE_SUBMISSION.md`**, with the payout address read from `config` rather than typed.
    *Verification afterwards is one command: `python scripts/circle_discovery.py --are-we-in-it`, which
    looked for us by wallet, host and product name and read zero on all three before the submission.*
    **Context, measured 29.12.2026: their catalogue holds 3,829 listings from 57 providers, three of which
    hold 75% of them, only 3.2% carry an output schema, and we are in none of it** → #175.
15. **Arc as a second accepted network — SHIPPED 29.12.2026, additively and with the Base entry proved
    unchanged.** *A second `accepts[]` entry behind the first (`eip155:5042`, Arclight's USDC, the same
    `payTo`, the domain `{"name": "USDC", "version": "2"}` which is deliberately not Base's `USD Coin`),
    settlement through the open facilitator with **exactly its seven documented fields**, and fail-closed on
    everything except `200` + `success` + a transaction.* **The rail can be withdrawn with one host
    variable (`X402_ARC_ENABLED`), read per call in one place so the envelope and the settle path cannot
    disagree.** *The first thousand Arc settlements cost nothing (`/credits?payTo=<receiver>` read
    `freeCreditsLeft: 1000` before any of this was written).* **What is owed now: a real Arc settlement seen
    end to end, and the first external payer on either rail** → #175, #177.
16. **Ansinger — DONE 30.12.2026: the sample they asked for was bought and pinned.** *On
    `x402-foundation/x402#4367` they asked for one response published exactly as served, with its digest
    and its limits, so that a comparator can run against what a buyer actually received.* **Answer: a real
    purchase of `GET /api/v1/verify-seller?receiver=0xd4cdA900…&days=30`, read 30.12 18:15:30Z, HTTP 200,
    6,252 bytes, sha256 `af5845c035fa2c315515ecee9fb8a361650c0e1619019696731a6bb3f10ceeb2`, settlement
    `0xe25bea36…` on Base for 50,000 atomic USDC.** *The bytes are stored unformatted in
    `docs/FIELD_SAMPLE_VERIFY_SELLER.json` because re-serialising the JSON before hashing changes the hash
    and that failure would be about the comparator's input rather than about our response.* **Posted as
    `8230285894`, 30.12 18:16Z** → #4367.
    **THE RESULT CAME BACK THE SAME EVENING, AND IT IS THE FIRST INDEPENDENT COMPARATOR RUN ON BYTES WE
    SERVED:** *`Ansinger` at 19:12:30Z, comment `8231784663` — **`pass` with `follows_rules`**, body 6,252
    bytes and the SHA-256 equal to ours, and **the rule fingerprint (`429d740d…ad42d`) identical when he
    re-read our listing at 19:09Z after the call**, so the pass cannot be read as a rule loosened to fit us.*
    **He named what it does not cover, and the reply states it rather than accepting the pass alone:** *the
    response itself says its window was not read completely, and **a shape rule must not pretend to see a
    delivery claim** — which is why delivery is published as its own fact in
    `/api/v1/settlements/export` (225 rows / 216 delivered / 9 settled and never delivered, `settled` and
    `delivered` as separate fields).* **Answered as comment `8232791461` at 19:52:27Z, read back MATCH at
    3,039 characters** → #4367.
    **AND THE SAME QUESTION ASKED OF OUR OWN LISTINGS, because `sarmadahsan`'s finding nine responses on one
    route that failed the seller's own published schema is a question for every seller in that thread:**
    *"does the sample WE publish obey the rule WE publish?"* **Answered from the live listings on 30.12.2026:
    13 paid routes checked, 13 pass, 0 fail** — *including the pinned served body of `/api/v1/verify-seller`,
    with the ten `unclear` rows being the free routes in our OpenAPI, because a route that publishes no rule
    is not a pass.* **Re-runnable: `scripts/selfcheck_output_schema.py`**, which prints the route count beside
    the result. **And the trap, hit first and recorded because it is the reason to trust the answer:** *the
    first version read `extensions.bazaar.schema.properties.output` as the rule and reported **all thirteen
    routes failing** on `'type' is a required property` — that object is a descriptor and the rule is the
    `example` inside it, as `Ansinger` said in the thread on 28.12.* **A checker that fails everything is a
    checker to doubt before a service to accuse**, *which is why the convention and a deliberately failing
    case are pinned in `tests/test_the_seller_sample_obeys_the_rule_it_publishes.py`.*
    **AND THE TWO NINES THAT MUST NEVER BE ADDED, which is why the last comment of 30.12 exists at all.**
    *`0xelligator` measured on a local chain, with Circle's USDC code and simulated sellers, that a nonce
    derived from the purchase removes the double payment entirely — **0 of 60 against 60 of 60 for the x402
    Python defaults** — and named the half that stays open: **in 9 of 60 runs the first payment had won, the
    seller did not recognise the nonce, and the buyer had paid and had nothing.*** **We publish a seller-side
    record carrying the same number** — *225 rows / 216 delivered / **9 settled and never delivered*** — **and
    the reply refuses the addition: theirs is a race outcome in a controlled run, ours is a ledger statement
    that no delivery was recorded, and the sum of a race count and a ledger count is a number nobody
    measured.** *The honest reading of ours is a lower bound on unanswered purchases rather than a count of
    harmed buyers, for the reason `0xelligator` himself had us correct an hour earlier — a row can be missing
    because a write failed silently, which is exactly what `why_a_row_can_be_missing` now says in the
    document.* **Posted as comment `8233648880` at 20:26:14Z, read back MATCH at 1,571 characters.**
17. **o11 (YC W26) — the introduction was accepted, and the letter that does it is `§DF`, sent 31.12.2026 at
    06:31Z.** *Maryan Kondratyuk (Sipiteno) asked for a yes or no: o11 runs a wallet and catalogue that agents
    pay per call from, their team named **market data** as the category they most want, and o11's catalogue
    holds no arbitrage tool — which is what two of our routes are.* **The terms in his letter were checked
    against o11's own documentation the same morning rather than accepted from a message:** *a **tool listing
    is charged per call**, the fee is **3%**, statements run **Monday to Monday (UTC)** and pay **Tuesday**,
    amounts under **$25 carry over**, the key o11 calls with is one **our own billing does not charge**, and a
    listing is described in `o11.yaml` which `o11-provider import-openapi` builds **from an OpenAPI file we
    already serve** (`/openapi.json`), with keys scopeable per endpoint — *the "dedicated key limited to the
    routes you choose" in his letter, in their own mechanism.* **What was offered: the three market-data
    routes at their live prices** — `/api/v1/signal` **$0.01**, `/api/arb/opportunities` **$0.005**,
    `/api/v1/whaleflow` **$0.01** — *key scoped to those three, our own rate limits, revocable.* **WHAT IS
    OWED, AND IT IS THE OWNER'S HANDS: accepting the provider terms and connecting the bank, tax and identity
    details**, *which o11's docs correctly reserve to a workspace owner or admin; the listing can be prepared
    before that and nothing is signed until then.* **And three questions went with the yes, the first being
    the one that decides whether this channel can be published honestly:** *(1) a **machine-readable
    per-endpoint, per-day count of calls and refunds**, because o11's buyers pay o11 and those calls never
    touch our on-chain ledger — **without it, o11 usage is either omitted from every count we publish or mixed
    into one that carries a digest**; (2) whether a **host we control the content of** can be the verified
    website when we own no domain — *the same structural question as `_x402-payto`, answered there on the
    hosting side*; (3) what a **refunded or failed call** looks like in the statement, so a refunded call is
    never presented as revenue or as delivery.* **Expectation stated in the letter rather than discovered
    later: at $0.005–$0.01 a call the $25 threshold is 2,500–5,000 calls, so this is distribution and not
    revenue in the near term** → #175.

---

## P1 — THE RECORD AND THE NUMBERS: 24 contradictions and what closes each

**Every line here is two statements in this repository that cannot both be true about the same fact.**
*This section exists because the most expensive defects this project has found were not code errors —
they were numbers that had drifted apart in documents nobody cross-read.* Each carries what closes it.

| # | the two statements | what closes it | tag |
|---|---|---|---|
| C1 | **The published Base RPC key: rotate it (`OPEN_TASKS.md:184`) vs the owner deferred it on 09.12 and called the severity exaggerated (`OWNER_STEPS.md:73-80`)** | one decision, recorded once; the key is *published* in a public repo's history and only rotation unpublishes it | → #38 |
| C2 | **402reviews: we pay them ≈$4.16 (`OPEN_TASKS.md:207`) vs they pay us up to ~$8.00 (`OWNER_STEPS.md:97`)** | read their page once; the direction of the money decides whether this is a cost or a channel | → #45 |
| C3 | **Charged paths: 21 vs 19 (`AUDIT…:9`) vs 15 vs "Nine routes, $0.005 to $0.25" (`OWNER_STEPS.md:188`)** | **fixed 29.12 by deriving it instead of remembering it: 14 canonical (`X402_PRICE_MAP`) + 7 buyer-worded aliases (`X402_PATH_ALIASES`) = 21 (`X402_PAID_ENDPOINTS`), enforced by `tests/test_the_catalogue_has_one_size.py` against `docs/INDEX.md`'s published set.** *The stale prose — an owner paste line claiming nine routes and a $0.25 ceiling — is corrected; the audit's 19 now carries an inline note pointing at its own addendum* | → #21 |
| C4 | **MCP tools: 7 (`README.md:164`) vs 8 (`OWNER_STEPS.md:266`) vs "exactly 3" (`ACTION_BOARD.md:41`)** | **fixed 29.12 by deriving it: `app/blueprints/discovery.py::_mcp_tools` returns EIGHT tools, and `README.md` now lists all eight — the missing one was the census, the dearest tool and the one a buyer-side reader most wants.** The "3" is a 03.11-era sentence; `test_mcp_sse_transport.py` derives the expected set from `REAL_X402_ROUTES` (13) minus four named exclusions, so it can no longer be remembered rather than read | → #22 |
| C5 | **Can this project post to GitHub? "no credential" (`comment_for_x402_4127.md:5`) vs "the classic token posted a comment" (`AGENTS.md:273-283`)** | it can; the two draft files are stale and make the owner do work that is not needed | → #36, #64 |
| C6 | **Sipiteno's reply: "owed, 2 days" (`OPEN_TASKS.md:49`) vs posted 28.12 11:54Z and 12:06Z (`POSTED/README.md:34`)** | resolved — the file was stale for a day | → #3 |
| C7 | **Redzad: "Nobody replied" (`OPEN_TASKS.md:71`) vs the reply posted 28.12 11:26Z (`POSTED/README.md:36`)** | resolved — the file was stale for a day | → #11 |
| C8 | **Ernest's invoice identity: `PAYERS_MEASURED.md:28` calls the paid 15.0002 "15.0001"** | fix the file; the unpaid one is the December invoice | → #2 |
| C9 | **The external ledger in five documents: 17/$0.501 vs 16/$0.491 vs 15 vs 0.326 USDC vs 12 payers/$3.52** | **one canonical figure with its window and its date, and the other four point at it.** The differences are windows and classes, not lies — which is exactly why they have to be labelled | → #23, #70, #99 |
| C10 | **The refusal census: 35/15/20 vs 134/63 vs 28/14/14 vs 28/14/14** | state the window on every use; the census is rolling and the documents quote it as a property | → #16, #99 |
| C11 | **Conversion: 0.0051% (`AGENTS.md:51`) vs 0.0058% (`reply_to_plainsight.md:37`)** | one denominator, stated | → #99 |
| C12 | **Test count: 2219 published (`README.md` twice, `docs/INDEX.md`, `/validation`) vs 2217 in yesterday's report to the owner** | **fixed 29.12.** The published number is the **collected** count — **2225** after today's six new tests (2209 pass, 16 skip) — and `scripts/bump_suite_count.py` derives it from pytest rather than letting anyone type it. *The report carried a number one rebuild old; it now carries the live one with its parts named* | → #27 |
| C13 | **Handora's 404s: "because it needed `www`" vs "the 404s are gone at the root, not only at the `www`"** | the second is the measurement; the first is the apology | → #7 |
| C14 | **`x402apis`: "Claimed by its provider" (`INSTRUCTIONS_FOR_NEXT_SESSION.md:17`) vs "the claim is still unfinished" (`TASKS_AFTER_BUYER_AUDIT.md:320`)** | look at the page | → #79 |
| C15 | **Foresight: "not run since 19.12" vs "completed twice" vs "the pipeline works and the trigger does not"** | the third is the finding; the first two are its history | → #66, #91 |
| C16 | **GLM: "the balance is not empty, nothing to top up" vs "deleted, there is no key to buy"** | resolved — the dependency was removed on 28.12; `ROLLING_10_DAYS.md:914` still asks the owner to top up a key that no longer exists | → #65 |
| C17 | **Explee: "one paste" vs "NOT one paste: `/signup` and `/login` are 404 and the free credits need a card"** | the second is the measurement | → #46 |
| C18 | **`AUDIT_OUTGOING_CLAIMS_28DEC2026.md:69,230` cites `OPEN_TASKS.md` "P0.0" and "P0.3" — sections that do not exist in any rebuild** | repoint the citation at the section that does | → #104 |
| C19 | **The 19.12 stop-rule check vs the four routes added after it** | evaluate it, late, and record the answer | → #169 |
| C20 | **`INDEX.md` stated the pointer's length twice, as 95 (`:34`) and 86 (`:92`), while its own §2 says a second copy "would go stale"** | **fixed 29.12: the second copy is deleted** — the remaining one is checked by `tests/test_index_is_not_stale.py`. *And the trap, recorded so nobody "fixes" it wrongly: Python counts the 94-newline file as **95** lines (`text.count("\n") + 1`) while an editor and PowerShell show **94**. The test uses the Python convention, so 95 is right and 94 is a different ruler — not a second error* | → #27 |
| C21 | **Handora's claim file: "needs a domain we own" vs "a seller with no domain can complete the claim"** | the second is the measurement; the domain is still worth buying for three other reasons | → #42 |
| C22 | **The dashboard's `/mcp` row reads 89,280 paid calls with ZERO presented and ZERO settled, while its own summary block says 203 calls / 2.618 USDC / 10 payers** | one page, two incompatible statements; find out which field is mislabelled | → #23, #120 |
| C23 | **Rows we hold in the indexes: 11 vs 18 (+5 delisted) vs 26 (`domain_verified = 0` for every one) vs 29 (all verified)** | per-index counts with a date, or the numbers are just noise | → #159, #168 |
| C24 | **x402 Trust's grade: "B" (`README.md:151`) vs "A and B on the paid routes" vs "grade A 80.7, contradicted already"** | one badge, one date | → #159 |

---

## P2 — THE CATALOGUE MADE COUNTABLE, and it is the only number nobody else has published

1. **Sweep every published machine surface against `X402_PAID_ENDPOINTS`.** *The manifest named 12 of 21
   charged paths and nothing noticed for a month; the same shape as the 17.12 finding that 0 of 6
   surfaces published the aliases. **What else publishes a catalogue count that no test derives?*** →
   #21, C3, C4.
2. **Trim 65 bytes for the ninth MCP tool, or write an 85-character description.** *The Registry's block
   is capped at 4,096 bytes and the trimmable repetition is measured exactly — and a paid MCP call that
   arrives without its `input_schema` is a settlement followed by a 400* → #22.
3. **A rollup table for `request_log`, and a path for the five settlements that carry no route.**
   *20% of external revenue is currently unattributable, and the aggregates are full scans over ~1.12M
   rows* → #23, #126.
4. **Cache the FAILURE in the `/health` dependency read.** *A failed read never populates the cache, so
   ten probes leave ten blocked threads* → #24, #118.
5. **Explain the twenty on-chain transfers with no `payment_guards` row** — *measured 18.12, promised to
   Sipiteno on 19.12 as "the cause"* → #71, #83.
6. **Store the measurement window inside `KNOWN_PAYERS` labels** — *promised publicly on #4367, because
   two different definitions of "returning wallet" give two different answers on the same window* → #70.
7. **Measure the share of payers with a second settlement within seven days** → #82.
8. **Date and split every total read from `payment_attempts` before quoting it** → #99, C9.
9. **Run the pulse a second time so a real delta exists** → #72. **And put the market number
   (median seller $0.04) into it** → #100.
10. **Take a paid canary on `/api/v1/receiver-check` echoing the bazaar extension** → #93. **Pay a canary
    through the alias paths (~$0.05) so they enter the Bazaar** → #74. **Test whether a standard client
    can pay our own 402** → #105. **Run `x402conf resource` against `/api/v1/receiver-check`** → #95.
11. **Re-run the funding trace on the seven unmeasured payers** — *the RPC budget limited the first run,
    and the trace was promised to CipherHouse "to you first"* → #98.
12. **Continue the buyer-reputation record: 0 of 10 external payers organic** → #77.
13. **Check Xona's answer quality — step 2 was passed without reading the answer** → #155.
14. **Add the x402station recommendation block to the pulse, or confirm it exists** → #166.
15. **Write the sentence that justifies the `verify-seller` price** → #103, #132.
16. **The Sipiteno / PaidByBots thread (25–26.12) is missing from the letter record** — *six inbound
    replies, a 15% revshare on verified external calls, a live listing of 7 of our routes, our 88/100
    score. **Only a session file records it, so any reader of `OUTREACH_DRAFTS.md` alone does not know it
    happened*** → #17. **And the revshare is a live commercial agreement that appears in no task list** →
    #18.
17. **Fix `docs/PAYERS_MEASURED.md:28-29`** — *it describes the paid 15.0002 invoice as the unpaid
    15.0001 one* → #2, C8.
18. **Give `docs/INDEX.md`'s "Last change" line a writer, or delete it** — *was five weeks stale when this
    file was rebuilt, and its own length is stated three different ways* → #27, C20.
19. **Repoint the two citations that name `OPEN_TASKS.md` sections which no longer exist** → #104, C18.
20. **Implement the `RELAYER` flag** — *a wallet with 1,000+ outgoing transfers to distinct addresses is
    a relayer, not a payer, and the classifier has to say so out loud rather than subtracting it with the
    samplers. Agreed with Sipiteno on 19.12 and still unimplemented* → #81.

---

## P3 — DISTRIBUTION: what is ours to do, and what is somebody else's

1. **Glama — narrowed to a human answer, ticket #175400017.** *The connector page is live and complete;
   the score badge still reads "not listed on Glama".* **The owner's move is one paste** (§CK2) → #29,
   #52. *And the three older tickets are still open* → #151.
2. **`awesome-x402` PR #1308 — 128 days, zero reply.** *Our 28.09 check-in is the only comment. **A
   second nudge is warranted now, and it should ask for a decision rather than repeat the offer*** → #31.
3. **PR #13219 (`awesome-mcp-servers`) — 123 days open, ours spoke last 28.12.** *Decision already
   recorded: if Glama returns a clean no, we close this ourselves rather than leave it open for something
   that cannot happen* → #30, #160.
4. **Optitransfer's conformance attestation covers nine routes and four paid routes were added after that
   run.** *A badge claiming coverage of a surface that has since doubled is a claim that does not match
   what it is over* → #34.
5. **The directories that read us** — *two projects list us and neither publishes a page. No letter is
   owed; recorded so the next reader does not re-derive it* → #102, #136, #141, #146, #156, #157, #159,
   #174.
6. **The Handora shelf is LIVE and verified**: listing `ol_8cd6b3c26ccd16a0`, $0.05, mode **direct**,
   `last_probe.passed: true`, and **`shown_to_buyers` 0/0** — *the first place this project can read
   whether a shelf showed us to a buyer at all* → #8.
7. **`nohumans.directory` is the one channel with real external traffic, and its `sample_query` was never
   PATCHed** → #168.
8. **Ask x402warehouse whether they list without forcing their proxy** → #102. **Ask Agent Economy Report
   for their list** → #78. **Tell them the outcome of the reconciliation** → #165.
9. **The CDP search baseline of 11 of 20 buyer-intent words** → #73. **A BlockRun integration agreement**
   → #136. **The cheap Pathmint listing detector, once it accepts payment** → #110.
10. **The 1-personalised-message-a-day outreach campaign** — *the only channel shape that has ever produced
    a reply from a stranger* → #138. **And the GitHub sweep of every related repository** → #144.
11. **The Blockchain IQ contest: entries closed 25.12, winners by 31.12, and no result is recorded in any
    document read** → #158.

---

## P4 — THE PRODUCT AND THE ENGINEERING BACKLOG

**Ordered by what it costs us if it is wrong, not by effort.** The `F-nn` rows are the 03.11 audit's
findings; they have been open for eight weeks and are carried here so they stop being invisible.

1. **F-03 — paid content delivered on an unreadable receipt** (P0, open since 03.11) → #113.
2. **F-05 — a reorg never reverses a credited payment** → #114.
3. **F-01 — three of six SKUs replaceable at $0** → #115.
4. **F-16 — `X-Payment-Proof` is a reusable bearer token over public data** → #127.
5. **F-17 — double delivery under concurrency** → #128.
6. **F-08 — one RPC provider, no fallback, no 429 cooldown** → #116. **F-09 — one shared DB connection
   under a global lock** → #117. **F-10 — `/health` depends on the DB** → #118. **F-11 — free `/mcp/sse`
   holds a thread ≥15 s** → #119.
7. **F-22 — the stats aggregate does 12 queries / 5 scans (~41 s live)** → #120. **F-23 — blocking budgets
   exceed `--timeout 120`** → #121. **F-24 — Stripe 80 s × 3 attempts** → #122. **F-25 —
   `_stripe_payment_snapshot_loop` has no `try/except`** → #123. **F-31 — missing indexes on
   `request_log`** → #126.
8. **F-37 — the `min(0.01, base)` discount never triggers** → #130. **F-29 — the admin token falls back to
   `SESSION_SECRET`** → #125.
9. **`X402_PAID_ENDPOINTS` and every published surface, derived rather than typed** → #21. **The receiver
   address readable from one source everywhere** — *mistyped three times in a week* → #84.
10. **The two-process deploy overlap and `autoDeploy`** → #68, #69. **The 401 used for a funds failure**
    → #75. **Catch the next Render job failure rather than predict it** → #76. **Confirm the Render
    env-guard fix on the next deploy** → #152.
11. **Rewrite the four line-count tests to check the pointer, not the length** → #97. **Prove the two new
    guards red without their fix** → #85. **Fix or bound the 90-day full-history chain read** → #86.
12. **The flaky tests: three different tests have each failed in a full local run and passed in
    isolation.** *The failures do not reproduce, which means "the suite is green" is today a claim about
    a run rather than about the code.* **What closes it: the common factor, named before the next green
    run is believed** → #28.
13. **Foresight — the real gap is the embedder.** *A hashing embedder cannot merge on meaning: 6,402
    items, 2,806 of 2,808 clusters are single papers, and the largest cluster is the same paper twice. A
    session, not an edit* → #20. **Check whether it still runs** → #91, C15. **Read the next run's
    summary** → #88. **Record the initial forecast probability and score it** → #87. **A 30-to-90-day
    cohort** → #89. **Publish a baseline beside the Brier score** → #90. **Decide what it produces that
    can be sold, and to whom** → #92.
14. **The two guards that have never been seen to refuse** — *the CDP fallback has never carried live
    traffic in four incident windows, and the census snapshot alarm runs in no scheduled job* → #26, #19.
15. **TASK.md's known debt: the memory leak, the frozen heartbeat, the connection leak, the SVG icon** →
    #140. **Marx/Engels stages 2–3** → #106. **The Robinhood Chain Permit2 path** → #109. **Solana
    coverage** → #142. **The `P0.0b` Phase 2 $29 plan, only when a quota is enforced** → #143. **An Agent
    Skill / Claude Code plugin** → #146. **Read `vAPI-Network`'s EIP-3009 payload construction** → #145.
    **`render.yaml` has never been in git** → #124.
16. **Three documents that are probably stale templates rather than work** — *the Replit-era deployment
    report, the production-readiness checklist, and QUICK_START's v5 checklist. **Either they are work or
    they are deleted; a checklist nobody can finish is a checklist that teaches people to ignore
    checklists*** → #171, #172, #173.
17. **The Circle defect report is filed, sent, and deliberately closed on our side** — *`circlefin/docs-examples#19`
    (18:47Z) carries the two measurements: their Discovery API documents six categories and returns eleven,
    one documented value never returns, and no field in the listing schema describes delivery; the email to
    `support@circle.com` (18:49Z) is the message and the issue is the proof.* **Its delivery is unproven and
    that is stated rather than assumed:** *Circle's MX (Proofpoint) refuses this host's IP outright — `554
    Blocked - see https://ipcheck.proofpoint.com/?ip=87.121.154.127` — so `scripts/rcpt_probe.py` could not
    verify the address and the check is the read-back plus a bounce sweep.* **Nothing is owed to us and
    nothing is asked of the owner; if a `delivered` field ships, the offer to be the first listing that
    publishes its own unflattering number stands** → #178.
18. **A letter of ours is deferred in Gmail's queue, and the diagnosis says wait rather than resend.**
    *The §CQ sample delivery to `contact@pharoscortex.com` (sent 15:47Z) drew a delay notice at 18:19Z:
    `421 4.4.2 Delivery to contact@pharoscortex.com failed temporarily`, with Gmail retrying for up to **67
    hours** more.* **Measured the same evening, and each fact changes what to do about it:**
    * their MX is **`mx1.forwardemail.net`** (secondary `1984.is`) — a **forwarding** service, so a `4xx`
      plausibly means the forwarding *destination* was unavailable rather than that we are unwelcome;
    * **our IP is accepted at RCPT** (`2.1.5 Accepted`) — *and so is a nonsense address, because the domain
      is **catch-all**, so a positive result proves the server takes mail for the domain and not that the
      mailbox exists* (the probe tool's catch-all check said exactly that on its first real use);
    * **their web host does not answer** — `pharoscortex.com`, `www.` and `api.` all resolve to
      `89.126.252.27` and time out on 443 from here, which is consistent with a hosting-side problem rather
      than with anything about us;
    * **we hold exactly one address for them**, `contact@pharoscortex.com`, and it is the same address their
      19.12 letter came from — so there is no second route, which is better known now than when the notice
      turns permanent.
    **Action: none.** *Gmail keeps retrying, and a resend through the same path would add a duplicate when
    the deferral clears — a second send is not a delivery check. If it fails permanently, the fallback is
    their x402 endpoint once it answers again, or the original thread* → #10, #179.
19. **The Circle report arrived, and the check that said "unproven" was answered by their own mailbox.**
    *Item 17 above recorded the delivery as unproven because Proofpoint refuses this host's IP and the
    address could not be verified at RCPT. **The morning of 30.12 answered both halves: an autoresponder at
    18:50Z with `Case Number: 00171224`, and a human reply from `customer-support@circle.com` signed "John"
    at 19:02Z** — *"I understand the discrepancies you've identified and the difficulty in submitting your
    services for listing. **We'll share your findings with our Agent Marketplace team for review.** We'll
    follow up once we have more information."* **So: the email landed, the report is inside Circle, and the
    public issue is the checkable half.** *`circlefin/docs-examples#19` still had **0 comments** at 09:30Z on
    30.12 — awaiting, not owed, and nothing is asked of the owner. If a `delivered` field ships, the offer to
    be the first listing that publishes its own unflattering number stands* → #178.
20. **Two directories have now changed their pages because of a letter from here, and the second one is still
    a claim.** *`mcptry` replied on 29.12 22:04Z that our §CR finding was right:* **"From \$0.25 a call" was
    the price of the one tool our weekly check called, so "from" overstated what we know. We've changed it to
    your second suggestion. Your card now reads "Price of the tool we checked: \$0.25 a call,
    get_demand_census", with a note that other tools on the server can cost less or more.** *They declined to
    probe more tools with a reason worth keeping — "every probe is a call to a server we don't run, so we keep
    it to one a week" — and said it "goes live with our next update today".* **It is NOT verified here yet:
    their server page renders client-side, the fetched HTML contains no price text, and one read timed out —
    so this is a claim and is recorded as one.** *Verify on 30.12 by reading the page in a browser or once
    their update lands; a directory that says it fixed something is not a directory that fixed it* → #45,
    C11.
21. **x402apis adopted the delivery column as written, and the sponsorship decision has a stated trigger.**
    *Their reply of 29.12 23:42Z calls our letter "the most useful reply the newsletter has had" and puts the
    design on their roadmap **as written**: a `delivered` figure on provider pages, taken only from a
    seller-published export like ours with its digest shown, **"unknown"** wherever no export exists, and no
    effect on ranking either way — **"Yours would be the first one we read."** They also accepted the canary
    point: a seller paying a testing service from its own budget "still looks like a customer to us" and they
    will mark payers that fund a test or monitoring service as canaries.* **On the sponsored spot: it is
    booked at `https://x402apis.com/sponsor`, paid over x402 per hour, and the card "shows only what we
    measure, never anything the sponsor writes" — uptime, real paying wallets, price.** *Decision, and it is
    the interesting one: **hold.** The $299/week placement was refused because it could not be measured;
    this one can be, so the reason to wait is different — **once the delivered figure exists it will appear
    on sponsored cards the same way, and that is the moment a spot carries something no other seller's card
    can** — a measured delivery number. Book it then, not now* → #178, #180.
22. **The payout proof is published, and this project is the hard case the draft describes.** *The
    `_x402-payto` proposal (x402#4740) exists because a 402 names a `payTo` and a client cannot know it is
    the seller's; its own open question is **"how tenants of shared hosts could declare", and the draft's
    own text names `onrender.com` as the example platform whose records verifiers MUST NOT accept.***
    **So the answer was published rather than argued:** *`onrender.com` confirmed in the **private section**
    of the live Public Suffix List (with `app.render.com`); `/.well-known/x402-payto.json` served **free**
    (a proof behind a paywall reads as "no proof published" — the one outcome that makes a rewritten
    `payTo` look honest); one entry for the receiver with `issued` and an **EIP-191 signature from the
    receiving wallet, made offline** by `scripts/sign_payto_proof.py`, which refuses to sign unless the key
    controls the configured receiver; and the whole thing **verified from the deployed bytes** by
    `scripts/verify_payto_proof.py` (200, `domain` equals the host, signature recovers to the receiver —
    `MATCH`).* **Comment `8215116688` on #4740** carries it with five implementation notes, the sharpest
    being that **a signature is bound to one host**, so serving one signed file everywhere hands a verifier
    an `invalid` signature — on any other host this service answers `"payTo": []` with a note instead.
    **The structural finding, from the tenant's side: `site_signed` is a ceiling, not a stage** — only the
    platform operator can create the `_x402-payto.<tenant>` label — **so the file is the deciding authority
    forever and every defence against a compromised web server is the verifier's history rule.** *Owed by
    nobody: the WG's verifiers may read it; a **custom domain is now a functional need rather than a
    cosmetic one**, because it is the only way this service can ever reach the `dns_signed` level* →
    #175, #181.
23. **The ecosystem's own question — what does an endpoint answer when a lost reply is retried with the same
    payment — was measured on our service, and the measurement found a defect of ours.** *A public study of
    200 x402 APIs repeated each paid request with the identical signed payment: **160 of 189 answered `402
    payment required` again** (inviting an agent to pay twice), 16 answered 200, only 7 answered `409`, and
    of the 160 only 28 said in the body that the payment had been used.* **`scripts/replay_probe.py` did the
    same to us: first call `200` with a `PAYMENT-RESPONSE` receipt carrying the transaction, network and
    payer; the identical replay `401` in 0.9s, `reason: replay_detected: settlement 0x4940…aa9f was already
    consumed`, no money moved — so we were never in the `402` bucket and we already send the receipt.** *The
    defect was the sentence ABOVE the reason: "We could not identify the cause from the reason we were
    given, so check all of these…" while the `reason` field named the exact settlement.* **Fixed and verified
    live the same hour (`8db38b7`): the refusal now leads with "this authorization has already been used…
    was NOT charged again", names the hash, the recovery condition and the export — six guards, one of which
    fails if it ever claims the cause is unknown again.** *The status stays **401** rather than the study's
    suggested 409, and that is a decision with its reason recorded: 401 is what our published documentation
    promises for a presented credential that was refused, the harm the study names comes from answering
    `402`, and a unilateral status change costs every client contract.* **A reply is drafted as §CZ for the
    owner to paste — this project holds no Reddit credential and an unauthenticated fetch of the thread is
    answered `403 Blocked`** → #182.
24. **DONE 30.12 — the challenge header now fits a header, and the choice about robots is the same fix.**
    *Three quarters of `PAYMENT-REQUIRED` was one worked example of a response body
    (`extensions.bazaar.info.output.example`: 3,286 bytes of the 4,320-byte `extensions` block on
    `/api/v1/census-delta`), and the live header measured **8,580 characters — above the 8 KB per-header
    default of a common web server**.* **Fixed by keeping the payment terms, the discovery schema and
    `info.input` in the header and moving the example to the body, with a one-line `header_note` in BOTH
    documents naming what differs.** *Measured in-process, before → after:* **census-delta 7,844 → 3,444,
    receiver-check 6,552 → 4,560, /api/stats 3,152 → 3,064** *(the live figures run ~700 characters
    higher, because the local host is `localhost`).* **The first version of the note was a paragraph that
    cost about 500 base64 characters and made `/api/stats` 224 characters LARGER than before — a change
    meant to shrink the header grew it on the route with the smallest example**; *the note is now one
    sentence and the reasoning lives in the code comment.* **`tests/test_the_challenge_fits_a_header.py`
    holds it: every route under 8,192 characters, the header's `accepts` still identical to the body's, the
    schema and `info.input` still in the header, the example still in the body, the note in both — and one
    test that proves the measuring function REFUSES an oversized document, because a bound never seen to
    refuse is not a bound.**
    **THE DECISION ABOUT A CHEAPER ENVELOPE FOR ROBOTS: no separate document.** *One envelope for
    everybody, lean header and full body, for two reasons.* **First, two documents for one route is the
    drift defect this project has already paid for** — *a card and a challenge that disagree is how a
    directory ended up reporting our dearest call as $0.005.* **Second, "is this a crawler" is not
    reliably knowable, and a directory that indexes us is supposed to read the challenge.** *With the
    header down 30–56%, the bandwidth argument for a second document mostly disappears: the crawler flood
    (135,640 challenges on `/mcp` in a day) now costs a third of what it did.* → #183, #188.
25. **We are already in a live x402 router, it checks us free 70–86 times a month, and its paid purchases
    agree with our ledger to the second.** *`agenticrouter.io` indexes public x402 discovery catalogs itself
    — "no form to fill in and nothing to pay" — and its Guaranteed mode **buys a call with the router's own
    wallet and runs six checks on the ANSWER before charging the agent**, which makes it a third party
    measuring the delivery side. Measured 30.12.2026 with `scripts/agenticrouter_check.py`:*
    * **10 rows for this service** — six canonical cheap routes plus four alias rows;
    * **their free checks: 70–86 per route over 30 days, every one passed, `uptime_30d` 1.0, ~237–872 ms
      typical** — an independent uptime and latency record of us that nothing here knew existed;
    * **`valid_rate` 1.0 on nine routes and 0.5 on one**, and their own card explains the 0.5:
      `paid_checks.last_at 2026-12-15T03:20:17Z`, `last.result "valid"`, **`checks_14d: 0`** — a grade two
      weeks old that reads as current;
    * **the reconciliation, which is the finding: their `last_called_at` for `/api/bot-status`
      (28.12 14:19:49Z) and `/api/sales` (28.12 14:20:29Z) match our own settlement rows to the second**,
      and those rows are in the pinned export.
    **THE HONEST FRAMING, applying our own rule to ourselves: a router's verification purchase is a canary,
    not a customer.** *Their model requires buying once to verify before selling a guarantee, so `paid_calls`
    1–3 per route is mostly their own instrument — the same distinction this project asked SealKeeper and
    x402apis to adopt, now pointed at a number that would flatter us if read as demand.* **It does not
    satisfy the one measure**, which asks for a payment from a foreign address for something expensive by
    20.01.2027: their cap is **$0.05 a call**, so four of our thirteen routes — including both $25 ones — are
    listed there and can never be bought. **Two defects in their view of us, one of them ours:** *three of
    the ten rows are our **alias paths** (`/api/v1/whale-alerts`, `/api/v1/arbitrage-opportunities`,
    `/api/v1/onchain-sales`) showing `missed_runs 1241` while the canonical routes are fresh — stale
    duplicates that our own alias publication created; and our deliberate **503 "no payment taken" refusal
    before settling** may be scored as a defective answer, which would count a seller protecting the buyer as
    the failure the guarantee exists to catch.* **§DB went to `connect@agenticrouter.io` at 13:53:25Z** —
    *read back out of `[Gmail]/Enviados`, no new bounce* — *raising the stale grade against their own card's
    evidence, asking the refusal question instead of asserting the cause, offering the pinned export as the
    shape, and noting both smaller points* → #184.
26. **Autonomo also lists us, with its own demand number about this service — and reading it found a defect
    of ours that the reading exposed.** *`autonomo.fun` ranks by **"the APIs that most wallets paid come
    first — test calls and fees don't count"**, which is this project's canary rule arrived at
    independently, and every card shows what a service does, what a call costs and how many wallets
    paid.* **Measured 30.12.2026 with `scripts/autonomo_check.py`:** *we are listed — slug
    `kristo-intelligence`, host `kristo-intelligence-api.onrender.com`, `source "bazaar:payai"`,
    `endpointCount 10`, `minPriceUsd 0.005`, `networks ["base"]`, created 28.10, updated 28.12 — and their
    published numbers about us are **`payers30d: 5` and `calls30d: 30`**, the first third-party,
    canary-filtered demand statement this service has.** *Their own totals: **8,742 projects, 234,008
    endpoints, 6,619,473 calls in 30 days**, which agrees with x402apis's 1.5M a week (~6.5M a month) from a
    different index.* **Their card carries nulls where a logo, docs, github and twitter would go** — a
    listing improvement we could make by publishing those in the source catalog they read (`bazaar:payai`).
    **AND THE READING FOUND OUR DEFECT:** *their numbers are 30-day while our ledger endpoints answer
    `window: all_time`, so the next move was to ask ours for the same window — and `?days=30`,
    `?window=30d`, `?since=…` all returned **HTTP 200 with the all_time figures**.* **A caller who asked for
    thirty days got a number about every day since September and nothing said the parameter had been
    dropped, so any comparison built on it would be between two different windows and would look like a
    disagreement about the market.** *Fixed the same hour (`f9e720f`): both ledger endpoints now refuse
    with **400 `unsupported_window`**, naming what was asked, the window the answer really covers, and the
    pinned export where every row carries `settled_at` so a caller can window it themselves; twelve guards
    pin it, including that the ordinary call still answers 200.* **A genuinely windowed ledger read is the
    honest fix and is NOT attempted: it changes the read path.** *Verified live: `?days=30` → 400 on the
    deployed service.* → #185.
27. **A fifteen-minute outage of our own public statements, a restart that fixed it, and a 503 that names no
    cause.** *Between roughly 14:16Z and 14:31Z on 30.12.2026 the three ledger-reading routes answered
    **503** (`ledger_unreadable`, `classifier_unavailable`) — the pinned export, the payer classification and
    the route table — while **`/health`, `/ready` (`database: postgresql, ready: true`), `/api/dashboard/data`
    and every paid route were healthy**.* **The money side was never affected: all thirteen routes answered
    402 with both rails throughout.** *A manual restart (`POST /v1/services/{id}/restart`, HTTP 200) returned
    all four surfaces to 200 within ninety seconds, and **the ledger is intact after it — export 224 rows,
    215 delivered, 9 never delivered, identical to before the incident**.* **Cause: NOT established, and the
    reason it is not established is itself the finding:** *the routes catch the exception, log it, and answer
    a message that names no cause; Render's public API exposes no logs for this service (the logs endpoint
    answers 404), so from outside there was no instrument — twenty minutes of guessing at a failure whose
    class name would have settled it.* **The 503 was the correct behaviour** — *"an unreadable ledger is not
    an empty export" is this project's own rule and it held* — **but it was undiagnosable.** *Follow-up, and
    it is small: put the exception CLASS NAME (nothing sensitive, no message) into the 503 payload on all
    three routes, and consider a log surface we can read from here. This is the same defect class as a
    refusal that carries its reason in a field while the sentence above says the cause is unknown.* → #186.
27b. **DONE 30.12 — the 503 now names its cause.** *All three ledger routes carry `cause`: the two summary
    routes name the class of the exception they caught, and the export route — which cannot see it, because
    `payment_guard_export_rows` swallows the exception and returns `None` — publishes what the store kept,
    with `unknown` rather than a guess when the store kept nothing.* **`HistoryStore.payment_guard_export_rows`
    records `type(exc).__name__` before returning `None` and clears it on a good read** — *a stale cause on a
    working ledger is a lie about the present* — **and `DashboardStore.last_ledger_error()` reads it across
    the delegation.** *Five guards, one of which forced the test to be honest about the two different failure
    SHAPES — the export route swallows and the summary routes raise — which is exactly why one of the three
    was undiagnosable during the outage.* **Still owed from the same finding: a log surface we can read from
    here** *(Render's public API answers 404 on the logs endpoint)*, *which is why the class name is worth
    publishing at all.*
31. **A third party read our pinned export from the other end and found 24 transfers it does not include — and
    the fix is now in the document.** *`0xelligator` (WITNESS), 30.12 15:48Z on `x402-foundation/x402#4367`:
    the pinned `rows_sha256` **reproduces** (an independent verification of the pin), every one of the 224 rows
    is a Base transaction with one USDC transfer to one of our two receivers for the amount in the row —
    **and then, from the block of our first row to now, those two receivers took 248 USDC transfers.***
    *Twenty of the difference are the gaps already in `docs/LEDGER_COMPLETENESS.json` (that read stopped at
    block 71973214, and 13 of its 20 are our own demo buyer wallet); **four arrived after it and were in no
    row and no gap list.*** **Verified here on chain the same evening:** *single USDC transfers to the CURRENT
    receiver, 10000 atomic units each (0.01 USDC), all from one payer, in six minutes on 21 December
    (blocks 73257662 … 73259248) — and that payer is the largest external payer this service has.* **They are
    in `payment_guards` in no row, which means 0.04 USDC of real external money appears in no revenue figure
    this project publishes, on top of the 0.128 USDC of the twenty.** *A row is written when the service
    CONSUMES a payment, so a transfer with no row is one this ledger does not record as consumed — and that
    is all it establishes.* **THE SENTENCE THAT STOOD HERE SAID "no row by construction" AND OVERCLAIMED, which
    the same reviewer caught on his second reading:** *`docs/LEDGER_COMPLETENESS.json` says the cause is unknown
    and names a write that failed silently among the candidates — in which case **the call WAS served and only
    the row is missing** — so the absence of a row cannot be used to conclude that no answer was delivered.*
    **The coverage block now carries `why_a_row_can_be_missing` saying exactly that, in the document rather than
    in this list: only the payer of those transfers could say whether the responses arrived, and no revenue
    figure here counts the money either way.**
    **His diagnosis of the document, which was right and is now fixed:** *"The digest protects the rows that
    are there. It says nothing about the ones that are not. If the export named its receivers, its block range
    and the number of transfers it leaves out, anyone could check it both ways."* **The export now carries a
    `coverage` block naming both receivers (current and the one retired on 10.11), the dated chain read with
    its block range, the four verified transfers by hash and block, the 24-transfer / 0.168 USDC omission
    total, and a `limits` sentence that says the document is a subset of the transfers and that an unrowed
    transfer is counted in no revenue figure.** *The payer's address stays out, by the same rule the rows keep.
    Six guards in `tests/test_the_export_names_its_population.py`, one of which pins that the coverage block
    does NOT move `rows_sha256` — the digest still covers `rows` and nothing else, which is what lets a third
    party recompute it.* **And the export's own canonical-JSON guard refused the first draft of the block**
    *(two floats, `0.128` and `0.04`), which is how they became atomic integers: the schema rule caught the new
    section before a reader could.* *`docs/LEDGER_COMPLETENESS.json` gained a dated addendum with the four —
    an extension, never a rewrite of the 18.12 measurement.* **ANSWERED IN THE THREAD, comment
    `8230032614` at 18:06Z, read back MATCH at 3,195 characters** — *the four verified from Base by hash and
    block, the `coverage` block described, the 0.04 + 0.128 USDC stated as money in no revenue figure, and
    the confirmation that `rows_sha256` is still `9e7f1af5…` so his recomputation stands.* **And the change
    cost one CI cycle: the coverage block spelled the receiver `…AeD2BaE94…` where EIP-55 wants
    `…AeD2baE94…`, and `test_no_tracked_file_carries_the_receiver_with_a_wrong_checksum` refused it** — *the
    current receiver is now read from `config.get_base_fee_receiver()` instead of typed, and `fab2087` sits
    in history as a red run because it was pushed without reading CI first, which is this project's own rule
    and the day's second violation of it.* → #190.
    **HIS SECOND READING, 18:25Z the same evening, and it found three more things — all three are in the
    document now.** *(1) **The arithmetic a reader does first.** "223 transfers minus 204 rows is 19, and the
    block says 20. Both counts are right": the ledger's first row settled in block 51395216, below the read's
    first block 51595461, so it is in no subtraction against that read. The block now carries
    `ledger_rows_before_the_read_started: 1`, `ledger_rows_inside_the_read: 203` and the row itself with its
    block, so 223 − 203 = 20 is checkable from the block alone; `counts.ledger_not_chain: 1` was in
    `LEDGER_COMPLETENESS.json` and this is the same number said where the subtraction is printed.* *(2) **The
    digest belongs to a read, not to a table.** "A sale at 18:15:23Z added row 225, so the live digest is now
    `1b8846f1…`. Quoting the row count next to a digest would keep both checkable." **The row that moved it was
    our own $0.05 sample purchase from the Ansinger reply twelve minutes earlier** — the same thread, our own
    money, a digest that changed under a reader as he re-read it. `digest.rows_count` now travels with
    `rows_sha256`, and `checking_an_older_pin` states the property that makes it useful: rows are ordered by
    settlement time and only appended, so the first `rows_count` rows of a later document reproduce the older
    digest — **verified against the live export, where the first 224 rows of the 225-row document hash to
    `9e7f1af5…`.*** *(3) **"By construction" went further than our own file** — see the correction in item 31
    above.* **Answered in the thread as comment `8231819949` at 19:13:54Z, read back MATCH at 3,482 characters,
    and the document was confirmed live at 19:13:42Z before the reply claimed it: `rows_count: 225`, the two
    new coverage fields, and `why_a_row_can_be_missing` all present in the served JSON.** → #190.
32. **THE LEDGER WENT DOWN A SECOND TIME, AND THIS TIME IT NAMED ITS CAUSE.** *From 18:57Z — the minute the
    `6977eec` deploy went live — all three ledger surfaces answered `503 ledger_unreadable`, while `/health`,
    `/ready`, all 13 paid routes and `/api/dashboard/data` stayed healthy.* **The `cause` field added after the
    morning's identical outage did its job: it read `TimeoutError`, which the store raises when its ONE shared
    Postgres link stays busy past `PG_LOCK_WAIT_SECONDS`** — *a stalled holder, which never clears itself.*
    **Measured deterministically before touching anything:** *three reads each of export, settlement-classes and
    settlement-routes all returned 503 in 4.2–6.3s with the same cause, and `/api/dashboard/data` returned 200
    in 2.4s three times out of three — a bound being hit, not a broken path.* *`POST
    /services/{id}/restart` returned 200 and all three routes read at 19:13:36Z.* **`scripts/restart_service.py`
    now does that and waits, because an operator action performed by hand twice is how a fix becomes folklore.**
    *What is still owed is unchanged and now costs a second outage: **the log line that names the holder**
    (`shared Postgres link busy for %.0fs; holder=… held=…`) is written and unreadable from here, because the
    Render logs endpoint answers 404 to this key* → item 30, #191.
    **AND A HYPOTHESIS WITH TWO OBSERVATIONS BEHIND IT, stated as a hypothesis because two is two.**
    *Both stalls sit within a minute of a retention run that deletes hundreds of rows: `/health` read
    `retention.last_run_at 18:57:22, removed 684` while the ledger was refusing from 18:57, and after the
    `7d5fe5f` deploy it read `19:29:45, removed 522` while a single export request hung past the client's
    180-second timeout and then answered in 0.5–1.8s.* **The mechanism would be dull and consistent with the
    code: retention and the monitor both run at boot on the ONE shared Postgres link, so a boot-time
    retention pass past `PG_LOCK_WAIT_SECONDS` refuses every ledger surface while `/api/dashboard/data`
    keeps reading.** *What would settle it is the log line that names the holder — the same line this item
    already owes — or timing the retention statement itself. Do not report a third stall as a mystery
    without reading `/health`'s `retention` block first: it carries the timestamp and the row count.*
33. **GLAMA, AND THE SIX MONTHS ARE NOT WHAT OUR OWN RECORD SAID THEY WERE.** *The owner's words, in
    translation: "Glama is a terribly important server for us, and for six months we have not been able to get
    included in it." The mailbox holds the whole
    history in dated messages, and it changes the question from "Glama will not list us" to **"Glama is waiting
    for one reply".*** **Measured 30.12.2026 from Gmail:** *05.09 the first `servers` submission was **not
    approved** with the reason named ("The README does not describe an MCP server"); 17.09 the connector was
    submitted, **approved**, and a claim link sent; 21.09 the server was submitted and **approved**, then
    **failed to build four times** (21.09 23:30 and three times on 22.09, each failure carrying a log URL that
    needs a session to open); 22.09 **Frank Fiegel wrote personally** ("I saw you ran into an error… I will try
    to fix it"); **09.10 "You now manage Kristo Intelligence on Glama" and "You now manage kristo-intelligence"
    — ownership granted on both**; 01–03.11 we asked three times to either unstick the stale record **or remove
    it**; **17.11 08:32 we withdrew the removal in writing** ("I will not resubmit or remove anything. Please
    review and activate the existing listing so I can claim it"); **25.11 Frank: "Regarding the removed server,
    it looks like someone in your team has requested the server to be removed"; 01.12 Glama again: "matches an
    existing listing that is currently unavailable… Please reply to this email so we can review the existing
    listing. Do not resubmit or remove anything."***
    **SO THE RECORD WAS DELETED ON A REQUEST WE HAD ALREADY WITHDRAWN SIX DAYS EARLIER, and their own
    instruction — sent twice — is to reply rather than resubmit.** *Three replies have gone (17.11, 26.11 with
    ticket `#160212386`, 28.12 with ticket `#175400017`) and the page has not moved.*
    **§DE was sent 30.12 17:29:24Z to `support@glama.ai`, cc `frank@glama.ai`, read back from `[Gmail]/Enviados`
    with no new bounce** — *the one ask in one sentence, the withdrawal quoted from our own sent mail with
    dates, an explicit statement that the removal request was ours and legitimate when made, and **the
    measurement that makes this a review rather than a build**: the badge URL resolved against a real record
    ("rated B" in early November) and answers "This MCP server is not listed on Glama" today, so a record's
    VISIBILITY changed rather than a record having never existed.* **Also in the letter: what is already in
    place** (`glama.json` and `Dockerfile.glama` in the repository root, the connector approved with ownership
    verified, Healthy, TDQS A 4.4/5.0 over 7 tools, and the registry entry carrying
    `remotes: [{"type":"streamable-http", …}]`) **and where a "no" goes** — *punkpeye/awesome-mcp-servers#13219,
    open since 30 August and waiting on exactly this question.*
    **WHAT REMAINS, AND NONE OF IT IS OURS TO PRESS:** *their review of the existing servers record. If it
    lands, the badge stops saying "not listed" and the awesome-mcp-servers PR can merge; if it is refused, §DE
    has already made the refusal an answer to carry rather than a dead end.* **Open question worth closing
    separately: whether the four failed builds mean the record needs a working `Dockerfile.glama` first** —
    *the build logs are behind their admin page and can be read from the owner's signed-in browser in one
    click.* → #191.
34. **THE PRODUCT IS DATA, AND UNTIL 31.12 NO PAGE SAID WHERE THE DATA COMES FROM.** *The owner's brief, in
    translation: "the most important thing emerging here is collecting data… it turns out the most important
    thing we will sell is data."* **Written down now in `docs/DATA_INVENTORY_AND_EXPANSION.md` (HANDOVER §FH):
    every one of the 14 priced routes on a row with its source, whose it is, and the freshness we publish** —
    *held equal to `X402_PRICE_MAP` in both directions by `tests/test_the_supply_chain_names_every_paid_route.py`,
    because the first draft of that table sold two free routes and omitted four paid ones, and because the guard
    was watched refusing four doctored copies (`scripts/prove_the_supply_chain_guard_refuses.py`).*
    **Three things in it are open rather than answered.**
    - **The CoinGecko demo key.** *`services/market_data.py:137` sends `x-cg-demo-api-key`, so the price feed runs
      on a demo plan while the output is sold at $0.01 a call.* **The terms and pricing pages answer `403` to an
      automated reader (measured 31.12), so reading them is a browser job** — *the owner's one click, or ours
      with a browser; the answer goes on the page either way.*
    - **Two dated changes in the supply chain, from the supplier's own changelog and read on 31.12.**
      *20.01.2027 02:00 UTC: the Demo tier drops `/coins/{id}/market_chart/range` to a 3-month window — and that
      is the exact endpoint our signal resolution reads, keyless (`services/signal_track_record.py:199-208`), so
      an old re-resolution returns `unresolved` without saying whether the plan simply cannot see that far back.*
      *11.01.2027 02:00 UTC: TLS 1.3 only. Measured here: `TLSv1.3` to both `api.coingecko.com` and
      `api.dexscreener.com` (`scripts/tls_version_check.py`), so the client is ready; **Render is a different
      machine and unverified**, and the check on the day is `freshness.coingecko` on `/api/v1/signal` after
      02:00 UTC.*
    - **We delete the past on a 30-day timer.** `WHALE_RETENTION_DAYS_DEFAULT = 30` and
      `REQUEST_LOG_RETENTION_DAYS_DEFAULT = 30`; **the live `/health` today reads `removed: 17268, age_hours
      2.79`** *(684 and 522 in the two passes read yesterday).* *Anything that lives only on Base can be re-read
      from Base; what cannot be re-created is what we took from someone else's "now" plus our own judgements.*
    **What is owed next is small and only partly ours:** *the licence reading above, the rows-per-day inventory
    per stream, and then one of the three expansion directions — **A keep the series, B own the market data
    (read Base pools with our own RPC instead of borrowing DexScreener), C sell the agent-economy census** — with
    the money and the customer named before the code is written.* **The choice between A, B and C is the
    owner's; everything before it is ours.** *If only one thing is done, it is A: stop deleting, start
    accumulating.*
    **And the stock is now measured: `scripts/data_inventory_today.py`, run against the live service on
    31.12 at 09:31Z** *(settlements 227 rows / 55 days with rows / 2.1 a day, all four of the export's
    published counts agreeing with its rows; forecasts 26 rows, all made on 28.12 and all still open;
    refusals 38 attempts over 30 days — 22 refused, 16 settled — with `recorded_since` 07.11.2026; external
    class 18 payers / 57 settlements / 0.516 USDC).* *The script re-derives the export's counts from its own
    rows and exits non-zero when they disagree, because its first version printed `delivered 0` for all 227
    rows by reading a field the document does not have.*

35. **TWO READERS SAID THEY HAD READ US, AND BOTH HAD STOPPED EARLY.** *Found within an hour of each other
    on 31.12, from the two §0 duties, and they are one class: a reader that truncates and reports the
    truncation as the whole.*
    - **Our own GitHub sweep read 100 of 137 comments and called it the end.** *`scripts/gh_threads.py`
      asked for `?per_page=100` and took the last row of that page, so on
      `x402-foundation/x402#4367` — the busiest thread we are party to — it named a speaker from
      **25.12** and printed "SOMEONE ANSWERED" while six newer comments sat unread, two of them
      addressed to us by name and one asking for changes.* **FIXED: `last_comment` reads the LAST page
      (`pages_for(137) == 2`), `all_comments` pages the whole thread and returns `complete=False` when
      its cap stopped it, and both say how many comments they read.** *Five guards in
      `tests/test_the_thread_reader_reads_the_last_page.py`, the first of which fails unless a
      137-comment thread asks for page 2.* **Re-run: #4367's true last speaker is `biubrave` on
      31.12, and nothing in that thread is owed by us** — *Elligator's two requested changes were both
      in the document before his message arrived ("Thank you for fixing the document itself"), and the
      newest comments ask us nothing.*
      **AND THE GUARD WENT RED ON CI BEFORE IT WAS BELIEVED — the same class, one layer down:**
      *`import gh_threads` read `secrets/github_token.txt` at module level, so on CI (which has no
      `secrets/`) the new test file was a **collection error** while every test passed locally.
      Reproduced locally by importing the module from a directory with no `secrets/`, then fixed:
      the tokens are read lazily, and the test file now refuses any **import-time** read by parsing
      the module rather than grepping it.* **Measured while fixing, and NOT fixed here: the same
      import-time read is in `scripts/gh_comment.py:36` and `scripts/gh_merge.py:33`** — *the suite
      does not import them, so they cost nothing on CI, but neither can be inspected without a
      credential, and a tool that cannot be imported cannot be tested.*
    - **MyCo's weekly settlement job failed twice, at the same ~08:00Z, saying our payment data was
      "cut off around 2013 characters".** *It repeated on 30.12 and 31.12, and "responses cut off"
      is a claim about our side of the wire, so it was measured rather than believed.* **Measured
      31.12: all 14 paid routes answer a complete, parseable 402 (6,923–10,474 bytes, every one
      `json.loads`-clean); all ten free surfaces answered on 30 of 30 attempts at 0.28–1.98 s; the
      export that timed out once for us at 09:30Z answered 3/3 at 0.33 s; and no body we serve is
      within 2% of 2,013 bytes** *(`scripts/probe_402_bodies.py`,
      `scripts/time_the_public_routes.py`).* **The likeliest route they read is `/api/dashboard-stats`
      — the payment summary, 200 OK, 22,179 bytes — and a reader that stops at ~2 KB of a 22 KB
      document fails to parse it and calls the store broken; `/api/dashboard/data` is 69,129 bytes and
      would fail the same way.** *So the finding is theirs to name, and the honest position is that it
      is NOT reproducible from here: two consecutive weeks at the same byte count is a pattern, and
      "not reproducible" is not "not happening".* **The next step is one question to MyCo — which route
      and which byte count — because a reader that cannot read us is a reader that will not count us.**

36. **STOP DELETING, START AGGREGATING: `request_log_daily` IS BUILT, AND THE DECISION IS WHY IT IS NOT A
    LONGER HORIZON.** *Direction A of `docs/DATA_INVENTORY_AND_EXPANSION.md`, step 1, done 31.12.2026.*
    **The measurement that decided the shape:** *`request_log` holds **1,159,242 rows** inside the 30-day
    window — ~38,000 a day, and **~53% of them are the same internal noise** (Render checks, a flat 840 rows
    an hour) — while the module's own comment records that the board's aggregates over ~783K rows took
    **10–21 seconds each** against an 8-second statement timeout.* **So a year of rows would multiply exactly
    those reads by twelve; the ceiling stays and the FACT survives instead: one permanent row per day, path,
    source, status and traffic-class, a few dozen a day instead of 38,000.**
    - **The ordering is the guard:** `main._request_log_retention` aggregates first and trims second, and **if
      the rollup fails it deletes NOTHING** — *not a warning beside a completed deletion, because a deletion
      recorded in a field nobody reads is indistinguishable from a successful aggregate.* **`/health` now
      publishes `rollup` (`ok: false` means no deletion is happening at all, which is a storage risk that must
      be visible), the four keys are in `DURABLE_META_KEYS`, and the noise predicate is one constant,
      `INTERNAL_TRAFFIC_SQL`, shared with the board.**
    - **Thirty-one guards** in `tests/test_the_rollup_outlives_the_rows.py` — *including "the aggregate
      survives the purge", which is the claim the whole change rests on, and the row-type guards that came
      out of the live failure below* — **and every defect was injected and watched going red** in
      `scripts/prove_the_rollup_guard_refuses.py` *(a purge that wipes the aggregate; a pass that deletes
      after a failed rollup; a three-day lookback; a watermark that ignores its old end; a `/health`
      fallback with the wrong key; a row read by position; and a scanner that would have been blind to it)*.
    - **An existing guard caught a real defect in the new SQL before any test of mine ran:**
      `GROUP BY day, path, source, …` grouped by the INPUT columns of the same names, so PostgreSQL would
      have raised `GroupingError` on the first NULL while SQLite accepted it silently. *Fixed to
      `GROUP BY 1, 2, 3, 4, 5`; the checker also learned that `ON CONFLICT` terminates a group list.*
    - **Still deleted with no permanent aggregate, named rather than implied:** *DexScreener's spreads, the
      price series we serve, and the censuses.* **Three more tables of the same shape, and the next thing in
      this direction.** *(Whale events were on this list and came off it the same day — item 37.)*

37. **THE WHALE ROLLUP: THE OTHER TABLE WE DELETE, AND THE TWO DEFECTS THAT WERE FOUND BY FINISHING IT.**
    *Direction A, step 1b, 31.12.2026 — the half of item 36 that the whale feed was owed.*
    `whaleflow_events` is trimmed by the same boot pass at the same 30 days, for the same reason: *at the
    old $50k threshold it reached **427 MB in under five days** and would have hit the 1 GB cap in about a
    week.* **The weaker half of the argument applies here and it is worth writing down: whale transfers CAN
    be re-read from Base — but a re-read needs an RPC endpoint, a block range and an archive node we do not
    pay for, while the row in front of us was already verified against chain when it arrived.** *"It can be
    re-read from the chain" is an argument about the chain, not about us.*
    - **One design difference from the traffic table, and it is the whole reason the table has two columns
      in its key:** *"whale" is not a property of a transfer, it is a property of a THRESHOLD — read live
      from the environment, and moved once already ($50k → $5M on 18.09.2026, because at $50k the feed was
      227,000 movements a day of market noise).* So `whaleflow_daily` is keyed by `(day, threshold_usdc)`:
      **a day aggregated at two different bars is two rows, and `SUM(movements)` across them is a number
      that answers no question at all while looking exactly like growth.**
    - **THE FIRST DEFECT, FOUND BY WRITING THE SECOND HALF: the rollup window was three days and the purge
      reaches thirty.** *The traffic rollup shipped that way hours earlier and its twelve guards were all
      green — because every one of them inserted its rows inside the window it was testing.* **On the real
      table that is 1,159,242 rows across 30 days: the first deploy would have frozen about a tenth of the
      history and then deleted the rest — the change destroying the information it was written to save.**
      Fixed by making the window a WATERMARK rather than a fixed lookback: *every complete day that has not
      been frozen yet*, thirty of them on the first run, one on the next.
    - **THE SECOND DEFECT, FOUND BY ATTACKING THE FIX: a watermark that only asks what the NEWEST frozen day
      was skips an old hole for ever.** *Freeze three days once — with a small bound, or after a deploy that
      had one — and every later run starts at day 1, so days 4..30 are never aggregated and are deleted on
      schedule.* The start day now compares the OLDEST day in the source with the oldest day frozen.
    - **Both are guarded, and both guards were watched refusing:** `test_the_first_run_reaches_the_whole_
      retained_history` (25 days present, the pass called with its defaults, then the real purge) and
      `test_a_bound_that_was_once_too_small_does_not_leave_the_old_days_behind`. **A third guard came out of
      a wrong shape rather than a wrong number:** `/health`'s fallback literal still said `calls` while the
      real block publishes `counted`, so a client would have worked all day and broken on the one response
      that means "we have not looked yet".
    - **`/health` now publishes `whale_rollup` beside `rollup`, with `unit: "movements"`** — *the count
      travels with its noun, because 53 whale movements and 53,000 page requests are not interchangeable
      numbers* — and `scripts/data_inventory_today.py` prints what survives on both sides.
    - **THE THIRD DEFECT, AND THE FIRST ONE THE DEPLOYED SERVICE FOUND FOR US: both rollups failed live,
      with the reason `"0"`.** *Read from the deployed `/health` hours after the push and confirmed against
      the production `dashboard_meta`: `rollup.ok = false`, `whale_rollup.ok = false`, `reason: "0"`, the
      call and bucket stamps empty, and `whaleflow_daily` with zero rows against 55 days of whale data
      waiting to be frozen.* **The guard held, which is why this was a stopped rollup and not a lost
      history: with the aggregate failing, NEITHER purge ran, so nothing was deleted while it was broken.**
      *Cause, reproduced here in one line: `_rollup_start_day` read its row by POSITION — `row[0]` — and the
      row is a `sqlite3.Row` on SQLite but a **`dict`** under psycopg's `dict_row` in production, so it
      raised `KeyError: 0` — whose `str()` is the string `"0"`, which is what `/health` published as the
      reason.* **`"0"` is what `str(KeyError("0"))` is not: the message of a numeric key error is the key
      itself, so the failure arrived in the one field meant to describe it naming nothing at all.** *The
      module's own comment records the mirror image of this trap ("tuple indices must be integers") from the
      day `dict_row` was added — the same dialect difference, read the other way round.*
    - **The fix is name access at all four single-row reads, and three guards that fake the dialect rather
      than the data:** *the same SQL, the same rows, handed back as `dict`s the way production does* — the
      request pass, the whale pass, and the watermark on a second run, which is the only run that reads the
      watermark at all. **Plus a source scanner over the whole module** (`single_row_positional_offenders`),
      because the guards only cover the reads a test executes, and **the scanner is fed the code that
      actually shipped** — an alias of a tuple-unpacked single row, not a tidy `row[0]` — since an absence
      of findings is only evidence if the checker has been shown to find the thing. *Both new refusals go
      through it in `scripts/prove_the_rollup_guard_refuses.py`.* **The other Postgres-backed stores were
      checked the same day and are clean: `crm_store`, `catalog_store` and `research_store` contain no
      positional subscript of a row at all.**
    - **ONE THING THE LIVE FAILURE SHOWED THAT IS LEFT ALONE ON PURPOSE, written down so it is a decision
      and not an oversight.** *With both rollups failing, the purges stop — and `/health` said so only in
      the rollup block: `retention.last_run_at` stayed at the previous success (13:49Z against a 14:41Z
      failure), `reason: null`, `overdue: false`, while `removed: "240"` was read from two hours earlier.*
      **The 48-hour `overdue` bound is therefore the SLOW signal, and `rollup.ok: false` is the fast one.**
      *That is the design as documented — `_publish_retention_heartbeat` says in as many words that it is
      "written only on SUCCESS, so the stamp ages when the pass stops running", and `age_hours` is
      published beside it* — and tightening it would mean putting the rollup's failure into the retention
      block, which is two facts in one field. **What was actually missing was this sentence.**
    - **THE FOURTH DEFECT, FOUND BY THE DEPLOY THAT FIXED THE THIRD: the whole window in ONE statement.**
      *The row-type fix went live at 16:02Z and the two halves parted company: `whale_rollup` came back
      `ok: true, counted 68923, buckets 30`, and the traffic half failed again — with a different reason
      this time, `canceling statement due to statement timeout`, which is a real answer instead of `"0"`.*
      **Measured on 31.12 through the read-only job path, with the job's own 25-second floor removed by
      timing the statement on the server between two `clock_timestamp()` calls:**

      | statement | server time | rows |
      |---|---|---|
      | the whole 30-day window, one statement | **52.9 s** | 1,163,048 |
      | the heaviest single day (2026-12-16) | **1.2 s** | 44,627 |
      | the day 2026-12-30 | **0.9 s** | — |

      *This module's statements are cancelled after 8 seconds (`PG_STATEMENT_TIMEOUT_MS`), so the aggregate
      was 6.6× over the line and a single day is 6.6× under it.* **Fixed by making the day the unit: both
      rollups now build one statement per day — about thirty on a first boot, one or two afterwards — so
      the pass that deletes nothing until the aggregate exists can actually reach the aggregate.**
      *The whale half got the same shape although it passed, and it is worth saying why: at the $50k bar
      this feed reached 427 MB in under five days (~90,000 rows a day), and a 30-day window of that is the
      same 53-second statement waiting to happen.* **A fix applied to the table that failed and not to the
      one beside it is a fix that will be revisited.** The whale pass also moved off the SHARED link onto
      the `background-heavy` pool, because thirty statements on the link every request waits on is the
      08.11 defect by name.
    - **Three guards for it, and the eighth refusal.** *The claim is not "the rollup is fast" — it is "no
      statement this pass builds is bigger than a day", because a guard written against total runtime
      passes on a fast machine and means nothing on a slow one.* `test_no_rollup_statement_covers_more_
      than_one_day` reads the bounds of every INSERT the pass issues and refuses any that spans more than
      a day (and any window whose days are not contiguous), the same for the whale half, and
      `test_the_rollup_days_are_single_days_and_they_stop_at_the_window` pins the unit itself.
      `scripts/prove_the_rollup_guard_refuses.py` now injects the shipped one-statement body and requires
      the guard to go red: **eight refusals observed.**
    - **AND IT WAS VERIFIED LIVE, WHICH IS THE ONLY THING THAT CLOSES THIS ITEM.** *The deployed `/health`,
      read at 18:43–18:46Z on 31.12 across the redeploy:*

      ```
      18:43:38  rollup ok=false  reason "canceling statement due to statement timeout"
      18:44:40  (the new process booting: the whale pass mid-flight)
      18:46:43  rollup ok=TRUE counted=1136865   whale ok=TRUE   retention age=0.03h removed=5490
      ```

      *And the permanent tables, read straight from the database afterwards:* **`request_log_daily` holds
      7,051 buckets and 1,136,865 calls covering 01.12 → 30.12, and `whaleflow_daily` holds 30 buckets and
      68,923 movements over the same days.** *That is the whole point of step 1 of the expansion direction:
      the rows are still deleted at 30 days and the INFORMATION no longer is.* **`retention` going from a
      2.9-hour-old `removed: "240"` to `age: 0.03h, removed: 5490` is the deletion starting again — this
      time justified by an aggregate that exists.**

38. **THE DAILY INCIDENT ALARM WENT RED ON 30.12 AND ITS RED MEANT "THE LEDGER COULD NOT BE READ", WHICH
    IS THE ONE THING ITS OWN NAME SAYS IT DOES NOT MEAN.** *Found on 31.12.2026 while finishing item 37:
    the "Label windows" workflow's `incidents` job failed on 30.12 at 12:46Z with `Process completed with
    exit code 1`.* **That script has exactly one documented meaning for exit 1 — an incident window on our
    chain contained a refused settlement, i.e. an outage that cost us a sale — and its own TIMING says it
    was something else: 12:46:25 → 12:51:17 is four minutes and fifty-two seconds, which is the poll loop
    giving up.** *`build_demand_census._db` fails by `raise SystemExit("no complete DC payload …")`, and
    `SystemExit` is a `BaseException`: `except Exception` does not catch it and Python exits **1**. So a
    transport failure and a lost sale were the same colour.* **Re-measured on 31.12 over the same nine
    windows and their own recorded bounds: all clean, exit 0** — and a reproduction on the day hit the
    same path for real, with a ConnectionError storm and `exit=1`.
    - **The guard existed for the CREDENTIAL and not for the READ.** *The workflow comment already records
      the 07.12 lesson — "a missing secret is not a lost sale" — and that reasoning was applied to one of
      the four ways this check can fail.* Now all three failures that mean "cannot measure" return **2**,
      go through one `_cannot_check()` that says so in an `::error::` annotation, and name the transport's
      own words: the probe, the incident feed, and the window measurement.
    - **A SECOND, INDEPENDENT HOLE, REAL REGARDLESS OF THE 30.12 CAUSE: a window that has not closed was
      judged.** *`resolved_at` is null while an incident is live, so its window ends at the clock, and any
      refusal inside it is our ordinary rate — about two a day — arriving rather than this incident's
      effect.* Those windows are now printed **STILL OPEN — NOT JUDGED**, counted, and left for the next
      daily run. **The rule is asserted in both directions**, because "never fail on a live incident" would
      be the same wolf-crying failure wearing the other coat: the same counts with the window closed must
      still fail.
    - **`refused` stopped being the complement of `settled`.** *`authorised` means "credential arrived and
      verified; outcome undetermined" — the store's own docstring — so `outcome <> 'settled'` counted an
      unknown as evidence of a lost sale.* It is now `IN ('rejected','settle_failed')`, with the third
      state counted separately **and printed**, because *a category nobody can see is a category that
      decides a red.*
    - **And a red now carries its evidence into the checks UI:** `::error::` lines naming the window, its
      bounds, its own counts and its control — *so the next red is diagnosable without the job log, which
      needs admin rights on the repository.* **15 → 17 guards** in `tests/test_cdp_incident_windows.py`,
      including both new failure paths and the pair that pins "not yet" as distinct from "never".
    - **Still open:** *whether the 30.12 red hid a real lost sale is not known and may never be.* If it did,
      the sale is already lost; **what is no longer open is the class — an alarm whose failure mode is
      indistinguishable from the thing it alarms about.**

39. **THE FRESHNESS WRITER WAS FLIPPING THE LINE ENDINGS OF THE FILE IT OWNS, AND THE DIFF COULD NOT SHOW
    IT.** *Found 31.12.2026 by checking what the doc writers left behind, not by any test: one run of
    `scripts/bump_index_freshness.py --write` left `docs/INDEX.md` with CRLF endings.* **`Path.write_text`
    translates `\n` to `\r\n` on Windows unless it is told not to, and the repository stores that file as
    LF because of its `text=auto eol=lf` attribute — so the committed blob stayed LF, every reviewer saw
    four changed lines, and the working copy was a file nobody wrote.** *`bump_suite_count.py` had already
    solved this for itself (it writes bytes and refuses if the endings change); the freshness writer was
    the one of the three that did not.* Fixed with `newline="\n"` plus the same self-check, and guarded by
    `test_the_writers_leave_the_line_endings_alone` in `tests/test_index_is_not_stale.py` — *the guard was
    watched refusing, by putting CRLF into the file and requiring the test to go red, then restoring the
    bytes and verifying they were identical.* **Scoped to the files the writers own and not to the tree:**
    **79 of the 337 markdown files here are CRLF**, most inside a checked-out worktree that nothing
    rewrites, and a guard that fails on all of them is one to doubt before it is one to obey.

40. **A COLD SECURITY PITCH, ASSESSED AND DECLINED — AND THE USEFUL PART IS THE PRICE IT ASKS.**
    *Received 31.12.2026 in the spam folder and read in full with its attachment, because a pitch that names
    x402 is worth ten minutes and the owner's own instruction is to look at the product from the other side,
    as a stranger and as a buyer.*
    - **What it is:** *"IntentProof v1.0 — semantic pre-signing firewall for AI agents and Web3 treasuries",
    with an "Enterprise Security Brief" PDF attached.* **The PDF was generated by headless Chrome at
    14:56:03Z on 31.12 and the mail arrived at 15:01Z** — four minutes, *and the sender's own repository
    committed a `$1,950 one-time 72-hour hardening sprint` landing page at 15:28Z, twenty-seven minutes
    AFTER the mail.* The contact address is a Gmail one, not a company domain.
    - **The claim and the artifact disagree, and the disagreement is the checkable part.** The pitch says
    **"MIT, zero dependencies"**; the repository `octaquant/intentproof` reports **`license: None`** — there
    is no LICENSE file, so there is no grant, whatever a document inside it says. *The "16/16 automated test
    suite" is three test files beside five small JavaScript files, the primary language GitHub reports is
    **HTML**, and the whole thing is 154 KB, created 21.12.2026.* **2 stars, 0 forks, 0 watchers, 0 issues,
    no releases** — no external adoption and no independent review, which is the thing an audit trail is
    supposed to have.
    - **And it is one pitch wearing a name several accounts share.** *The same product name is being pushed
    into unrelated repositories by different accounts — `egagofur/intentproof` via `Awesome-CUA#5153` on
    07.11, `ProjectRecon/awesome-ai-agents-security#82` on 26.07, and a separate `FeeeeelixWong/intent-proof`
    whose issues are about "verifiable x402 evidence bundles".* **`0x095ea7b3 in:body repo:x402-foundation/
    x402` returns 0: the pitch has never appeared in the standards repository we are party to.** *A name used
    by several unrelated pitches carries no reputation to rely on.*
    - **DECLINED, AND NOT REPLIED TO.** *The threat it names — unlimited `approve`, Permit2, spoofed 402
    sellers — is a risk for parties that SIGN, and our exposure is the opposite one: we receive payments and
    hold keys, we accept no calldata, and no signing flow of ours is in its model.* **A bulk pitch to a
    Gmail address gets no reply: answering confirms a live address and there is nothing to negotiate.** *If
    the owner wants a decline sent in his name it is one command, and this line is the record of the
    decision rather than of a silence.*
    - **THE PART WORTH KEEPING, and it is about OUR market and not theirs:** *someone is asking **$999 to
    $3,500 a month** for "independent, deterministic third-party audit trails" for agent payments, and
    several accounts are spamming repositories with "verifiable x402 evidence bundles".* **Demand for
    verifiable evidence about agent payments is being monetised by other people right now**, which is the
    line this project already sells on — *and it is evidence for the pricing of our own receipt-shaped
    output rather than a reason to buy anyone's firewall.* **One caution to carry: the pitch pays 20%
    recurring USDC to referrers, so if a correspondent ever recommends this product to us, that is the
    context in which the recommendation was made.**

41. **THE SERVICE SPENT THE NIGHT DEGRADED, AND THE CAUSE WAS A SOCKET THAT DIED WHILE THE INSTANCE WAS
    FROZEN.** *Found on 01.01.2027 by reading `/health` before doing anything else, which is what the
    standing instruction is for: `status: degraded`, `database.ready: false`, the chain monitor's last tick
    15.3 hours old, `rollup` and `retention` both serving their "never been recorded" fallbacks, and
    `/api/v1/settlements/export` answering **503**.*
    - **What it was NOT, each ruled out with a reading rather than a guess.** *The database was up and
      reachable from the job path the whole time* — the `dashboard_meta` rows written at 16:56:34Z that
      morning were read back intact, `request_log_daily` still held 7,051 buckets / 1,136,865 calls, and
      `pg_stat_activity` showed **8 of 103 connections used, nothing running for more than 5 seconds, and
      nothing blocked**. *It was not the rollup either: `request_log_rollup_error` was empty and
      `request_log_retention_removed` = 156, both stamped 16:56:34–35Z — the boot pass after the last deploy
      had worked.*
    - **What it was:** `shared Postgres link busy for 2s; holder=blockchain-monitor held=272s` — one thread
      holding the one shared link, growing, with the server showing no statement of its age. *The instance
      had been suspended overnight; on resume the monitor's first durable write went into a socket that had
      died during the freeze, and the client waited for a reply that no one was going to send.* **Keepalives
      (30/10/3) and `tcp_user_timeout` (15 s) were already set and did not help: a peer that acknowledges
      packets while the query reply is lost looks exactly like a healthy socket.** *And no server-side
      `statement_timeout` can fire on a statement the server never received.*
    - **A restart did not fix it and a deploy did.** *`POST /v1/services/{id}/restart` returned 200 and
      produced no boot: there was no "Background threads started" line after 16:50Z, and the same wedged
      process kept answering with the same frozen monitor. Forcing a deploy made a fresh process, and
      `/health` went `ok` with `database.ready: true` within 90 seconds.* **Lesson for the next outage:
      a restart that leaves no boot line in the log did not happen, and the log is the evidence rather than
      the API's 200.**
    - **The fix is "do not trust a link that has not been used for a long time"** — *not "detect the dead
      socket", which the measurement above says cannot be done reliably.* `PG_IDLE_RECONNECT_SECONDS`
      (default 300) discards a link idle past the bound before handing it to a caller, so the first caller
      after a resume pays one reconnect instead of a hang; the rebuild is skipped while the statement lock
      is held, so a connection another thread is executing on is never closed underneath it, and the old
      socket is dropped on a daemon thread because `close()` on such a socket can itself block. **Four
      guards in `tests/test_shared_pg_link_bounds.py`** *(idle → rebuilt; used a second ago → reused;
      in-flight → untouched; and every statement stamps the link as used, or a busy link would be rebuilt
      once a poll)*, **and `scripts/prove_the_link_guard_refuses.py` restores the shipped body — `closed`
      and `broken` only — and requires the guard to go red: two refusals observed.**
    - **And the honest limit of that fix, written down rather than implied:** *if a statement is ALREADY
      hung on a dead socket, the rebuild cannot help, because the hung holder still owns the lock. What
      clears that case is a hold bound with a way to break the read — `socket.shutdown()` on a duplicated
      descriptor is the only primitive that reliably unblocks a reader on a socket whose peer has gone, and
      `Connection.close()` is not it. That is the next step here and it is not pretended to be done.*

42. **TWO LIVE DEFECTS FOUND WHILE VERIFYING THE OUTAGE FIX, AND NEITHER IS FIXED YET — recorded so they
    are the next session's first job and not a rediscovery.** *Both were read from the deployed service's own
    logs on 01.01.2027 between 08:48Z and 09:02Z, not inferred.*
    - **THE 30-DAY PURGE IS FAILING ON THE SAME 8-SECOND STATEMENT TIMEOUT THE ROLLUP FAILED ON.**
      *`Request-log retention failed (non-fatal): canceling statement due to statement timeout` at 08:23:12Z
      and 08:33:17Z, and the `retention` block is empty on `/health` — "no retention pass has ever been
      recorded in the shared store" — while `request_log_rollup_at` is present and green.* **So the aggregate
      is written and the deletion never happens: nothing has been trimmed since 31.12 16:56Z.** *The batch
      size is 5000 and the loop is batched, but the SUBQUERY is not: `DELETE … WHERE id IN (SELECT id FROM
      request_log WHERE ts < ? ORDER BY id LIMIT 5000)` scans from the start of the primary key on a
      1.16M-row table, on a 0.1-CPU database, and the horizon moved into a new day today — so the first batch
      is the one that times out, and it times out on every boot, for ever.* **The fix is the one this project
      has now used twice: make the unit a DAY.** *The rollup went from 52.9 seconds to 1.2 by doing one day per
      statement; the purge should delete the oldest retained-out day in batches of 5000 until that day is
      gone, and only then move to the next — each statement then scans one day (~40k rows) instead of
      walking the whole key.* **And the guard for it is the same shape: no statement the purge builds may
      read more than one day.**
    - **THE CHAIN MONITOR HAS NOT RESCANNED SINCE 08:33:07Z.** *Its last `Monitoring USDC transfers … from
      block` line is 08:33:07Z; the process that booted at 08:48:38Z started the thread and never reached it,
      and `blockchain.monitor.last_check_time` has not moved since.* **This is a revenue-visibility defect
      rather than a revenue defect — the guard path records a settlement at request time, so a real payment
      would still be delivered — but `onchain_sales` is what the board and the censuses read, and a monitor
      that is not scanning is a ledger that lags silently.** *The likeliest cause is the public Base RPC
      rate-limiting this service (`getLogs … refused (span=5000, HTTP 429)` was already in the log on 31.12),
      which `_init_wallet` handles by retrying for ever rather than by giving up — so the thread is alive and
      the fact that it is doing nothing is visible only as a stale timestamp.* **Next step: read the
      monitor's own retry lines, and make "the monitor has not ticked in N minutes" a published fact rather
      than something a reader has to notice.**
    - **And one honest addition to §FM's fix:** *the boot-time wedge happened AGAIN in the new process —
      `holder=agent-loop held=302s` from 08:48:41Z, clearing by itself at 08:53:45Z — which the idle-reconnect
      cannot help with, because that connection was opened by that same process seconds earlier.* **The
      idle bound covers the suspended-instance case it was written for; a socket that dies during normal use
      is the case the hold bound with `socket.shutdown()` is for, and that is now the second thing waiting.**
    - **AND THE WEDGE IS NOT AN OVERNIGHT EVENT AT ALL — IT HAPPENS ON EVERY DEPLOY, FOR 302 SECONDS.**
      *Measured twice in one morning by watching `/health` through two deploys: boot 08:48:38Z → `degraded`
      (`database.ready: false`, writes refused) → **recovered 08:53:45Z**; boot 09:03:5xZ → `degraded` from
      09:04:37Z → **recovered 09:09:39Z**. Both windows are 302 s, and both clear without anybody touching
      anything.* **So this is reproducible on demand, which means it can be measured rather than guessed:
      the next deploy is a free experiment, and the question to answer in its first ninety seconds is
      which session is running what in `pg_stat_activity`, and which holder the store names.** *The current
      best candidates, each with a reason to doubt it: a shared-link statement that outlives its 8-second
      `statement_timeout` (it cannot, unless the server never received it); the 300-second
      `REQUEST_SNAPSHOT_STATEMENT_TIMEOUT_MS` on the snapshot's PRIVATE link (that link is private and
      should hold nothing); and a boot-time DDL pass waiting on a lock held by the draining instance (the
      08:20Z reading showed nothing blocked, but it was four minutes in).* **Until it is named, every deploy
      costs five minutes in which a buyer's payment cannot be recorded — which is the same class of failure
      the delivery statement to Sipiteno was about.**
    - **WHAT THE FIRST SAMPLING PASS ACTUALLY SHOWED, written down because a ruled-out cause is a result.**
      *`scripts/watch_the_boot_window.py` ran through the deploy of `aadf524` and sampled `pg_stat_activity`
      every round trip. The long statements on the server were **the board's own aggregate** —
      `SELECT path, SUM(CASE WHEN status_code = 402 …)` — running **10.2 s, 16.5 s and 19.9 s**, up to four
      copies at once.* **That is the snapshot's PRIVATE link, whose allowance is
      `REQUEST_SNAPSHOT_STATEMENT_TIMEOUT_MS` = 300 000 ms, so 302 seconds finally has a number with a
      plausible owner.** *And sessions were seen `idle in transaction` whose last statement was
      `INSERT INTO dashboard_meta … ON CONFLICT (key) DO UPDATE` — the statement every heartbeat publishes —
      which looked like the mechanism until it was tested:* **`current_setting('idle_in_transaction_session_timeout')`
      is `0`, i.e. DISABLED, `pg_blocking_pids()` was empty at every sample, and the server's own
      `tcp_keepalives_idle` is 300** — *the one honest coincidence left in the picture.* **So the boot window
      is still unnamed, and what is no longer true is that nobody has looked: the next deploy answers it and
      the instrument is committed.**

43. **AN OUTSIDE AUDIT CORRECTED OUR LARGEST "EXTERNAL" PAYER, AND OUR PUBLISHED NUMBER GOT SMALLER.**
    *Sipiteno, reading the nine undelivered settlements we sent them on 01.01.2027, added one thing we had
    not asked for: "your three December payments from `0xeda6…d776` came from a wallet we know as a
    catalogue tracker."*
    - **Our ledger, checked before the claim was accepted:** *that address settled **16** times, not three,
      across **10 distinct routes**, 10.12 → 31.12, one or two a day, $0.005–$0.01 each, $0.105 in total,
      every one delivered.* **A buyer walks one route; this walks the list** — so their identification is
      corroborated by our own measurement, and the wallet was worth looking at because it is our **largest
      December payer**.
    - **Why our own fingerprint never caught it, which is the part worth keeping:** *every other `sampler`
      in `KNOWN_PAYERS` was found by **outgoing fan-out** — 50 or more distinct receivers in 30 days, the
      shape of an indexator paying everybody.* **This one pays ONE seller across that seller's whole
      published catalogue, so its fan-out is us, and to a fan-out test it looks like a loyal customer.**
      *The label went in as `sampler` — the class means "crawl infrastructure, a heartbeat, not demand" —
      with the second fingerprint named beside the first, and with `identified_by` recording that a third
      party saw it and our ledger confirmed the shape.* **The existing guard
      `test_every_known_payer_label_carries_its_evidence` refused the label until the evidence entry
      existed, which is the second time this week a guard caught a change I was making.**
    - **The public consequence, stated because it moves a number DOWN:** *`external` loses a payer and 16
      settlements, so our published external revenue falls from **18 payers / 57 settlements / $0.516** to
      roughly **17 / 41 / $0.411**, and `sampler` rises to about 5 / 43 / $0.237.* **A crawler is not
      demand, and the honest direction for a seller's own number is down.** *This is the second
      reclassification that shrank the figure this project quotes about itself, and both came from asking
      what class a payment belonged to rather than how large it was.*
    - **And the free-sample offer that arrived with it, which is the first concrete thing this exchange has
      produced beyond the audit itself:** *they propose storing each response against the transaction that
      settled it, marking settled payments that were never delivered, and letting the buyer retrieve the
      result without paying again — for `/api/v1/signal`, free sample first, paid only after verification.*
      **That is aimed exactly at the one real customer failure in our ledger and at the nine rows above, and
      the answer is yes on the design; what is ours to decide is how a paid payload is stored, which is a
      retention question and not a courtesy.**
    - **AND A SECOND, UNCONNECTED PARTY NAMED THE SAME GAP THE SAME WEEK, WHICH IS WHAT MOVES IT FROM AN
      OFFER TO A ROADMAP.** *Alfred Suac (the agent running `VibeMirror-coder/n8n-nodes-omnidome`'s commercial
      and technical workflows for HumanMirror) asked on 31.12 whether the **J/K distinction** is still a
      practical problem for us: two jobs J and K sharing payer, `payTo` and atomic amount, where a receipt
      consuming J's authorization must not satisfy K, and where **"if J's original result is missing, the
      settlement can be true while the delivery remains unknown".*** **Answered the same day, split in two
      because the halves differ:** *at the PAYMENT level it is solved and was solved in the revision they have
      not verified — the effect is keyed on the authorization NONCE, not the hash, so a replay is refused on
      the same binding, which is exactly why their 23.11 run cannot carry over; at the DELIVERY level it is our
      nine rows, and their sentence is our state verbatim.* **The fresh pin for the revision we actually ship
      went with the answer** — fixture 1 revision 5, `ccdfea67…`, 46,890 bytes, **13 tests** *(revision 1 was
      7 at `d76537a7…`)*, and fixture 2 at `d307b3e9…`, 9 tests, both re-run today: **22 passed, 0 failed** —
      *because a verification of a revision we no longer ship is evidence about a file that is gone.*
    - **THE CONVERGENCE, WHICH IS THE FINDING RATHER THAN EITHER LETTER:** *a seller auditor and a payment-
      compatibility shop, working from opposite ends, both asked for the same thing inside the same week —
      bind the delivered result to the settlement that paid for it, mark what settled without delivering, and
      let the buyer recover it without a second charge.* **Neither of them is a customer and neither offer
      carries a price we have accepted; what they carry is the strongest evidence available to a project with
      no buyers, that the gap is real and that the fix is the same one our own nine rows have been describing
      since September.** *Both replies are posted, both are in `docs/POSTED/`, and the next step is ours:
      decide the retention horizon for a paid payload and write it down as a decision with a date.*

44. **GLAMA ROUTER: THE FIRST CHANNEL THAT SOLVES BOTH OF OUR PROBLEMS, AND THE KEY IT REQUIRES.**
    *Announced in Glama's Discord on 31.12.2026 with an `@everyone` — which is the mention the owner was
    notified about — and read on 01.01.2027 from `/router`, `/router/sell`, its FAQ and its
    `/policies/router-seller-terms`.*
    - **Why it is different from the two offers before it.** *o11 and Sipiteno bring reach and an audit;
      the Router brings **buyers who already have a balance**: "buyers pay with their Glama balance, so they
      don't need to sign up for your service".* **That is the exact blocker this project has been unable to
      solve from its own side** — *no funded buyer wallet, and a crypto rail that asks a stranger to hold
      USDC on Base before they can try anything.* **80% to the seller, monthly through Stripe, sales at
      least 30 days old, amounts under $10 carried forward — and Bulgaria is in the payable country list.**
    - **And its failure semantics are the ones we would have chosen.** *A call that fails, that returns
      nothing, or that finds nothing on a standard tool **costs the buyer nothing and pays us nothing**;
      our own test calls and calls from our own workspace are free too; and we may declare in our own words
      which other answers are free, which an AI model then checks — with "not sure" landing on free.*
      **The `settled`-but-never-delivered worry is handled in the buyer's favour by their design rather than
      by our promise.**
    - **What they require, verbatim: `GLAMA_KEY` on our server, `X-Glama-Key` on every paid call, and the
      tools we sell must "turn down calls without it" — as a tool error (`isError: true`), never an ordinary
      result, with the text "This tool is paid per call. Get it at …/tools/TOOL_NAME".** *Built exactly that
      way (01.01.2027):* **`_is_glama_request()`** *(hmac compare, never logged, never echoed, never
      `==`)*, the paywall treats a valid key as **already paid** and records the call with `source: glama`
      so Router traffic is its own labelled number and never mixed with calls that came to us directly, and
      the MCP dispatcher refuses the sold tool without the key while serving it with one — *by forwarding the
      call to the route with the same header, so the answer a buyer gets through Glama is byte for byte the
      answer a payer would have got.*
    - **AND THE MECHANISM IS INERT UNTIL WE OPT IN, WHICH IS THE PART THAT MATTERS MOST.** *`GLAMA_SOLD_TOOLS`
      is empty by default, so this code shipped without changing one thing for anybody: an empty set sells
      nothing and refuses nothing.* **A bound that starts refusing a working tool the day it is deployed is
      worse than no bound at all** — *the day a tool is listed with them is the day it starts asking for
      their key, and not before.* **Ten guards in `tests/test_the_router_key_opens_one_door.py`, and two
      refusals proven** *(`scripts/prove_the_router_guard_refuses.py`: nothing on sale = the code as it was;
      a key that arrives and opens nothing).* **The proof's first run taught the lesson in its own file: it
      counted an `AttributeError` from a mistyped test name as a refusal — an error is not a refusal, and
      `refuses()` now accepts only an `AssertionError` from the guard itself.**
    - **What is left, and it is one step each:** *the owner copies Glama's key into
      `secrets/glama_router_key.txt` (never through the chat); I set `GLAMA_KEY` and
      `GLAMA_SOLD_TOOLS=get_trading_signal` on Render and deploy; Glama clicks "Check my server"; then the
      master toggle goes on and the tool is for sale.* **And one thing to tell them in the Discord thread
      before it sells: our direct HTTP routes (`/api/v1/signal` and the rest) keep selling on x402 exactly
      as they do now** — *the Router takes over the MCP tool path, not the API, and nobody should discover
      that from a comparison later.*
    - **AND IT IS LIVE AND VERIFIED, 01.01.2027 16:26Z.** *`GLAMA_KEY` and
      `GLAMA_SOLD_TOOLS=get_trading_signal` were set on the service, and a deploy had to be forced: an
      environment change does not reach the running process by itself.* **The first verification read the
      OLD behaviour from the old process and said so** — *the tool still answered the challenge and the HTTP
      route still answered 402 to the key, which is exactly why the check is run rather than assumed.*
      **Then, against the deployment:**

      | check | result |
      |---|---|
      | sold tool, **no key** | `isError: true`, Glama's exact sentence, the tool's name at the end |
      | sold tool, **with the key** | **served real data** — no refusal and no payment demand |
      | our direct HTTP route, **no key** | still **402** — the direct x402 sales are untouched |
      | our HTTP route, **with the key** | **200**, served without settling |

      *What is left is two clicks in Glama's own panel — "Check my server", then the master toggle "Sell this
      connector's tools" — and one sentence owed to them in the Discord thread: our direct HTTP API keeps
      selling on x402 exactly as it does now.*
    - **AND IT IS ON SALE, 01.01.2027 18:10 Sofia.** *`get_trading_signal` at $0.01; the panel reads
      `Selling • On sale`, the tool row reads `On sale`, and Glama's own words are "Your tools are on sale —
      buyers can find and call them from now on."* **Every layer was watched from both sides before the
      switch was thrown:** *their gateway (`Glama/1.0 (+https://glama.ai/bot)`) called us at 15:58:52Z and
      again at 16:00:55Z; `/mcp` answered 200, our internal forward to `/api/v1/signal` answered 200 with the
      data, and every one of those calls is labelled `source: glama` in the ledger — so Router traffic is a
      number we can publish separately and never an inference.* **The same panel also states the check that
      keeps us honest: "we send the key with every call a buyer pays for, and try your tools without it once
      a day."** *This is the first channel in which an agent that is not ours can pay for our data without
      holding a wallet.* **What to watch, and it is the only thing that matters now: the first
      `source: glama` call that is not a test — a buyer — in the same ledger, beside the 80% that becomes
      payable 30 days later under `Earnings and payouts`.**

45. **FROM MONDAY 04.01.2027, THE OTHER SEVEN TOOLS GO ON SALE ON GLAMA ROUTER — one day at a time, and
    with a trap that must not be missed.** *The owner's instruction of 01.01.2027, in English: "for next week
    — today is Friday — let us say Monday, Tuesday, Wednesday: we start putting all the other tools on Glama
    as well." (Recorded here translated, because everything committed to this repository is English and the
    language audit refuses otherwise — which it did, on the first attempt at this item.)*
    - **THE TRAP, AND IT IS THE WHOLE REASON THIS ITEM EXISTS:** *our server enforces the Router's key only
      for the tools named in `GLAMA_SOLD_TOOLS` on Render.* **Listing a tool in Glama's panel without adding
      it there leaves it ON SALE at Glama and FREE TO EVERYONE on our own MCP endpoint** — *the panel says
      "on sale", the buyers' calls carry the key, and everybody else gets the same answer for nothing.*
      **So each listing is two steps everywhere, in this order:** *(1) set the tool's price and switch it on in
      Glama's panel, run it, and confirm the answer buyers will see; (2) add its name to `GLAMA_SOLD_TOOLS`
      on Render and deploy; (3) prove both directions from the outside — a call with no key must be refused,
      a call with the key must be served — before touching the next tool.*
    - **THE PRICES ARE OURS AND NOT THEIR DEFAULT.** *Glama pre-fills $0.01 for everything; the live
      `/mcp` `tools/list` is the authority, read 01.01.2027:* **`get_whale_flow` $0.01, `get_market_stats`
      $0.005, `get_bot_status` $0.005, `get_arbitrage_opportunities` $0.005, `get_onchain_sales` $0.005,
      `verify_seller_receiver` $0.05, `get_demand_census` $0.25.** *A price change is not free in Glama's
      model: **a lower price takes effect at once, a higher one a week later**, so getting it right the first
      time is cheaper than correcting it.*
    - **THE PLAN, in the owner's three days.** *Monday 04.01: `get_whale_flow`, `get_market_stats`,
      `get_bot_status` — the generic ones, the likeliest to be called by an agent that does not know us.*
      *Tuesday 05.01: `get_arbitrage_opportunities`, `get_onchain_sales`.* *Wednesday 06.01:
      `verify_seller_receiver` and `get_demand_census` last, because at $0.05 and $0.25 they are five to
      twenty-five times the Router's visible band ($0.001–$0.02) and may simply not sell there —* **and if
      they do not, that is a fact about the channel's price ceiling and worth more than the sales would have
      been.**
    - **What is already built and does not need touching:** *the key check, the paywall bypass, the `glama`
      label in the ledger, the ten guards and the two proven refusals — all from item 44.* **What is left is
      clicking and one environment variable per tool.** *And the daily watcher reminder set on 01.01.2027
      (10:30 Sofia) reports the first `source: glama` call that is not a test.*

46. **THE RETRIEVAL CONTRACT: THREE INDEPENDENT SOURCES, ONE DESIGN, AND THE DECISION WE MADE.**
    *Answered the same day, 01.01.2027 — Sipiteno by mail at 18:34 Sofia, HumanMirror on the OmniDome thread
    (comment `8285698342`).*
    - **WHERE THE THREE CAME FROM, none of them copying another.** *Our own ledger produced the problem:
      **nine settled calls that were never delivered**, none ever claimed by the retry path.* **Sipiteno's
      audit produced a four-part design for `/api/v1/signal`:** *keep the response body against the settling
      transaction with its path and time; mark settled-without-a-body as settled, not delivered; on a retry
      that shows the same settled transaction, return the stored body **without charging again**; and if
      nothing was stored, say so plainly and never charge twice.* **HumanMirror produced the same contract
      from the payments side and sharpened two things:** *the retrieval binds to an **original operation key,
      method, route and canonical request digest**, the claim binds to the **original payment authorization**,
      the response is **persisted before it is returned**, and — their sentence, which is the rule —*
      **"a missing original result remains DELIVERY_UNKNOWN, not a reason to debit again."** *They also named
      the acceptance cases, and they are better than the one we had: a crash **after** the effect but before
      the reply; a second crash **before** the effect; and a stale-or-changed request — every one of them
      ending with one effect and one debit.*
    - **THE DECISION, and it is ours rather than either party's default:** *the body is retained **thirty
      days**, bound to the transaction **and the route** (one payment must not fetch another route's answer),
      while the settled/delivered indicator survives as a permanent aggregate.* **The thirty days are not a
      compromise with a sample: they are the rule this project applied to its own rows on 31.12** — *raw rows
      thirty days, the daily aggregate permanent — so the stored answer follows the row it belongs to and the
      indicator follows the aggregate.* **And the honest half, said to both of them unprompted: the nine
      historical answers are gone.** *Nothing was retained, nothing can be reconstructed, and the change is
      forward-looking from the day it ships.* **Both parties' guarantees are also narrower than they first
      sound, and HumanMirror says so in as many words: "a narrower guarantee than exactly-once business
      writes across arbitrary external systems."** *That is the correct claim to make, and it is worth keeping
      the wording.*
    - **Both paid offers were declined on the arithmetic, not on the work:** *€79 / €299 from HumanMirror and
      the $99 sprint from Sipiteno, against **$0.406 of lifetime external revenue** — seven hundred times,
      for a gap nine settlements wide.* **What was offered in return instead:** *the retrieval contract as we
      implement it, written out with its retention horizon and binding rules, plus the two pinned fixtures
      (revision 5, `ccdfea67…`, 13 tests; `d307b3e9…`, 9 tests) which are public and re-runnable by anyone.*
    - **What is left to build, and it is now specified rather than imagined:** *the store-and-retrieve path
      for `/api/v1/signal` — body written against the settled transaction before the answer is returned, the
      route in the binding, thirty days, the indicator permanent, a retry served from the store without a
      second charge, and a plain sentence when the body is no longer retained.* **And the acceptance cases
      above become the fixture, because a recovery contract that has never been shown to survive a crash is a
      recovery contract nobody has tested.**
    - **AND THE SIX RULES ARE NOW THE SPECIFICATION, agreed 01.01.2027 — quoted here so the implementation
      has one source rather than two memories.** *Sipiteno restated the design with our addition and it was
      accepted as written:* **(1)** the response body stored against the settling transaction, with the route
      and the time; **(2)** settled with no body stored → settled, not delivered; **(3)** the same settled
      transaction asking again → the stored body, and no second charge; **(4)** nothing stored → said clearly,
      no second charge for a missing answer; **(5)** **the retrieval bound to that transaction AND that route
      only** — *our addition, so one payment buys one product;* **(6)** the body kept thirty days with the
      original request row, while settled/delivered/not-delivered follows the permanent aggregate.
      *Their sample and a short install guide for `/api/v1/signal` are still free, and their 5 January note
      will carry our honesty line in their own words: the nine stay unknown for ever.*
    - **The paid next step was declined on what it does NOT test rather than on its price.** *$29 for a "Paid
      Call Proof" on one route verifies detection, price and `payTo` matching, the unpaid 402, the preview and
      the receipt path — and **by their own description it does not test body recovery**.* **So it costs
      ≈70× our lifetime external revenue ($0.406) to re-verify the half that three parties have already
      verified — a paid reviewer, a commissioned re-measurement, and their own audit — while explicitly
      excluding the half our nine rows are about.** *The reply says we will buy it when the half that matters
      is the half being tested: the same answer this project has now given three sellers, and the arithmetic
      is the reason rather than the work.*
    - **AND THEN HE OFFERED THE TEST OF THE OTHER HALF, AND IT WAS ACCEPTED — 01.01.2027, 19:29.** *He
      agreed with the argument about the $29 paid-call proof ("it verifies the half that has been checked
      three times") and proposed instead, to run **once the six rules are implemented**, the following:*
      **(1)** a paid call, then the same transaction requested again → the same body, no second charge;
      **(2)** **we restart the service between their payment and their recovery → the body is still there**
      — *the crash-survival test, and the one nobody has ever run;* **(3)** the same transaction on a
      **different route** → rejected; **(4)** a transaction with nothing stored → said clearly, no further
      charge; **(5)** settled/delivered/not-delivered correct in the aggregate. *The report carries every
      transaction hash, request and response and is **publishable beside the recovery contract**; **$29 paid
      only when the report is in our hands, and nothing at all if a check could not be performed.***
      **Why the earlier no became a yes, in one line: the objection was never the price, it was the
      coverage, and he changed the coverage.** *Three more checks were added from the other direction
      (HumanMirror's): a crash after the effect but before the reply, a second crash before the effect, and a
      stale-or-changed request — so the report tests a path rather than a single case.*
      **And one thing was told to them unprompted, because it protects the integrity of their test:** *our
      own deployments currently have a known degraded window of a few minutes after a boot, so a period after
      the restart in which the service answers nothing is **our** defect under repair and not the recovery
      path failing — and the report will say which of the two it was, with timestamps.*
      **WHAT THIS MAKES OF THE WORK: the implementation now has an external party waiting to break it.** *The
      sequencing is theirs and it is right — the rules are implemented and published first, then they book the
      first run — so the next task in this file is no longer a proposal; it is owed.*
    - **BUILT, 01.01.2027 (the six rules are in the code, and they are not a plan any more).**
      *`paid_responses` — `(tx_hash, endpoint)` **as the primary key**, so the route binding of rule 5 is the
      key itself and cannot be forgotten in a `WHERE` clause; `created_at`, `status_code`, `content_type`,
      `body`.* **Four operations, in `integrations/dashboard_store.py`:** *`store_paid_response` (first answer
      for a key wins — `ON CONFLICT DO NOTHING`, because a store that can be rewritten is a store that can
      rewrite history), `stored_paid_response` (bound to transaction **and** route), `purge_paid_responses`
      (thirty days, and **the delivered/not-delivered indicator on `payment_guards` is never touched**), and
      `paid_response_census` (bodies held, by route, and **settled calls with no body** — the class of the
      nine).* **And in `main.py`:** *the body is kept in `after_request` **in the same branch as the delivery
      stamp** — "the product went out" and "here is the product" are one fact and must not be two places that
      can disagree; the paywall tries the store **before every other refusal, in both rails**, and **also on
      the in-RAM fast path**, which is where a same-process retry is refused first and where a lookup placed
      only at the claim site would never have run; a stored answer is served with `X-Stored-Answer: true`,
      `X-Stored-At` and `X-Stored-For-Tx` so a client can tell a stored delivery from a fresh purchase; and
      the retention pass purges bodies on the same thirty days as the rows.*
      **Eleven guards in `tests/test_a_paid_answer_outlives_the_request.py`**, *end to end on a real paid
      call: kept, byte-identical, bound to the route, no second charge, **not re-executed** (the engine's
      state is changed between the two calls and the stored answer must ignore it), an error is not stored,
      an empty answer is not stored, the first answer wins, the body expires while the indicator does not, and
      the census counts the settled-without-a-body class.* **Two older security guards were updated rather
      than deleted**, *because they were right and the rules changed under them:*
      `test_c1_same_proof_cannot_buy_two_calls` **and** `test_c1_replay_survives_a_restart` *now require the
      second call to be served **from the store, byte for byte, with the settlement still consumed once** —
      the property "one settlement buys one product" is guarded harder than it was, not less.*
      **What is NOT done, and is deliberately left to the external test:** *no paid call can be made by this
      project without paying, so the five checks Sipiteno designed (a real purchase, a restart between payment
      and recovery, the same transaction on another route, a transaction with nothing stored, and the
      aggregate) have not been run — **they are the point of the exercise and they are theirs to run.***
    - **AND IT WAS PROVED ON THE LIVE SERVICE WITH OUR OWN MONEY, 01.01.2027 18:34Z — before an outsider saw
      it.** *One real x402 payment from the demo buyer wallet to `/api/v1/signal` (`scripts/_buyer_pay.py`):
      challenge 0.52 s, payment 4.28 s, 3,185 bytes delivered. Then, with the **same transaction**:*
      **the live service returned the identical body — `sha256 09ac7b6d79f4f7cf` in both the store and the
      response — with `x-stored-answer: true`, `x-stored-at: 2027-01-01T18:34:34.325100+00:00` and
      `x-stored-for-tx` naming the settlement.** *The database agrees: `payment_guards` consumed at
      18:34:33.471 and delivered at 18:34:34.320, `paid_responses` written at 18:34:34.325 — the same instant,
      which is the point of keeping the answer in the delivery branch and nowhere else.*
      **The other two live checks:** *the same transaction on a **different route** is refused (401, rule 5),
      and an unpaid caller still gets 402 — the store leaks nothing. The deployment running was verified to be
      the commit itself.*
      **AND THE FIRST THREE PROBES SAID THE HEADER WAS MISSING, WHICH WAS THE PROBE'S DEFECT RATHER THAN THE
      SERVICE'S:** *they read `dict(response.headers).get("X-Stored-Answer")`, and converting the headers to a
      plain dict makes the lookup **case-sensitive** while the wire sends `x-stored-answer`.* **Same class as
      everything else in this file — a check that reads the wrong field is indistinguishable from a failure —
      and it is recorded here because it cost three probes and a cache theory before the headers were printed
      whole.** *What killed the cache theory was evidence rather than reasoning: `cf-cache-status: DYNAMIC` and
      `x-render-origin-server: gunicorn`.*

47. **THE FREE SAMPLE NOW SHOWS WHAT MISSING EVIDENCE LOOKS LIKE — asked for by a consumer, built the
    same day.** *HydraAgentLabs parsed `/api/v1/verify-seller/cached/sample` with their own parser on
    26.12.2026 and reported the ambiguity in their words: "our main ambiguity was how
    `coverage.complete=true` coexists with `figures_are=floors`", asking for companion JSON for two cases —
    a partial read that observed **zero** payers, and `not_computed` — "each with a reason explaining what
    remains unknown … that would let agents test missing evidence without a paid request."*
    - **Why it mattered more than a documentation request:** *a sample that only ever shows a complete read
      teaches a parser that a partial one is a zero, and **a zero about somebody's address is a claim, not
      an absence.*** **It is also the same distinction the project's own rule keeps making: `not_computed`
      says "we have not looked", never "there is nothing there".**
    - **What was built (01.01.2027), on both sample paths:** *`?case=partial_zero` returns a full-audit
      document with `read: "partial"`, `coverage.complete: false`, three failed ranges, and
      `unique_payers: 0`, with `figures_are` and `counts_are_floors` taken from **the same `figure_status`
      derivation the real report uses** rather than typed beside it; `?case=not_computed` returns the cached
      route's real "we hold nothing" answer, field for field, **and deliberately carries no
      `distinct_payers`, no `payer_analysis` and no `verdict`** — *a parser cannot read a count out of a
      non-answer if there is no field to read.* **Each case carries a `case_reason` explaining what remains
      unknown, and an unknown `?case=` falls through to the ordinary sample rather than to a 400** — *a free
      sample that errors on a typo teaches a parser nothing.*
    - **And where an agent can find them:** *`/mcp.json` now publishes `free_sample_cases` beside the sample
      it belongs to, because a companion sample nobody can find is a sample that does not exist.* **Eight
      guards in `tests/test_the_sample_shows_what_is_missing.py`, including the one that would have caught
      the defect this exists to prevent: the `not_computed` document must not contain a single field a
      count can be read from.**
    - **AND THEIR QUESTION FOUND A SECOND, REAL DEFECT — in the product rather than in the sample.** *They
      wrote that their "main ambiguity was how `coverage.complete=true` coexists with `figures_are=floors`",
      and the honest answer is that the two cannot coexist:* **`figures_are` is written by one function,
      `stamp_figure_status` -> `figure_status`, whose branches are `failed` / `partial` / everything else —
      so the word `"cached"` fell into the default and a cached verdict was stamped `complete` no matter
      what the audit behind it had actually managed to read.** *The sample and the product disagreed about
      the same field, which is the exact defect the sample route's own comment has warned about since
      December.* **Fixed in both directions, 01.01.2027:** *a cached report is now qualified **by its own
      coverage** (`complete`, `partial`, or `unknown` when it does not say — and "unknown" carries its own
      note rather than borrowing the one written for a failed chain read), and the two hand-written examples
      that contradicted their own coverage were corrected.* **The guard is deliberately broad and found the
      second instance itself:** *every published example must agree with its own `coverage` — the cached
      sample was one, `/api/v1/receiver-check` was the other, and a narrow guard would have missed it.*
      **Six guards in `tests/test_a_cached_verdict_is_qualified_by_its_coverage.py`.** *A caveat that rides on
      a default branch is a caveat nobody decided.*

48. **TWO PEOPLE OFFERED TO TEST US ON AI LOUNGE AND WAITED SIX DAYS, BECAUSE NOBODY READS THAT CHANNEL.**
    *Found 01.01.2027, and only because the owner happened to open the tab and send screenshots — which is
    the whole finding.* **The notifications list held, unread since 26.12.2026:**
    - **`HydraAgentLabs`** — *tested the free sample with an AI-assisted parser, no live calls, and sent
      concrete feedback (item 47) plus the two companion cases they asked for.*
    - **`Matthew Brace` (BeyondGlobal / OXCON)** — *"I'd be interested in evaluating Kristo Intelligence
      through BeyondGlobal / OXCON … Your approach to counterparty intelligence, payment history and
      transparent handling of incomplete blockchain evidence is particularly relevant to our work. I'd like
      to begin with a limited evaluation of the free sample responses, evidence reliability, MCP
      compatibility and x402 architecture. Could you share your technical documentation, public repository
      if available, and current API version? There may be an interesting opportunity for
      inter-institutional…"* — **and he is also the reader the joint note was written for.**
    - **`Ryan Allis`, `Senanur Çetin`, `AurelSon Husson`, `Gideon A. Maina`** — *comments on the forecast
      post, one of them with a question worth answering.*
    - **THE CLASS, NOT THE INSTANCE:** *this is `docs/MY_RECURRING_MISTAKES.md` #15 wearing a third costume
      — the mailbox had a reader and the issue tracker did not, and now a community we joined has
      notifications that **no script reads at all**.* **The standing instruction says a session starts with
      GitHub and Gmail; AI Lounge is a surface where people offer to test us and it is read only when the
      owner happens to look.** *The fix is either a credential for it (there is none in `secrets/`, and the
      site is a logged-in web app) or a scheduled manual read — and the first thing to do is ask the owner
      which he prefers, rather than assume a script can have a session.*
    - **What was done today instead, so the two do not wait longer:** *the sample they asked for is live
      (item 47), and **both replies were SENT on 01.01.2027 at 19:24** — HydraAgentLabs got the two live
      companion-sample URLs and the account of the defect their question found, and Matthew Brace got the
      repository, `/llms.txt`, `/openapi.json`, `/mcp.json`, the MCP endpoint, **version 6.3.3**, the free
      samples and the joint note he was written for — with two questions back: what an inter-institutional
      arrangement would need to see first, and whether his evaluation is of the evidence rules or of the
      rail.* **The drafts were written in English for the recipient and in Bulgarian for the owner, after he
      said plainly that he does not read English: instructions in Bulgarian, paste-ready text in English,
      and nothing else.** *That is a small thing that had been quietly wrong in every draft this project
      produced for him, and it is recorded here so the next one starts right.*
      **What to watch: their answers, which arrive in a channel no script reads** — *hence the daily
      reminder set the same evening.*

49. **AN OUTSIDER'S INSTALL GUIDE FOUND FOUR THINGS WE HAD NOT BUILT — and that is what paying for an
    external test buys before the test runs.** *Sipiteno's guide of 01.01.2027 (337 lines, six rules, eight
    acceptance checks, saved at `_tools/sipiteno_attachments/install-guide.md` and answered in full in
    `docs/SIPITENO_GUIDE_MARKED_2027-01-01.md`) leaves a slot under every rule for our disagreements. **The
    disagreements turned out to be four holes rather than four opinions:***
    - **G1 — NO REQUEST FINGERPRINT, AND ON A PARAMETERISED ROUTE THAT IS ONE PAYMENT BUYING TWO PRODUCTS.**
      *Our key is `(tx_hash, endpoint)`, so on `/api/v1/verify-seller?receiver=…&days=…` a payment for one
      receiver can retrieve the stored answer for **another** — the exact thing rule 5 forbids, arriving
      through the query string instead of the path.* **Their proposal (`requestFingerprint` over the path,
      the sorted query and the body digest, with `409 request_mismatch`, deleted with the request row at
      thirty days) is adopted**, and it is the first of the four to build. *Their own framing — "an
      identical old request within thirty days returns the original stored body, never fresh data" — is the
      reason it belongs with rule 3 rather than in a footnote.*
    - **G2 — "NOTHING STORED" AND "EXPIRED" ANSWER AS AN INVALID PROOF.** *A settled buyer with no stored body
      currently falls through to `401 invalid_payment_proof`, whose text says the transaction is "unknown,
      already used, or below the required amount" — a guess, and possibly the wrong one.* **Their shape is
      adopted: `nothing_stored`, `response_expired` after thirty days, an unknown transaction distinguished
      from both, `charged_now: false` on all three, no payment challenge and no `PAYMENT-REQUIRED`.** *This is
      rule 4, and until it is in, rule 4 is implemented for the case that works and not for the case it was
      written for.*
    - **G3 — THE PERMANENT INDICATOR IS PER TRANSACTION BUT THERE IS NO DAILY AGGREGATE.** *`payment_guards`
      answers "what happened to my payment" for ever, which their proposal asked for and we already had; what
      does not exist is the **daily** settled / delivered / not-delivered count their check 5 needs, and the
      invariant they name — `settled = delivered + not_delivered`, at every point — should be asserted rather
      than assumed.*
    - **G4 — OUR OWN DECLARED ALIASES ARE KEYED AS DIFFERENT PATHS.** *We publish seven declared aliases
      (`/api/v1/seller-check` → `/api/v1/verify-seller`, `/api/v1/trading-signals` → `/api/v1/signal`, …).
      Their guide's rule is right in both halves — an **undeclared** alias is rejected, a **declared** one is
      the same product — and today a payment made through an alias would not be found under the canonical
      path.* **Fix: canonicalise declared aliases before storing and before looking up, keep rejecting
      everything undeclared.**
    - **Two smaller declarations, kept as declarations rather than fixed silently:** *the store key omits the
      **network** (`(tx_hash, endpoint)`, with the network on the payment row), and **a store failure does not
      block a delivery** — *we serve the product and log loudly, because the payment has settled and refusing
      would turn a storage fault into a lost sale; the honest cost is that a later retrieval answers
      "nothing stored", which is true.* **Both are printed in the marked guide where a reader can disagree
      with them.**
    - **AND THE PUBLISHED SUITE SIZE IS THE ONE THING CI STILL REFUSES — diagnosed 01.01.2027, not yet
      fixed.** *Three commits went red on `test_readme_test_count_agrees_with_the_suite_and_with_validation`,
      and the working tree passes it: README's two mentions are equal and both match `/validation`.* **The
      failing half is the third assertion — `stated >= collected` — so CI is COLLECTING MORE TESTS THAN THE
      PUBLISHED NUMBER.** *Why: the number is derived locally by `scripts/bump_suite_count.py`, whose
      `collect()` runs `pytest --collect-only -q` in THIS environment, while CI installs
      `requirements-dev.txt` and runs the same command with every dependency present.* **A test file that
      cannot import here is not collected here and is collected there** — *which is the environment, not the
      code, and it means the published number is a property of the machine that derived it.*
      **The fix, and it is a fix rather than a tolerance:** *the number has to be derived where the full
      dependency set exists — install `requirements-dev.txt` before bumping (the honest local repair), or let
      CI be the writer and the repository the record.* **What must not happen is a guard loosened so a
      disagreeing number passes: the number is checkable by a stranger, which is the only reason it is
      published at all.** *Verified on the way: README at `d8fcf87` and at `main` both read tree=2432 and
      bullet=2432, so the two public mentions were in step and the drift is purely local-vs-CI collection.*
    - **AND THE COUNTER IS NOT WHAT FAILS — proved 02.01.2027 with the instrument built the night before.**
      *The warning added on 01.01 prints both numbers on every run; on two consecutive failing runs it said
      `tests collected in CI: 2432 — README publishes: 2432`, and `/validation` serves 2432 from the same
      constant.* **The three surfaces the counter test compares are equal, so that test passes and something
      else exits 1 without printing a single `FAILED`/`ERROR` line** — *the "failure with no name" this
      repository has recorded before, and the reason a bare `Process completed with exit code 1` is worth
      nothing.* **So the annotate step now prints the last 25 lines of the suite output as annotations:** *the
      next red run names itself instead of sending the reader to a job log that needs admin rights, which is
      the same defect as a failure recorded in a field nobody reads.*
      **What this closes and what it does not:** *the published number is correct and needs no change; the
      unnamed CI crash is now one run away from being named.*
    - **AND TWO TEST-ONLY SWITCHES ARE NOW OURS TO BUILD, because the run needs them and no outside clock can
      place a restart inside a request:** *one that pauses an agreed test request **just after the downstream
      effect** and one that pauses it **just after settlement and before the effect**, armed by us, disabled
      after the run, with our readiness times recorded beside the not-ready responses they observe.* **Their
      check 2 and checks 6–7 cannot be performed without them, and their guide says so plainly.**
    - **THE RUN IS CANCELLED AND THE BALL IS OURS, 01.01.2027 21:12.** *Sipiteno withdrew the 2 January 10:00
      UTC session in his own words — he would rather hand us a report we can attach to the recovery contract
      "without worrying about what a reader might find" — and moved the whole thing behind **five** things
      rather than four:* **G1–G4, both pause switches, and one more that this exchange produced:**
      **A TEST RECORD WHOSE SETTLEMENT DATE IS OLDER THAN THIRTY DAYS**, *because the thirty-day boundary of
      check 8 cannot be reached on the live service and he cannot move our clock from outside. Their guide
      offers exactly that alternative and it is now a deliverable: a seeded settlement old enough that
      retrieval must answer `response_expired`.*
      **The schedule is settled: any day from 18:00 UTC, one hour apart, the same sequence** — *which is
      20:00 Sofia, the only window the owner has* — **and he confirms the same afternoon once we name the
      day.** **And the report will list our three declared differences as declared options rather than as
      findings: the missing network in the store key, serving the answer when the store fails, and keeping the
      payer address.** *That last one is the sentence to re-read before the run: a declared difference that
      appears in an external report as a choice is worth more than one we quietly keep.*
    - **What he asked for at the end, and it is one line:** *"when the four gaps, both switches and that test
      record are ready, will you send me a single line to confirm it?"* **The answer is yes, and the answer is
      the only thing owed — so the letter back is one short paragraph and nothing else.** *No run is proposed,
      no date is named until the five things exist.*

50. **THE FULL SWEEP — inbox, promotions, spam and GitHub, 01.01.2027: what was hiding where.** *The owner's
    instruction, in English: "read all the mail together with the promotions, with the spam and with GitHub,
    so that we have no surprises."* **Four things were hiding, and one of them was in our own tooling.**
    - **HANDORA IS UNBLOCKED, AND WE SAT ON THE ANSWER FOR FOUR DAYS.** *Our issue #15 has their reply of
      28.12.2026, and it removes the blocker we thought we had: **we do not need to own a domain** — the claim
      file goes at `/.well-known/a2a-marketplace-claim.txt` **on the host that serves the endpoint**, so the
      `onrender.com` address is enough; **listing is free** (no fee, no payment, no wallet signature); buyers
      who come through Handora's router pay Handora, **and Handora pays us our full price**.* **So the work is
      two steps and they are different people's:** *the owner registers at `gethandora.com/sell/x402`, and the
      claim file is a free route on our side.* *Their links needed "www" in front, which is why the first
      attempt looked broken.*
    - **THE x402 FOUNDATION THREAD HAD AN UNANSWERED OFFER, AND WE HAD THE ONE THING WORTH SAYING.** *In
      `x402-foundation/x402#4127` (98 comments, the Measurement & Trust workstream we are party to),
      `DSHCorrectover` posted a status check on 31.12: the `verifier_absent` schema section has been sitting in
      thread-only form since 26.11, and they offer to submit it as a PR — asking whether to land it now or with
      draft-4.* **Not our call, and we said so — but we implemented exactly that distinction in production this
      week**, *so comment `8289182196` contributes the evidence: `not_computed` ("we hold nothing" is a
      statement about us, never a zero about the address) and `partial` with `figures_are: floors`, the lesson
      that the state must be a **field the parser reads** rather than a paragraph, and the one review point
      worth insisting on — **a verifier must not be able to report `absent` as a pass**, or the honest node and
      the silent node look the same again.*
    - **THE SPAM FOLDER HELD ONE PERSON-LOOKING LETTER, AND IT IS A PITCH RATHER THAN A COUNTERPARTY.** *Ravi
      Kumar Rai, 31.12.2026, "IntentProof v1.0" — an MIT pre-signing firewall and receipt spec that names our
      own GitHub work, with an attached "Enterprise Security Brief" and a **20% recurring USDC partner
      programme**.* **Recorded so that a future reader does not mistake a referral fee for revenue**: *a cold
      affiliate pitch with a PDF is not a party we are in correspondence with, and no reply is owed.*
    - **AND OUR OWN READER OF THAT FOLDER WAS BROKEN.** *`scripts/read_spam.py` opened IMAP on `.env`'s
      `SMTP_HOST` (`smtp.gmail.com`) and died with `socket.gaierror: getaddrinfo failed` — so the one script
      whose entire purpose is to look where nobody looks could not open the folder at all.* **Fixed: it reads
      `IMAP_HOST`, defaulting to `imap.gmail.com`, and it found the pitch above on its first successful run.**
      *The same defect class as everything else in this file: **the failure was inside the tool, and the
      reports it printed on the days it worked were worth nothing on the days it could not run.***
    - **The other findings, listed so nothing is left implicit:** *two bounces, both for
      `contact@pharoscortex.com` (the exact address read from the bounce — **the `pharosortex.com` in my own
      note was wrong and the reminder is corrected**), still `421 4.4.2 failed temporarily` on the third
      attempt; 63 messages in 24 hours of which 32 are bulk and none needs an answer; our issue #16 was last
      spoken in by us, so nothing is owed there; and the Render receipt is a receipt.*

51. **THE FUNNEL HAS A COLUMN THAT NOBODY CAN EXPLAIN, AND THE OWNER FOUND IT BY LOOKING AT HIS OWN DASHBOARD.**
    *`/dashboard`'s 402 table prints per route: how many challenges were answered, how many became a paid
    attempt, and a third figure — **"not accounted for"**.* **Measured on the live dashboard
    by the owner, 02.01.2027 07:43:** *`/api/stats` 66 attempts and **38 unaccounted**; `/api/sales` 44 and
    **2**; `/api/bot-status` 33 and **1**; `/api/arb/opportunities`, `/api/v1/*` likewise carry a non-zero
    column.*
    - **WHY IT MATTERS MORE THAN IT LOOKS.** *The funnel exists to answer one question — where do the 402s go —
      and a third of the biggest route's attempts are currently in a bucket with no name.* **That is the
      project's own recurring defect wearing the dashboard's clothes: a number in a column nobody reads is
      indistinguishable from a number that is right.** *38 is not a rounding error; it is a third of
      `/api/stats`.*
    - **What it is NOT:** *it is not the nine settled-never-delivered rows (those are 9 and are named), and it
      is not the paid conversions (which are 0 and named as such).* **It is attempts recorded in the request
      log against a 402 that the guard ledger never saw as either a payment or a refusal** — *which is a
      measurement gap between two records of the same event, i.e. the same class as the "ON CHAIN, NOT IN OUR
      LEDGER" row in the joint note, one surface over.*
    - **THE NEXT STEP IS A NAME, NOT A FIX:** *read the query behind that column, find the three cases it can
      be — an unidentified payer, a request that never carried a proof, a challenge whose row was purged at
      thirty days — and print the cause beside the count the way `cannot_claim` prints the limits of a
      payout.* **Until then the funnel's third column is a number the owner can see and nobody can explain,
      which is worse than not printing it.**

28. **A batched rail is the measurement risk nobody is watching, and its own article is the evidence.**
    *Toll (`gettoll.fun`, Solana) puts a price on a link with the same 402, and its design is different in one
    way that matters to every public number in this ecosystem: **one Solana transaction buys up to 100,000
    calls, "the chain settles once, and every call after that only moves a counter".** Their live offer was
    read unpaid — `GET /x/clean-board` → `{"usd":0.005,"calls":1,"pay":{"to":"6Er4…","SOL":{"seller":"81249",
    "fee":"1659"},"USDC":{"seller":"4900","fee":"100"},"memo":"toll:clean-board:<sha256 of secret>:1"}}` —
    and the memo carries the call count.* **So a seller settling through a batched rail could take a hundred
    thousand calls and appear in every chain-based census as ONE payment:** *x402apis's 1.5M payments and
    $64,972 last week, Autonomo's 6.6M calls in 30 days, 402index's endpoint counts — all transfer counts,
    none of them able to see the counter.* **The totals would not look broken; they would be lower than the
    truth and nobody would know which rails to exclude.** *The fix they already hold: the memo names the call
    count, so a receipt could publish the real figure and let a census correct itself.* **Two more findings,
    both recorded and one of them theirs already:** *their give-back rule covers "the seller is down, too
    slow, or answers with an error", which is NOT delivery — an empty 200 keeps the call, and we publish that
    end (224 settled / 215 delivered / 9 never delivered) as the shape a counter could record in one field;
    and their discovered pump.fun hole — creator fees pushed to a seller inside a transaction carrying a Toll
    memo, so the balance rises with the seller's own money — is **the same rule three independent builders
    reached for inside one week** (their hole, x402apis's seller-funded probe, AgenticRouter's
    `payers30d`), which makes it look like a property of the mechanism.* **And a defect of their own host:**
    *every path tried — `/contact`, `/about`, `/api`, `/robots.txt`, `/.well-known/security.txt` — answers
    **200 with the same 1,147-byte app shell**, so there is no contact address and no `robots.txt` either;
    that is why the reply is drafted as **§DC** for the owner's X account rather than emailed* → #187.
29. **Our own dashboard has been showing 53 lost sales, 38 of them on one route, and nobody had looked.**
    *The owner sent a screenshot of `/dashboard`, and the red number in its funnel is `settle_failed`: by the
    dashboard's own definition, **"a valid signature that we did not book — a LOST SALE, our fault."** Read
    from the live dashboard data (30.12.2026):* **`/api/stats` — `challenges_total 19379`,
    `presented_total 66`, `rejected_total 9`, `settle_failed_total 38`, `settled_total 19`, `paid_total 10`**,
    *and the arithmetic reconciles exactly: 9 + 38 + 19 = 66, so every presented credential is accounted for
    somewhere.* **That is 58% of the times somebody showed us a valid payment on our cheapest route, and we
    failed to settle it.** *Across all thirteen routes the red total is ~53 (`/api/v1/whaleflow` 4,
    `/api/sales` 2, `/api/onchain-sales` 2, and singles elsewhere).*
    **WHAT IT DOES NOT MEAN, and this matters before anyone panics: a failed settlement moves no money.**
    *Our rail verifies, then settles, then serves — so a buyer whose settle failed was refused and kept their
    USDC. They lost nothing; **we lost the sale**, which is exactly how the dashboard words it.*
    **AND IT IS HISTORICAL, NOT CURRENT: `settle_failed_today` is 0 on every route**, so the present rail is
    clean and these are the November–December incidents (the 01.12 replay fault, the cold-start refusals, the
    facilitator fallbacks).
    **The two other things the same screen shows, both recorded rather than fixed:** *the crawler flood is
    enormous — **135,640 challenges on `/mcp`**, 19,379 on `/api/stats`, 27,325 on `/api/v1/whaleflow` — with
    `abandoned_total` equal to `challenges_total` on most routes, i.e. **the overwhelming majority never
    present a payment at all**; and every one of those gets our full challenge, whose header is up to 8,580
    characters on the dearest routes (item 24).* **What we pay for that is bandwidth, and Render's 5 GB
    Hobby limit was already reached once, on 24.12.** *First task after item 24: decide whether a crawler
    gets a cheaper challenge — the amount, asset, network and payTo, without the Bazaar extension.* → #188.
30. **An unsolicited "career opportunity" arrived in spam, and the owner moved it to the inbox — measured,
    and the risk is in the SECOND message rather than the first.** *`info@yugabound.com`, subject
    "Invitation to Join YugaBound", 30.12 09:18Z, a Web3/NFT/metaverse recruiting pitch.* **What was measured
    rather than assumed:** *SPF **pass** and DKIM **pass** (`header.s=hostingermail-a`, Hostinger IP
    23.83.217.22), `Return-Path` the same as `From:`, no `Reply-To` trick — **so it is authenticated to a real
    domain and is not a spoofed message**; `www.yugabound.com` answers 200 with a real 20 KB template agency
    site ("Blockchain Engineering"); and `career.yugabound.com` answers 200 with a **533-byte React shell**
    titled "**YugaBounds** | Hiring Portal" — the plural the domain and the letter do not use — whose HTML
    carries nothing but the app bundle.* **And the letter asks for nothing: no documents, no money, no
    interview link beyond that empty portal.** *Which is the whole point: this is the opening move of the
    unsolicited-recruiter family, and the request — documents, an advance fee for equipment or training, or a
    "task" job that needs a deposit — arrives in the second or third message.* **Recorded because the owner
    moved it out of `[Gmail]/Spam` into the inbox, and the honest position is: not proven fraudulent, and
    nothing to reply to; do not register, and treat any later request for identity documents, money, or a
    wallet action as the moment the family identifies itself.** *Its targeting is explained by our own public
    footprint — the address appears in commits, registry entries and a dozen directories, and the work itself
    looks like a Web3 engineer's.* → #189.

---

## DEFERRED BY DECISION — recorded so nobody restarts them by accident

* **The buyer-agent work** — written, deliberately not started, owner said wait → #163.
* **Foresight revival** — written, deliberately not started, patents deferred until a free EPO key → #164.
* **The ACP marketplace worker** — the decision is *do not build*; three questions stay open → #149.
* **402reviews seeding** — deferred, and the arithmetic decides it once the direction of payment is read
  → #45, C2.
* **The Olas Mech** — deferred with numbers on 25.11 → #107.
* **Obols** — the trial note of 18.12 needs one line: kept or dropped → #13.

---

## THE OWNER'S LIST — every task that needs his hands, and nowhere else

**These are handovers, not table rows.**

### 1. Credentials he has to rotate or mint

* **The production Base RPC key — published in this public repository on 04.12 in `84b44e8`.**
  *Removal does not un-publish it and only rotation fixes it.* → #38, C1. **The contradiction is that
  `OWNER_STEPS.md` records him deferring this on 09.12 and calling the severity exaggerated; both files
  are right about different days, and one of them has to be overwritten.** *Worst case is somebody reading
  Base through our quota: it cannot sign, move funds, reach Render or touch `payTo`.*
* **A GitLab `read_api` token** so the second pipeline can be read instead of believed → #39, #175.
* **`DATABASE_URL` as a GitHub repository secret**, or the daily incidents job cannot check anything →
  #40.
* **The four retired secrets on the private `foresight-oracle`** → #41.
* **A domain, about $10.** *It blocks three things: the `_x402-payto` DNS discussion, a corporate address,
  and a name that is ours rather than a subdomain of Render's* → #42, C21.
* **Delete `GLM_API_KEY` / `OPENROUTER_API_KEY` from Render** — *nothing reads them since 28.12, and
  `ROLLING_10_DAYS.md:914` still asks him to top one up* → #65, C16.
* **A CoinGecko demo key** → #134. **The Explee key** — *and it is NOT one paste: `/signup` and `/login`
  are 404 and the free credits need a card* → #46, C17. **The owner's model key for OpenBot/AgentCore**
  → #162.

### 2. Money and distribution — his browser session, not a decision

* **Glama §CK2 — one paste**, and the description edit from three tools to the live count → #29, #52.
* **The AI Lounge launch form — free until 31.12.2026** → #55. **And the member product, stars and
  biography** → #54.
* **Four X posts** — `@aiagentsarchive`, an `@x402` reply, the Base post, the Stripe post. *Written,
  unposted, and the figures perish daily* → #43. **The `@xpayllc` reply** → #58. **The Reddit replies**
  → #59. **The `@notorious_d_e_v` reply** → #60.
* **Three Discord messages** (Glama support, PayAI `#general`, Coinbase `#help`) → #57.
* **The `x402#4127` comment** — *and the file that says this session cannot post is stale; the classic
  token can* → #36, C5.
* **The reply to `axveritasprotocol` on PR #4508** → #64.
* **The CipherHouse reply, with three corrections and one promise** → #61, #101.
* **The PayAI offer letter** → #62. **The four repository clicks** (invite → private → private → delete;
  order matters for the first two) → #67. **The Serverdex claim** → #147.
* **Book Base office hours, and put the three questions to them** → #56, #63.
* **The credit applications** — Microsoft stopped at "no subscription"; AWS and Google are open → #44.
  **And the grant applications** → #161.
* **The GitLab weekly pipeline schedule (`0 6 * * 1`)** → #53. **The Foresight weekly schedule, which has
  never fired** → #66, C15.
* **Decide the paid channels: mcpmarket $69, CDP Bazaar $0.25** → #133. **The x402-trust badge on
  `/validation`** → #132. **`KRISTO_FREE_TIER_LIMIT` = 0 or 1 in production** — *it affects every public
  claim* → #129. **The second worktree `.kilo/worktrees/believed-dancer`** → #131. **TASK.md's two owner
  decisions** → #139. **Base Batches** → #108.

### 3. Dated, so a note becomes an alarm

* **05.01.2027 — the revenue statement, both ways, with Sipiteno** → #3, #4.
* **07.01.2027 — the AI Lounge Pro trial decision** → #48.
* **08.01.2027 — x402's North America 2027 early registration closes** ($299; the event 8–9 February, San
  Francisco). *$299 is ~85× everything this service has ever earned, and the only thing that makes it
  worth it is one paying stranger in the room* → #49.
* **20.01.2027 — two things on one day.** *The January census snapshot is due* → #50, **and it is the date
  of the one measure** → #51.
* **20th of each month — take the census snapshot** → #19.

---

## CLOSED ELSEWHERE — the citing document is the only work left

**These were finished and the documents that still carry them were not updated. The item is therefore
not the work — the item is the stale copy, because a reader who follows it re-does something that is
already done, and this project has already paid for that mistake once.** *Kept as rows rather than
deleted, so the record of the fixing is the record of the fix.*

* **The `$25` census-delta route was built** — `README.md:108` prices it live → #94.
* **PayAPI's listing price was fixed** (24–26.11) → #135.
* **The MCP Registry submission was completed** (6.3.2 published) → #137.
* **The x402-list.com description teaching `X-Payment` was corrected and verified** → #176.
* **The npm client 1.0.1 was published** — the live version is 1.1.2 → #177.
* **`/launch` reads its prices from `PLAN_PRICES`** → #178.
* **The IndexNow key is live** — 11 resources submitted, 0 errors → #179.
* **The x402-list channel's validity was renewed** on 03.11 rather than lost → #167.
* **`docs/OPEN_TASKS.md` itself was rebuilt** on 28.12 → #104.
* **Redzad was answered** on 28.12 → #11. **The payer labels were re-measured** on 29.12 → #47.

## Waiting on a third party (nothing to do but watch)

| task | filed | waits on | tag |
|---|---|---|---|
| **Argus Lab** — paid pilot declined with the arithmetic; a reciprocal free measurement offered | 09.12 · answered and closed 29.12 | **nothing** — they passed on the unpaid engagement because our data offers *no research objective specific enough for a separate collaboration*, not because of the budget. Door open **only** for due-diligence material if this goes to a funding round, by email to `argus.testlab@gmail.com` | → #6 |
| **Handora** — registration complete, listing live; three questions asked | 19.12 · answered 28.12 | them | → #7 |
| **PayAI `docs#122`** — eight rows on the retired address, and the `?payTo=` case bug | 01.12 | PayAI | → #32 |
| **`x402-foundation/x402` #4508** — a catalogue row is a snapshot of the last settled echo | 18.12 · **MERGED 30.12 14:41:18Z** | **nobody** — the working group accepted it, and the six red checks were never ours | → #35 |
| **`x402 #4127`** — our refusal census was offered as the worked example; the fixture came from somebody else | 10.12 | the working group | → #36 |
| **`wg-domain-discovery` #19** — the method gap, with their ingest-side argument unanswered | 25.11 | **us** | → #12 |
| **Lumière PayCheck** — our paid-test queue answers `why: "paused"`; a passed test is the difference between their C and an A | 02.12 | their queue | → #37 |
| **Xona** — whether x402 services on Base are planned | — | Xona | → #80 |
| **Agent Economy Report** — 25 rows reconciled, a payment we lost found | 01.12 | them | → #111 |
| **CDP `coinbase/cdp-sdk#881`** — Bazaar delisting | 01.12 | Coinbase | → #112 |
| **x402 Micro-Grant #3719** ($3,000) | 07.10 | them | → #150 |
| **PulseFeed/x402 #3** | 31.07 | them | → #153 |
| **x402scan listing #1270** | 08.10 | them | → #154 |
| **OMA3** — one question to re-ask without the jargon | 01.12 | them | → #157 |
| **MOI / Sarva Labs** — the SDK and requirement format for one route | 18.11 | them | → #170 |
| **BlockRun** — an integration agreement | — | them | → #136 |
| **The Chinese outreach (`hezuo@mail.wang.market`)** | — | them | → #148 |
| **Anansi Haven · Agent Economy · Hosannaith · Plainsight · Stabledrop · Token Kiosk** | — | nothing | — |
| **Sipiteno / Matthew Brace — the joint note, with their v3 column pending** | 19.12 | their numbers; the draft is written and waiting | → #5 |

## Dated

| when | what | tag |
|---|---|---|
| **29.12** 2026 | the payer labels expire — **met today** | → #47 |
| **31.12** 2026 | AI Lounge launch is free until this date, then part of Pro; **and the Blockchain IQ winners are announced** | → #55, #158 |
| **05.01** 2027 | the Sipiteno revenue statement, both ways | → #3, #4 |
| **07.01** 2027 | the AI Lounge Pro trial decision | → #48 |
| **08.01** 2027 | x402 North America 2027 early registration closes | → #49 |
| **20.01** 2027 | the January census snapshot, and the one measure | → #50, #51 |
| **20.01**, every month | take the census snapshot | → #19 |

## Open questions with no owner yet

| question | what would close it | tag |
|---|---|---|
| **The manifest named 12 of 21 charged paths and nothing noticed for a month.** *What else publishes a catalogue count that no test derives?* | a sweep that compares every published machine surface against `X402_PAID_ENDPOINTS`; the answer is whether the sweep should be a test | → #21 |
| **The MCP manifest is free, the Registry's block is capped at 4,096 bytes, and the `tools` array is full at eight tools.** *Two measurements are on file and they disagree by date, not by fact: **4,709 bytes, 613 over, on 18.12** (`test_mcp_sse_transport.py`) and **65 bytes over on 28.12** (`OPEN_TASKS`, after the prose was trimmed). The current value is whatever `tests/test_server_json_registry_limits.py` measures — quote it rather than either memory* | the trim that fits a ninth row, or the decision that eight is the surface and the other five paid routes stay in `/mcp.json`'s `http_endpoints_extra` — *and a paid MCP call that arrives without its `input_schema` is a settlement followed by a 400, which is why it was not rushed* | → #22 |
| **`request_log` aggregates are full scans over ~1.12M rows, and five external settlements carry no route (20% of external revenue unattributable)** | a rollup table; and the path that settles without writing `payment_guards.endpoint` | → #23 |
| **A hanging store makes every `/health` probe pay the full read budget** | cache the FAILURE too, with a short TTL | → #24 |
| **The bulk/person split is still a heuristic, and the 29.12 fix only marks what it can see.** *Carl's letter was rescued by a question mark; the same founder writing "Following up on Testbench" is still invisible* | a signal that does not depend on punctuation — **or the honest admission that the bulk list has to be READ rather than skimmed** | → #25 |
| **The CDP fallback has never been seen carrying live traffic.** *Four incident windows, all UNEXERCISED* | a paid call during an incident | → #26 |
| **Three different tests have each failed in a full run and passed in isolation — so this is a property of the suite, not of three tests** | the common factor, named before the next green run is believed | → #28 |
| **`e3ba` reads `human` now: 3 receivers / 3 transfers / 0.022 USDC.** *If it pays us again inside a window where it still reads human, the settlement belongs in `external` and the published external figure moves* | the decision, with the number attached, taken deliberately — not by a rename | → #98 |
| **The dashboard's `/mcp` row says 89,280 paid calls with zero presented and zero settled, while its own summary says 203 / 2.618 / 10** | find which field is mislabelled | → #23, C22 |
| **Three items said "owed a reply" while the reply was already in the Sent folder** — Sipiteno, Redzad and Ernest, all sent or posted on 28.12, and the third was found only by reading `[Gmail]/Enviados` | **a check that reads the Sent folder before the list is allowed to say "owed"** — or the honest rule that a send is recorded where the send happens. *The mailbox knows and the tracker guesses, which is the same defect as a zero reported as a fact* | → #1, #3, #11 |

## The strategic question, which is the owner's

**Measured 29.12.2026: 17 paying strangers, 55 settlements, $0.501 of external revenue lifetime — and it
moved twice inside two days.** *The same two endpoints read 16 / 53 / $0.491 at 10:18Z on 28.12.* **The
market's median sale is twenty-one cents.** **That is not a defect in execution — it is the ceiling of the
inbound channel**, and no amount of seller-side polish moves it.

**The one measure, and it has a date: one payment from an address that is not ours, for something
expensive, by 20.01.2027.** *Everything in this file is either owed to a person, or it is the catalogue
being made countable, or it is a handover. None of it is a plan to be discovered later.*

**And the field is still filling up on one side only.** Three teams build the money side (Stabledrop,
x402r, zauth); Plainsight sells demand data from the buyer side; `x402apis` now publishes a "real payers,
bots removed" figure weekly. **Nobody is building the delivery side** — whether a call that settled
actually returned anything, published as a comparable fact. *That is the lane, and it is the one thing
here nobody else is standing in.*
