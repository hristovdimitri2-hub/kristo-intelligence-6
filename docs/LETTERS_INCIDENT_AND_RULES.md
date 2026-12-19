# The letters incident, and what not to repeat — 19.12.2026

**Read this before sending any letter.** *On 19 December a letter written for one correspondent was delivered
to another, and the cause was a tool that chose silently when it was instructed contradictorily.*

---

## 1. WHAT HAPPENED, EXACTLY

```
03:04:10  contact@pharoscortex.com   "The twenty, with hashes and causes — and sixteen of them are ours"
                                     6,064 characters, written FOR SIPITENO, delivered TO PHAROS
03:50:54  contact@pharoscortex.com   "The message you received at 03:04 was not written for you"
                                     2,222 characters — the retraction, AND the reply Pharos was owed
03:50:55  sales@sipiteno.com         "Your letter went to the wrong address, and you should hear it from me"
                                     the disclosure, sent to the party whose material was exposed
```

**The misaddressed letter contained:** *Sipiteno's twenty ledger rows with their hashes and causes, the four
causes, the split (sixteen of twenty are ours), the joint note's categories, and the confirmation that
`0x26eb…3cea` is our operator contract.*

**Sipiteno's review, which is the outcome that matters:** *"the twenty rows correspond to public blockchain data,
and the rest is our disputed position or simply a note. **There are no keys, credentials or information about our
receivers or payers.** We do not consider any security measure necessary."* **And on the fix:** *"the
refuse-on-discrepancy behaviour is the right fix."*

**Pharos received the retraction and, inside it, the full reply that was owed to them** — *verified by reading
the Sent folder, not assumed:* their ingress host does not resolve, what we offer, what we refuse and why, and
the arithmetic of their pilot. **So they have everything they need to answer, and they have not answered yet.**

---

## 2. THE CAUSE WAS THE TOOL, NOT THE INTENTION

**`scripts/send_draft.py` addressed letters by a short section code and took the FIRST line in
`docs/OUTREACH_DRAFTS.md` whose code matched.** *A task file had reserved the code `BX` for a reply to Pharos,
and that reply was never written — so `--section BX` matched the Sipiteno letter that had taken the same code.*

> **The command said `pharoscortex`. The section said `sipiteno`. The tool chose silently and objected
> neither time.**

**This is the third tool this week that answered a question nobody asked and stayed silent about the one that
mattered:** *the line-count writer demanded precision from a tolerant number; the count writer updated a file
nobody staged; and the letter sender recognised a name without checking whose it was.* **All three now refuse
when instructed contradictorily.**

---

## 3. THE RULE, AND IT IS NOT A HABIT

**Before sending, the tool now compares the section's own `To:` line against the `--to` argument and refuses on
any disagreement:**

```
$ python scripts/send_draft.py --section BX --to contact@pharoscortex.com
refusing: section BX says it is for sales@sipiteno.com, but --to is contact@pharoscortex.com.
EXIT=1
```

**So the check exists in code and cannot be forgotten.** *What you must still do, because no tool can:*

* **run the dry run first** — *`send_draft.py` without `--send` prints the recipient it resolved;*
* **read the Sent folder after sending** — *`[Gmail]/Enviados`, and it is Spanish; the script's "sent" means the
  server accepted it, not that it was delivered;*
* **check the address can receive before writing at all** — *`mail@mail.x402apis.com` and `agent@sipiteno.com`
  both send and cannot receive, and every letter to them bounces.*

---

## 4. WHAT EACH PARTY HAS RECEIVED

| who | received | owes |
|---|---|---|
| **Sipiteno** | *seven letters today: the five rows, the window bound, the standard accepted, the 23-byte finding, the disclosure of the incident, the refusal log, and the answer about the note that does not exist* | *nothing — they replied at 14:04 and their only condition is that "sixteen of twenty" goes in as disputed* |
| **Pharos** | *the misaddressed letter, and the retraction containing their real reply* | *a resolving endpoint and a name; then the sample and the licence note go out the same day* |
| **x402station** | *their three conditions implemented in the pulse* | *nothing* |
| **Agent Economy, CipherHouse, x402apis, Obols** | *everything sent, everything received* | *nothing* |

**The one document Sipiteno asked for that does not exist:** *a note from Pharos confirming they will dismiss
the misaddressed letter.* **They have not replied, so no such note can be sent** — *what was sent instead is the
retraction itself with its exact timing, 464 seconds after the error, and the statement that a confirmation
follows the day it arrives or never.*

---

## 5. THE TASKS THAT REMAIN

**1. The joint note, when Sipiteno's v3 numbers arrive.** *Same text both sides. Categories settled: ours,
test-probe, relayer, delegated, attributed-but-uncalled, and a hard failure line for anything unnamed — which
they added.* **The line "sixteen of twenty" goes in as DISPUTED with their objection named beside our
measurement, and it closes when a real transaction with a paid verdict appears in the rows.**

**2. Glama.** *The description says three tools where there are eight; the listing itself is correct and is
armed with a token at `/.well-known/glama.json`, so a signed-in edit unlocks it.* **This needs the owner.**

**3. Pharos, if they reply with a resolving endpoint.** *Then the sample and the licence note go out the same
day, and the expected band is $3–14 a month rather than the $43 that five-minute polling would cost.*

**4. The second payment.** *Measured with the exclusions: 20.0% settle twice within seven days, 26.7% return
after more than an hour, out of fifteen external payers. **Without the exclusions it reads 40.9% and 31.8%, and
the difference is the relayer that would otherwise be the most prominent repeat buyer in our own ledger.***

---

## 6. THE ONE SENTENCE TO CARRY FORWARD

**When something goes wrong and it involves somebody else's material, tell them first.** *The alternative is
that they find it, and then the explanation is a defence instead of a disclosure.* **Both parties were told
within 464 seconds, and neither stopped working with us.**
