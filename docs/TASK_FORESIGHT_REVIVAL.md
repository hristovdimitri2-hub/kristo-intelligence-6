# FORESIGHT — reviving `foresight-oracle` as a product (task, ready to hand over)

**The owner's instruction, 18.12.2026:** *"I had a project called Oracle, for exactly this kind of thing. It
watches scientific discoveries and turns them into a business idea. People pay for that information. Go and
look at it and see whether we can bring it in."*

**This is the assessment and the task.** *The repository is `hristovdimitri2-hub/foresight-oracle`, public,
98 files, Python, created 29.08.2026 and last pushed 30.08.2026 — one day of work, then stopped.*

---

## What it is

> *"Automated technology intelligence pipeline: ingests publications, grants and community discussions,
> filters and clusters them locally, applies dialectical analysis with an LLM, and produces weekly reports
> with living 1–3 year forecasts that are calibrated against reality (Brier)."*

```
ingest → score → cluster → analyze → dialectic → forecast → meta → drift → report
```

*Sources: arXiv, OpenAlex, PubMed, GitHub repos, CORDIS, NSF awards, Hacker News.* **Patents (EPO OPS) are
deferred until a free key exists.** *Local embeddings, greedy centroid clustering at cosine 0.72, cross-week
thread identity, and a `state` branch holding the SQLite database across ephemeral CI runs with a concurrency
guard.* **A weekly GitHub Action drives it.**

**Its `AGENT.md` calls itself the project constitution** — *fixed architecture, hard prohibitions (no Postgres,
no Neo4j, no microservices, no Docker, no Alembic), money discipline, and a stage tracker.*

---

## Why this is the best-fitting thing found this week

**Four of its properties are things this project spent a week learning by hand:**

1. **It forces thesis–antithesis–synthesis.** *That is `AGENT.md`'s own gate, applied to technology claims — the
   same structure this project uses on its own numbers.*
2. **It carries a Brier score and a reliability table.** *Its forecasts are checked against what happened.
   **This is the same discipline as "every number carries its source and its date", applied to the future.***
3. **It has a budget guard.** *It checks spend before every LLM call and degrades the week gracefully when
   `WEEKLY_BUDGET_USD` is exceeded* — **which is exactly the constraint the buyer-agent task needs.**
4. **It persists state on a git branch across ephemeral CI runs.** *The same problem this project solved with
   SQLite and WAL, solved differently and already documented.*

**And it produces a WEEKLY PRODUCT rather than an endpoint.**

---

## The pairing, and it is the point of the task

```
we FORECAST   ←  FORESIGHT: living 1-3 year forecasts, calibrated with Brier
we MEASURE    ←  the pulse: the present, with a source and a date on every number
```

**Together they are something nobody on this rail has:** *"here is what is measured, here is what we predict,
and here is how our previous predictions actually did."*

**And the commercial argument is the owner's own, and it is right:** *Turnleaf Analytics — a Bulgarian
co-founder, economic forecasting, London — raised 4.8 million euro on 17.12.2026. **People pay for calibrated
forecasts.*** **FORESIGHT does technology forecasting with the calibration already built in.**

---

## The honest constraints — read these before starting

**1. It is one day of work that then stopped.** *Nothing about it has run in production, and the weekly Action
has probably never completed a real week. **The first task is therefore not to improve it but to find out
whether it runs at all.***

**2. It needs an LLM key and a weekly budget.** *Small, but real — and it is money this project has not spent
before.*

**3. And its customers are HUMANS WITH BUDGETS — analysts, funds, research teams. Not agents.** *That is the
strategic question the owner raised and did not answer:*

> **Do we sell to agents, or to people with budgets?**
>
> *If agents — the market is $0.335 over 30 days and we are in it.*
> *If people — the pulse and this pipeline are the product, and the agent endpoints are the shop window.*

**This task does not answer that question, but doing it makes the question answerable, because it produces the
first artefact a human with a budget would actually read.**

---

## The steps

**1. Does it run?** *Clone it, `uv sync`, `uv run pytest` (the suite is offline by design), and then one
`ingest` and one `weekly --dry-run` with no LLM calls.* **Report what breaks. A month-old pipeline that has
never run will have bit-rotted dependencies, and that is the finding.**

**2. One dry week.** *`--dry-run` produces the report without spending on analysis.* **Done when a real weekly
report exists as a file, with its clusters and threads and no forecasts.**

**3. One real week, inside a stated budget.** *A cap small enough that losing it does not matter, and the guard
proven to refuse — because a guard that has never been seen to refuse is not a guard.*

**4. Publish the calibration, not only the forecast.** *The Brier score and the reliability table are the
product's credibility, exactly as the pulse's source-and-date discipline is its own.*

**5. Pair it with the pulse** — *two sections of one document: what is measured, and what is predicted, with
the prediction's own track record beside it.*

---

## Done when

*A weekly report exists that a person outside this project could read, every forecast in it carries a
probability and a steelman, the previous weeks' forecasts are scored against what happened, and the total
spend is inside a cap that has been demonstrated to stop it.*

---

## And the one thing not to do

**Do not merge it into this service.** *It is a different product with a different customer, and folding a
forecasting pipeline into a per-call data API would make both harder to explain.* **It should live beside the
pulse, not inside the paywall — the pulse is free because it is the shop window, and this belongs in the same
window until somebody pays for it on its own.**
