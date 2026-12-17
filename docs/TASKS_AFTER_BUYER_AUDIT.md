# Tasks after the buyer audit — 17.12.2026

**For the next session.** *Every task has a definition of done and, where possible, a number to check it with.*
**The order is: what happens BEFORE the buyer decides, then by cost of the fix, then by structure.**

---

## TIER 1 — the first impression (it happens before the buyer pays)

### 1. The cold start: the first paid call took 15.56 s, the next ones 2.5 s

**Measured by the buyer:** *first paid call 15.56 s; three repeats of the same route in the same minute
2.52–2.74 s. And our row in x402 Trust publishes 1257 ms.* **Expected 1.3 s, delivered 15.6 s — a factor of
twelve, on the first purchase.**

**Check before fixing:** *the project ALREADY has a keep-alive loop — named in the `/health` docstring
("which platform health checks (Render, Docker) and the keep-alive loop act on").* **So the question is why it
is not working, not how to add one.** Three possibilities, each checkable:
1. the loop does not start in production — *read the logs around a wake-up;*
2. it starts but its interval is longer than the sleep window;
3. Render sleeps regardless of traffic — *then it is a paid plan, and that is the owner's decision, with a price.*

**Done when:** *there is a number — how long the first call after a wake-up takes, and whether the loop is the
cause or not.*

---

## TIER 2 — the defects the buyer found (all cheap)

### 2. We publish four different sizes of our own catalogue

```
the live service charges:   17 routes
/.well-known/x402 says:      9
openapi.json says:          12
docs/INDEX.md says:          8
x402 Trust shows:           23
```

**Done when:** *one number, one source, and a test that fails when they diverge.* **The same class as the
four places the suite count lives, and the same cure: read it from the source, do not type it.**

### 3. Five working routes are published NOWHERE — and this is the test worth running

**`main.py:232` registers five aliases ON PURPOSE**, to carry the buyer's words into search, and
**`main.py:255` has already measured that CDP searches by words, not by path.** *Measured by the buyer:
**0 of 6 surfaces name any of the five.*** **We wrote the winning words and did not publish them.**

**The idea, checkable with a number:** *publish the five aliases and re-measure: **Bazaar 3 → 8**, and search
11 of 20 words → more.* **Both numbers already exist.**

**Done when:** *the aliases are on all six surfaces and both numbers have been re-measured.*
**And if the Bazaar count rises while no new external payer appears, then discoverability was never the
constraint.** *The test can fail, and that is exactly why it is worth running.*

### 4. When a buyer cannot pay, we blame the wrong thing

**The 401 says "you are not authenticated" when the truth is "you cannot afford it".** *The message lists
**four** reasons and puts the correct one **last**.*

**Done when:** *the correct reason is first, and a test asserts it.*

### 5. `GET /mcp` is charged $0.005 while `POST /mcp` beside it is free

**Done when:** *either both are charged or neither is — and the reason is recorded.*

---

## TIER 3 — the structural work that is waiting

### 6. The Render job (§56) — and it now has a fourth reason

**The question:** *why did a job that returned a full payload at 09:25 on 16.12 return nothing at 10:05, while
the service read the same database with `ready: true` throughout?*
**It unblocks three things:** reading our own ledger (`inbound_traffic_audit.py`), warming the cheap tier, and
moving the producers out of the web process.
**And it now has a fourth reason, with a number:** *warming the first call (TIER 1).*

**Done when:** *there is an answer, and `inbound_traffic_audit.py --set2` returns data.*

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

**Done when:** *the first record exists and is public, with a method a third party can reproduce.*

---

## TIER 4 — waiting

**`x402apis` — THERE IS NO CHANNEL.** *Their letter comes from `mail@mail.x402apis.com`, which has no MX and
no A records; the reply to `hello@x402apis.com` also bounced (16.12 22:57); their site publishes no address
(`/about` and `/contact` are 404).* **Every letter to them bounces.** *The claim stays unfinished on their
side — our file is verifiably correct (200, 32 bytes, exact body, no redirect).*
**If it is ever needed: look for a GitHub organisation before writing again.**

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
