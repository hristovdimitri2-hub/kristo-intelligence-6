# Session report — the census-delta route, attempted and returned to green

**20.12.2026, session 22.** *The task was one thing: the $25-a-month census delta. **It is not finished,
and the branch is green because the unfinished part was reverted rather than left.*** This report says
exactly what was built, what was measured, and what the next session must do — **so that the next
attempt starts from a working tree and a running script rather than from a description.**

---

## 1. WHAT IS DONE AND CANNOT BE LOST

| what | state |
|---|---|
| **`config.py` — the two constants** | **committed alone as `f37bca9`** |
| **`scripts/census_delta.py` — the comparison** | **written, runs, reproduces the numbers** |
| **`scripts/check_census_snapshot.py` — repaired** | **committed as `afdd50d`** |
| the price | $25.00/month, owner-approved 20.12 |
| the data | two archived readings in `kristo-intelligence-data` |

### The two constants, and why they were a separate commit

```
KRISTO_CENSUS_DELTA_PRICE     $25.00 a month
KRISTO_CENSUS_DELTA_BASELINE  "2026-11-24" -- a DATED constant, not "the previous snapshot"
```

*A constant nothing reads cannot break anything, so this commit is green whatever happens next.*
**And the baseline is a date on purpose:** *the report says which two readings it compares, so a
subscriber can re-check LAST MONTH'S report against the same two files.* **A baseline that silently
followed the newest snapshot would make an old report unreproducible the moment a new month arrived.**

### The script, measured

```
$ python scripts/census_delta.py

compares  2026-11-24T20:42:29+00:00  ->  2026-12-20T08:02:53+00:00
files     demand_census_2026-11-24.json  ->  demand_census_2026-12-20.json

MOVEMENTS   (new is a MINIMUM; the other two are exact)
   new_agents            999   minimum
   stopped_agents        623   exact
   returned_agents       871   exact
   net_change            376   derived

BOTH MONTHS                             baseline      current
   requests                                1249918      1202010   (-3.8%)
   distinct_user_agents                       1494         1870   (+25.2%)
   agents_challenged_on_paid_routes            457          613
   agents_ever_paid                             17           20
   payments_count                              180          237
   payments_total_usdc                       1.983        3.648
```

**It reproduces from the two archived files alone** — *no network, no ledger, no environment variable.*
**That is the reproducibility the task's "done when" asks for, and it is already true of the script even
though the route is not wired.**

**And the arithmetic checks out against the task's own figures:** *1494 − 623 = 871 returned, and
1870 − 871 = 999 new.* **Two independent ways to the same three numbers.**

---

## 2. WHAT WAS BUILT AND REVERTED, AND WHY

**The route was registered in eight places in `main.py`, three surfaces in `discovery.py`, the funnel,
and the README. It answered correctly:**

```
$ GET /api/v1/census-delta
unpaid HTTP 402
amount   25.0
payTo    0xB4FcF8ef52b5DC275924AeD2baE94FE6cb7fC844     <- the live receiver
asset    0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913    <- USDC on Base

in price map : True    in paid set : True    in vitrine : True
service name : Kristo census delta -- demand, month over month
```

**It was reverted because twelve tests were red, and the task's own rule is explicit:** *"do not leave the
branch red — if you cannot finish, return the change and write down what remains."* **A red branch blocks
the deploy and therefore every other fix.**

**The twelve, and each is a list the route has to be added to:**

```
test_price_sweep.py:test_every_paid_route_appears_with_its_exact_price
test_price_sweep.py:test_no_served_text_revives_a_banned_phantom_string
test_wellknown_resource_names.py:test_resources_are_named_objects
test_wellknown_resource_names.py:test_resources_keep_same_urls_and_order
test_visibility_seo.py:test_readme_prices_match_the_live_price_map
test_visibility_seo.py:test_readme_advertises_the_free_sample_of_every_paid_route
test_visibility_seo.py:test_every_machine_spec_answers_and_lists_every_paid_route
test_visibility_seo.py:test_machine_specs_quote_the_real_prices
test_visibility_seo.py:test_every_free_sample_quotes_the_price_its_route_charges
+ three in test_demand_census / test_mcp_sse_transport / test_the_ledger_names_the_product
```

---

## 3. WHAT THE NEXT SESSION MUST DO, IN ORDER

**The route is not a one-line change and the task file already said so. The order is:**

