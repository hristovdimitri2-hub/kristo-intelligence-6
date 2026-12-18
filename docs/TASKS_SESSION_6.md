# Tasks for the next session — 18.12.2026

**Read `docs/PROMPT_FOR_NEXT_SESSION.md` first** — *what to read, the rules, and the numbers.* **Then this.**

**Where we are, in one line:** *the pulse runs daily with thirteen sources and names three populations, the
cached price is live at $0.005, and a third party's chain read found **one settlement our ledger does not
have**.*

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

## 5. THE OWNER'S STEP

**`x402apis`:** *sign in as `hristovdimitri2-hub` → the claim page → copy the token under "Option 2: a file"
→ set it as `X402APIS_CLAIM_TOKEN` in Render → Verify.* **One claim covers all fourteen endpoints.**

## 6. REPLIES THAT ARE OWED

* **`Sipiteno`** — *they published their own ledger (628 endpoints, 99 settlements from 5 external wallets,
  $0.35) and answered the question we asked rather than asking it.* **We sent ours in their format; if they
  reply, it is a peer conversation worth having.**
* **`CipherHouse`** — *they accepted our funding-trace paragraph and improved it: "operator test says the
  money leads to the SELLER; yours says two payers may not be INDEPENDENT." Different questions.* **They
  measured it: 85 of 3,848 payers (2%), 24 already operator test, 61 labelled by their own behaviour.**
* **`x402station`** — *their recommendation is a live block in the pulse with their four classes and their
  confound.* **Check whether that block exists.**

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
