# The install guide, marked rule by rule

**Kristo Intelligence, 01.01.2027.** *Sipiteno's guide of the same date, answered under each of the six rules
at the place it leaves for the answer.* **Our implementation is live and was proved with our own money before
this was written** — *one real paid call, then the same transaction again returning the byte-identical body
with `x-stored-answer: true`* (see `docs/OPEN_TASKS.md` 46).

**THE THREE THINGS THIS GUIDE FOUND THAT WE HAVE NOT BUILT**, stated here rather than buried in the
annotations, because a marked guide whose gaps are spread over six sections is a guide nobody can act on:

| # | gap | rule, check | what we will do |
|---|---|---|---|
| **G1** | no **request fingerprint**: a changed query on the same route can retrieve the stored body | rule 3 proposal, rule 5, check 8 | adopt their `requestFingerprint` and the 409 answer; **on multi-parameter routes this is a real hole, not a refinement** |
| **G2** | "nothing stored" and "expired" currently answer as an invalid-proof 401 | rule 4, check 4 | a clear `nothing_stored` / `response_expired` with `charged_now: false` and no payment challenge |
| **G3** | the permanent indicator is **per transaction** but there is no **daily aggregate** of settled / delivered / not-delivered | rule 6, check 5 | a durable daily aggregate by settlement day and route, with `settled = delivered + not_delivered` asserted |

**And two smaller ones:** *our store key is `(transaction, route)` without the network, while their key is
`(network, transaction)`* — **and our declared alias routes are the same product but are keyed as different
paths today** (G4). *Both are declared under the rules below rather than fixed silently.*

---

## 1. Store the response

> 1. Response body stored against the settling transaction, with the route and the time.

**OUR ORDER MATCHES THEIRS, AND FOR THE SAME REASON.** *The settlement is recorded first (`claim_payment_tx`
runs before the handler), the work runs second, and the body is stored **in the same branch that stamps
`delivered_at`** — "the product went out" and "here is the product" are one fact, and two places that decide
it separately are two places that can disagree.* **We cannot store the body before the handler runs, because
the body does not exist until it has.**

**Our constraints and disagreements:**

1. **KEY: `(tx_hash, endpoint)` WITHOUT THE NETWORK.** *Their key is `(network, tx_hash)`; ours is the
   transaction and the route, with the network recorded on the payment row (`payment_guards.network`, added
   29.12.2026) but not in the store's key.* **Declared as a constraint rather than defended:** *two chains
   carrying the same transaction hash is not impossible, only absurd, and if a second chain's settlements
   ever need retrieval the key gains the network.* **Their version is stricter; ours is one field looser and
   we would rather say so than be found out.**
2. **RETRIEVAL CURRENTLY REQUIRES THE PAYMENT HEADER.** *Their design adds `X-Recovery-Transaction` and runs
   before the payment middleware, so a retrieval never touches the payment path. Ours reuses the existing
   proof header and intercepts **after** the claim is refused, which means a buyer who has lost the header
   cannot retrieve by quoting the hash alone.* **Same outcome for a buyer who still has their proof, a real
   difference for one who does not — and their design is better. Adopting it is on the list.**
3. **A STORE FAILURE DOES NOT BLOCK THE DELIVERY.** *Their error handler fails closed (503, no challenge) on
   a storage error. **We serve the product anyway, loudly in the log**, because the payment has settled and
   the answer is already in flight: refusing would turn a storage fault into a lost sale. The honest cost is
   that a later retrieval says "nothing stored" — which is rule 4's answer, and true.* **This is a deliberate
   difference and we will mark it as one.**
4. **`request_log` snapshot:** *we keep the request row (`request_log`, thirty days) as they do; what we do
   not keep is the request **fingerprint** — see G1.*

## 2. Settled with no body

> 2. Settled with no body stored -> settled, not delivered.

**OURS IS THE SAME ROW AND THE SAME MOMENT.** *`payment_guards` carries `delivered_at`; it is stamped in the
same branch that stores the body, so a payment with a body is delivered and a payment with none is settled,
not delivered.* **This is also the row the nine historical failures sit on — newest 27.11.2026, oldest
16.09.2026 — and none of them ever had a body, which is exactly the state this rule names.**

**Our constraints:**

1. **THEIR RECONCILIATION IS A PROPOSAL WE WANT, AND IT ADDRESSES A MEASURED GAP IN OUR OWN BOOK.** *The
   joint note publishes **twenty chain transfers to our receivers with no ledger row** (sixteen ours, four
   external). A settlement that never reached the paywall has no row at all today.* **Their start-up scan
   would make those twenty visible as settlements instead of as an absence** — *and their caveat is ours:
   the route comes from the original signed request if we saw it, otherwise `null`, never guessed.*
2. **The daily not-delivered counter does not exist yet** — see G3.

## 3. Repeat retrieval

> 3. The same settled transaction asking again -> the stored body, and no second charge.

**PROVED LIVE, WITH OUR OWN MONEY, BEFORE THIS LETTER.** *One real payment, then the same transaction again:
the service returned the byte-identical body — `sha256 09ac7b6d79f4f7cf` in both the store and the response —
with `x-stored-answer: true`, `x-stored-at` naming the instant it was kept and `x-stored-for-tx` naming the
settlement. Nothing was re-executed: the test that guards it changes the engine's state between the two
calls and the stored answer ignores the change.*

