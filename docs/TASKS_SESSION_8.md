# Tasks for the next session — 19.12.2026 (second)

**Read the mail first, then `docs/SESSION_PROTOCOL.md`, then `docs/SESSION_REPORT_19DEC.md`, then this.**

---

## 0. THE FIRST INBOUND CUSTOMER — and their endpoint does not resolve

**`Pharos x402 <contact@pharoscortex.com>` wrote on 19.12.** *It arrived in **spam**, which is why it was read
a day late — and it is the first inbound commercial interest this project has ever received.* **Every other
letter in `docs/OUTREACH_DRAFTS.md` is us writing to somebody who measures the market.**

**What they want:** *to use Kristo as the data and API provider for a crypto-only financial agent micropilot.
Pilot limits $1,000 per principal, $2,500 per cohort, no token.* **They asked for a sample signal delivery, a
licence note, and a notarised delivery receipt — no keys, no withdrawal access.** *And they were honest about
themselves: "$0.002 lifetime external from 2 paid canary receipts, $0 organic."*

**What was checked before replying, and found:**

```
pharoscortex.com      MX -> mx1.forwardemail.net     CAN RECEIVE
p920homeserver.org    MX -> none · A -> none         their endpoint DOES NOT RESOLVE
```

**So the ingress host they list cannot be reached by anybody, including us, and that is the first thing the
reply says.** *The reply is drafted as section `BX` and sent, verified in `[Gmail]/Enviados`.*

**What we offered:** *a sample delivery with its exact output digest, timestamp and settlement transaction; a
one-paragraph licence note; and `/api/v1/since` at $0.005, the route built for a caller who polls.*

**What we refused, with the reason:** *we will not sign or bundle a receipt for a payment that is not ours. A
receipt attesting that Kristo served something is honest; a receipt attesting that somebody else's payment is
good is a claim about a party we cannot see — and this week's whole argument is that a claim must say what it
is over.*

**What to expect if they agree, and it is worth writing down so nobody is disappointed:**

```
if their agent polls /api/v1/since at $0.005
  every 5 minutes    288 calls/day   $1.44/day   ~$43/month
  every hour          24 calls/day   $0.12/day   ~$3.60/month
our entire lifetime revenue so far: $3.55
```

*But their pilot principal is $1,000, so a $43 monthly data bill would be 4.3% of it — too much. **The realistic
band is $3–14 a month.*** **And the value that is not money: the first real test of `/api/v1/since`, the first
recurring payment, and a reference nobody can buy.**

**What to do:** *if they reply with a resolving endpoint and a name, send the sample and the licence note the
same day.* **If they do not reply, nothing is lost — the letter asked for nothing, gave three things and
refused one with a reason, so it is useful to them either way.** **And read the spam folder, every session.**

---

## 1. GLAMA — the owner's login is the only missing piece

*The description still says **three** tools where there are **eight**; the listing itself is correct (eight
tools, grade A, the right endpoint).* **The listing is already armed with a token at `/.well-known/glama.json`,
so a signed-in edit unlocks it.** *This needs the owner, not a script.*

## 2. THE JOINT NOTE — waiting on their v3 numbers

*Sipiteno's v3 is running over their full history and they will send the numbers and the block range for
reproduction.* **The categories are settled: ours, test-probe, relayer, delegated, attributed-but-uncalled,
and a hard failure line for anything unnamed — which they added and which is better than what we asked for.**
**When their numbers arrive, the note is the reply — not a thank-you.**

## 3. THE SECOND PAYMENT — and the honest number is 26.7%

**Measured with the exclusions applied, which is the whole point of having them:**

```
excluded: delegated 2 · ours 3 · relayer 2        EXTERNAL: 15
WITH exclusions     second within 7 days  20.0% (3/15)   RETURN over 1h  26.7% (4/15)
WITHOUT exclusions  second within 7 days  40.9% (9/22)   RETURN over 1h  31.8% (7/22)
```

**The exclusions cut it in half, and `0xeda6e120` — eleven payments to us and two hundred and nine to
Sipiteno — is classified relayer and is absent from the returners. Without the exclusion it would have been
the most prominent repeat buyer in our own ledger.**

**The four who genuinely return, all EOAs:** *`0xa19f6215…` **11 purchases over 90.4 days** — the weekly
subscriber nobody designed — *`0x54e163e9…` 7 over 42 days, `0x171d8021…` 6 over 16 days, `0x7722dfae…` 2 over
36 days.*

