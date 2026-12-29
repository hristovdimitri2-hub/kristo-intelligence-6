# HANDOVER

**This is the public summary. The full running record is private.**

---

## Why this file is short

The full `HANDOVER.md` -- 24,967 lines of running notes -- is kept in
**`kristo-intelligence-data`**, a private repository. It was removed from this one on **19.12.2026**,
together with the data files it described, in a history rewrite.

**The code stays public; the data does not.** That split is deliberate, and it is the same rule the
service applies to its own routes: *a thing that answers a question about somebody's business is not
the same thing as the code that answers it.*

**No private key, no seed phrase and no credential is in either repository.** A scan of all 1,287
commits on 19.12.2026 found none: *the one PEM-shaped line is a 30-character code reference with no
body, and the two `PRIVATE_KEY=` occurrences are placeholders.*

---

## §FA — What the full record contains, and where it is

`kristo-intelligence-data`, private, holds what must not be read by buyers:

* **payer and settlement profiles** -- who pays, how much, how often, and which wallets are ours;
* **the census snapshot and its monthly archive** -- *the archive is the part that cannot be rebuilt:
  the current month can be regenerated from public sources by anyone patient, but "what changed since
  November" exists only because somebody took the picture;*
* **internal analysis of counterparties**, written while the positions were still open;
* **operational notes about a retired key**, including the instruction never to publish that it was
  lost.

## §FB — What this repository holds instead

**The code, the client, the skill, the examples, and this summary.** The service reads its data from
the private repository at build time: *a deploy clones it with a read-only key, and the routes read the
clone.*

**Verified 19.12.2026 from inside the running service** -- 1,774 census entries and the archive present,
*after the public copy had already been removed.* **That order matters: it is the only way the claim
"the server reads the clone" can be tested rather than asserted.**

## §FC — The list a session must read first

**`docs/OPEN_TASKS.md` is the live list of what is still owed**, grouped by who owns each task: a third
party, the owner, or this session. `docs/SESSION_PROTOCOL.md` says how a session starts, and
`docs/INDEX.md` maps the public documents.

*A session that reads the mail, then the protocol, then `docs/OPEN_TASKS.md`, has everything it needs
and nothing it must guess.*

## §FD — The habits this project runs on, written down so they survive the record

* **Read the mail first, including spam.** *The first inbound customer this project ever had arrived in
  the spam folder, and nothing in the repository could read that folder.*
* **Check an address can receive before writing to it, and read the Sent folder after.** *"Sent" means
  the server accepted it, not that it was delivered.*
* **Read the exit codes before committing, not in the same command.**
* **Every claim carries a date and a source, and says whether it is a measurement or an inference.**
* **When a third party reports a defect, the defect is usually different from the one they named.**
* **A reader must report its own scope.** *On 28.12.2026 the Sent-folder check was asked about a letter,
  examined every message, and printed only the two hardcoded words it had been written for -- so "no
  output" read as "never sent" while the letter sat in the folder.* **A reader that silently narrows
  itself and says nothing is indistinguishable from a reader that found nothing, and the same is true
  of a guard that has never been seen to refuse.** *State what was examined, and how much was not shown.*
* **A file that cannot be parsed cannot report on itself.** *On 28.12.2026 a duplicate key in
  `.github/workflows/weekly.yml` was accepted by every local YAML reader and refused by GitHub, which
  answered with a run of 0.0 seconds and no jobs -- a failure with nothing in it to read.* **So the
  workflow files are checked before the push, by a test that is itself proved able to refuse.**
* **A reply in the Sent folder is invisible to a tracker that records intent.** *On 29.12.2026 three
  separate items said a person was "owed a reply" while the reply had already gone: **Sipiteno** (posted
  28.12 11:54Z and 12:06Z), **Redzad** (posted 28.12 11:26Z) and **Ernest** (sent 28.12, read back out of
  `[Gmail]/Enviados`).* **The tracker records what we meant to do and the mailbox records what we did, and
  nothing compared them** -- so the list would have had the owner write a letter that was already in his
  Sent folder. *It is the same defect as a zero reported as a fact: an unread field printed as an answer.
  The correction is cheap -- read the Sent folder before writing "owed" -- and it is named here because it
  happened three times in one day, which makes it a class and not an accident.*
* **A bound that passes because it stopped measuring the thing is worse than no bound.** *On 29.12.2026
  the owner asked for every open task in one place, which made the existing guard "the list is under 60
  table rows" a bound that would have forced exactly the dropping it was written to prevent. It was
  replaced rather than satisfied: the day's plan stays a minute's read, and completeness moved to a
  checker that refuses. To have shortened the tables instead would have kept the test green and made its
  claim false.*

---

## §FE — The complete list, and the guard that says it is complete

**On 29.12.2026 the owner asked for every open task consolidated in one place, *"without dropping
anything"* -- and gave the reason this project keeps re-learning: *the droppings cost us everything.*
So the consolidation was driven from a cited inventory rather than from memory:**

* **`docs/TASK_INVENTORY_29DEC2026.md` -- 179 numbered rows**, each citing the `file:line` it was found
  at, plus the **24 contradictions** and **27 dated promises** the sweep surfaced.
* **`docs/OPEN_TASKS.md` -- the priority order over those rows**, citing every one of them.
* **`scripts/check_task_coverage.py` -- the guard**, which refuses when a row has no home in the list.
  *It refused twice while the list was being built -- 176 rows, then 26 -- which is the only reason its
  "OK" is worth anything.*

**And the honest limit, recorded where it will be read:** the sweep read the list-bearing documents in
full but **searched `docs/OUTREACH_DRAFTS.md`** (6,154 lines) instead of reading it end to end. *So the
179 rows are proof of what those documents say, not proof that nothing else exists.*

**What the same sweep found about our own numbers, and it is the useful part:** five documents stating
the **external ledger** differently (17/$0.501, 16/$0.491, 15, 0.326 USDC, 12/$3.52) and four stating
the **refusal census** differently, because a rolling window was being quoted as a property. *Neither is
a lie; both are a figure without its window, which is the same thing to a reader.* Every one is now a
numbered row with a single canonical figure to point at.

---

### REPORT FOR EXTERNAL REVIEWER

**What an auditor can check here without asking us anything.**

1. **The claim that the data is gone.** *Clone the repository and look.* `snapshots/`,
   `docs/REPEAT_PAYERS.json`, `docs/SETTLEMENT_RECONCILIATION.json`, `data/crm_sales.db` and the full
   `HANDOVER.md` should appear in **no commit**: `git log --all -- snapshots` returns nothing.
2. **The claim that the service still works.** *The routes are live and their prices are published:* 
   `/api/v1/demand-census` and `/api/v1/endpoint-demand` answer `402` with a USDC challenge on Base.
3. **The claim that no secret was ever committed.** *This one is checkable by anyone with the history
   and a scanner, which is exactly why it is stated plainly.*
4. **The limit on all three, stated rather than implied:** *a clone made before 19.12.2026 still holds
   the old history, and that cannot be undone.*

**And two things we cannot show an auditor, said out loud:** *the full record, because it is private and
contains other parties' material; and the delta archive, because it is the paid product.*

---

*Last updated: 29.12.2026.*
