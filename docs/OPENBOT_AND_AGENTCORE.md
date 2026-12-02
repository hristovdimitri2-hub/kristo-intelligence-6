# OpenBot, AgentCore, and what would actually make this sell

**Written 02.12.2026.** The owner asked for a strategy rather than a task: how to work
with OpenBot, and — the real question underneath it — what will make the platform
start selling. This document answers both, and it answers them from measurements
taken today rather than from the shape of the opportunity.

Two claims that were in this repository before today are **corrected here**, because
both were read out of a minified bundle without asking whose schema it was.

---

## 1. The registry is not OpenBot's, and it is not a directory

`§DQ` in `HANDOVER.md` recorded, from the installed OpenBot bundle:

```
var DescriptorType = { A2A, AGENT_SKILLS, CUSTOM, MCP };
var RegistryRecordStatus = { APPROVED, DEPRECATED, DRAFT, PENDING_APPROVAL, REJECTED };
```

and concluded that this is *"a registry of MCP servers with an approval flow … a
directory this service is exactly shaped for."* **That conclusion does not survive
reading the endpoint and the field names**, which the next pass did:

| what was measured | where |
|---|---|
| `POST /registry-records/search` | one occurrence, in a command table beside `StartBrowserSession`, `StartCodeInterpreterSession`, `RetrieveMemoryRecords`, `ProcessPayment` |
| `SearchRegistryRecordsRequest = { searchQuery, registryIds, maxResults, filters }` | you search **registries you name by id** |
| `RegistryRecordSummary = { registryArn, recordArn, recordId, name, descriptorType, descriptors, version, status, createdAt, updatedAt, description }` | **ARNs**: an AWS resource in an AWS account |
| `@aws-sdk/client-bedrock-agentcore`, `bedrock-agentcore.<region>`, `com.amazonaws.bedrockagentcore` | the owning service |
| AWS's own documentation: *"un registro es un catálogo que se crea en la AWS **cuenta**"* | [AgentCore developer guide](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/) |

**It is Amazon Bedrock AgentCore's registry: a catalogue a customer creates inside
their own AWS account.** It is not a public listing surface, there is nothing to
submit our MCP server to, and `RegistryRecordStatus.APPROVED` describes a record in
somebody's account rather than an entry in a marketplace.

**The same bundle also settles the second half of `§DQ`.** `PaymentType =
{ CRYPTO_X402, MPP }`, `PaymentInstrumentDetails = [EmbeddedCryptoWallet]`,
`PaymentTokenRequestInput = [CoinbaseCdpTokenRequestInput | StripePrivyTokenRequestInput]`
are **AgentCore Payments** — generally available since 18 August 2026, built with
Coinbase and Stripe, and described by AWS in these words:

