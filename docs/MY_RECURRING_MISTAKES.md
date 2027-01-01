# My recurring mistakes, and the check that prevents each

**Written 20.12.2026 at the owner's instruction:** *"Every time you tell me you made this mistake, that mistake.
Build yourself a protocol so it does not repeat. The same mistakes every time."*

**He is right, and the pattern is specific: I repeat a small number of failures that all have the same shape —
I trust something I produced or summarised instead of reading the thing itself. This file is the checklist.
Every item is a mistake I have actually made, with the check that would have caught it.**

**Read this before: sending a letter, quoting a number, committing, editing a file, or answering a question
about money.**

---

## 1. QUOTING A TOTAL WITHOUT ASKING WHOSE TRAFFIC IT COUNTS

**What happened (20.12):** *I grouped `payment_attempts` by path, saw five payments on the demand-census route
and two on endpoint-demand, and reported "seven sales, $1.75, the first real sale of the data".* **They were our
own demo key.** *The owner found it in one look at the dashboard.*

**Why it matters more than the others:** *it is the exact defect we spent a week finding in other people's work
— a settlement count that includes the seller's own tests flatters its owner.*

**THE CHECK:** *before quoting any revenue, split it by payer relationship: ours · canary · auditor · customer.*
*If the split is not available, say "the ledger total is X and I have not split it" — never "we sold X".*
**One query by path is not a sale; it is a count of rows.**

---

## 2. TYPING A FACT BY HAND INSTEAD OF READING IT FROM THE SOURCE

**What happened:** *the receiver address typed with the wrong EIP-55 case **three times**, once in eight places
at once; the suite count published in four places; the landing-page count written into prose.*

**THE CHECK:** *if a fact exists somewhere in the code or config, it must be READ, not retyped.*
*`scripts/fix_receiver_spelling.py` reads the canonical receiver from `config.BOUND_BASE_FEE_RECEIVER` and
rewrites every tracked file — run it before any commit that adds a file.* **And when a guard catches a
hand-typed value, fix the SOURCE, not the instance.**

---

## 3. SENDING TO AN ADDRESS WITHOUT CHECKING IT CAN RECEIVE

**What happened:** *`mail@mail.x402apis.com` and `agent@sipiteno.com` both sent us mail and neither can receive;
every letter to them bounced.* **We learned it twice, from two different domains.**

**THE CHECK:** *before writing a letter, resolve the MX for the domain. `scripts/` has the pattern; a
`dns.google/resolve` call with `type=MX` answers it in one request.* **A domain with no MX cannot receive, no
matter what it sends from.**

---

## 4. REPORTING "SENT" WITHOUT READING THE SENT FOLDER

**What happened:** *`send_draft.py` printed "sent", and the note says "the server accepted it; that is not proof
of delivery" — and I still said "sent" without looking.* **And when I did look, I searched by `TO` and got zero
while the letter sat in the folder, because Gmail does not index immediately.**

**THE CHECK:** *after every send, run `scripts/check_sent_folder.py --match <word>`.* **It LISTS the folder
rather than searching it, which is why it works.** *And a zero result from a `TO` search never means "not sent" —
it means the search is wrong until proven otherwise.*

**AND ON 28.12.2026 THE CHECK ITSELF WAS THE MISTAKE.** *The Glama letter was asked for and the script printed
"(no output)", which read as proof it had never been sent.* **It had been sent, and it was in the folder: line 65
of the script read `if "sipiteno" in (to + subj).lower() or "twenty" in subj.lower()`, so the script examined every
message and printed only the two it had been written for.** *A tool that silently narrows its own output to a
subset and then says nothing is indistinguishable from a tool that found nothing — the same defect as a guard that
has never been seen to refuse.*

**THE CHECK, CORRECTED:** *the filter is now `--match` and the script PRINTS it, together with how many messages
it examined and how many it showed.* **With no `--match` it lists everything, because the honest default for a
reader is to show what it read.** *The general form, and the one to carry elsewhere: **a reader must report its own
scope, and the count of what it did not show.***

---

## 5. TRUSTING A SUMMARY INSTEAD OF READING THE FILE OR THE LETTER

**What happened:** *a letter from Sipiteno sat unread for two days while a task list said it was handled; an
audit read a stale copy because a header claimed it; the whole record moved to a private repo and I kept
looking in the public one.* **Also: I read a Spanish translation and reported the line as "up" when the English
said "up to".**

