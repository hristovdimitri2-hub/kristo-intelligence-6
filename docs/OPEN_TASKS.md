# Open tasks

**The single list, in the order they are done.** Everything still open, who owns it, and what it
waits on. `HANDOVER.md` is the record of what happened; `NEXT_ACTIONS.md` is the full work list.
**This file is what is still owed** — a closed item is removed rather than struck through, and its
history lives in `HANDOVER.md`. It is meant to be read in a minute, so it is rebuilt from the
current state rather than appended to.

**This file is the STATE; `HANDOVER.md` is the HISTORY. Where they disagree, this file is right** —
so it is the first thing touched when a task closes, and `HANDOVER.md` afterwards.

**There is one project and one list.** A finding that is not in this file or in `HANDOVER.md` is not
a finding this project can act on — it is a claim from somewhere else, and reconciling two pictures
cost more time on 03.12.2026 than any defect that day.

Last rebuilt: **2026-12-17.** Last *amended*: **2026-12-28** — *see the block immediately below, which is
the honest form of what this file says about itself.*

---

## ⚠ THIS FILE HAS NOT BEEN REBUILT SINCE 17.12, AND ITS OWN RULE SAYS THAT IS THE WORST FAILURE

**The header above used to carry only the rebuild date, and the paragraph twelve lines up records the
last time that went wrong:** *"the line above used to say 03.12 while the file already carried 05.12,
06.12 and 07.12 work. Found on 08.12.2026 by an external reader, in a review whose first finding was
that **this file lies about its own freshness.** A state file with a stale date is worse than no date."*

**Ten days have passed and it has happened again.** *A proper rebuild means reading `HANDOVER.md`,
`NEXT_ACTIONS.md` and every session record since the 17th, and doing that badly is worse than not doing
it.* **So the date above now carries both figures rather than one, and the items that are new since the
17th are listed here instead of being silently absent from the tiers below.**

### New since 17.12, and not yet folded into the tiers

**CLOSED, and removed from the list rather than struck through:**

- **Foresight's weekly job had never completed a run** — three stacked defects: a non-idempotent
  `ThreadStore.create`, a `state` push built on `main`, and a summary that never printed `degraded`.
  *Closed 24.12.*
- **The dashboard looked empty for four reports** — the stylesheet's `.app` flex parent was missing, so
  everything sat below the fold. *Closed 24.12.*
- **The dashboard served stale scripts** — no version on the asset URL. *Closed 24.12.*
- **The free forecasts were published and unannounced** — now in `llms.txt`, the OpenAPI document, and
  a post. *Closed 25.12.*
- **`verify-seller` had no digest**, so checking us needed trust *and* an RPC. *Closed 27.12.*
- **The calibration scored a revised probability** rather than the one the claim was made with.
  *Closed 26.12.*
- **The baseline and the horizon spread were undefined**, so the first score was a year away and
  unjudgeable. *Closed 27.12.*
- **Two CI jobs red on a green local run** — the count writer touches three files and two were staged.
  *Closed 27.12.*

**OPEN, and new:**

1. **The owner's four GitHub secrets on `foresight-oracle`** — *set 24.12; the next weekly run proves
   them.* **The four LLM stages still report `failed: 20`, and the first error's own words are now
   printed in the summary rather than only in a log.**
2. **A domain.** *About $10, and it now blocks three separate things:* the `_x402-payto` DNS discussion
   we were invited into, a corporate address Microsoft recommends, and a name that is ours rather than a
   subdomain of Render's.
3. **The credit applications** — *Microsoft reached the form and stopped at "no subscription"; AWS and
   Google are open.* **The application text is written and waiting in the 25.12 session record.**
4. **The AI Lounge Pro trial decision — 7 January.** *Two reminders are set.*
5. **`OPEN_TASKS.md` itself, rebuilt properly.** *This block is a stopgap and it should be deleted when
   that happens.*
6. **The event-driven agent Romans Sereda proposed** — *the script raises an event on a mismatch, the
   event wakes a worker, the worker assembles the message, the transaction and the ledger row into one
   page for a human.* **The hooks that gate it now exist (`services/agent_hooks.py`); the queue, the
   worker and the agent do not.** *A session, not an edit.*
7. **The joint note** — *agreed with Sipiteno, waiting on their final numbers.* **Matthew Brace is
   waiting to read it**, and his line is the right policy: *"evidence should determine the timeline,
   not the other way around."*
8. **The 5 January revenue report, both ways, with Sipiteno** — *they send every attributed call; we
   send whether each returned a usable answer.* **The number we owe them is the delivery half, and we
   already know it: 6 settled calls never delivered, one of them a real customer.**
9. **SkyNet-Sentry** — *the IAWN path is found: 96 signatories, a named coordinator for small
   observatories (Michal Zolnowski, 6ROADS), a live 3I/ATLAS campaign, and an entry requirement of an
   MPC observatory code.* **The first step is one real telescope, not marketing** — *and the name
   collides with JPL's Sentry, which should change.*
10. **The dashboard's navigation.** *The owner asked for a BaseScan-like layout and then said to leave
    it because it is a lot of work.* **The small version — section links and collapsed long tables — is
    about two hours and gives most of the effect.** *Not started, not urgent.*

---

## READ THIS FIRST — the order of work, and why it is in this order

**Ordered 08.12.2026.** The table below is the full list; this is the ORDER, because a list without
an order is how four days of correct measurement produced no buyer. An external reviewer named the
failure exactly: *"the exit — sell something — is the only task that does not appear in the list."*
**So selling is tier 1 and measurement is tier 4, and the tiers are not a preference.**

### TIER 1 — the owner's hands. Nothing moves until these move.

0. **ROTATE THE RENDER API KEY — it was photographed on 09.12 at 20:30**, in the `Secret` field of
   GitHub's *New secret* form, and sent as a screenshot. **It is the highest-privilege credential here**
   (services, environment variables, deploys), and the photograph is not revocable. Render →
   Account Settings → API Keys → create a new key → delete the old one → **then update the GitHub
   secret `RENDER_API_KEY` with the new value**, or the daily alarm returns to CANNOT CHECK. *Second
   credential this week seen where it does not belong; the first was committed on 04.12.*

1. **Rotate the production Base RPC key.** A credential is public in this repository's history and
   rotation is the only remedy. **Four days.**
2. **402reviews seeding.** *The only path to revenue that exists today*, it needs nothing but a
   signed-in session, the domain is already claimed, and **it pays more than everything the market
   has paid us in total.** **All five of the findings he handed us are now fixed — the last two
   (both description defects) on 09.12** — so the run is the re-test he already offered as well as
   the revenue.
3. **The three credentials that let a session SEE** — the GitLab `read_api` token, **the
   `RENDER_API_KEY` GitHub secret** (*corrected 09.12: the list said `DATABASE_URL`, and that was the
   wrong credential for the wrong mechanism — the SELECT runs inside a Render one-off job, so the
   runner needs the Render key, which `build_demand_census._key()` now reads from the environment
   first*), and the Composio GitHub link. *Every CI notification this week has carried a failure
   nobody can read, and on 09.12 one of them was read: the `incidents` job in `label-windows.yml`
   was red every day since 07.12 for a missing credential, while its contract says a red run means
   an incident cost us a settlement.*
