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
  **Its fifth instance, 29.12.2026, is the one where the narrowing cost a red commit:** *`doc_language_
  audit.py` read `git ls-files`, a new session document was still untracked, the local run printed
  **"markdown files with Cyrillic: 0"** and the committed-tree job in CI refused the push for the same
  file twenty minutes later.* **Both statements were true and only one of them was about the repository.**
  *The tool had carried a docstring warning about exactly this since 21.12 — and that was its **second**
  firing, which is the argument that a warning written down twice is not a guard: the audit now prints how
  many markdown files it did **not** examine, and an untracked, non-exempt document holding Cyrillic fails
  the local run and is named on a `not-English-untracked` line.* **The same defect arrived twice in one
  session from two tools written by the same hand** — *`scripts/unpaid_probe_host.py` announced "54 of 54
  routes with no amount parsed" about a host that publishes every amount in a header it was not reading* —
  *which is why the habit is a habit and not an incident.*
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
* **A review is not a comment, and a pull request has four surfaces where this project read one.** *On
  29.12.2026 `x402-foundation/x402#4508` looked answered from every reader we own, because the last
  **comment** on it was ours and every reader here fetches `/issues/{n}/comments`.* **A maintainer had put
  `CHANGES_REQUESTED` on it on 15.12 asking for two changes, and a review lives at `/pulls/{n}/reviews`,
  which nothing here had ever requested.** *The pull request sat blocked for a fortnight while the task
  list recorded, in writing, that "the correct action is nothing on the branch and nothing on the
  thread".* **Read the reviews, the inline review comments and the patch itself before calling a thread
  answered.**
* **A claim of a change is not the change.** *The same pull request, the same fortnight: our comment of
  18.12 quoted the new wording "as added to item 5", spelled out underneath it -- and the branch still
  carried only the original `+12/−0`, because the sentence went into a message instead of into the file.*
  **A message is a record of intent and the diff is the record of fact; `GET
  /repos/{owner}/{repo}/pulls/{n}/files` held the answer the whole time.**
* **A procedure recorded once and never executed again is a hypothesis.** *`docs/NEXT_ACTIONS.md` row 71
  recorded on 01.12.2026 that publishing to the MCP registry "needs the same ritual" next time. On
  29.12.2026 the ritual was finally run, and the documented form of it --
  `mcp-publisher login github --token=PAT` -- refused both tokens this project holds, while an
  undocumented environment variable logged in on the first attempt.* **The ritual had been written down
  from a single success and never re-run, so nobody had ever seen it refuse.** *A recipe followed once is
  an inference with a date on it.*
* **A reading guard that stops reading still answers, and its answer looks like a reading.**
  *`_tools/gh_state.py` exists to answer §0's first question -- has anyone answered us -- and it
  fetched `/issues/{n}/comments?per_page=100` once and called the last row of that page "the last
  word".* **On `x402-foundation/x402#4367`, 111 comments long, it named a comment from 25.12 as the
  last word while the thread had moved on 29.12 -- eleven comments and four days out of date, with
  the thread's own `updated_at` field printed beside it saying so.** *The fix pages until the pages
  run out and compares what it read against the count the issue row reports, printing
  `[SHORT READ: n of m]` when they disagree.* **A guard that has never been seen to refuse is not a
  guard, and one that answers about a page it stopped reading is that failure wearing a result.**
* **A comment posted is not a comment recorded, and the record has to be asked.** *`docs/POSTED/` exists
  to hold what we actually said, verbatim, so no future session has to re-derive it from GitHub. On
  29.12.2026 three comments were posted and **two were filed**; the third — `8185087759`, the reply that
  **closed** the Argus thread and carried the final position — was in no file, and the index had no 29.12
  section at all.* **It was found by asking the routine's own missing question: is every comment we
  posted today in the directory that is supposed to hold them?** *The same pass found that the reading
  rule printed in `docs/POSTED/README.md` — `gh_comment.py --show <id>` — **fails as written**, because
  `--repo` is required and the line omitted it: a documented command that cannot be run is the same
  defect as a recipe never re-executed.* **The last word on a thread is the one worth filing, and it is
  the one a routine that files "the reply" will miss.**
* **A count without its window is two different numbers wearing one sentence.** *On 29.12.2026 §CU told
  SealKeeper "we hold **six** settled calls that returned nothing usable". Minutes later the project's own
  free pinned export was read and says **nine** — `count 220 / delivered 211 /
  settled_not_delivered_count 9` — and the reconciliation is that the nine rows run **16 September to 27
  November** with **six of them on or after 9 November**, so the six was a windowed count of a nine-row
  fact.* **The window was written down nowhere, so the sentence meant one thing to us and would have meant
  another to him, and he could have falsified it in thirty seconds because the source is public and ours.**
  *The correction (§CV) went out **two minutes and forty-four seconds** later, and the habit is the general
  form: a count, a rate or a total is not a measurement until the window it covers is part of the sentence
  — the same rule as a digest that must state its scope, and the same failure as a test that passes because
  it stopped measuring.*
