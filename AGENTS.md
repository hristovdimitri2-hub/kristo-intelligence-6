# Standing instructions for this repository

These are read at the start of every session that works in this checkout. They are not
documentation; they are rules about how work here is done.

## 0. Name the competing explanation, and measure before you speak

**The owner's instruction, 02.12.2026, and it comes first because it is the rule the other
rules were failing to enforce:**

> *"Before you give an answer about anything, work out a tactic. Thesis, antithesis,
> synthesis — that is it. Why do you send it when you are not sure? This cannot go on,
> going from mistake to mistake, sending answers without working out exactly what is
> happening."*

**So every diagnosis, every number and every outgoing letter passes this gate first:**

1. **Thesis.** State the claim in one sentence.
2. **Antithesis.** State what would have to be true for it to be WRONG — the strongest
   competing explanation, not a weak one.
3. **Synthesis.** Name the measurement that decides between them, **and take it.** The
   answer is not written, and nothing is sent to anyone, until that measurement exists.

**A diagnosis with no antithesis is a guess wearing the clothes of a finding.** The
failures this rule exists for, all on one day:

* **A default read instead of the configured value** — `PG_LOCK_WAIT_SECONDS` is 15 in the
  code and was 2 on the service; the fix was briefly made worse before it was read back.
* **A note read instead of the specification** — `accepts` and `accepted` were taken as two
  names for one field, and they are fields of two different messages.
* **A count taken by position instead of by association** — the labels beside four drafts
  were matched to blocks by index, and the first block was a table.
* **A letter sent on an unverified cause** — a third party was told a 120-second worker
  timeout was losing his paid responses, when the code carries a 20-second budget and the
  real cause was an endpoint that answers `eth_getLogs` at no range at all.

**The last one is the expensive kind: it cost a counterparty's trust rather than an hour.**
Two corollaries follow, and they are absolute:

* **Read the whole thing before answering.** A subject line is not a message, a page is not
  a catalogue, a comment is not a file. **A partial read is not a read**, and answering from
  one is how a wrong answer gets sent with confidence.
* **When a value exists in two places, read the one that is SET.** A declaration, a default,
  a comment and a summary are all claims about a value; the value is what the running system
  returns.
* **EVERY FIGURE IN AN OUTGOING LETTER MUST BE REPRODUCIBLE FROM THIS REPOSITORY, and a claim
  that is not measured must be labelled as unverified in the letter itself.** Recorded
  03.12.2026: a reply to Plainsight (a competitor selling x402 demand data) went out in the
  owner's name saying our conversion is **0.047%**. Measured afterwards against every
  candidate denominator in the same window — 1,116,216 requests, 294,039 challenges, 434,202
  requests on paid routes, 15 external settlements — the real figure is **0.0013% to 0.0051%**.
  The number was wrong by a factor of ten, in the direction that flatters us, in front of the
  one audience that checks arithmetic. A correction was sent unprompted the same day.
  **The mailbox is shared**, so a figure cannot be checked by remembering who wrote it: check
  it. And if a claim was a reading rather than a count, say so in the sentence that makes it.
  **AND THAT 434,202 HAS SINCE BEEN RE-DERIVED, WHICH IS THE SAME LESSON AGAIN (09.12.2026):**
  the "paid routes" in it included **`/mcp`**, whose status-200 responses are JSON-RPC handshakes —
  so **99.85% of the "delivered" figure built on it was protocol answers, not deliveries**. The
  chargeable set is the eight canonical paths plus the five aliases: **260,613 requests, 125
  deliveries**. See `HANDOVER.md` §GJ and `docs/SCOREBOARD.md`; the numbers quoted above are kept
  because they are what was argued at the time, not because they are still the denominators.

## 1. `docs/OPEN_TASKS.md` is the list, and every report ends with it

`HANDOVER.md` is the record of what happened. `docs/NEXT_ACTIONS.md` is the full work
list, and it is long. **`docs/OPEN_TASKS.md` is what is still owed**, and it is the only
one that has to be current.

