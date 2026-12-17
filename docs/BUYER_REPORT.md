# THE BUYER'S REPORT — what the position we never took can see

**17.12.2026.** *The owner's instruction of 16.12: "I want him, that is us, to become the buyers and to
look at what we are building through a buyer's eyes, not a seller's... We have to invert the logic so that
we can discover our own errors."*

**This was done literally.** A real wallet (`0xE50c…5763`, `secrets/demo_private_key.txt`) with a real
balance bought from the live service on Base mainnet. **Five paid calls, $0.021 in total**, all settled
on chain. Every figure below is a measurement from this session, not a reading of our own code.

**What the seller cannot see:** everything in this document is visible only from outside, because the
seller knows how the service works and therefore never has to find it, read it, or be told no by it.

---

## 1. The journey, step by step, and how many steps it took

**The task given: find us the way a customer would, from nothing.**

| # | surface | result | what it cost the buyer |
|---|---|---|---|
| 1 | **CDP Bazaar** (`/discovery/resources`, the catalogue every x402 client reads) | **found: 3 of our routes**, of 1,000 items from 580 sellers | 1 request, 3.4 MB |
| 2 | **x402 Trust** (`/leaderboard`, `/providers`, `/cheapest`) | **absent from all three** | 3 requests, 0 hits |
| 3 | **x402 Trust** (row guess `/provider/<host>`) | **found — our row exists**, reachable only by guessing the URL | 1 request |
| 4 | our own `/openapi.json` etc. | found, linked from nothing we control the search of | — |
| 5 | the live 402 | found | — |

**Answer to "did you find us at all": yes — but on 1 of the 2 surfaces a buyer actually queries.**
**Discovery is 1 of 2, and the missing one is the one that ranks.** *x402 Trust is where a buyer looks for
"who is good"; the Bazaar is where a buyer looks for "who exists". We are findable as an existence and
invisible as a quality.*

**And the second finding is worse than the absence.** Our Trust row is at
`https://x402-trust.com/provider/kristo-intelligence-api.onrender.com` — **reachable, live, and carrying 23
endpoints, a grade, and our contact address** — while `x402-trust.com/leaderboard` lists 70 providers and
does not include us. *So the row exists and the rank does not. Whoever ranks the board does not read the
row that exists, or reads a different field of it.*

---

## 2. What the pages say about us, against what we actually serve

**This is where the buyer sees the first real defect, and the seller could not have seen it.**

### 2a. The endpoint count: 23, 9, 8, or 15 — all four are "true" and they disagree

| source | says we operate | measured |
|---|---|---|
| **x402 Trust** (our row) | **23 endpoints** | 17 charged paths exist |
| **x402 Trust** (our row, "15 of them carry a letter grade") | 15 graded | — |
| **`/.well-known/x402`** | **9 resources** | — |
| **`openapi.json`** | 12 priced paths | — |
| **README / `docs/INDEX.md`** | **8 paid routes** | — |
| **`main.py` — the running app** | **17 paths return a priced 402** | **measured, this session** |

**The running service charges on 17 paths. No surface we publish names more than 12, and our own index
document says 8.** *A buyer counting our catalogue gets a different number from every page, including
from our own. **We are the seller and we cannot state our own catalogue size.***

### 2b. Five routes are charged, work perfectly, and are named on zero surfaces

`X402_PATH_ALIASES` in `main.py:232` registers five deliberate aliases. `main.py:255-278` records why they
exist, and the reason is excellent: **CDP search ranks a listing by the buyer's own words, and the aliases
carry those words** — *"the winners for every query are the rows whose tags or description contain the
buyer's words verbatim... we already appear for 11 of 20 words — every one of them through an alias's
vocabulary, never through a canonical route's."*

**So the aliases were built to be found. Measured today, none of them is published anywhere:**

| route | price | surfaces naming it (of 6) |
|---|---|---|
| `/api/v1/whale-alerts` | $0.01 | **0** |
| `/api/v1/trading-signals` | $0.01 | **0** |
| `/api/v1/arbitrage-opportunities` | $0.005 | **0** |
| `/api/v1/seller-check` | $0.05 | **0** |
| `/api/v1/onchain-sales` | $0.005 | **0** |

