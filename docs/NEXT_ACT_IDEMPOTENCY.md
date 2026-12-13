# The first act: an idempotency key, so the measurement can be bought and re-fetched

**Confirmed direction (13.12.2026, owner):** *publish the measurement as a product; put the verdict inside a
client rather than a directory; keep publishing the refusal census.* **The first act is the idempotency key,
because it is what turns the measurement into something that can be bought.** This file is the map for that
act, written from the code rather than from memory, so the build starts at the insertion point instead of
searching for it.

## What the buyer's side looks like, from a working example

A seller in `r/x402` ships a one-off product over x402 and describes it in four lines. *It is the shape a
one-off sale needs and this project has never built:*

* **the route is `GET /download`**;
* **the file is withheld until settlement succeeds**, and *an unsettled payment is not treated as a licence
  for a second download*;
* **on repeat attempts it uses a generated UUIDv4 `X-Purchase-Id` and the original signed payment**;
* **OpenAPI describes the required headers.**

## What we already have

**The deliverable exists** — this was the open question and it is answered:

```
snapshots/demand_census.json                     539,618 bytes   the current edition
snapshots/archive/demand_census_2026-11-24.json  453,925 bytes   the previous one
docs/X402_DEMAND_CENSUS.md                         9,374 bytes   the readable version
scripts/build_demand_census.py                    29,169 bytes   the generator
scripts/check_census_snapshot.py                                the monthly freshness alarm
```

**And settlement-gating already exists:** the paywall answers 402 before any handler runs, so a request
without payment never reaches the code. *What is missing is a route whose body is the document, and a key
that survives a retry.*

## The insertion point, located

**`_try_consume_standard_payment(path, price, ip)` — `main.py:5748`** — is where a paid call is granted. It
reads the `PAYMENT-SIGNATURE` header, verifies and settles through the facilitator, records the sale and
grants one call. **The idempotency check belongs at its top: before the header is read and before anything
settles.**

**And `_admit_undelivered_payment` — `main.py:4925` — already exists**, which means the project already has a
notion of *a payment that settled and whose delivery did not happen.* **The idempotency store should join that
idea rather than introduce a second one** — *two mechanisms for "this payment is known" is how a service
charges twice.*

## The design, and the two failure modes that decide it

**A request carrying a known `X-Purchase-Id` must be granted without settling again.** The record is
`(purchase_id → granted at, path, price, settlement reference)`, **and it has to persist**, because the
service runs several workers: a process-local dict would grant the first retry to whichever worker happened
to hold it and charge the second. *The ledger already holds settlements — that is where this belongs.*

**The two failure modes are the whole risk, and they point in opposite directions:**

1. **A double charge** — the buyer retries, the key is not recognised, the payment settles a second time.
   *This is the one the buyer will tell the world about.*
2. **A free delivery** — the key is recognised but was never actually paid, or is recognised for a different
   path, and the file is served anyway. *This is the one nobody tells the world about.*

**So the test comes first and it must fail without the change**, in both directions:

* **the same key twice, one payment → one settlement, two deliveries** (the retry is free and the file still
  arrives);
* **a key that was never paid → 402**, not the file;
* **the same key against a different route → not honoured** (a key is a purchase, not a skeleton key);
* **a different key with the same signed payment → the old behaviour**, because that is a second purchase.

## What NOT to do

* **Do not document the headers in OpenAPI before they are honoured.** *That is the "does not match the
  listing" defect this project spent the week closing on four other surfaces.*
* **Do not build a second store for "this payment is known".** `_admit_undelivered_payment` and the sales
  ledger are the existing ideas; a third is a third thing to keep in step.
* **Do not put the key in a process-local dict.** Several workers, one buyer, one retry: that is the double
  charge, written as a design.

## Order of work

1. **The failing test first** — both directions, against the route, not the helper.
2. **The store**, joined to the settlement record.
3. **The check at the top of `_try_consume_standard_payment`.**
4. **The download route** whose body is `snapshots/demand_census.json`, gated by the paywall.
5. **The headers in OpenAPI** — last, and only once they are true.
