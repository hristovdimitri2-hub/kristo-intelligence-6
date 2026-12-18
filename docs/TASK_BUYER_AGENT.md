# BUYER-AGENT — first version (task, ready to hand over)

**The owner's idea, 18.12.2026:** *"Can we put an agent on our own app to manage it, or something like
that?"* **This is the part of that idea that has work to do** — *and it is not management, because the service
already runs itself.*

---

## The problem it solves

**Every number we publish about this market is somebody else's claim.** *The pulse collects them, names its
sources, and says which population each one is over — but not one figure in it comes from us having bought
anything.* **And a market observed only from the seller's side cannot see what a buyer experiences**, which is
the same lesson the buyer audit taught in one morning: *five defects, none of which a week of measuring from
the inside had found.*

**Three things a buyer of ours would do at once:**

1. **Test the market from the buy side daily, instead of once.** *Delivery, latency, whether the response
   matched the description.*
2. **Leave a trail.** *The CDP Bazaar indexes what the paying client echoes at settlement, so a buyer is also
   a distributor — and being paid once is how a path enters it.*
3. **Build the one dataset nobody has.** *Per-seller delivery from a real buyer, with a transaction behind
   every row.* **That is the payer-reputation problem from the other end, and it is for sale.**

---

## The smallest first version

**One endpoint a day. Recorded with a transaction behind it.**

```
per purchase, record:
  seller host and route
  the price we were quoted and the price we paid
  time from first request to delivered body
  delivered / refused / errored, and what the status was
  whether the response matched what the listing promised
  the tx hash — so the row is verifiable on chain

daily, publish:
  endpoints called · delivered · median latency · total spend
  and a per-seller table: who delivered, who took the money and returned nothing
```

**Aim it at one seller a day, and rotate.** *The first week is discovery, not volume.*

---

## Constraints — these are the task, not the fine print

**A hard budget cap, enforced in code, that cannot be exceeded by any path.** *If the cap is reached, the
agent stops and says so; it does not borrow.*

**Never call our own endpoints.** *A seller buying from itself poisons exactly the dataset this produces, and
we already publish a classification that would have to flag it — so the agent's own wallet must be on the list
of addresses the classifier knows are ours.*

**A stated maximum per call.** *Anything above it is skipped and recorded as skipped, not paid.*

**The wallet holds no more than the cap.** *A key with a budget-sized balance is a key whose loss is bounded.*

**Every purchase carries its tx hash.** *A row without one is an assertion by us.*

**And it must be visible to ourselves.** *Our own payer records must classify this wallet as ours, from the
first purchase. If we cannot see our own agent in our own ledger, the ledger is the thing we have been saying
it is.*

---

## Cost

**About a dollar a week.** *At $0.005 that is 200 calls; at $0.25 it is four.* **This would be the first money
this project spends that is not RPC or compute**, which is why the cap is part of the task rather than a
setting.

---

## Done when

**The agent runs daily within its cap, and the pulse carries its result as its own section** — *not mixed with
the collected claims, because it is a different kind of number: **the only one in the document that we
produced by paying.***

**And the first finding is published whatever it says** — *including "every endpoint we called delivered",
which would itself be a finding about a market where 746 of 14,427 paid calls once returned 4xx.*

---

## Why this and not an agent that manages the app

**The app manages itself.** *The pulse runs daily, the scanner runs, the deltas compute.* **An agent set to
"manage" it would have nothing to do.**

**What has no owner is the outside:** *the listings that go stale, the claims nobody edits, and the buyer's
side of a market we only ever see from behind our own paywall.*

**And most of the listing maintenance is a script, not an agent.** *Fetch, compare, fix, record needs no model.
Judgement is needed only where a form is unknown or a reply has to be written — so the agent budget should be
spent there, not on cron.*

---

## The rule it serves, from this week

> **A book read only by its own tools cannot see its own silence. And a market observed only from the seller's
> side cannot see what a buyer experiences.**
