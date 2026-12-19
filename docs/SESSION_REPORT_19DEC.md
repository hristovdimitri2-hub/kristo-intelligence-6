# Session report and tasks — 19.12.2026

**Written because this session's context is ending.** *It contains the Sipiteno exchange, where the work
stands, and what the next session must do.*

---

## 1. THE SIPITENO EXCHANGE — the most valuable thing this project has produced

**Eight letters went both ways in two days, and it produced a shared standard that an outside party has now
implemented in code.**

**What we proposed and they adopted, in their own words:**

* **The fourth class, `DELEGATED`.** *Their audit script is now v3: every distinct payer gets `eth_getCode`, and
  the classification is **EOA, DELEGATED (23 bytes, `0xef0100`, the delegate printed beside it), or
  CONTRACT**.* **Our one-line test is in their code comment verbatim** — *"a delegated EOA can be a customer in
  a way a router cannot, so it stays in the external column with its class named."*
* **`ATTRIBUTED BUT UNCALLED`**, *as a named-cause breakdown of every excluded settlement: ours, test-probe,
  relayer, delegated —* **"and a hard failure line if anything is ever unnamed. If the script ever prints
  UNNAMED EXCLUDED, one of us gets to say so."** *That guard was their addition and it is better than what we
  asked for.*
* **`RELAYER`** — *1,000 or more outgoing transfers to distinct addresses in window, measured per payer with
  **one** `eth_getLogs` call where `topic1` is the payer's address* — *their technique, better than ours.*
* **Payer count and settlement count published separately in every report** — *our suggestion.*
* **Exclusions asserted in code, not in footnotes** — *our phrasing.*
* **A repeat payer is a second settlement from a wallet belonging to none of the excluded classes** — *our
  definition.*
* **Both windows printed with both bounds:** *theirs from 8 December, bounded by their first settlement; ours
  from 19 November, bounded by `request_log`'s thirty days.* **"Neither of us wrong twice."**

**Their verification of our five rows, done on-chain before agreeing:**

```
0x26eb…bcea  returns exactly 23 bytes: 0xef0100 + 0x63c0c19a282a1b52b07dd5a65b58948a07dae32b
             and that delegate holds 11,185 bytes of real contract code
0xeda6…8776  EOA, outgoing nonce 0 — never sent a transaction; every payment is an
             EIP-3009 authorisation submitted by somebody else
0xe30f…b85   returns 0x code — "plain EOA payer, delegated EOA non-payer"
```

**And what they gave us first, against their own interest:** *793 settlements at their headline become 481 of
their own probe wallet, 87 a catalogue's canary, 209 the bot, and **16 settlements, about $0.12, from 6
external wallets — zero repeat buyers**.* **Their miss rate is zero; ours is five rows over thirty days.**

**Their v3 is running over their full history now, and they will send the numbers and the block range for
reproduction. The joint note is agreed on every sentence: what each side counted, exclusions each applied, the
miss rate each found in itself, payer and settlement counts gross and external, the line that neither side has
a repeat buyer yet, and the date. Same text on both sides.**

---

## 2. WHERE THE WORK STANDS

**Done and committed, 19.12:**

```
a6490a6  the five rows for Sipiteno, with a named cause each, one of them our own wallet
d26d132  the reply accepting their standard and saying what we owe
f5fc535  docs/SESSION_PROTOCOL.md — the repository is the bus, not the chat
3969bdb  our window is mechanical: the full-history read fails at ninety days
2656db4  the returning caller is told /api/v1/since exists
30808a7  not ours, and 23 bytes is an EIP-7702 delegation rather than a contract
20b2da5  scripts/fix_receiver_spelling.py — the writer for the receiver
cd035f7  the linecount writer, run late
```

**The finding that changes the priority, measured 19.12:**

```
0xa19f6215…accc  11 purchases over 90.4 days, EVERY TIME THE SAME ROUTE /api/v1/signal
                 09-16 · 09-23 · 09-30 · 10-07 · 10-14 · 10-21 · 10-28 · 11-04 · 11-11 · 12-09 · 12-16
                 and it kept paying when the price rose from $0.003 to $0.010
```

