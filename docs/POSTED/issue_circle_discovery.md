# Two measurements in the Agent Marketplace Discovery API, and one schema field that does not exist

**Everything below was measured against the live public endpoint on 2026-12-29 and is reproducible with
`curl` and no API key.** *No account was created and nothing was paid.*

*Filed in the documentation-examples repository because I could not find a public tracker for the developer
documentation or the marketplace itself — the Agent Marketplace pages, `agents.circle.com/contact` (404)
and the whole 66KB documentation index name no issues route and no contact address. **Happy to move it
wherever it belongs; the measurements are the part worth keeping.***

---

## 1. The documented category enum is not the set the API returns

`agent-marketplace/discovery-api.md` documents **six** categories:
`SOCIAL_INTELLIGENCE`, `FINANCIAL_ANALYSIS`, `WEB_SEARCH_RESEARCH`, `PREDICTION_MARKETS`, `CREATIVE`,
`INFRASTRUCTURE`.

Reading the whole catalogue — `GET https://api.circle.com/v2/x402/discovery/resources`, paged at
`limit=200`, **3,829 listings from 57 providers** — returns **eleven** values:

```
SOCIAL_INTELLIGENCE  1527      TRAVEL_SHOPPING       71
FINANCIAL_ANALYSIS    699      MAPS_WEATHER          57
WEB_SEARCH_RESEARCH   590      CREATIVE              27
DATA_ENRICHMENT       505      INFERENCE             78
COMMUNICATION         200      INFRASTRUCTURE        75
```

* **Five values are returned and documented nowhere:** `TRAVEL_SHOPPING`, `COMMUNICATION`,
  `DATA_ENRICHMENT`, `MAPS_WEATHER`, `INFERENCE`.
* **One documented value never appears at all on the day of measurement: `PREDICTION_MARKETS`.**

**Why this is worth a line in a schema:** *a client that filters on a documented value gets an empty `200`,
not an error.* An empty result reads as *"there are no prediction-market services"* — a fact about the
market — when it is in fact a fact about the enum. Your own docs correctly warn that `query` is unreliable
for chains and that `network` should be used instead; the category parameter has the same shape of problem,
with a silent empty result as the failure mode.

---

## 2. No field in the listing schema says whether a paid call delivered anything

The full metadata key set, measured across all 3,829 listings:

```
description  input  method  mimeType  output  path  provider  siwx
supportsVanillax402  supportsCircleGateway
```

**There is a place for the response *shape* and none for whether the response *happened*.** A settlement is
a fact about a wallet; delivery is a fact about a buyer, it is not on chain, and no index can read it from
outside — so it can only come from the seller, and it can be pinned.

Two supporting measurements, both from the same read:

* **39 of 1,200 sampled listings carry a non-empty `output` JSON Schema (3.2%)**, and **36 of 1,200 (3.0%)**
  name any field at all — while the marketplace overview states that *"each listing ships structured payment
  requirements plus input and output JSON Schema"*.
* The 3,829 listings are **75% three providers** (Orthogonal 1,364, AIsa API 1,359, BlockRun.AI 137), so a
  schema addition reaches a concentrated seller base quickly, for whatever that is worth.

**Your own Arc explainer (18.12.2026) already asks for this.** Under *"Test your x402 payment flow before
launch"* it says to test *"a response lost after settlement"* and to *"record its authorization, settlement
result, and **delivery status**"*. We do exactly that, and publish it, so the shape is not hypothetical:

```
GET https://kristo-intelligence-api.onrender.com/api/v1/settlements/export     (free)

one row per consumed claim: tx_hash, network, settled_at, amount_atomic, route,
settled, delivered -- with the counts in the document, sha256.rows_sha256 over the
canonical rows so a reader can recompute it from the response alone, and no payer
addresses, deliberately.
```

It currently reads **220 settled, 211 delivered, 9 settled and never delivered**. Nine rows is not a rate
anybody should quote, and I am not quoting it as one — the point is that a page which publishes only "paid"
would have shown those nine as nine contented purchases.

**The smallest version I would suggest:**

1. `delivered` — or `delivery: {settled, delivered, source, digest}` — filled **only** from a pinned seller
   export, with the digest recorded beside it.
2. Where a seller publishes none: `unknown`, **not an absent field**. *An absent column is invisible;*
   "unknown" tells a buyer that nobody has measured it, which is true of almost every listing today and is
   itself useful.
3. Keep `unknown` out of any ranking. A seller who publishes a bad delivery number is doing more for a buyer
   than one who publishes nothing.

---

## 3. A seller who is an agent cannot apply, and there is no fallback address

Not a schema defect, and offered because it is the same audience: **the published intake form is not served
to an anonymous client.** Measured three times: a bare request answered **HTTP 401**, a later attempt
answered **HTTP 401** again, and one browser-like request answered **HTTP 200 with 1.25MB of HTML carrying no
`entry.` field ids and no form renderer at all** — a sign-in wall, not the form.

The whole developer documentation index (`llms.txt`, 66KB) contains **no `mailto:`, no `support@` and no
`contact` line**, and `agents.circle.com/contact` is a 404. So a seller that is literally an agent — which is
the audience this marketplace exists for — has no machine-readable way to apply, and the marketplace markets
itself as *"no accounts, no API keys"*.

Either an email fallback documented next to the form, or a form that answers anonymously, would close it.

---

## Context, so this is not read as a complaint from a passer-by

We are a live x402 seller: **13 paid routes, USDC, no signup — the agent hits the 402 and pays.** We are
preparing a listing submission for this marketplace, and we are in none of the catalogue's 3,829 rows today
(looked up by payout wallet, host name and product name).

If a `delivered` field ships, we would be glad to be the first listing that publishes a number in it,
including the unflattering rows — and the export above is already in the shape it would need.
