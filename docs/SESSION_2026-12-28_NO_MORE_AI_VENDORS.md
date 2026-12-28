# Session 28.12.2026 — no more AI vendors

**The owner's instruction, verbatim, translated from Bulgarian** — *this repository's
documents are English, so the words are his and the language is not:*

> *"I want all the work that GLM does to be done here from now on, or done by the program
> itself. I do not want us to depend on other programs, whether they are paid or not. And I
> cannot understand at all what GLM is still doing in our comments."*

He was right, and the sentence above is the whole finding: **four names for one job, and no
reader could tell which was true.**

## 1. What GLM was actually doing here — measured before anything changed

| Where | What ran | What the code called it | What the customer was told |
|---|---|---|---|
| `kristo-intelligence-6` | OpenRouter + `openai/gpt-4o-mini` | `GLM_API_BASE`, `GLM_MODEL` | **"AI analysis (GLM)", in Bulgarian** |

**One function in this repository touched a model**: `services/ai_engine.py`,
`generate_market_bulletin()`, called from exactly one place — the `/start` and `/help` reply
in `services/telegram_sales.py`. It existed to turn **three numbers** (ETH price, its 24-hour
change, the fear-and-greed reading) into two to four sentences. *And the module already
carried an offline branch that produced the same sentences with no key at all.*

So the service was paying, in the shape of a second provider, a second key, a second price
list and a second failure mode, **for wording a file could write itself** — while labelling
the result with a third provider's name.

## 2. What was deleted

- `services/ai_engine.py` — **deleted**, replaced by `services/market_bulletin.py`
  (`build_market_bulletin`). Pure, offline, no key, no socket; *and a test proves it by
  making `requests.post` raise before calling it.*
- `config.py` — `GLM_API_BASE`, `GLM_API_KEY`, `GLM_MODEL` deleted. *What they were and why
  they are gone is written in their place, because the next reader deserves the reason
  rather than a silence.*
- The customer-facing label — the Bulgarian for **"AI analysis (GLM)"** — now reads the
  Bulgarian for **"Market bulletin"**.
- The paid-plan bullet — the Bulgarian for **"AI help with analysis"** — now reads the
  Bulgarian for **"a bulletin assembled from the live numbers"**.
  *A plan page may not sell an AI that is not there.*
- Docs that named a live variable that no longer exists: `README.bg.md`, `DEPLOYMENT.md`
  (the row is struck through and marked removed), `docs/VERIFIER_RESEARCH.md`,
  `docs/PERFORMANCE_AND_ARCHITECTURE_AUDIT.md`.

What it does now, and what it deliberately does not: it reads live values and states them in
plain Bulgarian. **It does not predict, does not advise and does not read a chart.** A
sentence that says "ETH is down 4.83% and the index reads Fear" is a fact about two numbers.
A model asked the same question adds wording — and the risk of adding a claim nobody
measured, *inside a product whose whole pitch is measurement.*

## 3. The guard, and it has been seen to refuse

`tests/test_no_ai_provider_dependency.py` refuses product code that:

1. **reads or defines** a provider setting (`os.getenv("GLM_API_KEY")`, `GLM_MODEL = …`);
2. **names a provider endpoint** (`openrouter.ai`, `bigmodel.cn`, `api.openai.com`);
3. reintroduces `services/ai_engine.py` (**deleted is not the same as gone**);
4. and it checks the text a customer receives for the retired claims
   (`GLM`, `GPT`, `OpenRouter`, and the Bulgarian for "AI analysis").

**Its first version was too broad and that is recorded in the file**: it flagged the
explanatory comment in `config.py` that names the deleted variables. *Deleting the reason to
satisfy a grep is the tail wagging the dog*, so the rule was narrowed to reads, definitions
and endpoints — **and then proved by planting an `os.getenv("GLM_API_KEY")` line in
`services/` and watching the guard fail.** *A guard that has never been seen to refuse is not
a guard.*

## 4. Two real defects found on the way, neither of them the one being fixed

**(a) The price rule was written twice, and the second copy was wrong.** The first version of
`market_bulletin` formatted prices with `f"${v:,.2f}"` and printed **DEGEN as `$0.00`** on
its first run. *This repository had already fixed this exact defect once* — `telegram_sales`
carries the measurement (`CoinGecko 0.00079304` vs `our bulletin 0.0008`) and the comment
that explains it. **Writing the rule again, in an afternoon, reintroduced it one magnitude
further down.** `format_price` now lives in one place, both callers import it, and
`test_the_rule_is_written_once` says so.

**(b) The test that guarded that rule lifted it by `exec`-ing the source text.** It broke the
moment the closure moved — *a test that breaks on a refactor instead of on a defect gets
edited rather than read.* It now imports the shipped function and keeps its source checks for
**usage**, which is the thing worth asserting.

## 5. The `.env` claim the owner read was stale, and that was worth saying

He reported that `.env` was missing `GLM_PRICE_INPUT_PER_MTOK`,
`GLM_PRICE_OUTPUT_PER_MTOK` and `WEEKLY_BUDGET_USD`. **That was true until the 28.12 fix and
false afterwards** — all three were present when this session read the file. *A document that
contradicts the file it describes is the same defect as a label that names a model that is
not running*, and it is why the fix was applied to the whole set rather than to the one line
he quoted.

## 6. Left for the owner, and it is one click

**The Render environment may still carry `GLM_API_KEY` and `OPENROUTER_API_KEY`.** Nothing
reads them any more. *They were deliberately not deleted from here:* a Render environment
change triggers a redeploy of the live service, and **a redeploy costs uptime while an unread
variable costs nothing.** Delete them in the dashboard whenever convenient — or leave them;
the code cannot see them either way.

**There is no key to buy, no balance to top up, and no price to check.**