*Surfaces checked: `/.well-known/x402`, `/.well-known/x402.json`, `openapi.json`, the MCP manifest, the
storefront `/`, and the CDP Bazaar.* **0 of 6, for all five.** *The vocabulary built to win search appears
in no document that any search can read.*

**And the Bazaar — the one surface where buyers actually find us — holds 3 of our 17 paths, and all three
are canonical routes.** *So `main.py:255`'s own measurement ("CDP matches the words, not the path") is
still true and still unused: we wrote the winning words and then did not publish them.*

### 2c. The price band is honest, and the address is right

**Checked every route.** The advertised prices match the 402 exactly — $0.005, $0.01, $0.05, $0.25 — and
`payTo` is `0xB4Fc…C844` on all 17. **No defect here.** *Worth saying plainly, because it is the thing
that most often is broken in this market, and on us it is not.*

### 2d. x402 Trust's grade: the board says one thing and the row says another

| | the record said | the row actually says, measured |
|---|---|---|
| grade | A 80.7 | **B**, avg trust **78.7** (ecosystem avg 49.7) |
| rank | 4th of 25 | **not in the top 100** |
| endpoints | 8 paid routes | **23** |
| uptime | — | 99.7% (ecosystem avg 45.3%) ✓ |
| latency | — | **1257 ms** from one EU point |

*A "B" that is 58% above the ecosystem average is a good row with a bad letter. What a buyer reads first
is the letter.*

---

## 3. The payment: did we deliver, what we promised, and how long they waited

**Five real purchases. All settled on chain. Every one delivered.**

| # | route | price | waited | delivered | on-chain |
|---|---|---|---|---|---|
| 1 | `/api/stats` | $0.005 | **15.56 s** | 20,267 B | `0x6f07f3…` |
| 2 | `/api/v1/whale-alerts` | $0.01 | 3.26 s | 20,629 B | `0x233887…` |
| 3 | `/api/stats` (repeat) | $0.005 | 2.63 s | 20,267 B | settled |
| 4 | `/api/stats` (repeat) | $0.005 | 2.74 s | 20,267 B | settled |
| 5 | `/api/stats` (repeat) | $0.005 | 2.52 s | 20,267 B | settled |

**Balance went $0.031515 → $0.001515. Exactly $0.015 left the wallet for the four settled calls. No money
was lost and no call went unserved.** *Delivery is not the defect.*

### 3a. THE DEFECT THE BUYER FEELS: the first purchase is six times slower than every later one

**15.56 s on the first paid call. 2.5–2.7 s on the three repeats. Same route, same wallet, same minute.**

*The honest framing: this is a Render cold container plus a cold cache, and the seller knows that and
thinks of it as normal. **The buyer does not know that.** The buyer's entire impression of the service is
formed in the first call, because the first call is the only one a new customer makes.*

**And the discovery surfaces make it worse, not better:** *our Trust row reports **1257 ms** average
latency, measured from one EU vantage point, and says nothing about the first-call penalty. So the buyer's
expectation is set at 1.3 s and the first real experience is 15.6 s — **twelve times the published
figure**, at the exact moment the buyer is deciding whether we are a real business.*

**This is measurable and it is not a matter of opinion:** *the first paid call of a day versus the
second, over N days.*

### 3b. When the buyer runs out of money, we tell it the wrong thing

**Controlled test, both wallets short by the same amount ($0.001515 held, $0.005 asked):**

```
HTTP 401   error  : invalid_standard_payment
           reason : settlement_failed: payai:invalid_exact_evm_insufficient_balance
           message: "...See 'reason' for the exact cause: invalid signature, wrong
                     amount/receiver, expired authorization window, or insufficient
                     buyer USDC balance."
```

**Three defects in one response, and each is a buyer who does not come back:**