**Every report to the owner ends with the open tasks**, in Bulgarian, grouped the way
that file groups them: waiting on a third party, the owner's own, dated, and open
questions with no owner.

The reason is his, and it is worth quoting because it is the whole point:

> *"Some­times we start several tasks and then get tangled and I cannot finish them.
> The tasks that remain should stay in your memory and you should always remind me
> what they are, so they do not simply get forgotten."*

**So a report that does not end with the list is an incomplete report**, however much
work it describes. And **the list is rebuilt from the current state rather than
appended to** — a task that is done is removed, not marked, because a list that grows
is a list nobody reads.

## 2. Before saying a task is done, read the live surface

Recorded here because it has been wrong often enough to be a rule. The corollaries this
project has earned:

* **A truncated list is not evidence of absence.** Say what fraction of the whole a
  list is, in the same breath as the list — and the order matters too, because a tenth
  of a list grouped by provider is not a tenth of the list.
* **A partial read is a partial read whatever the container.** A 24-hour mailbox window
  is a sample of a mailbox the same way a contiguous page is a sample of a catalogue.
  Look for **human threads with no reply from us**, regardless of age.
* **A value copied by hand is a value that will diverge.** Read it from where it lives.
  EIP-55 exists so a mistyped address is detectable, and writing one in the wrong case
  removes that protection for every reader who copies it onward.
* **A limit is a number, and a draft has to be checked against it.** Two thousand
  characters is a limit; a 2,164-character message is not a message.
* **An unsent draft has the value of no draft.**
* **BEFORE WRITING "WANTS NOTHING", LOOK FOR THE THREE THINGS THAT MEAN IT DOES.** Recorded
  07.12.2026 after the owner read a letter and had to correct the report: Joey's reply was
  summarised as *"wants nothing"* while it contained **four measured defects and two
  conditional commitments** — `/api/v1/verify-seller` at ~12 s, and its own verdict admitting
  its window was read only partly so its totals are a minimum; `/api/bot-status` serving a
  heartbeat five hours old; `/api/sales` counting charged-and-401 calls as sales and turning a
  24-hour request into 6 by a row cap; `/api/v1/whaleflow` labelling flash-loan legs as whale
  moves. **And he had already offered to re-test two of them once fixed.**

  So a correspondent asks for something if their message contains **any** of:

  1. **a number with a unit** — seconds, cents, a count, a percentage. Somebody measured
     something, and a measurement in a letter is a finding handed over;
  2. **a named defect, route, endpoint or field** — *"the heartbeat was hours old"* is an
     instruction whether or not it is phrased as one;
  3. **a conditional commitment** — *"once you fix X, I will re-test Y"*. **That is a gate the
     other party has agreed to open, and the cheapest possible exit from a task.**

  *"Wants nothing" is a claim about the whole message, so it needs the whole message read* —
  the same rule this file applies to every figure, pointed at somebody else's words instead of
  our own numbers. **And the failure is asymmetric: a letter wrongly called important costs a
  minute, and one wrongly called empty costs the relationship.**
* **WHEN YOU SAY A LETTER IS SENT, READ THE MAILBOX AND CHECK IT ARRIVED — AND LET THE SENDER
  DO THE CHECKING.** The owner's standing instruction, recorded 07.12.2026 after he found a
  bounce in his own inbox that the session had reported as delivered: *a reply went to
  `support@obols.net`, the server answered `554 5.7.1 Relay access denied`, and the report said
  "sent".* **The tool printed "check it back before believing it arrived" and the line was
  ignored — which means the tool was not strong enough, and it now polls for a delivery failure
  naming the recipient and exits 3.** *A warning a human has to act on, printed by a tool that
  could have acted itself, is a warning that will be skipped.* Two corollaries worth keeping:

  1. **A bounce hides inside the thread of the letter that failed, wearing our own subject.**
     `inbox_digest` classified by thread sender and thread subject, so it reported
     **`BOUNCES: 0`** while the failure sat in the inbox. It reads the message's own `From` now.
  2. **Check the ADDRESS against the one the correspondent writes from**, not the one in their
     signature block — `studio@netlobo.com` worked where `support@obols.net` refused relay.

  **This rule lives here rather than in `HANDOVER.md` because an external reviewer looked for it
  on 08.12.2026 and could not find it: a standing instruction that costs a bounced letter must
  have a home a session actually reads.**

