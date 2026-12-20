# Defect (a), attempted and reverted — and the exact five things an alias needs

**20.12.2026.** *I added the two aliases, pushed, and four tests failed. They were right, so the change is
reverted and the steps are written down instead of half-done.*

---

## WHAT HAPPENED

**Sipiteno's audit found `/api/v1/whale-flow` and `/api/v1/arbitrage-radar` returning 404 while the
documentation advertises Whale Flow and Arbitrage Radar.** *Verified: both 404; `/api/v1/whaleflow` and
`/api/arb/opportunities` answer 402.*

**I added two entries to `X402_PATH_ALIASES` and pushed. CI went red on four tests, and every one of them was
correct:**

```
test_dashboard_v2.py:1451
  funnel/paid-route drift: {'/api/v1/whale-flow', '/api/v1/arbitrage-radar'}
  -- the funnel does not know the new aliases

test_listing_says_when_to_use.py:120
  these listings never say when the call is worth making, which is an explicit
  curation requirement and a ranking input
  -- the aliases have no "when to use" line

test_x402_alias_routes.py:259
  /api/v1/arbitrage-radar still publishes only the company name 'Kristo Intelligence'
  -- the alias has no description

test_x402_alias_routes.py:315
  the alias set changed -- say why in this file and in X402_PATH_ALIASES
  -- the alias registry was not updated
```

**So the project has a guard that says: an alias is not a one-line change.** *It is a route with a
description, a "when to use" line, a funnel entry and a registry entry, and the guard refuses a bare path.*

**Reverted in `a1ffb8c` so the branch goes green**, because a red branch blocks the deploy and therefore every
other fix. **Sixty-two tests pass again.**

---

## THE FIVE THINGS AN ALIAS ACTUALLY NEEDS

**1. `main.py` — `X402_PATH_ALIASES`.** *The pair, with a comment saying why it exists.*
**The comment is part of the change, not decoration:** *the registry guard looks for the reason.*

**2. `tests/test_x402_alias_routes.py` — the `ALIASES` registry.** *A tuple of the target route and a one-word
label:*

```python
ALIASES = {
    "/api/v1/whale-alerts": ("/api/v1/whaleflow", "whale alerts"),
    ...
    "/api/v1/whale-flow": ("/api/v1/whaleflow", "whale flow"),
    "/api/v1/arbitrage-radar": ("/api/arb/opportunities", "arbitrage radar"),
}
```

**3. A DESCRIPTION for the alias that is not just the company name.** *The test names that failure
explicitly: "still publishes only the company name".* **The alias must say what it does, in the same voice as
the canonical route.**

**4. A "when to use" line.** *`test_listing_says_when_to_use.py` treats it as a curation requirement and a
ranking input, not a nicety.* **Every listing has one; the alias needs its own.**

**5. A funnel entry.** *`test_dashboard_v2.py` compares the paid set against the funnel and reports drift.*

**Done when:** *both hyphenated names answer 402 with the right price and the live `payTo`, all four guards
pass, and whatever published the hyphenated names publishes a resolving one.*

---

## AND THE SECOND DEFECT IS NOT A DEFECT — IT IS A PRODUCT

**Sipiteno's pricing finding:** *"$0.50 is about 100 times the median buyer-side pre-check ($0.005–$0.02).
Buyer agents do cheap checks first. **An aggregated tier at $0.02 — the first three figures without the minimum
detail — with $0.50 as the deep read would catch the loop traffic and sell it at a premium.**"*

**That is a product decision rather than a repair, and it is the second time today somebody has said the cheap
tier is where the traffic is.** *It belongs with the census-delta route in the queue, not in a bug fix.*

---

## THE LESSON, AND IT IS MINE

**I made the same mistake in a new place:** *I saw two 404s, made the smallest change that could fix them, and
pushed — without asking what else in the repository asserts about a route.* **The repository has five places
that know about an alias, and I looked at one.**

**That is item 5 in `docs/MY_RECURRING_MISTAKES.md` in a new costume:** *trusting my own reading of what a
change touches instead of asking the repository.* **The check that would have caught it is one command: run the
full suite BEFORE the commit, which is item 6, and I did not.**