*"A weekly subscription nobody calls a subscription."* **The first real customer this service has ever had, and
we believed we had none because we were reading Agent Economy's "zero organic" as if it said "zero repeat".**
**Two different claims, and we carried the first as the second.**

**And measured the same day:**

```
external payers                          20
second settlement within 7 days          45.0%  (9 of 20)
RETURN over 1 hour after the first       30.0%  (6 of 20)
```
**The difference is the finding:** *five of the "repeats" were 0.00 days — seconds.* **That is one visit buying
several endpoints, not a buyer coming back.** *Which is why the second-payment metric must exclude relayers,
canaries and delegated wallets, or it measures the actor that games everything else.*

---

## 3. WHAT THE NEXT SESSION MUST DO, IN ORDER

**0. Read the mail first, then `docs/SESSION_PROTOCOL.md`, then this.** *The protocol says the repository is the
bus: tasks go in a file, reports go in a file, and nothing is pasted between sessions.*

**1. Record the joint note when Sipiteno's v3 numbers arrive.** *Same text both sides. The categories are
settled: ours, test-probe, relayer, delegated, attributed-but-uncalled, and a hard failure line for anything
unnamed.*

**2. The second payment — the only task that decides whether the rest matters.**
*`GET /api/v1/since` exists at $0.005, built for exactly the caller who returns.* **The subscriber has now been
told, through the response they already pay for.** **Measure:** *the share of payers with a second settlement
within seven days, excluding relayers, canaries and delegated wallets — and the share that RETURN rather than
buy several endpoints in one visit.* **It is 30% by the strict reading today and it can only move visibly.**

**3. Glama — the owner's login is the only missing piece.** *The listing is already armed with a token at
`/.well-known/glama.json`, so a signed-in edit unlocks it. The description still says **three** tools where
there are **eight**; the listing itself is correct.*

**4. The two new guards must be proven red without their fix.** *`tests/test_the_returning_caller_is_told.py`
passes and would pass even if the assertion were weaker; the red-without proof is owed.* **This project's own
rule: a guard that has never been seen to refuse is not a guard.**

**5. `scripts/fix_receiver_spelling.py` must be run before any commit that adds a file.** *It found eleven files
the checksum guard does not cover — and on its first run it erased `HANDOVER.md`'s deliberate quotation of the
wrong spelling as evidence. It now reads `DOCUMENTED_QUOTATIONS` from the same test and refuses to write if it
cannot.*

**6. The full-history chain read fails at ninety days.** *That is a mechanical limit, not a policy, and it is
published to Sipiteno as such. If it is ever fixed, both windows become comparable and the joint note gains a
sentence.*

---

## 4. HOW TO WORK — the rules, and the habits that are not optional

**Read the mail first, every session.** *This project's own record says the mailbox knew about a red branch
before the session did, and a letter from Sipiteno went unread for a day while a task list said it was handled.*

**Never send to an address before checking it can receive.** *`mail@mail.x402apis.com` and `agent@sipiteno.com`
both send and cannot receive; every letter to them bounces.* **And after sending, read the Sent folder — the
script's "sent" means the server accepted it, which is not the same as delivered.** *`[Gmail]/Enviados` is the
folder; it is Spanish.*

**Run the checks and READ the exit codes before committing, not in the same command as the commit.** *Three
times this week a commit was pushed with a check that had just failed in the same output.*

**Every claim carries a date and a source, and says whether it is a measurement or an inference.** *Where they
disagree, believe the measurement.*

**When a third party reports a defect, expect the defect to be different from the one they named.** *All three
of the last round were: the duplicate was fixed and the denominator was broken; the file was right and the token
was wrong; the app was fine and the listing was stale.*

**And the rules this week produced, which are in `docs/INSTRUCTIONS_FOR_NEXT_SESSION.md`:**
*for a zero check the scope before the denominator; a ledger read only by its own tools cannot see its own
silence; a series whose definition moved is two series glued together; check the search before believing an
absence; a number that exists only in a hand-written table is the only kind that goes wrong.*

---

## 5. THE ONE THING THAT MATTERS MOST

**The game is not finding more buyers. It is converting first payments into fifth payments.** *Sipiteno's
words, and our own ledger agrees: twenty external payers, and by the strict reading six return.*

**Everything else in this document is the top of the funnel.**