4. **SealKeeper, and it is now TWO clicks, both measured on the dashboard 09.12 19:47.**
   **(a) x402 record: `Confirm wallet`** — the five banners are one change seen five times, *"payTo
   0xd4cd…d08f → 0xb4fc…c844, seen 16–17 Nov"*. **That is our move from the retired receiver to the
   bound one, and the confirmation was never given.** *"This is not mine" would be wrong.*
   **(b) MCP record: the remaining `Confirm change +1`** — one of the two definition changes is already
   confirmed, and its Bronze now reads *"No definition change on hold · None waiting"*.
   **Then nothing:** both records are **one check short of Bronze (24 of 25)**, which their own probe
   schedule fills. **And the public page never shows the payTo** — measured: zero occurrences of
   `payTo`/`d4cd`/`b4fc` — so nobody is being pointed at the retired wallet.
   *Same event as 26.11, where the durable half (bump `SERVICE_VERSION` so a tool change is announced
   instead of Silent) was named and recorded as a decision not taken.*

### TIER 2 — closed 09.12.2026, and what is left of it is not ours

4. **`verify-seller` — the speed was fixed 08.12 and the floor was fixed 09.12.** The ~12 s was a
   `time.sleep(0.15)` after each of 61 chunks, replaced by bounded concurrency. **The floor is now a
   value: `figures_are` at the top of the report and `counts_are_floors` inside `payer_analysis`,
   from one function, stamped at serve time so a cached report cannot be replayed without it** —
   because the old verdict already said *"these figures are a floor"* and a buyer could still read
   every number without meeting the sentence. **Nothing here is left to do. The exit is the re-test
   402reviews has already offered, and their seeding pays per call.**

### TIER 2b — THE BUYER'S POSITION, opened 17.12.2026, and it outranks the product work

**The owner's instruction of 16.12:** *"I want him, that is us, to become the buyers and to look at what we
are building through a buyer's eyes, not a seller's. We have to invert the logic so that we can discover
our own errors."* **It was done literally: a real wallet, a real balance, five settled calls, $0.021
spent.** *The full account is `docs/BUYER_REPORT.md`; `HANDOVER.md` §58 is the record.* **Five defects,
all measured, none of them visible from inside** — and the first three are cheap to fix and are on the
path to a first paying stranger.

**STATUS 17.12.2026, LATER THE SAME DAY — items 5, 6, 8 and 9 are DONE and item 7 is
CLOSED WITH A NUMBER.** *`HANDOVER.md` §59 is the record; each fix carries a test that was
**proved red before it was trusted.*** **The full detail is in
`docs/TASKS_AFTER_BUYER_AUDIT.md`, which is the live list for this work.**

* **5 — done.** *The four numbers came from three structures and two were never wrong:
  `X402_PRICE_MAP` is the product list (10) and `X402_PATH_ALIASES` the same products
  under a second name (5), giving 15 charged paths. **`docs/INDEX.md` was the defect** —
  it said 8, listed an ALIAS as a product, and omitted the census, endpoint-demand and
  `/mcp`.* `tests/test_the_catalogue_has_one_size.py` holds INDEX equal to the SOURCE.
* **6 — done, and it took two attempts.** *The aliases are published in `aliases[]` on
  **both** well-known paths — which have SEPARATE builders, and the first fix reached
  only one of them.* **The first attempt appended them to `resources[]` and a guard
  refused it: "one product must not appear twice".** *That guard was right and the
  episode is recorded as §59f.* **The two numbers after the deploy are still owed:**
  *Bazaar 3 → 8, and the CDP search baseline of 11 of 20.*
* **7 — closed with a number rather than a fix, which is what it asked for.** *All three
  named hypotheses are refuted: the keep-alive runs (593,419 `/health` rows in 30 days),
  the interval is fine, and **the longest gap with no inbound request in 24 h is 5.31
  seconds** against a ~900 s sleep threshold.* **The 15.56 s was QUEUEING, not startup** —
  *`CoinbaseBazaarDiscovery/1.0` issued 30 requests to `/mcp` inside ~1.5 s, and there is
  one worker.* **The lever is the worker count or a burst limit, not the keep-alive.**
* **8 — done.** *`_payment_rejection_message` leads with the true cause; the test asserts
  **which cause comes first**, not merely that balance is mentioned.* **The status code is
  still 401 and that is recorded rather than changed** — *it moves a contract other
  clients read.*
* **9 — answered.** *"Both charged or neither" was the wrong choice: GET must answer 402
  for Coinbase's validator and POST must answer a tool result because it IS the transport.
  **The defect was that a buyer could not TELL**, so the rule is now in the document.*

5. **STATE THE CATALOGUE SIZE ONCE, and derive every surface from it.** *Measured 17.12: the running
   service charges on **17 paths**; `/.well-known/x402` names **9**; `openapi.json` names **12**;
   `docs/INDEX.md` says **8**; x402 Trust says **23**. **A seller that cannot count its own routes cannot
   be trusted by a buyer who counts.***
6. **PUBLISH THE FIVE ALIASES.** *`X402_PATH_ALIASES` (`main.py:232`) registers five buyer-worded aliases,
   and `main.py:255-278` records that CDP search ranks by the buyer's words, not the path. **Measured
   17.12: 0 of 6 surfaces name any of the five** — not `/.well-known/x402`, not `openapi.json`, not the MCP
   manifest, not the storefront, not the Bazaar, which holds 3 of our 17 paths and all three are
   canonical.* **The winning vocabulary was written and published nowhere a search can read it.**
   **The change is checkable and both numbers already exist:** *Bazaar route count **3 → 8**, and the CDP
   search baseline of **11 of 20 buyer-intent words** already recorded at `main.py:255`.* **The guard,
   stated before the run:** *if the Bazaar count rises and no new external payer appears in the window,
   discovery was never the constraint and the direction changes.*
7. **WARM THE FIRST CALL.** *Measured 17.12: the **first** paid call to `/api/stats` took **15.56 s**;
   three repeats of the same route in the same minute took **2.52–2.74 s**.* **The seller calls it a cold
   container; the buyer calls it the only impression it will get** — *and our Trust row publishes **a 1257
   ms average latency**, so the expectation is set at 1.3 s and delivered at 15.6 s, **a factor of twelve,
   on the first purchase**.* **This adds a fourth reason to the item §56 already blocks on one missing periodic job,
   and it is the only one with a revenue number attached.**
8. **FIX THE REFUSAL WHEN THE BUYER CANNOT PAY.** *Controlled test, wallet short by $0.003485: **HTTP
   401**, `error: invalid_standard_payment`, and a message naming **four** causes — signature,
   amount/receiver, expiry, balance — **with the true one last**; only the machine-readable `reason`
   (`payai:invalid_exact_evm_insufficient_balance`) says which.* **401 means "not authenticated"; the
   truth is "cannot afford", and an agent's retry logic reads the status.** *The string comes from the
   facilitator, but we choose the status and we choose to forward it unedited.*
   **AND `GET /mcp` IS CHARGED $0.005 WHILE `POST /mcp` IS FREE** — *the handshake is free on purpose,
   but the default probe an agent sends first is a GET, and no surface says which method is which.*
9. **PUT THE PRICE BAND IN THE MACHINE-READABLE SPEC**, as `api.nansen.ai` does. *A band on a human
   leaderboard page is not read by the agent doing the buying.*

### TIER 3 — the product, and it is the only number nobody else has published

5. **`x402check` as the free door** — 15 tests in its own repository, and it measured that **24.5% of
   400 endpoints in Coinbase's catalogue cannot be paid as listed.** *It needs nothing from this
   repository and the two do not touch.*
6. **The 30-day criteria, written down BEFORE the thirty days:** 200 free checks from outside
   people, 3 paid, and one paying a second month. **If they are not met, the direction changes** —
   which is the owner's own condition, made checkable.

