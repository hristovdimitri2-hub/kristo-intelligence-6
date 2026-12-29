# Circle's Agent Marketplace, and Arc — measured 29.12.2026

*The owner sent Arc's own explainer, **"What Is x402? How It Works and How It Compares to Traditional Payment
APIs"** (Team Arc, 18.12.2026), and the article ends with advice that this project has been publishing as a
number since November. That is the reason this file exists: the biggest player in our settlement asset is
telling the ecosystem to record the thing we already publish, and we are in none of their directories.*

---

## 1. What the article says, in the one paragraph that matters here

*Under "Test your x402 payment flow before launch":* **"Test a successful purchase, a rejected
authorization, an unavailable facilitator, and a response lost after settlement… The lost response needs the
most care, because a timeout can leave both settlement and delivery unclear. Give each purchase a stable
identifier and record its authorization, settlement result, and delivery status. Buyers should check that
record before authorizing another payment, so a retry doesn't pay twice. Sellers should give buyers a way to
recover the resource or request a refund."**

**We already publish exactly that record, free and pinned, at
`/api/v1/settlements/export`** — *one row per consumed claim with `tx_hash`, `settled_at`, `amount_atomic`,
`route`, `settled`, `delivered`, a `rows_sha256` a reader can recompute from the response alone, and no payer
addresses.* **Its read on 29.12.2026: 220 settled, 211 delivered, 9 settled and never delivered** — *nine
rows, not a rate, and one of the nine is the kind of call their paragraph is written about.*

*The rest of the article is accurate and unremarkable for us: 402 with `PAYMENT-REQUIRED`, signature and
retry, verify and settle as separate events, facilitator optional, no single required blockchain, and
"neither handles pricing, fulfillment, accounting, or customer support for you".*

## 2. The catalogue, measured from outside — and our absence from it

*`GET https://api.circle.com/v2/x402/discovery/resources` is public, needs no key and no account, and returns
structured listings across 15+ networks. Read whole with `scripts/circle_discovery.py` on 29.12.2026:*

| measured | value |
|---|---|
| listings | **3,829** |
| distinct providers | **57** |
| top three providers | **Orthogonal 1,364 · AIsa API 1,359 · BlockRun.AI 137 = 75% of everything** |
| carrying an `output` JSON Schema | **39 of 1,200 sampled = 3.2%** |
| of those, naming any field | 36 = 3.0% |
| categories returned | **11** |
| categories their docs document | **6** |

**We are not in it, looked for three independent ways:** *`payTo`=<our receiver, read from `config`, never
typed> → **0**; free text `kristo-intelligence-api.onrender.com` → **0**; free text `kristo` → **0**.*
**Three searches, one answer, and that is the point of doing three: a single query that returns nothing is
not evidence of absence.**

**Two defects in their catalogue, both the class this project keeps finding in other people's data:**

1. **The published category enum does not match what the API returns.** *Their Discovery API documents six
   categories (`SOCIAL_INTELLIGENCE`, `FINANCIAL_ANALYSIS`, `WEB_SEARCH_RESEARCH`, `PREDICTION_MARKETS`,
   `CREATIVE`, `INFRASTRUCTURE`); the catalogue actually returns eleven, adding `TRAVEL_SHOPPING`,
   `COMMUNICATION`, `DATA_ENRICHMENT`, `MAPS_WEATHER` and `INFERENCE` — **and never returns
   `PREDICTION_MARKETS` at all on the day it was measured.** A client that filters on a documented value gets
   silence rather than an error.*
2. **No field anywhere in the schema speaks to delivery.** *The full metadata key set measured across all
   3,829 listings is `description, input, method, mimeType, output, path, provider, siwx,
   supportsVanillax402, supportsCircleGateway`.* **So the largest USDC directory's own schema has a place for
   the response shape and none for whether the response happened** — *which is §CX's ask pointed at a bigger
   directory, and the third independent sighting of the same missing column.*

## 3. Getting in, and the one part that is not ours to decide

*Their own "Get listed" page, read in Markdown from their docs host:* **prerequisites are that the service
answers an unpaid call with 402, publishes an OpenAPI spec, and has a confirmed payout wallet; the route is
an intake form at `https://forms.gle/7YFzvdmMcn1JH5tF6`, then manual review, and the payout wallet is
sanctions-screened during that review.**

**We meet all three prerequisites on Base already:** *13 declared resources answering 402 unpaid
(`unpaid_probe_host.py` measures exactly this), a 23-path `/openapi.json` of which 13 carry
`x-payment-info`, and a payout wallet we control.*

**The one step that is the owner's and not mine: submitting the receiver address for sanctions screening
publishes it to a third party.** *This project's standing rule is that `payTo`, the receiver and the 402
envelope are untouchable without owner approval, and that rule is exactly about this.* **Everything else is
prepared: endpoint URL, description, category (`FINANCIAL_ANALYSIS`), tags, the OpenAPI URL, and the price
range. The question is one line — do we submit `payTo` to Circle's review?**

## 4. The second network, and its real price

*Arc mainnet settles x402 today, and a third-party facilitator makes it cheap to try:* **Arclight runs an
open x402 v2 facilitator at `x402.arclight.finance` on `eip155:5042` — scheme `exact`, USDC and EURC,
EIP-3009 authorizations, no signup, and *every receiving wallet gets 1,000 free settlements, once*; after
that a settle costs the gas actually used × 1.30, billed to the seller in credits at $0.001 each, minimum
$1.** *The buyer needs no key, no gas and no allowlist.*

**So a first thousand paid calls on Arc would cost us nothing in settlement fees** — *and the change is
additive: a second entry in the `accepts[]` array, which is the documented way to offer more than one rail
("a buyer can only pay from a blockchain where you accept it"), and it is what their seller guide recommends
explicitly.* **It also touches the 402 envelope, so it is approval-gated by our own rule and staged as
additive-with-tests rather than as an edit.** *Not attempted in this session: the envelope is where every
dollar this service has ever earned is decided, and it is not the thing to change at the end of a long day
without the owner awake.*

## 5. What was done, and what waits

* **Done:** the catalogue was read whole; our absence was measured three ways; two defects in their published
  metadata were measured; the listing prerequisites were checked against us; the Arc facilitator's terms were
  read and priced; `scripts/circle_discovery.py` was written so all of it is re-runnable, with the same limit
  printed on every run that `unpaid_probe_host.py` prints — *presence is not a quality score.*
* **Waits on the owner:** the intake submission (his receiver address, sanctions-screened), and separately
  whether Arc becomes a second accepted network.
* **Waits on nobody:** *the delivery column, which is worth proposing to Circle itself* — *their article
  already tells sellers to record it and their schema has nowhere to put it, which is the shortest possible
  argument for adding one.*
