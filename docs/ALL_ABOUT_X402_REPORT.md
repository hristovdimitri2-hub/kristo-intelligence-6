# "All about x402" (Four Pillars, 2026) — a reading for a small live x402 seller

**Purpose of this document.** A 131-page industry report on x402 was read in full and
assessed against one concrete business: a live x402 API on Base
(`kristo-intelligence-api.onrender.com`), one seller, ~14 paid routes from $0.005 to
$25, whose product is pre-payment verification of a seller (`/api/v1/verify-seller`,
`/api/v1/receiver-check`) and a published measurement of the x402 demand side
(`/api/v1/demand-census`, `/api/v1/census-delta`).

**Page convention.** Citations are `p. N`, where *N* is the page number in the
`===== PAGE n =====` markers of the extracted text, which equals the physical PDF page.
The report's own printed footer is N − 1 (its printed "Page 01" sits on PDF p. 2). Every
page number below was re-checked programmatically against the extraction after drafting.

**How this document distinguishes what it read from what it inferred.** Statements about
the report are findings and carry a page. Recommendations in §7 are marked
**[suggestion]**. Anything not found is written "not found" together with the search that
was run (§6).

---

## 1. What the report is

- **Title:** *All about x402*. **Author:** Junhyeok Yoo, Four Pillars / Researcher.
  **Publisher:** Four Pillars (© 2026. Four Pillars. All Rights Reserved). p. 1, p. 131.
- **Date:** the cover states 2026 (p. 1); no month is given. Internal evidence places the
  writing in or after September 2026: the foundation membership list is compiled "as of
  September 7, 2026" (p. 21) and the newest observed market figure is "as of September 8,
  2026" (p. 88). A data snapshot of 4 August 2026 drives the quantitative model (p. 92,
  p. 96).
- **Length:** 131 PDF pages, of which 129 are numbered; p. 131 is the back cover with
  contact details. The extracted text is ~237,000 characters over 4,847 lines.
- **Contact details the publisher supplies:** `4pillars.io/en`, `x.com/FourPillarsFP`,
  `@JunYooo`, `@Jun_Yoo`, `Jun@4pillars.io` (p. 131).
- **What it sets out to answer.** The cover states the scope: "Explore the x402 protocol
  from its core architecture and extensions to the future of agentic commerce. This
  analysis addresses key market questions, identifies ecosystem value-capture layers, and
  examines how big tech is strategically responding." (p. 1). The Writer's Comment frames
  the central question as "what transactions become possible when payment becomes part of
  the web's request-and-response flow, and who can capture economic value in the process"
  (p. 2), and closes on demand: "The next question is which transactions recur on this
  common standard, and which services create sustained demand." (p. 4).
- **Structure, with page ranges.** Writer's Comment (p. 2–4) · Key Takeaways (p. 5–6) ·
  §0 Perspectives on x402, four invited comments (p. 8–11; chapter divider p. 7) ·
  §1 HTTP-native payments (p. 13–23; divider p. 12) · §2 How x402 works, including the
  seven named extensions (p. 25–53; divider p. 24) · §3 Main questions: SVM, card networks,
  facilitators (p. 55–65; divider p. 54) · §4 x402 in agentic commerce, including the
  scenario model (p. 67–104; divider p. 66) · §5 Governance and accountability
  (p. 106–109; divider p. 105) · §6 Infrastructure platforms: Cloudflare, AWS, Google,
  Fastly (p. 111–124; divider p. 110) · §7 Ecosystem perspectives, a ten-question Q&A
  (p. 126–130; divider p. 125).
- **Contributors, §0:** Kevin Leffew, x402 co-author, Coinbase (p. 8); Richard Widmann,
  Global Head of Strategy, Web3 and Digital Assets, Google (p. 9); Raj Parekh, Head of
  Payments and AI, Monad Foundation (p. 10); "shafu", Agentic Commerce, Circle (p. 11).
  **Contributors, §7:** Leffew, Parekh, Widmann, Jing Yi Tan "Cookies" (Monad Foundation),
  Michael Blau (dripstack.com), Jesse Chung (Seal) — p. 126.
- **Data sources credited for observed or forecast numbers:** Gartner (p. 73, p. 82, p. 84),
  Deloitte (p. 86), Juniper Research (p. 88), EMARKETER via Shopify (p. 88), Allium x402
  dashboard (p. 95, p. 96), Artemis (p. 92), BaseScan (p. 96), W3C (p. 13), and — for
  governance — the IMF, the UK CMA and Korea's KFTC (p. 107).

---

## 2. Its treatment of demand — the most important section

### 2.1 The author's stated method: refuse volume as evidence of demand

The Writer's Comment contains the governing passage, verbatim (p. 2):

> "I deliberately avoided explaining x402's growth primarily through current transaction
> counts and payment volume. Without sufficiently distinguishing transactions designed to
> inflate metrics—Gamed Transactions—and test calls from actual service purchases, growing
> volume does not reveal how much comes from sustained demand. Before treating those
> metrics as evidence of adoption, I considered it necessary to examine the conditions
> under which substantive transactions can emerge."

This is the report's own statement of the problem the seller above sells an answer to, and
it is the only place where "Gamed Transactions" is defined as a category. The term appears
**once**; it is never used again in the 131 pages (case-insensitive search for `gamed`,
`inflate`, `wash`, `self-deal`, `test call`, `test key`, `synthetic`: seven hits in total,
enumerated in §2.5).

Immediately afterwards the author separates the two kinds of number in his own model
(p. 2):

> "That led to a deliberately ambitious set of scenarios. Some observed data serves as a
> reference for payment-size distributions and cost conversions, while future market size
> is estimated through assumptions about delegated payment authority and the adoption of
> payment networks."

Read plainly: in this report the **observations** are payment-size distributions and cost
conversions, and everything about future market size is **assumption-driven**. The author
states this before presenting any number, which is the single most useful feature of the
report for a seller whose own pitch is honesty about scale.

### 2.2 Where the report states conditions instead of a conclusion

