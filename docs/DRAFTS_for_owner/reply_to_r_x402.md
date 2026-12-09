# Draft — reply in r/x402, "My experience with x402" (u/cabusto, Supertab)

**Where:** the thread in r/x402. It had **zero comments** when it was read, so the first reply sets the frame.
**Status:** ready to paste. **Not posted:** this session has no Reddit credentials.

---

## Why this thread is worth one reply, and not more

**The post is a measurement, not a complaint.** A buyer paid $0.001, the settlement succeeded, the
page came back **403 from Akamai**, and the seller's claim — *"gets past common bot blocks"* — was
falsified by one paid call. **That is the exact failure class this project spends its time on: money
moved, nothing delivered, and no row anywhere that records the gap.** It is also the class the
industry's own seller-side dashboards cannot see, because a seller cannot refund what it cannot
observe.

**And it is the one thread where our number belongs**, because the question the post actually asks is
*"how can we as a community improve this experience"*, and the answer is a rate — not an opinion.

**The risk, stated: we are a seller in that market.** A reply that reads as a pitch would deserve the
downvotes it got. So it must (a) name the class, (b) give one number with its window and denominator,
(c) suggest the test the buyer already proposed, and (d) **disclose that we sell endpoints** in the
sentence that introduces the link. One link, once.

---

## The reply

```
Paid, then 403 — that is the failure this market has the least instrumentation for, and it is
worth naming precisely: the settlement succeeds *before* the delivery is known, so the buyer is
the one who discovers the gap, and no ledger anywhere has a row for it.

Three things that might be worth your next step:

1. The 403 came from Akamai on the content request, which happens after your $0.001 was taken.
   A seller cannot refund what it cannot see, and most cannot see it — so the only thing you can
   hold anyone to is the listing claim ("gets past common bot blocks"). One paid call falsified
   it. That is a real, publishable result, and it is more useful to the rest of us than the refund
   would have been.

2. Your cheapest instrument is your own wallet: four more $0.001 calls to four different
   retailers tells you whether this is Best Buy or data-centre IPs in general — which decides
   whether the watch belongs on your Mac or in the cloud. That is a $0.004 experiment with a
   binary answer.

3. You already did the thing most buyers do not: you kept the raw response. That file is the
   evidence, and the reason your post is usable at all.

Disclosure, because it matters in this thread: I sell x402 endpoints too, so take the following as
an instrument rather than a pitch. Our public refusal census reads, for the 7 days to 2026-12-09:
28 credentials presented, 14 settled, 14 refused at the rail — half of the attempts we see never
reach a delivery. It carries a digest so a reader can tell a fresh answer from a copied one:
https://kristo-intelligence-api.onrender.com/api/v1/refusal-census?days=7

It says nothing about ClawFetch, and it is one seller's ledger — the numbers that matter in your
thread are yours. But the shape generalises: the rail settles in one request and the delivery
fails in the next, and almost nobody is measuring the second one.
```

**Length:** about 1,700 characters — inside Reddit's limit, and long because the thread is a
narrative rather than a claim. **One link, one disclosure, no product names of ours.**

## What NOT to write

* **Not "use our endpoint instead."** The post is not a buying question; it is a community question.
* **Not a correction of their conclusion.** Their reading — data-centre IPs — is almost certainly
  right, and it is *their* measurement.
* **Not the `x402check` pitch.** It does not exist yet as a public thing; a link to a half-built door
  is the kind of claim this project has spent the week removing.