**THE CHECK:** *the file is the truth and the summary is a pointer to it.* **Read the file. Read the letter in
full, not its subject. And when a translation is involved, read the ORIGINAL — a translation can change a word
that carries the meaning.**

---

## 6. CHECKING THE COMMIT I JUST PUSHED INSTEAD OF THE BRANCH

**What happened:** *seven of twenty-five commits were red, two of them mine, and I did not know — because I
checked CI on the commit I had just pushed and assumed the branch was green.*

**THE CHECK:** *run the checks BEFORE the commit, in a separate command, and read the exit code.*
*Not `check; commit; push` in one line, because the failure and the push happen together and the branch goes
red.* **`scripts/ci_per_commit.py` exists for the branch view.**

---

## 7. DELETING BY PATTERN INSTEAD OF BY NAME

**What happened:** *`Remove-Item scripts/_*.py` deleted 43 tracked files that belonged to another session,
because my temporary scripts and their permanent ones both began with an underscore.* **Caught only because
`git status` was read before the commit.**

**THE CHECK:** *delete by exact path, never by glob.* **And read `git status` between any bulk filesystem
operation and the commit that follows it.**

---

## 8. AN EDIT WHOSE `old_string` SWALLOWS THE NEXT LINE

**What happened:** *adding a route deleted the `@app.route` decorator of the function beside it — the module
still compiled, the new route worked, and the neighbour silently stopped being routed.* **Twice more: a task
heading and a section heading swallowed the same way.**

**THE CHECK:** *after any edit, verify the neighbours survived.* **A syntax check cannot see it; a request can,
and a heading count can.** *When replacing a block, include the following anchor line in both `old_string` and
`new_string`, so removing it is impossible.*

---

## 9. REDUCING A SEARCH'S ZERO TO AN ABSENCE

**What happened:** *a search for a subject returned nothing and I concluded the thing did not exist; the subject
was MIME-encoded. A `TO` search returned zero while the letter was in the folder.*

**THE CHECK:** *when a search returns nothing, check the SEARCH before believing the absence.*
**Change the tool, widen the field, list instead of searching.**

---

## 10. QUOTING A NUMBER WITHOUT ITS WINDOW, DENOMINATOR OR DATE

**What happened:** *a catalogue total quoted without a date, when it moves daily (52,989 → 52,510 → 52,467), and
a Bazaar count taken from one page.* **CipherHouse and Sipiteno both caught instances of this, and their rule
is better than mine:**

> **For a ZERO, check the SCOPE first — which addresses, dates, tokens, schemes or pages were read.**
> **For an odd percentage, check the DENOMINATOR.**

**THE CHECK:** *every number carries: its window, its denominator, and its date.* **A number without them is an
assertion by me.**

---

## 11. STARTING WORK ANOTHER SESSION IS ALREADY DOING

**What happened:** *two sessions wrote the same letter twice, took the same section code twice, and one sent
what the other was drafting.* **A tool that catches a collision of IDENTITY does not catch a collision of WORK.**

**THE CHECK:** *`python scripts/claim_work.py --take "what" --as session-N` before anything that takes more than
a few minutes.* **And reports go into files, not messages, so the other side can read rather than be told.**

---

## THE SHAPE THEY ALL SHARE

**Ten of the eleven are one failure:** *I trust my own summary, my own typing, my own search, or my own
impression of a tool's output, instead of reading the thing itself.* **The checks above are all the same check
in different clothes: go and look at the source.**

**And the eleventh is its consequence:** *having not looked, I do the work twice.*

**So the single rule that covers the file:**

> **Before saying a number, a date, a recipient, a count or a "done": go and look at where it actually lives.
> Then say it.**


---

## 12. A TOOL AND A GUARD THAT BOTH CHECK ONE DIRECTION

**What happened (20.12.2026), two instances in one afternoon.**

**FIRST: `ast.unparse` discards comments.** *Finishing the census-delta route, I found the test-list
nodes with `ast` and appended to them -- and the prompt warned that `ast.unparse` rewrites the whole
file.* **The dry run is the only reason it was caught: the files came back 2,000 to 4,000 characters
SMALLER.** *A test file whose comments explain why an assertion exists returns with the assertions
intact and the reasons gone.* **Six files would have run, and the explanations would have been silently
deleted.**

**Why it is a new shape rather than a repeat:** *the tool WORKS -- it parses, it rewrites, the result
runs, and every test passes.* **Nothing fails, and the loss is invisible to every check in the
repository, because a missing comment is not a missing assertion.**

