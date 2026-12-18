# Tasks for the next session — 18.12.2026

**Read `docs/PROMPT_FOR_NEXT_SESSION.md` first** — *what to read, the rules, and the numbers.* **Then this.**

**Where we are, in one line:** *the pulse runs daily with thirteen sources and names three populations, the
cached price is live at $0.005, and a third party's chain read found **one settlement our ledger does not
have**.*

---

## ALREADY DONE — the owner did these on the morning of 18.12, do not re-issue them

**1. `x402apis` — CLAIMED.** *The owner signed in as `hristovdimitri2-hub`, copied the token from Option 2,
set it as `X402APIS_CLAIM_TOKEN` in Render, and the page now reads:*

> **"You've claimed this host (verified by file). Your account"**

*All fourteen endpoints are claimed, which means the listing is now one we can correct ourselves — the first
such surface this project has. **The three earlier attempts failed because the token was a text literal in
`main.py` and could not be changed without a deploy; it is an environment value now.***

**2. `CipherHouse` — POSTED, BOTH WAYS.** *The reply went by email to `cipherhouse@ratingplay.cc` and as a
comment under their case study on `r/x402`.* **And it was posted with the corrected second paragraph:** *the
draft's original claim — "none of the six was funded from my own addresses" — was already false by the time
it was pasted, because our own measurement had found one payer funded with $0.06 from our gas wallet.*
**That correction is the reason the reply landed: they answered it and improved our wording.**

---

## 0. THE TASK THAT CAME BY LETTER ON 18.12 — read this before task 1

**María K of Sipiteno (`sancionsal.dev`) replied to the letter about their *State of x402: December 2026*
article, and her reply carries the most useful strategic finding anyone has sent us. Three things came with
it, and all three are ours to act on.**

### 0a. She inverted our conclusion, and she is right

> *"That the top 1% of buyers are about 90% of the volume does not invalidate the discovery thesis, it
> reinforces it. **It means the game is not finding more buyers, but converting first payments into fifth
> payments.** We wrote 'discovery is the bottleneck' because that is OUR bottleneck at our stage: 7 payers, no
> repeat buyers yet. You are describing the game at your stage. **Different stage, different bottleneck. Your
> data indicates: stop optimising for new wallets, start designing repeat purchases.** That is the most
> valuable lesson and I am applying it."*

**Our own ledger agrees with her and we had not drawn the conclusion:** *ten external payers in thirty days,
and none returns.* **So the priority in this document changes: everything in tasks 1–4 is plumbing, and this
is the thing that decides whether the plumbing matters.**

**What to do:** *design the repeat purchase. The first concrete question: an agent that called once has no
reason to call again unless something it already receives tells it to.* **Candidates, cheapest first:** *a
subscription-shaped route whose response carries what changed since the caller's last call; a free digest
mailed or published per caller class; or **a paid call that returns a token the caller can present to get the
next one cheaper — a loyalty mechanism an agent can actually hold.*** **Done when a route exists whose
designed purpose is the second call, and a test asserts the mechanism.**

### 0b. She asked for the exact query so she can replicate our number

> *"When you run the Tempo read, note the exact query and the block range. I will replicate it on our receiver
> and we can compare the two numbers. **Two sellers, same method, published side by side.** That is how this
> line gets an honest denominator."*

**What to do:** *write down the query, the block range, the token address, the dedupe rule and the
`eth_getCode` check — as a document, not as a message.* **And send it.**

**Done when:** *`docs/PAYER_READ_METHOD.md` exists, is precise enough for a stranger to reproduce a number we
published, and has been sent to her.*

**And publish side by side, hers even if worse than ours and ours even if worse than hers.** *That is the only
version of this that is worth anything.*

### 0c. She is publishing her own error rate, and she asked to use our method

> *"A payment recorded on chain but missing from the ledger is not a data error. **It is invisible revenue.**
> If 1 in 25 of yours was lost, I assume ours is worse. We are doing the same reconciliation with our 99
> settled payments against Base this week, hash by hash, without trusting our own records. **I will publish
> the error rate anyway.**"*

**And on the operator-test share:** *"your CipherHouse number 833/2750 should frighten everyone building on
this rail. We will add 'where the payer's money came from' as a column in the next revision, and I would like
to use your method, with credit, linking to your /pulse."*

