# The joint note — two sellers, one method, both books

**Status: DRAFT, waiting on Sipiteno's v3 numbers.** *Agreed word by word between Dimitri (Kristo
Intelligence) and Maryan K. (Sipiteno) on 18–19 December 2026. The categories are settled, the windows
are stated with both bounds on both sides, and the one disputed line is marked as disputed.*

**WHY THIS IS A DOCUMENT RATHER THAN A LETTER.** *A letter is one side speaking. This is text both
sign and publish, so it lives in the repository where both can read the same bytes — and the moment
their numbers arrive, **the reply IS this file** with their column filled.*

---

## What this note is

Two sellers on the same rail, with the same method, publishing their own books side by side. Neither
is a rater and neither is measuring the market: **both are measuring themselves, from the chain, and
saying what they found even where it is unflattering.**

The method is the one Kristo published on 18 December, and Sipiteno ran it against their own receiver
the next day: `eth_getLogs` on USDC on Base, `topic0` = Transfer, `topic2` = the receiver, decoded
from/to/value, deduped by `(tx_hash, log_index)`, and `eth_getCode` on every payer so a contract is
never counted as a person. **The window is derived from real block timestamps, never from an assumed
seconds-per-block** — *Kristo shipped that bug first and published it.*

---

## The categories, settled

Every settlement either counts as a customer's or is excluded, and **every exclusion is asserted in
code with a named cause** — never in a footnote.

| class | what it is |
|---|---|
| **ours** | the seller's own wallets: receiver, retired receiver, gas wallet, demo buyer, operator contract |
| **test-probe** | a catalogue's canary or the seller's own probe traffic |
| **relayer** | **1,000 or more outgoing USDC transfers to distinct addresses in window** — *Sipiteno's threshold and Sipiteno's technique, and theirs is better than ours: one `eth_getLogs` with `topic1` = the payer* |
| **delegated** | `eth_getCode` returns 23 bytes beginning `0xef0100` — an EIP-7702 delegation. **Counted as a class, not excluded from being a customer**: a delegated EOA can be a customer in a way a router cannot, so it stays in the external column with its class named |
| **attributed-but-uncalled** | a named cause for an excluded settlement that no other class explains |
| **UNNAMED** | **a hard failure line.** *If the script ever prints UNNAMED EXCLUDED, one of us gets to say so* — **Sipiteno's addition, and better than what Kristo asked for.** |

**A repeat payer is a second settlement from a wallet belonging to none of the excluded classes.**
*That definition is Kristo's, and it is the one that matters: without it the metric is won by exactly
the actor that games everything else.*

---

## The numbers

### Kristo Intelligence — `kristo-intelligence-api.onrender.com`

```
window      first settlement 2026-11-19, bounded by request_log's thirty days
            chain read over blocks 51,595,461 .. 71,973,214, deduped by (tx_hash, log_index)
receivers   0xB4FcF8ef52b5DC275924AeD2baE94FE6cb7fC844   (current)
            0xd4cdA900839c0feD4374EE37EA0dbe8E4C6fd08f   (retired 10.11.2026)

chain transfers to our receivers        223        $3.591
ledger rows                             206
matched by hash                         203
ON CHAIN, NOT IN OUR LEDGER              20        $0.128
ledger rows not on chain in window        1

  of the twenty:  ours 16 ($0.1140)   external 4 ($0.0140)
    11  no row in either table        (ours 10, external  1)
     4  confirmation race             (ours  3, external  1)
     3  durable-claim refusal         (ours  3, external  0)
     2  reverted receipt, fail-closed (ours  0, external  2)

payers                       22        exclusions applied: ours 3, delegated 2, relayer 2
EXTERNAL payers              15
  second settlement <= 7 days    20.0%  (3 of 15)
  RETURN over 1 hour             26.7%  (4 of 15)
  (without exclusions            40.9% and 31.8% -- the difference is the relayer)
```

**Our external miss rate: two rows, for $0.008.** *Four external transfers are absent from the ledger;
two of those are reverted receipts that moved no money, which leaves two.* **Stated as Sipiteno stated
theirs, because a miss rate over a seller's own canary traffic is a defect of the book rather than a
delivery failure.**

### Sipiteno — *their own book, in their words, sent 31.12.2026*

**THEIR PARAGRAPH, NOT OUR SUMMARY OF IT.** *Sipiteno asked on 01.01.2027 that this column be filled with a
paragraph from their own letter rather than with our reading of their numbers, and it is printed exactly as
they wrote it — because a joint note whose second half is paraphrased by the first party is not joint.*

> **Our own book, base window 19–27 December: 12 candidate settlements, 0.075 USDC, 7 wallets. Of these, 5
> settlements and 0.058 USDC are catalogue test crawlers under their own published policy, excluded. The rest
> are automation or probable researchers, plus one unknown call of 0.005. Verified external customer: 0
> proven. Repeat payer: 0 proven. Our own canary and the funding are excluded, never counted as revenue.**