### TIER 4 — coverage, and this is a fact rather than a plan

7. **Solana.** `@PayAINetwork`'s own numbers, published 08.12: **92% of its 152,900 July payments
   settled on Solana, 6.7% on Base.** `endpoint-demand` reads Base `Transfer` logs. **It therefore
   reads 6.7% of the rail**, and no amount of polishing it changes that. *Not urgent, and not
   ignorable: it is the difference between an instrument that measures the market and one that
   measures a corner of it.*

### TIER 5 — everything else, and it can wait without costing anything

8. The remaining `P0` rows, the Glama description (*now one paste, see `P0.3`*), the ninth MCP tool,
   and the dated items. **Each is real; none of them is on the path to a first paying stranger.**

   **THE NINTH MCP TOOL, ARITHMETIC MEASURED 09.12.2026, and the row's own figure was wrong: not 291
   bytes but 265.** The registry block stands at **3,893 bytes with 203 of headroom** (it was 269 this
   morning and today's two listing fixes cost 66). A ninth row — `get_endpoint_demand`, at **268 bytes**
   with a 190-character description — puts it at **4,161, which is 65 bytes OVER the hard 4,096 limit**,
   so **265 bytes must be trimmed to keep the 200-byte floor**. The trimmable repetition is exact:
   **7 tool descriptions carry a `Read-only; …` lead worth ~150 bytes, 6 of them end with a trailing
   space (6 bytes), and `pricing.note` is 275 bytes** restating the 402 the caller is about to receive.
   A ninth row with an 85-character description weighs ~163, which is the other half of the answer.
   **Not started on purpose:** adding a tool to the MCP surface changes an external product, the tool
   needs an `input_schema` for `url` that the manifest must also declare, and a paid MCP call that
   arrives without it is a settlement followed by a 400 — the shape this project treats as the worst.
   **The next session starts from these numbers, not from the sentence that said 291.**

**AND ONE THING THAT IS NOT A TASK AT ALL.** The mailing list says **the x402 Identity Working Group
meeting of 22.12 is CANCELLED** (today's was not), so the §P1.4 signature-scheme question has one
fewer venue. It is still drafted and still unposted.

**AND THE LINE ABOVE USED TO SAY 03.12 WHILE THE FILE ALREADY CARRIED 05.12, 06.12 AND 07.12 WORK.**
Found on 08.12.2026 by an external reader, in a review whose first finding was that this file lies
about its own freshness. **A state file with a stale date is worse than no date: it is the one
document the project says is right when the two disagree, and it was telling every reader that
nothing had happened for five days.** The date moves with the content now, and the check below keeps
it honest.

---

## In order

| # | what | why it is here | owner |
|---|---|---|---|
| **P0.0d** | **THE PUBLISHED FUNNEL IS RECONCILED, AND THE RULE BEHIND IT WAS WRONG — CLOSED 09.12.2026, measured against production.** Naming the eight canonical routes gave **171,194 / 126** against a published **434,202 / 106,671**, and the gap is now fully accounted for. **(a) The paid-route set included `/mcp`.** Over the published window `/mcp` took **141,557** requests of which **80,796 answered 200** — the JSON-RPC handshake, `tools/list`, initialize — so **99.85% of the published "delivered" figure was protocol answers, not deliveries.** The set the paywall actually charges for is the **eight canonical paths plus the five aliases = 260,613 requests, 125 of them 200**. **(b) The window can no longer be walked:** `request_log` now starts at **2026-11-09T15:47:24Z** and the published window starts **2026-11-03**, so retention deleted 140,873 rows — the old totals are unreproducible rather than merely mistyped. **Republished with both denominators in `docs/SCOREBOARD.md`:** 975,343 requests in the table · 273,974 challenges · 260,613 paid-route requests · **125 delivered** · 15 external settlements → **0.0015% / 0.0058% / 0.0055%**. **The rule for the next measurement: a delivery is a 200 on a route the paywall charges for, and an MCP 200 is a protocol answer — MCP deliveries are counted from `payment_guards.delivered_at`, never from `request_log.status_code`.** The old pair stays beside the new one in the scoreboard rather than being deleted | closed — and the figure Plainsight asked for on 07.12 can now be answered with its denominator | closed |
| **P0.0b** | **Make the card door real — and the premise is measured now, 09.12.2026, because it was wrong.** The row said *"`/api/v1/agents` advertises a checkout for eight ids the store cannot resolve, so every one 404s."* **Read live: `/api/v1/agents` publishes NINE rows and not one of them carries a checkout link at all** (`category, description, endpoint, id, method, name, price_usdc` — that is the whole row), while `integrations/catalog_store.CATALOG_SEED` holds **eight fictional ids** (`whaleflow-radar`, `gas-route-optimizer`, …) with `price_x402`/`price_stripe`, and **`/api/v1/agents/<id>/checkout` resolves only those eight**. So the defect is a **split**, not a 404 storm: **the catalogue sells nine real routes with no card door, and the card door opens onto eight products that do not exist.** *(The one place a checkout link is built from a store product — `main.py:3779`, the playground-limit 402 — is correct, because the product there came from the store.)* **Decision already taken, not a question: the census at $19 one-off, and a 30-day API plan at $29 with a call quota** — because a card sale of a $0.005 call is upside-down against Stripe's fee. **The work is to point the published catalogue at products the store can resolve, and to give those two the recorded prices.** **THE PLAN, 10.12.2026 — Phase 1 only, and the phase boundary is the point.** **Sell the census at $19 and nothing else**, because the $29 plan was decided with *"a call quota"* attached and **no quota is wired to route access**: selling it now would be the "does not match the listing" defect in its purest form, committed deliberately. **Phase 1 (now):** the seed holds the real card product — `demand-census`, `price_stripe = 19.0`, `price_x402` read from `X402_PRICE_MAP` rather than typed — and the published catalogue advertises a checkout **only** for products the store resolves, so no advertised id can 404; tests: every advertised checkout resolves, none of the eight fictional ids remains, and the census's two prices are the measured ones. **Phase 2 (when the quota exists):** the $29 30-day plan, with enforcement wired to the routes *before* it is listed. **Exit criterion:** a buyer with a card can complete a purchase of the census and receive what was promised — verified by driving the checkout route, not by reading the code. **PHASE 1 DONE 10.12.2026, commit 9ae79de, CI green.** The store holds **one** card product, the census, under the route own id, price_stripe = 19.0, price_x402 read from config; the catalogue derives stripe_checkout from the same lookup the checkout route performs, so an advertised link cannot 404; and the seed is checked against the price map **at import**. **The exit criterion was measured, not read:** the new guard drives POST /api/v1/agents/demand-census/checkout with a buyer email and asserts a real  card session opens. **AND A THIRD SURFACE WAS FOUND BY REVIEWING THE FIX RATHER THAN TRUSTING IT:** seed_catalog() is insert-only, so an old deployment still HOLDS the eight fictional rows, and /.well-known/kristo-agent.json reads the store directly -- it now goes through main.published_catalog_products(), which keeps only products that name a route. **What remains: (a)** the  plan (Phase 2, when a quota is enforced), **(b)** the dead rows in every store that ran the old seed -- visible to an operator in /api/admin/catalog-metrics and to nobody else, and deleting them would take their events and entitlements, **(c)** the checkout guard skips itself if the per-IP limiter is already spent in that session, which is honest but is a guard that can decline to run. | the owner approved opening the card door; this is the last thing between him and it | us |
| **P0.0c** | **THE FOUR DEFECTS 402reviews MEASURED AND HANDED US — this is a task list, not a thank-you note.** Joey re-tested our routes one at a time and reported, with numbers: **(1) `/api/v1/verify-seller` takes ~12 s to serve** — **CLOSED 08.12, and the cause was a `time.sleep`.** `pause_seconds` defaulted to **0.15** and the sequential loop slept it after EVERY chunk; a 7-day window on Base is 3,024,000 blocks at 0.2 s per block, which is **61 chunks**, so **61 x 0.15 = 9.15 seconds of pure sleep before any RPC latency at all** — and joey measured the route at ~10 s. *He was measuring a sleep.* **Bounded concurrency replaced it**: `max_in_flight` chunks read at once IS the rate control, wired through `fetch_incoming_transfers` so the route gets it, **default 4**. Every guarantee the sequential loop made is preserved — newest-first queueing, halving a refused range and retrying the newer half first, the wall-clock budget, and the oldest-first result order — and six tests pin it, including one that proves the concurrent path is more than twice as fast over the same work. *The first attempt to verify it ran against the public RPC, which rate-limits, so it measured nothing; the tests use a fake `w3` that records the peak in-flight count.*; **(2) the same route's own verdict says its 7-day window was not read end to end, so its totals are a MINIMUM and not a value** — **STILL OPEN, and the concurrency fix helps it without closing it:** a scan that now finishes inside its budget reads more of the window, and the verdict already reports `complete: false` with the ranges it did not read. **What remains is prominence** — a buyer reading a total must be able to see that it is a FLOOR without parsing `coverage`; **(3) `/api/bot-status` served `last_heartbeat` at 07:02 UTC, five hours before the call** — **CLOSED 08.12**: the field is written only when a Telegram update is HANDLED, so with no bot token it could never advance, and it now travels with what it means, whether the bot is configured, and `service_time` as a real liveness value; **(4) `/api/sales` counted calls that were charged and returned 401 as sales, and its 50-row cap silently turned a 24-hour request into 6 hours** — **CLOSED 08.12**: the response now publishes `history_window` — first, last, hours, rows, bounded — COMPUTED FROM THE ROWS rather than declared, and it separates `gross_sales` from `refunded_sales` and `net_sales` with the refund register in the payload. *“a settlement is money moved, not a delivery”* is the distinction this route was silent about; plus **(5) `/api/v1/whaleflow` lists flash-loan legs as whale moves and leaves Morpho and the zero address unlabelled** — **CLOSED 08.12**: the zero address reads `mint/burn (zero address)` because it is known and is not a party, seven well-known Base contracts are named with a source each, and every row carries `legs_in_this_transaction` so one atomic operation cannot read as several moves. **ALL FIVE ARE NOW DONE**, each pinned by its own tests — **and the closing sentence here said THREE while item (1) above already said CLOSED, which is the drift this file exists to prevent: two halves of one row disagreeing about the same defect.** **(2) CLOSED 09.12: the floor is now a VALUE, not a sentence** — `figures_are` at the top of the report and `counts_are_floors` inside `payer_analysis`, both from one function (`services.seller_audit.figure_status`), stamped at SERVE time as well as build time so a cached report cannot be replayed without it. *The old verdict already said "these figures are a floor"; the defect was that a buyer could read every number without meeting it.* **What remains is not work here: it is the re-test he has already offered.** **The two description defects that were the other half of their "does not match the listing" complaint — `/api/arb/opportunities` selling "net profit" for a figure that deducts gas only, and `/api/v1/signal` selling "one-line reasoning" for a static token description — were CLOSED 09.12.2026** (the estimate now declares itself an upper bound on every surface, the reasoning leads with the measured 24-hour move). *(Their seeding page says up to $1.00 a call, not $0.05 — see §GI.)* **And he has committed to two re-tests: `verify-seller` and `whaleflow` once the fixes are in, and the PulseChain stats whenever we measure them.** | each is a paid route publishing a number that is late, short, or mislabelled; **an exit from this row is a re-test he has already offered** | us |
| **P0.2** | **Examples in `openapi.json` — DONE 05.12.** Measured 04.12: 16 paths and **zero** `example`/`examples`/`requestBody` fields, so the document a buyer reads before paying stated every price and no output. The example already existed in `main._BAZAAR_OUTPUT_EXAMPLES` — served by every `/sample` route and pinned by `tests/test_bazaar_output_example.py` — so the fix was to stop keeping the only copy where the buyer does not read it. `openapi_spec()` injects it in a loop over the served paths; **4 tests**, three of them proved red with the injection disabled. PayAPI charges **$49** for these two fields | closed | us |
| **P0.3** | **Glama — MEASURED 09.12.2026, and it is one UI edit by the owner, not work here.** The API's own record for our connector: `toolCount` **8** (the row's "three tools" is stale — the tools list is current and carries all eight with today's text), `qualityScore` **4.5**, and a stored **`description` of 331 characters whose `updatedAt` is 2026-11-03T13:16:53Z** — five weeks old, naming the three original tools and quoting *"$0.005/call"*. **So the defect is real and it is entirely on their side: the tool list refreshes and the description does not.** **And their API cannot be written to — measured, not assumed:** `GET /api/mcp/openapi.json` publishes **nine paths, all GET except one POST to `/v1/telemetry/usage`**, so there is no endpoint that edits a connector. **Our own source is already correct** — live `/llms.txt` (15,597 bytes) says *"the same 9 paid routes"* and carries both $0.005 and $0.25, and `/api/mcp/manifest` has named nine routes since 26.11. **The action is therefore one paste-ready description on the connector page** (drafted in `docs/DRAFTS_for_owner/OWNER_STEPS.md`, Step 6, with the URL), plus optionally a re-score request in their Discord, where our earlier question is still unanswered | 0.2 of a public grade is not the point; **a public page describing a catalogue from three weeks ago is** | owner (paste) — the source is already fixed |
| **P1.1** | **THE FIRST DELIVERABLE OF PATH B: one public endpoint that serves the REFUSAL CLASSIFICATION for a window, in a shape a trust layer can verify independently.** Aggregates, a count per class, the window, and a digest of the input — free, documented in `llms.txt` and OpenAPI with an example response. **Why this and not something else:** it is the path already chosen; it needs no audience, because trust layers read endpoints and not emails; **two third parties have already asked for it** — Plainsight wants the refusal cut and took it as *"our reading, not a published number"*, and KG-NINJA is building a pre-payment gate that needs the same thing; and **the data exists today** — 276,569 challenges over 30 days, classified, with the window stated. **Readiness criterion, written before the work: a URL returning JSON with a window, a count per class and a digest; free; documented in `llms.txt` and OpenAPI with a sample response; and a test that FAILS if the window and the counts do not sum** | **This is the row an external reviewer said did not exist, and he said it is why nothing was finishing: the chosen path named its first step in prose and never defined it as a task.** Task, owner and exit criterion are now in one place | us |
| **P0.5** | **`sales_scan_block` reads 0 while the sales scan demonstrably runs — DECIDED 08.12, and the decision is that it is a WATERMARK and not a dead field.** `sales_scan_ok_at` is fresh (07:18:22Z on 08.12), so the scan works; `sales_scan_block` reads `dashboard_db.get_meta("last_scanned_block")`, and `main.py:1526` uses that same value as the dashboard scan's watermark. **The deployment is SPLIT — web is HTTP-only and the worker is background-only, sharing Postgres** (`main.py:942-955`, recorded 07.11 when `/health` reported `blockchain.ready: false` for fifteen hours while the worker was demonstrably scanning). **So `/health` runs in the WEB process and reads a value the WORKER owns.** The narrow, checkable question that remains: **is the watermark lagging behind the worker, or never written?** *An external reviewer flagged this as "nobody has decided what it means", four days running, and he was right that it needed a decision rather than another look* | if the watermark is never written, the dashboard scan has no lower bound and re-reads from zero — a cost, not an alarm. Read `last_scanned_block` from the store directly and compare it with `last_block_checked` | us |
| **P0.4** | **The skip count moves 2 → 1 with no code change, and the run that showed 2 did not name the test.** Measured 06.12: four full runs reported `1 skipped`, one reported `2 skipped`; the one skip is deliberate (`test_settlement_export.py:219`, "the local ledger has no claims to shape-check"). Three candidate sites for a second skip — `pytest.importorskip("cryptography")` twice in `test_connectors.py`, and the Pillow/icon pair in `test_listing_says_when_to_use.py:213-220` — **and no way to choose between them from one observation.** GitHub CI now runs `pytest -q -rs`, so the next occurrence names itself in a log that already exists instead of becoming an eleven-minute re-run. **MEASURED AGAIN 09.12.2026, and the 06.12 premise was wrong about where the extra skip comes from: two consecutive full runs of the SAME tree gave `1970 passed / 15 skipped` and `1969 passed / 16 skipped`, and an `-rs` run on a 15-skip tree named EVERY deliberate skip — 8 + 6 for the live address check (daily job only) and 1 for `test_settlement_export` — so the sixteenth is not one of them.** **And both of the candidate sites named above are refuted in this environment:** `cryptography` and `PIL` both import, and `test_connectors.py` + `test_listing_says_when_to_use.py` run with **zero** skips. **The four remaining ambient skips, from reading every skip site in the suite, are `test_market_evaluator_markdown.py:121` (live DeFiLlama unreachable — the only NETWORK-dependent one), `test_endpoint_demand_route.py:69/157/169` ("no snapshot is committed yet"), `test_sealkeeper_claim_file.py:54` (no claim token) and `test_x402_client_example.py:86` (node absent).** **A suite that goes green with one fewer test actually run is the shape this project treats as the worst kind of green**, and the network-dependent one can differ between GitHub, GitLab and this machine | run `pytest -rs` on a run whose count differs from 15 and read which of those four fired; the instrument is in place as of 06.12 | us |
| **P1.3** | **Keep `docs/SCOREBOARD.md` current** — one page, dated, every number with its window, and the cost side filled in from the receipts | the owner said he could not account for six months of progress. That is a missing instrument, not a missing achievement | us |
| **P1.4** | **The signature-scheme question for the x402 spec** — measured 04.12: the envelope names the transfer method (`EIP-3009`/`Permit2`) and the EIP-712 domain, and **`ECDSA` and `secp256k1` appear zero times in the EVM `exact` scheme spec**. So when a chain adds a signature type — **Base's 2027 quantum roadmap, Everest** — a client reading a 402 has no field in which to learn that it must sign differently. Belongs in the x402 repository, where the answer is authoritative **See the OWNER section below: the text is drafted and unposted** | a question with a checkable answer, and it is **the one item this project has that belongs to somebody else's document** | owner |
| **P3** | **Waiting and dated** | nothing to do but watch, and two dates that cost real money if missed | — |

---

## THE OWNER'S LIST — every task that needs his hands, and nowhere else

**Assembled 08.12.2026 on his instruction** — *go back through the sessions and collect the tasks that are his, so they can be finished.* **They were scattered across four sections of this file and `HANDOVER.md`, and one of them — the URGENT one — had been announced as "the first row of the owner's list" and was not in the list at all.** A task that lives in a record nobody opens is a task that does not exist, which is the same finding an external reviewer made about P1.1 on the same day.

**These are BULLETS rather than table rows on purpose.** The table above is capped at sixty rows by `tests/test_open_tasks_file.py` so it can be read in a minute, and the owner's items are not work-in-progress — they are a handover, and they belong in their own section rather than competing for row budget.

### 1. SHOULD DO, NOT URGENT — a read-only RPC key is in the repository's history

* **Rotate the production Base RPC key**, at the provider's dashboard. The key itself is quoted in `HANDOVER.md` §FA. **THE PROVIDER IS COINBASE DEVELOPER PLATFORM** and the key is used as `BASE_RPC_URL = https://api.developer.coinbase.com/rpc/v1/base/<KEY>`; the rotation page is `https://portal.cdp.coinbase.com/projects/api-keys`. **It was committed to this PUBLIC repository on 04.12.2026 in `84b44e8`, in three places** — `redaction.py`'s docstring, the fixture of `tests/test_a_url_path_key_is_redacted.py`, and §FA itself. *A test about not leaking a secret is the worst possible place to keep one.* The literal is gone from the working tree and verified absent from every tracked file, **but removal does not un-publish a key in a public repository's history.**
  * **AND THE SEVERITY WAS OVERSTATED, WHICH THE OWNER CAUGHT.** This was headed *URGENT* and put first **without a stated impact**, and that is the defect this project catches everywhere else: a claim of importance with no denominator. **What the key can do: let somebody read Base through our quota.** *What it cannot do: sign a transaction, move funds, reach Render, or touch `payTo`.* The worst case is a rate limit, and `BASE_RPC_FALLBACKS` holds three alternative endpoints precisely because a single upstream once took the payment monitor down for fifteen hours.
  * **So it is worth three minutes and it is not worth alarm.** The one reason it does not disappear is that **the repository's history becomes more attractive as the repository becomes more visible** — so it should be done before the project succeeds, not after.

### 2. Needed so the sessions can SEE — three credentials

* **A GitLab personal access token** — `glpat-…`, scope **`read_api`**, minted by an account that is a member of **`kristo-group3`**. **`AGENTS.md` §4b: the second pipeline's status cannot be read at all.** A feed token will never do it and a token from the wrong group will 404; this was investigated to the point of proving there is no GitLab credential anywhere on the machine.
* **`DATABASE_URL` as a GitHub repository secret** — the same value Render already has. Without it the `Label windows` / CDP-incidents job **fails on every run**, and *"Every CDP incident window, measured against our ledger failed"* is in every CI notification.
* **Reconnect the Composio GitHub link** — through Composio's own flow. **Without it the session stops seeing CI at all**, which is how a green report and a red commit can both be true.
* **The two provider variables on Render — DONE 28.12.2026, and the row was wrong about one of them.**
  *`GLM_API_KEY` does not exist on the service at all* (48 variables read, names only, and the only
  vendor name present was `OPENROUTER_API_KEY`, 73 characters). **`OPENROUTER_API_KEY` was deleted by
  `scripts/render_env_vars.py --delete OPENROUTER_API_KEY --yes` at 09:31Z, HTTP 204** — *the API's
  own answer to a deletion, which is not the same as a finished job.* **The proof is the deploy it
  triggered: `dep-dcp2os15efls73fhurig` went `live` at 09:32:23 and `/validation` still answers
  2205/2205 for 2026-12-28.** *A deletion that broke the deploy would have looked exactly like a
  deletion that worked, which is why the deploy was read rather than assumed.* **Nothing on the
  owner's list for Render remains.**

### 3. Money and distribution — both need his browser session, and neither is a decision

* **402reviews seeding — DEFERRED BY THE OWNER ON 09.12.2026, and the cost model is the opposite of what this row used to say.** The row read *"worth up to ~0.40 USDC of real third-party revenue"*, taken from `joey`'s letter of a month earlier. **Their own seeding page says WE PAY THEM: 0.50 per endpoint plus 0.12 for up to three calls each — $3.12 for seven endpoints, and about $4.16 for all nine.** The $1.00 figure is the CAP on which endpoints may be picked, not a payment to us. **So it is an AUDIT FEE, and against a lifetime external total of 0.326 USDC it is roughly ten times everything the market has paid us.** The owner chose to defer it. *Two figures in a row were taken from prose rather than from the page that decides: the letter's 0.05, and then the cap misread as revenue. The page is the authority and it was one click away.*
  * The domain is **already claimed and verified** — 28.11.2026, through the file route, and checked live on 08.12: HTTP 200, byte-identical to the committed token. Selecting endpoints needs a signed-in session, nothing else.
  * **It is also the re-test he has already offered**, after three of his five findings were fixed on 08.12.
* **`theresanaiforthat.com`** — one of the largest AI-tool directories, and a listing is free distribution to an audience that already searches by what a tool DOES. **It answers `403` on both search and submit** — with `Python-urllib`, with a `requests`-style agent, and with a full Chrome user-agent. Neither reading nor submitting works from here.

### 3b. The x402 measurement workstream — the first owner task whose subject is somebody else's document

**`x402-foundation/x402#4127`**, *"Proposal: optional verifiable measurement references (402 body +
receipts) + Measurement & Trust workstream"*, has **two open review items and this project shipped
the answer to both — one of them the day before the reply arrived.**

* **Staleness of a copied 402.** Draft-2 has no expiry field. **We have `reference_digest`** — sha256 over the canonical JSON of the exact rows counted, added to `/api/v1/refusal-census` on 08.12 **because `@minia2auk` made the argument himself** in `#4367`: *"a timestamp says WHEN you read it, not WHAT you read."*
* **The unit for settlement checks** — receipts, transaction hashes or intents. **We have `sum_check`**, which publishes the unit rather than implying it, **and we learned the distinction the hard way: a count of SETTLEMENTS is not a count of DELIVERIES.** `/api/sales` now publishes gross, refunded and net separately for exactly that reason.
* **And binding a reference to the call it was issued for** is **`wg-identity#58`**, which `§FU` identified independently from a Reddit thread. **The same gap, named from two directions.**

**AND THE REPLY ASKS FOR AN OUTSIDE FIXTURE** — *"a record from one of your runs, run through the draft-2 checker"* — which is the cheapest contribution available: **the refusal census is free, versioned and digest-bearing, and a directory is already reading us.** *This needs a GitHub token, so it is his. It is the first item on this list whose subject is a standard somebody else is writing, and the only one where being early is worth anything.*

### 4. Correspondence in his voice

* **Token Kiosk — waited 4 days.** Hung answered on 04.12 with a $5 credit and an OpenAI-SDK drop-in, **and did not answer the question**, which was whether an agent that tops itself up can then spend. The options are one short reply saying *"what you sent is not what I asked"*, or silence. It costs nothing either way.
* **The §P1.4 signature-scheme question — drafted and unposted**, because this session holds no GitHub token. It belongs in the x402 repository, and `wg-identity#58` — the signed receipt bound to the request — is the same argument one thread over.

### 5. Small items, each minutes — carried from the old `P2` row

**Discord · four X posts · Render · Explee · CopilotKit · the $5 credit.**

* **Explee specifically:** the key is issued at `explee.com/app-auto-gtm/api-keys`; the signup is email+password or Google — **a new credential in his name** — and `secrets/` is on the do-not-touch list. Everything after the key exists is a script. **This is where "do not ask, just do it" stops, and it stops for a stated reason:** the owner delegated decisions and separately named the things that are not the session's, and creating an account is the second kind.

### 6. Dated, so a note becomes an alarm

**The x402 Identity Working Group met 08.12 at 18:00 EET (10:00 CST), and the reminder was in the mailbox.** The question this project has formulated for it — *`ECDSA` and `secp256k1` appear zero times in the EVM `exact` scheme spec* — is the same one in §P1.4 above.



**The owner's condition, 04.12.2026** (verbatim Bulgarian is in the report that delivered this list;
in English here): if within a few days there is no sale from this platform, he stops work on it,
unless we introduce or invent some improvement so that it can sell **not only DeFi signals but
anything**. **The next entry on the scoreboard is one of two things, and both are measurable**: a sale
from a wallet that is not ours and not an auditor's, or a non-DeFi SKU live on the rail. **P0.0 is the
second one.**

