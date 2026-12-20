# The demo caveat, and the tasks in order — 20.12.2026

---

## 1. THE OWNER'S CORRECTION, AND IT INVALIDATES A NUMBER I PUBLISHED

**He checked the Kristo Intelligence dashboard himself: the payments on the $0.25 routes are from OUR OWN DEMO
KEY.** *So the seven payments totalling $1.75 that I read out of `payment_attempts` and called a first sale are
**our own test traffic**, not a customer.*

**What I did wrong, precisely:** *I grouped `payment_attempts` by path, saw five payments on `/api/v1/demand-census`
and two on `/api/v1/endpoint-demand`, and reported "seven sales, $1.75, the $0.25 routes work".* **I never asked
whose key paid.** *The dashboard answers that in one look and I did not look.*

**This is the same defect this project has spent a week finding in other people's work:** *a settlement count
that includes the seller's own tests is a number that flatters its owner.* **CipherHouse publishes that exact
warning, Sipiteno measured it on their own ledger, and I reproduced it on ours in a single query.**

**And the standing consequence:** *every total read from `payment_attempts` must be split before it is quoted.*
*The ledger mixes demo, canary, auditor and customer traffic, and **the `product` column the session added
yesterday does not separate them — it names the product, not the payer's relationship to us.***

**So the honest position on revenue today is unchanged: the external figure is the one measured on chain and it
is small.** *Nothing in this document should be read as a sale until the payer is known not to be ours.*

---

## 2. WHAT IS ACTUALLY TRUE TODAY

```
PRODUCT 1   data per call              $0.005 - $0.05    routes live, external revenue small
PRODUCT 2   receiver check             $25 per report    route live, never sold
PRODUCT 3   census delta               $25 a month       price approved, route NOT built

THE EXTERNAL CUSTOMERS: two enquiries in one day (Pharos, tjxoals), neither converted yet
THE CLOSED CONVERSATION: CipherHouse, and nothing is owed either way
THE PRIVATE REPOSITORY: kristo-intelligence-data exists and holds the record
```

**The one thing that is genuinely new and genuinely ours:** *the receiver-check product and the census delta,
both of which sell the METHOD rather than the data — and both priced at $25.*

---

## 3. THE OWNER'S TASKS — five clicks, all independent of any agent

```
1. github.com/hristovdimitri2-hub/foresight-oracle/settings/access
   -> Add people -> Tarantincho -> Write                          FIRST

2. the same page -> Danger Zone -> Change visibility -> Make private   AFTER

3. github.com/hristovdimitri2-hub/kristo/settings -> Make private
   (competition documents)

4. kristo-inteligents · x402 · awesome-x402 -> Settings -> Delete
   (the last two are copies of public repositories and cannot be private)

5. Glama -> sign in -> edit the description from three tools to eight
```

**The order matters only for the first two:** *making the repository private before the invite is accepted
leaves Martin without access.*

---

## 4. THE WORK THAT REMAINS, IN THE ORDER I WOULD DO IT

**a. The census-delta route at $25 a month.** *The price is approved, the two snapshots exist, the delta is
computed: 999 new agents, 623 stopped, 871 returned.* **What is missing is the route, the five surfaces and the
two constants in `config.py` — which the owner has now permitted.**

**b. The receiver check: the conformance run and the free sample.** *`x402conf resource` has never been run
against it, and a $25 route whose 402 has never been confirmed is more expensive to assume. Then a real report
for a third-party receiver, sent to tjxoals before any payment.*

**c. The seven unmeasured payers, on a fresh RPC budget.** *Sipiteno said not to hurry, which is permission to do
it properly rather than a reason to forget it.*

**d. The four line-count tests.** *Rewrite them to check the pointer rather than the length, because the public
HANDOVER is now a pointer and the floor that watched a long record cannot watch one.*

**e. The dates of the demo payments, and the split of every ledger total.** *Not for curiosity: because every
number quoted from that table has to be attributable before it is said out loud.*

---

## 5. THE ARRANGEMENT THAT ENDS THE CHAOS

**One agent, and it is this one.** *The owner's decision of 20.12.*

**Reports are written to files, not sent as messages.** *If the $1.75 report had been a file with a "whose key
paid" line in it, the demo caveat would have been in it before it reached anyone.*

**And one rule from today, paid for twice:** *before a total is quoted, ask whose traffic it counts.*
