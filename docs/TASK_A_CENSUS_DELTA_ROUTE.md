# Task (a) — the census-delta route, fully specified so it can be finished in one pass

**The owner's priority, 20.12.2026:** *"A is the most important task. It is the only open route and the only
strength the project has reached. It must not be left unfinished."*

**He is right, and this file exists because of a failure today:** *I added two aliases with a one-line change,
pushed, and four tests failed because a route touches more than its own line.* **So the file list below is
taken from `receiver-check`, the route built on 19.12 that is the closest pattern, and it is the complete set
rather than a guess.**

---

## WHAT IS ALREADY DONE

```
the price            $25.00 a month, approved by the owner on 20.12
the data             snapshots/archive/demand_census_2026-11-24.json  (baseline, in the private repo)
                     snapshots/archive/demand_census_2026-12-20.json  (rebuilt there today, 559 KB)
the delta            computed: 999 new agents · 623 stopped · 871 returned
                     requests 1,249,918 → 1,202,010 while distinct agents 1,494 → 1,870
                     ever paid 17 → 20
the script           scripts/build_demand_census.py produces the snapshot
```

**Not done: the route, the constants, and everything below.**

---

## THE COMPLETE FILE LIST, TAKEN FROM `receiver-check`

**Six source files. Every one of them is on this list because a test asserts about it.**

```
1. config.py                          the two constants, read from here and nowhere else
2. main.py                            the route itself, its price resolution, and its tags
3. app/blueprints/discovery.py        the surface that serves /.well-known and the discovery docs
4. integrations/dashboard_store.py    the ledger, so a sale is recorded with its product
5. scripts/receiver_check.py          the pattern: a script that does the work, called by the route
6. README.md                          the shop window
```

**And the tests that will fail until each is satisfied — this is the list that cost me a red branch today:**

```
tests/test_catalog_cleanup.py                  the catalogue lists name the route
tests/test_demand_census.py                    the census route's own assertions
tests/test_mcp_sse_transport.py                the MCP manifest
tests/test_price_sweep.py                      the published price list
tests/test_the_ledger_names_the_product.py     the product column carries this route's name
tests/test_v6_launch.py                        the launch surface
tests/test_wellknown_resource_names.py         /.well-known/x402 names it
plus the visibility suite                      every machine spec carries it
```

**Run the FULL suite before the commit.** *Not the new tests — the whole suite, in a separate command, and read
the exit code before committing.*

---

## THE ORDER THAT WORKS

**1. `config.py` first, alone.** *Two constants and nothing else: the monthly price and whatever window the
route reports over.* **Commit it alone, because a constant that nothing reads cannot break anything — that is
the pattern the cached-price route used and it is why it landed in three commits instead of one.**

**2. The script's output shape, second.** *`scripts/receiver_check.py` already does the reading; the delta needs
the comparison.* **Decide what the report contains before wiring it:**
```
the two windows, each with its own bound
new · stopped · returned agents
requests, distinct agents, challenged, ever paid — for both months
the method, so a stranger can reproduce it from the two archived files
and what the report CANNOT say: it compares two snapshots, so anything between
them that neither captured is invisible
```

**3. `main.py` — the route, its price, and its tags.** *The tags matter: CDP searches by words and the route
needs the words a buyer would use — "demand", "census", "who is calling", "market report".*

**4. `app/blueprints/discovery.py`** — `/.well-known/x402` and the discovery documents.

**5. `integrations/dashboard_store.py`** — the product column, which the session added on 19.12. *A payment
from this route must carry its own name, or every total mixes it with the penny routes.*

**6. `README.md`** — the shop window, and the "when to use" line the listing guard demands.

**7. The tests**, and then the full suite.

---

## AND THE ONE THING THAT MUST NOT BE SKIPPED

**The route's description must mark every figure as a total or a minimum, and say which month.** *Sipiteno's
audit gave us the reason and it is the highest compliment this project has received:*

> *"The self-description is the best on the market: **the description marks every figure as total or minimum, so
> a partially-read window cannot simulate a full count**. That wording does exactly the work you demand of
> everyone else."*

**That is the house style and this route must carry it.** *It also inherits the rule three people taught us this
week: **every number carries its window, its denominator and its date.***

---

## THE PRICE, AND WHY IT IS $25

**Approved, with the reason recorded:** *the same as the one-off receiver check, so a buyer does not have to
work out which product is dearer; and recurring, because a delta has value only as a series — one snapshot is a
picture, two are the start of a row.*

**And the honest frame for selling it:** *"we are the only ones counting from inside, and we publish how"* —
which is the same sentence that has now produced two inbound customers in two days.

---

## DONE WHEN

*The route answers 402 with $25 and the live `payTo`, passes `x402conf resource`, every surface names it, a
report reproduces from the two archived files alone, the full suite is green, and the branch is green after the
push rather than before it.*
