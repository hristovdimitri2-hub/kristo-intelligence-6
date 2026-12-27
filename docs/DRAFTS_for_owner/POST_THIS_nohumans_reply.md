# POST THIS — reply to nohumans.directory in r/x402

**Where:** `r/x402` → the post titled **"Your agent paid an x402 API. Did it deliver? A free, signed way
to say so"** — by `u/SashSail`, 13 days old, 15 comments. It is the second result when you search the
subreddit for `Did it deliver`.

**How:** open the post, scroll to the reply box at the bottom, copy everything inside the block below,
paste it, post.

**Why this wording:** one answer, one admission, one offer, and one sentence of disclosure — *a seller
posting in a buyer-side thread owes the reader that much and no more.*

---

```
Good instrument, and the signature design is the part I would defend hardest: one vote per wallet per
API, the payment checked on Base before the report counts, and no payer addresses published. That is
the right set of trade-offs.

Two answers, one of them a measurement and one of them an admission.

1. Which chain next. I read one seller's ledger — mine — and the answer is Solana. PayAI's discovery
   crawler has read my endpoint 10,001 times, their facilitator is named in the Solana community's
   project lists, and the weekly settlement counts that get published are dominated by that rail. On
   Base I can tell you about 222 settlements in three months; the volume that would make a
   delivery-rate dataset interesting is not on the chain I can read. If you want a second chain, take
   the one where the paying agents already are.

2. ERC-1271. I checked, and the answer is yes — with a number. Of the fifteen wallets that have ever
   settled a call with me, thirteen are ordinary accounts and two are contracts. The larger of those
   two is my second-biggest payer by settlement count: ten settled calls across seven different
   routes in the first week of December. So a signature scheme that cannot verify a contract account
   would drop roughly a third of my settled volume, and it would drop it from the most systematic
   payer I have.

   That is one seller's ledger and not a market, but the shape is what matters: the agents that pay
   most often are the ones most likely to run on delegated permissions and spend limits, which is
   exactly the population ERC-1271 exists for. A scheme that silently excludes them will look like it
   has coverage it does not have.

One thing I can offer from the other side: a seller sees the delivery half of every call it is paid
for, and I keep that. Of the calls that settled on my rail, I can tell you how many came back 200 and
how many came back 4xx after payment — which is the number you are asking buyers to report, measured
rather than reported. It is one seller's ledger, not a market, and it says so in its own words. If it
is useful to you as a cross-check on the reports you collect, say so and I will publish it in the same
shape.

One more thing, and it is why I am answering today rather than a week ago: you paid us 0.005 USDC
about three hours ago. Our ledger classified you as a probe rather than a customer, which is correct
and is the point — we keep four classes for this, and one of them exists precisely because a
verification wallet cannot be told from a customer by the transfer itself. So the payment is
recorded, it is not counted as third-party revenue, and you are the second instrument to read us this
month and say so in public.

Which is the answer to your own opening line. You wrote that "a record we collect from payments says
less than one that shows how often a given API delivers". Agreed — and the version of that we can act
on is a report attached to a payment, because a delivery claim with no settlement behind it is one
more thing to trust. If your reports carry the transaction, we will read them the way we read the
chain.

(Disclosure, since this is a standards thread and I am a seller in it: I run a paid x402 endpoint, and
I also publish a refusal census for my own rail.)
```
