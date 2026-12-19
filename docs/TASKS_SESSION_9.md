# Tasks for the next session — 19.12.2026 (third)

**The owner approved the prices on 19.12: $25 one-off and $50 a month.** *Recorded here so the decision is in the
repository and not in a conversation.*

---

## 1. THE RECEIVER-CHECK PRODUCT — turn the script into a route

**The price is decided. The script exists (`scripts/receiver_check.py`) and it has already been run against our
own receiver, where it independently reproduced Sipiteno's finding that `0xeda6e120` is a relayer.**

**What is missing is mechanical, and it is the same shape as the cached-price route:**

```
the route            GET /api/v1/receiver-check   (or the name that fits the existing scheme)
the price            $25.00 one-off, and $50.00 a month for up to five receivers
config.py            the two constants, read from there and nowhere else
five surfaces        the 402 challenge · /.well-known/x402 · openapi.json ·
                     the declared-input map · the catalogue lists
and the shop window  README, the funnel, the A2A card
```

**`test_visibility_seo.py` walks every machine spec and fails if one is missing** — *so the five surfaces are not
a checklist, they are a test.*

**Two things that must travel with the product, because they are the product:**

* **The five limits print under every report**, including the sixth the first real run found: *a report cannot
  know whose wallets are whose, so a seller who runs it on itself will find its own canary as its first
  "customer".*
* **The free sample.** *The owner's decision includes it: one real report for a receiver of the buyer's
  choosing, before any payment, so the arithmetic can be checked.* **For a product nobody has bought yet, the
  first customer must see the result before paying for it.**

**Done when:** *the route answers 402 with $25 and the live `payTo`, passes `x402conf resource`, all five
surfaces name it, and a real report for a third-party receiver has been produced and sent to tjxoals as the
free sample.*

---

## 1b. THE LEDGER MUST SAY WHICH PRODUCT EARNED THE MONEY

**The owner asked the question that found this, on 19.12:** *"will it show on my dashboard?"*

**The honest answer today is: the money will, and the product will not.** *The dashboard reads the ledger, the
ledger counts payments, and a payment does not carry the name of the thing that was sold.* **So a $25
receiver-check sale appears as a payment exactly like a $0.005 data call, and the dashboard cannot separate
them.**

**That matters more now than it did yesterday, because there are about to be two products at prices four
thousand times apart.** *A month of data calls is $43; one verification report is $25. **A dashboard that adds
them together reports a number that describes neither business.***

**What to do:** *the payment record carries the route that was paid, and the dashboard groups by it.* **The
route already exists at settlement time — this is a field that is being dropped, not a feature that has to be
built.**

**And the reason it is worth doing before the product ships rather than after:** *every payment already in the
ledger would have to be re-attributed later, and the ones from before the field existed cannot be.* **A field
added late leaves a permanent hole in the history at exactly the moment the history starts to matter.**

**Done when:** *a payment row names the route that earned it, the dashboard can report data calls and
verification reports separately, and a test asserts that a payment without a route fails rather than being
counted.*

---

## 2. THE JOINT NOTE — written, waiting on their numbers

**`docs/JOINT_NOTE_DRAFT.md` exists with our column filled and theirs marked as pending.** *When Sipiteno's v3
arrives, the reply IS that file.*

**And the disputed line goes in as disputed:** *"sixteen of twenty" carries their audit's objection beside our
measurement, and it closes when a real transaction with a paid verdict appears in the rows.*

---

## 3. GLAMA — two minutes, and it needs the owner

*The description says three tools where there are eight. The listing itself is correct and is already armed
with a token at `/.well-known/glama.json`, so a signed-in edit unlocks it.* **This is the only task in the list
that cannot be done from the repository.**

---

## 4. THE MARKET NUMBER INTO THE PULSE

**Measured by `@0xsstat` on 18.12 and it is the best market figure we have:**

```
x402stats, 30 days
  reported volume                        $2.11M
  organic after filtering wash and dust  $1.57M
  sellers with at least one payment      12,594
  sellers earning $100+ from 3+ buyers   81
  MEDIAN SELLER REVENUE                  $0.04
  top 10 wallets hold                    89% of reported volume
```

**It goes in with its source and its date**, like every other number in that document. *And it says something
the document currently cannot: the median seller on this rail has earned four cents, and our own lifetime is
$3.55 — eighty-eight times the median.* **Not a boast: a denominator.**

---

## 5. THE COORDINATION TOOL — and the rule it came from

**`scripts/claim_work.py` and `docs/WORK_CLAIMS.md` exist, and `SESSION_PROTOCOL.md` §5a records them.**

> *"A tool that catches a collision of IDENTITY does not catch a collision of WORK. The section code is an
> identity; 'I am writing the reply to Pharos' is work."*

**Use it before starting anything that takes more than a few minutes.** *Two sessions must be able to work in
parallel — the failure was never the parallelism, it was the silence.*

---

## 6. AND THE HABIT THAT CAME OUT OF TODAY

**A zero result from a Gmail `TO` search never means "not sent".** *`TO tjxoals455@gmail.com` returned nothing
while the letter sat in the folder, because Gmail does not index immediately.* **`check_sent_folder.py` lists
rather than searches, which is why it works.** *When a search returns nothing, check the search before believing
the absence — and today that rule was paid for twice, once by us and once by the owner.*

---

## The one sentence from today worth keeping

> **The product we are selling is literally the method with which we caught our own mistakes.** *Two people asked
> about a licence in one day, not because we are cheapest, but because we publish how we count and where we are
> wrong.* **Accuracy turned out to be better marketing than any letter we wrote.**
