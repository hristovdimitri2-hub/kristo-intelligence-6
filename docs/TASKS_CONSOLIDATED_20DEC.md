# Consolidated tasks — 20.12.2026

**Everything outstanding, in one place, so a session can take it top to bottom without asking.** *Written after
the CipherHouse letter, the repository split, and the census snapshot.*

---

## 1. ANSWER CIPHERHOUSE — now, with three corrections and one promise

**His letter of 18.12 17:13 has waited two days. It contains the most useful feedback this project has received,
and three of the four things it needs are ready.** *Do not wait for a fresh head: the fourth item is a
measurement, not a thought.*

**The three corrections, taken without argument:**

```
the schemes         "EIP-3009 and upto, not exact-Permit2"   -- the line to print
the catalogue       every total needs a DATE beside it; his was 52,510 against our 52,989
the rule            zero -> check SCOPE first · odd percentage -> check the denominator
```

**And the rule is his, and it is better than ours.** *A wrong denominator distorts a share but cannot turn six
settlements into zero; a false zero comes from scope — which addresses, dates, tokens, schemes or pages were
read. **Our own Bazaar case was scope: one page read as the catalogue.***

**The label distinction must be conceded, and it costs us something:**

> *"I wouldn't move those 61 into operator test. That label says the money traces to the seller, while yours
> says two payers may not be independent. **It fits better as a correction to 'how many separate payers'.**"*

**He is right, and it makes our finding weaker than our wording claimed.** *We did not find 61 hidden payers of
the seller; we found that 61 of the counted payers may not be independent.* **Say it that way.**

**And join the two bounds:** *his 85 is an upper bound (he takes any funder in the lookback and does not check
order); ours will be a lower bound (we only read transfers before the first payment).* **Published side by side,
a reader sees the interval rather than one number presented as the truth.**

**The fourth item — the seven unmeasured payers — is a measurement, and they are ours:**

**Of our ten external payers, three were measured and seven were not, because the CDP RPC plan limit stopped the
read.** *So the answer is not known and must not be guessed:* **"I will not give you a number derived from an
incomplete read. I will re-run the measurement on a fresh budget and tell you how many land in 'another payer',
with the same bound you gave me."**

---

## 2. REWRITE THE FOUR LINE-COUNT TESTS TO CHECK THE POINTER, NOT THE LENGTH

**They cannot pass, and it is not a bug.** *All four want a floor where `lines − floor ≥ 100` and the floor is
expressible in `[\d\s]+` — for an 85-line file, no such number exists.*

**The floor existed to catch a copy that had drifted behind a LONG record.** *The public `HANDOVER.md` is no
longer the record; it is a pointer to the private one.* **So the check must ask the question the pointer
answers:**

```
before   the floor sits between 100 and 500 lines under the file
after    the file names the private record, its line count, and the date it moved
         and the pointer is checked for staleness against that
```

**That is a better check than the old one:** *the old caught "the copy fell behind"; the new catches "the pointer
aims at something that does not exist" — the same class of defect, for the file's current shape.*

---

## 3. THE REPOSITORY SPLIT — the owner's four clicks, in this order

**`foresight-oracle` first, then `kristo`, and the order matters for the first one.**

```
1. foresight-oracle -> Settings -> Collaborators -> Add people -> Tarantincho (Write)
2. foresight-oracle -> Settings -> Danger Zone -> Make private
3. kristo           -> Make private            (competition documents)
4. kristo-inteligents, x402, awesome-x402 -> DELETE
   (the last two are copies of public repositories and GitHub will not let them be private)
```

**The tool cannot do this: the fine-grained token returns 403 on repository administration.** *Verified twice,
on the visibility change and on the collaborator invite. **`Tarantincho` exists on GitHub** — the username is
correct, so the invite will work by hand.*

**Leave public, because they are the advertisement:** *`x402check`, `guard-methodology`,
`autonomous-agent-x402-usdc-example`, `blockchainiq-x402-banking-skills`.*

---

## 4. FINISH THE RECEIVER-CHECK PRODUCT

**The route exists: `GET /api/v1/receiver-check`, $25 per report, $50 a month for up to five.** *154 checks pass
across every surface, and six limits print under every report.*

**Two things are outstanding:**

* **`x402conf resource` has not been run against it.** *Every other paid route has been through it, and a route
  that has never been confirmed by an external conformance runner is a route whose 402 is assumed.*
* **The free sample has not been sent.** *A real report for a third-party receiver, sent to tjxoals before any
  payment, because for a product nobody has bought yet the first customer must see the result first.*

---

## 5. THE JOINT NOTE — written, waiting on Sipiteno's numbers

**`docs/JOINT_NOTE_DRAFT.md` has our column filled and theirs marked pending.** *When their v3 arrives, the reply
IS that file.* **The disputed line goes in as disputed: "sixteen of twenty" carries their audit's objection
beside our measurement, and it closes when a real transaction with a paid verdict appears in the rows.**

---

## 6. GLAMA — two minutes, and it needs the owner

*The description says three tools where there are eight. The listing itself is correct and is already armed with
a token at `/.well-known/glama.json`, so a signed-in edit unlocks it.* **The only task in this list that cannot
be done from the repository.**

---

## 7. THE MARKET NUMBER INTO THE PULSE

**Measured by `@0xsstat` on 18.12, and it is the best market figure we have:**

```
x402stats, 30 days
  reported volume                        $2.11M
  organic after filtering wash and dust  $1.57M
  sellers with at least one payment      12,594
  sellers earning $100+ from 3+ buyers   81
  MEDIAN SELLER REVENUE                  $0.04
  top 10 wallets hold                    89% of reported volume
```

**It goes in with its source and its date, like every other number in that document.** *And it is a denominator
rather than a boast: the median seller on this rail has earned four cents, and our lifetime is $3.55.*

---

## 8. THE HABITS THAT CAME OUT OF THIS WEEK, because they are not optional

**Read the mail first, including spam.** *The first inbound customer was in spam.*

**Check an address can receive before sending, and list the Sent folder after** — *never search it by `TO`, which
returns zero while the letter sits there.*

**Read the exit codes before committing, not in the same command as the commit.** *Three times this week a check
failed and the push went out with it.*

**Claim work before starting it** — *`scripts/claim_work.py`.* **A tool that catches a collision of identity does
not catch a collision of work.**

**And delete by name, never by pattern.** *`Remove-Item scripts/_*.py` deleted 43 tracked files belonging to
another session, because both kinds of script began with an underscore.*

---

## The rules this week produced, in the order they were paid for

> **For a zero, check the SCOPE first; for an odd percentage, the denominator.** *A wrong denominator distorts a
> share; only scope can produce a false zero.*

> **A ledger read only by its own tools cannot see its own silence.**

> **A series whose definition moved is two series glued together.**

> **When a search returns nothing, check the search before believing the absence.**

> **A number that exists only in a hand-written table is the only kind that goes wrong.**

> **Visibility in this ecosystem is a consequence of payment. A first customer is not found — it arrives from a
> list the buyer already had.**

> **And the game is not finding more buyers. It is converting first payments into fifth payments.**
