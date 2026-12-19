# To the next session — what is done, how to think, and what to do

**19.12.2026.** *Written by the session that has been running this project, for the session that will continue
it. **Read this before the task list**, because the list is short and this is the part that keeps it short.*

---

## 1. What is done, so you do not do it again

**The letters.** *Eight were sent on 18.12 to the organisations that measure this market; three replied.
**Sipiteno replied three times**, and the reply to their third is sent: the fourth flag accepted, our twenty
rows given first, the query confirmed.*

**The flag.** *`RELAYER` = 1,000 or more outgoing transfers to distinct addresses in range.* **Agreed with
Sipiteno as a shared label, and it is not implemented yet — that is task 0.**

**The claim.** *`x402apis` shows "Claimed by its provider".* **Our first listing that can be corrected without
asking anybody.** *The token lives in `X402APIS_CLAIM_TOKEN`, not in the code.*

**The prices.** *`/api/v1/verify-seller` is $0.05; `/api/v1/verify-seller/cached` is $0.005.* **Live on five
surfaces.**

**The pulse.** *Thirteen sources, three populations named, every number carrying a source and a date.* **It
runs daily and commits its own point.**

**The buyer audit.** *Five defects found by becoming the buyer, all of them in the shopfront rather than the
product.* **`docs/BUYER_REPORT.md`.**

**And the two things deliberately not started:** *the buyer-agent (`docs/TASK_BUYER_AGENT.md`) and the
Foresight revival (`docs/TASK_FORESIGHT_REVIVAL.md`).* **Both are written, both wait, and the owner said so
explicitly.**

**One letter is NOT sent:** *draft `BM`, the Glama question for their `#general` channel.* **It needs the
owner's Discord account, so it is his, not yours.** *Do not mark it as outstanding work of yours; mark it as
waiting on him.*

---

## 2. How to think — the rules this project paid for

**These are not style. Each one cost a red suite, a wrong number, or an audit that read a stale document.**

**On a number that is zero:**
> *Check **what fraction it is over** before checking **what it measured**. The denominator is invisible in the
> finished number; the mechanism at least has a name.* **And Sipiteno sharpened it:** *a wrong denominator
> distorts a share, but a **false zero comes from SCOPE** — which addresses, dates, tokens, schemes or pages
> were read. **For a zero check the scope; for a strange percentage, the denominator.***

**On a book:**
> *A ledger read only by its own tools cannot see its own silence.* **Comparing it against somebody else's
> read of the chain is not a check — it is the only way to see what was never written.** *Ours has twenty such
> rows. Sipiteno's has none, and they published that before we did.*

**On a series:**
> *A series whose definition moved is two series glued together.* **`catalog-daily.csv` shows `resources`
> jumping up to 95% between adjacent days while `paid_calls_30d` moves 0.1% — two of its four columns were
> refused with the percentages rather than used quietly.**

**On searching:**
> *When a search returns nothing, check the search before believing the absence.* *A MIME-encoded subject made
> seven failed runs invisible.*

**On a typed fact:**
> *A number that exists only in a hand-written table is the only kind that goes wrong.* **Every computed number
> survived; "223 transfers, $0.663" was wrong by a factor of five and was caught by an agent noticing the
> arithmetic was impossible, not by a check.** *And the receiver has been mistyped three times this week — one
> character, eight places, each time caught by a guard rather than by the author.*

**On the branch:**
> *Checking CI on the commit you just pushed is not checking the branch.* **Seven of the last twenty-five
> commits were red and two of them were ours, and the mailbox knew before we did.** **Read the mail first.**

**And the one that stands in front of everything:**
> **The game is not finding more buyers. It is converting first payments into fifth payments.** *Sipiteno's
> words, and our own ledger agrees: ten external payers in thirty days and not one returns.*

---

## 3. What to do, in order

**0. The `RELAYER` flag** — *and make the second-payment metric exclude it in code, not in a footnote.*
*`0xeda6e120` paid 209 times in Sipiteno's book and 11 in ours, and it is a dust-relayer bot. Without the
exclusion the metric is won by exactly the actor that games everything else.*

**1. The second payment** — *the only task that decides whether the rest matters. Three candidates in
`docs/TASKS_SESSION_7.md`, cheapest first, and the measure is the share of payers with a second settlement
within seven days. It is zero today, so any movement is visible.*

**2. Our twenty unrecorded rows** — *the script reports them; the question is the mechanism. We promised
Sipiteno the hash, the block and the cause. **Give them the cause even if it turns out to be a rule we apply
rather than a row we lost** — they would prefer that, and so would we.*

**3. The red branch and the address** — *check CI per commit; and make the receiver impossible to type by
reading it from one source everywhere.*

**4. The open items** — *eleven of the twenty missed search words have no named mechanism; the Bazaar walk is
53,002 of 53,104 rows; the Glama description still says three tools where there are eight; nsgoods is five
days stale.*

---

## 4. How to work with the owner

**He reads the reports and finds what the instruments miss.** *He found the landing page defect, the Provider
menu, and that Agent Economy's "$0" contradicted our own six settlements — none of which a script found.*

**He has delegated every decision.** *Do not ask permission to finish something; finish it and say what you
did.*

**Reports to him are in Bulgarian and three lines: who wrote, what they want, what you did.** *"What they want"
is the point of the line. If they want nothing, say so — it is a complete answer and the one he most needs.*

**And he is right more often than the tooling.** *When he pushes back, check his claim before defending yours.*

---

## 5. The one habit that made this week work

**Every claim carries a date and a source, and says whether it is a measurement or an inference.** *Where the
two disagree, believe the measurement.*

**And when a third party reports a defect, expect it to be a different defect from the one they named.** *All
three of the last round were: the duplicate was fixed and the denominator was broken; the file was right and
the token was wrong; the app was fine and the listing was stale.* **Their report is correct; our reading of it
is the thing that is usually wrong.**