**Closed 03.12.2026: the retention bound has an instrument.** It was P0.1 and it is done — the pass
stamps itself into the durable store, `/health` ages the stamp, a daily job fails when it is overdue,
and 13 tests pin all of it (four defects proved red, restored byte-for-byte). See HANDOVER §EP.
Measured before the fix: 1,121,511 rows, 5,277 older than 30 days, **none older than 60**, oldest at
exactly 30.0 days. **Closed the same day: the payment-book reconciliation** — see HANDOVER §EO.

## The strategic question, which is the owner's

Measured 03.12.2026: **87 days live, $0.261 from external payers, 10 wallets, and two of the ten are
auditors.** 1,115,294 requests in 30 days; the four largest clients are crawlers that have never
paid (276,569 requests between them). The market we are in has a median sale of **21 cents**. That
is not a defect — it is the ceiling of the inbound channel, and no amount of seller-side polish
moves it.

**And the field is filling up on one side only.** Three teams are now building the MONEY side of the
x402 gap — **Stabledrop** (contract-held funds, two-of-three arbitration, 03.12), **x402r**
(non-custodial refund and arbitration protocol), **zauth** (a refund SDK) — plus **Plainsight**
selling demand data from the buyer side. **Nobody is building the delivery side**: whether a call
that settled actually returned anything, published as a comparable fact. That is the field we are
standing in, and it is the one thing here that is not contested.

