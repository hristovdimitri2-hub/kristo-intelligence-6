# Sipiteno's audit of us — 8/10, the best they have measured, and two real defects

**20.12.2026.** *Maryan ran a free seller audit on `kristo-intelligence-api.onrender.com` from buyer behaviour
alone, with no payment, and answered every question we had asked him. This file records his findings because
one of them is a live defect against a buyer agent.*

---

## 1. WHAT THEY MEASURED, IN THEIR WORDS

**Score: 8/10, and the best discovery position they have measured.**

> *"`/api/v1/verify-seller`: HTTP 402, x402 v2, exact scheme, USDC on Base, $0.50. **The self-description is the
> best on the market**: the description marks every figure as total or minimum, so a partially-read window
> cannot simulate a full count, with `queryParams`, labels and icon examples. **That wording does exactly the
> work you demand of everyone else.**"*

> *"`/api/v1/trading-signals`: HTTP 402, $0.01, ETH/ONDO/KAITO/DEGEN stakes are reliable."*

> *"Discovery: `payapi.market`, `x402-trust`, `x402-doctor`, Glama (score badge) are all reachable; the README
> carries the badge set. **I found nothing missing.**"*

---

## 2. DEFECT (a) — TWO ADVERTISED ROUTES RETURN 404, AND IT IS THE WORST KIND

**Their finding:** *"`/api/v1/whale-flow` and `/api/v1/arbitrage-radar` return HTTP 404. The README advertises
Whale Flow and Arbitrage Radar; a buyer agent following the documentation gets 404s and considers the seller
unreliable. Fix or remove those two lines."*

**Verified here, and it is true:**

```
/api/v1/whale-flow          404      the advertised name
/api/v1/arbitrage-radar     404      the advertised name
/api/v1/whaleflow           402      the working route, no hyphen
/api/arb/opportunities      402      the working route
```

**So the routes exist and the names we publish do not resolve.** *And `README.md` does not contain those strings,
so whatever advertises them is somewhere else: the service description, the Bazaar listing, or the MCP manifest.*

**Why this is worse than a missing feature:** *a buyer agent that follows documentation and gets a 404 does not
conclude "two routes are misnamed" — it concludes the seller is unreliable, and it is right to.* **This project
has spent a week arguing that a claim must match what it is over; these two claims do not.**

**THE FIX, and the project already has the pattern:** *`X402_PATH_ALIASES` exists precisely to carry the words a
buyer searches with.* **Add `whale-flow` and `arbitrage-radar` as aliases of the working routes**, so both names
answer 402 — and then find whatever published the hyphenated names and make it publish a resolving one.

**Done when:** *both hyphenated names answer 402 with the right price and the live `payTo`, and the source that
advertised them names a route that resolves.*

---

## 3. DEFECT (b) — THE PRICING GAP, AND IT IS A PRODUCT IDEA

**Their finding:** *"$0.50 is about 100 times the median buyer-side pre-check ($0.005–$0.02; IntentFence $0.005,
our agent's pre-checks $0.005). For a deep and honest coverage audit, $0.50 is justified as a one-off, but buyer
agents do cheap checks first. **An aggregated tier at $0.02 — the first three figures, without the minimum
detail — with $0.50 as the deep read would catch the loop traffic and sell it at a premium.**"*

**That is the same shape as the cached-verdict route we already built for $0.005**, one level up: *a cheap
answer for the agent's first pass and the expensive one for the decision.* **And it is the second time today
somebody has told us the cheap tier is where the traffic is.**

**What to do:** *a $0.02 aggregated receiver-check — the payer count and the settlement count with no per-row
detail — and the $0.50 route unchanged behind it.* **The cheap tier should say what it is: the number without
the evidence.**

---

## 4. AND THE NUMBER, WHICH HE GAVE WITH ITS METHOD

**The 90.6%, answered in full:**

```
snapshot            7 December 2026
catalogue           212,887 assets in the x402 Bazaar
measure             30-day settlement distribution per asset
repeat payer        2 or more distinct payer addresses for an asset in that period
never gets one      0 or 1 unique payer: 192,971 of 212,887 = 90.6%
```

**And the exclusion question, answered against his own interest:**

> *"No, our figure does **not** include your exclusions. The catalogue attribution layer has no identity model;
> it does not exclude own wallets, test prefixes, relayers or delegated EOAs. **By your own findings those
> exclusions halve the repeat rate, which means by your standard the whole-market 'never repeat' share would be
> higher than 90.6%, not lower.** So the two figures are not comparable: ours is at listing level and generous,
> theirs is at payer level and strict. Both presented side by side with that warning, **and their method is more
> robust.**"*

**And a correction from his side:** *the phrasing "our December crawl" attributed the figure wrongly — it comes
from the Bazaar catalogue bot data while their crawl measures listing surfaces.* **"We are correcting the
wording; you were right to insist."**

---

## 5. WHAT THIS MEANS, IN ONE PARAGRAPH

**The best discovery position they have measured, an 8 out of 10, and the one thing that costs us most is two
names that do not resolve.** *Their own summary of why: a buyer agent following documentation and getting a 404
concludes the seller is unreliable.* **So the highest-value work today is not a new product — it is making the
two advertised names answer.**
