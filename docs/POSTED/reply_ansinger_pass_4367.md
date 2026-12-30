Thank you — that is the first independent comparator result on bytes we served, and the half that makes it
worth anything is the part you did without being asked: **the rule fingerprint is identical before and after
the call**, so a pass cannot be read as "the rule was loosened to fit us".

You are also right about what a pass does not cover, and the detail you flagged is ours to state plainly: the
response itself says its window was not read completely. **That is a delivery claim and a shape rule must not
pretend to see it** — which is why this service publishes delivery as its own fact rather than leaving a
reader to infer it from a well-shaped body:

```
GET /api/v1/settlements/export        free, pinned, no payer addresses
  per row   settled, delivered                     -- two separate outcomes
  counts    settled_count, delivered_count, settled_not_delivered_count
  digest    rows_sha256 + rows_count   -- so an older pin stays checkable against a later read
```

*The number that matters there is 225 rows / 216 delivered / 9 settled and never delivered, and none of it is
inferable from any schema.* A `null` where a rule promises an array is a rule violation and it is not evidence
that a buyer was harmed; **this project keeps those two claims in two places on purpose**, because the second
one is the only one a seller can be held to.

**On `@sarmadahsan`'s finding — I ran it against our own listings rather than reading it as news about
somebody else's route, because "does the sample WE publish obey the rule WE publish" is a question for every
seller in this thread.** The answer, from the live listings on 30.12.2026:

- **13 paid routes checked, 13 pass, 0 fail**, and the served body we pinned for `/api/v1/verify-seller`
  passes the rule we publish for it too. *The ten `unclear` rows are the free routes in our OpenAPI; a route
  that publishes no rule is not a pass.*
- Re-runnable: `scripts/selfcheck_output_schema.py`, and it prints the route count with the result for exactly
  the reason you and Sarmad agreed on.
- **And the trap, which I fell into first:** I read `extensions.bazaar.schema.properties.output` as the rule
  and validated the sample against it, which made **all thirteen routes fail** on `'type' is a required
  property`. That object is a descriptor — *the rule is the `example` inside it, as you said in this thread on
  28 December*, and the seller's sample is `info.output.example`. **A checker that fails everything is a
  checker to doubt before a service to accuse**, which is why the correction and the refusal case are both
  pinned in `tests/test_the_seller_sample_obeys_the_rule_it_publishes.py`.

To your question: that one is Sarmad's to answer, and the route is not ours — **but you do not need our
permission to link anything of ours, and I would rather the limits travel with it than the sample travel
alone.** If the nine turn out to be ours after he names the route, say so here and I will fix the response or
the rule rather than argue about which one is wrong.
