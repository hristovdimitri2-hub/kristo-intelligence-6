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

**THE CHECK:** *after every send, run `scripts/check_sent_folder.py`.* **It LISTS the folder rather than
searching it, which is why it works.** *And a zero result from a `TO` search never means "not sent" — it means
the search is wrong until proven otherwise.*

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
