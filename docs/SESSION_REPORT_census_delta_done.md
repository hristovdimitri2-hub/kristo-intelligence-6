# Session report — census delta, third attempt: the layers and where the guards actually fire

**20.12.2026, session 24.** *The task was to finish the $25-a-month census-delta route in seven layers,
with a full suite and a commit after each.* **It is not finished, nothing is left red, and the attempt
found something about the plan itself that the next attempt needs.**

---

## 1. WHAT WAS DONE AND REVERTED, AND WHY IT WAS REVERTED

**Layers 1 and 2 were built and worked, and they were reverted together because they cannot stand
apart.**

Built and measured:

```
the route          appended before the demand-census route, reusing scripts/census_delta.py
the two imports    KRISTO_CENSUS_DELTA_PRICE and KRISTO_CENSUS_DELTA_BASELINE
X402_PRICE_MAP     "/api/v1/census-delta": KRISTO_CENSUS_DELTA_PRICE
X402_PAID_ENDPOINTS  the path, beside receiver-check
```

Result:

```
GET /api/v1/census-delta
unpaid HTTP 402
amount   25.0
payTo    0xB4FcF8ef52b5DC275924AeD2baE94FE6cb7fC844
asset    0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913
in price map : True      in paid set : True
```

**Reverted, because the full suite returned eleven failures** -- and the plan's own rule is never to
leave the branch red.

---

## 2. THE FINDING: A ROUTE OUTSIDE THE PRICE MAP IS NOT "UNANNOUNCED", IT IS FREE

**Layer 1 as specified was "the route and the price, WITHOUT the published lists -- the route exists but
is not announced, which is a green intermediate stage".** *It is not a green intermediate stage, and it
is not merely unannounced.*

**Measured at Layer 1, before the price map entry:**

```
GET /api/v1/census-delta
HTTP 200
keys: [both_months, cannot_say, compares, generated_at, method, movements, price_usdc, report]
MOVEMENTS RETURNED FREE: new 999 · stopped 623 · returned 871
```

> **A route that is not in the price map is not unannounced. It is FREE, and it returns the paid
> product.** *And Render deploys automatically, so committing Layer 1 alone would have published the
> $25 report to the internet for nothing.*

**So Layers 1 and 2 are one commit and cannot be separated.** *The plan's boundary between them is not a
boundary in the system: the route is safe only once it is priced.*

---

## 3. THE SECOND FINDING: LAYER 2 ALREADY DEMANDS MOST OF THE OTHER LAYERS

**With the price map and paid set in place, eleven tests failed, and every one of them is a surface
that must name the route:**

```
tests/test_bazaar_l2_declaration.py::test_every_paid_route_declares_output_keys_vet402_can_re
tests/test_bazaar_output_example.py::test_every_paid_route_declares_a_conformant_bazaar_outpu
tests/test_bazaar_output_example.py::test_output_examples_cover_exactly_the_paid_routes
tests/test_bazaar_output_example.py::test_published_info_satisfies_the_published_schema
tests/test_dashboard_v2.py::test_funnel_covers_every_paid_route
tests/test_demand_census.py::test_the_price_is_the_new_constant_and_is_not_hardcoded
tests/test_discovery_document_matches_the_live_402.py::test_the_document_covers_every_canonic
tests/test_listing_says_when_to_use.py::test_every_paid_listing_says_when_to_use_it
tests/test_the_catalogue_has_one_size.py::test_index_md_names_the_canonical_catalogue_exactly
tests/test_verify_seller.py::test_it_is_the_dearest_route_that_reads_the_chain_per_call
tests/test_x402_alias_routes.py::test_every_route_is_NAMED_after_its_job_not_only_after_the_company
```

**This is not a problem; it is the remaining work list, named precisely.** *But it means the plan's
layers 3 to 6 are not optional steps with green stages between them -- they are all required by the
moment the price map knows the route.*