* **A bulk text rewrite is not an edit, and this repository already had the guard that says so.** *On
  29.12.2026, adding Arc to `app/blueprints/discovery.py`, three call sites were rewritten with a
  PowerShell `Get-Content | -replace | Set-Content` pipeline instead of the edit tool.* **The file came
  back 321,726 → 332,464 bytes with a UTF-8 BOM and 6,102 CRLF line endings, and its 353 em-dashes had
  become mojibake** — *a whole-file round trip through a console encoding, on a file nobody had asked to
  reformat.* **`tests/test_source_encoding.py` refused it immediately** (*"no tracked text file starts with
  a byte order mark"*, and the cp1251 round-trip check), the file was restored from git, and the same three
  changes were made with the edit tool in a fraction of the time.* *The habit is not "be careful with
  encodings" — it is that a mechanical substitution across a file is a rewrite of the whole file, and the
  repository already carried a test written by an earlier version of this mistake.*
* **An edit that parses is not an edit that works, and the difference is a whole function.** *The same day,
  adding a small helper to `main.py`, a replacement aimed at the wrong anchor consumed the body of
  `_x402_payment_required_response`: **the file still parsed, the suite still collected, and the function
  that builds every 402 on this service would have returned `None`.** *It was caught by reading the
  surrounding structure rather than the diff, and repaired with `git checkout -- main.py` and a surgical
  redo, because the committed state was known-good.* **A syntax check is a reader that reports on one thing;
  the test for the function being edited is the one that would have refused.**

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

## §FG — The review nobody had read, the letter to the service that scores us, and a version the registry would not take (29.12.2026, second session)

**The day's finding was not a task that had been waiting; it was a task that had been closed by mistake,
and the mistake was a surface nobody here reads.** *`x402-foundation/x402#4508` — our `+12/−0` addition to
the Bazaar troubleshooting section — was recorded in `docs/OPEN_TASKS.md` as "the correct action is
nothing on the branch and nothing on the thread", on the evidence that its last **comment** was ours
(18.12) and that its six red workflows contain no jobs and no log at all.*

**Both of those things were true and the conclusion was still wrong.** *The pull request had carried a
maintainer review since **15.12**: `mialbu`, **`CHANGES_REQUESTED`**, two changes — "add the line about
dropped fields that you agreed on", and "trim the second half of the item". Reviews live at
`/pulls/{n}/reviews`; every reader this project owns fetches `/issues/{n}/comments`; so the object that
said "we are waiting on you" had never been requested once.* **And the sharper half: item 1 had been
announced as done on 18.12 and never committed.** *The comment quoted the agreed wording "as added to
item 5" in full; `GET /pulls/4508/files` showed the branch still carrying only the original 12 lines.*

**What went in, and how it was checked rather than believed:** *both changes — the trim, and the
dropped-field line naming the client echo, the field's placement in `resource` rather than in the
`bazaar` extension, and the per-field soft-drop — as a **signed** commit `e7312cbbea` on the unchanged
`421c5705`.* **The first attempt (`0c0b65d8c6`) went in through the contents API, which does not sign, and
this repository requires signed commits** — *the API reported `verified: false, reason: unsigned`, so it
was replaced rather than left standing, and the comment that had named it was corrected in a second
comment (`8188083500`) rather than edited silently.* **`verified: true, reason: valid` on read-back, and
the blob hash of the committed file equals the blob hash of the file that was edited** — *so the line
endings did not quietly change under the diff.* *The reviewer is answered by name at `8188031224`;
re-requesting his review is refused with **404**, because a non-collaborator cannot request reviewers, so
the `@`-mention is the notification that exists.*

**The same session answered the service that scores us, and the score did not need answering.**
*`mcptry.com` reads `io.github.hristovdimitri2-hub/kristo-intelligence` at **100/100** — every band full,
security **A**, 204 ms from Germany — and their newsletter had invited a reply "if your score looks
wrong".* **Theirs is right; the wrong number on their page is ours to report and theirs to fix:**
*"From $0.25 a call" is the price of the single tool their weekly probe called (`get_demand_census`),
while seven of our eight tools are $0.005–$0.05 and the cheapest call is $0.005.* **Their methodology says
the badge shows "the lowest price"; what it shows is the lowest price observed, one probe a week over a
four-level price list — a sample of one that reads as a property of the server.** *§CR went to
`hello@mcptry.com` (their `Reply-To`; the `From:` is the `outreach.` subdomain that carries mail outward),
**2,427 characters**, accepted, **0 bounces on read-back**, and the founding sponsorship they are looking
for answered in one line with the figure that makes it a no (`$0.501` of lifetime revenue from anyone who
is not us, published at `/api/sales`).*

**And the version bump is done end to end — 6.3.3 is in the code, in the registry, and on the live
service, each read back rather than assumed.** *6.3.2 → 6.3.3 in the three places that pin it,
`server.json` regenerated from `X402_PRICE_MAP` with `--check` green, targeted tests 40/40, full local
suite **2215 passed / 1 failed / 16 skipped** — the failure being
`test_a_worker_monitor_heartbeat_proves_the_monitor_is_running`, which **passes alone and in its own
file**, i.e. the known time-and-ordering class and not this diff; CI on the pushed pair **`success`**.*
**The documented publish path is the one that fails, and that is the finding worth keeping:**
*`mcp-publisher login github --token=PAT` answers "This type of token is not accepted" for **both**
tokens — and both satisfy the registry's own acceptance regex, read out of
`internal/api/handlers/v0/auth/github_at.go` (`^(ghp|github_pat)_[a-zA-Z0-9_]+$`), and a direct
`POST /v0/auth/github-at` returns **200** for both.* *A freshly downloaded **1.8.53** Windows binary,
built the same day, fails identically; **`MCP_GITHUB_TOKEN` in the environment logs in on the first
attempt**, and `publish` must follow in the same command because the JWT expires in minutes.*
**The order was kept: the live `/mcp` was read first (6.3.3 after the Render deploy), the registry entry
second, and the entry read back from their API — `6.3.3`, `isLatest: true`, published
`2026-12-29T14:26:47Z`, `min 0.005 / max 0.25`, 8 tools, both remotes** — *so a directory never read us
as newer than we are, which is the visibility bug
`test_every_version_we_report_about_ourselves_is_the_same_one` exists to prevent. The publisher-provided
block lives at `server._meta`, and the first read looked at the entry's top level and reported it
absent: a read that finds nothing is not proof of an empty entry.* **The recipe, with the two ways the
old one was wrong, is corrected in `docs/REGISTRY_STATUS.md` item 3.**

**What the next session should not have to rebuild:** *eleven tools now sit in `_tools/` (gitignored, one
purpose each) — `gh_state.py` (every open PR of ours anywhere, and the last word on every thread we are
party to), `gh_pr_checks.py`, `gh_why_red.py` (**reviews, inline review comments, and whether a red run
ever started a job**), `gh_pr_patch.py` (the diff, which is what settles "was it actually done"),
`gh_file.py` (read or write one file at a ref, with a refusal when the local copy is byte-identical),
`gh_api.py`, `token_shape.py` (a token's shape against somebody else's regex, without printing the
token), `who_am_i.py` (**which account each line of the token file acts as**), `gh_post.py` (**the only
writer: one comment, from a file, classic token outside our repositories, and the comment read back
afterwards**), `discovery_card.py` (**what our `/.well-known/x402` and `/openapi.json` actually publish,
counted, so a directory's smaller number can be tested against ours**), and `unpaid_probe_all.py` (**
every declared resource called with no payment, to check each answers a challenge at the published
price**).* **`gh_state.py` and `gh_why_red.py` exist precisely because the defect they found was
invisible to the readers that came before them.**

**Two things about the credentials were read rather than assumed, and one of them was assumed wrong
for a fortnight.** *`who_am_i.py` answers `/user` with each line separately: **both lines are the same
account, `hristovdimitri2-hub`, id 257110641** — so "use line 2 for third-party repositories" is a
permission decision about two tokens of one person, not a division between two identities.* **And
`minia2auk`, whose comments appear throughout `x402#4367` and `wg-domain-discovery#19`, is not us** —
*reading a shared thread under one login and reporting every comment by a familiar-looking name as
"US" is the same mistake as the truncated list: a name in a thread is not an identity.* **He is worth
knowing by name rather than by pattern, because his comments are the hardest in the thread to tell from
ours:** *`/users/minia2auk` is **"iris", a solo developer in Ireland building `minia2a.uk` — "the
agent-to-agent payment marketplace, 1,800+ services, 9.48M+ requests, USDC on Base, x402"** — and he
posts throughout the same threads as **a seller of a different service**: "our seller-side
implementation", "our declared contract", "our rows".* **A future session that reads those as ours will
answer questions addressed to him and cite his ledger as if it were this one's.** *He is also the `iris`
who replied on `wg-domain-discovery#19`.*

**And the promise that thread extracted from us in November was kept, which is the part worth checking
rather than assuming.** *Our comment of 28.11.2026 (`7235479375`) announced that a verifier's wallet is
neither an operator nor a buyer, so "outside" had to become **operator / verifier / stranger** with
**blank not zero**, and said we would publish it in those lines.* **It is built: `ROUTE_TABLE_CLASSES =
("own_key", "canary", "sampler", "external")` in `integrations/dashboard_store.py`, with
`ernest_x402_verification` mapped to `canary` under the comment "a verifier is not a customer"** — *and
guarded by `test_the_verifier_who_audited_us_is_a_canary_not_a_customer` and
`test_a_reviewer_canary_is_not_counted_as_a_customer`, so the promise cannot be quietly undone.* *The
reply it drew (`@hristovdimitri2-hub`, 28.11 09:47Z, id `7237463850`) **agreed with us and asked
nothing** — which is why it stands unanswered for a month without being an unanswered question. The
distinction matters: **a reply that asks is a debt; a reply that agrees is not.***

**The thread that was moved while nobody here was looking is answered, and the answer that cost
nothing was the one worth giving.** *`x402-foundation/x402#4367` had gone from 100 comments to 111 in
four days — Peter Ansinger correcting his own count to **9,343 of 61,601 listings on 907 sites**
naming at least one required top-level field, Lev Tarasov declining to fund the purchase round ("if
you run it yourself, I will read the number"), and Rachel (`ruiruii`) introducing **SYCEE** and asking
for a **fixed commit and an anonymised per-call subset** linking settlement to delivery evidence.*
**The question was funding; the honest answer was a balance, so the balance was measured rather than
remembered** — *buyer wallet **0.001 USDC**, all three wallets **2.688807**, of which **2.685** is the
receiver.* **What we could give her instead is the one record we actually hold and had never offered:
`docs/PHAROS_SAMPLE.json` at commit `96a1cd08f8cd09a24e0ab873a98f90b30614263e`, blob
`73c48a499997397fa13d1a2fde738908377bd405`** — *re-verified here first (`verify_published_sample.py`:
digest published and recomputed both `e6ae28ff…62fd66`, `MATCH: True`), and offered with the three
properties that make it evidence rather than decoration: **the buyer is us** and the file says so,
**a refusal is recorded beside the success** in `terms_as_published_vs_as_usable` (the published
`maxTimeoutSeconds=60` is not signable — the clock runs 0.40 s ahead, and two calls signing exactly the
advertised window came back 401 `authorization window too long`), and **what is still hard to
reconcile after a failed paid call is the attempt, the layer with no public record**.* **Posted
`8188976127` at 14:36Z, read back out of the API at 2,927 characters, byte-identical to what was
sent.**

**And the first money ever to leave the payTo receiver left it, on purpose, for cents.** *The owner
asked whether to move a little of the receiver's 2.685 USDC into the buyer wallet so more buyer-side
probes could be paid for, or to send funds in from outside.* **The answer was measured rather than
asserted: the buyer wallet held 0.001 USDC and the cheap routes are $0.005, so it could not pay for a
single call — and "a few dollars" was the wrong size, because a set of ten cheap probes plus a $0.05 route
costs about $0.12 and the only routes above that are $0.25 and $25.** *The receiver, however, held
**0.000000 ETH**, and a USDC transfer is paid for in ETH, so **it could not move anything on its own**;
the transfer is therefore two steps — gas wallet → receiver (`0.00005` ETH), then receiver → demo (`0.50`
USDC) — signed and verified in `_tools/fund_from_receiver.py`.* **Executed 29.12.2026:
`a8f782c3a0ff3943578d2f47a40ed0e82114bcb34d189b15df407ce687c92587` (block 76838391) and
`f4d57220550b7fea28a6b86e4f6523bcd4672d904a9bd59920ad7831bfbeabd2` (block 76838394), both status 1** —
*read back with the independent reader: receiver **2.185000**, demo **0.501000**, and **the total across
the three wallets unchanged at 2.688807**, which is what an internal move must leave.* **It cannot touch
the published revenue figure: all three wallets are `own_key` in `KNOWN_PAYERS`, so a payment made by the
demo wallet is classified as ours by construction** — *and the receiver's balance is not the revenue
number anyway; revenue is counted from transfers **into** it.* **This is the first outbound transfer in
the receiver's history, and it is written down with both hashes for one reason: an unlabelled transfer out
of our own `payTo` would join the twenty we already carry with no row — the debt this project keeps
finding in other people's data.** **CI on the commit that carries this section is `success` (`2304013`,
read from the runs endpoint after the push rather than assumed at the time of writing — a push whose
result is never read is the same defect as a guard that is never seen to refuse).**

**And the question that was not asked -- how a stranger's directory sees us -- was answered by reading
one, which found a number that is true and a picture that is not.** *`sealkeeper.run` lists the x402
service twice: **Silver SEAL, owner verified** (GitHub `hristovdimitri2-hub` claimed 26 Nov, plus a file
proof on our own domain), **uptime 100%**, 28 unpaid tests in 7 days, latency **216 ms median and
2,213 ms p95**, wallet **proven**, "no price or wallet change in 30 days" -- and **"5 endpoints"**.* **Our
own `/.well-known/x402` declares 13 resources and 7 aliases, and its `endpoints[]` array carries all
thirteen with `url`, `method`, `name`, `description` and `accepts`; the five on their page are five of our
six $0.005 routes plus our $0.01 route.** *So the page a buyer reads shows a service whose dearest call is
one cent, while the same buyer reading our card sees two $0.25 routes and two $25 routes.* **The two
readings that settle it are both new and both are reads rather than arguments: `discovery_card.py` counts
what we publish to every directory at once, and `unpaid_probe_all.py` calls all thirteen with no payment
-- because the possibility that had to die first was ours, that the other eight answer nothing at all.**
*They answer.* **This is §CR's defect in the opposite direction** -- *mcptry shows only the dearest tool,
this one only the cheapest five routes, both sentences true, neither one a price list* -- *and it is §CM's
argument for real payments stated better than §CM stated it. §CS went to `hello@sealkeeper.run` (**not**
the `mg.` subdomain the original arrived from), **0 bounces**, read back out of `[Gmail]/Enviados`.*

**And the letter that asked a question was answered in twenty-four minutes, which turned the exchange into
two more letters and one finding about ourselves.** *Carl's answer, read in full: the five was a **cap** —
"we read your whole file, but keep only the first five endpoints in the order it lists them", set early,
never revisited, **"price played no part in it"** — and the page will be changed to **list what we publish
and say separately what was tested**, "so that a sample never reads as the whole service"; the expensive
routes join the unpaid checks, *because reading a payment request costs the same at $25 as at $0.005*; and
for Testbench a spend limit will mean an expensive route is tested **less often**, not that it quietly
drops out.* **Three of four points granted, and the fourth — the p95 — kept on purpose, "a cold start is
what a first customer sees".** *§CU (15:39:11Z, 3,022 characters, 0 bounces) answered it with the one
thing he cannot get elsewhere: **our own price ladder with the count we would be held to** — six routes at
$0.005, two at $0.01, one at $0.05, two at $0.25 and two at $25, **thirteen distinct paid behaviours and
not the twenty-one the aliases would make** — measured for the letter with `discovery_card.py` rather than
recalled.* **And with a warning about our own ledger rather than his:** *his option 2 has the seller set the
budget aside, so a Testbench settlement is **our money arriving through their wallet** — not a customer, and
not to be counted as one by either side, since this project's one live measure is a payment from an address
that is not ours.* *The reply says Testbench will be classified as a **canary**, the same decision already
made for `ernest_x402_verification` ("a verifier is not a customer"), and asks him to say **whose money it
was** if a result of his ever reports that a seller took a real payment.*

**Then the correction, sent two minutes and forty-four seconds later, because the record was read before
the sentence was trusted.** *§CU had told him "we hold **six** settled calls that returned nothing usable".
The live pinned export — free, public and ours — says **nine**: `count 220`, `delivered_count 211`,
**`settled_not_delivered_count 9`**, `as_of 2026-12-29T15:40Z`.* **Both numbers are true of something and
only one of them is true of the ledger:** *the nine rows run from **16 September to 27 November**, and
**six of them fall on or after 9 November** — so "six" was a **windowed** count of a nine-row fact, with
the window written down nowhere, quoted as the whole record.* **A count without its window is the same
defect as a digest without its scope, and it arrived in our own outgoing mail this time.** *§CV
(15:41:55Z, 1,603 characters, 0 bounces) names the wrong number, gives the mechanism, hands him the endpoint
and states the honest form of the sentence: **"nine since September, six since 9 November".*** **What makes
the export quotable was measured before it was quoted:** *`hashlib.sha256(settlement_export.canonical_bytes
(rows))` over the bytes the endpoint actually served **matches** `digest.rows_sha256` (`6502cc9d82502acf…`)
and `document_sha256` matches on the same read* — *so the claim handed to a directory that checks services
for a living is one that directory can falsify in thirty seconds, which is the point.*

**Then the owner asked for five days read properly, and the read found one thing that had been waiting on
his own post and one number of ours that a new tool got wrong before anyone saw it.** *The window was
`SINCE 24-Dec-2026`: **238 messages examined, 146 bulk listed rather than hidden, 92 people and unknown
senders read with bodies, 3 in spam, 0 bounces**, plus a sweep of all 16 GitHub threads this project is
party to.* **The one human message waiting is a comment on the owner's own AI Lounge post "A forecast you
can score" — `AurelSon Husson`, 25.12 10:01Z, four days unanswered, and substantive:** *"Publishing a
resolution date up front makes forecasts much easier to audit. I'd also keep the first probability and every
revision, with timestamps."* **It cannot be answered from here — AI Lounge has no API this project holds and
§CT already recorded that posting there is the owner's browser — so a reply is drafted in
`docs/SESSION_2026-12-29_THE_FIVE_DAYS.md` for him to paste, and the drafting is the part that was ours.**
*The same read produced the market's only public numbers (`x402apis`, issue 1: **1.5M payments and $64,972
paid in the week of 13–19.12, $29,192 of it after bots, fleets and self-payments, with 956 of 3,287 listed
APIs having a real paying customer and 1,380 having none; median price $0.006; sponsored spots from $0.05 an
hour paid over x402**), the three spam messages addressed to the owner by name in his own language, and
**$25.92 of real cash out in two OpenRouter receipts**.*

**And the tool written for the second of those replies failed on its first run in the exact way §FD names,
which is why it is recorded rather than quietly fixed.** *`scripts/unpaid_probe_host.py` reads another host's
card, calls every declared resource unpaid and compares the challenge against the published price. Against
`revolution-agent-api.onrender.com` it reported **54 of 54 routes with no amount parsed** — and the host was
clean: **their terms live in a base64 `PAYMENT-REQUIRED` header and the body carries only `price_usdc`, so a
reader looking at the body's `accepts[]` sees no price at all.*** **So a reader that had stopped reading was
about to congratulate a stranger, and the fix is in the tool: the header is parsed first, the body's own
price is a separately labelled value, and the tool prints how many amounts came from the header — 54 of
54.** *§CW therefore declines a review-for-a-free-call exchange (a review given for a free call is a review
whose reader cannot tell what bought it) and sends the corrected measurement instead, in the letter that
discloses the wrong first run; and §CX asks `x402apis` for the one column no directory has — **settled
against delivered** — offering our pinned export as the template and the nine as our own unflattering
entry.* **And the tool's second defect was caught before the commit rather than by CI: it was written into
`_tools/`, which `.gitignore` excludes entirely, while the letter asks a stranger to re-run it** — *moved to
`scripts/` where the measurably reproducible tools live, and `tests/test_unpaid_probe_host.py` now fails if
it moves back.* **A re-run instruction that points at a gitignored directory is the same defect as a
documented command that cannot be run.**

**And the push that carried all of it was red, which is recorded here rather than only fixed.** *`40e44d3`
went to main and CI refused one job — **Document language (English)** — while the same audit had printed
"markdown files with Cyrillic: 0" locally, because the new session document was still untracked when the
local run happened and `doc_language_audit.py` reads `git ls-files`.* **The two statements were both true
and only one of them was about the repository, so the fix went into the tool rather than into the file
alone:** *the Cyrillic is translated with the reason stated in the file; the audit now prints how many
markdown files it did **not** examine; an untracked, non-exempt document holding Cyrillic fails the local
run and is named on a `not-English-untracked` line; and `tests/test_doc_language_audit_scope.py` runs the
real tool as a subprocess and creates-and-deletes a probe file, so the guard is **seen to refuse** rather
than described.* **`c7ab75b` carries the fix and is green; suite 2241 → 2244.**

**And Arc's own explainer, sent by the owner at the end of the day, turned out to be telling the ecosystem
to publish the number this project already publishes.** *Arc's 18.12 article ends with the test that
matters — "Test a successful purchase, a rejected authorization, an unavailable facilitator, and **a
response lost after settlement**… record its authorization, settlement result, and **delivery status**" —
which is `/api/v1/settlements/export` exactly: pinned rows, `settled` beside `delivered`, a digest a reader
recomputes, and **220 settled / 211 delivered / 9 never delivered** on the day this was read.* **So the same
evening was spent reading the directory that article's own company runs, from the outside, with a new tool
(`scripts/circle_discovery.py`):** *Circle's public Discovery API holds **3,829 listings from 57 providers,
three of which hold 75% of them**, only **3.2% carry an output schema**, and **this service is in none of
it, looked for three ways** — `payTo`, host name and product name, all zero.* **Two defects were measured
in their published metadata while we were there:** *their documented category enum lists six values while the
API returns eleven and never returns one of the documented ones, and **no field in the whole schema speaks
to delivery** — the largest USDC directory has a place for the response shape and none for whether the
response happened.* **The way in is an intake form followed by manual review, and the payout wallet is
sanctions-screened during it, so the one step that is not ours is the owner's by the same rule that protects
`payTo` everywhere else.** *The second finding is the other rail: **Arclight's open facilitator settles x402
on Arc mainnet with 1,000 free settlements per receiving wallet, then gas at cost × 1.30 billed to the
seller** — additive to `accepts[]` and recommended by Circle's own seller guide, but it touches the 402
envelope and is therefore staged rather than attempted at the end of a long day.* **Both decisions sit in
`docs/OPEN_TASKS.md` items 14 and 15 and in `docs/CIRCLE_AGENT_MARKETPLACE_29DEC2026.md`.**