## 3. Language

**Reports to the owner are Bulgarian. Every committed document is English**, and
`scripts/doc_language_audit.py` is the guard. **Run it and gate on its exit code** —
`Select-Object -Last N` can hide the one line that names an offender, which is how a
red check was pushed once already.

## 4. A document is not a safe change

Recorded 03.12.2026, after the third red push of that week and the first one that stayed red for
four hours:

**This repository has tests that pin documents.** Rewriting `docs/OPEN_TASKS.md` into an ordered
list dropped the label-window row (`06.12 · 12.12 · 29.12`) — three dates that fire whether or not
anyone remembers them. It was committed as `8eca9a1` and pushed as "only docs". CI went red at
14:58Z, it was found by hand at 19:00Z, and the fix is `43a8580`.

> It is only a document" is false here.

| what pins a document | the test |
|---|---|
| the dated rows in `docs/OPEN_TASKS.md` | `tests/test_open_tasks_file.py` |
| every open task still being *in* `docs/OPEN_TASKS.md` | `scripts/check_task_coverage.py`, exercised by `tests/test_the_consolidated_list_cannot_drop_a_task.py` |
| the derived numbers in `docs/INDEX.md` | `tests/test_index_is_not_stale.py` |
| the suite size in `README.md` and `/validation` | `tests/test_visibility_seo.py` |
| English, in every committed document | `scripts/doc_language_audit.py` |

**And the 29.12.2026 rebuild is the second time this lesson was applied on purpose.** The list was
rebuilt from a cited inventory of **179 rows** (`docs/TASK_INVENTORY_29DEC2026.md`), every row is cited
back in the list as `→ #N`, and the checker refuses when one is missing — *rather than trusting that a
careful rewrite kept them all, which is what `8eca9a1` was.* **The other half of that rebuild: the
"short enough to read in a minute" bound moved from the whole file to the day's plan**, because a file
holding every task cannot also be short, and shortening it to satisfy the old bound would have done the
dropping the owner forbade. *A bound that passes because it stopped measuring the thing is worse than no
bound.*

**So the rule is: push only after the gates are green ON THE COMMIT YOU ARE PUSHING.** The gates are
**every job in `.github/workflows/ci.yml`**, and the local form of all five is:

```
python scripts/doc_language_audit.py          # Document language (English)
python scripts/bump_suite_count.py --check    # Test suite, the count half
python -m pytest -q                           # Test suite, THE FULL SUITE
python scripts/remeasure_labels.py --check    # Dated claims are inside their own window
python scripts/check_census_snapshot.py       # Dated claims, the other half
# and always, because it scans the filesystem rather than the diff:
docker run --rm -v "$PWD:/repo" -w /repo ghcr.io/gitleaks/gitleaks:latest \
    detect --no-git --redact --verbose --exit-code 1
```

**AND THE LOCAL SECRET SCAN REPORTS FIVE FINDINGS THAT ARE NOT DEFECTS — measured 09.12.2026, and
this paragraph exists so nobody spends another seven minutes on them.** `--no-git` scans the WHOLE
filesystem, so it sees the two credential stores that are **gitignored on purpose**: `secrets/`
(4 findings — the receiver key, the gas key, the CDP secret, the GitLab feed token) and `.env`
(1 — the SMTP password). **Every one of them is a credential we are supposed to hold locally, and
none of them is tracked.** Measured: `git ls-files secrets` is empty and `git check-ignore` resolves
`secrets/` to `.gitignore:53`.