**AND TWO OF THEM ARE NOT MECHANICAL.** *They assert a RELATIONSHIP rather than a list:*

* **`test_it_is_the_dearest_route_that_reads_the_chain_per_call`** -- *this route reads the chain and is
  priced at $25, so it joins `ABOVE_THE_AUDIT` beside `/api/v1/receiver-check`, and the set's own
  comment already gives the reason;*
* **`test_index_md_names_the_canonical_catalogue_exactly`** -- *`docs/INDEX.md` publishes the paid-route
  set and must be updated with it.*

---

## 4. WHAT THE NEXT ATTEMPT SHOULD DO

**Do not try to keep the branch green between these steps. It cannot be done, and the attempt costs a
full suite each time.** *The eleven failures above are all fixed by completing the remaining surfaces --
so the honest order is:*

```
1. main.py       the route + price map + paid set          (built today, reverted today)
2. main.py       the service name (row 406), the declared inputs (3156),
                 the Bazaar example (2648), the vitrine (4480)
3. discovery.py  the four surfaces
4. dashboard_store.py  FUNNEL_ROUTES
5. README.md     the price row and the free-sample row
6. docs/INDEX.md the paid-route set
7. tests/test_verify_seller.py  ABOVE_THE_AUDIT beside receiver-check
8. the six test files with a literal the path (locations in SESSION_REPORT_census_delta_2.md)
   and the two with another shape (price_sweep, the_ledger_names_the_product)
```

**Then ONE full suite.** *Running it between every step costs ten minutes and cannot be green until the
set is complete -- which is the plan's assumption that today disproved.*

---

## 5. AND WHAT REMAINS TRUE

```
config.py       f37bca9   PRICE 25.0 · BASELINE '2026-11-24'    (untouched today)
census_delta.py           works: new 999 (minimum) · stopped 623 · returned 871
check_census_snapshot     afdd50d repaired, and CI no longer calls it (5e68eb8)
the branch                GREEN
main.py                   reverted -- byte-identical to afac01d
```

**The route is not live. No paid canary has settled on it. Nothing was published free.**

---

## 6. THE MISTAKE THAT DID NOT HAPPEN, AND IS WORTH RECORDING

**Layer 1 as written would have shipped a free route.** *The plan called it a "green intermediate
stage", and the measurement said otherwise* --

```
HTTP 200 with movements returned
```

**The check was one request to a test client, and it was made because a route outside the price map
looked wrong rather than because a test failed.** *No test would have caught it: the suite does not
assert that every served route is priced, it asserts that every PRICED route is served.* **An unpriced
route is invisible to every guard in this repository.**

**That is the finding to carry: the guards check one direction, and the other direction is the one that
gives the product away.**

---

## 7. CORRECTION, ADDED 20.12.2026 AFTER THIS REPORT WAS WRITTEN

**Section 5 says `the branch GREEN`, and that was wrong when it was written.** *`main` failed the
**Document language (English)** CI job on `afac01d` and again on `3d03f86`, with one annotation:
`docs/PROMPT_FINISH_CENSUS_DELTA.md`, seven Cyrillic characters, all of them inside the literal path to
the owner's checkout.*

**The measurement was available and was not made.** *`git status` was clean and the suite was green, and
"clean tree plus green suite" was read as "green branch" -- **but the suite is one of five CI jobs, and
the one that was red is not in the suite at all.** It runs as a separate job against `git ls-files`, so
a locally clean tree says nothing about it.*

**Fixed in `a7cf83f`**, which also widened the audit's exemption from a list of filenames to the
directory its own comment had described since 09.12.2026 -- *and proved the widened guard still refuses,
with a Bulgarian probe file in `docs/` that made it exit 1 before being deleted by exact path.*

**The check this adds:** *"the branch is green" is a claim about CI, so it is read from CI -- the run
for the commit that was actually pushed -- and never inferred from a clean tree and a passing suite.*