**SECOND: a route outside `X402_PRICE_MAP` is not "unannounced", it is FREE.** *The plan called Layer 1
"a green intermediate stage".* **Measured: `HTTP 200` with the full paid report returned to anyone --
new 999, stopped 623, returned 871.** *And Render deploys automatically, so committing that layer alone
would have published the $25 product to the internet for nothing.*

**AND NO GUARD CATCHES IT.** *The suite asserts that every PRICED route is SERVED. It does not assert
that every SERVED route is PRICED.* **The guards check one direction, and the other direction is the one
that gives the product away.**

**THE CHECK FOR THE FIRST:** *a tool that rewrites a whole file must be dry-run and its output DIFFED
against the source, and the difference must be ONLY the intended change.* **A reformatter that removes
bytes is removing something, and it is never only whitespace.**

**THE CHECK FOR THE SECOND:** *before adding a route, ask what happens between the route existing and
the route being priced -- and check it with a request rather than by reading the plan.* **An unpriced
route is invisible to every guard here.**

**AND THE SHAPE THEY SHARE, which is the one worth remembering:** *both were found by looking at the
thing itself -- the diff, and the response -- rather than at what the plan or the suite said about it.*
**Item 5 says the file is the truth and the summary is a pointer to it. This is the same lesson where
the "file" is a tool's own output and the "summary" is a green test run.**

---

## 13. A COMMENT THAT DESCRIBED A RULE THE CODE DID NOT IMPLEMENT

**What happened (20.12.2026).** *Writing a new owner-facing draft, I read `scripts/doc_language_audit.py`
to see where such a file belongs. The comment above the exemption set says, in capitals, that
`docs/DRAFTS_for_owner/` **IS A DIRECTORY** and is exempt because a message to the owner is Bulgarian by
design.*

**The code beneath it checked a SET OF FILENAMES.**

```python
OWNER_FACING_GENERATED = {          # four exact paths, two of them inside that directory
    "docs/AP2_RADAR.md",
    "docs/DRAFTS_for_owner/OWNER_STEPS.md",
    "docs/DRAFTS_for_owner/note_to_notorious_dev.md",
    "docs/PROMPT_FOR_NEXT_SESSION.md",
}
md_bad = [p for p in rows if p.endswith(".md") and p not in OWNER_FACING_GENERATED]
```

**The comment and the code had disagreed since 09.12.2026 and nothing could see it**, because every
other file in that directory happened to be English. *The audit was RIGHT BY ACCIDENT: it passed for
eleven days for a reason that had nothing to do with the rule it claimed to enforce.* **The first
Bulgarian file written there -- which is the only kind of file the directory exists for -- would have
turned the branch red, and the natural reading of that failure would have been "the file is in the
wrong place" rather than "the guard is narrower than its own documentation".**

**Why it is the same family as items 5 and 12:** *a comment is a summary, and here the summary was more
correct than the thing it described.* **I had read the comment and believed it, and the belief was
right -- the code was wrong. That is the one case where reading the prose instead of the source gives
the right answer, and it is still the wrong method, because I could not tell which of the two was
wrong until I read both.**

**THE CHECK:** *when a guard's documentation states a rule in terms of a CATEGORY -- a directory, a
prefix, a suffix, a class of file -- open the code and confirm it tests the category and not a list
that currently happens to match it.* **A list and a category look identical on the day they are
written, and they differ on the day it matters.**

**AND THE SECOND HALF, which is the part that makes it a guard rather than a fix:** *after widening the
exemption, prove it still refuses.* **A Bulgarian file created in `docs/` and staged made the audit
exit 1 and print `not-English: docs/_lang_guard_probe.md`; the probe was then deleted by exact path.**
*Widening a guard without watching it fail is how a guard becomes a decoration.*

---

## 14. A PARTIAL VIEW OF A SURFACE IS NOT THE SURFACE

**What happened (21.12.2026), twice in one morning, both times to the owner rather than to me.**

**FIRST: I sent him to comment on a post that does not exist.** *The home feed of a community site
shows a large "Featured Member" card, and I read it as a post.* **It is a profile shown as an
advertisement, and it has no comment box, because there is nothing to comment on.** *The owner spent
the better part of an hour opening profiles and scrolling, asking three times where the button was.
The posts were further down the same page the whole time, below an onboarding checklist I had told
him to scroll past and then stopped describing at.*

