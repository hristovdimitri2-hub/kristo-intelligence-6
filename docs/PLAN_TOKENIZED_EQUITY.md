# Plan: a tokenised-equity product, built from the code we already run

**Written 15.12.2026 at the owner's instruction:** *"we have to react immediately… we see a market that is
starting to grow. We have to stay current… I want that product. Make a plan."*

**The honest starting point, measured this week:**

* **Tokenised stocks on Base grew 27 → 50 → 95 in nineteen days** (25 Nov, 30 Nov, 14 Dec), across all eleven
  sectors, trading 24/7. *Four separate signals named it on one day: `@bankrbot`, `@por_lo`, `@mamo`,
  `@nansen_ai`.*
* **We have no product for it.** Every route we sell is about crypto pairs.
* **But the chain reads we already run are not asset-class specific.** `whaleflow` reads USDC transfers above a
  threshold; `verify-seller` reads a receiver's incoming transfers. **Tokenised equities settle in the same
  USDC, on the same chain, in the same logs.**

**So the plan is not "build a stock market product". It is: teach three existing reads to name a new asset
class, then sell the name.** *A label first, a route second, a census third — and each step is shippable on
its own.*

## What makes this affordable, in numbers

The subscription question that killed the $0.005 price (§51) was cost per call: **a seven-day window is 60
chunks of `eth_getLogs`, 63 requests measured, and at a paid RPC tier that is $0.0063 a call.**

**This product's read is cheaper by construction:** scanning USDC transfers and filtering the result against
a **known contract set** costs **one pass over the window — about 12 requests for seven days — regardless of
how many stocks exist.** *Filtering by a set of addresses in one `eth_getLogs` is not possible; reading the
transfers once and matching them in memory is, and that is the difference between twelve requests and a
thousand.*

**Twelve requests at $0.0001 each is $0.0012 a call — which is survivable at the floor price.**

---

## Phase 0 — name what we already see (hours, no new route)

**Goal:** the existing `whaleflow` response says when a large USDC flow is a tokenised-equity trade.

1. **A registry of tokenised-stock contracts.** `services/tokenized_equities.py`: address → symbol, sector,
   issuer, and **the date the listing entered the registry** — *so a flow can say which version of the
   universe it was read against, the same rule every figure in this project follows.*
2. **A label in the response.** `whaleflow` gains `asset_class`: `crypto` (today) or `tokenized_equity` with
   the symbol, when either side of the transfer is a registry address.
3. **A test that would have failed before:** a fixture flow to a registry address must come back labelled, and
   a flow to a random address must not.

**Definition of done:** a real `whaleflow` call returns the symbol for a registry flow, and the registry's
`universe_as_of` date appears in the response.

**Cost:** no price change, no new route, ~12 requests unchanged.

## Phase 1 — a route that sells the flow (days)

**`/api/v1/equity-flow`** — *the same read, sold as its own answer.*

* **Input:** `symbol` (optional), `hours` (default 24, max 168), `min_usd`.
* **Output:** per symbol — inflow, outflow, net, count, distinct senders, largest single trade, **the window
  actually read**, and **the registry version**. *The same shape and the same honesty fields as `whaleflow`,
  because a second shape is a second thing to keep true.*
* **Declared inputs** — the rule `test_declared_input_matches_handler.py` enforces: `symbol`, `hours`,
  `min_usd` must appear in both `properties` **and** the advertised `example`.
* **Bazaar extension** with an output example, so an agent sees the shape before paying.

**Definition of done:** the route answers 402 with the right amount and the live `payTo`; passes
`x402conf resource`; appears in `/.well-known/x402`, `openapi.json` and the agent catalogue; and its
conformance and declared-input tests are green.

**Price:** *the owner's decision — it is on the do-not-touch list.* **The measured cost ($0.0012 a call) is
the input to that decision, not a substitute for it.**

## Phase 2 — the census, which is our identity (a week, and the one that lasts)

**`/api/v1/equity-census`** — *not flows; the universe itself.*

* every tokenised equity on Base: symbol, sector, issuer, contract, **supply**, **holders**, **first seen**;
* **the delta against the previous census** — *"95 today, 50 on 30 November"* — because a growing category's
  most valuable number is its growth rate;
* **and the same rule as `demand_census`: the snapshot is archived, and the archive is the product history.**

**Definition of done:** a monthly snapshot in `snapshots/`, an archived previous edition, and a test that the
census and its delta agree.

**Why this one matters more than the route:** *a flow is a reading; a census is a record.* **This project's
durable asset is the record.**

---

## What we will NOT do, and why

* **We will not build a price oracle for equities.** *A reference price needs an external feed, which is a
  cost and a dependency, and `whaleflow`'s existing label already tells a buyer most of what a spread would.*
* **We will not launch at a price that cannot survive twelve requests.** *§51 measured what a scan costs; a
  route priced below its own cost is a way to lose money faster with more volume.*
* **We will not call it a stock market product until the registry's coverage is measured.** *Ninety-five
  contracts is a claim about our registry, not about the market; the census is how the claim gets earned.*

## Order of work, and what decides each step

1. **The registry and the label** — *this week's cheapest move, and it makes Phase 1 a wrapper.*
2. **`equity-flow`** — *only after the label is proven on live data, because the route sells what the label
   found.*
3. **The census** — *and it is the one that keeps earning after the category stops being new.*

## The honest risk

**The category is nineteen days old and growing in batches of 27, 50 and 95.** *It may consolidate, or the
issuers may settle on one chain and leave Base. If it does, the registry and the label cost us days, and the
census becomes a one-edition record — which is still worth having and still ours.*

**What it must not become is a tenth route that nothing calls.** *The median service on this rail gets two
calls a month; we measured that. So the test of this plan is not "did we ship a route" — it is "did the label
appear in a call we were already serving".*
