# The $0.005 cached verdict — five steps, each its own commit

**Written 18.12.2026, after three sessions deferred this item.** *The owner's instruction: "on five
steps, each a separate commit (three sessions have deferred it)."* **So the steps below are sized
so that none of them can be deferred as a block: each is independently correct and independently
shippable, and stopping after any of them leaves the tree better than before.**

## What already exists, measured today rather than assumed

* **the mechanism** — `?cached=1` on `/api/v1/verify-seller` answers from `services/audit_store.py`
  and **never scans**; with nothing cached it returns `read: "not_computed"`, which is a statement
  about us and not a zero about the address. *Shipped 13.12, tested by
  `tests/test_the_cheap_mode_never_scans.py` and `tests/test_the_audit_store_outlives_a_worker.py`.*
* **the price decision** — **$0.005**, made by the owner on 15.12 (§55), cost basis 1 request =
  $0.0001, so 50x margin.
* **what is MISSING** — the route charges **$0.05 in both modes**, because the paywall prices by
  PATH and the two modes share one path. *§55 concluded a distinct price needs a distinct route:
  "a different price on the same route is impossible without the paywall charging by mode".*

## The five steps

| # | step | what it makes true | depends on |
|---|---|---|---|
| 1 | the price constant | `KRISTO_VERIFY_SELLER_CACHED_PRICE = 0.005`, in `config.py`, from the environment, never a literal in a route | nothing |
| 2 | the route | `/api/v1/verify-seller/cached` is a real endpoint that charges the cheap price and serves what `?cached=1` serves | 1 |
| 3 | the 402 and the spec surfaces | the new route appears in `/.well-known/x402`, `openapi.json` and the declared-input map with its own price | 2 |
| 4 | the catalogue lists | the vitrine entry and its description, so a buyer reading a catalogue sees two prices for two products | 3 |
| 5 | the guard | a test that the two routes charge two different amounts and that neither can serve the other's product | 2,3,4 |

**Why this order and not another:** *step 1 alone is inert, which is exactly why it is safe to commit
on its own; step 2 makes the product real; 3 and 4 make it findable; 5 makes it stay true.*

## The rule every step obeys

**A half-built route with a price is worse than a missing one** — *this project's own finding, from
four surfaces it closed this week.* **So no step is committed unless the tree is consistently better
than it was: a route without its spec entry is a buyer finding a 404-shaped hole, and a price without
a route is a promise nobody can accept.**