**Our constraints:**

1. **`X-Recovery-Transaction` — see G1's sibling above; accepted as better than our reuse of the proof header,
   and on the list.**
2. **THE REQUEST FINGERPRINT IS NOT A PROPOSAL FOR US, IT IS A HOLE (G1).** *Our key is the transaction and
   the route, so on a route that takes parameters — `/api/v1/verify-seller?receiver=…&days=…` — a payment for
   one receiver could retrieve the stored answer for another.* **That is one payment buying two products in
   the same sense rule 5 forbids, and their guide is right to insist on it.** *We adopt the fingerprint, the
   409 `request_mismatch`, and we delete it with the request row at thirty days.*
3. **Concurrent retrievals:** *our store returns the same row to any number of them; nothing is written on a
   retrieval, which is what makes that safe.*

## 4. Nothing stored

> 4. Nothing stored -> said clearly, and no second charge for a missing answer.

**THIS IS OUR BIGGEST AGREEMENT AND OUR BIGGEST GAP (G2).** *Their shape is right: a settled payment with no
body is `nothing_stored`; after thirty days it is `response_expired`; an unknown transaction is neither; and
none of the three is a payment challenge.* **We currently let the request fall through to the existing
replay refusal — `401 invalid_payment_proof`, whose text tells the caller its transaction is "unknown, already
used, or below the required amount", which is a guess and can be the wrong one.** *A settled buyer being told
their proof is invalid, when the truth is that we hold nothing for it, is exactly the sentence this rule
exists to replace.* **Adopting their status codes and their `charged_now: false` field.**

## 5. Bind retrieval to the transaction and the route

> 5. The retrieval is bound to that transaction AND that route only.

**BOUND IN THE KEY ITSELF, NOT IN A CHECK.** *`paid_responses` has `(tx_hash, endpoint)` as its PRIMARY KEY,
so the binding cannot be forgotten in a `WHERE` clause somewhere; and the live proof above includes the
refusal: the same transaction against a different route returns no body.*

**Our constraints:**

1. **DECLARED ALIASES ARE THE SAME PRODUCT AND ARE KEYED AS DIFFERENT PATHS TODAY (G4).** *We publish seven
   declared aliases (`/api/v1/seller-check` → `/api/v1/verify-seller`, `/api/v1/trading-signals` →
   `/api/v1/signal`, …), registered at boot. Their guide says an **undeclared** alias is rejected and a
   **declared** one is the same product — we agree with both halves, and today our store would treat a
   payment made through an alias as a different key from the canonical path.* **Fix: canonicalise declared
   aliases before storing and before looking up, and keep rejecting anything undeclared.**
2. **REQUEST PARAMETERS:** *their snapshot compares the concrete path as well as the route — see G1.*
3. **`matchesRoute` returning 403 `route_mismatch`:** *we return 401 today on the other-route attempt
   (refused, no body, no charge ✓). Their code is clearer about the reason for a human reader; adopting the
   distinction between "wrong route" and "invalid proof" is worth doing alongside G2.*

## 6. Retention and permanent aggregates

> 6. The body is kept thirty days with the original request row; settled / delivered / not-delivered follows
>    the permanent aggregate.

**THE THIRTY DAYS ARE OURS AND WERE OURS FIRST.** *They are the horizon this project applied to its own raw
rows on 31.12: raw rows thirty days, the daily aggregate permanent. The body follows the row; the indicator
survives it.*

**Our constraints:**

1. **THE PERMANENT PER-TRANSACTION STATUS ROW IS NOT A PROPOSAL FOR US — IT IS ALREADY THE DESIGN.** *Their
   alternative was a daily aggregate alone, which cannot answer "what happened to **my** payment"; our
   `payment_guards` row keeps the transaction, the route, the settlement time and the delivered indicator and
   **is never purged**.* **Adopted by accident, kept on purpose.**
2. **THE DAILY AGGREGATE OF SETTLED / DELIVERED / NOT-DELIVERED DOES NOT EXIST YET (G3)** — *and their rule
   `settled = delivered + not_delivered` at every point is the right invariant, asserted rather than
   assumed.*
3. **WE KEEP THE PAYER PERMANENTLY; THEY CLEAR IT AT THIRTY DAYS.** *Their sketch clears the payer address
   with the request row. Ours keeps it on the guard row for our own accounting and anti-abuse work, and
   **never publishes it** — the public pin selects every column except the payer.* **Declared as a
   disagreement a reader should see, because "we keep it but do not publish it" is a weaker promise than
   "we delete it", and they may prefer theirs.**
4. **Retrieval never extends the period** ✓ *and after expiry we answer `response_expired` rather than
   nothing at all — once G2 is in.*

---

## What we need from the run, and what we will prepare

*Their check 2 and checks 6–7 need two restarts at points **inside** a request, which an outside clock cannot
place. So the switch they ask for is ours to build:* **a test-only pause, armed by us and disabled after the
run, that holds one agreed test request just after the effect and another just after settlement and before
the effect.** *We will build them, tell them the two UTC timestamps, and record our own readiness times beside
the not-ready responses they observe.* **The boot window is ours and is marked separately in their report, as
they propose.**

**One thing we ask in return, because their guide is honest about it and so are we:** *check 8's thirty-day
boundary cannot be aged on the live service. If they cannot adjust a clock on their side, that part is
recorded as not performed rather than approximated.*