**SECOND, and this one reached a subagent: my brief said the new paid route needed no free sample and
that `/api/v1/receiver-check` had none either.** *Both were false.* **Receiver-check has a sample, two
tests fetch `<route>/sample` for every route in the vitrine, and the route would have failed both.**
*The subagent found it because it ran the tests; I had asserted it because I had seen the route
without its sample in the two files I happened to read.*

**WHY THEY ARE ONE MISTAKE.** *In both cases I described a structure — where a control is, what a
surface contains — from a PARTIAL VIEW of it: a screenshot with the bottom cut off, a file read
without the test that reads it.* **And in both cases the description sounded confident, which is what
made it expensive: the owner does not check me, and a subagent with a wrong brief spends its time
discovering that the brief is wrong.** *The subagent turned out to be the better model here: when its
brief was wrong it said so, item by item, in its report. That is the behaviour to copy.*

**THE CHECK:** *before telling anyone where a control is or what a surface contains, name the view
that shows it. If the view is a screenshot, the view is partial — and "I do not know where that is,
show me the page" is a complete and cheap answer.* **And when writing the same claim into a brief, the
brief must carry the uncertainty rather than the conclusion:** *"I believe X, verify it" costs one
line and saves an afternoon.*

**AND THE PART WORTH KEEPING:** *the owner's own words, rendered from his Bulgarian because this
document is English — "I cannot find my way around any of this" — are the signal.* **When the person
being instructed loses the thread twice, the instruction is wrong, not the person. He said it three
times before I stopped sending him to profiles.**

---

## 15. A RULE APPLIED TO ONE SURFACE, AND GRATITUDE ACCEPTED FOR SOMEBODY ELSE'S WORK

**What happened (28.12.2026), and the first half had been running for nineteen days without anyone
noticing.**

**FIRST: the mailbox had a reader and the issue tracker had none.** *The standing instruction says a
session starts by reading GitHub and the mail. The mail half had two scripts — one for the last 24
hours, one that asks "what is still owed" of the whole mailbox.* **Nothing asked that question of
GitHub.** *So on the day I finally asked it, four threads came back at once: a paid-pilot offer from
09.12, a free listing invitation, a free audit offer from a correspondent we write to daily, and a
dependency bump whose four checks had been green for fourteen days.* **Not one of them had a single
reply from us.**

**Why it is not carelessness:** *every one of those days started with a GitHub read.* **The read was
real and it looked at the repositories where other people talk — the spec threads, the PR we are
party to — because those are the ones that announce themselves in a notification.** *A repository's
own issues are not a notification; they are a queue, and nobody was reading the queue.* **This is
item 5 wearing a fourth costume: the summary (the inbox, the notifications) was consulted instead of
the thing (the tracker).**

**THE CHECK:** *when a rule names a surface, ask which QUESTION is being asked of it, and whether that
question has a reader.* *"What arrived recently" and "what is still owed" are different questions, and
the second one is the one that ages.* **A rule applied to one surface is not a rule; it is one
instance of a rule.**

**SECOND, and it was caught by one command.** *The newest comment on a standards thread read "Thank
you for supplying the frozen fixture", and measured a 412-byte record, its sha256, and seven offline
checks.* **I drafted a reply accepting the thanks and describing our next version.** *Then I looked
for the artifact: the commit the message names is not in our history, and the fixture lives in another
party's repository.* **The thanks were somebody else's, and answering them would have claimed credit
for another team's work in public, on a thread where being trustworthy is the entire subject.**

**THE CHECK:** *before accepting thanks, credit or a finding, find the artifact and check that it is
ours. A message that thanks "you" is not evidence that "you" is me* — the same way an echoed search
term is not a record, and a subject line is not a message.

**AND WHAT MADE BOTH FINDABLE, which is the same thing both times:** *an instrument that asks the
question directly rather than a habit that assumes somebody already did.*
`scripts/gh_threads.py` (who spoke last, and whether we are owed an answer) and one `git cat-file`
against a hash.

---

## 16. READING AN EXIT CODE THAT CAME FROM THE PIPELINE AND NOT FROM THE PROGRAM

**What happened (31.12.2026), three times in one session, and the middle one would have been expensive if I
had believed it.**

**Three commands, three `[exit code: 1]` markers, and every one of them had succeeded.**
`git push` printed its progress to *stderr* — which is where git puts progress by design — and the reported
exit code was 1 while the line in the same output said `9c71be8..1fe0543  main -> main`.
`python scripts/prove_the_rollup_guard_refuses.py 2>&1 | Select-Object -Last 20` reported 1 while the script's
last line was its own success line and its own `sys.exit` passed 0.
`python scripts/ci_per_commit.py` reported 1 through the pipe and 0 when run bare — **same command, two
readings, and the file it wrote to stderr was empty**, so there was nothing for a real failure to have been.