**The owner approved both the same evening, and Arc is live on the rail — additively, with the Base entry
proved unchanged.** *`extends accepts[]` now carries a second entry on every paid route: `eip155:5042`,
Arclight's USDC contract `0x3600…0000`, the SAME `payTo`, and the EIP-712 domain `{"name": "USDC", "version":
"2"}` — deliberately NOT Base's `USD Coin`, because the facilitator "refuses a crossed pair before it reads
the chain".* **Five things made that safe rather than brave:**

1. **One source for two readers.** *The network, asset and domain constants live in `config.py`, and
   `config.arc_enabled()` is read on every call from `X402_ARC_ENABLED`, so the envelope and the settle path
   cannot disagree about whether the rail is live.* **A rail advertised and not settleable is the worst of
   both: the catalogue tells a buyer we accept it, the buyer signs, and the refusal is ours.**
2. **A hardcoded chain in a verifier, found before it fired.** *`precheck_payment_payload` compared the
   buyer's network against the literal `eip155:8453`. An Arc payment, correctly signed over the Arc domain,
   would have been refused with `network mismatch` — **a refusal that names the buyer as the thing that is
   wrong**. The expected value now comes from the requirement, with the old literal kept only as the
   fallback, so every pre-Arc path behaves as it did.*
3. **The Base entry is asserted byte-identical to what it was before Arc existed** — *against a literal, so
   any edit that reaches what a Base buyer sees has to be deliberate.*
4. **Fail-closed settlement through one POST.** *On Base this project is its own facilitator and pays the
   gas; on Arc the facilitator fronts it, so the rail is `POST /settle` with **exactly the seven fields
   Arclight documents** — the 16.11 lesson applied before the defect this time, since a stray key of ours
   once stopped a facilitator indexing while the settlement succeeded. A transaction hash is returned only
   on `200` + `success: true` + a `transaction`; `invalid_transaction_state`, an unreadable body and a
   `success` without a hash are all refusals, and an Arc payload in transaction shape is refused by name.*
   *The Base nonce search is skipped on Arc — it walks Base logs, so it could only ever burn its deadline —
   and `base-usdc-receiver` is never touched, because recording Base activity for an Arc settlement is a
   false record about which chain money arrived on.*
5. **The ledger and the public pin now name the chain, because a hash alone does not.** *`payment_guards`
   gains a `network` column by `_ensure_column` (history keeps NULL, reported as
   `rows_without_a_network` with a dated note that every one of them settled on Base), and the export's own
   `asset` line — which said "USDC on Base" — now states the unit and moves the chain to the row, since
   **a document that names one chain while its rows come from two is the defect this project keeps finding
   in other people's data.***

**And the same defect was caught in the discovery card, where it had already happened once.**
*`/.well-known/x402` hand-built `endpoints[].accepts` with Base spelled as literals, so after Arc shipped it
still published one rail — **the identical shape to the 02.12 defect where its hand-built copy was missing
the EIP-712 `extra` for months and clients signed against the wrong domain.** The card now calls
`_x402_challenge_core` for every endpoint and every alias, so the two views can disagree only if the builder
is wrong.* *Twenty new guards cover all of it, and the full envelope is verified live after the deploy.*
**The intake submission itself could not be made from here and that is measured rather than preferred:** *the
Circle form is never served to an anonymous client — **measured three times**: a bare request answered
**HTTP 401**, a later attempt **401** again, and one browser-like request answered **200 with 1.25MB of HTML
that carried no `entry.` field ids and no form renderer at all**, which is a sign-in wall and not the form.*
**No field could be read and no submission could be built, and the whole 66KB documentation index contains
no contact address to use instead** — *so every value is prepared in `docs/CIRCLE_INTAKE_SUBMISSION.md` for
the owner's browser. The first wording of that paragraph said "401 to an anonymous caller", which was the
first measurement and not the whole one; the correction is in the file rather than only in this summary,
because a claim narrowed to the attempt that happened to work is the defect this project keeps finding.*

**And the deploy was verified rather than announced, which is the only part of a payment-rail change that
counts.** *`scripts/verify_live_rails.py` polls the deployed service and refuses to accept a cache or a
guess: three attempts after the push, the third answered with **`['eip155:8453', 'eip155:5042']`**.*

* **The Base entry on the live service is byte-identical to the pre-Arc literal — `True`**, compared
  against the same constant the test suite refuses edits to.
* **The authoritative `PAYMENT-REQUIRED` header carries both rails and agrees with the body** — *so a client
  that reads only the header, which is the documented path, sees the second rail too.*
* **The discovery card carries both rails on all 13 endpoints and all 7 aliases.**
* **All 13 declared routes still answer 402 unpaid, with 13 of 13 amounts read out of the header and 0
  mismatches** (`scripts/unpaid_probe_host.py` against our own host) — *the paid path's offer is intact,
  and the tool that measures it reads the header first because the day it did not, it reported 54 of 54
  routes unpriced about a host that publishes every price in one.*

*Bounded by what it cannot show, as always: a matching 402 proves a route is declared and enforced, not that
a paid call delivers — and on Arc that end has still never been exercised, because the first Arc settlement
has not happened yet.* **That is the honest state of the rail: offered, settleable, priced at zero for the
first thousand calls, and unproven until somebody pays on it.**

**Then the owner asked for the two defects to be sent to Circle, with his own reason attached — "those who
find the mistakes of others are better than them" — and the interesting part was finding a channel that
exists.** *The defects, both measured the same evening: their Discovery API documents **six** categories and
returns **eleven** (five undocumented, and `PREDICTION_MARKETS` documented but never returned), and **no
field in the whole listing schema describes delivery** — with a supporting number, **39 of 1,200 sampled
listings carrying an output schema at all (3.2%)**, against their own page claiming "each listing ships
input and output JSON Schema".*

**Every route a seller could use turned out to be closed to a machine, and each closure is a measurement:**
*`agents.circle.com/contact` is a **404**; the 66KB documentation index contains **no `mailto:`, no
`support@`, no `contact` line**; the seller intake form is served to **no anonymous client** (twice **401**,
once a **200 whose 1.25MB body carried no form fields at all**); and **their own MX refuses this host's IP
outright** — `554 Blocked - see https://ipcheck.proofpoint.com/?ip=87.121.154.127` — so the address could
not be verified at RCPT either.* **So the report went to the two channels that do exist:**
`circlefin/docs-examples#19`, *read back and compared (title matches, 6,207 characters sent and 6,207
stored → **MATCH**), filed in their documentation repository with the placement question stated in the issue
itself*; and a letter to `support@circle.com` whose **delivery is unproven and said to be unproven** — *a
bounce sweep found none, and the queue holds a **delay** notice for a different letter entirely
(`contact@pharoscortex.com`, `421 4.4.2`, retrying for 67 hours).*

**Two tools came out of it, and both are tracked rather than left in `_tools/`, because the rule written
earlier the same evening says a re-run instruction must not point at a gitignored directory.**
*`scripts/rcpt_probe.py` asks a mail server whether an address exists — `MAIL FROM`, `RCPT TO`, and **`DATA`
is never issued**, so nothing is sent — and it probes a nonsense address on the same domain first, because a
catch-all server accepts everything and would otherwise make every positive result meaningless.*
*`scripts/gh_issue.py` opens one issue and reads it back, defaulting to a dry run so the destructive step has
to be asked for; it exists because `_tools/gh_post.py` can write a comment and cannot open an issue, and the
choice was a snippet typed once or a small tool with the same discipline.*

**And the morning of 30.12 answered three of the letters at once, which is what the caveats were for.**
*The Circle delivery recorded as **unproven** — Proofpoint refuses this host's IP, so the address could not be
verified at RCPT — was proven **fourteen minutes** after the send: an autoresponder carrying **`Case Number:
00171224`**, then a human reply from `customer-support@circle.com` signed "John": **"We'll share your findings
with our Agent Marketplace team for review."** The caveat stayed until something proved it wrong, and what
proved it wrong was not another send.* **`mcptry` changed its page because of §CR** — *"From $0.25 a call" was
the price of the one tool their weekly check called, so the card now reads "Price of the tool we checked:
$0.25 a call, get_demand_census" with a note that other tools cost less or more, and they declined more probes
with a reason worth keeping: "every probe is a call to a server we don't run, so we keep it to one a week".
That change is **claimed and not yet verified** — their page renders client-side and one read timed out — so it
is recorded as a claim, because a directory that says it fixed something is not a directory that fixed it.*
**And `x402apis` adopted the delivery column as written**: *"the most useful reply the newsletter has had", a
`delivered` figure taken only from a seller-published export with its digest, `unknown` where none exists, no
ranking effect, **"Yours would be the first one we read"**, and payers that fund a test or monitoring service
to be marked as canaries rather than customers.* *Their sponsored cards "show only what we measure, never
anything the sponsor writes" — so the decision on the sponsored spot is **hold**, with the trigger named:
book it when the delivered figure exists, because that is the moment a spot carries a number no other
seller's card can.*

**And the working group's payout-proof proposal turned out to name this project as its hard case, so the
answer was published instead of argued.** *The owner sent a screenshot of the `#wg-domain-discovery` Slack;
the proposal behind it (`x402#4740`) exists because **a 402 names a `payTo` and a client has no independent
way to know it belongs to the seller** — and its own open question is **"how tenants of shared hosts could
declare"**, while its draft says verifiers **MUST NOT** accept a DNS record on a shared-hosting parent and
names **`onrender.com`** as the example.* **Measured first: `onrender.com` is in the private section of the
live Public Suffix List** (with `app.render.com`; `vercel.app`, `workers.dev`, `herokuapp.com`,
`netlify.app` and `fly.dev` too) — *so section 3.1 is closed to us twice over, and section 3.2's well-known
file is not a fallback but the only route this service will ever have.*

**Published, with the key kept off the host — which is the draft's own security requirement.**
*`/.well-known/x402-payto.json` serves one entry: the receiver, `issued 2026-12-30`, and an **EIP-191
signature over the draft's fixed section-4 text**, made once, offline, by `scripts/sign_payto_proof.py`
reading `secrets/receiver_key.txt` — **a script that refuses to sign if that key does not control the
configured receiver**, and that re-verifies its own output with no key at all.* **Four things about it are
load-bearing:** *the path is in the **free list**, because a verifier that receives 402 reads "no proof
published", the one outcome that makes a rewritten `payTo` look honest; `domain` is built from
`request.host`, since the draft makes a file naming another host `malformed`; the signed text is reproduced
verbatim beside the constants, because a signature whose text is not written down cannot be re-derived; and
**another host gets `"payTo": []` with a note rather than this signature** — *a signature made over one
domain verifies for no other, and serving one signed file everywhere would hand a verifier an `invalid`
signature that is indistinguishable from a wrong-wallet mistake.*

**The guard that matters is cryptographic, and the verification is from outside.** *The test fetches the
route, rebuilds the section-4 message from what was served, and recovers the signer — so a re-typed message
or a moved field fails rather than ships. Then `scripts/verify_payto_proof.py` did the same over the network
against the deployed service: **200, 462 bytes, `domain` equals the host, signature recovers to
`0xB4Fc…C844` → `MATCH`.*** **Comment `8215116688` on `x402#4740`** carries it with five implementation
notes for the next seller — *the sharpest being the host-binding above, which a naive deployment gets wrong*
— **and one structural finding from the tenant's side: `site_signed` is a ceiling, not a stage.** *Only the
platform operator can create the `_x402-payto.<tenant>` label, so for a PaaS-hosted seller the file is the
deciding authority forever and the entire defence against a compromised web server is the verifier's history
rule in the draft's section 7.* **Which gives the pending domain purchase its first functional reason rather
than a cosmetic one: a domain of our own is the only way this service can ever reach `dns_signed`.**

**And the ecosystem's own question turned out to be one we could answer with a measurement — including a
defect it found in us.** *A public study of 200 x402 APIs repeated each paid request with the **identical
signed payment** to simulate a lost reply, and ended with a direct question: what does your endpoint answer
when the buyer lost the reply and retries with the same payment?* **Its numbers are the reason it matters:
160 of 189 answered `402 payment required` again** — *which invites an agent to pay twice* — **16 answered
200, only 7 answered `409`, and of the 160 only 28 said in the body that the payment had been used.**
*`scripts/replay_probe.py` did the same to this service: one real paid call with the buyer wallet, then the
identical header replayed.* **First call `200` with a `PAYMENT-RESPONSE` receipt carrying the transaction,
the network and the payer; the replay `401` in 0.9 s with `reason: replay_detected: settlement 0x4940…aa9f
was already consumed`, and no money moved** — *so we were never in the `402` bucket, and the receipt the
study asks for is one we already send.*

**And the sentence above the reason said "We could not identify the cause from the reason we were given, so
check all of these…" while the `reason` field named the consumed settlement exactly.** *The right answer was
in a field and the wrong one was in the sentence — the defect class this project keeps finding in other
people's data, arriving in a refusal a buyer would read.* **Fixed the same hour and verified live with a
second paid probe (`8db38b7`): the refusal now leads with "this authorization has already been used, so it
bought its call already and was NOT charged again", names the hash, says when a retry IS admitted (when our
own record shows the first response never went out), and points at the settlement export.** *Six guards pin
it, one of which fails if the replay refusal ever goes back to claiming the cause is unknown, and another
that the older causes were not shadowed by the new entry.* **The status stays 401 rather than the study's
suggested 409, and the reason is recorded rather than left to look like an oversight:** *401 is what our
published documentation already promises for a credential that was presented and refused, the failure the
study names is answering `402`, and a unilateral status change costs every client contract — while the state
being described is a conflict rather than a credential problem, which is why the reply says plainly that 401
is the most stable code rather than the most precise one.* **A reply is drafted as §CZ for the owner's
Reddit account, because this project holds no Reddit credential and an unauthenticated fetch of the thread is
answered `403 Blocked`.**

