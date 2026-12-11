# Tomorrow — the queue from 11.12.2026, in the order it should be worked

**Written at the end of a long day, so that tomorrow starts with a list rather than a reconstruction.**
Every item says what it is, why it is first, and **the exact first step** — *a task whose first step is not
written down is a task that gets re-planned instead of started.*

---

## 1. ~~The refusal fix~~ — DEMOTED on measurement, 11.12.2026, and the reason is written below

## 1. CORRECTED, 11.12.2026 19:50 — the refusal fix is not the top of this list

**This section used to open the file, and the measurement that removed it is in `HANDOVER.md` §44.**
*In one line: the forty-one "clients that sent the wrong shape" are **one unidentified payer** sweeping six
routes, both classes stopped in November, and the buyer client that was the obvious suspect
(`vAPI-Network`, 6,455 stars) **reads `amount`, `extra.name`, `extra.version` and `maxTimeoutSeconds` from
our own challenge** — so it is conforming and the suspicion is refuted.*

**The refusal work is still worth doing, and it is now small:** *a rejection that returns the exact expected
shape is cheap and correct, and it helps any naive integrator.* **It is not a revenue lever and it would not
have recovered a buyer, because there were never forty-one of them.** Do it in an afternoon, not first
thing.

**What the numbers say the priority is instead:** *32 settlements from **9 payers** in the last fourteen
days.* **The constraint is not that clients fail to pay — it is that there are nine of them.** So the top of
this list is everything that puts the service in front of an agent that already has a reason to pay: **the
skill that installs inside the agent** (shipped 11.12, `eea2a4d`), the radar, the directories whose text we
control, and the $19 card door that now opens onto a product that exists.



**Why first, and it is no longer a guess: three independent measurements landed on the same defect today.**
Our own ledger says the dominant shape among 63 refusals is `amount below price: 0 < N atomic units`
(about twenty rows). Sipiteno's payability report says **only 6.9% of x402 agent spend on Base matches the
price the seller lists**. A TRM Labs study reports **198.9M x402 transactions of which agents executed
0.6%**. *Three datasets, one failure: the client signs an amount that is not the amount asked for.*

**Step 1 — make the rejection teach.** When a payment is refused, the 402 body must return **the exact
expected shape**: the field names, the atomic `amount`, the `maxTimeoutSeconds` window, `extra.name` and
`extra.version` — **not a sentence**. *The client is already in a retry loop; the only question is whether
it learns anything from the first attempt.*

**Step 2 — instrument `payload_undecodable`.** **21 of 63 refusals are a payload we cannot parse, and we
cannot fix what we cannot see.** Log the *shape* of what arrived — encoding, top-level keys, length —
**never a value, never a signature**. The next twenty-one turn a mystery into a specification.

**Step 3 — prove both.** Each guard red without the change, green with it, exactly as `AGENTS.md` requires.

**The pattern to copy while doing it, from today's Base split-payment thread:** *publish an extension
beside a plain `exact` entry so a standard-only client skips it.* **Never break the standard client.**

## 2. The radar — `docs/RADAR_PLAN.md`, and it is a script plus a habit

**Build the daily sweep over what actually answers this machine** (measured today): the x402 Foundation's
issues, PRs and commits; `coinbase/x402`; the PayAI organisation; **a diff of what the five directories
publish about us against what we serve**; and the projects' own pages. **Digest in the mailbox's three
lines** — what happened → is it for us → what we do.

**Keep `web_search` as an in-session habit**, because it is the only route that has ever reached X content.
**And treat the owner's forwards as the radar's human half** — today they produced five ecosystem items,
three of which changed what this project knows.

## 3. The owner's hands — three pastes, all written, all waiting

| where | channel | what to paste |
|---|---|---|
| Glama | `#support` — *"For discussions about MCP"* | `_tools\discord_glama_short.txt` (waiting since ~02.12) |
| PayAI | `#general` — their own instruction: *"Got questions? Ask in #general"* | the PayAI text in `docs/DRAFTS_for_owner/discord_messages.md` |
| Coinbase | `#help` or `#feedback` — **not `#outages`, not `#cdp-verify`** | the Coinbase text in the same file |