> The agent invokes a paid API or MCP server. The merchant responds with HTTP **402
> Payment Required**, providing payment details such as the amount, recipient, asset,
> and network. … The agent retries the original request with the signed payment proof.
> The merchant verifies the payment, completes settlement, and returns the requested
> resource.
> — [AgentCore Payments](https://builder.aws.com/content/3LXIZ4hRGCHzkbTQflGM2H4oXHk/amazon-bedrock-agentcore-payments-how-ai-agents-can-discover-access-and-pay-for-digital-services)

**There is no registration, no approval and no listing in that flow.** A merchant is
an endpoint that answers 402 correctly. That is the whole requirement, and it is the
requirement this service already meets — measured today, live:

```
{"scheme": "exact", "network": "eip155:8453", "amount": "5000",
 "payTo": "0xB4FcF8ef52b5DC275924AeD2baE94FE6cb7fC844",
 "asset": "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",
 "maxTimeoutSeconds": 60, "extra": {"name": "USD Coin", "version": "2"}}
```

amount, recipient, asset, network — the four things AgentCore Payments reads.

**So OpenBot is a CLIENT channel, not a distribution channel.** It gives us a buyer
that can transact without a human, not a shelf to stand on.

---

## 2. What OpenBot can and cannot do for sales

**It cannot make anyone else's bot call us.** It is a desktop application the owner
runs. Pointing it at our `/mcp` proves the rail works; it does not bring a customer.

**It can do three things that matter**, in descending order of value:

1. **Prove the wallet path end to end.** An AgentCore-backed agent, with an embedded
   Coinbase CDP or Stripe Privy wallet, paying our 402 with no human in the loop, is
   the single most convincing artefact this project can hold. It is verifiable by
   anyone (the settlement is on Base), it cannot be faked by a directory listing, and
   it is exactly the flow AWS documents. **No competitor claim we make is worth as
   much as one settlement we can point at.**
2. **Find the next bug before a customer does.** This is not hypothetical: today
   alone, a paying auditor's parallel calls exposed a lock failure reported as a
   replay, and a paid route that takes 19.6 seconds. A new client class is the
   cheapest test harness we will ever get.
3. **Be the reference implementation we hand to every directory.** "Here is the
   config that works, and here is the receipt" is a better listing submission than
   any description.

**And it cannot be the revenue.** Our own bot buying from our own endpoint is our own
money moving to our own receiver. It must never be counted as a sale. The store
already has a label for this — `own_key` — and 143 of the 204 settlements are exactly
that.

---

## 3. The measurement that decides the strategy

Live from `/api/dashboard/data`, today:

```
87 days live
external payers, all time                            10
external revenue, all time                     $0.206   (22 settlements)
challenges met across 14 paid routes          286,110
paid calls across those routes                    136
```

**And of the ten external payers, the two largest are auditors probing the listing:**

| wallet | payments | total | who |
|---|---|---|---|
| `0x26eb3ad54c…` | 7 | $0.09 | 402reviews, the seeding they were asked to do |
| `0x171d8021b9…` | 4 | $0.07 | PayAPI's route verification |

The other eight are single visits between September and November, $0.003 to $0.011
each. **Two of the ten "customers" are businesses that probe listings for a living.**

And the traffic that produces 286,110 challenges is, by its own announcement, not
buyers at all:

```
Mozilla/5.0 (compatible; Agent402/1.0; +https://agent402.tools/crawler)   114,896
x402station/0.1 (+https://x402station.io) uptime-probe                     92,468
CarbonMonitor/0.1 healthcheck (+https://carbon-cashmere.de)                42,284
x402-list-monitor/1.0 (+https://x402-list.com)                             24,572
Mekler-Conformance/1.0 (+https://mekler.ai)                                17,263
SentinelOracle/0.1 (… liveness-only, never invokes tools)                  16,100
alalanet-prober/1.0 (+https://alalanet.com/prober)                          14,773
node                                                                        14,584
mcptry.com indexer (+https://mcptry.com/about)                              14,266
mcpbeat/0.1 (+https://mcpbeat.com/bot/; liveness check)                     10,023
```

**Not one buyer-shaped client in the top ten. Every one announces itself as a
crawler, a prober, an indexer or a liveness check.**

### What that rules out, and what it leaves

**It rules out "we need more listings".** 286,110 agents already reached our paywall.
Discoverability is not the constraint; it is the one thing we have in industrial
quantity. Another directory entry buys more of what we already have too much of.

**It rules out "we need a better conversion rate".** 136 paid calls against 286,110
challenges is not a conversion problem — those 286,110 were never candidates. A
conversion rate computed over crawlers is a number about crawlers.

**What is left is demand, and it is a small number.** In 87 days, roughly **eight
agents with money** arrived uninvited. The strategy cannot be to convert the traffic
we have. It has to be to be present where an agent that has been *asked for something
we sell* will look.

---

## 4. The strategy

Four moves, ordered by what they cost and what they are worth. The first three are
ours to do; the fourth is a decision about the product.

### Move 1 — Prove the wallet path, and keep the receipt

**CORRECTED 02.12 after reading the payment API's own input shapes — read this before
spending the owner's time on it.** The plan was to add `/mcp` to OpenBot and have the
bot buy one call of each route. **The connection works and the payment probably cannot**,
and the evidence is the client's own type definitions:

```
CryptoX402PaymentInput = { version, payload: PaymentDocument, permit2AllowanceLimit }
MppPaymentInput       = { version, wwwAuthenticateHeaders, buyerPaysGasFees }
ProcessPaymentRequest = { paymentManagerArn, paymentSessionId, paymentInstrumentId,
                          paymentType, paymentInput, userId, agentName, clientToken,
                          httpHeader, X-Amzn-Bedrock-AgentCore-Payments-* }
```

**The x402 input is a payment DOCUMENT the caller was given, and the MPP input is the
`WWW-Authenticate` HEADERS it received.** So AgentCore Payments does not discover the
402 — it is handed the challenge by whatever made the HTTP call. And a scan of the whole
bundle finds **zero** occurrences of `payment_required`, `PAYMENT-REQUIRED`,
`PAYMENT-SIGNATURE`, `maxTimeoutSeconds`, `maxAmountRequired` or `spendingLimit`: the
OpenBot client has no x402 vocabulary of its own.

**That is fine for our seven HTTP routes, which answer a real 402 carrying `accepts` —
amount, recipient, asset, network, which is what a `PaymentDocument` wants. It is a
problem for our MCP tools, which by x402 v2 must answer an unpaid `tools/call` with
HTTP 200 and `isError: true`.** There is no HTTP 402 in that exchange for AgentCore to
be handed, and no field in `CryptoX402PaymentInput` for "a tool result that said
payment_required".

**So the honest expectation for the test already set up is:** OpenBot connects (proven —
the app accepted `https://kristo-intelligence-api.onrender.com/mcp` and lists its eight
tools), a tool call returns the payment requirement as a tool result, and **OpenBot
reports it rather than offering to pay.** If instead it offers to pay, the prediction is
wrong and the channel is wider than this reading says — which is worth the two minutes
precisely because the reading could be wrong.

**What the experiment still buys, either way:** the first AgentCore-backed client in
this service's logs, the exact shape of the failure if it fails, and a decision about
whether to expose the MCP tools' payment requirement as an HTTP 402 for clients that
only read status codes — **which must not be done casually, because it breaks the
transport for spec-compliant clients.**

*Cost:* a few dollars of our own money, which returns to our receiver, and only if the
payment step is reached.
*Proof it worked:* the settlement on Base, the `payment_guards` row, and the call in our
own request log.

**This is a test, not revenue. It is recorded as `own_key` and never claimed as a sale.**

### Move 2 — Aim the listing effort at humans who run agents, not at crawlers

MCP servers are chosen by **people**, for their agents. That is the one supply of
wallet-bearing traffic that exists. So the listings that matter are the ones a human
browses when deciding what to give their agent, and the pitch that matters is not
"seven routes, $0.005–$0.25" but *what the agent can now do that it could not*.

We are already indexed, and cheaply measurable: `mcptry.com` (14,266 requests) and
`mcpbeat.com` (10,023) both crawl us, and Glama, PayAPI and Blockchain IQ are all in
flight. **The gap is not reach. It is that none of them describes a task.**

### Move 3 — Remove the friction that kills the one agent that does arrive

Measured, still open, and it is the kind of thing that ends a sale silently:

* **`/api/v1/verify-seller` takes 19.6 s at its default window and returns a PARTIAL
  read** (`scanned_blocks` 500,000 of 3,024,001) while the challenge advertises
  `maxTimeoutSeconds: 60`. A client with a 10-second read timeout is charged and gets
  nothing. This is the only route with a defensible price and it is the only one that
  can fail this way.
* Two related defects were fixed today: a lock failure reported to the buyer as
  `401 replay_detected` (it cost 402reviews three settled calls), and
  `/api/arb/opportunities` refusing for a minute after every deploy.

### Move 4 — The decision, and it is the owner's

**Seven commodities and no buyer is a worse position than two products and a
reason to exist.** Judged by what has actually been verified from outside:

| route | price | what it is |
|---|---|---|
| `/api/v1/verify-seller` | $0.05 | **real work**: a live chain read of any receiver, independent of us, verified by two auditors |
| `/api/v1/demand-census` | $0.25 | **nobody else publishes one**, and it is our own data |
| `/api/v1/signal` | $0.01 | a commodity an agent can synthesise from public sources |
| `/api/v1/whaleflow` | $0.01 | public chain data; 402reviews measured every counterparty as `unknown` and a 50-row list covering six hours of a promised 24 |
| `/api/arb/opportunities` | $0.005 | stale in 60 s by construction, excludes swap fees (measured by 402reviews), and was returning 20 rows that were 8 trades |
| `/api/stats`, `/api/bot-status`, `/api/sales` | $0.005 | restatements of other people's data |

**The recommendation: lead with the seller audit and the demand census.** They are the
two an agent cannot get elsewhere, they are the two that have been independently
checked, and they are the two whose value does not decay with the market. The
commodity routes stay — they cost nothing to keep — but they stop being the pitch.

---

## 5. What is being done first, and by whom

| # | action | owner |
|---|---|---|
| 1 | Add `/mcp` to OpenBot, fund the wallet, buy one call of each route, record the settlements | owner (GUI), me (verification) |
| 2 | Fix the 19.6-second partial read before inviting anyone — recommend defaulting to a window that completes | me, one decision |
| 3 | Rewrite every directory submission around a task, not a price list | me |
| 4 | Decide whether to lead with two products or seven | owner |

**Nothing in this document is claimed as done.** Move 1 needs the owner at the
keyboard because it is a desktop application, and the counter-measurement is listed
next to it so the claim can be checked rather than believed.