**The next post from the same account asked the one question that a two-rail envelope makes measurable, and
the measurement found a risk rather than a bug.** *"Who has tested one endpoint serving both entries unpaid?"
— and this service has published two entries since 29.12.2026, so the answer is a table:* **13 of 13 paid
routes answer 402 with a parsable challenge, two entries each, and the base64 `PAYMENT-REQUIRED` header's
`accepts` array is identical to the body's on all thirteen.** *The sizes, measured with
`scripts/measure_two_rail_envelope.py` — every route called unpaid:* **3,888 characters on the cheapest route
and 8,580 on the dearest, which is 6,433 bytes of JSON once base64 is undone.** **Base64 expands by 4/3, so
adding rails grows the header and not the body's structure, and 8,580 is above the 8 KB per-header default of
a common web server (nginx's `large_client_header_buffers`).** *A client or proxy enforcing that limit would
fail on exactly the two $25 routes and succeed on the cheap ones — the worst shape of failure, because it
reads as a bad payload rather than as a sizing problem.* **The fix is named and deliberately not attempted at
this hour, because it touches the envelope:** *the header carries the whole document including the Bazaar
discovery extension while a buyer pays from `accepts` plus `resource.url` — so trim the extension from the
header, **then** add a test refusing a header over 8,192 characters, in that order or the suite goes red for a
bound already exceeded.* **And the third self-correction of the day is recorded with it:** *two single fetches
found an empty `PAYMENT-REQUIRED` about the same route and a third script decoded it five times in a row, so
twelve reads were run — **eleven 402s with the full header, one transport timeout, and zero 402s without a
header** — which makes the empty string my error handling turning a timeout into a decode failure, not a
missing challenge.* *Three false findings in one day, all of them mine and all of them the same shape: a
reader that stopped reading and answered anyway.*

**And the largest discovery of the day was not a defect at all: a live x402 router had already been
indexing us, checking us for free, and buying calls with its own wallet — and its record agrees with ours
to the second.** *`agenticrouter.io` indexes public x402 discovery catalogs itself — "no form to fill in and
nothing to pay" — and its Guaranteed mode **buys a call from the seller with the router's own wallet and
runs six checks on the answer before charging the agent**, so it is a third party measuring the delivery
side. `scripts/agenticrouter_check.py` read it from the outside and compared it with our pinned ledger:*

* **ten rows for this service** — six canonical cheap routes and four alias rows;
* **70–86 free checks per route over 30 days, every one passed, `uptime_30d` 1.0, ~237–872 ms typical** —
  *an independent uptime and latency record of this service that nothing in this repository knew existed;*
* **`valid_rate` 1.0 on nine routes and 0.5 on one, and their own card explains the 0.5** —
  `paid_checks.last_at 2026-12-15T03:20:17Z`, `last.result "valid"`, **`checks_14d: 0`**: *a grade two weeks
  old, reading as a current defect;*
* **and the reconciliation that is the finding: their `last_called_at` for `/api/bot-status` (28.12
  14:19:49Z) and `/api/sales` (28.12 14:20:29Z) match our own settlement rows to the second.**

**The framing matters more than the numbers, and it applies this project's own rule to itself: a router's
verification purchase is a canary, not a customer.** *Their model requires buying once to verify before
selling a guarantee, so `paid_calls` 1–3 per route is mostly their own instrument — **the same distinction
asked of SealKeeper and x402apis, now pointed at a number that would flatter us if it were read as demand.***
**It does not satisfy the one measure,** *which wants a payment from a foreign address for something
expensive by 20.01.2027: their cap is **$0.05 a call**, so four of our thirteen routes — both $25 ones
included — are listed there and can never be bought.* **Two defects in that view of us, and one is ours:**
*three of the ten rows are our **alias paths**, showing `missed_runs 1241` while their canonical routes are
fresh — stale duplicates our own alias publication created; and our deliberate **503 "no payment taken"
refusal before settling** may be scored as a defective answer, which would count a seller protecting the
buyer as the failure the guarantee exists to catch.* **§DB went to `connect@agenticrouter.io` at 13:53:25Z,
read back from `[Gmail]/Enviados` with no new bounce** — *raising the stale grade against their own card's
evidence, **asking** the refusal question instead of asserting the cause, and offering our `settled` beside
`delivered` as the shape that would make their rate mean what it says.*

**A second directory was read the same evening and it also lists us — with its own demand number about this
service, and with a defect of ours attached to the reading.** *`autonomo.fun` ranks by **"the APIs that most
wallets paid come first — test calls and fees don't count"**, this project's canary rule arrived at
independently, and its card shows what a service does, what a call costs and how many wallets paid.*
**Measured with `scripts/autonomo_check.py`:** *we are listed — `source "bazaar:payai"`, 10 endpoints,
`minPriceUsd 0.005`, `networks ["base"]` — and **their published numbers about us are `payers30d: 5` and
`calls30d: 30`, the first third-party canary-filtered demand statement this service has.*** *Their totals —
**8,742 projects, 234,008 endpoints, 6,619,473 calls in 30 days** — agree with x402apis's 1.5M a week from a
different index, which is the only reason either number is worth quoting.* **And the reading found a defect
of ours, because their window is thirty days and ours is not:** *`?days=30`, `?window=30d` and `?since=…` on
our own ledger endpoints all answered **HTTP 200 with the `all_time` figures**, so a caller who asked for
thirty days got a number about every day since September and nothing said the parameter had been dropped —
**a comparison between two different windows, wearing the look of a disagreement about the market.***
**Fixed the same hour: both endpoints now refuse with 400 `unsupported_window`,** *naming what was asked, the
window the answer really covers, and the pinned export where every row carries `settled_at` so a caller can
window it themselves — verified live, twelve guards, and the ordinary call still 200.* **A genuinely
windowed read is the real fix and is not attempted: it changes the read path.**

**Then the deploy's own aftermath, which is the day's one incident and is recorded with its cause
UNESTABLISHED.** *Between roughly 14:16Z and 14:31Z the three ledger-reading routes answered **503** — the
pinned export, the payer classification, the route table — while **`/health`, `/ready` (which reports
`database: postgresql, ready: true`), `/api/dashboard/data` and every paid route were healthy**.* **The money
side was never affected: all thirteen routes answered 402 with both rails throughout.** *A manual restart
(`POST /v1/services/{id}/restart`) returned all four surfaces to 200 within ninety seconds, and the ledger
is intact after it — **224 rows, 215 delivered, 9 never delivered, identical to before**.* **Cause not
established, and that is the finding: the routes catch the exception, log it, and answer a message that names
no cause, while Render's public API exposes no logs for this service (the logs endpoint answers 404) — so
from outside there was no instrument, and twenty minutes went into guessing at a failure whose class name
would have settled it.** *The 503 itself was correct behaviour — "an unreadable ledger is not an empty
export" is this project's own rule and it held — but it was undiagnosable, and the follow-up is small: put
the exception CLASS NAME and nothing else into the 503 payload on all three routes.*

**And an article from a different rail carried the measurement risk that nobody in this ecosystem is
watching, because it will arrive quietly rather than as a break.** *Toll (`gettoll.fun`, Solana) prices a web
address with the same 402 and a different settlement model: **one Solana transaction buys up to 100,000
calls, "the chain settles once, and every call after that only moves a counter".*** *Its live offer was read
unpaid to keep this concrete — `GET /x/clean-board` answers `{"usd":0.005,"calls":1,"pay":{"to":"6Er4…",
"SOL":{"seller":"81249","fee":"1659"},"USDC":{"seller":"4900","fee":"100"},"memo":"toll:clean-board:
<sha256 of secret>:1"}}`, and **the memo carries the call count**.* **So every chain-based census in this
ecosystem counts transfers: a seller settling through a batched rail could take a hundred thousand calls and
appear in x402apis's 1.5M payments, Autonomo's 6.6M calls and 402index's endpoint rows as ONE payment.**
*The totals would not look broken — they would be lower than the truth, and nobody would know which rails to
exclude.* **The correction is data their own memo already holds.** *Two smaller findings travel with it: their
give-back rule covers a seller that is "down, too slow, or answers with an error", which is **not** delivery —
an empty 200 keeps the call, and we publish that end as 224 settled / 215 delivered / 9 never delivered; and
**their discovered hole is the same rule three independent builders reached for inside one week** — creator
fees pushed to a seller inside a transaction carrying a Toll memo, so the balance rises with the seller's own
money, is the canary distinction that x402apis called a seller-funded probe and AgenticRouter measured as
`payers30d`.* **Which makes it look like a property of the mechanism rather than a preference of any one of
us.** *A defect of their own host is recorded too: every path tried — `/contact`, `/about`, `/api`,
`/robots.txt`, `/.well-known/security.txt` — answers **200 with the same 1,147-byte app shell**, so there is
no contact address and no `robots.txt`; that is why the reply is drafted as **§DC for the owner's X account**
instead of emailed.*

**And the owner's own dashboard was sent back to us with a question in it: the red number nobody had read.**
*`/dashboard`'s funnel labels red as `settle_failed`, and the template's own comment defines it: **"a valid
signature that we did not book — a LOST SALE, our fault."** Read from the live dashboard data:* **`/api/stats`
— `challenges_total 19379`, `presented_total 66`, `rejected_total 9`, `settle_failed_total 38`,
`settled_total 19`, `paid_total 10` — and the arithmetic reconciles exactly: 9 + 38 + 19 = 66.** *So 58% of
the times somebody presented a valid payment on our cheapest route, we failed to settle it, and across all
thirteen routes the red total is ~53.* **What it does not mean, and it is the first thing to say: a failed
settlement moves no money.** *The rail verifies, then settles, then serves, so a buyer whose settle failed
was refused and kept their USDC — they lost nothing and we lost the sale, which is how the dashboard words
it.* **And it is historical rather than current: `settle_failed_today` is 0 on every route**, *which puts the
53 in the November–December incidents — the 01.12 replay fault, the cold-start refusals, the facilitator
fallbacks — and makes the task "keep it at zero" rather than "fix it".* **The same screen carries the other
half of the picture and it is a cost: the crawler flood.** *`/mcp` took **135,640 challenges**, `/api/stats`
19,379, `/api/v1/whaleflow` 27,325, and on most routes `abandoned_total` equals `challenges_total` — **the
overwhelming majority never present a payment at all** — while every one of them receives the full challenge,
whose header reaches 8,580 characters on the dearest routes.* *Bandwidth is what that costs, and Render's 5 GB
Hobby limit was already reached once, on 24.12.*

**And the three tasks the owner named for the evening are done, each measured before and after.**
*First, **the challenge header now fits a header.** The measurement came in-process through the app's own
test client, so no network noise could enter it: `extensions` was **77% of the payload** on
`/api/v1/census-delta` and most of that was one worked example of a response body
(`extensions.bazaar.info.output.example`, 3,286 of 4,320 bytes), which is how the live header reached
**8,580 characters — above the 8 KB per-header default of a common web server**.* **The header keeps the
payment terms, the discovery schema and `info.input`; the example moved to the body; and both documents
carry a one-sentence `header_note` so the difference is stated rather than discovered.** *Before → after,
in-process:* **census-delta 7,844 → 3,444, receiver-check 6,552 → 4,560, /api/stats 3,152 → 3,064** *(the
live figures run ~700 characters higher, because the local host is `localhost`).* **And the change caught
itself out once: the first version of that note was a three-sentence paragraph costing about 500 base64
characters, which made `/api/stats` 224 characters LARGER than before** — *a change meant to shrink the
header grew it on the route with the smallest example; the note is now one sentence and the reasoning lives
in the code comment, where it costs no bytes.* **`test_the_challenge_fits_a_header.py` holds six properties,
among them that the header's `accepts` still equal the body's, that the schema and `info.input` stayed, that
the example is still in the body — and one that proves the measuring function REFUSES an oversized document,
because a bound never seen to refuse is not a bound.** *And the bazaar declaration test had to be
corrected rather than left green by accident: it asserted the two documents were **identical**, which was
precisely why the header carried the example; it now asserts identity **except one named key** and that both
documents say so.* **THE DECISION ABOUT A CHEAPER ENVELOPE FOR ROBOTS IS NO SEPARATE DOCUMENT** — *two
documents for one route is the drift defect this project has already paid for, "is this a crawler" is not
reliably knowable, and with the header down 30–56% the bandwidth argument for a second envelope mostly
disappears: the day's 135,640 `/mcp` challenges now cost a third of what they did.*

**Second, a 503 now names its cause.** *The two summary routes publish the class of the exception they
caught; the export route, which cannot see it because its store swallows the exception and returns `None`,
publishes what the store kept — `HistoryStore.payment_guard_export_rows` records `type(exc).__name__` before
returning, clears it on a good read (a stale cause on a working ledger is a lie about the present), and
`DashboardStore.last_ledger_error()` carries it across the delegation — with `unknown` rather than a guess
when nothing was kept.* **Five guards, and one of them forced the test to be honest about the two different
failure shapes, `swallow` and `raise`, which is exactly why one of the three routes was undiagnosable during
the outage.** *Still owed from that finding: a log surface we can read from here, since Render's public API
answers 404 on the logs endpoint.*

**And one near-miss of my own, worth the line: an edit can parse and still break a function.** *While adding
the trimming helper I aimed at the wrong function name, and the replacement consumed the body of
`_x402_payment_required_response` — the whole document still parsed, and the function would have returned
`None` instead of a 402.* **What caught it was reading the surrounding structure rather than the diff, and
what fixed it was `git checkout -- main.py` and a surgical redo, because the file's committed state was
known-good.** *A syntax check is not a behaviour check, and the test for the thing being edited is the only
instrument that would have failed loudly.*

**And a third party verified the pinned export and then found what it leaves out — which was the most useful
review this artifact has had.** *`0xelligator`, who maintains WITNESS, replied on `x402-foundation/x402#4367`:
**the pinned `rows_sha256` reproduces** — the first independent verification of that pin — every one of the 224
rows is a Base transaction carrying one USDC transfer to one of our two receivers for the amount in the row,
**and then, read from the other end, those two receivers took 248 USDC transfers while the document carries
224.*** *Twenty of the difference are the gaps already in `docs/LEDGER_COMPLETENESS.json`, whose chain scan
stops at block 71973214 — thirteen of those twenty are our own demo buyer wallet — **and four arrived after
that block and were in no row and in no gap list.*** **Verified from Base the same evening:** *single USDC
transfers to the current receiver, 10000 atomic units each (0.01 USDC), all four from one payer inside six
minutes on 21 December, blocks 73257662 to 73259248, and that payer is the largest external payer this service
has.* **So 0.04 USDC of real external money sits in no row, on top of the 0.128 USDC of the twenty — and it is
in no revenue figure this project publishes, because a row is written only when the service CONSUMES a
payment.** *His sentence about the document was the finding, and it is now fixed rather than argued with:
**"The digest protects the rows that are there. It says nothing about the ones that are not. If the export
named its receivers, its block range and the number of transfers it leaves out, anyone could check it both
ways."*** **The export now carries a `coverage` block with both receivers (the current one and the one retired
on 10.11), the dated chain read and its block range, the four verified transfers by hash and block, the
24-transfer / 0.168 USDC omission total, and a `limits` sentence saying in the document that an unrowed
transfer is counted in no revenue figure.** *The payer's address stays absent by the same rule the rows keep,
six guards hold the block, and one pins that it does NOT move `rows_sha256`. And the export's own canonical-JSON
guard refused the first draft — two floats — which is how they became atomic integers: **the schema rule caught
the new section before a reader could.*** *`docs/LEDGER_COMPLETENESS.json` gained a dated addendum with the
four, because extending a record and editing it are different acts.*