**AND THEIR INSTRUCTION ABOUT THE TWO INSTRUMENTS, WHICH IS THE PART A READER COULD OTHERWISE CONFLATE:**
*"the measurements I sent with the guide refer to the receivers, so keep both instruments separate."* **So
this note carries two different measurements from Sipiteno and they are not comparable:** *the paragraph above
is **their own book** (their receiver, their settlements), and the table below is **their independent read of
our receivers**.* **One is a seller measuring himself; the other is a seller measuring us.** *Printing them in
one table would be the single most misleading thing this document could do.*

### Sipiteno's independent read of OUR receivers — *as sent to us on 01.01.2027*

*This is the half of the note that is theirs rather than ours, and it is the harder half: **an outside
party counting our settlements from the chain, with their own exclusions, and reporting what they cannot
attribute.** It is printed with their window and their two exclusion thresholds, because a count without
its threshold is a count that can be read as something else.*

```
window              2026-12-25 .. 2027-01-01 18:12 UTC
settled Base USDC payments to our two receivers        20

after removing our own wallets, the crawlers,
the known verifiers AND Sipiteno's own wallets:
    remaining, origin undeterminable                   5   ($0.025)
    none of the five was to /api/v1/verify-seller

with only our own wallets and the crawler 0xeda6…d776 removed:
    remaining                                         11

verified attributed calls from their side              0
```

**What the two thresholds are for.** *Five and eleven are the same payments under two different rules about
who is excluded, and printing them side by side is the point: **the number depends on the exclusion list, so
the exclusion list is part of the number.*** **Their counting details, with every exclusion and its limits,
accompany what they sent; it is their snapshot for their own 5 January statement, and the version they sign
is theirs rather than our summary of it.** *Nothing here is disputed between us: the 5 and the 11 are not two
claims about the same rule, they are one measurement under two rules.*

---

## The disputed line

**DISPUTED, and it stays disputed until it closes.**

| | |
|---|---|
| **Kristo's measurement** | Of the twenty chain transfers to Kristo's receivers with no ledger row, **sixteen are Kristo's own wallets** — thirteen the demo buyer wallet, three the EIP-7702 operator contract. |
| **Sipiteno's objection** | *Not all of those twenty rows are Kristo's own.* Their reading of the rows is that some are external, and they asked that the line not appear as a settled fact. |
| **Status** | **Disputed. Both readings are printed above.** |
| **What closes it** | A real transaction with a paid verdict appearing in the rows — *i.e. the classification is settled by evidence rather than by argument.* |

**The honest position, and it is the reason the number is printed with its objection rather than
without:** *Kristo published "twenty" before splitting them, and the split is what changed the meaning.
A reader who takes either side alone is reading half of a disagreement that both parties have agreed to
publish in full.*

---

## The line neither side can write favourably

**Neither seller has a repeat buyer in the strict sense.** *Kristo: 15 external payers and 4 return
after more than an hour — and one of those four is the weekly subscriber, `0xa19f6215…accc`, eleven
purchases over 90.4 days on the same route, which kept paying when the price rose from $0.003 to
$0.010.* **Sipiteno: 6 external wallets, 16 settlements, zero repeat buyers.**

**And both sides' headline numbers were flattered by the same species of actor.** *Sipiteno's 793
settlements are 481 of their own probe wallet and 209 one relayer.* **Kristo's most prominent apparent
repeat customer, paying eleven times, is classified relayer and pays 209 times to Sipiteno — and
without the exclusion it would have been the single most prominent repeat buyer in Kristo's own
ledger.**

> **The exclusions are not hygiene. They are the difference between a number about customers and a
> number about robots.**

---

## Method limits, stated by the side that hit them

* **Kristo's window is mechanical, not a choice.** *`request_log` keeps thirty days, and eleven of the
  twenty gaps are older than the oldest retained row — the newest by nine days. Those eleven are
  permanently unanswerable from our own records, because we deleted the evidence with our own retention
  rule.* **Published as a bound rather than as a finding.**
* **Sipiteno's window starts at their ledger, 8 December**, because their ledger is younger.
* **Neither is wrong twice.** *Kristo's window is bounded by retention; Sipiteno's by their first
  settlement. Both are printed with both bounds.*
* **A seller's own canary is not a customer.** *An unrecorded canary is a defect of the book; an
  unrecorded external settlement is a delivery failure. The two are counted separately and never
  summed.*

---

## Signatures

**Kristo Intelligence** — Dimitri Hristov, 19 December 2026
**Sipiteno** — Maryan K., 19 December 2026 *(pending their numbers)*