### What the buyer side actually looks like — Plainsight's digest, 04.12.2026

Their one-page cut, from the **CDP Bazaar discovery API**, top 25 by 30-day distinct payers. **The
full table is in `HANDOVER.md` §ET** — it is evidence rather than work, and this file is for work.
What it says, in four lines:

* **A game shop leads the market with 809 payers in 30 days, and a weather API is second with 389.**
  The crypto-intelligence sellers sit between **11 and 63** payers (Crypto Market Brief 63,
  CoinGecko 36, Arkham 14, Glassnode 11).
* **The cut-off for 25th place is ten payers in thirty days, and we are not in the top 25** — our own
  measurement says four wallets. Nobody is hiding that from us but us.
* Their reading of their own data: *"the open lane is premium, differentiated goods"* — which is the
  lane the demand census is in, and the one a $0.005 utility call is not.
* **Their own base rate, volunteered:** trailing 24h — 1,286 knocks, 19 settlements, $3.95, of which
  **$0.27 is external.** About 93% of a competitor's settlements are its own testing. **Our shape is
  the market's shape, not our execution** — the most useful thing anybody said this week.

* **Path A — build the census as a product for sellers** ($29–149/month). The document already
  exists and is already listed at $0.25; what does not exist is an audience, and outbound sales is
  the work we have never done.