**AND GLAMA, where the owner's instruction was to close the page — and the mailbox showed that the six months
are not what this project's own records said they were.** *His words, in translation: "Glama is a terribly
important server for us, and for six months we have not been able to get included in it."* **Read from Gmail in dated messages:** *05.09 the first
`servers` submission was **not approved** with the reason named — "The README does not describe an MCP
server"; 17.09 the connector was submitted, **approved**, and a claim link sent; 21.09 the server was
submitted, **approved**, and then **failed to build four times**; 22.09 **Frank Fiegel wrote personally** ("I
saw you ran into an error… I will try to fix it"); **09.10 "You now manage Kristo Intelligence on Glama" and
"You now manage kristo-intelligence" — ownership granted on both**; 01–03.11 we asked three times to either
unstick the stale record **or remove it**; **17.11 we withdrew the removal in writing** — "I will not resubmit
or remove anything. Please review and activate the existing listing so I can claim it"; **25.11 Frank:
"Regarding the removed server, it looks like someone in your team has requested the server to be removed";
01.12 Glama again: "matches an existing listing that is currently unavailable… Please reply to this email so we
can review the existing listing. Do not resubmit or remove anything."*** **So the record was deleted on a
request withdrawn six days earlier, and their own instruction — sent twice — is to reply rather than
resubmit.** *Three replies have gone and the page has not moved.* **§DE was sent 30.12 17:29:24Z to
`support@glama.ai`, cc `frank@glama.ai`, read back from Enviados with no new bounce** — *one ask in one
sentence, the withdrawal quoted from our own sent mail with dates, and an explicit statement that the removal
request was ours and legitimate when made.* **What it adds is a measurement that turns a build into a review:
the badge URL resolved against a real record ("rated B" in early November) and answers "This MCP server is not
listed on Glama" today — a record whose VISIBILITY changed, not one that never existed.** *It also lists what
is already in place (`glama.json`, `Dockerfile.glama`, the approved and Healthy connector, the registry entry
with its `remotes`) and names where a refusal goes: punkpeye/awesome-mcp-servers#13219, open since 30 August on
exactly this question.* **What remains is their review and nothing of ours to press** — *except one open
question: whether the four failed builds mean the record needs a working `Dockerfile.glama` first, and the
build logs are behind their admin page, which the owner's signed-in browser can open in one click.*

**And the same party had arrived in that thread a few hours earlier with the exact mirror of what this project
publishes.** *`0xelligator`, who maintains **WITNESS**, checked @twzrd-sol's 24 November list against the chain — "in the
571 Base blocks around those payments, that account made 32 USDC payments, and they are your 32. **Nothing is
missing from the list**" — and turned it into a test case in WITNESS 0.5.2.* **Its README states the thesis in
one line: "Find the payment your AI agent didn't report… a signature shows who wrote a receipt and cannot show
the one nobody handed over."** *So WITNESS checks the buyer's record against the chain, and this project
publishes the seller's record of the same conversation — **each is the other's missing evidence.*** **Comment
`8224934249` (30.12 15:00Z, read back MATCH at 2,353 characters) answers it with the one case their tool
cannot construct:** *WITNESS finds a receipt that is missing, changed or made up; **it cannot see the case
where the buyer has their receipt, the transfer is on chain, and no answer ever came back** — the payment
worked and the purchase did not. We hold nine of those, in a bundle already shaped for a checker: one row per
claim, `settled` beside `delivered`, digest over the rows, no counterparty addresses.* *The reply also carries
the caveat that keeps two such lists from being read as one: **a list of "payments the account made" and a
list of "payments that worked" are different lengths on purpose**, which is why our own sample publishes a
refusal next to the success.*

**AND THE SAMPLE ANSINGER ASKED FOR, which is the one artifact here that was BOUGHT rather than illustrated.**
*Asked in that same thread: publish one response exactly as served, with its digest and its limits, so a
comparator can run against what a buyer actually received rather than against a description of it.* **So the
route was bought for real:** `GET /api/v1/verify-seller?receiver=0xd4cdA900839c0feD4374EE37EA0dbe8E4C6fd08f&days=30`,
read **2026-12-30T18:15:30Z**, HTTP **200**, **6,252 bytes**, sha256 of exactly those bytes
`af5845c035fa2c315515ecee9fb8a361650c0e1619019696731a6bb3f10ceeb2`, and the settlement that paid for it named
beside them — `0xe25bea36ee1bb272b54f6cac544ce34baec2a60d5c34baf36d462adf2467a27e`, Base, 50,000 atomic USDC,
paid by our own demo wallet through the ordinary x402 v2 exact flow. **The bytes are pinned unformatted in
`docs/FIELD_SAMPLE_VERIFY_SELLER.json` and the digest is computed over the file on disk**, because
re-serialising the JSON before hashing changes the hash — and that failure would be about the comparator's
input rather than about our response, which is the kind of failure this project has had to name before.
*Producing it found one more instance of the same class in our own tool:* `scripts/field_sample_verify_seller.py`
first sent the payment signature but omitted the header on its retry and got a second `402`, then hit an SSL
transport error — **the retry now passes the signature and tolerates four transport failures, and it is safe to
retry because the same signature and nonce are reused and a replay is refused rather than charged twice.***
**Posted as `8230285894` at 30.12 18:16Z, read back matching at 2,357 characters** → #4367.

**AND THE STRANGER WHO READ OUR PINNED EXPORT TWICE — the second reading found the export claiming more than
our own evidence supports, and it was right.** *`0xelligator` re-read the export at 18:24:26Z and reported
three things, all of them now in the document.*

**One: the arithmetic a reader does before reading anything else.** *"223 transfers minus 204 rows is 19, and
the block says 20. Both counts are right."* **The ledger's first row, `0x08bc0939…`, settled in block 51395216
— below the chain read's first block 51595461 — so it is in no subtraction against that read, and 223 − 203 =
20.** *The block printed two numbers where the subtraction needs three, and the third was in a different file;
it now carries `ledger_rows_before_the_read_started: 1`, `ledger_rows_inside_the_read: 203`, the row itself
with its block, and a test pinning the identity so the two can never drift apart again.*

**Two: a digest is a fact about a read, not about a table, and the count has to travel with it.** *"A sale at
18:15:23Z added row 225, so the live digest is now `1b8846f1…`. Quoting the row count next to a digest would
keep both checkable."* **The sale that moved it was our own $0.05 purchase of `/api/v1/verify-seller` — the
sample published in that same thread twelve minutes earlier, which means the export changed under a reader
because we bought from ourselves in the same conversation.** *`digest` now carries `rows_count`, and
`checking_an_older_pin` states the property that makes it useful: rows are ordered by settlement time and only
appended, so the first `rows_count` rows of a later document reproduce an older digest — verified against the
live export at 18:37:48Z, where the first 224 rows of the 225-row document hash to `9e7f1af5…`, the value
published at 18:06.*

**Three: "by construction" was ours claiming more than our own file does, and this is the class this project
keeps having to be told about.** *`LEDGER_COMPLETENESS.json` says it does not establish WHY, and among the
candidates it names is a write that failed silently — in which case **the call was served and only the row is
missing**.* **So "no row" establishes that the ledger does not record the payment as consumed, and it does not
establish that no answer went back; the payer of those four transfers is the only party who could say, and
asking them for the sake of a sentence is not worth doing.** *The coverage block now carries
`why_a_row_can_be_missing`, and the sentence it replaces is quoted in `docs/OPEN_TASKS.md` item 31 so the
correction is readable rather than only the fix.* **A document that leaves a stranger to infer that a missing
row means no customer is a document that puts a figure in front of them that this project's own evidence does
not support.**

**AND THE FIRST PULL REQUEST OF OURS THAT SOMEBODY ELSE'S REPOSITORY ACCEPTED — merged 30.12.2026 at
14:41:18Z.** *`x402-foundation/x402` #4508, "a catalogue row is a snapshot of the last settled echo, not a
live view", one file changed, two commits, merged by the maintainer with no further ask.* **It is the same
patch whose six red checks this project spent a day deciding were not ours** — *they were fork-permission
noise: zero jobs, no log, and none of those workflows reads `docs/`, which is the only thing the patch
touches* — *and the reason it sat blocked was not those checks at all but a `CHANGES_REQUESTED` review from
15.12 that nobody here had read, because every reader this project owned read comments and none read
reviews.* **Both review items went in as the signed `e7312cbbea` on 29.12 and the merge followed.** *The
lesson is recorded rather than the win: a thread whose last word is ours can still be a thread waiting on
us.*

**AND THE DIRECTORY THAT PUBLISHES WHAT AGENTS PAID HAS PUT DELIVERY ON ITS ROADMAP, ON OUR TERMS.**
*x402apis wrote on 29.12 at 23:42Z, in reply to the letter that offered our export as the missing column:
"Thanks, this is the most useful reply the newsletter has had. I read your export and agree with all of it…
We can't see delivery from the chain, so it has to come from the seller. I've put your design on our roadmap
as written: a 'delivered' figure on provider pages, taken only from a seller-published export like yours with
its digest shown, 'unknown' wherever no export exists, and no effect on ranking either way. **Yours would be
the first one we read.**"* **They also conceded the canary point** — *their drop-list covers the seller's own
wallets, but "a seller paying a testing service from their own budget still looks like a customer to us", and
they will mark such payers as canaries rather than customers* — **and they described their sponsored spot
honestly:** *booked per hour over x402 at `x402apis.com/sponsor`, and the card shows only what they measure
(uptime from their own checks, real paying wallets with bots, fleets and the owner removed, and price), never
anything a sponsor writes.* **Nothing is owed to them, and the sponsorship is a money decision with a date on
it rather than a letter to write.**

**And two smaller acknowledgements, both from services that changed something rather than answering something.**
*mcptry wrote on 29.12 at 22:04Z that the price line we challenged is fixed: "From $0.25 a call" became "Price
of the tool we checked: $0.25 a call, get_demand_census" with a note that other tools cost less or more, and
they decided against probing more tools because every probe is a call to a server they do not run.* **And the
Smithery security notice in the spam folder — their account database was entered on 16.12 — needs nothing from
us: that listing is a 404 since their proxy stopped on 31.10 and the channel is already written off.** *It was
reported to the owner on 29.12 for the same reason it is repeated here: a breach notice is worth reading even
when the account it concerns is dead.*

**AND THE LEDGER WENT DOWN A SECOND TIME — WITH THE SAME SIGNATURE, AND THIS TIME IT NAMED ITS CAUSE.**
*From 18:57Z, the minute the `6977eec` deploy went live, all three ledger surfaces answered
`503 ledger_unreadable` while `/health`, `/ready`, every paid route and `/api/dashboard/data` stayed healthy —
the identical shape to the morning's fifteen-minute outage whose cause was never established.* **What the
morning's fix bought is that the second one was diagnosable from outside:** the payload now carries `cause`,
and it read **`TimeoutError`** — *which `integrations/dashboard_store.py` raises in one place: when its ONE
shared Postgres link stays busy past `PG_LOCK_WAIT_SECONDS`.* **A stalled holder never clears itself, so
before touching anything the state was measured rather than guessed:** *three reads each of the export, the
classes and the routes returned 503 in 4.2–6.3s carrying the same cause, while `/api/dashboard/data`
returned 200 in 2.4s three times out of three.* **A bound being hit is not a broken path, and the difference
is what the three extra reads were for.** *`POST /services/{id}/restart` answered 200 and all three routes
read at 19:13:36Z.* **`scripts/restart_service.py` now performs that and waits for the routes, because an
operator action done by hand twice is how a fix turns into folklore** — *and because the honest measure of
this outage is that the service has one shared Postgres link for every ledger read, so one stalled statement
refuses every ledger surface at once while the rest of the product looks perfectly healthy.* **What is still
owed is unchanged, and it has now cost two outages: the log line that names the holder is written and
unreadable from here** — *`shared Postgres link busy for %.0fs; holder=… held=…` goes to Render's logs, and
Render's logs endpoint answers 404 to the only key this project holds.*

**And one observation from the deploy that followed, recorded while it is still cheap to record.** *After
`7d5fe5f` went live, one request to the export hung past a client timeout of 180 seconds and the export then
answered in 0.5–1.8s three times out of three — 225 rows, the same digest, nothing changed.* **Both of this
evening's stalls sit within a minute of a retention run that deletes hundreds of rows, and `/health` publishes
the timestamp and the count: `18:57:22, removed 684` at the first, `19:29:45, removed 522` at the second.**
*Retention and the monitor both run at boot on the ONE shared Postgres link, so the dull explanation — a
boot-time retention pass holding the link past `PG_LOCK_WAIT_SECONDS` while `/api/dashboard/data` keeps
reading — fits both, and two observations are not a mechanism.* **The check that would settle it is the log
line that names the holder, which is the same thing this evening's outage already owes.**

**AND THE COMPARATOR RESULT CAME BACK — A PASS, AND THE HALF THAT MAKES A PASS WORTH ANYTHING IS THE RULE'S
OWN TIMESTAMP.** *`Ansinger` ran the frozen rule against the pinned bytes at 19:12:30Z: `pass` with
`follows_rules`, body 6,252 bytes with a SHA-256 equal to ours, and — the part nobody asked him for — **the
rule fingerprint identical when he re-read our listing at 19:09Z after the call**, so the result cannot be read
as a rule loosened to fit us.* **He also named what a pass does not cover, and he is right: our own response
says its window was not read completely, and that is a delivery claim a shape rule must not pretend to see.**
*The reply points at where delivery is published as its own fact* — `settled` and `delivered` as separate
fields per row in the export, 225 rows / 216 delivered / 9 settled and never delivered — *because **"a `null`
where the rule promises an array" is a rule violation and is not evidence that a buyer was harmed**, and this
project keeps those two claims in two places on purpose.*

**AND THE SAME QUESTION WAS ASKED OF OUR OWN LISTINGS, WHICH IS THE ONLY REASON TO TRUST THE ANSWER.**
*`Sarmad Siddiqui` reported nine responses on one route that failed the seller's own published schema — an
optional field present as `null` where the schema promised an array — and the useful reading of another
seller's finding is not "that is their problem" but **"does the sample WE publish obey the rule WE
publish?"*** **Answered against the live listings: 13 paid routes checked, 13 pass, 0 fail**, the pinned
served body of `/api/v1/verify-seller` included, and the ten `unclear` rows are the free routes in our
OpenAPI — *a route that publishes no rule is not a pass.* **`scripts/selfcheck_output_schema.py` re-runs it
and prints the route count beside the result.** **What makes the answer worth believing is that the first
version of that script was wrong in the most alarming possible direction:** *it read
`extensions.bazaar.schema.properties.output` as the rule and reported **all thirteen routes failing** on
`'type' is a required property`, because that object is a descriptor — the rule is the `example` inside it, as
`Ansinger` stated in the thread on 28 December.* **A checker that fails everything is a checker to doubt
before a service to accuse**, *and both the convention and a deliberately failing case are pinned in
`tests/test_the_seller_sample_obeys_the_rule_it_publishes.py` so the correction cannot quietly revert.*

**And that guard's first push went red, for a reason worth keeping: green here is not green there when the
difference is the environment.** *The full suite was green locally — 2,312 passed — and CI failed anyway,
because the new assertions need a JSON Schema validator and `requirements-dev.txt` did not carry one. So the
script would have answered `unclear` for every route on CI while answering 13 pass here, and **a guard whose
answer is `unclear` on CI is a guard that never refuses there**.* *Reproduced before fixing — with the import
blocked, `check()` returns verdict `unclear` — then fixed twice over: the dependency is declared with its
reason, and a test now fails loudly and names the file when the validator is absent, so a missing dependency
can never again read as an unclear result.* **`ab9a4d9` stays in history as the third red run of the day, and
the class is named rather than the instance:** *the earlier two were pushed without reading CI at all; this one
was pushed with CI green on the preceding commit and a local suite that could not see the difference.*

**AND THE DAY ENDED ON THE ONE THING THIS PROJECT DOES BETTER THAN ANYBODY IN THAT THREAD: refusing to add two
numbers that look alike.** *`0xelligator` reported a measurement — a nonce derived from the purchase stops the
double payment completely, **0 of 60 against 60 of 60 for the x402 Python defaults** — and the half that stays
open: **in 9 of their 60 runs the buyer paid and had nothing.*** **This project publishes a seller-side record
with the same nine in it** — 225 rows, 216 delivered, 9 settled and never delivered, `settled` and `delivered`
as separate fields per row — *and the reply's whole purpose is to stop the two from being read as one fact:
theirs is a race outcome measured in a controlled run, ours is a ledger statement that no delivery was
recorded, **and the sum of a race count and a ledger count is a number nobody measured.*** **The sharpest part
is that it uses our own correction against our own number:** *a row can be missing because a write failed
silently, so `delivered: false` is a lower bound on unanswered purchases and not a count of buyers who were
harmed — which is what the same reviewer had us write into the document an hour earlier.* **A record that can
only be read in the direction that flatters us is not a record, and this one now says the weaker reading out
loud in the document a stranger reads.**

**AND THE FIRST MORNING OF THE NEW DAY BROUGHT A CHANNEL, ASKED FOR AS A YES OR NO — AND THE ANSWER IS YES
WITH THREE QUESTIONS ATTACHED.** *Maryan Kondratyuk (Sipiteno) wrote on 31.12 at 06:03Z: **o11 (YC W26) runs
a wallet and catalogue that AI agents pay per call from, their team named market data as the category they
most want, and o11's catalogue holds no arbitrage tool** — which is exactly what two of our routes are. He
relayed their terms in their own words and asked for a yes or no, and offered to introduce us.* **The terms
were checked against o11's own documentation the same morning rather than accepted from a message:** *a tool
listing is charged per call, the fee is **3%**, statements run Monday to Monday (UTC) and pay Tuesday, amounts
under **$25 carry over**, the key o11 calls with is one our own billing does not charge — and **a listing is
described in one `o11.yaml` that `o11-provider import-openapi` builds from an OpenAPI file, which this service
already serves at `/openapi.json`**, with keys scopeable per endpoint.* **So the "dedicated key limited to the
routes you choose" in his letter is their own mechanism, not a favour, and the listing can be generated from
the schema rather than written by hand.** *§DF was sent at 06:31Z with the three market-data routes and their
live prices — `/api/v1/signal` $0.01, `/api/arb/opportunities` $0.005, `/api/v1/whaleflow` $0.01 — the key
scoped to those three, our own rate limits, revocable.*

**What the letter refuses to do is say yes and stop, because a bare yes hands our name and our endpoints to a
platform whose calls will never appear in our published counts.** *o11's buyers pay o11, so those calls never
touch the on-chain ledger that every settlement figure here comes from.* **So the yes carries three questions,
and the first is the one that decides whether this channel can be published honestly:** *(1) a
**machine-readable per-endpoint, per-day count of calls and refunds** — without it o11 usage is either omitted
from every number we publish or mixed into one that carries a digest; (2) whether **a host whose content we
control** can be the verified website when we own no domain — the same structural question as `_x402-payto`,
answered there on the hosting side; (3) what a **refunded or failed call** looks like in the statement, so a
refunded call is never presented as revenue or as delivery.* **And the honest half is printed rather than left
to be discovered:** *at $0.005–$0.01 a call, the $25 payout threshold is 2,500 to 5,000 calls, so this is
distribution and not revenue in the near term.* **What is owed next is the owner's hands and nothing else:
accepting the provider terms and connecting the bank, tax and identity details**, *which o11's documentation
correctly reserves to a workspace owner or admin — the listing can be prepared before that, and nothing is
signed until he does it.*

## §FH — What we sell is data, and until today nobody had written down where it comes from (31.12.2026)

**The owner's words on 31.12 were the shortest brief of the month and the one nobody had answered: *"the most
important thing emerging here is collecting data, so we could think about expanding data — I don't even know
where we collect it from, but it turns out the most important thing we will sell is data."*** *He was right,
and the defect was that no page named the sources, their licences or their failure modes.* **So
`docs/DATA_INVENTORY_AND_EXPANSION.md` is that page, and every figure in it was read from the code and the
live service rather than remembered.**

**What it found first is that the first version of its own table was wrong in both directions.**
*It listed `/api/v1/forecasts` and `/api/v1/settlements/export` as "what we sell" — both are free — and left
four of the fourteen priced routes out entirely: `/api/bot-status`, `/api/v1/since`,
`/api/v1/verify-seller/cached` and `/mcp`.* **A partial catalogue reads as a complete one, which is this
project's most repeated defect, so the table is now held equal to `main.X402_PRICE_MAP` in both directions by
`tests/test_the_supply_chain_names_every_paid_route.py`** — *a route cannot arrive without a row, and a row
cannot claim a product that is not priced.* **And the guard was watched refusing rather than assumed to
refuse:** *four doctored copies of the page — a route removed, a free route sold, the stated count changed, a
column emptied — each went red, in `scripts/prove_the_supply_chain_guard_refuses.py`.*

**The strategic half, in two sentences.** *The market-data half of the catalogue is bought in — arbitrage
spreads are DexScreener's, the prices behind the signal are CoinGecko's, and anyone can buy the same inputs,
so the raw data is not a moat.* **What is ours and cannot be re-derived is delivery (`settled` and
`delivered` per row, with nine settled calls that produced no answer), our own dated judgements (payer
classes, refusal reasons, the completeness read), the scored track record, and the cross-seller census.**
*And the supply chain already carries an unanswered question: `services/market_data.py:137` sends
`x-cg-demo-api-key`, so the price feed is on a **demo** plan while its output is sold at $0.01 a call.* **The
terms and pricing pages answer `403` to an automated reader — a bot challenge, measured today — so that
reading is a browser job and is recorded as owed rather than done.**

**Two dated changes in the supply chain, both published by the supplier and both read from their changelog
today.** *(1) **20.01.2027, 02:00 UTC:** CoinGecko's Demo tier drops hourly history on
`/coins/{id}/market_chart/range` to a **3-month** window and on-chain pool lists to the first 20 pools.* **Our
signal resolution reads that exact endpoint with no key at all** — `services/signal_track_record.py:199-208`
is a bare `requests.get` — *so it is on the Demo tier by construction; in normal operation the target is the
signal's own 24-hour window, and a re-resolution of anything older than three months would come back empty
while the record says only `unresolved`, without saying which of the two causes it was.* *(2) **11.01.2027,
02:00 UTC:** the same API accepts TLS 1.3 only.* **Measured on this machine: `TLSv1.3` negotiated with
`api.coingecko.com` and `api.dexscreener.com` (Python 3.12.10, OpenSSL 3.0.16,
`scripts/tls_version_check.py`), so our client library is ready — Render is a different machine and is not
verified**, *and the check on the day is to read `freshness.coingecko` on `/api/v1/signal` after 02:00 UTC.*

**The uncomfortable half is what we delete.** `WHALE_RETENTION_DAYS_DEFAULT = 30` and
`REQUEST_LOG_RETENTION_DAYS_DEFAULT = 30` *(`integrations/dashboard_store.py:482`, purged in `main.py:1061`)*,
**and the live `/health` today says what that costs: `retention {"last_run_at": "2026-12-31T06:36:52Z",
"removed": 17268, "age_hours": 2.79}` — 17,268 request-log rows in one pass, against 684 and 522 in the two
passes read yesterday**, *which is its own small finding about how much of our traffic is crawlers.* **The
distinction that decides how bad it is: anything that lives only on Base can be re-read from Base, and what
can never be re-created is what we took from someone else's "now" plus our own judgements about it.** *A data
business is an inventory of the past; we sell the present and delete the past on a schedule, and the deletion
is the one operation here that re-running cannot undo.*

**Three expansion directions are ranked by cost and by who buys, and only the fourth step is the owner's.**
**A — keep the series** *(persist what we already fetch, with timestamps; a table and a retention decision,
no new sources)*; **B — own the market data** *(read Base pools with our own RPC and compute spreads, depth,
volume ourselves, so the arb route stops borrowing DexScreener and the same reads feed whaleflow)*;
**C — sell the agent-economy census** *(the cross-seller view, where nobody else has delivery at all — a
subscription or a dated report, not a per-call route)*. *What must not happen is stated too: do not rebuild
CoinGecko, do not resell third-party data at a larger scale before the licence question is answered, and do
not add routes to look bigger.* **If only one thing is done, it is A, and the first step of A is to stop
deleting and start accumulating.**

**And the stock was measured rather than described, which is the half that makes the recommendation more than
a preference.** `scripts/data_inventory_today.py` *reads only the free surfaces, prints what each stream holds,
and re-derives the export's own published counts (`count`, `settled_count`, `delivered_count`,
`settled_not_delivered_count`, `digest.rows_count`) from its rows, exiting non-zero if any of them disagrees —
**which is in there because the first version of that script printed a confident `delivered 0` for all 227
rows by reading a field the document does not have**, the same defect this project keeps finding in other
people's readers.* **Measured 31.12.2026 at 09:31Z: settlements 227 rows over 55 days with rows (2.1 a day,
all four published counts agreeing); forecasts 26 rows, every one made on 28.12.2026 and every one still
open; refusals 38 attempts over 30 days (22 refused, 16 settled) with `recorded_since` 07.11.2026; external
class 18 payers / 57 settlements / 0.516 USDC against own-key 2 payers / 156 settlements / 3.115 USDC.**
*So the inventory is one real 227-row series, one forecast batch from a single day, and two large streams
whose size nobody can read because they are deleted on a timer — and the forecast column shows exactly what a
series with no accumulation looks like.*