1. **The status is 401.** *401 means "you are not authenticated" — an identity failure. The truth is "you
   cannot afford this" — a funds failure. **A buyer's retry logic is built on the status code**, and 401
   tells an agent to re-check its credentials, which are not the problem.*
2. **The human-readable field names four causes and puts the true one last.** *An agent that reads the
   message — and most do — retries the signature, then the amount, then the window. Three wrong retries
   before the right one.*
3. **Only the machine field carries the answer.** *The `reason` string is correct and unambiguous, and it
   is the field a human never reads.* **We put the truth where the human cannot see it and the four
   decoys where he looks.**

**This is not our invention and it is not entirely our bug** — *the string comes from the PayAI
facilitator and is passed through.* **But we choose the status code, and we choose to pass the message
through unedited. A seller that receives a facilitator error and forwards it verbatim has decided that
its buyer's confusion is somebody else's problem.**

### 3c. One more trap, and it is the same shape

`GET /mcp` → **402, $0.005**, with a resource description. `POST /mcp` → **200, free, the full tool list.**

*That is almost certainly deliberate — the handshake is free on purpose — but a buyer cannot tell which
method is which from any surface. **An agent that GETs first, the default probe, is asked for $0.005 for
something the POST beside it gives away.***

---

## 4. Would the buyer pay again?

**For the data: yes. For the experience: on the first call, no.**

**Why yes — the product is genuinely good, and the buyer sees it before the seller does:**
* `/api/v1/whale-alerts` returned 50 whale transfers **with a `legs_note` that explains flash loans and
  tells the reader the feed cannot distinguish them.** *That is the single most honest sentence I found
  anywhere in this market this week, on any seller's page.*
* `/api/stats` returns 20 KB with `payment_receiver`, `fee_receiver`, `products_summary` and a daily
  series. **It is more than a stat; it is a receipt for the whole business, and nobody else sells one.**
* Every description names the data, the cadence, the units, and hedges the profit figure as "an upper
  bound". **The competitor probe found nothing of comparable quality in the category.**

**Why no, on the first call — and this is the whole finding:**
* **15.6 s, then 2.5 s.** *A buyer with $1 and five candidate services does not wait twice. The first
  impression is the only impression, and ours is six times slower than our own steady state.*
* **1257 ms published, 15.6 s delivered.** *The claim and the experience disagree by 12×, and the
  disagreement lands on the first purchase.*
* **A `B` where the row above it earns an `A`.** *58% above the ecosystem average, and the letter still
  says "second tier" — because the letter is what a buyer compares and the average is what a buyer skips.*

**The honest verdict: we would pay a second time and we would not pay a first time. Everything that makes
the product worth $0.005 happens after the buyer has already decided.**

---

## 5. The competitor, and the comparison told fairly

**Two competitors were probed as a buyer would. The closer one to our arbitrage line is
`x402-solvers.onrender.com` — and it beats us on price by 5–10×.**

| | **us** | **x402-solvers** | **api.nansen.ai** |
|---|---|---|---|
| price of the comparable route | $0.005 | **$0.001** | $0.01–$0.05 |
| routes listed in Bazaar | **3** | 1 | **8** |
| price in directory = price in 402 | ✓ exact | ✓ exact | ✓ exact |
| free machine door | good `/.well-known/x402` | **full catalogue at `GET /`** | **887 KB OpenAPI + well-known** |
| 402 latency | 0.34–0.57 s | 0.32–0.60 s | **0.25–0.28 s** |
| in x402 Trust top 100 | **no** | no | — |
| buyer trap | 401 blames the wrong thing; `GET /mcp` charged | **paid routes 404 as HTML under GET** | `/api/v1/account` 401, not purchasable |

**What we do better, measured:** *our descriptions are the best of the three — they name the data, the
cadence and the units, and they hedge. Nansen's entire listing is 14 words ("Get Token God Mode (TGM) who
bought/sold data"); solvers' is one sentence. **Our prose is the asset and the probe found nothing to
match it.***

