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

*Last updated: 28.12.2026.*