**Rule learned the hard way today: name a channel only after establishing that a member can post in it.**
A status channel, a verification channel and an announcement channel are all broadcasts, not rooms.

## 4. Waiting on other people — check, do not chase

* **PayAI's answer** to the offer emailed today to `info@payai.network` — and **a bounce check first**, since
  "the server accepted it" is not delivery. *(A reminder is already set.)*
* **The Serverdex claim** — our side is done and verified; the page had not flipped an hour later and it is
  not a cache artefact. **If the sign-in asks for an account rather than a GitHub authorisation, abandon it.**
* **The Chinese outreach** (`hezuo@mail.wang.market`) — if they answer with a number, it is worth reading; if
  not, it is closed and needs no follow-up.

## 5. Behind those, unchanged from the task list

* **`P0.0b` Phase 2** — the $29 30-day plan, **only when a quota is enforced**, because listing a plan we
  cannot honour is the "does not match the listing" defect committed deliberately.
* **Solana coverage (Tier 4)** — the gap that grows with every new rail (Cardano joined x402 today).
  **Two parameters are already recorded for it:** PayAI caps the Solana compute-unit price at **5
  microlamports**, and Cardano's own floor is **~$1 per payment**, which means *Cardano is a rail for our
  expensive products — the $19 census and the $29 plan — and never for a $0.005 call.*
* **The card door's exit criterion** is measured and green; the dead rows in old stores stay visible to the
  operator and to nobody else, which is the intended state.

## 5b. The GitHub sweep — the owner's request of 11.12.2026

**His words, translated: *"sweep all the repositories on GitHub that are connected to our work, to see
whether there are other open projects and whether we can take an example from any of them."*** *Two questions in one: which related
repositories have work open that we should be in, and which of them holds an example worth copying.*

**First step — build the list, from evidence rather than from memory:** every repository this project has
ever touched or been touched by, taken from (a) the GitHub API for the owner's own account, (b) the
`x402-foundation` organisation, (c) the orgs whose crawlers read us most — `PayAINetwork`,
`coinbase` — and (d) every repository linked from `HANDOVER.md` and `docs/WATCH_LIST.md`. **Then, for
each: open issues and PRs, the last commit date, and whether anything in it is addressed to us.**

**Second step — the examples.** The x402 repositories carry reference implementations; *the reason to
read them is not inspiration but the two things this project keeps having to measure for itself: how a
**conforming** challenge is shaped, and how a **facilitator** decides what to index.* Both are questions
we have answered the hard way this week.

## 5c. Two practices from the sweep, with their first steps

**1. Read `vAPI-Network/vapi-network`'s payment payload construction.** It is the buyer-side client — *"Call
finds and pays x402 APIs per request"* — 6,455 stars, pushed today, and **the most likely author of the
zero-amount authorizations in our refusal log.** *First step: fetch `src/` and find where the EIP-3009
authorization is built, then compare the fields it fills against the four our challenge publishes.* **If it
signs without reading `extra` or the amount, that is a finding about the ecosystem and not only about us.**

**2. Ship an Agent Skill / Claude Code plugin.** `internet-court` (7,278 stars) distributes the trust layer
as *"one open, catch-all Agent Skill / Claude Code plugin"* — **a listing is a place an agent may look; a
skill is something the agent already has.** *First step: read what the Agent Skill format requires, and
package `verify-seller` as one, with the same one-call shape and no credential.*

## 6. What not to do tomorrow

* **Not the $9 PayAPI Featured spot, and not PayAPI's $49 audit** — the first was falsified by our own log
  (140 requests, all of them theirs, **zero arrivals from payapi.market**), and the second we did ourselves
  on 05.12.
* **Not Serverdex's $9 Priority Review** — a DR-52 backlink optimises search, and 93% of our traffic is
  robots.
* **Not a Cardano integration** — we cannot read Solana yet; adding a third rail to an instrument that reads
  one is the volume discount that could never trigger.
