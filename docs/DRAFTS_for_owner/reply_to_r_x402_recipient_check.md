# Draft — reply in r/x402: "before an agent pays a wallet nobody has seen, what should it check?"

**Where:** r/x402, the thread posted ~17 hours before this was written (28.12.2026). **Seven comments
already.** The poster discloses in the post that they run a payment-receipt check at $0.02 — so this is
a seller asking a genuine question about their own product's premise, not a buyer asking for advice.
*That is what makes it worth answering honestly rather than agreeably.*

**Status:** ready to paste. **Not posted: this session has no Reddit credentials** — the owner's
account posts it.

---

## Why one reply, and why this shape

**The question is the one our own ledger can answer with numbers, and the honest answer contains a
push-back.** The premise is *"check the recipient before the first payment"*. That is worth doing, and
it is worth doing for exactly one narrow question. It cannot answer the question buyers actually lose
money on, because **the recipient is not the party that fails.** We have six settled calls in our own
ledger that never delivered a usable answer, one of them to a real customer. No amount of reading the
receiving wallet predicts any of those.

**So the reply does three things and stops:** it names the signal that is actually predictive
(distinct payers against settlements), gives our live numbers with the date, and states the ceiling of
a recipient check in the same breath as its value. *A reply that only agreed would be worthless in a
thread whose whole subject is whether a check is worth $0.02.*

**The register matters.** `reply_to_r_x402.md` in this directory records the lesson: a tripartite
numbered list and a formal *"Disclosure, because it matters in this thread"* read as machine-written,
and this subreddit removes self-promotion. **No numbered list, no disclosure formula, no em-dash
rhythm, one link, one sentence that says we sell endpoints.**

**Numbers are live, measured 2026-12-28T15:05Z** (`/api/v1/settlement-classes`): external **17 distinct
payers / 55 settlements / $0.501**; `/api/v1/refusal-census?days=30`: **35 attempts / 15 settled / 20
refused**. The "seven of the first sixteen came back" figure is the return rate at sixteen payers and
is stated as such rather than rounded up to seventeen.

---

## The reply

```
The wallet's age isn't the useful signal. Whether it's a buyer or a heartbeat is.

Distinct payers against settlements is the number I'd look at. One address paying forty times isn't
demand, it's a crawler, or the seller's own key, or someone verifying you. We classify every
settlement into our receiver from the payer's on-chain behaviour for that reason, and "customer" is
the smallest class by volume every single time.

For scale, one small seller, measured today: 17 distinct external payers, 55 settlements, $0.501
lifetime. Seven of the first sixteen addresses that ever paid us came back. That's the whole picture
and it isn't impressive. It's just measured.

Where I'd push back a bit on the premise: the recipient isn't the party that fails. We have six
settled calls in our own ledger that never delivered a usable answer, one of them to a real customer.
Looking at the receiving wallet wouldn't have predicted any of them, because the money moved fine.
The delivery didn't.

So $0.02 before the first payment: worth it for the narrow question, has anyone who isn't the seller
paid this address and did they come back. Not worth it if it's sold as a delivery guarantee, and not
worth it when the check costs more than the thing being bought.

We sell x402 endpoints too, including a seller check, so take this as a worked example from one
ledger rather than advice from outside. It's also why I'd trust a check that publishes what it can't
say over one that only publishes a score:
https://kristo-intelligence-api.onrender.com/api/v1/refusal-census?days=30
```

**Length:** about 1,600 characters. **One link, one disclosure, no product names of ours.**

## What NOT to write

* **Not "our endpoint does this".** The poster already sells the thing the thread is about. Naming
  ours would turn a measurement into a competitor's advertisement and lose the thread.
* **Not a correction of the poster.** The premise is sound; what is missing is its ceiling. *The
  distinction between "wrong" and "not the whole answer" is the whole reply.*
* **Not the joint note, and not the relationship.** We have a live commercial thread with the poster's
  company. **Saying so publicly would be announcing somebody else's business for them.**
* **Not "the median sale is 21 cents" or any figure we cannot re-derive today.** Everything quoted
  above is read live from two public endpoints, with the date in the sentence.

## The one thing to watch afterwards

**If the reply gets a hostile reading, the cause will be the last paragraph** — a seller citing its own
ledger in a thread about trust. The defence is that the numbers are checkable by the reader in one
request, and that the reply spends as much space on what a recipient check *cannot* do as on what it
can. *If it is removed as self-promotion, that is a fact about the subreddit and not about the reply,
and it should be recorded rather than reworded.*
