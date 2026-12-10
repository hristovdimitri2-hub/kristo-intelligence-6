# Draft — the comment for `x402-foundation/x402#4127`, ready to paste

**Where:** https://github.com/x402-foundation/x402/issues/4127 — the thread whose two open items are
*(1) how to tell a copied 402 record from a fresh one* and *(2) the unit of a settlement count*.
**Status:** ready. **Not posted:** this session holds no GitHub credential. One paste from a signed-in
account posts it.

**Why now, in one line:** `luisbanasco-hub` posted a fixture and a reducer run over 8,516 resources in
`#4563` on 10.12, and `sarmadahsan` has adopted `reference_digest` by name in `#4367` — **the questions
are being answered, so an answer that is not posted is worth less every day.**

---

## The comment

```
Two answers, both from a live implementation rather than a proposal — and both are checkable in one
call, which is the only reason I am posting them here.

1. Staleness of a copied record. A timestamp says when the reader looked, not what the record said.
   The fix I would propose is a digest of the exact document that was read, published beside the
   reading: `reference_digest`, sha256 over the canonical rows, plus the window they were read over.
   A record with a digest can be compared; a record with a timestamp can only be believed.

2. The unit of a settlement count. A count is not a number until it says what it counts and whether
   the parts add up. Ours publishes `sum_check`: every class must sum to the attempt total, and when
   it does not, the answer says so instead of publishing a total that does not reconcile.

Both are live and free, and neither needs an account:

  GET https://kristo-intelligence-api.onrender.com/api/v1/refusal-census?days=7

It returns the window actually read (with `recorded_since`, because the ledger does not reach further
back than it does), `by_outcome`, `totals`, `reference_digest`, `sum_check`, and — the field I would
argue belongs in any profile that expects to be trusted — `cannot_say`: four sentences naming what the
record cannot answer, including that it cannot say why a client was refused beyond the detail the rail
recorded, and that it cannot say whether a refusal was a lost sale.

Disclosure, since this is a standards thread and I am a seller in it: this is one seller's ledger, not
a market measurement, and the endpoint says so in its own words. It is offered as a worked example of
the two rules above, because a rule with a running implementation behind it is a rule somebody can
test before adopting.
```

**Length:** about 1,700 characters — GitHub's comment box has no practical cap, and this is deliberately
long because it answers two open items rather than commenting on one.

## What NOT to write

* **Not "we already do this."** The thread is deciding a standard; the useful contribution is the shape
  plus a running example, not a claim of priority.
* **Not a link to a paid route.** The census route is free, and it has to be: a rule you must pay to
  check is not checkable.
* **Not a second comment in `#4367`.** `sarmadahsan` has already adopted the digest idea there and the
  thread is his; agreeing twice adds nothing, and a seller arriving in a buyer-side thread to agree is
  noise.