**Two consequences, and the second is the one that matters.** The full-scan exit code is therefore
**always 1 on this machine**, which is how a red gate turns into background noise — *and a scan
everyone has learned to ignore is worse than no scan, because it launders the finding that counts.*
So the check that answers the actual question is **the tracked tree**, and it is also 150× faster
(4 seconds against 6m41s, 10 MB against 169 MB):

```
# what CI scans, and what a commit can actually leak — 4s
git ls-files -z | ... copy to a temp dir, then:
gitleaks detect --no-git --source <temp-dir> --redact --exit-code 1
```

Measured on the change this note was written with: **the tracked tree is clean (`no leaks found`)**,
and the four `secrets/` findings plus the one in `.env` are the whole of the full-scan total.

**THE `dated` JOB WAS MISSING FROM THIS LIST FOR A DAY, AND IT WAS RED FOR A DAY.** On 06.12.2026
`remeasure_labels.py --check` failed because a behavioural label's 7-day window expired that
morning — a real dated claim gone stale — and nothing had run the check locally because this list
did not name it. **A gate that is not in the list is not a gate**, and the list is worth something
only if it is the whole of CI rather than the parts that were convenient.

## 4b. There is a SECOND pipeline, and its status cannot be read

**AND IT NOW RUNS ON A SCHEDULE, BECAUSE ITS MINUTES ARE A MEASURED COST.** Measured 09.12.2026:
the namespace `kristo-group` — the parent of the `kristo-group3` subgroup this project mirrors into —
had **99 of 400 compute minutes left (25%)**, and GitLab's own notice says that when they are gone
*"no new jobs or pipelines will run in that namespace"*. **The job is where they went:** apt installs
`nodejs` and `git`, then `requirements-dev.txt`, then the whole suite — **8 to 13 minutes a run, on
every push, because the job had no `rules:`.** Twenty-nine commits landed in the two days before the
warning. **The minutes are the owner's, and the spend was not visible to the session that caused it.**

**Two things made the per-push run indefensible rather than merely expensive.** Its status **cannot be
read** (above), so it produced no signal anybody could act on; and it **duplicates GitHub's suite**,
because the `nodejs` install exists only so that nine tests do not skip — and GitHub's runner already
has node. **So the job now carries `rules:` for `schedule`, `web` and `merge_request_event` only.**

**AND THE CADENCE IS WEEKLY, NOT NIGHTLY — the first version of this paragraph said "nightly" before
the arithmetic was done, which is the same defect it was written to record.** 99 minutes ÷ 8–13
minutes a run is **7 to 12 runs, not 30**: a nightly schedule is 30 runs a month and would spend
**75% or more of what is left** in one month, to re-run a suite that GitHub has already run. A weekly
schedule is **4 or 5 runs, about 40 to 65 minutes**, and it still catches what the second environment
exists to catch. The value of a second pipeline is that a *different environment* runs the same
suite; a weekly run captures that as well as a per-push run does, at roughly one seventieth of the
minutes. **The push-time gate is GitHub CI, whose result can actually be read.**

**`.gitlab-ci.yml` is a real gate, on a different machine.** It mirrors this repository to
`gitlab.com/kristo-group3/kristo-intelligence-6` and runs the suite in `python:3.12-slim` — a
slimmer image than GitHub's runner, so it is the one that would catch an
environment-specific failure. It installs `node` and `git` explicitly and **asserts both**,
because a missing runtime makes nine tests *skip* rather than fail and "a missing NAME looks
exactly like a missing runtime".

What it runs is only `pytest -ra --junitxml=report.xml` — **no language audit, no suite-count
check, no dated checks, no secret scan.** So the local form is already covered by the five
commands above.

**What is NOT covered is reading it.** Measured 06.12.2026:

| attempt | result |
|---|---|
| `GET /api/v4/projects/kristo-group3%2Fkristo-intelligence-6/pipelines` | **401** with the stored token |
| `GET /-/pipelines.atom?feed_token=…` | **403** |
| `GET /-/commits/main.atom?feed_token=…` | 200 — so the mirror IS current |
| the GitLab notification email | the only channel that works |