* **Path B — sell the measurement to the trust layer**, in the on-chain-derivable shape they can
  verify. Slower, no audience needed, and it is the one asset nobody else has.
* **Path C — stop developing and leave it as a working research artefact** with a unique dataset.

**Recommendation: B, with A kept as the free side bet it already is** (the census costs nothing to
keep selling). The first B deliverable is P1.1 and it is one endpoint. **But P0.1 now comes first**,
because it is the same argument at the cheapest possible point: a buying agent that reads our
OpenAPI and finds no example response has no way to know what it is buying.

---

## Waiting on a third party (nothing to do but watch)

| task | filed | waits on |
|---|---|---|
| **Anansi Haven** — entry accurate, **nothing to correct**; the claim is **done and verified live** 03.12 (`status: claimed`, `claimed_by: ag_0006a`); he confirmed our `trade_postmortem` findings and is fixing them in the Haven code | 02.12 | his redeploy, and he will tell us |
| **Agent Economy Report** — accepted the correction: 29 rows → 21, seven were under the payTo retired on 16.11; the rule now applies to every service | 03.12 | nothing |
| **Hosannaith** — declined the census as a score input, correctly; may cite our figures with a link; named the shape he would accept (on-chain settlements to the address in the 402) | 02.12 | his word, and his Algorand coverage reaching Base |
| **Lumière PayCheck** — our paid-test queue for seven routes answers `why: "paused"`; a passed test is the whole difference between their **C** and **A** | 02.12 | their queue |
| **402reviews** — refund sent and verified on chain; false-replay fix live; correction sent. **Their three remaining findings are recorded, not answered**: whaleflow naming every counterparty `unknown`, its 50-row list covering ~6 h of a promised 24, and `stats` pairs on PulseChain | 02.12 | their retry of the three routes, and the tx hashes on the reviews; and one measurement each for the three findings |
| **PayAI** `docs#122` — remove 8 rows paying the retired address, and the `?payTo=` case bug | 01.12 | PayAI |
| **Glama** — an existing listing needs review; replied, do not resubmit. **Our question in their Discord `#support` is ANSWERED AS OF 28.12, and the answer was Frank's own line on 22.12**: *"We don't have a way to list these, and adding a thin wrapper flip get flagged and auto-removed."* The 04.12 check found only a community member (`letoribo`) — the answer arrived later and the owner's screenshots carried it. **Measured 28.12: our TDQS is A, the connector page names all 8 tools (the stale-prose defect is gone), the servers score badge still renders "not listed on Glama", and `/mcp/servers?query=kristo` returns four other people's servers.** **The remaining ask was narrowed to one thing and sent 28.12 as ticket `#175400017`** (auto-acknowledged `09:15:26Z`; see `docs/OUTREACH_DRAFTS.md` §CJ) | 28.12 (was 01.12) | Glama's ticket — a human answer, not the auto-ack. *The 0.2 of grade is not the point; the PR is* |
| **x402 #4367 — "Buyer-side measurements from 25,011 paid x402 calls"** — a watched thread that mentions us, and the only third-party dataset of paid calls we have seen. A vendor (`llorix218`) is pitching a paid release review inside it, addressed to another member, so the comment itself is not for us — but the thread is | 04.12 | read the thread's substance and compare it with our 15-settlement window |
| **Plainsight** (`shop.obols.net`) — a competitor selling an x402 demand snapshot for $0.25, 27 endpoints of their own, tracking 517 funded operators. **The swap is agreed**: their buyer-side cut for our refusal-side breakdown, each published with its own window and cited to its source. Their one-page digest arrived 04.12 and its numbers are in the strategic section above; they accepted the correction and will quote **0.002%**, not 0.047% | 03.12 | nothing — reply "weekly" to keep the digest coming |
| **PayAPI Market** (Chet Parker) — offered a **$49 agent-readiness audit** to fill an example request and an example response into their copy of our listing card, and add a badge. **Measured: our own `openapi.json` has 16 paths and zero examples**, so the gap is real and the free half is ours to close (P0.1) | 04.12 | our decision; the free half first |
| **Token Kiosk** (Hung Cheng) — **replied** 04.12 02:04Z with a **$5 test credit** (`UFPIOXX3-CBKUJP70`) and sign-in instructions, and asked us for **latency benchmarks**. **Their own docs say they take x402 for top-ups** — *"API-key auth for inference, SIWE for key management, and x402 for payments"*, and a page titled *"Top up (x402) — Fund your balance with USDC or USDT using the x402 payment protocol"* — so they are a **buyer on our rail**, which is a better reason to walk their flow than latency is | 04.12 | redeem with the **retired** wallet (`0xd4cdA900…`, holds nothing) — never the live receiver, never the gas wallet — then benchmark and answer him |
| **Stabledrop** (r/x402, `u/farAwaySailor`) — building a dispute window for x402: funds held in a contract, released to the seller on a payout date unless the buyer disputes first, two-of-three arbitration, a signed AP2 receipt so the seller can deliver immediately. **He asked sellers directly: have you had a buyer ask for money back, and what did you do; would you accept delayed payout on larger orders** | 03.12 | our answer, drafted and not posted — Reddit is the owner's surface |
| **PR #13219** — blocked on the Glama badge; a clean no was offered. **28.12: the narrowing is sent** — ticket `#175400017` asks whether `scripts/mcp_stdio_bridge.py` counts as "runs from source" or as the flagged wrapper, and offers the third answer (*can `quality` be computed for the connector record*). **If neither, we close this PR ourselves rather than leave it open for something that cannot happen** — open 120 days | 28.12 (was 01.12) | the maintainer |
| **x402 WG #19** — the listing's ordering, so sampling is possible | 01.12 | the working group |
| **x402 #4127** — the measurement profile; our settled/delivered split is cited in it | — | the working group |
| **Blockchain IQ** — the listing is set for day one | 02.12 | their launch date |

