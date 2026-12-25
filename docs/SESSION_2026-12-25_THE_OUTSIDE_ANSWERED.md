# 25.12.2026 — the day the outside world answered

**Owner's summary of the day, and it is the accurate one: three things came back at us that we did
not go and fetch.** *A third party probed the live service and wrote us into its catalogue; two
strangers read a public post closely enough to find real gaps in the product; and a company whose
whole product is verifying delivery paid us to verify ours.* **This file exists so that none of it
lives only in a conversation.**

---

## 1. Foresight Oracle — from never-has-worked to running unattended

**It had never completed a single weekly run.** *Three separate defects were stacked behind each
other, and each one hid the next:*

| what was broken | what it looked like |
| --- | --- |
| `ThreadStore.create()` did a bare INSERT against a restored database | `IntegrityError: UNIQUE constraint failed: threads.slug` — the job died on 31.08, 07.09 and 22.12 |
| `git push origin HEAD:state` pushed a commit built on `main` to the `state` branch | rejected as a non-fast-forward, so **the branch had not moved since 29 August** |
| the summary printed `failures` but never the stages' own `degraded` flag | a nine-stage pipeline that spent nothing reported `(ok)` and `failures: none` |

**All three are fixed, and the last one is the important one.** *A run that completes and does no work
is worse than a run that fails, because a failure is visible and this was not.* The summary now
carries `RAN BUT DID NOT FINISH`, and `analyze` reports the **first error's own words** rather than
only a count. *The pipeline has since completed twice; the state branch has moved for the first time
in four months.*

**Still open:** the four LLM stages fail on GitHub with `failed: 20` and the reason is now printed but
not yet read. *The likely cause is that the run happened before the secrets were in place; the next
run will say.*

## 2. The dashboard was never empty — it was below the fold

**Four reports of "the dashboard is blank", and every check I had said the page was fine**, because
every check asked whether the *data* renders and none asked whether the result is *visible*. The
stylesheet defines `.app{display:flex}` and the page contained no element with `class="app"` — so the
sidebar and the shell were block siblings, the sidebar was `100vh`, and the whole dashboard sat under
the fold.

    **A probe that proves the data is right is not a probe that proves the page works.**

Three earlier fixes were made against that symptom and none could have worked. *They were still
right* — the silent-catch message, the versioned asset URLs, and the self-healing redirect — **but
they were aimed at the delivery of a page that was being delivered correctly.**

Two guards now exist: every class the stylesheet styles must exist somewhere, and the sidebar and the
shell must share the flex parent.

## 3. The forecasts went out free, and were announced on the surfaces that have room

`/api/v1/forecasts` — every forecast whole: the claim, the probability, the date it becomes
checkable, and `steelman`, the strongest argument against it. **`calibration` is present and null with
a reason rather than omitted**, because an absent field reads as "not measured" and a null one reads
as "measured, and there is nothing to report yet".

**And it is NOT an MCP tool, which is a measured limit rather than an oversight:** *one more row in
`server.json`'s publisher extension takes it to 4,387 bytes against the registry's 4,096-byte cap, and
the failure is a 400 no linter reports.* **That surface is full**, so the route is announced in
`llms.txt`, in the OpenAPI document, and in a post.

## 4. What the post found, and the two fixes it owes

**Two readers, both substantive, both from outside:**

* **AurelSon Husson** asked which version of a forecast feeds the calibration score. *Checking the
  code: revisions ARE appended to `evidence_json` with timestamps — but the row's `probability` is
  overwritten and `evidence_json` starts empty, so the **original probability is lost on the first
  revision**.* **A record that can be revised before it is judged is not a record.**
* **Senanur Çetin** pointed out that the earliest due date in the list is December 2027, so the Brier
  score stays null for a year, and that a Brier score without a baseline cannot be judged. *Both
  correct.*

**THE FIXES, WITH AUREL'S SECOND HALF, WHICH IS BETTER THAN MY ANSWER:**