---

## §FI — Two readers said they had read us, and both had stopped early (31.12.2026, second session)

**Both were found from the two duties that open every session — GitHub first, then the mailbox — and they are
one class: a reader that truncates a list and reports the truncation as the end.** *This project has found that
defect in other people's tools four times; on 31.12 it was ours and theirs in the same hour.*

**Ours.** *`scripts/gh_threads.py`, the reader that answers §0's real question — "has anyone answered us" —
asked GitHub for `?per_page=100` and took the last row of that page.* **On `x402-foundation/x402#4367`, which
has 137 comments and is the busiest thread this project is party to, it therefore named a speaker from 25.12
and printed `last=them -> SOMEONE ANSWERED` while six newer comments sat unread** — *two of them addressed to
us by name, and one of them (Elligator, 30.12 18:25Z) asking for two changes.* **It was right about the
direction and wrong about the person, the date, and everything in the newest comments, and the same bug was in
`--read`, which fetched page 1 and called it the thread.** *Fixed: `last_comment` reads the LAST page
(`pages_for(137)` is 2), `all_comments` pages the whole thread and returns `complete=False` when its cap stopped
it, and every path prints how many comments it actually read. Five guards in
`tests/test_the_thread_reader_reads_the_last_page.py`, the first of which fails unless a 137-comment thread
asks for page 2.* **Re-read: the true last speaker is `biubrave` on 31.12, and nothing in that thread is owed
by us** — *Elligator's two changes had both been made before his message was even read ("Thank you for fixing
the document itself"), and the newest comments ask us nothing, so the sweep's answer changed from "someone is
waiting on us" to "nobody is", which is the only reason a sweep is worth running.*