## Ours to write

**One letter, to Agent402, and its number is in the P1.2 row above**: 112,424 arrivals over
2026-11-03T06:19:02Z → 2026-12-03T06:49:26Z, across the five user-agent strings it crawls us with
(`snapshots/arrivals_2026-12-03.json`). It asks that a published count for us states its window —
the same operator has three figures in the wild (151,318 / 115,162 / 114,896).

The other three crawlers (x402station 96,348, CarbonMonitor 43,148, x402-list-monitor 24,649) have
their numbers in the same snapshot and **no letter**. Four letters to four crawlers that have never
paid is the five-letters-to-one-person mistake in reverse.

## The owner's, and each is small

| task | where | what it needs |
|---|---|---|
| **THREE CREDENTIALS, ALL YOURS.** **1. Rotate the CDP RPC key — it was published.** The production Base RPC key was committed to this **public** repository on 04.12.2026 in `84b44e8` (in `redaction.py`'s docstring, in the test written for the redaction fix, and in `HANDOVER.md`). It is gone from the working tree; **removal does not un-publish it and only rotation fixes it.** → Coinbase Developer Platform → API keys, then `BASE_RPC_URL` on Render. **2. A GitLab API token**, so the second pipeline can be read instead of believed — `secrets/gitlab_feed_token.txt` is a feed token, and the API returns 401 for it. Needs `read_api` scope. **3. `DATABASE_URL` as a GitHub repository secret**, for the new daily `incidents` job — it is the first workflow that needs one (`ci.yml` says of itself "needs no secrets"), and without it that job exits 2 with a readable line rather than reporting a clear result it cannot know. | Coinbase Developer Platform → API keys; GitLab → User settings → Access tokens; GitHub → repo Settings → Secrets and variables → Actions | rotate the first, create the second and third, and say when, so the old values can be treated as dead |
| **Discord: Glama — the answer is in, the question is now a ticket.** *Frank answered on 22.12 (see the Glama row above); what is left is ticket `#175400017`, and Discord is no longer the channel.* **§CK in `docs/OUTREACH_DRAFTS.md` holds two short posts for the owner to paste** — one answering `strawbodo`, who has our exact problem, one repeating the narrowed ask in the channel where Frank actually answers | the Glama Discord server | paste the two §CK posts; *the account used from a session cannot send — measured 26.11 — so these are the owner's* |
| **The x402 Slack — 1 unread message.** The 0.047% correction to `takeshi` **went by email instead** (04.12, to the public `support@vet402.com`, because the owner said he would not be doing the hands-on items and email is a channel this session has) | the x402 Slack workspace | read the unread when convenient |
| **A phishing DM in Discord — do not click** — the account "Coinbase Developer \| Support" (`coinbasedevelopersupport`) DM'd on **03.12 10:12**: *"Coinbase Developer is having discussion about the upcoming airdrop, You can join here Zoom meeting"*. It is a plain Discord USER, not the server's support channel | the DM itself | **do not open the link and never enter a wallet, seed phrase or API key there.** Report the message to Discord, and verify inside the server's `#help` if you want to |
| **Two Discord messages, drafted and ready to paste** — one answering ProjectPenny's question in CDP `#x402` (can an individual take x402 payments on Base without business verification), one adding our own measurement to AIONPHI's unanswered Bazaar report | `discord.com/channels/1220414409550336183/1369344440237424670` | paste and send; the text is in the report that delivered this list |
| **Discord `#support`** — the two questions to Glama (a separate server and a separate account from the phishing DM above) | `discord.com/channels/1263698833520562196/1333268445172863028` | paste and send; 1,598-char version in `_tools/discord_glama_short.txt` |
| **Four X posts** — `@aiagentsarchive` (215), `@x402` reply (253), the Base post (248), the Stripe post (266) | — | paste and send |
| **The Render dashboard** — the 4th deploy failure, 01.12 17:54Z | `…/deploys/dep-dc7gceek1f9s73a3fik0` | why the API does not return |
| **Explee** — sign up and decide on the card | `explee.com/app-auto-gtm` | no `/signup` page; decide on the card |
| **The CopilotKit plan** — OpenBot connects and cannot pay under its quota | `dashboard.operations.copilotkit.ai` | buy it for the demonstration, or stop here |

## Known standing access (recorded, not questioned)

Asked and answered 03.12.2026: **the owner uses Composio**, so the grants stay. Recorded here so
that the next session — and the next reviewer — reads a known integration instead of an unknown
credential, and so that a future incident has a named starting point rather than a mystery.

| grant | created | scope worth knowing |
|---|---|---|
| **Composio → Google, GitHub, Reddit** | Google 02.12 13:38Z and again 03.12 14:33Z; GitHub 02.12 13:53Z; Reddit 03.12 10:58Z | Google: read, compose, send and **permanently delete all mail**, plus contacts. GitHub: full control of private repositories and **update GitHub Actions workflows**. Reddit: post and read as the account. The project itself does not use Composio — zero references in code, config or dependencies — so this is the owner's tooling. **The GitHub grant is the one to remember: `workflow` scope reaches `.github/workflows/`, which is where CI reads this repository's secrets.** A separate grant, **WorkOS Login → GitHub (04.12, `user:email` only)**, is the narrowest scope on this list and is recorded so it is not mistaken for Composio |

The project itself does not use Composio — zero references in code, config or dependencies — so
this is the owner's tooling, not ours. The GitHub grant is the one to remember: `workflow` scope
reaches `.github/workflows/`, which is where CI reads this repository's secrets.


## Dated

| when | what |
|---|---|
| **05.12 15:00–19:00 UTC** | CDP maintenance — **the window is covered**: the fallback takes a v2 payload (measured), and settlement self-broadcasts first |
| **06.12 · 12.12 · 29.12** | the five behavioural payer labels expire — 06.12 (one 7-day window), 12.12 (one 13-day), 29.12 (three 30-day). The alarm is `scripts/remeasure_labels.py --check`, read daily |
| **10.12 04:10 UTC** | Render maintenance on **kristo-db (Postgres)** — unavailable for a few minutes. Nothing to do, but the behaviour during a Postgres outage is worth one measurement |
| **20.12** | the December demand-census snapshot — **take it on or after the 20th, not before**: an early one is a partial month, and archiving it would silence the alarm that exists to catch a skipped month |
| **25.12** | Blockchain IQ contest entries close |
| **08.01** | **x402 `{payload}` North America 2027 — early registration closes. The event is 8–9 February in San Francisco, $299 until this date** (announced by `@x402` on 09.12). **It is the first gathering of the global x402 community, and its tagline is the gap we measure: *"Every client. Every server. Every network."*** — **our instrument reads one network and one paywall's clients.** A decision, not a task: **$299 is 85× everything this service has ever earned**, and the only thing that makes it worth that is **one paying stranger in the room** — *so the question is not the ticket price, it is whether a session about the client side, given by a seller with eleven external payers and $0.33, would be credibility or a warning.* If the answer is go, the deadline is the only thing that can be missed silently |

## Open questions with no owner yet

| question | what would close it |
|---|---|
| **The `request_log` aggregates are still full scans** over ~1.12M rows — the bound now has an instrument, the scan cost does not. **And five of our 24 external settlements carry no route at all** (measured 03.12: 20% of external revenue unattributable; `/api/v1/signal` 6 sales / $0.025, no-route 5 / $0.068, `/api/v1/verify-seller` 3 / $0.110) | a rollup table (per hour or per day) that the dashboard reads instead of the raw table; and the path that settles without writing `payment_guards.endpoint` |
| **The Bazaar row a settled, delivered, CDP-routed call did not create** — candidate: `_requirements_for` documents the same symptom measured on 16.11. **A third party reports the same class**: AIONPHI in CDP's `#x402` on 03.12, two days unanswered — four PHION routes missing from discovery, and "the RWA listing still showed an older input schema with only `asset` marked as required" | one reply in that thread asking whether the index refreshes on SETTLEMENT or on a CRAWL — the answer decides whether our missing row is a bug or a schedule, and it is owed to both of us |
| **A hanging store makes EVERY `/health` probe pay the full read budget** — a failed dependency read never populates the cache, so each probe waits `HEALTH_READ_BUDGET_SECONDS` (0.3s) and leaves one more blocked worker thread behind it: ten by the tenth probe. Measured 03.12.2026 against a store hanging 30s: **0.30s per probe idle, 2.33s worst-of-ten under load**. The route, not the test — and the same scenario as the five failed deploys. *(A second, smaller one lives in `HANDOVER.md` §EP: the sales backfill is clamped to 3.47 days while ten are requested.)* | cache the FAILURE too, with a short TTL, so a sustained store outage costs one budget instead of one per probe |
| **The CDP fallback has never been seen carrying live traffic** — and it is now measured rather than waited for: `scripts/cdp_incident_windows.py` reads `status.coinbase.com/api/v2/incidents.json`, measures our ledger over every incident window with a matched control, and runs daily. **Four windows measured so far, all UNEXERCISED**: the announced maintenance (2,338 challenges, 0 attempts), `Delayed Sends - Ethereum and Base` on our own chain (946 challenges, **0 attempts**, 86 minutes), Interac Canada (2,650, 0) and EFT Deposits (27,787, 5 attempts, **all 5 settled**). So no incident has cost us a sale | a paid call **during** an incident. The instrument now catches it automatically if one happens — `--check` fails only on a refused settlement | us |