**What to do:** *`/api/v1/since` now exists at $0.005 and the subscriber is told about it in the response they
already pay for.* **Measure whether the strict return rate moves, and report it with the exclusions named** —
*because 26.7% and 31.8% are different claims and the difference is the exclusions.*

## 4. OUR OWN MISS RATE — DISPUTED, and it must be published as disputed

**19.12, 14:04.** *Sipiteno replied about the incident and put a condition on the joint note:*

> *"The line 'sixteen of twenty' cannot appear as a settled fact: **our own audit questions it**, and it will
> remain so until a real transaction with a paid verdict appears in the rows; either mark it as disputed or
> remove it."*

**So the split below is our measurement and their audit disputes it, and the note must say both.** *This
project's own rule — every claim says whether it is a measurement or an inference, and where two disagree the
measurement wins — does not settle a disagreement between two measurements.* **The honest form is: we measured
sixteen of twenty as ours; they question it; the question closes when a transaction with a paid verdict appears
in the rows.**

**And he asked for the note to go out as soon as that line is resolved rather than wait** — *"since a third
party already holds the text, accuracy matters less than timing."* **And for the exchange to be hashes and
block references rather than prose** — *"today proved why."*

**Our measurement, for the record:**

```
OURS     16 of 20   $0.1140 of $0.1280   (13 demo wallet, 3 EIP-7702 contract)
EXTERNAL  4 of 20   $0.0140
```

**Four fifths of the miss rate we published is our own canary activity.** *An unrecorded canary is a defect of
the book, not of delivery.* **On external transfers: four of two hundred and eight, $0.014, of which two
reverted and moved no money — two rows, for $0.008.** *Sipiteno's is zero.*

**And the direct question is answered: `0x26eb…3cea` IS our operator contract**, so both sides exclude it by
name and the note loses its last unknown.

**What to do:** *send them the split WITH the dispute named, send the two things they asked for — the third
party's note confirming they will dismiss the letter, and the refusal log from the fixed tool — and exchange
hashes rather than prose.*

## 4a. THE INCIDENT — a letter went to the wrong address, and we told them first

**At 03:04 on 19 December a letter of ours went to the wrong address and carried Sipiteno's material.** *We
told them before they could find it elsewhere, and fixed the tool so a discrepancy refuses rather than sends.*

**Their review, and it is the outcome that matters:** *"the twenty rows correspond to public blockchain data,
and the rest is our disputed position or simply a note. **There are no keys, credentials or information about
our receivers or payers.** We do not consider any security measure necessary on our part."*

**And their verdict on the fix:** *"the refuse-on-discrepancy behaviour is the right fix, and the explanation
left no room for doubt."*

**Two things they asked for and we owe:**
* **the note from the third party confirming they will dismiss the letter;**
* **the refusal log from the corrected tool.**

**And the habit that came out of it:** *when something goes wrong and it involves somebody else's material,
tell them first.* **The alternative is that they find it, and then the explanation is a defence instead of a
disclosure.**

## 5. THE RED BRANCH — the real defect was in the writer, not the habit

*`bump_index_linecount.py` demanded the floor be **exactly** `lines − 300` and called everything else drift,
while the check allows 500.* **The floor is a tolerant number and the writer wanted precision from it — which
is the same error this project keeps finding in other people's documents, and the check's own phrase is "this
is a floor, not a snapshot".** *Fixed: the count must equal the file, and the floor only has to sit inside
`[lines − 500, lines − 100]`.*

**What to do:** *when a check fails repeatedly and the commit messages blame a habit, look at the check before
the habit.* **This one was blamed on "pushing a red suite again" for a week and the cause was a writer that
could not be satisfied.**

## 6. STILL OPEN

* **The ninety-day chain-read boundary** — *mechanical, published to Sipiteno as such, and both windows become
  comparable if it is ever fixed.*
* **Five older commits stay red** — *CI runs once, so they cannot be repaired; the cause is fixed and the next
  ones are green.*

---

## The habits, unchanged

**Read the mail first, including spam.** *The first inbound customer was in spam.*

**Check an address can receive before sending, and read `[Gmail]/Enviados` after.** *Two addresses send and
cannot receive; the script's "sent" means accepted, not delivered.*

**Read the exit codes before committing, not in the same command.** *Three times this week a check failed and
the push went out with it.*

**Every claim carries a date and a source, and says whether it is a measurement or an inference.**

**And when a third party reports a defect, the defect is usually different from the one they named.**