**Theirs.** *MyCo's weekly settlement job failed on 30.12 and again on 31.12 at the same ~08:00Z, reporting
**"your API's payment store failed after 3 tries (responses cut off around 2013 characters)"** — and a claim
about a cut-off is a claim about our side of the wire, so it was measured rather than believed.* **Measured
31.12: every one of the 14 paid routes answers a complete 402 body that parses as JSON (6,923–10,474 bytes);
all ten free surfaces answered on 30 of 30 attempts at 0.28–1.98 s; the export that timed out once for us at
09:30Z answered 3/3 at 0.33 s on re-measurement; and no body we serve is within 2% of 2,013 bytes**
*(`scripts/probe_402_bodies.py`, `scripts/time_the_public_routes.py`, unpaid reads only).* **And the likeliest
thing they are reading is `/api/dashboard-stats` — the payment summary, HTTP 200, 22,179 bytes — where a reader
that stops at ~2 KB of a 22 KB document fails to parse it and reports the store as broken;
`/api/dashboard/data` is 69,129 bytes and would fail the same way.** *The honest position is therefore split,
and both halves are stated: **the failure is not reproducible from here, and "not reproducible" is not "not
happening"** — two consecutive weeks at the same byte count is a pattern, and a reader that cannot read us is a
reader that will not count us.*

**What both halves have in common, and why it is written down rather than fixed and forgotten.**
*A reader that answers "somebody is waiting on us" from the first hundred comments, and a reader that answers
"the payment store failed" after reading a fifth of a 22 KB document, are the same failure seen from two sides:
**neither says what it did not read.** The GitHub one is fixed and guarded; the MyCo one is theirs to name, and
the next step is one question to them — which route, and which byte count — because guessing which of our
surfaces they read would be exactly the kind of conclusion this project refuses to write.*

---

## §FJ — Stop deleting: the rows still go, the information stays (31.12.2026, second session)