```
1. config.py            DONE -- f37bca9, nothing to repeat
2. the report shape     DONE -- scripts/census_delta.py, verified above
3. main.py              eight anchors, all identified (see section 4)
4. discovery.py         four anchors: the resource list, the openapi paths, the MCP manifest
5. dashboard_store.py   one anchor: FUNNEL_ROUTES, beside "/api/v1/receiver-check"
6. README.md            the price row and the free-sample row
7. the test lists       TWELVE failing assertions, and this is where it stopped
```

### The mistake that stopped it, written down precisely

**I tried to add the route to the test lists with a text insertion after every line naming
`/api/v1/receiver-check`, and four files stopped parsing.** *The insertion landed inside multi-line
expressions — a set literal spread over lines, a dict entry whose value continues below — where a
newcomer is not valid.*

**The second attempt verified each file with `ast.parse` BEFORE writing, and it was correct but too
narrow:** *only three files took the insertion, because five name the route on lines that do not end
with a comma.*

**So the remaining work is nine test files, each needing the new path added to a literal list in the
shape that file actually uses.** *It is mechanical and it is not hard; it needs reading each list rather
than matching a pattern.*

---

## 4. THE ANCHORS, SO THEY DO NOT HAVE TO BE FOUND AGAIN

**In `main.py`, eight places name `/api/v1/receiver-check`** — *and each one needs the delta beside it:*

```
line   61   the import of the two constants
line  184   X402_PRICE_MAP
line  406   X402_RESOURCE_SERVICE_NAMES          (CDP matches by WORDS, not by path)
line  578   X402_PAID_ENDPOINTS
line 2648   _BAZAAR_OUTPUT_EXAMPLES
line 3156   X402_INPUT_QUERY_PARAMS              (this route takes NO input, and should say so)
line 4480   REAL_X402_ROUTES                     (the vitrine)
line 9432   the route itself
```

**In `app/blueprints/discovery.py`, four places** — the `x402` resource list, the openapi `paths`
entry, the MCP manifest's `http_endpoints_extra`, and the A2A sample builders.

**In `integrations/dashboard_store.py`, one** — `FUNNEL_ROUTES`.

**In `README.md`, two** — the price row and the free-sample row. *This route has NO free sample, and
`test_readme_advertises_the_free_sample_of_every_paid_route` may need it to be named as an exception
rather than given one.*

---

## 5. WHAT THE ROUTE MUST SAY, AND IT IS THE PRODUCT

**Every figure is marked TOTAL or MINIMUM and names its month, its window and its denominator.** *The
route description carries this because Sipiteno's audit named it the best self-description on the market,
with the reason:*

> *"A partially-read window cannot simulate a full count."*

**And the report carries five explicit limits**, already written into `scripts/census_delta.py` and
reproduced here because they are the product rather than a disclaimer:

1. Anything between the two readings captured by neither is invisible.
2. `distinct_user_agents` counts strings, not people.
3. A stopped agent may be a rename rather than a departure.
4. **Payment figures are ledger rows and MIX OUR OWN TEST TRAFFIC WITH CUSTOMERS** — *nothing here is
   revenue until the payer is known not to be ours.*
5. The two windows may differ in length and are not normalised.

---

## 6. THE STATE OF THE TREE AT THE END OF THIS SESSION

```
green     the full named-test set: 69 passed
green     config.py committed as f37bca9, reading nothing but itself
present   scripts/census_delta.py -- untracked, works, reproduces the numbers
present   the two archived readings, in the private repository
reverted  main.py · discovery.py · dashboard_store.py · README.md · the test edits
open      the route is NOT live; no paid canary has settled on it
```

**Nothing is half-wired.** *The tree is exactly as it was before the attempt, plus two committed
constants, one committed repair, and a script that already does the work.*

---

## 7. AND ONE REPAIR THAT WAS NOT PART OF THE TASK

**`scripts/check_census_snapshot.py` was red before anything else was touched, and it would have blocked
the whole task.** *`snapshots/archive/` still exists in the public repository holding only its README,
and the selection rule took the first candidate that WAS A DIRECTORY — so it reported "archived months:
(none)" while the December snapshot sat in the private checkout.*

**An empty placeholder is not an absence of data and it is not a presence of data either.** *The rule is
now: prefer a candidate that HOLDS a snapshot.* **Committed as `afdd50d`, and the alarm guard still
passes — six tests — because this script still reads no environment variable.**
