# 28.12.2026 — nobody links to us, and the lists we have been courting are not the reason

**Four tasks were asked for. Three produced measurements rather than changes, and the measurements say
something the project has been assuming the opposite of for four months.**

---

## 1. The weekly job has never run on its schedule

**`state` last moved on Thursday 24.12 — a manual dispatch.** *The schedule is `0 3 * * 1`, and both
Mondays since have passed with nothing:*

    Monday 21.12     no run
    Monday 28.12     no run, checked at 06:23 UTC, three hours after the slot

**So the pipeline works and the trigger does not.** *The 24.12 run is the evidence that it works: it
wrote `state 2026-12-24` twice and the branch moved for the first time since August.*

**AND IT CANNOT BE FIXED FROM HERE.** *The repository is private and neither token in
`secrets/github_token.txt` can see it — both return `404` on `/actions/workflows`, while both read
`/user` fine.* **The fine-grained token is scoped to selected repositories and this one is not in the
selection; the classic token carries `public_repo` and cannot see private repositories at all.**

**What that costs:** *the four secrets set on 24.12 cannot be verified from a session, the run cannot be
dispatched, and `failed: 20` on the LLM stages cannot be read.* **The owner has to open the Actions tab
and press Run workflow — or the schedule has to be replaced with something this account does fire.**

**Still true and still unexplained:** the 24.12 run produced `{'analyzed': 0, 'candidates': 20,
'failed': 20}`. *The first error's own words are now printed in the summary, so the next run that
happens will say why.*

## 2. Not one catalogue links to us. Measured, not assumed.

**Every place this service is listed was fetched and searched for an `href` containing our hostname:**

    x402scan          mentions us 4 times — inside an embedded JSON payload, 0 links
    PaidByBots        0 mentions, 0 links
    Sipiteno          0 mentions, 0 links
    x402warehouse     0 mentions, 0 links
    Glama             the listing page exists (HTTP 200), links are rendered client-side

**And our own two open pull requests on the curated lists have produced nothing either:**

    xpaysh/awesome-x402          PR #1308   open 126 days, clean, mergeable, ONE comment — ours
    punkpeye/awesome-mcp-servers PR #13219  open 120 days, 28 comments, every requirement met

**THE MCP ONE IS THE INSTRUCTIVE ONE.** *The requirements arrived one at a time, each after the last
was satisfied:*

    30.08  bot       "make sure the server has been evaluated by Glama"
    21.09  maintainer "add a score badge from Glama"
    24.11  maintainer "we now prioritize servers that link back to their Glama listing"

**We are on Glama. The listing is claimed, the badge format was followed exactly, the backlink was added
on 24.11, and the PR was rebased onto current `main`.** *Four months later it is still open, and the
maintainer's own bot comment on 24.11 says why in one clause: "we have thousands of open PRs."*

**THE CONCLUSION IS NOT THAT THE WORK WAS WRONG. IT IS THAT THE RETURN IS ONE LINK AND THE COST HAS
BEEN FOUR MONTHS OF FOLLOW-UPS.** *And a link from a list with 9,138 open issues is not worth a fifth.*

## 3. `x402warehouse` is a proxy, not a registry

**Its `/list/` form asks for `domain`, `slug`, `upstreamBase`, `payoutEvm`, `mgmtToken` — and it
describes itself as a "Managed Proxy Gateway · `/p/<slug>/*`".**

**So it does not list our routes. It puts its own endpoint in front of them and pays us out.**

*And the reason that matters HERE rather than in general:* **`verify-seller` answers "has this address
been paid by anyone except its own operator", and a proxy takes the payments.** *Routing through it
would leave our address emptier and theirs fuller — which weakens our own product and strengthens
theirs, because they sell a trust score off exactly that kind of evidence.*

**The question to ask them is therefore not "how much" but "can you list us without the proxy".**

## 4. The door is already good, and I nearly reported it broken

**I looked at `message` and `instructions` on the live 402, saw that both describe paying rather than
the product, and was one step from writing that the door says nothing about what it sells.**

*Then I opened `resource`, which is the object a buyer agent actually reads:*

> "Verify an x402 seller before you pay it — a seller audit on chain: incoming USDC transfers for any
> Base address you name, with distinct paying addresses, repeat-payer concentration, treasury-sized
> flows separated out and the read's own coverage stated. Every figure is marked as a total or a floor,
> so a partly-read window cannot look like a complete count. This answers the question an agent has
> immediately before paying an unfamiliar x402 seller."

**All six routes carry descriptions between 245 and 460 characters.** *The placeholder defect the
function's own docstring records was fixed and stayed fixed.*

**THAT IS THE FOURTH TIME THIS WEEK, AND THE PATTERN IS IDENTICAL EVERY TIME: I read the field I expect
and conclude, instead of opening the object that contains it.** *Three of the four were caught by
opening the next thing; the first was caught by an external reader.* **It is already item one of
`docs/MY_RECURRING_MISTAKES.md`, and it needs no new entry — it needs the habit it describes.**

---

## The competitive picture, now that it is measured

**The `Agent Verification & Security` section of `awesome-x402` carries about twenty-five entries, and
most of them answer the same question `verify-seller` answers:**

    Faro               verify resource URLs and payTo addresses before paying
    AgentRank          settlement-grounded reputation, 0-1000
    Vouch              counterparty trust scoring for x402 payments
    WalletTriage       real-time wallet risk check
    PulseFeed          independent trust and safety oracle
    Aegis              trust registry AND payment router

**`AgentRank` does what we do in one sentence — "settlement-grounded reputation for x402 agents" — and
`Faro` checks `payTo` addresses.**

**AND NOT ONE OF THE TWENTY-FIVE IS A SELLER THAT PUBLISHES ITS OWN NUMBERS.** *They are all
instruments pointed at other people.* **That is the only position here that is not already crowded, and
it is the one we already hold.**

---

## What is owed

1. **The Foresight schedule.** *The owner has to open the Actions tab: either press Run workflow, or
   replace `schedule` with a trigger this account actually fires.* **Nothing can be verified from a
   session until either happens.**
2. **The two pull requests — a decision, not a task.** *Recommendation: leave #13219 open and stop
   following up, and close the effort rather than the PR.* **It is clean, so it costs nothing to leave,
   and a merged entry in a list with 9,138 open issues is not worth more comments.**
3. **`OPEN_TASKS.md` rebuilt properly** — *the stopgap block from 27.12 is still standing in for it.*
4. **A domain.** *Still the cheapest unblocked item, and still needed for three separate things.*
5. **`x402warehouse`: ask whether they list without the proxy.**
6. **The `verify-seller` price question.** *Thirty times the cheapest competing audit is a claim that
   needs a sentence, and the sentence is the ledger.*