**What to do:** *the reply is drafted and needs sending — it gives her the query, the scope warning ("my first
read stopped at one page of a paginated endpoint; check your range before your arithmetic"), the credit
instruction (link `/pulse` rather than a name, because the document carries its own dates), and the agreement
to publish side by side.*

**Done when:** *sent, and her next revision is checked for whether the funding column cites the method
correctly.*

---

## 1. THE COMPLETENESS OF THE LEDGER — this is the first task

**THE DEFECT, MEASURED.** *Agent Economy published 25 transfers with hashes and blocks for 2–15 December. We
compared them against our own ledger row by row:*

```
their rows        25 rows, 9 wallets, $1.0100
our ledger        28 rows
match by hash     24
theirs only        1
ours only          4   (all on 01.12, before their window)
sum differences    0
```

**The one that does not match is OURS.** *`0x1468387f…`, block 69,228,407, $0.005, a payer who has paid us
eight times. The chain shows a successful transaction, `AuthorizationUsed`, and a USDC transfer to our
current receiver. **Our ledger has no row for it.***

> **A buyer paid and our book says it did not happen.** *No tool of ours could find it, because every tool
> reads the ledger, and the defect is the ledger's silence.*

**What to do:** *compare every USDC transfer to our receiver, for the whole history, against `payment_guards`
for the same window.*

**Done when:** *every on-chain transfer has a ledger row, or the absence is explained.*

**And the question that follows immediately:** *one was found by comparing 25 rows. **How many are there in
the other 190?** "One payment is proven; that it is the only one — not."*

## 2. MAKE IT REPEATABLE, NOT A ONE-OFF

**The reconciliation was done by a third party, over a 25-row window they chose.** *That is the wrong
dependency: the next one will not be told to us.*

**What to do:** *a script that compares the chain against the ledger and shouts on any difference.*

**Done when:** *it runs on a schedule, and a deliberate divergence makes it fail.*

## 3. THE MECHANISM OF THE LOST SETTLEMENT

*Why did that row not get written?* **The hash, the block and the payer are recorded** in
`docs/SETTLEMENT_RECONCILIATION.json`, so there is something to work from.

**Done when:** *the cause is named — a race, a deadline, an exception swallowed by a guard — and a test
reproduces it.*

## 4. THE PAID PATH — the measurement that decides

**Measured after `--threads 16`:**

```
unpaid, quiet             0.38 s
unpaid, 40 concurrent     0.99 s
PAID, quiet               2.02 s     under the bar
PAID, 24 concurrent       7.26-9.68 s  over it
```

**The fastest of 24 concurrent paid calls was 7.26 s — 3.6× the quiet one — so they were all waiting on
something SHARED, and the cause is not thread count.**

**The named hypothesis, so it can fall:** *24 settlement attempts from ONE wallet, and PayAI may serialise by
address.*

**The measurement that decides:** *an unpaid storm that SIGNS but does not call the facilitator.* **If that
storm is fast, the facilitator is the bottleneck; if it is slow, signing is.**

## 5. REPLIES THAT ARE OWED

* **`Sipiteno`** — *they published their own ledger (628 endpoints, 99 settlements from 5 external wallets,
  $0.35) and answered the question we asked rather than asking it.* **We sent ours in their format; if they
  reply, it is a peer conversation worth having.**
* **`x402station`** — *their recommendation is a live block in the pulse with their four classes and their
  confound.* **Check whether that block exists.**
* **`CipherHouse`** — *already answered once and improved our wording; nothing is owed unless they write
  again.*
* **`Agent Economy Report`** — *they published the 25 transfers and we reconciled them; **the one row that
  did not match is ours, which is what task 1 is about.** They have earned being told the outcome, since
  their list is what found it.*

---

## The rules this round produced, and they are worth keeping

**On zeros:**
> *When a number is zero and you believe it should not be, check **what fraction it is over** before checking
> **what it measured**. The denominator is invisible in the finished number; the mechanism at least has a
> name. So the mechanism gets checked first, and it is usually not the answer.*

**On the ledger:**
> *A book that is read by its own tools cannot see its own silence. Comparing it against somebody else's read
> of the chain is not a check — it is the only way to see what was never written.*

**On a series:**
> *`catalog-daily.csv` shows `resources` jumping up to 95% between adjacent days while `paid_calls_30d` moves
> 0.1% on the same days. A catalogue does not gain and lose 90,000 endpoints in a day, twice, in opposite
> directions, while its calls stand. **A series whose definition moved is two series glued together**, and
> two of the four columns were refused with the percentages rather than used quietly.*

**And the one that stands in front of everything:**
> **Visibility in this ecosystem is a consequence of payment. A first customer is not found — it arrives from
> a list the buyer already had.**