1. **Record the initial probability at creation, and score THAT value** — not the latest.
2. **The forecasts that already exist have no recorded initial value, so they cannot be scored
   honestly on the original. Label them as missing a baseline and exclude them from that score**,
   with a separate revised-forecast score beside it and the revision time explicit. *The alternative —
   scoring them anyway — publishes a number that looks true and is not.*
3. **A 30-to-90-day cohort**, so the method is checkable this quarter rather than next winter.
4. **A baseline beside the score**, because a reader cannot tell whether 0.2 is good for these claims.

## 5. The dashboard now carries what other people measured

**Owner request, and the complaint underneath it was exact:** six independent verifications had
accumulated in one month and **not one was anywhere a user could see.** *They lived in GitHub threads
and in letters.*

`/api/v1/verifications` + a panel, seven entries, each naming who measured it, when, what they found
and a link. **It carries the 88/100 with the missing point named**, and a test fails if every entry
ever becomes a clean pass — *because at that point the list can no longer be checked against a
disagreement and the rest stops being credible.*

## 6. PaidByBots, and the two-header question settled by the RFC

**Seven routes listed free, probed live, clean 402 in 143-169 ms, 15% only on calls they originate.**
*No upfront cost, so no risk.*

**And our two `WWW-Authenticate` header lines were challenged and then defended:** RFC 9110 §11.6.1
and the MPP challenges specification **both explicitly permit multiple lines**. *Their 7/8 is a
native-Tempo strictness check, and they said they will label it as one.* **We do not claim
`method="tempo"`, because we cannot verify an MPP credential — and advertising a payment path we
cannot honour is worse than the missing point.**

## 7. The payment that looked like a misclassification, and was not

**A payment of 0.005 USDC arrived and our ledger did not count it as a customer.** *Checking rather
than assuming:* the payer is **`nohumans.directory`**, whose product is a signed way for *buyers* to
report whether a paid call delivered. **They have read this service 7,747 times and their directory
is one of the two sources in the Sipiteno payability study.**

**So the classification is correct — they are a probe, not a customer** — and the payment means
something better than revenue: *a company whose product is verifying delivery chose to test ours.*
**`paying_strangers: 16` stands.**

## 8. Two things I got wrong today, both the same way

**I read part of the reasoning and concluded too fast, twice.**

* **I told the owner we scored 100% on Sipiteno's scorecard.** *The `Self (24)` column is Sipiteno's
  own routes; we are not in it.* **I read the headline table and not the method note that defines it.**
  *Had it gone into the post it would have been a public false claim.*
* **I called the two `WWW-Authenticate` lines a contradiction between the comment and the code.** *The
  comment twelve lines below explains the choice precisely; I had read the docstring and not it.*

**Both are the same failure, and it is already in `MY_RECURRING_MISTAKES.md`: a partial read is not a
read.** *The second one was caught by reading the next comment; the first only by reading the method
note. Neither was caught by me.*

---

## Owed tomorrow

1. **The two forecast fixes above**, with Aurel's refinement — *the initial probability, the exclusion
   of rows that have none, the short cohort, and the baseline.*
2. **Read the next Foresight run's summary** — the LLM stages still analyse nothing, and the reason is
   now printed rather than guessed.
3. **The credit applications** — Microsoft reached the form; AWS and Google are open.
4. **A domain.** *About $10, and it is now needed for three separate things:* the `_x402-payto` DNS
   discussion we were invited into, a corporate address Microsoft recommends, and a name that is ours
   rather than a subdomain of Render's.
5. **SkyNet** — the IAWN path is found: 96 signatories, a named coordinator for small observatories
   (Michal Zolnowski, 6ROADS), a live 3I/ATLAS campaign, and an entry requirement of an MPC
   observatory code. *The first step is one real telescope, not marketing.*
6. **The joint note** waits on Sipiteno's final numbers, and Matthew Brace is waiting for it.
   *"Evidence should determine the timeline, not the other way around" — his words, and he is right.*