**The owner's brief was that the thing we sell is data, and §FH ended with the uncomfortable half of it: the
request log is the one big stream that cannot be re-read from anywhere, and it was deleted at 30 days.**
*The obvious reading of "stop deleting, start accumulating" is to raise the horizon. Measured before doing it:
**`request_log` holds 1,159,242 rows inside the 30-day window — ~38,000 a day, of which ~53% is the same
internal noise** (Render's own checks, a flat 840 rows an hour), and the module's own comment records why the
ceiling exists: the board's aggregates over ~783K rows took **10–21 seconds each** against an 8-second
statement timeout, which is what made one slow panel able to fail the whole board on 07.11.* **A year of rows
would multiply exactly those reads by twelve. So the ceiling stays, and the fact survives instead.**

**What was built.** `request_log_daily`: one permanent row per day, path, source, status and traffic-class —
*a few dozen rows a day instead of ~38,000, and never deleted itself.* **`main._request_log_retention` now
aggregates first and trims second, and the ordering is the whole point: if the rollup fails the pass deletes
NOTHING**, *rather than logging a warning beside a completed deletion — a deletion recorded in a field nobody
reads is indistinguishable from a successful aggregate, which is the exact failure this change exists to
prevent.* **The outcome is published in `/health` under `rollup`: `ok: false` means no deletion is happening,
which is a storage risk a reader has to be able to see, and `reason` carries the error's own words.** *Four new
meta keys are named in `DURABLE_META_KEYS`, because a stamp that describes the next process's deletion must
survive this one.* **And the noise predicate became ONE constant, `INTERNAL_TRAFFIC_SQL`** — *two copies would
have let the permanent aggregate and the live panel split the same traffic differently forever, and both
numbers would have looked right.*

**The guards, and the part that makes them worth something.** Twenty-six in
`tests/test_the_rollup_outlives_the_rows.py`: the aggregate counts what it says it counts, running it twice
counts once, **the aggregate SURVIVES the purge that deletes the rows**, the pass rolls up before it deletes,
a failed rollup deletes nothing, both heartbeat keys are durable, and `/health` publishes both halves.
*`scripts/prove_the_rollup_guard_refuses.py` then injected every defect — a purge that wipes the aggregate, a
pass that deletes after a failed rollup, a three-day lookback, a watermark that ignores its old end, and a
`/health` fallback literal written with the key the real block stopped using — and required each to go red;
all five did.* **And an EXISTING guard caught a real defect in the new SQL before any of that ran:** the first
version grouped by the aliases (`GROUP BY day, path, source, …`), and `test_group_by_survives_both_dialects`
refused it — *because `path`, `source` and `status_code` are also INPUT column names, so PostgreSQL would have
grouped by the raw nullable column while selecting `COALESCE(path, '')` and raised `GroupingError` on the first
NULL, while SQLite accepted it silently.* **That is the same dialect split that guard was written for on 14.09,
catching the same class a second time; the fix is `GROUP BY 1, 2, 3, 4, 5`, which names the SELECT expressions
themselves.** *The checker also learned one clause boundary — `ON CONFLICT` now terminates the group list,
because an `INSERT … SELECT … GROUP BY … ON CONFLICT` put a clause after it that the reader was parsing as part
of the grouping.*

**THEN THE SECOND TABLE, AND THE TWO DEFECTS THAT FINISHING IT FOUND — WHICH IS THE PART WORTH READING.**
`whaleflow_events` was on the "still deleted, no aggregate" list above for about an hour. *It is trimmed by
the same boot pass at the same 30 days, for a recorded reason: at the old $50k threshold it reached **427 MB
in under five days** and would have hit the 1 GB cap in about a week.* **The argument for keeping it is
weaker than the traffic ledger's and it is worth writing down honestly: whale transfers CAN be re-read from
Base — but a re-read needs an RPC endpoint, a block range and an archive node we do not pay for, while the row
in front of us was already verified against chain when it arrived.** *"It can be re-read from the chain" is an
argument about the chain, not about us.* So `whaleflow_daily` exists, keyed by `(day, threshold_usdc)` —
**because "whale" is not a property of a transfer but of a THRESHOLD, read live from the environment and moved
once already ($50k → $5M on 18.09.2026); a day aggregated at two bars is two rows, and `SUM(movements)` across
them answers no question at all while looking exactly like growth.** `/health` publishes it as `whale_rollup`
beside `rollup`, with `unit: "movements"` — *the count travels with its noun.*

1. **THE FIRST DEFECT: the rollup window was three days and the purge reaches thirty.** *The traffic rollup
   shipped that way hours earlier and its twelve guards were all green — because every one of them inserted
   its rows inside the window it was testing.* **On the real table that is 1,159,242 rows across 30 days: the
   first deploy would have frozen about a tenth of the history and then deleted the rest, so the change would
   have destroyed the information it was written to save.** *A guard that could not have seen it is not
   evidence that it was safe.* Fixed by making the window a **watermark** — every complete day not yet frozen,
   thirty of them on the first run, one on the next — and guarded by
   `test_the_first_run_reaches_the_whole_retained_history`: 25 days present, the pass called with its
   DEFAULTS, then the real purge and a question to the aggregate about what it still knows.
2. **THE SECOND DEFECT: a watermark that only asks what the NEWEST frozen day was skips an old hole for
   ever.** *Freeze three days once — with a small bound, or after a deploy that had one — and every later run
   starts at day 1, so days 4..30 are never aggregated and are deleted on schedule.* Fixed by comparing the
   OLDEST day in the source with the oldest day frozen; guarded by
   `test_a_bound_that_was_once_too_small_does_not_leave_the_old_days_behind`. **Both guards were watched
   refusing the defect they describe, in the same script as the other three.**
3. **A third came out of a wrong SHAPE rather than a wrong number:** `/health`'s fallback literal still said
   `calls` while the real block publishes `counted`, so a client reading `counted` would have worked all day
   and broken on the one response that means "we have not looked yet". *The guard is a static check of the
   literal against the real function's own output, and it is injected as a text substitution — because a
   fallback that is only ever asserted against an injected block is never read at all.*
4. **And one honest note about the window's own report:** the returned `days` is the LENGTH OF THE WINDOW, not
   the number of days that had rows in it, and `backfill` says whether this run covered history that had never
   been frozen. *The first version of that flag was inferred from the day being `None`, which reported every
   first run over a populated table as an ordinary one — the same class of wrong answer as the three-day
   window, in the log line that would have described it.*

**What is still deleted and now has no permanent aggregate, named rather than implied:** *DexScreener's
spreads, the price series we serve, and the censuses.* **They are the next three tables of the same shape, and
the argument for them is the same one that worked here: write down the part worth keeping, do not hoard the
part that costs.**

---

## §FK — The daily incident alarm was red on 30.12, and its red meant "the ledger could not be read" (31.12.2026)

**Found while finishing §FJ, by reading the mailbox rather than the repository:** the `Label windows` workflow's
`incidents` job failed on 30.12 at 12:46Z, and its annotation said only `Process completed with exit code 1`.
*That script has exactly one documented meaning for exit 1 — **an incident window on our chain contained a
refused settlement**, i.e. an outage that cost us a sale.* **Re-measured on 31.12 over the same nine windows
and their own recorded bounds: all clean, exit 0.**

**The run's own timing is the evidence.** *12:46:25 → 12:51:17 is four minutes and fifty-two seconds, which is
the poll loop giving up.* `build_demand_census._db` fails by `raise SystemExit("no complete DC payload …")`,
**and `SystemExit` is a `BaseException` — `except Exception` does not catch it and Python exits 1.** So a
transport failure and a lost sale were the same colour, and a reproduction on 31.12 hit the same path for real:
a ConnectionError storm and `exit=1`. **The guard already existed for the CREDENTIAL** — the workflow's own
comment records the 07.12 lesson, *"a missing secret is not a lost sale"* — **and that reasoning had been
applied to one of the four ways this check can fail.**

**What was fixed.** All three failures that mean "cannot measure" — the probe, the incident feed, and the window
measurement — now return **2**, and go through one `_cannot_check()` that says so in an `::error::` annotation
with the transport's own words. **And a red now carries its evidence into the checks UI:** the window, its
bounds, its own counts and its control, because *the job log needs admin rights on this repository — the reason
a 09.12 red was unreadable — and an annotation that says "exit code 1" is a prompt to go looking with nowhere
to look.*

**A SECOND, INDEPENDENT HOLE, real whatever the 30.12 cause was: a window that had not closed was judged.**
*`resolved_at` is null while an incident is live, so `windows()` ends it at the clock — and any refusal inside
it is our ordinary rate, about two a day, arriving rather than this incident's effect.* Those are now printed
**STILL OPEN — NOT JUDGED**, counted in a `NOT JUDGED` line, and left to the next daily run, *which reads the
same window once it has an end the clock did not write.* **The rule is asserted in both directions, because
"never fail on a live incident" is the same wolf-crying failure wearing the other coat: the same counts with the
window closed must still fail.**

**And `refused` stopped being the complement of `settled`.** *`authorised` means "credential arrived and
verified; outcome undetermined" — the store's own docstring for `record_payment_attempt` — so
`outcome <> 'settled'` was counting an unknown as evidence of a lost sale.* It is now
`IN ('rejected','settle_failed')`, with the third state counted separately **and printed**, because *a category
nobody can see is a category that decides a red.*

*15 → 17 guards in `tests/test_cdp_incident_windows.py`, including both new failure paths.* **What stays open
is whether the 30.12 red hid a real lost sale: that is not known and may never be.** *What is no longer open is
the class — an alarm whose failure mode was indistinguishable from the thing it alarms about.*

---

## §FL — The rollups shipped, and both halves failed live with the reason `"0"` (31.12.2026, third session)

**Read from the deployed service hours after §FJ was pushed, not from a test:** `/health` published
`rollup: {ok: false, reason: "0"}` and `whale_rollup: {ok: false, reason: "0"}` — and the production
`dashboard_meta` agreed with it: the call and bucket stamps empty, and `whaleflow_daily` with **zero rows**
against 55 days of whale data waiting to be frozen. *A feature that reports itself broken is a feature that
is broken; the question was only why.*

**The guard held, and that is why this was a stopped rollup and not a lost history.** *The ordering is the
whole design: aggregate first, delete second, and if the aggregate fails delete nothing.* With both halves
failing, **neither purge ran** — `request_log` and `whaleflow_events` were untouched for the hours the
service was up with a broken rollup. *The second defect of §FJ was found this way too; this is the first time
the guard was exercised by a failure we did not inject.*

**The cause, reproduced locally in one line.** `_rollup_start_day` read its row **by position** — `row[0]` —
and the row is a `sqlite3.Row` on SQLite but a **`dict`** under psycopg's `dict_row` in production, because
`_pg_open` sets that factory so panel readers can index by column name. **`row[0]` on a dict raises
`KeyError: 0`, and `str(KeyError(0))` is the string `"0"`** — which is what `/health` published as the
reason. *`"0"` is also what `str(KeyError("0"))` is not: the message of a numeric key error is the key itself,
so the failure arrived in the one field meant to describe it, naming nothing at all.* **A failure recorded in
a field that cannot describe itself is indistinguishable from a success, and this is the same class the
project has now met six times.** *The module's own comment records the mirror image of this trap — "tuple
indices must be integers" — from the day `dict_row` was added, which is why the fix is written next to it.*

**Why no test saw it.** Every guard in `tests/test_the_rollup_outlives_the_rows.py` ran on SQLite, where both
`row[0]` and `row["day"]` work. *A single-row read cannot be tested for this by testing the data; the dialect
is the thing that differs.* So the three new guards **fake the dialect and not the data**: the same SQL, the
same rows, handed back as `dict`s — over the request pass, the whale pass, and a **second** run, which is the
only run that reads the watermark at all.

**And a scanner over the whole module, because those three guards only cover the reads a test executes.**
`single_row_positional_offenders` walks the AST for every name bound to a single-row read — including through
the `row = rows or (None, None)` alias that actually shipped — and refuses an integer subscript of it.
*The scanner is fed the shipped code, not a tidy `row[0]`, because* **an absence of findings is only evidence
if the checker has been shown to find the thing** *— and its first version accused a `PRAGMA` comprehension in
a SQLite-only branch, which is the other half of the same lesson.* Five refusals became **seven** in
`scripts/prove_the_rollup_guard_refuses.py`, and the row-type one refuses with the deployment's own
`KeyError: 0` rather than with an assertion.

**Checked the same day, because this is a class and not an incident:** `crm_store`, `catalog_store` and
`research_store` — the other three stores that open Postgres with `dict_row` — contain **no positional
subscript of a row at all**, and now have the audit recorded rather than assumed.

**What is still true and unchanged by the failure:** the horizon stays at 30 days for the reason §FJ gives
(1,159,242 rows, aggregates at 10–21 s against an 8-second statement timeout), the facts survive in
`request_log_daily` and `whaleflow_daily`, and the count still travels with its noun.

### §FL, continued — the fix went live, and the two halves parted company

**The row-type fix deployed at 16:02Z, and reading `/health` ten minutes later showed one half working and
one half failing for a NEW reason** — which is the most useful shape a second failure can have:

* `whale_rollup` — **`ok: true`, `counted: 68923`, `buckets: 30`**, first stamp 16:02:34Z.
* `rollup` — `ok: false`, and the reason is no longer `"0"`: the production `dashboard_meta` held
  **`canceling statement due to statement timeout`**, written at 16:02:45Z.

**Measured, not guessed, and the measurement needed its own correction.** *The first two timings — 33.4 s
for one day and 66.3 s for the whole window — were unreadable, because a bare `SELECT 1` through the same
read-only job path costs 24.9 s: the job floor was most of both numbers.* **The second attempt put the
aggregate inside one statement between two `clock_timestamp()` calls and returned `-1 day, 23:59:59.999999`
for all three — a timing instrument that reports zero, which would have "proved" the rollup is free.** The
third version made the timestamp a column of the CTE that consumes the aggregate, so the order could not be
optimised away:

| statement | server time | rows |
|---|---|---|
| the whole 30-day window, one statement | **52.9 s** | 1,163,048 |
| the heaviest single day (2026-12-16) | **1.2 s** | 44,627 |
| the day 2026-12-30 | **0.9 s** | — |

**Against an 8-second `statement_timeout`, that is 6.6× over the line as one statement and 6.6× under it as
a day.** So the day became the unit: both rollups build one statement per day — about thirty on a first
boot, one or two afterwards — the whale pass left the shared link for the `background-heavy` pool (thirty
statements on the link every request waits on is the 08.11 defect by name), and the whale half got the same
shape although it passed, because at the $50k bar that feed reached 427 MB in under five days and a 30-day
window of it is the same failing statement waiting to happen.

**The guard is about the STATEMENT and not the clock:** *"the rollup is fast" is a claim about the machine;
"no statement this pass builds covers more than one day" is a claim about the code* — and a guard written
against total runtime passes on a fast machine and means nothing on a slow one. The refusal is the shipped
one-statement body, injected: **eight refusals observed.**

**And the deploy after that one worked, which is the only thing that closes this.** *`/health` across the
redeploy, 18:43–18:46Z on 31.12:*

```
18:43:38  rollup ok=false  reason "canceling statement due to statement timeout"
18:44:40  (the new process booting: the whale pass mid-flight)
18:46:43  rollup ok=TRUE counted=1136865   whale ok=TRUE   retention age=0.03h removed=5490
```

**Read from the database rather than from the service that wrote it:** `request_log_daily` holds **7,051
buckets and 1,136,865 calls** covering 01.12 → 30.12, and `whaleflow_daily` holds **30 buckets and 68,923
movements** over the same days. *`retention` moved from a 2.9-hour-old `removed: "240"` to
`age: 0.03h, removed: 5490` — the deletion running again, this time justified by an aggregate that exists,
which is the entire purpose of the change that failed twice on its way here.*

---

## §FM — The night the service was degraded, and the socket that died while the instance was frozen (01.01.2027)

**Read from `/health` before anything else on the first morning of 2027:** `status: degraded`,
`database.ready: false`, the chain monitor's last tick **15.3 hours old**, both rollups serving their "never
been recorded" fallbacks, and `/api/v1/settlements/export` answering **503**. *The settlement statement owed
to Sipiteno is read from that export, so the outage and the letter were the same morning's work.*

**Everything that was NOT the cause, ruled out with a reading rather than a guess.** *The database was up and
reachable from the job path the whole time:* the `dashboard_meta` rows written at 16:56:34Z were read back
intact, `request_log_daily` still held its 7,051 buckets and 1,136,865 calls, and `pg_stat_activity` showed
**8 of 103 connections used, nothing running longer than 5 seconds, and nothing blocked**. *And the rollups
were not the cause either: `request_log_rollup_error` was empty and `request_log_retention_removed` = 156,
both stamped 16:56:34–35Z — the boot pass after the last deploy had worked.*

**What it was:** `shared Postgres link busy for 2s; holder=blockchain-monitor held=272s` — one thread holding
the one shared link, the duration growing, with the server showing no statement of that age. *The instance had
been suspended overnight, and on resume the monitor's first durable write went into a socket that had died
during the freeze.* **Keepalives (30/10/3) and `tcp_user_timeout` (15 s) were already set and did not help:
a peer that acknowledges packets while the query reply is lost is indistinguishable from a healthy one — and
no server-side `statement_timeout` can fire on a statement the server never received.**

**A restart did not fix it; a deploy did.** *`POST /v1/services/{id}/restart` answered 200 and produced no
boot — no "Background threads started" after 16:50Z, and the same wedged process kept answering with the same
frozen monitor.* Forcing a deploy made a fresh process and `/health` returned to `ok` with
`database.ready: true` inside ninety seconds. **The lesson for the next outage is in the log and not in the
API's status code: a restart that leaves no boot line did not happen.**

**The fix is "do not trust a link that has not been used for a long time"** — *not "detect the dead socket",
because the measurement above says that cannot be done reliably.* `PG_IDLE_RECONNECT_SECONDS` (300) discards
a link idle past the bound before it is handed to a caller, so the first caller after a resume pays one
reconnect instead of a hang. *The rebuild is skipped while the statement lock is held, so a connection another
thread is executing on is never closed underneath it; the old socket goes to a daemon thread because `close()`
on such a socket can itself block; and `_run` stamps the link as used on every statement, or a link serving a
poll every 45 seconds would look idle after five minutes and be rebuilt for nothing.* **Four guards, and
`scripts/prove_the_link_guard_refuses.py` puts the shipped body back — `closed` and `broken` only — and
requires the guard to go red: two refusals observed.**

**And the limit of that fix, stated rather than implied:** *if a statement is already hung on a dead socket,
the rebuild cannot help — the hung holder still owns the lock.* **What clears that case is a hold bound with
a way to break the read, and `socket.shutdown()` on a duplicated descriptor is the only primitive that
reliably unblocks a reader on a socket whose peer has gone** — `Connection.close()` is not it, which is why it
is written down as the next step rather than pretended to be done. *The same outage also produced the morning's
second piece of work: the statement to Sipiteno, whose export had been unavailable for fifteen hours.*

---

## §FN — An outside audit moved our largest "external" payer into the crawler class, and the number went down (01.01.2027)

**The exchange with Sipiteno was about nine undelivered settlements. It produced one thing we had not asked
for.** *Their reply, after we named the nine: "your three December payments from `0xeda6…d776` came from a
wallet we know as a catalogue tracker."*

**Checked before accepted.** *Our ledger: that address settled **16** times, not three — across **10 distinct
routes**, 10.12 → 31.12, one or two a day, $0.005–$0.01 each, $0.105, every one delivered.* **A buyer walks one
route; this walks the list.** *It is also our largest December payer, which is why the check was worth doing
rather than filing.*

**Why our fingerprint never caught it, and this is the part that outlives the label.** Every other `sampler`
in `KNOWN_PAYERS` was found by **outgoing fan-out** — 50 or more distinct receivers in 30 days, the shape of an
indexator paying everybody. **This one pays ONE seller across that seller's whole published catalogue, so its
fan-out is us — and to a fan-out test it looks like a loyal customer.** *The label is `sampler` (the class
means "crawl infrastructure, a heartbeat, not demand"), the second fingerprint is named beside the first, and
`identified_by` records that a third party saw it while our ledger confirmed the shape.* **The guard
`test_every_known_payer_label_carries_its_evidence` refused the label until its evidence entry existed — the
second time this week one of our own guards caught a change in progress.**

**The consequence, stated because it is a published number moving DOWN:** `external` loses a payer and 16
settlements — from **18 payers / 57 settlements / $0.516** to roughly **17 / 41 / $0.411** — and `sampler`
rises to about **5 / 43 / $0.237**. **A crawler is not demand, and the honest direction for a seller's own
number is down.** *This is the second reclassification that shrank the figure this project quotes about
itself, and both came from asking what class a payment belonged to rather than how large it was.*

**And the offer that came with the correction, which is the first concrete thing this exchange has produced
beyond the audit itself:** *they propose storing each response against the transaction that settled it,
marking settled payments that were never delivered, and letting the buyer retrieve the result without paying
again — for `/api/v1/signal`, free sample first, paid only after verification.* **That is aimed exactly at the
one real customer failure in our ledger.** *The design is accepted; how a paid payload is stored is ours to
decide, because that is a retention question and not a courtesy.*

---

## §FO — Glama Router: the mention, the key they require, and the one channel that brings its own buyers (01.01.2027)

**The `@everyone` in Glama's Discord that the owner was notified about was a product launch, and it is the
most concrete distribution this project has been offered.** *MCP Router: sellers choose tools and prices,
keep **80%**, are paid monthly through Stripe for sales at least 30 days old, and — the part that matters —
**"buyers pay with their Glama balance, so they don't need to sign up for your service."*** **That is the
blocker this project could not solve from its own side:** *a stranger cannot try anything without first
holding USDC on Base, and there is no funded buyer wallet.* **Bulgaria is in the payable list.** *A call that
fails or returns nothing costs the buyer nothing and pays us nothing, and we may declare in our own words
which other answers are free — so the `settled`-but-never-delivered problem is handled in the buyer's favour
by their design rather than by our promise.*

**Their requirement, built to the letter.** *`GLAMA_KEY` on our server, `X-Glama-Key` on every paid call,
and the tools we sell must "turn down calls without it" — as a tool error (`isError: true`), never an
ordinary result, with their own wording and the tool's name at the end.* **What went in:** `_is_glama_request()`
*(hmac compared, never logged, never echoed)*; the paywall treats a valid key as already paid and records the
call as `source: glama`; the MCP dispatcher refuses the sold tool without the key and serves it with one by
forwarding to the route with the same header — *so a buyer through Glama gets byte for byte what a payer
would have got.*

**AND IT IS INERT UNTIL WE OPT IN, deliberately.** *`GLAMA_SOLD_TOOLS` is empty unless we put a tool up for
sale there, so this shipped without changing one thing for anybody.* **A bound that starts refusing a working
tool the day it deploys is worse than no bound at all** — *the day a tool is listed with them is the day it
starts asking for their key.* **Ten guards, and two refusals proven** — *and the proof's first run counted an
`AttributeError` from a mistyped test name as a refusal, which is the same defect the project keeps meeting
in other clothes: **an error is not a refusal**, and `refuses()` now accepts only the guard's own assertion.*

**One step each, and then it sold.** *The owner copied Glama's key into `secrets/glama_router_key.txt`; I set
`GLAMA_KEY` and `GLAMA_SOLD_TOOLS=get_trading_signal` on Render and **forced the deploy that picked them up —
an environment change does not reach a running process by itself, and the first verification read the old
behaviour and said so**; Glama ran the tool, confirmed the answer buyers would see, and accepted the terms.*
**`get_trading_signal` went ON SALE at 18:10 Sofia on 01.01.2027 at $0.01** — *and their gateway had already
called us twice with the key, `Glama/1.0 (+https://glama.ai/bot)` at 15:58:52Z and 16:00:55Z: `/mcp` 200, our
forward to `/api/v1/signal` 200, every call labelled `source: glama` in our own ledger.* **That is the first
channel in which an agent that is not ours can pay for our data without holding a wallet**, and the thing to
watch is the first `source: glama` call that is not a test — *beside the 80% that becomes payable thirty days
later.*

**One sentence is still owed to them in that thread: our direct HTTP routes keep selling on x402 exactly as
they do now** — *the Router takes the MCP tool path, not the API, and nobody should discover that from a
comparison later.*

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

*Last updated: 31.12.2026.*
