# Tasks for the fifth session — 17.12.2026

**Read `docs/PROMPT_FOR_NEXT_SESSION.md` first** — *what to read, the rules that do not bend, and the numbers
that define where we are.* **Then this list.**

**The owner's instruction on the first task, verbatim in substance:** *the session sends the letters itself.*
**You have his standing permission for project correspondence in his name** — *it is recorded in `~/.dsh/AGENTS.md`
§1, and he has now said it again for this batch.* **Do not draft and wait.**

---

## 1. SEND THE EIGHT LETTERS YOURSELF

**They are written and waiting in `docs/OUTREACH_DRAFTS.md` §BA.** *The pulse is the reason for writing and the
question is one line:*

> *"We are a seller with 10 external payers in 30 days and not one organic. You measure this market — what do
> you see that we do not?"*

**Send them one at a time with `scripts/send_draft.py`:**

```
python scripts/send_draft.py --section BA --to <address>          # dry run first
python scripts/send_draft.py --section BA --to <address> --send   # then send
```

**The eight, with what is known about each:**

| who | address | note |
|---|---|---|
| `x402station` | their contact route | **76,421 reads of us** — the largest single reader |
| `CipherHouse` | via Reddit or their page | runs the payer classifier; the case study is theirs |
| `dfmarketintel` | from their report page | published "who actually pays x402 sellers" |
| `Agent Economy Report` | `contact@agenteconomy.report` | **already replied once and fixed their rounding** |
| `x402apis` | **GitHub issue, not email** | their mail subdomain cannot receive; `github.com/x402apis` has 6 repos |
| `mcptry` | from their page | indexer, 14,039 reads |
| `mcpbeat` | from their page | 8,969 reads |
| `SentinelOracle` | from their page | 9,755 reads |

**AFTER SENDING, READ THE MAILBOX BACK.** *A bounce is a finding, not a nuisance — `x402apis` taught us that
when their own letter could not be replied to.* **`_tools/check_mail_delivery.py`, or the digest.**

**Done when:** *eight are sent, every bounce is recorded, and at least one reply is read in full.*

---

## 2. PROVE AN AGENTCORE AGENT CAN PAY US

**Not "get listed on AWS" — verify the property.** *Their own documentation says AgentCore Payments
"integrates with **any x402-compatible or MPP-compatible endpoint**", and their registry is internal to an
organisation, so there is no public catalogue to be absent from.* **The public channel is AWS Marketplace and
it is a seller registration — a separate decision for the owner.**

**What matters is checkable:** *make our 402 reachable the way an AgentCore agent reaches it, and follow one
payment from their side to the end.*

**Done when:** *there is evidence that an AgentCore agent can pay one of our routes — or a specific, named
reason why not.*

---

## 3. THE PULSE'S SECOND POINT, AND THE FIRST REAL DELTA

*Today's two points are both from today, so the series honestly says "no previous yet".* **Tomorrow the delta
becomes real, and the pulse stops being a snapshot and becomes a series — which is the product.**

**And the finding from the first day deserves its own line in the document:** *the last full scan covered
**27.9%** of the index, so every published "market" percentage — including the ones we quoted all week — is a
percentage of a sample.* **Nobody else says so, and we now can.**

**Done when:** *the delta is computed against yesterday and printed, and the 27.9% caveat is in the document.*

---

## 4. THE PLUMBING THAT REMAINS, IN ORDER OF COST

**a) The Render workers.** *15.56 s was queue waiting: 30 requests to `/mcp` in 1.5 seconds against **one**
worker.* **It is one field in Render, and it is the cheapest fix to the first impression.** *The owner may need
to make the change.*

**b) The $0.005 price for the cached verdict** — *five surfaces: the 402, `/.well-known/x402`, `openapi.json`,
the declared-input map, and the catalogue lists.* **Not started.**

**c) `x402apis`** — *a GitHub issue rather than a letter.*

**d) Agent Economy** — *ask for the 25-transfer list; they offered it.*

**e) The owner pastes:** `CipherHouse` (`docs/DRAFTS_for_owner/reply_to_cipherhouse_case_study.md`).

---

## The rule that stands in front of all of it

> **Visibility in this ecosystem is a CONSEQUENCE of payment. The Bazaar indexes what the paying client echoes
> at settlement, not what the seller publishes. So a first customer is not found — it arrives from a list the
> buyer already had.**
>
> **And: would the buyer pay a second time?**