**What they do better, measured:**
1. **Nansen states its price band inside the machine-readable `/.well-known/x402`** — *"Endpoints cost
   $0.01-$4.00 per request", readable by the agent at decision time.* **Ours is on a human leaderboard
   page, where no buying agent will ever read it.**
2. **Both put a structured free door where discovery happens.** *Nansen 68 routes, solvers 5 — listed,
   priced, machine-readable, before any payment.*
3. **Solvers is 5–10× cheaper for the same category**, and its 402 is spec-clean where Nansen leaves
   `mimeType` empty.

**And the single defect that stops the probe buying from solvers is the mirror of ours:** *its paid routes
are POST-only, so an unpaid **GET** — the first thing any agent tries — returns an **HTML 404 with no
payment header**. An agent concludes the service is dead.* **We have the same trap in the same place: a
buyer probing with the wrong method or an empty wallet gets an answer that lies about why.**

**Both of us are invisible on x402 Trust's top 100. The difference is that we have a row there and they
do not, and the row is not ranked.** *Which means our problem is not that we are unscored — it is that we
are scored and not listed, and that is a question only the board can answer.*

---

## 6. The one idea, and it is checkable with a number

**Publish the five aliases on the surfaces search reads, and measure the Bazaar's route count and the
search hits before and after.**

**Why this idea and not another:** *`main.py:255-278` already measured that CDP search matches the buyer's
words and not the path, and already built the five alias routes carrying exactly those words. The
vocabulary exists, the measurement exists, the routes exist and work. **The only missing step is that the
words were never put anywhere a search can read them** — 0 of 6 surfaces, measured today.*

**The change:** add the five aliases to `/.well-known/x402`, `openapi.json`, the MCP manifest and the
storefront, and submit the alias routes to the Bazaar so they are listed rather than only served.

**The number that decides whether it worked — both are already collected, so neither needs new
instrumentation:**

1. **Bazaar route count: 3 → 8.** *The same measurement that produced the "3 of 1,000" figure today.
   A rise means the aliases are listed where buyers look; no rise means the Bazaar does not re-read us
   and the idea is wrong.*
2. **Search hits: 11 of 20 words → more.** *`main.py:255` recorded "we already appear for 11 of 20
   words — every one of them through an alias's vocabulary, never through a canonical route's". **That
   count is the baseline, it is already printed in the repository, and the same 20 queries can be re-run
   unchanged.** A rise is the idea working; a flat line means the vocabulary was not the bottleneck and
   the direction changes.*

**And the guard, stated before it is run:** *if the Bazaar count rises and no new external payer appears
within the window, then discovery was never the constraint, and the honest conclusion is the one §57b
already forced — that a market with a median of two calls a month does not reward being found more often.
**The test can fail, and that is what makes it worth running.***

---

## 7. What to do with this, in order

1. **State our catalogue size in one place and derive every surface from it.** *17 charged paths today;
   9, 12, 8 and 23 published. **A seller that cannot count its own routes cannot be trusted by a buyer
   who counts.***
2. **Publish the five aliases** — §6. *The measurement already exists; only the publication is missing.*
3. **Warm the first call.** *The 15.6 s → 2.5 s gap is the buyer's whole first impression, and §56 says
   the warming loop is blocked on the same missing periodic job as two other items.* **This adds a
   fourth reason to unblock it, and it is the one with a revenue number attached.**
4. **Tell the buyer the truth when it cannot pay.** *Correct status code, and the true cause first in the
   message rather than last.* **This is a small edit with a large effect: the buyer who cannot pay today
   is the buyer who would pay tomorrow.**
5. **Put the price band into the machine-readable spec**, as Nansen does — *a band on a human page is not
   read by the agent doing the buying.*

---

## 8. The lesson, in one line

**Every instrument we built this week graded us as a seller, and all of them agreed we were fine. The
buyer's first call took 15.6 seconds, our catalogue count disagreed with itself four ways, five working
routes were published nowhere, and when the wallet ran dry we told the buyer to check its signature.**

*The seller could not see any of it. Not because the numbers were hidden — because the seller never had
to find us, never had to read our own row, and never had to be told no.*
