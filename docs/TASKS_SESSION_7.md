# Tasks for the next session — 19.12.2026

**Read `docs/PROMPT_FOR_NEXT_SESSION.md` first.** **Then read the mailbox before anything else** — *the owner
says mail has piled up, and this project's own record says the mailbox knew about a red branch before the
session did.*

**Explicitly NOT in this list, by the owner's instruction of 19.12:** *the buyer-agent
(`docs/TASK_BUYER_AGENT.md`) and the Foresight revival (`docs/TASK_FORESIGHT_REVIVAL.md`).* **Both are written
and both wait.**

---

## 0. x402station SAID YES, WITH THREE CONDITIONS — add their aggregates properly

**Екин of x402station replied on 18.12 and gave permission to use their aggregates**, which the pulse already
reads. **His conditions are the task, and they are the same thing three people told us this week: name what
you are counting over.**

> *"The file recalculates roughly once an hour, so the numbers move. Quote `generated_at`, because that is
> what ties a figure to a moment."*

> *"`usage_from_two_or_fewer_payers` counts endpoints whose declared thirty-day payers have two or fewer
> unique payers; `cdp_synced_endpoints` counts active endpoints whose CDP Bazaar data synced in the last
> forty-eight hours; `endpoints_with_claimed_usage_30d` is the subset with any declared claims. **Naming the
> denominator preserves what the sentence says.**"*

> *"`wash_suspect` applies only from 1,000 or more declared payers over thirty days, so small volumes are
> never flagged."*

**What to do:** *in the pulse, every x402station figure carries `generated_at`, names its own denominator in the
same sentence, and states the `wash_suspect` threshold where it is used.* **A reader who takes "5,021,768
calls" without the denominator is reading a number that means something else than they think.**

**And one correction to yesterday's conclusion, from him:** *the duplicated MCP fragments still exist in at
least one catalogue he reads* — *"which means at least one catalogue we read had still held them at our last
sync."* **So the check is not "does the duplicate exist anywhere" but "which catalogues still carry it", and
the earlier all-clear was over a reading that no longer holds.**

---

## 1. THE SECOND PAYMENT — this is the task

**Sipiteno inverted our conclusion on 18.12, and their version is better:**

> *"That the top 1% of buyers are about 90% of the volume does not invalidate the discovery thesis, it
> reinforces it. **It means the game is not finding more buyers, but converting first payments into fifth
> payments.** We wrote 'discovery is the bottleneck' because that is OUR bottleneck at our stage: 7 payers, no
> repeat buyers yet. You are describing the game at your stage. **Different stage, different bottleneck. Your
> data indicates: stop optimising for new wallets, start designing repeat purchases.**"*

**And our own ledger agrees and we had not written it:** *ten external payers in thirty days, and **not one
returns**.*

**So everything else in this document is the top of the funnel, and this is the part that decides whether the
funnel matters.**

**What to do:** *design the second payment. The question to answer first: **an agent that called once has no
reason to call again unless something it already receives tells it to.***

**Candidates, cheapest first:**

* **A subscription-shaped route whose response carries what changed since the caller's last call.** *The
  caller presents nothing; the change is the product.*
* **A free digest per caller class** — *published where they already look.*
* **A paid call that returns a token the caller presents to make the next call cheaper.** *A loyalty mechanism
  an agent can actually hold, unlike a cookie.*

**Done when:** *a route exists whose designed purpose is the second call, and a test asserts the mechanism
rather than the response shape.*

**And the measurement that will tell us whether it worked:** *the share of payers with a second settlement
within seven days, per cohort.* **It is zero today, so any movement is visible.**

---

## 2. THE RED BRANCH — and the checksum error has now happened three times

**Two facts from the last session, and the second is the one that matters.**

**7 of the last 25 commits had a failed CI, and two of them were ours.** *Both were caught by checks and fixed
in the FOLLOWING commit — so the branch was red in between.* **The reason it was not known: CI was checked only
on the commit just pushed, and that was taken as the state of the branch.** *`scripts/ci_per_commit.py` is the
fix; **the habit is the defect.***

**And the EIP-55 checksum of the receiver was wrong again — one character, `…AeD2BaE94…` for `…AeD2baE94…` — on
eight places at once.** *This is the third time this week: the Cyrillic twice, the address twice, and each time
the same reflex: **reproducing what is on screen instead of reading from the source that holds it.***

**What to do, and it is not another correction:** *make it impossible to type. Every surface that publishes the
receiver should read it from `config.py` or from the running service, and a test should assert that no tracked
file contains a hand-written copy.* *If such a test exists, it is not catching the generated case — and that is
the thing to fix.*

**Done when:** *the address exists in one place; every document that needs it generates it; and a hand-typed
copy fails a test rather than a checksum.*

---

## 3. THE OPEN ITEMS THE LAST SESSION LEFT

* **Eleven of the twenty missed words in CDP search have no named mechanism.** *The answer is in `request_log`
  by path and time — and this is a bounded question with a checkable answer.*
* **The Bazaar walk is incomplete: 53,002 of 53,104 rows.** *Published as partial rather than fixed, which is
  the right call — but it should either complete or say which rows it skips and why.*
* **The Glama description still says three tools where there are eight.** *The listing itself is correct (eight
  tools, grade A, the right endpoint); **the description text is the part that is stale.*** *This needs
  `support@glama.ai` or their Discord, which needs the owner's account.*
* **The Glama question (draft BM) is not posted.** *The `#general` channel requires a link to the Glama listing,
  which we have — so the question can be posted there, and the owner's account is the only thing missing.*
* **The nsgoods snapshot is five days old.** *The pulse should say so rather than presenting a stale figure as
  current — and if the source is dead, that is a finding about a source we quote.*

---

## 4. THE MAIL — read it before the tasks

**The owner's instruction:** *tell the session to read the mailbox.* **And the reason is in this project's own
record:** *a red branch was reported by mail and the session did not know, because it had checked only the
commit it pushed.*

**And a finding from the last session that belongs here:** *a scheduled probe failed seven times in a row on
purpose, to see whether GitHub mails on a scheduled workflow's failure. It does.* **Seven red runs look exactly
like a broken workflow, and the first search for them returned nothing because the subject is MIME-encoded.**
*When a search returns nothing, check the search before believing the absence.*

---

## The rules this round produced

**On searching:**
> *When a search returns nothing, check the search before believing the absence.*

**On a deliberate red light:**
> *A red light left on on purpose is indistinguishable from a broken one — seven failed runs told nobody
> anything until the question they answered.*

**On a typed number:**
> *A number that exists only in a hand-written table is the only kind that goes wrong. Every computed number
> survived.* **One hand-written total — "223 transfers, $0.663" — was wrong by a factor of five, and it was
> caught by an agent noticing that the arithmetic was impossible against the same record, not by a check.**

**And the one that stands in front of everything:**
> **The game is not finding more buyers. It is converting first payments into fifth payments.**