- p. 4 (closing line of the Writer's Comment): "The next question is which transactions
  recur on this common standard, and which services create sustained demand."
- p. 6 (Key Takeaways): "Evidence that this expansion translates into sustained adoption
  should come from services that generate repeat purchases and lasting demand."
- p. 23 (§1.4): "Foundation membership alone does not guarantee product integration or
  transaction volume." Written directly beneath the 51-organisation membership list, this
  is the report's guard against reading governance participation as demand.
- p. 63 (§3.2.3), on card acceptance: "Adoption remains early, with no complete standard or
  broadly commercialized implementation yet in place."
- p. 72 (§4.2): "Market forecasts are positive and several experiments are under way, but
  the pace of development will depend on how much payment authority people are willing to
  delegate to agents."
- p. 89 (§4.3.4): "T3 accounts for 95.6%–96.5% of total x402 payment volume across the
  three scenarios. **This is the model's central conclusion.**" — the conclusion is about
  the *structure of the model*, not about observed demand. The same page immediately
  re-frames it: "x402's expansion potential depends more on how quickly T3 markets open for
  agents to purchase APIs, data, models, and compute per request than on the displacement of
  existing B2B checkout."
- p. 93 (§4.4.1), conceding a gap in the report's own model: "the model recognizes
  differences in balance creation across schemes but treats the actual scheme mix and
  replenishment cycles as constrained variables because they cannot yet be measured
  quantitatively."

**Conclusion on demand:** the report does not conclude that demand exists. It states the
conditions under which substantive transactions can emerge, and refuses to treat volume as
evidence of them. That refusal is stated in the author's own voice (p. 2) and re-stated as
a key takeaway (p. 6). The only *measured* ecosystem-wide figures are on p. 88 and p. 96,
and both are labelled as cumulative observations with a date, not as growth rates or
adoption claims.

### 2.3 Every figure the report gives for volume, revenue, seller counts or per-seller earnings

**Observations (measured, with the date and the source the report credits):**

| Figure | As of | Source credited by the report | Page |
|---|---|---|---|
| "$54.28M in cumulative x402 payment volume", listed under the heading "Current observed volume" | September 8, 2026 | **no source credited in the text** | p. 88 |
| "$52.47M in cumulative payment volume and 233,008,604 transactions across 66 weekly observations" | fixed snapshot, August 4, 2026 | Allium x402 dashboard | p. 96 |
| "99.91% of cumulative x402 payment volume had settled in USDC" | August 4, 2026 | Artemis | p. 92 |
| Payment-size distribution: "Payments below $0.10 account for 86.78% of transaction count but only 9.39% of dollar volume. Payments of $10 or more account for 0.15% of transaction count and 35.72% of dollar volume." | cumulative, Allium snapshot of August 4, 2026 | Allium x402 dashboard | p. 95 |
| Weighted average payment size, "$0.2251848 per payment" | derived from the August 4, 2026 snapshot | Allium, weighted by the author | p. 95 |
| Base average network fee, "$0.0057" | August 4, 2026 | BaseScan | p. 96 |
| Amazon Rufus: "more than 300 million customers used Rufus, and the company estimated that it contributed about $12B in annualized incremental sales" | Amazon Q4 2025 results | Amazon, as reported | p. 70 |
| Visa stablecoin settlement: "expanded support to nine blockchain networks, including Base, and recorded an annualized settlement volume of $7 billion" | April 2026 expansion; US launch December 2025 | Visa, as reported | p. 59 |
| x402 Foundation participation: "at least 40 organizations were participating" at the July 14, 2026 operational launch; "51 organizations" in the list compiled for the report | July 14 / September 7, 2026 | the report's own compilation | p. 21 |
| TSC roster: representatives from Coinbase, Cloudflare and Stripe | undated, "currently" | the official repository, as read by the report | p. 107 |

**Not found.** The report gives **no seller count, no endpoint or listing count, no
per-seller earnings figure, no median or average seller revenue, and no count of paying
addresses or distinct buyers.** Searched for: `median`, `per-seller`, `seller count`,
`number of sellers`, `endpoints listed`, `revenue per`, `four cents`, `x402stats`,
`unique buyer`, `distinct buyer`, `active sellers` — the only hits are qualitative and are
listed in §2.5. This is a verified absence, not an oversight: the report's quantitative
apparatus is built bottom-up from transaction size and event counts (p. 94–96), so a
seller-level distribution was never derived.

**Estimates and scenarios are labelled as such by the report.** All §4.3 and §4.4 figures
are scenario outputs; each is set out with its assumption in §5 below. The report's own
caution at p. 99: "These figures should therefore be read as scenario values that share the
same proxy, not as chain-specific forecasts."

### 2.4 What it says about who is actually paying

The report **never identifies payers**. It names no buyer, wallet, paying address, customer
segment or buyer count. The closest it comes is indirect:

- p. 95 — the only distributional statement about payments: most are tiny (86.78% of count
  below $0.10, 9.39% of volume) while a very small tail carries the dollars (0.15% of count
  at $10 or more, 35.72% of volume). This describes payment sizes, not payers.
- p. 42–43 — the only mechanism that observes buyers by name: the CDP Bazaar ranking
  "considers relevance, the number of unique buyers and successful payments observed by the
  CDP Facilitator, recency of use, and metadata completeness" (p. 43). No figure is given.
- p. 128 (Jesse Chung, contributor): "Service provider quality. Half the services listed in
  the directory today are failing or gone. The supply and demand curve hasn't matured yet,
  and because these are micropayments, there isn't enough revenue behind any individual
  provider to justify holding a high quality bar." Offered as an opinion, not a measurement.
- p. 130 (Kevin Leffew, contributor, asked in Q8 which metrics determine success): "Total
  Payment Volume, Total Transaction volume." This is the direct counter-position to the
  author's method, printed in the same document: an x402 co-author names the two metrics the
  author deliberately refused to rely on.

### 2.5 Every other place the report develops the demand-measurement argument

- **p. 18** — the historical precedent and the earliest demand argument in the report. On
  21.co in 2016: "On the demand side, there were also too few use cases in which software
  independently discovered suppliers and purchased resources." Demand, not the rail, is what
  the report says failed the first attempt.
- **p. 20** — the four conditions that changed by 2025: "Low-cost chains and facilitators
  reduced settlement overhead, dollar stablecoins stabilized pricing, foundation models with
  MCP and A2A supported autonomous purchasing, and existing APIs and cloud infrastructure
  provided distribution." Conditions for demand, stated as conditions.
- **p. 45 (§2.3.2, Builder Code)** — the only technical section that addresses metric
  inflation, and it is about attribution: "The registry proves ownership of the code. It
  does not prove that the owner generated the payment or that transaction volume was not
  inflated through self-dealing. A reward system must also apply policies such as
  payment-level signatures and self-dealing detection."
- **p. 42 (§2.3.1, Bazaar)** — discovery is distinguished from quality: "A listing shows
  that a service exists and how to call it, but does not guarantee availability or output
  quality." And no single catalogue is authoritative: "Bazaar is not a single global
  registry. Each facilitator operates its own catalog and registration policy, so search
  coverage and ranking may differ."
- **p. 67 (§4 intro)** — the cost of verification is written into the delegation decision:
  "Companies must define what resources an agent may purchase and how much it may spend,
  while considering the cost of verifying counterparties and outcomes." Volume is bounded by
  the cost of checking who you are buying from.
- **p. 74–75 (§4.2.1)** — the two-level trust framing and the post-payment verification
  statement: "After payment, users must also be able to verify that the purchased service
  was delivered under the promised conditions. Operating records of supplier quality and
  availability can help assess the reliability of the service being called…" (p. 75).
- **p. 88–89 (§4.3.4)** — the observed-volume bullet ("Current observed volume: $54.28M …
  as of September 8, 2026", p. 88) and the comparison benchmarks: the scenarios are "0.10%,
  0.37%, and 1.03%" of Juniper's $186T global B2B 2025 figure (both p. 89).
- **p. 109 (§5.2)** — the appetite limit on demand: "the blockchain records the execution
  and order of fund movements. That record alone does not automatically establish the user's
  purchase intent, actual product delivery, or grounds for a refund—a limitation visible in
  x402 transaction records onchain." Demand that cannot be evidenced after the fact cannot
  be delegated against.
- **p. 127 (Kevin Leffew, Q2)** — on durability: "Ranking that weights real economic usage
  over a rolling window creates a genuine incumbency advantage, because a new endpoint can't
  buy its way to the top of a usage-weighted index."
- **p. 130 (Jing Yi Tan, Q9)** — a measurement framework for agent trust, answering "in what
  unit should trust be measured": "they should be measured against a policy envelope",
  listing "a) Budget adherence… b) Task success… c) Path variance…"; and (Q7, same page) the
  unresolved liability question: "A key constraint is 'who is liable for mistakes' when
  agents make payments."

---

## 3. Trust, verification, discovery, reputation, identity, spend-control and accountability layers

Completeness note: this is every named company, project, product and standard the report
places in, or credits to, these layers. The p. 21–22 membership rosters are included in full
because the report itself treats the roster as the governance layer. Format: name — page —
what the report says it does — status as the report describes it. [shipping] = the report
describes it as operating, implemented or specified today; [planned] = announced, in
preview, waitlisted or "preparing"; [speculative] = the author's own model, or a proposal
with no named implementer.

### 3.1 Governance and the specification (the neutral core)

| Name | Page | What the report says it does | Status |
|---|---|---|---|
| x402 Foundation | p. 21, p. 63, p. 106–109 | joint standardization of x402; "a Linux Foundation Directed Fund" (p. 106) with the technical project as "x402, a Series of LF Projects, LLC" | [shipping] |
| Linux Foundation | p. 21 | announced the x402 Foundation on April 2, 2026, alongside plans to contribute Coinbase's protocol | [shipping] |
| Governing Board | p. 106 | "budget execution, membership management, external activities, legal coordination, and conformity-program administration"; trademarks held centrally by LF Projects, LLC | [shipping] |
| Technical Steering Committee (TSC) | p. 107 | "specification development, code, release approval, subprojects, security-reporting procedures, and working groups"; the Board "cannot set the direction of the technical project at its own discretion" | [shipping] |
| TSC roster — **Coinbase, Cloudflare, Stripe** | p. 107 | "The TSC roster in the official repository currently consists of representatives from Coinbase, Cloudflare, and Stripe" | [shipping] |
| Card Acceptance Working Group | p. 63 | "established … to develop card-payment infrastructure for x402"; four areas "must nevertheless be established" before card payments are widely usable, including "Operating rules: Standardize transaction retries and dispute-resolution procedures" | [planned] |
| IMF research note (April 2026) | p. 107 | the tension between probabilistic AI behaviour and payment infrastructure requiring deterministic processing; intent, authorization and settlement examined separately | external, referenced |
| UK Competition and Markets Authority guidance (March 2026) | p. 107 | existing consumer-protection duties also apply to businesses using AI; test before deployment, monitor, intervene | external, referenced |
| Korea Financial Telecommunications & Clearings Institute (KFTC) brief (March 2026) | p. 107 | three legal questions: to which user a payment request should be attributed; when advance delegation qualifies as an individual transaction instruction; how responsibility for agents' private keys and wallets should be allocated | external, referenced |
| The author's proposed operating structure | p. 107 | "manages agent permissions and spending histories together and blocks further execution when anomalies appear" | [speculative] |

**Premier members (17)** — p. 22: Adyen, AWS, American Express, Circle, Cloudflare,
Coinbase, Fiserv, Google, Mastercard, Monad Foundation, MoonPay, Ripple, Shopify, Solana
Foundation, Stellar Development Foundation, Stripe, Visa.

**General members (24)** — p. 22: Aleo, Arkham, Fireblocks, Galaxia Moneytree, Hecto
Financial, Injective, KakaoPay, Kite AI, LayerZero Labs, Merit Systems, NEAR Foundation,
Orthogonal, Polygon Labs, Quant Network, SKALE, t54 labs, utexo, World Liberty Financial,
zerohash, Cyclops, ETHGAS, LEDGER, Celestia, Satoshi Holdings.

**Associate members (10)** — p. 22: BSV Association, Cardano Foundation, Casper, Japan
Contents Blockchain Initiative (JCBI), OMA3, PPPA, INFTF, Concordium, Hedera, MAG.

The report's reading of the roster (p. 22): "Card networks, payment providers, cloud and
commerce businesses, stablecoin issuers, and blockchain foundations participate. The
significance lies in governing a shared specification through which different rails can use
the same x402 payment interface." The counterweight follows on the next page (p. 23):
"Foundation membership alone does not guarantee product integration or transaction volume."

### 3.2 Discovery, catalogues, registries and directories

| Name | Page | What the report says it does | Status |
|---|---|---|---|
| **Bazaar** (x402 extension) | p. 42–43 | "Connects descriptions, input and output schemas, and payment terms for x402-enabled paid APIs and MCP tools to a searchable catalog"; a seller declares via `declareDiscoveryExtension`; the facilitator registers the metadata asynchronously after the first successful settlement and reports status in the `EXTENSION-RESPONSES` header | [shipping] — one of the seven official extensions listed "as of August 2026" (p. 41) |
| **Coinbase CDP Facilitator / CDP Bazaar** | p. 42–43 | "a representative implementation" (p. 42) that operates the catalogue; ranking "considers relevance, the number of unique buyers and successful payments observed by the CDP Facilitator, recency of use, and metadata completeness" (p. 43) | [shipping] |
| **CDP Bazaar MCP server** | p. 43 | "connects discovery to the subsequent call": `search_resources` to find, `proxy_tool_call` to call; if payment is required the x402 client creates a payload and repeats | [shipping] |
| **Builder Code** (extension, ERC-8021 Schema 2) | p. 44 | records application / client / facilitator codes in the `a`, `s` and `w` fields, CBOR-encoded into settlement calldata; supports "analysis of facilitator market share, routing paths, partner combinations, contribution by distribution channel, cross-platform usage, and customer retention" | [shipping] |
| **Base Builder Codes** | p. 45 | "issues each code as a unique ERC-721 and links the code owner and reward address in an onchain registry"; an indexer can extract the code, check registration, exclude unregistered codes and assign rewards | [shipping] |
| **x402 Bazaar via AWS AgentCore Gateway** | p. 119 | AWS "supporting Coinbase's x402 Bazaar MCP server through AgentCore Gateway" so agents can "discover paid services needed for a task and proceed to payment" | [planned] — tied to the AgentCore preview |
| **"the directory"** | p. 128 | named only as "the directory" in a contributor's answer about service quality. **No directory, marketplace or catalogue is named or credited anywhere else in the report.** | unspecified |
| **Integrated gateway** and **open index and router** | p. 103–104 | two archetypes, not named products: an integrated gateway that intermediates search, credentials, request transformation, payment and API calls; and an open index and router that recommends a route while the client pays the supplier directly | [speculative] as archetypes; the layer's revenue figures are the author's assumptions (p. 104) |

### 3.3 Identity, authentication, evidence and spend control

| Name | Page | What the report says it does | Status |
|---|---|---|---|
| **Sign-In-With-X (SIWX)** | p. 46–48 | "a chain-neutral wallet-authentication method based on CAIP-122" (p. 46); proves control of an address and compares it with the server's purchase records; "An SIWX signature does not prove a purchase by itself. The server's records determine whether a purchase occurred" (p. 46); "The facilitator does not participate in this authentication process" (p. 48) | [shipping] — official extension |
| **Payment-Identifier** | p. 45–46 | idempotency key grouping retries under one logical request; "standardizes only the format used to carry the ID. The server must implement the store, locks, and idempotency of subsequent work" (p. 46) | [shipping] — official extension; implementation burden on the seller |
| **Signed Offers & Receipts** | p. 49–50 | the server issues a Signed Offer before payment and a Signed Receipt after settlement; the receipt "records the server's claim that it confirmed the payer's payment and completed delivery" (p. 50); usable "for audits and dispute handling" (p. 49) | [shipping] — official extension |
| **EIP-2612 Gas Sponsoring** | p. 50–52 | replaces the initial `approve()` with an offchain `permit()`; the facilitator calls `settleWithPermit()`; "Because approval and payment occur in one transaction, a payment failure also reverts the permit state change" (p. 51) | [shipping] — official extension |
| **ERC-20 Approval Gas Sponsoring** | p. 52–53 | the facilitator funds gas and submits the buyer-signed `approve()`; "The facilitator must manage the buyer account's nonce, gas fee, approval inclusion order, and allowance state" (p. 53) | [shipping] — official extension |
| **Uniswap Permit2** | p. 40, p. 51 | the general transfer path for ERC-20s that do not implement EIP-3009, with authority bound to amount, nonce and deadline | [shipping] |
| **CAIP-2** | p. 28 | network identifier format `namespace:reference`, e.g. `eip155:84532` for Base Sepolia | [shipping] |
| **CAIP-122** | p. 47 | the base standard for SIWX wallet authentication | [shipping] |
| **EIP-3009 / EIP-712 / ERC-7710** | p. 29, p. 40 | three EVM authorization paths; "the facilitator checks different items: nonce, allowance, or delegation terms" (p. 40) | [shipping] |
| **Cloudflare — Account Wallet and Virtual Wallet** | p. 116–117 | announced August 2026: the Account Wallet is "the unit in which a person manages funds and policies", a Virtual Wallet is "the unit through which an agent spends under those policies", with permitted merchants, spending limits and per-transaction maximums; agents access virtual wallets with API keys (p. 116) | [planned] — "deposits, withdrawals, and virtual-wallet issuance presented as forthcoming features" (p. 118) |
| **Cloudflare — `cloudflare.pay`** | p. 117 | "an identifier through which counterparties reference accounts" | [planned] |
| **Cloudflare — Web Bot Auth** | p. 117 | "identifies the requester"; combined with wallet policies and payment networks along the request path so sellers "verify both the requester and the payment terms" | [planned] |
| **AWS — Payment Instruments / Payment Sessions / `ProcessPayment`** | p. 118–119 | the instrument is a connected embedded wallet; the session defines the period and an optional spending budget; `ProcessPayment` checks the request against the budget and returns signed payment proof (`PROOF_GENERATED`), after which the client repeats the request and the merchant side verifies and settles | [planned] — "announced in preview on May 7, 2026" (p. 118) |
| **Google — AP2 (Agent Payments Protocol)** | p. 70, p. 121 | "records the user's intent and payment authority through electronically signed mandates" and is "a higher layer that connects to payment methods such as cards or x402" (p. 70); `CartMandate` / `PaymentMandate` in the A2A embedded mode (p. 38) | [shipping] — announced September 2025 (p. 121) |
| **Google — AP2 Bring Your Own Identity (BYO ID)** | p. 121 | "connecting external identity systems to authorization information"; participants verify "approval and delegation using user credentials from external issuers trusted by the verifier" | [shipping] |
| **Google — UCP (Universal Commerce Protocol)** | p. 122 | "a common standard for exchanging commerce capabilities and checkout state between services"; merchants publish capabilities, platforms inspect them, and the AP2 mandate extension is negotiated per session | [shipping] |
| **Visa — Trusted Agent Protocol (TAP)** | p. 59 | "preparing systems that connect agent identity, user delegation, and payment authorization to existing card networks" | [planned] |
| **Visa — Visa Intelligent Commerce (VIC)** | p. 59 | as above; also used in the Nevermined demonstration | [planned] |
| **Mastercard — Agent Pay** | p. 59 | "preparing systems that connect agent identity, user delegation, and payment authorization to existing card networks" | [planned] |
| **Mastercard — virtual-card platform** | p. 71 | "provides controls for spending limits, transaction limits, and validity periods" | [shipping] |
| **American Express — One AP** | p. 71 | "a company sets spending limits and expiry dates on virtual cards for supplier payments and manages recurring payments" | [shipping] |
| **MetaMask Agent Wallet** | p. 100 | cited for "spending limits and permitted-protocol settings" | [shipping] — illustrative |
| **OKX Agentic Wallet** | p. 100 | cited for "automated x402 payments and support for up to 50 subwallets" | [shipping] — illustrative |
| **Crossmint** | p. 100 | "connecting wallet funding with delegated payment authority" | [shipping] — illustrative |
| **Circle Agent Stack** | p. 92, p. 94 | "connects wallets, service discovery, and a nanopayment layer" (p. 92); "connects budget management in agent wallets, USDC-based service discovery, and gateway nanopayments funded by prepaid USDC in one pipeline" (p. 94) | [shipping] |
| **Nevermined — `nvm:card-delegation`** | p. 59–60 | an April 8, 2026 announcement: the cardholder delegates authority (total budget, per-transaction limit, permitted merchants, expiry), Nevermined issues a signed token, verifies its signature, expiry and scope, then processes the card payment through Visa and a PSP; "performs a facilitator-like role" (p. 60) | [planned] — "rather than a standard card-payment scheme shared by multiple providers" (p. 60) |
| **MPP (Machine Payments Protocol)** | p. 60 | "uses Payment HTTP Authentication to exchange pricing terms and payment credentials"; server identifies the method via `method` and the processing approach via `intent` | draft |
| **"Card Network Charge Intent for HTTP Payment Authentication"** (Visa, J. Brans) | p. 60 | "defines a one-time card-payment procedure using the card and charge combination"; encrypted network token, JWE, `Authorization: Payment`, `Payment-Receipt` | draft specification |
| **TSP (Token Service Provider), Client Enabler, Server Enabler** | p. 61 | the card flow's roles: network-token issuance and dynamic authentication data; buyer-side credential creation; merchant-side decryption and card authorization | draft |
| **VGS** | p. 59 | named in the Nevermined demonstration alongside Visa Intelligent Commerce and existing PSPs | [planned] |
| **Skyfire** | p. 124 | "Fastly Compute verifies agent-identification credentials and payment signals supplied by Skyfire, then applies the result to service-access conditions" | [shipping] — a joint example |
| **Soar** | p. 129 | cited by a contributor as a company adding a pay-per-use option alongside free / starter / enterprise tiers | [shipping] — a contributor's assertion, not measured by the report |
| **dripstack.com** (Michael Blau) | p. 126 | contributor's organisation; no product described | n/a |
| **Seal** (Jesse Chung) | p. 126 | contributor's organisation; no product described | n/a |
| **21.co / Earn.com / `two1-python`** | p. 15–18 | the 2016 Bitcoin-over-HTTP implementation of the 402 code; a micropayment marketplace where "Developers could register API endpoints and earn and monitor revenue in real time" (p. 17); pivoted to Earn.com, acquired by Coinbase in 2018 (p. 18) | historical |

### 3.4 Facilitators

| Name | Page | What the report says it does | Status |
|---|---|---|---|
| **Coinbase CDP Facilitator** | p. 42, p. 97, p. 98, p. 118 | "a representative implementation" (p. 42); on Solana its exact scheme has the buyer partially sign and the seller or a third-party facilitator add the final `feePayer` signature (p. 97); its published pricing is the report's basic facilitator model — "The first 1,000 onchain facilitator transactions each month are free, each additional onchain transaction costs $0.001, and signature verification is free" (p. 98) | [shipping] |
| **Managed facilitator / self-hosted facilitator / in-process settlement** | p. 64–65 | the three operating models. "The x402 protocol does not require a facilitator" (p. 64). "This spectrum describes the placement of payment-operating responsibility rather than the custody of assets" (p. 65) | [shipping] as a taxonomy |
| **Facilitator extensions (as a class)** | p. 41 | the seven extensions are "divided into resource-server extensions and facilitator extensions according to the implementing party" | [shipping] |

### 3.5 Infrastructure platforms (§6) and the other platform participants

| Name | Page | What the report says it does | Status as described |
|---|---|---|---|
| **Cloudflare — Monetization Gateway** | p. 114–115 | "announced in July 2026, is designed to apply pricing and access policies in front of an origin server" (p. 114); sellers price API paths or resources; "The edge applies pricing and access policies and connects payment confirmation to resource delivery" (p. 114); configured through a dashboard and Terraform; can also "require payment for public paid data and add identity and permission checks for personal accounts or confidential resources" (p. 115) | [planned] — "opened a waitlist" (p. 118) |
| **Cloudflare — crawl-to-referral metric** | p. 113 | Cloudflare's own measure of content-collection requests per visit returned to the source; "This dilemma creates demand for an agent checkout that charges and settles directly for agents' consumption of data" | [shipping] metric |
| **Cloudflare — batch-settlement × `cloudflare:402`** | p. 40 | "a proposed account-based deferred-payment model… HTTP message signatures bind requests to payment commitments. The operator verifies each request's signature, accumulates usage against a billing account, and settles with sellers on a defined billing cycle" | [speculative / proposed] |
| **AWS — AgentCore Payments** | p. 118 | "announced in preview on May 7, 2026, connects Coinbase and Stripe wallet infrastructure to Amazon Bedrock"; "x402 was the initially supported protocol" | [planned] — preview |
| **AWS — AgentCore Gateway** | p. 119 | supports Coinbase's x402 Bazaar MCP server so agents can discover paid services and proceed to payment | [planned] |
| **AWS — WAF Bot Control / CloudFront monetization** | p. 120 | from June 15, 2026: "Sellers can define prices and access rules by path and agent type in a Web ACL attached to CloudFront, returning a 402 response when payment is required"; "WAF integrates external payment services and does not impose an additional fee on content revenue" | [shipping] |
| **Google — AP2 / UCP / A2A x402 extension** | p. 120–122 | "Google's strategy can be interpreted as extending AP2 and UCP to integrate with x402 and connecting those integrations to the use of its AI models, commerce, and cloud services" (p. 122) | [shipping] |
| **Google Cloud + Solana Foundation — Pay.sh** | p. 123 | "announced … in May 2026, supports agents' API purchases. Agents can purchase paid API resources, including Google Cloud services, through x402 and MPP"; "The announced Pay.sh API proxy intermediates access and payment for services including BigQuery, Gemini, and Cloud Run" | [planned] |
| **Fastly** | p. 123–124 | a July 2026 technical series describing "the edge as a policy-enforcement point for agentic commerce" (p. 123); it checks identity, authority and payment signals before requests reach the application, then "chooses whether to respond, block, require further checks, or forward it" (p. 124); "Customers select wallets and settlement providers, while Fastly handles identity checks, payment-condition checks, and request forwarding" (p. 124) | described / [planned] — joint example with Skyfire (p. 124) |
| **Amazon — Rufus** | p. 70 | a T1 case: "answers questions and compares products using product catalogs, customer reviews, and external information. Its Buy For Me function also assists with purchases from external stores" | [shipping] |
| **Alibaba — Qwen** | p. 71 | a T1→T2 case: a January 2026 public test in which users ordered food and booked travel but confirmed the final payment; a May 2026 Taobao integration where users set a target price and preferred seller and "Qwen placed the order automatically when those conditions were met" | [shipping] |
| **Stripe** | p. 68, p. 107, p. 118 | "Stripe divides it into five levels based on the degree of automation" (p. 68); TSC member (p. 107); wallet infrastructure connected to AWS AgentCore Payments (p. 118) | [shipping] |
| **Monad Foundation** | p. 10, p. 22, p. 126–130 | §0 and §7 contributor; "joined as an active contributor" to the x402 Foundation (p. 10) | [shipping] |
| **Solana Foundation** | p. 22, p. 123 | Premier member; Pay.sh with Google Cloud | [shipping] |
| **Base** | p. 28, p. 45, p. 96 | the worked example's rail (`eip155:84532` is Base Sepolia, p. 28); Base Builder Codes (p. 45); Base's average fee of $0.0057 is the report's network-fee benchmark (p. 96) | [shipping] |
| **Solana (SVM)** | p. 55–58, p. 97 | the SVM exact path, with the three verification duties the report says are "central" (p. 57–58); the draft batch-settlement spec — escrow channel, cumulative Ed25519 voucher, one to four channels per claim transaction (p. 97) | [shipping] exact path; draft batch path |
| **Circle / USDC** | p. 11, p. 22, p. 92, p. 94 | the base payment asset (99.91% of cumulative volume, p. 92); Circle Agent Stack (p. 92, p. 94); §0 contributor "shafu" (p. 11) | [shipping] |
| **Coinbase** | p. 19–20, p. 42–43, p. 107, p. 118 | announced x402 on May 7, 2025 (p. 19); acknowledged inspiration from 21.co's experiment (p. 20); CDP Facilitator and Bazaar (p. 42–43); TSC (p. 107); wallet infrastructure in AWS AgentCore (p. 118) | [shipping] |
| **Uniswap** | p. 51 | Permit2 as the general ERC-20 transfer path | [shipping] |
| **W3C** | p. 13 | the 1992 HTTP documentation preserving 402; RFC 9110 reserves 402 for future use | historical / [shipping] |

**The layer with no named occupant.** No company, product or standard in the report is
assigned the job of verifying a *seller's* credibility before an agent pays it. The nearest
named items are the unnamed discovery-and-routing archetypes (p. 103–104), Cloudflare's
Web Bot Auth (which identifies the *requester*, p. 117), AP2's BYO ID (which identifies the
*user or agent*, p. 121), and the facilitator catalogues (which rank by observed usage,
p. 43). See §4.

---

## 4. What a seller of pre-payment verification can use — and what argues against it

### 4.1 The report states the problem and names nobody already solving it

This is the most decision-relevant finding of this reading.

**The problem is stated, in the seller's own terms, in three places:**

1. p. 67 — verification cost is what limits delegation: "Companies must define what
   resources an agent may purchase and how much it may spend, while considering the cost of
   verifying counterparties and outcomes." Read with the delegation model that follows
   (p. 75–80), verification cost is a first-order input into how much autonomy a buyer will
   grant. That is the seller's market, described as a parameter of the buyer's decision.
2. p. 103 — supplier verification is listed as a chargeable function of the open index and
   router: "This model cannot easily add a markup to every transaction, but it can charge
   for supplier verification, performance-based routing, policy enforcement, audit logs, and
   service-level agreement (SLA) guarantees."
3. p. 104 — the same function, itemised: "a single route that provides supplier identity
   verification, real-time pricing and availability, call success rates, failure recovery,
   and enterprise audit functions can support a wider range of charges."

**But no company is named as performing it.** The report assigns the function to a *layer* —
discovery and routing — and describes two archetypes (p. 103) without naming a single
product. Searched for `x402scan`, `x402list`, `PayAI`, `thirdweb`, `Corbits`, `Questflow`,
`HeyElsa`, `AurraCloud`, `Autonome`, `Daydreams`, `rating`, `score`, `attestation`,
`certify`, `guarantee`, `insurance`, `bond`, `slash`: **no pre-payment seller-verification
product, reputation score, rating, attestation or insurance mechanism is named anywhere in
the report.** "Escrow" appears only as a batch-settlement funding mechanism (p. 39, p. 96).
The word "reputation" appears once, incidentally, about a service provider's ability to
demand advance settlement (p. 32).

### 4.2 Who the report says is responsible — the allocation as stated

The report never uses the phrase "who is responsible for verifying a counterparty". Its
allocation is spread across four passages; read together, that is itself the finding:

1. **The buyer bears the trust decision (p. 74):** "For an agent to make purchases through
   x402 in place of existing payment methods, trust is needed at two levels. The first is
   trust in the actor: the agent must understand the user's intent and comply with the
   specified conditions and limits. The second is trust in the infrastructure: the wallet
   must safeguard assets, the payment infrastructure must verify and settle payments
   correctly, and transactions must be traceable and actionable when problems occur."
   Note what is absent: trust in the *seller* is not one of the two levels.
2. **A seller-side record substitutes for counterparty trust, after the fact (p. 75):**
   "After payment, users must also be able to verify that the purchased service was
   delivered under the promised conditions. Operating records of supplier quality and
   availability can help assess the reliability of the service being called…" Supplier
   quality is framed as an operating record, not a pre-payment check.
3. **The discovery/routing layer owns supplier selection (p. 107):** "The following table
   sets out the operational responsibilities proposed in this report, based on the functions
   each participant controls. Wallets manage spending authority and cumulative budgets;
   discovery services and routers manage supplier selection and order allocation; merchants
   manage resource delivery and access conditions; and facilitators manage verification and
   settlement." "Verification" here is payment verification. No party in the table is
   assigned counterparty verification.
4. **Facilitators verify payments, not counterparties (p. 64, p. 98):** "An external
   provider supplies contracted operating functions such as verification, RPC access, fee
   sponsorship, and settlement confirmation. Compliance support or loss compensation falls
   under a separate service scope; using a managed provider does not transfer all legal
   responsibility." (p. 64). On facilitator differentiation (p. 98): "simple signature
   verification and settlement submission alone are unlikely to sustain high margins" — the
   report's own recommendation is that facilitators add "high-performance bulk processing,
   key management, compliance, audit logs, and uptime SLA guarantees."

**Net allocation as the report states it:** the buyer owns the risk and the trust decision
(p. 74); the discovery/router layer owns supplier selection and can charge for supplier
verification (p. 103, p. 107); the seller owns delivery and access conditions (p. 107); the
facilitator owns payment verification and settlement (p. 107). There is no assigned owner
for pre-payment verification of a seller by an independent third party — the gap the seller
above occupies. **[This last sentence is an inference of mine, not a statement in the
report: the report never says "nobody verifies sellers". It says who owns what, and
counterparty verification is not in the list.]**

### 4.3 Statements a pre-payment verification seller can use

- **p. 2** — the mandate for the product category: "Without sufficiently distinguishing
  transactions designed to inflate metrics—Gamed Transactions—and test calls from actual
  service purchases, growing volume does not reveal how much comes from sustained demand."
  A seller that publishes paid-versus-unpaid, exact-versus-minimum and test-key-versus-
  external splits is answering the author's own stated objection.
- **p. 45** — the mechanism-level version: "The registry proves ownership of the code. It
  does not prove that the owner generated the payment or that transaction volume was not
  inflated through self-dealing. A reward system must also apply policies such as
  payment-level signatures and self-dealing detection." A specified extension's own
  limitation, stated by the report — attribution does not establish genuine demand.
- **p. 42** — a listing is not a quality signal: "A listing shows that a service exists and
  how to call it, but does not guarantee availability or output quality."
- **p. 95** — the mechanism by which naive volume misleads: "Payments below $0.10 account
  for 86.78% of transaction count but only 9.39% of dollar volume. Payments of $10 or more
  account for 0.15% of transaction count and 35.72% of dollar volume." Separating
  treasury-sized flows from retail flows is the report's own distribution.
- **p. 109** — the accountability gap: "That record alone does not automatically establish
  the user's purchase intent, actual product delivery, or grounds for a refund—a limitation
  visible in x402 transaction records onchain. The parties responsible for delivering
  contracted services and handling exceptions and disputes must therefore be defined
  alongside those executing payments."
- **p. 67** — verification cost as the binding constraint on delegation (quoted above).
- **p. 128** — the state of supply, from a contributor: "Half the services listed in the
  directory today are failing or gone." If true, checking whether a seller is real is not a
  nice-to-have.
- **p. 127** — the durability argument, from the x402 co-author: "The durable position is
  whoever controls order flow, discovery, routing, and the policy layer deciding which
  supplier gets called. Verification is a commodity; supplier selection is not."

### 4.4 Statements that argue against the product, or bound it

- **p. 127, read carefully** — "Verification is a commodity; supplier selection is not." In
  context this concerns *payment* verification (facilitation), and the same answer supports
  the seller by locating value in "supplier selection" and in a "usage-weighted index". But
  the sentence as written will be quoted against any product whose pitch is "verification".
  **[inference]** The mitigation the report itself supplies is on the same page: the durable
  asset is the ranking and the policy layer, not the check.
- **p. 109** — the chain record cannot prove intent or delivery. A product that reads the
  chain must not imply that it verifies fulfilment. The report draws exactly this line and
  would draw it at the seller's product too.
- **p. 104** — pricing power belongs to whoever "control[s] which suppliers enter the
  comparison set and where orders are sent". A read-only verifier does not control the
  comparison set. **[inference]**
- **p. 43** — the ranking signal already exists at the facilitator/catalogue level ("the
  number of unique buyers and successful payments observed by the CDP Facilitator, recency
  of use, and metadata completeness"). A third-party seller-verification service competes
  with a signal the platform already computes from its own settlement data.
- **p. 93** — the report concedes that the market's composition "cannot yet be measured
  quantitatively" (scheme mix and replenishment cycles). This cuts both ways: it makes a
  per-agent census unusually valuable, and it caps how much any census can claim.
- **p. 63** — card rails and their dispute machinery are the direction of travel: four areas
  "must nevertheless be established" before card payments are widely usable, one being
  "Operating rules: Standardize transaction retries and dispute-resolution procedures". If
  that layer standardises, part of the post-payment-dispute proposition moves to the card
  networks.
- **p. 64** — outsourcing does not transfer liability: "using a managed provider does not
  transfer all legal responsibility." A verification service sold to a buyer cannot absorb
  the buyer's liability, and the report says so.
- **p. 127 (Raj Parekh, Q3)** — the opposite framing, printed without evidence: "Financial
  services have always been built off compounded trust that builds over years. X402 has
  built that trust and support with the x402 foundation members…" A seller selling
  distrust-of-default must argue against this contributor position, which the report prints
  but neither endorses nor measures. The same contributor's own framing at p. 10 is that
  governance neutrality, not verification, is what compounds trust.

---

## 5. The report's market-size scenarios, with their assumptions

Every number below is the report's **own scenario output or an external forecast it cites**,
never a measurement except where explicitly labelled "observed". Each assumption is the
report's own and is stated as an assumption, as the report labels it.

**The central model (p. 82):** "This is the report's central quantitative model. It takes
Gartner's forecast of $15 trillion in AI-intermediated B2B spending in 2028 as a fixed
total". The same page reports Gartner's forecast that "AI agents will intermediate 90% of
B2B purchases and more than $15T in B2B spending will pass through AI Agent Exchanges", and
states the scope limit: "The output is conditional payment volume within AI-intermediated
B2B commerce, rather than an upper bound for the entire x402 market." B2C is excluded by
assumption (p. 67).

**Scenario baselines, author's construction (p. 84):** "Gartner's survey measures buyers' AI
use and preferences, but not overlap between responses, actual payment authority, or the
distribution of transaction value. The 39.82%, 46.23%, and 13.95% figures are therefore
model baselines constructed by mapping survey results to T1–T3." They come from a Gartner
survey of 645 B2B buyers — 45% had used generative AI in a recent purchase, 67% preferred a
purchase experience without a sales representative, 69% preferred validating AI-generated
information with a sales representative (p. 82).

### 5.1 The scenario drivers

| Driver | Values | The assumption the report states | Page |
|---|---|---|---|
| T3 share of AI-intermediated B2B spending, 2028 | 20% gradual / 25% rapid / 35% high | Author's scenario assumption, "set first"; the remaining share is redistributed T1:T2 in the ratio 39.82:46.23 | p. 83 |
| Gradual adoption | — | "Humans remain involved in the final validation of high-value B2B transactions, while T3 expands mainly in selected digital-resource purchases with low failure costs." | p. 83 |
| Rapid adoption | — | "Improvements in agents' preference interpretation, result evaluation, and budget controls reduce the extent to which people must specify detailed purchase conditions or review choices." | p. 83 |
| High adoption | — | "Headless merchant endpoints and request-level payments spread widely, making T3 a major transaction type within AI-intermediated B2B spending. This scenario increases T3's share within the same $15 trillion market; it does not add new spending to that total." | p. 83 |
| T1 x402 processing share | 0% | "The model assumes that purchases at this stage are processed primarily through existing payment networks and therefore sets the x402 processing share at 0%", chosen "to estimate potential x402 payment volume conservatively" | p. 84 |
| T2 stablecoin payment share | 1.0% / 2.5% / 5.0% | **"Both sets of percentages are the author's scenario assumptions for comparing payment volume at different adoption levels. They are neither observations of the 2028 B2B market nor direct forecasts from an external institution."** The report notes that Deloitte's 2.5%-by-2030 US retail forecast "does not directly support a 2028 global B2B adoption rate". | p. 85, p. 86 |
| T2 x402 processing share within stablecoin payments | 10% / 20% / 30% | as above — author's assumption. Effective T2 shares: 0.10% / 0.50% / 1.50% | p. 85, p. 86 |
| T3 open request-level payment share, excluding long-term contracts, subscriptions and proprietary settlement | 20% / 35% / 50% | author's assumption; "the high-adoption scenario caps open request-level payments at 50%, reflecting the assumption that contracts and subscriptions may remain mainstream in 2028" | p. 87 |
| T3 x402 share within open request-level payments | 30% / 50% / 70% | author's assumption; "These scenarios allow for competition from card-based agent payments and other payment protocols". Effective T3 shares: 6.0% / 17.5% / 35.0% (p. 88) | p. 87 |
| Payment-size distribution | 86.78% of count below $0.10 = 9.39% of volume; 0.15% of count at $10 or more = 35.72% of volume; weighted average $0.2251848 | **observed** (Allium snapshot, 4 August 2026), then assumed to persist: "The model assumes that this asymmetric payment-size distribution persists in T3" | p. 95 |
| Base settlement ratio | 500 payment events : 1 onchain settlement | scenario variable — "set to reflect both network load and economic efficiency". Sensitivity: "lowering the ratio to 100:1 increases estimated fees fivefold relative to the baseline, while raising it to 1,000:1 cuts them in half." | p. 96, p. 97 |
| Base network fee | $0.0057 | observed benchmark, BaseScan, 4 August 2026 | p. 96 |
| Solana network fees | no total given | the report declines to estimate: "Solana's annual network fees cannot be calculated by uniformly applying the Base formula… This section therefore presents the accounting model without directly estimating a total amount." | p. 97 |
| Issuer holding period | 3 days | "Funds are assumed to remain in the payment path for three days." Sensitivity: "If the average effective holding period falls to one day, the final estimate falls to one-third of the baseline." | p. 93, p. 94 |
| Issuer attribution ratio | 50% of the operating balance | "Fifty percent of the total operating balance is attributed to new issuance or delayed redemptions". Sensitivity: "If the net additional attribution rate falls to 25%, the estimate is halved." | p. 93, p. 94 |
| Issuer reserve yield | 3.5% | observed benchmark — "Circle's first-quarter 2026 reserve yield of 3.5%" | p. 94 |
| Dollar-stablecoin share of T3 | 95% | "a conservative modeling assumption", explicitly distinguished from the observed 99.91%: "The 99.91% figure is a cumulative observation as of that date, while the 95% used below is a conservative modeling assumption" | p. 92, p. 93 |
| Facilitator share handled | 50% of T3 paid payment events | author's assumption | p. 98 |
| Facilitator managed-service fee | $0.0005 per payment event | "a scenario variable used to test the economics of a value-added infrastructure service, not an observed market price" | p. 98 |
| Facilitator basic settlement fee | CDP published pricing: first 1,000 transactions per month free, then $0.001 per onchain transaction, signature verification free | published pricing (observed), applied to a batch-settlement structure | p. 98 |
| Managed-wallet routing share | 40% / 60% / 80% | "The routing share, monetization share, and average fee rate are all the author's scenario assumptions. The product examples illustrate wallet capabilities; they are not evidence for those percentages or fee rates." | p. 101 |
| Wallet monetization share and rate | 20% of routed volume at 25 bp | as above | p. 101 |
| External discovery-and-routing share | 30% of total x402 payment volume | author's assumption; "The remaining 70% comes from precontracted suppliers, catalogs embedded in applications, and direct request routes." Of the 30%, 20% is assumed billable at 50 bp | p. 103 |

### 5.2 The scenario outputs

| Output | Gradual | Rapid | High | Basis | Page |
|---|---|---|---|---|---|
| Combined annual x402 payment volume, 2028 | **$186.45B** | **$686.47B** | **$1.9161T** | sum of the T1, T2 and T3 scenario volumes | p. 84, p. 89 |
| T3 share of that volume | 95.6%–96.5% | same | same | "the model's central conclusion" | p. 89 |
| As a percentage of Juniper's $186T global B2B payment volume (2025, external benchmark) | ~0.10% | ~0.37% | ~1.03% | external benchmark | p. 89 |
| Stablecoin-issuer annual pre-expense reserve income | $25.52M to $262.38M (the range across the three scenarios) | | | 3-day holding, 50% attribution, 3.5% yield; average net additional circulating balance $0.73B–$7.50B; "should not be treated as the revenue or net income of an individual issuer" | p. 94 |
| Blockchain network fees (Base) | no single figure; presented under alternative settlement ratios | | | 500:1 baseline at $0.0057/tx | p. 96–97 |
| Facilitator revenue — basic settlement model | $0.76M to $7.75M (range) | | | post-batch onchain transactions × 50% × $0.001 | p. 99 |
| Facilitator gross revenue — managed service model | $189.84M to $1.938B (range) | | | pre-batch T3 payment events × 50% × $0.0005; "the two figures represent different business models and should not be read as a single forecast range" (p. 91) | p. 99 |
| Facilitator, after sponsoring all Base network fees | $185.52M to $1.894B remaining | | | "These amounts exclude labor, security infrastructure, compliance, outage credits, failed-payment costs, and customer acquisition costs, so they are not net profit." | p. 99 |
| Wallet ancillary-service revenue | $37.29M | $205.94M | $766.43M | 40/60/80% routed × 20% monetized × 25 bp; "effective revenue rates of 2 bp, 3 bp, and 4 bp" | p. 102 |
| Discovery-and-routing distribution revenue | $55.93M | $205.94M | $574.82M | 30% routed × 20% monetized × 50 bp; blended 3 bp | p. 104 |

**Cautions the report attaches to §4.4 (p. 92):** "The table separately estimates user-paid
fees, issuer reserve income, and business revenue under assumed processing shares… These
figures exclude infrastructure and operating costs… Sections 4.4.2 and 4.4.3 use the Allium
data snapshot as of August 4, 2026 to calculate payment unit values and processing counts."
And (p. 99): "These figures should therefore be read as scenario values that share the same
proxy, not as chain-specific forecasts."

**One further caution about what these numbers are not (p. 89):** "These amounts represent
transaction principal paid to sellers through the protocol, rather than direct revenue for
x402 or ecosystem businesses." And: "The x402 standard has no built-in protocol rent that
collects a mandatory percentage of every transaction."

---

## 6. What the report does not contain

### 6.1 Verified absence of the seller

**The seller is absent from the report.** The whole extracted text (4,847 lines) was
searched case-insensitively, term by term, with these results:

| Term searched | Occurrences |
|---|---|
| `kristo` | 0 |
| `kristo-intelligence` | 0 |
| `x402apis` | 0 |
| `onrender` | 0 |
| `hristovdimitri` | 0 |
| `demand-census` | 0 |
| `census-delta` | 0 |
| `verify-seller` | 0 |
| `receiver-check` | 0 |
| `0x` | 1 — and it is not the seller's address: it is the example `payTo` wallet "0x2096…" in the worked payment example (p. 28) |

Method: `Select-String -SimpleMatch` per term over the whole file, plus a regex pass for
hex addresses. In addition the PDF itself was re-parsed with PyMuPDF (131 pages, 234,405
characters) and the set of `$`-prefixed amounts in the PDF was diffed against the set in the
extracted text: **zero amounts exist in the PDF that are missing from the extraction**, so
the absence is not an extraction artefact for numeric content. No part of the report
discusses this seller, its routes, its census or its address.

### 6.2 Other verified absences

Searched for and **not found**:

- **Any per-seller earnings statistic.** No median, mean or distribution of seller revenue.
  Searched: `median`, `per-seller`, `revenue per`, `four cents`, `x402stats`. Consequence:
  the seller's "median seller earns four cents per 30 days" claim (attributed internally to
  x402stats, 18.12.2026) **cannot be sourced to this report**, and the report does not
  contradict it either — it simply has no seller-level data at all.
- **Any seller, endpoint or listing count.** Searched: `number of sellers`, `seller count`,
  `active sellers`, `endpoints listed`, `how many`. No match.
- **Any buyer or payer count.** Searched: `distinct buyer`, `unique buyer`, `payer count`.
  The only mechanism mentioned that counts buyers is the CDP Bazaar ranking (p. 43), with no
  figure given.
- **Any named pre-payment seller-verification, reputation or rating product.** Searched:
  `reputation`, `rating`, `score`, `attestation`, `certify`, `insurance`, `bond`, `slash`,
  `x402scan`, `x402list`, `PayAI`, `thirdweb`, `Corbits`, `Questflow`, `HeyElsa`,
  `AurraCloud`, `Autonome`, `Daydreams`. "Reputation" appears once, incidentally (p. 32).
  "Escrow" appears only as batch-settlement prefunding (p. 39, p. 97).
- **Any named directory, marketplace or catalogue of x402 sellers other than Bazaar.** The
  word "directory" appears once, unnamed (p. 128).
- **Any measurement of Gamed Transactions, test calls or self-dealing in x402 volume.** The
  categories are named (p. 2) and the possibility of self-dealing is stated (p. 45), but no
  quantity, share or detection method is given, and no data source is cited for it. This is
  the report's largest stated gap, and the author states it himself.
- **Any statement of who is actually paying.** See §2.4.
- **A named owner of counterparty verification.** See §4.2.
- **Any chain-reading seller-verification tooling, on Base or elsewhere.** Searched for
  products that read a `payTo` address's incoming transfers. No match.

### 6.3 Where I am reporting an inference rather than a reading

- **[inference]** That no party is assigned counterparty verification (§4.2) is my reading of
  four passages (p. 74, p. 75, p. 107, p. 64) plus the absence of any such product name. The
  report never writes "nobody verifies sellers"; it states who owns what, and counterparty
  verification is not in the list.
- **[inference]** My assessment that a read-only verifier does not control the comparison
  set, and therefore does not capture the layer the report calls durable (p. 104, p. 127).
  The report does not discuss chain-reading verification services at all.
- **[inference]** My explanation of the missing seller-level data — that the report's
  apparatus is built bottom-up from transaction size and event counts (p. 94–96) — is mine,
  not the report's.

---

## 7. Concrete things this seller could do about the report

Everything in this section is **[suggestion]**, not a finding about the report.

1. **[suggestion] Write to the author.** Junhyeok Yoo, Four Pillars — `Jun@4pillars.io`,
   `@JunYooo` / `@Jun_Yoo`, `4pillars.io/en` (p. 131). The approach writes itself: the
   author's stated reason for avoiding volume (p. 2) is that gamed transactions and test
   calls must be separated from actual purchases, and this seller has that separation from a
   production ledger — requests that reached a paywall versus agents that ever paid, exact
   figures versus minimums, and an explicit statement of how much of its own traffic is the
   operator's test key. Offer it as a data point, not a product pitch.
2. **[suggestion] Target §4.4.5, discovery and routing (p. 102–104).** This is the one
   section that explicitly prices the function the seller performs — "it can charge for
   supplier verification" (p. 103) — and it carries the report's largest unsourced
   assumption set (30% routed × 20% monetized × 50 bp → $55.93M–$574.82M, p. 104). A
   submission here should offer (a) an observed alternative to the 30% routing assumption if
   the seller's log supports one, and (b) the observation that supplier verification is
   currently sold by nobody the report names.
3. **[suggestion] Target §2.3.1 and §2.3.2 (p. 42–45).** Bazaar's "does not guarantee
   availability or output quality" (p. 42) and Builder Code's "does not prove … that
   transaction volume was not inflated through self-dealing" (p. 45) are the report's own
   admissions of the gap that a pre-payment check and a published census address
   respectively. Both are extension sections, so the natural form is a comment on the
   extension rather than a general letter.
4. **[suggestion] Target §5.2 (p. 107–109).** The responsibility table (p. 107) and the
   conclusion that "The parties responsible for delivering contracted services and handling
   exceptions and disputes must therefore be defined alongside those executing payments"
   (p. 109) are where an accountability product belongs. The report names its own venues:
   the TSC (Coinbase, Cloudflare, Stripe — p. 107) and the Card Acceptance Working Group's
   four open areas, one of which is "Operating rules" (p. 63).
5. **[suggestion] Define "verification" explicitly in any submission.** The report uses the
   word for *payment* verification throughout §2, §4.4.3 and §5.2. The seller's product is
   *counterparty* verification. Without an explicit definition, the submission lands on
   p. 127's "Verification is a commodity".
6. **[suggestion] Do not cite the report's market-size numbers as market size.** The
   $186.45B / $686.47B / $1.9161T figures (p. 84) rest on the author's own T3 and
   processing-share assumptions, which the report labels as such in the same paragraphs
   (p. 83, p. 84, p. 85, p. 87). The defensible reading is the *shape*: value concentrates
   in T3 request-level payments (95.6–96.5%, p. 89), which is the segment the seller's
   routes address.
7. **[suggestion] Claims the report strengthens.** (a) The need to separate gamed and test
   traffic from real purchases (p. 2). (b) The skew of volume towards tiny payments (p. 95).
   (c) The insufficiency of onchain records for intent and delivery (p. 109). (d) That
   listings do not imply quality, and that "half the services listed in the directory today
   are failing or gone" (p. 42, p. 128). (e) That verification cost bounds delegation, i.e.
   it is a demand-side constraint (p. 67).
8. **[suggestion] Claims the report contradicts or bounds.** (a) "Verification is a
   commodity" (p. 127) — answer with the selection/ranking argument on the same page, or
   avoid "verification" as the category name. (b) Pricing power sits with whoever controls
   the comparison set (p. 104) — a read-only verifier does not. (c) The chain cannot
   establish delivery (p. 109) — do not overclaim what "read from the chain" proves. (d) The
   platform already ranks sellers by observed unique buyers and successful payments (p. 43),
   so a third-party check competes with a signal the facilitator already computes. (e) The
   report's contributors name TPV/TTV as the success metrics (p. 130), which is the position
   the seller's census argues against.
9. **[suggestion] One thing worth copying.** The report's method statement (p. 2) —
   observations for distributions, assumptions for market size — is the cleanest published
   articulation of what the seller's census already does. Quoting it, with the page, gives
   the seller's method an external authority that is not the seller's own marketing.

---

## Appendix: index of demand-measurement passages, by page

`p. 2` author refuses volume; defines Gamed Transactions; separates observations from
assumptions · `p. 4` which services create sustained demand · `p. 6` repeat purchases and
lasting demand · `p. 18` 21.co: too few demand-side use cases · `p. 20` the four conditions
that changed · `p. 23` membership does not guarantee volume · `p. 42` a listing is not
quality; Bazaar is not a global registry · `p. 43` ranking by usage observed by the
facilitator · `p. 45` attribution does not exclude self-dealing · `p. 63` adoption early,
nothing commercialised · `p. 67` the cost of verifying counterparties bounds delegation ·
`p. 72` forecasts positive, pace depends on delegated authority · `p. 74–75` two levels of
trust; supplier quality as an operating record · `p. 84` combined scenario volumes ·
`p. 88` observed cumulative $54.28M at 8 September 2026 · `p. 89` the model's central
conclusion; benchmark percentages · `p. 92` 99.91% USDC, observed · `p. 93` scheme mix not
measurable · `p. 95` payment-size skew · `p. 96` $52.47M / 233,008,604 transactions / 66
weekly observations · `p. 98` scenario values, not forecasts · `p. 104` discovery revenue is
an assumption · `p. 109` the onchain record does not establish intent or delivery ·
`p. 127` usage-weighted ranking; "verification is a commodity" · `p. 128` half the directory
failing; supply and demand immature · `p. 130` TPV/TTV as success metrics; trust as a policy
envelope; the liability question left open.
