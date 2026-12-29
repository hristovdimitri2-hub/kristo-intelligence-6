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
* **A needle matched inside the very word that names another cause.** *On 29.12.2026 a buyer signing
  exactly the window we publish was refused with "authorization window too long … (maxTimeoutSeconds)",
  and the message we returned led with "the facilitator did not settle this in time. Retry the same
  signed authorization; it is idempotent." The needle `timeout` was matched inside `maxTimeoutSeconds`,
  so the window cause was reported as the facilitator cause -- **and the advice was not merely wrong but
  unfollowable, because the same signature keeps the same window.** Causes are matched on word
  boundaries now, and a test asserts both directions: the window refusal must not claim a timeout, and a
  real timeout must still find its message.*
* **A limit the publisher cannot honour is not a limit; it is a coin flip with a number on it.** *The
  same day, the same route: the 402 publishes `maxTimeoutSeconds: 60`, and a client signing
  `validBefore = its clock + 60` is checked against OUR clock. Our test host's clock runs 0.40 seconds
  ahead of the service's, so the published window was refused twice out of two and the same code signing
  55 seconds was served. **The published term was unusable as published, and nothing anywhere said by
  how much.** The checker now accepts the published window plus a named clock-skew allowance, and a test
  removes the allowance to prove the allowance is what admits the buyer.*
* **Two documents can both be "the licence", and then a party does not know what it holds.** *On
  29.12.2026, preparing the Pharos package, `PHAROS_PACKAGE.md` §1 and outreach section §CD each carried a
  one-paragraph licence and they granted different rights -- one internal use and its agents, the other
  commercial use inside the licensee's own product. **Only §CD was ever sent, so the wider grant is the
  one that governs**; the unsent draft was withdrawn rather than left beside it. *A licence is stated
  once; the second copy is the defect.**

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

## §FF — The sample that was promised, and the two defects that producing it found

**On 29.12.2026 the Pharos sample stopped being a description and became a measurement.**
`docs/PHAROS_SAMPLE.json` holds **one real paid call**: `/api/v1/since` at $0.005, paid from our own
buyer wallet to our own receiver, on Base --

* **the body, byte for byte**, with `sha256 e6ae28ff…fd66` recomputed from the stored string before the
  artifact was written, so the digest in the file is a check rather than a claim;
* **the settlement**: tx `0xf7dedbd9…88f1`, block 76798784, status 1, and the EIP-3009
  `AuthorizationUsed` nonce `0xfdd9f1cb…74f0` -- *the field that distinguishes a payment from a transfer,
  which is why it travels beside the hash*;
* **the challenge it was paid against**, including the price, the `payTo` and `maxTimeoutSeconds`.

**The ten days it was late were our own arithmetic, not bad luck.** `PHAROS_PACKAGE.md` named
`/api/v1/signal` at **$0.01**; the buyer and gas wallets together held **$0.008807**, so the route the
package specified could not have been sampled at all without moving money out of the published `payTo`
receiver. *The route was changed to the one the package's own arithmetic is about, at half the price, and
the package now says why.*

**And producing it found two defects, both on the money path, both fixed the same day.** *The first is
the clock skew and the second is the needle collision; both are named in §FD, because both are classes
rather than incidents.* **What made them findable was being the buyer:** a seller cannot see a window it
never had to sign. *`tests/test_the_published_window_is_usable.py` holds seven tests, and one of them
deletes the fix to prove the others are measuring it.*

**Both fixes were then verified ON THE LIVE SERVICE, after the deploy and before the sentence claiming
them was sent.** *`docs/PHAROS_SAMPLE.json` asked for a 60-second window — exactly what the challenge
publishes — and on 29.12 at 13:47Z the service admitted it: the refusal that came back was about the
buyer's balance and no longer about the window, and its message led with the balance rather than with a
facilitator timeout.* **So the two claims are measurements and not intentions** — *and the check was free,
because a window that is refused is refused before settlement, so a correct fix costs nothing to confirm
and a wrong one costs nothing either.*

**The dependency that remains, stated rather than implied:** the sample proves the rail moved **our own
money to our own receiver.** *It proves nothing about demand, and the artifact says so in a field called
`what_this_does_not_prove` that travels with it.* **The one measure is unchanged: one payment from an
address that is not ours, for something expensive, by 20.01.2027.**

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