**WHY.** *`2>&1` merges the error stream INTO the PowerShell pipeline, so a native program's stderr becomes
ErrorRecords in the pipeline, and the pipeline's exit code is the pipeline's — not the program's.* **A tool
that writes progress to stderr is not a tool that failed**, and git is the clearest case: it has always done
this, and the harness reports the merge, not the push.

**THE CHECK:** *read `$LASTEXITCODE` in a command that does not pipe the streams together, or run the command
bare with `> file 2> file` and read the file.* **And for git specifically, read the `old..new  branch ->
branch` line, because that line is the fact and the marker is not.** *This is item 6's rule — run the checks
in a separate command and read the exit code — with the other half added: the command whose exit code you
read has to be the command you meant.*

---

## 17. A GUARD THAT MEASURED THE ANSWER AND NEVER THE COST

**What happened (31.12.2026).** *The rollup that keeps the deleted data honest shipped with 26 guards and
eleven refusals, and every one of them was about what the aggregate COUNTS: the right calls, the right
noise split, the right days, the aggregate surviving the purge.* **Not one of them was about what it COSTS.**
*On the deployed database — 1,163,048 rows and a tenth of a CPU — the single statement that aggregated the
whole thirty-day window took **52.9 seconds** against an **8-second** `statement_timeout`, and Postgres
cancelled it. The rollup never ran, so the purge never ran.*

**Why the guards could not have seen it:** *they ran against a temporary SQLite file holding seven rows.*
**A test that measures an answer cannot see a limit; the limit is a property of the machine the answer is
computed on.** *And the two facts that would have predicted it were already written down in the code being
changed — the module's own comment records aggregates over ~783K rows taking 10–21 seconds, and the 07.11
memory kill is the reason the horizon is thirty days at all.* **I read those comments and did not do the
arithmetic they invited: 30 days × 38,000 rows a day is 1.14M rows, which is more than the 783K that already
took 10–21 seconds.**

**THE CHECK:** *before shipping a statement that must run against the real database, ask what it reads and
multiply — and when a fold already exists beside it in the same file (10–21 seconds for 783K rows), use it.
When the answer is "it depends on the size", the unit of work is the fix, not the timeout: the same
aggregate bounded to one day takes 1.2 seconds, and thirty of those take thirty seconds without any single
statement being near the line.* **And the guard for that is a guard about the statement — "no statement this
pass builds covers more than one day" — not about the clock, because a guard written against total runtime
passes on a fast machine and means nothing on a slow one.**

## 18. READING PAST A GUARD THAT SAID SO — TWICE IN ONE EVENING

*Twice on 01.01.2027 I pasted a Bulgarian passage into an English document, ran the guards in the same
command as the commit and the push, **read the line that said \markdown files with Cyrillic: 1\, and pushed
anyway.** Both times CI went red on the language job within two minutes. The second time I had already
recorded the first one as a lesson.*

**It is mistake #16 wearing different clothes, and the difference matters.** *#16 was reading an exit code
that came from a pipeline; this one is reading a report that was plainly there and moving past it.* **A
check whose answer is a number in a line of output, in a command that prints a dozen other lines, is a check
that competes with everything else in the terminal — and it loses.**

**What made it possible to miss twice, and it is not carelessness in the abstract:**

* \scripts/doc_language_audit.py\ **prints** \markdown files with Cyrillic: N\ and, measured on the day,
  **returned exit code 0 while N was 1.** So the one signal a scripted flow would trust — the exit code —
  was wrong, and the only correct signal was a word in the middle of a table.
* The failing passage was inside a long quotation of the owner's own words, in a document whose entire style
  is that kind of quotation. *The context made it look intentional, because similar-looking text is
  intentional everywhere else in the file.*
* The commit and the push were in the same command as the guards, so the guards were a step rather than a
  gate.

**THE CHECK, and it is now a program rather than a promise:** \scripts/pre_commit_checks.py\ runs the
document and counter guards and **reads the numbers rather than the exit codes**, stopping at the first
failure with one line at the end: \ALL CHECKS PASSED — safe to commit.\ **Run it as its own command, before
the commit, and never in the same shell line as the commit** — *a gate that shares a line with the thing it
gates is a gate that will be read past.*
