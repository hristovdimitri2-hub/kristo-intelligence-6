# The two-agent protocol — the repository is the bus, not the chat

**Written 19.12.2026 because the handover was costing more than the work.** *Every task travelled twice: written
into a file, pasted into a chat, read, acted on, reported into a chat, pasted back, read again. **Two copies of
every fact, two chances to lose one, and a bill for both.***

**The rule below removes the copies. Nothing is pasted between sessions again.**

---

## 1. The rule

```
the planning session   writes tasks into   docs/TASKS_SESSION_<n>.md
the working session    reads that file     directly — nothing is pasted to it
the working session    writes its report   into docs/SESSION_REPORT_<n>.md
the planning session   reads that file     directly — nothing is pasted back
```

**No prompt to paste. No report to paste. No summary of a summary.**

**And the letters are sent by the working session itself**, with `scripts/send_draft.py --section <TAG> --to
<address> --send`, once the planning session has written the section into `docs/OUTREACH_DRAFTS.md`. *That is
already proven: twenty-eight messages are in the Sent folder and five of the eight recipients replied.*

---

## 2. Why the chat was the wrong bus

**Three costs, all measured this week:**

* **Tokens.** *Every handover paid for the same facts twice, in two contexts.*
* **Loss.** *A report pasted into a chat is a summary of a file, and the file is what the next session needs.
  **One handover arrived with a letter missing** because the summary did not mention it.*
* **Scatter.** *With two conversations holding half the thread each, neither could see the whole — and the
  thing that suffered was the work, not the tokens.*

**And one benefit the chat never had:** *a file has a date and a commit, so a session can tell whether it is
reading the current state or a remembered one.* **Three external audits failed on exactly that.**

---

## 3. What each side owns

**The planning session owns judgement.** *What matters, what the rules are, what a number means, what to say to
a third party, and which task comes first.* **It writes tasks, not instructions to paste.**

**The working session owns execution.** *Running the checks, reading the mail, sending the letters, writing the
code, and reporting what it measured.* **It reads the task file and does not wait to be told twice.**

**Neither owns the chat.** *If a fact matters, it is in a file, and if it is not in a file it did not happen.*

---

## 4. What a task file must contain

* **The task, in the imperative.** *Not "we should consider" — "do this".*
* **Why it matters**, in one sentence, *so the working session can tell when the reason has changed.*
* **A definition of done** — *and where possible, the number that decides it.*
* **The number it is expected to move**, so a failure to move is visible rather than argued about.
* **What is explicitly NOT in scope**, *because two projects this week waited on a list that did not say.*

## 5. What a report file must contain

* **What changed, per file**, with the commit.
* **What was measured**, with the measurement.
* **What was promised to a third party** and whether it was delivered.
* **What failed**, including anything the checks caught rather than the author.
* **And the mail**, because this project's own record says the mailbox knew about a red branch before the
  session did.

**Never "all green" without the counts.** *A check that has never been seen to refuse is not a guard, and a
green light with no number is the same.*

---

## 5a. Claim the work before you do it — the bus carries effort too, not only facts

**Added 19.12.2026, after two sessions did the same work twice in one day without knowing.**

* The correction to Pharos was drafted as section `CA` — and another session had already written a
  `CA`. **`send_draft.py` refused, which is how it was caught.**
* A sample-and-licence package was prepared while the other session was **sending it**. *Nothing
  caught that one.*

> **An instrument that catches a collision of IDENTITY does not catch a collision of EFFORT.** *A
> section code is an identity; "I am writing the Pharos reply" is effort.* **One is checked in code
> and the other had nowhere to be said.**

**So this is where it is said:**

```
python scripts/claim_work.py --take "what you are about to do" --as <session>
python scripts/claim_work.py --list          # read this before starting anything not obviously yours
python scripts/claim_work.py --done "what you did"
```

**It is a noticeboard, not a lock.** *Two sessions should be able to work in parallel — the failure was
never parallelism, it was silence.* **The one thing it refuses is taking a claim another session took
less than four hours ago**, because *by the time you discover the other session is doing it, the work
is already half done twice.* **Four hours because an abandoned claim that blocks work forever is worse
than no claim at all.**

---

## 6. The durable memory is the repository, not any conversation**`HANDOVER.md` is the record; `docs/OPEN_TASKS.md` is the short list of what is open; the numbered
`docs/TASKS_SESSION_<n>.md` files are the work in flight; `docs/OUTREACH_DRAFTS.md` is every letter and its
status.**

**A conversation is disposable.** *This one began with an automatic compaction of everything before it, and
nothing that mattered was lost — because it was already written down.* **That is the test to apply to any fact
before trusting it to memory: if the chat vanished now, would this survive?**
