# Tasks — 20.12.2026, prices approved

**The owner approved the prices on 20.12, so these are decisions rather than proposals.** *Recorded here so
they live in the repository and not in a conversation.*

---

## 1. THE CENSUS DELTA ROUTE — $25 a month, approved

**Two snapshots now exist and the delta between them is computed. It is the product nobody else on this rail
can sell, because nobody else counts from inside both months.**

```
                        NOVEMBER      DECEMBER
requests                1,249,918     1,202,010
distinct user agents        1,494         1,870
challenged                    457           613
ever paid                      17            20

NEW this month      999
STOPPED             623
RETURNED            871
```

**And the shape of it is the finding:** *requests fell four per cent while distinct agents rose twenty-five.*
**Less noise, more different visitors** — *a change that one number cannot show and two can.*

**The three that paid are all reviewers:** *`402reviews/1` with 687 requests, `402reviews-verify/1` with 17,
`402index-verifier/1.0` with 1.* **So the new payments come from services checking our listing rather than from
buyers** — *which confirms what we already knew about who pays us.*

**The price, approved: $25 a month.** *The same as the one-off receiver check, so a buyer does not have to work
out which product is dearer; and recurring, because a delta only has value as a series — one snapshot is a
picture, two are the start of a row.*

**What to build:**
```
the route            GET /api/v1/census-delta   (or the name that fits the scheme)
the price            $25.00 a month, in config.py with the other constants
the five surfaces    the 402 challenge · /.well-known/x402 · openapi.json ·
                     the declared-input map · the catalogue lists
and the shop window  README, the funnel, the A2A card

the report carries   the two windows with both bounds, every total with its date,
                     new / stopped / returned agents, and the method so a stranger
                     can reproduce it from the two archived files
```

**`config.py` was not touched before this decision, because a price is the owner's.** *It may be touched now.*

**Done when:** *the route answers 402 with $25 and the live `payTo`, passes `x402conf resource`, all five
surfaces name it, and the report reproduces from `snapshots/archive/` alone.*

---

## 2. THE WORD — "up to", not "up"

**Sipiteno corrected it within three minutes of the reply, and they are right.**

```
correct      "EIP-3009 and UP TO, not exact-Permit2"
wrong        "EIP-3009 and UP, not exact-Permit2"
```

**"Up to" includes the `upto` scheme; "up" means nothing.** *So everywhere the line is printed — the pulse, the
README, any letter — it carries `up to`.*

**And their answer to the rest of the reply:** *the two bounds published side by side make sense, and **do not
rush the seven** — send the count when the RPC trace finishes.* **Which is the permission to do it properly.**

---

## 3. THE SEVEN UNMEASURED PAYERS — a measurement, on a fresh RPC budget

**Of our ten external payers, three were measured and seven were not, because the CDP RPC plan limit stopped the
read mid-way.** *We told CipherHouse that, rather than a number derived from an incomplete read, and they said
not to hurry.*

**What to do:** *re-run the funding trace on the seven, and report how many land in "another payer".*

**Done when:** *the count exists with its method, and it carries the same bound language they use — ours is a
lower bound because we check the order of transfers and they do not.*

---

## 4. THE RECEIVER CHECK — two things outstanding

```
the conformance run    x402conf resource has never been run against it. Every other paid route has.
the free sample        a real report for a third-party receiver, sent to tjxoals before any payment
```

**A route whose 402 has never been confirmed by an external runner is a route whose 402 is assumed** — *and this
one costs $25 rather than $0.005, so the assumption is more expensive.*

---

## 5. THE TWO CHECKS THE REMINDER ASKED FOR

**Whether anyone has paid the $0.25 one-off route.** *If they have, that is the first sale of the data, the
route passes its canary, and it can enter `REAL_X402_ROUTES` and the shop window.* **One row in the ledger
answers it.**

**Whether Ernest replied to the letter of 25.11** — *"The other side of your numbers — 457 agents at one
paywall, and what they did."* **And that letter is now answerable with a newer number: 457 became 613 in one
month, so 156 agents arrived at that paywall, and 999 arrived at ours.**

---

## 6. AND THE REST

* **The joint note** — written, waiting on Sipiteno's v3. *The disputed line goes in as disputed.*
* **Glama** — the description says three tools where there are eight; the listing is armed with a token, so a
  signed-in edit unlocks it. *The only task that needs the owner.*
* **The market number into the pulse** — median seller revenue $0.04, 81 sellers above $100, top ten wallets
  holding 89 per cent. *A denominator, not a boast.*
* **The four line-count tests** — rewrite them to check the pointer rather than the length.
* **The owner's four clicks** — `foresight-oracle` (Tarantincho first, then private), `kristo`, and the three
  deletions.

---

## The exchange that closed today, and it is worth recording as the standard

**Two sellers who publish their books found each other's errors inside a day, and then did three things that
cost them something:**

* **One adopted the other's rule and said so in writing** — *"your rule is better than mine and I adopt it."*
* **One weakened its own finding before the other could quote it** — *"I would rather say it here than let you
  present a stronger claim than my evidence."*
* **And both agreed to publish the INTERVAL rather than their own number** — *an upper bound from one method and
  a lower from another, side by side, because a range two different routes reached is worth more than either
  endpoint.*

**That is what this project has been trying to build all week, and today somebody else helped build it.**