**`secrets/gitlab_feed_token.txt` is a FEED token, not an API token** — good for the commits
feed and nothing else. So the second pipeline can be *watched* through email and not *queried*,
and **a gate whose status can only be learned from a message that fires on a transition is a
gate that is believed rather than read.** Recorded rather than fixed: the remedy is an API
token with `read_api`, which is the owner's to create.

**AND `secrets/github_token.txt` IS A FINE-GRAINED TOKEN THAT CANNOT POST OUTSIDE THIS REPOSITORY —
measured 10.12.2026.** It authenticates correctly (`GET /user` → `hristovdimitri2-hub`) and has
admin/push on `kristo-intelligence-6`, and **`POST` of a comment to a public repository the owner does
not own returns `403 Resource not accessible by personal access token`.** *That is a rule of
fine-grained tokens, not a misconfiguration: they act only on repositories their owner controls.* **So
for the ecosystem threads — `#4127`, `#4367`, `punkpeye/awesome-mcp-servers#13219` — the routes are the
owner pasting the text, a classic token with `public_repo`, or the Composio GitHub connection, which
acts as his account.** *(The token was found appended to `secrets/gitlab_feed_token.txt` on line 2 —
the exact mix-up this section warns about, arriving from the other direction — and was split into its
own file on the owner's instruction, with both values hashed before and after to prove neither
changed.)*

**AND ON 11.12.2026 A SECOND TOKEN MADE THIRD-PARTY REPLIES POSSIBLE, so the file now holds two lines
and each has a job.** `secrets/github_token.txt`:

* **line 1 — fine-grained (`github_pat_…`)**: acts only inside repositories the owner controls.
* **line 2 — classic (`ghp_…`) with `public_repo`**: **the one that answers repositories we do not own.**

**Verified rather than assumed:** the classic token posted a comment to `x402-foundation/x402#4508`
(**HTTP 201**, comment `7628767482`, read back from the API at 1385 characters and authored by
`hristovdimitri2-hub`). *Until then every third-party reply was a draft waiting for the owner to paste it,
and one question on our own PR sat unanswered for a day for exactly that reason.* **Use line 2 outside our
repository; never print either value; and the token is the owner's to revoke.**

**Its last notification was `Fixed pipeline for main | 4125bca`, status success** — and no
failure has been notified since, including on the commits that followed. That is evidence, not
proof, and the difference is why this section exists.

**AND A SUBSET IS NOT A SUBSTITUTE FOR THE SUITE — this is the fourth red-push lesson and the
worst one.** On 04.12.2026 **nine consecutive commits went out with CI red** while the author ran
only the three document checks above and reported them green. Both causes were invisible to the
subset:

* **`gitleaks` failed on the commit that FIXED the redactor**, because the test written for the fix
  used the **production RPC key** as its fixture. **The credential was published in a public
  repository**, and the only thing that caught it was the secret scan — on the commit *after*,
  which is why nine reds went unnoticed for hours. **The remedy for a published key is rotation,
  not deletion:** a public repository's history is public, and removing the line does not
  un-publish it.
* **The published suite count drifted by exactly the six tests of a new file** — CI collected 1838
  while the four published sites said 1832. One number in four places, one of them stale, which is
  the defect this file already describes twice.

**A green subset is not a green tree.** If the full suite has not been run on the commit being
pushed, say so in the report rather than implying it passed.

**An exit code that is printed and not acted on is not a gate**, and neither is a suite that was run
on a different commit, or on a moving tree, or on a machine too busy to schedule it. If a gate could
not be run, say so in the report rather than implying it passed.

## 5. The owner's list of things not to touch without asking

Prices, `payTo`, the receiver address, commission, the 402 envelope, `secrets/`,
`config.py`, `.env`. The RPC URL is a credential and is never printed. Creating a new
credential in his name is his step, not this session's.
