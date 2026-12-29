# SWEEP — 29.12.2026. Every open task, promise, obligation, question and contradiction found in this repository's documents

**Why this file exists.** The owner's instruction of 29.12.2026, translated from the Bulgarian he said it
in: *"when you finish all the tasks, you consolidate absolutely all of them without dropping anything —
these droppings cost us everything; check everything backwards for what it was."* **The quotes in this
file that were spoken or written in Bulgarian are given in translation**, because this repository's
documents are English; the Bulgarian originals live in the files cited beside each one.

**What was read, and how (so a later reader can tell a full read from a sample).**

* Read **in full, line by line**: `AGENTS.md`, `HANDOVER.md`, `README.md`, `TASK.md`,
  `docs/OPEN_TASKS.md`, `docs/INDEX.md`, `docs/ACTION_BOARD.md`, `docs/NEXT_ACTIONS.md` (lines 1–812 and
  860–997 read directly; 813–859 reached by search only), `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md`,
  `docs/TASKS_AFTER_BUYER_AUDIT.md`, `docs/TASKS_CONSOLIDATED_20DEC.md`,
  `docs/TASKS_20DEC_PRICES_APPROVED.md`, `docs/JOINT_NOTE_DRAFT.md`, `docs/PHAROS_PACKAGE.md`,
  `docs/WATCH_LIST.md`, `docs/DEMO_CAVEAT_AND_ORDER_20DEC.md`, `docs/FOCUS_21DEC_AND_FORESIGHT.md`,
  `docs/INSTRUCTIONS_FOR_NEXT_SESSION.md`, `docs/SESSION_2026-12-25_THE_OUTSIDE_ANSWERED.md`,
  `docs/SESSION_2026-12-28_FIRST_PURCHASE.md`, `docs/SESSION_2026-12-28_NO_MORE_AI_VENDORS.md`,
  `docs/SESSION_2026-12-28_NOBODY_LINKS_TO_US.md`,
  `docs/SESSION_2026-12-28_THE_INBOX_WE_NEVER_OPENED.md`, **every file in `docs/DRAFTS_for_owner/`**
  (18 files), **every file in `docs/POSTED/`** (9 files), `docs/OFFICE_HOURS_BRIEF.md`,
  `docs/TOMORROW.md:70–132`, `docs/DISTRIBUTION_STATUS.md:70–92`, `docs/CONTEXT_AND_ROADMAP.md:431–488`,
  `docs/XONA_MERCHANT_LISTING.md:60–88`, `docs/ACP_MARKETPLACE_PLAN.md:94–138`,
  `docs/ROLLING_10_DAYS.md:1–150` and `:755–914`, `docs/TASKS_SESSION_6.md:150–189`,
  `docs/SESSION_REPORT_19DEC.md:90–134`, `docs/REPORT_2026-11-04_WORK.bg.md:140–189`.
* Read **by search only** (line numbers below are real, but the surrounding text of these files was not
  read end to end): `docs/OUTREACH_DRAFTS.md` (6,154 lines; only the sections cited),
  `docs/VISIBILITY_MEASURED.bg.md` (1,345 lines), `docs/PERFORMANCE_AND_ARCHITECTURE_AUDIT.md`,
  `docs/DIRECTORIES.md`, `docs/LISTING_CHANNELS_AUDIT.md`, `docs/REGISTRY_STATUS.md`,
  `docs/PULSE.md`, `docs/OPENBOT_AND_AGENTCORE.md`, `docs/GRANT_STEP_BY_STEP.md`,
  `docs/GRANT_SUBMISSION_PACK.md`, `docs/VISIBILITY_AND_TRAFFIC_STRATEGY.md`, `docs/QUICK_START.md`,
  `ops/production_readiness_checklist.md`, `PRODUCTION_DEPLOYMENT_REPORT.md`, the `docs/*REPORT*.bg.md`
  series, `docs/TASKS_SESSION_5/7/8/9.md`, `docs/TASK_BUYER_AGENT.md`, `docs/TASK_FORESIGHT_REVIVAL.md`,
  `docs/MY_RECURRING_MISTAKES.md`, `docs/SCOREBOARD.md`.
* **Not read at all**: anything outside the repository; the private record `kristo-intelligence-data`
  (deliberately private — `HANDOVER.md:9–11`); `secrets/*` and `.env` (forbidden by `AGENTS.md` §5);
  `docs/archive/`, `docs/evidence/`, `docs/weekly/` beyond the one grep hit; the JSON/log/binary files.

**How many rows, and how that was checked.** **179 rows, numbered 1 to 179 with no gap.** The count was
taken from the table itself (rows matching `^\| <number> \|`) rather than from a running total, and the
highest number equals the number of rows — *so a later reader can re-count and get the same answer, which
is the only reason to state a count at all.* **The first draft of this file said 168 while the table
beside it held 179, and that is recorded here rather than quietly corrected: a counter that disagrees
with its own list is this project's most expensive recurring defect, and this file is not exempt.**

**A truncation warning about this table.** 179 rows is what a full read of the list-bearing documents
produced. `docs/OUTREACH_DRAFTS.md` alone is 6,154 lines and was searched rather than read, so **this
table is not proof that no item remains** — it is proof of what these documents say.

**Where these rows are ordered.** `docs/OPEN_TASKS.md` is the priority order over this table, and every
row number below is referenced there. `scripts/check_task_coverage.py` is the guard that both statements
are true: it refuses when a row here has no home there, and it prints the two counts side by side so that
a mismatch is visible before anyone believes the list.

| # | item (one line, imperative) | where it is recorded (`file:line`) | who it waits on | anything with a date | looks open or already done? |
|---|---|---|---|---|---|
| 1 | Pay Ernest the 15.0001 USDC invoice of 24.12, or say plainly why not | `docs/OPEN_TASKS.md:42-48`; `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:83-96,197`; `docs/SESSION_2026-12-28_THE_INBOX_WE_NEVER_OPENED.md:98` | us / owner (money) | invoice 24.12 15:12Z; 4 days old at the 28.12 rebuild | **open — and HALF DONE, which the row's own wording hides.** *The reply ("what happened, and three ways forward") was SENT on 28.12 and read back out of `[Gmail]/Enviados`; what remains is the payment, which is the owner's money decision. Verified 29.12* |
| 2 | Fix `docs/PAYERS_MEASURED.md:28-29`, which describes the 15.0002 invoice as the 15.0001 one | `docs/OPEN_TASKS.md:47-48`; `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:92-96` | us | — | **done — and the STALE part was the citing line, not the file.** *Verified 29.12: `docs/PAYERS_MEASURED.md:29-35` already records the correction in full (the paid invoice is 15.0002 on 01.12, tx `0x56373299…5eb51fc6`; the 15.0001 is the unpaid December one). `docs/OPEN_TASKS.md` was still asking for a fix that had been made* |
| 3 | Send Sipiteno the 5 January revenue statement, both ways | `docs/OPEN_TASKS.md:49-52,217`; `docs/POSTED/reply_sipiteno.md:11`; `docs/POSTED/reply_sipiteno_28dec.md:1-10` | us | **05.01.2027** | **open** |
| 4 | Name the settled-never-delivered calls individually in that statement, with the count read from the pinned export | `docs/OPEN_TASKS.md:52`; `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:109-116`; `docs/POSTED/reply_sipiteno_28dec.md:7` | us | by 05.01.2027 | **open — and the NUMBER MOVED on 29.12.** *"Six" was a windowed count: the free pinned `/api/v1/settlements/export` reads `count 220 / delivered 211 / settled_not_delivered_count 9` at 15:40Z, with the nine rows running 16.09→27.11 and six of them on or after 09.11. The statement says "nine since 16 September, six since 9 November"; the "one of them a real customer" half needs re-deriving from the local ledger, since the export carries no payer address* |
| 5 | Publish the joint note between Kristo and Sipiteno | `docs/TASKS_CONSOLIDATED_20DEC.md:102-106`; `docs/JOINT_NOTE_DRAFT.md:3,81,149`; `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:98-104`; `docs/SESSION_2026-12-25_THE_OUTSIDE_ANSWERED.md:145` | third party (Sipiteno v3 numbers) | Matthew Brace waiting, no date | **open** |
| 6 | Leave Argus Lab's paid pilot open for their decision | `docs/OPEN_TASKS.md:53-55,234`; `docs/POSTED/reply_argus.md:18` | third party | 19 days old 28.12 | **open** (answered 28.12) |
| 7 | Wait on Handora's answer to the three questions | `docs/OPEN_TASKS.md:56-58,235` | third party | 9 days old 28.12 | **open** |
| 8 | Add more endpoints to the Handora shelf, or delist | `docs/OPEN_TASKS.md:170-173` | us | listing live 28.12 | **open** |
| 9 | Send Tickspan the free receiver report promised in §CI | `docs/OPEN_TASKS.md:65-67`; `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:129-136`; `docs/TASKS_CONSOLIDATED_20DEC.md:98` | us | their case arrived 19.12 05:18 | **open** |
| 10 | Send Pharos the sample and the licence note | `docs/OPEN_TASKS.md:68-70`; `docs/PHAROS_PACKAGE.md:3`; `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:121-127` | us | promise was "the same day" | **done 29.12** (`docs/PHAROS_SAMPLE.json`, sent as §CQ; ten days late and the reason was our own wallet arithmetic) |
| 11 | Reply to Redzad's 30-day-late probe request | `docs/OPEN_TASKS.md:71-73,239`; `docs/POSTED/reply_redzad.md:1-44` | third party (their word) | asked 28.11, answered 28.12 11:26Z | **done (stale in `docs/OPEN_TASKS.md:71`)** |
| 12 | Run the ingest-side GET/POST measurement promised to minia2auk | `docs/OPEN_TASKS.md:74-77,242`; `docs/POSTED/reply_minia2auk.md:9` | us | 18 days old 28.12 | **done 29.12** (`docs/INGEST_METHOD_MEASUREMENT.json`, `scripts/ingest_method_measurement.py`; posted as comment 8187604371) |
| 13 | Decide whether to keep or drop the Obols trial | `docs/OPEN_TASKS.md:78-79`; `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:202` | us | their note 18.12 | **open** |
| 14 | Send the stale-claim correction ("seven paid routes, $0.005 to $0.05") to the recipients still holding it | `docs/OPEN_TASKS.md:85-107`; `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:27-35,41-56` | us | changed 26.11; ~20 recipients | **open** |
| 15 | Stop quoting 457 agents / 1,246,641 requests / 135 attempts anywhere | `docs/OPEN_TASKS.md:90-91`; `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:58-72` | us | window rolled past retention | **open (prohibition recorded)** |
| 16 | Correct or retire the refusal-census figures sent to PayAI ("134 settled, 63 refused") | `docs/OPEN_TASKS.md:92`; `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:74-81` | us | letter 11.12 | **open** |
| 17 | Move the Sipiteno/PaidByBots thread into `docs/OUTREACH_DRAFTS.md` | `docs/OPEN_TASKS.md:108-112`; `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:155-166` | us | exchange 25–26.12 | **open** |
| 18 | Add PaidByBots to `docs/OPEN_TASKS.md` as a live commercial agreement | `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:165-166` | us | 15% revshare agreed 25–26.12 | **open** |
| 19 | Take the monthly census snapshot — an operator duty with no scheduled runner | `docs/OPEN_TASKS.md:122-126,225-226`; `docs/ROLLING_10_DAYS.md:853-859` | us (operator) | **20th of each month** | **open** |
| 20 | Replace the hashing embedder, or accept the foresight corpus cannot merge on meaning | `docs/OPEN_TASKS.md:127-131` | us | measured 28.12 | **open** |
| 21 | Sweep every published machine surface against `X402_PAID_ENDPOINTS` | `docs/OPEN_TASKS.md:262` | us | — | **open** |
| 22 | Trim 65 bytes for the ninth MCP tool, or write an 85-character description | `docs/OPEN_TASKS.md:263` | us | registry cap 4,096 bytes | **open** |
| 23 | Add a rollup table for `request_log`, and a path for the 5 settlements with no route | `docs/OPEN_TASKS.md:264` | us | 20% of external revenue unattributable | **open** |
| 24 | Cache the FAILURE in the `/health` dependency read | `docs/OPEN_TASKS.md:265` | us | — | **open** |
| 25 | Replace the bulk/person mail heuristic with a signal that does not depend on punctuation | `docs/OPEN_TASKS.md:266` | us | Carl's letter, 28.12 | **open** |
| 26 | Catch a paid call during a CDP incident to prove the fallback carries traffic | `docs/OPEN_TASKS.md:267` | time | four windows measured, all UNEXERCISED | **open** |
| 27 | Give `docs/INDEX.md`'s "Last change" line a writer, or delete it | `docs/OPEN_TASKS.md:268`; `docs/INDEX.md:7-10` | us | was five weeks stale on 28.12 | **open** |
| 28 | Name the common factor of the three tests that fail in a full run | `docs/OPEN_TASKS.md:269`; `docs/DRAFTS_for_owner/REPORT_2026-12-28.bg.md:89-92` | us | 28.12, run 1 of 2 | **open** |
| 29 | Paste the Glama description correction (§CK2) — one paste | `docs/OPEN_TASKS.md:137-142`; `docs/DRAFTS_for_owner/OWNER_STEPS.md:259-312`; `docs/TASKS_CONSOLIDATED_20DEC.md:110-114` | owner | open since ~02.12 | **owner** |
| 30 | Decide PR #13219: leave it open and stop following up | `docs/OPEN_TASKS.md:143-146`; `docs/SESSION_2026-12-28_NOBODY_LINKS_TO_US.md:124-126` | us / owner | 122 days open; spoke last 28.12 | **open** |
| 31 | Send a second nudge on `awesome-x402` #1308 asking for a decision | `docs/OPEN_TASKS.md:147-149`; `docs/SESSION_2026-12-28_NOBODY_LINKS_TO_US.md:44` | us | open since 24.08 (126 days) | **open** |
| 32 | Watch PayAI `docs#122` (eight rows on the retired address; `?payTo=` case bug) | `docs/OPEN_TASKS.md:150-151,238` | third party | filed 01.12 | **open** |
| 33 | Re-check the dead host named in `x402scan` #1340 after the delist | `docs/OPEN_TASKS.md:152-153` | us | — | **open** |
| 34 | Re-run Optitransfer's conformance over the whole surface, or restate what the badge covers | `docs/OPEN_TASKS.md:154-156`; `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:146-153` | us | attestation 13.12; four routes added after | **open** |
| 35 | Answer the maintainer's review on #4508, then wait | `docs/OPEN_TASKS.md:64-75`; `docs/ROLLING_10_DAYS.md:788` | third party (after us) | opened 28.11; rebased 29.11; **reviewed `CHANGES_REQUESTED` 15.12 and never read** | **done 29.12 — both requested changes in the signed `e7312cbbea`, the reviewer answered by name in comment `8188031224`; re-request refused (404, non-collaborator)** |
| 36 | Post the `x402#4127` comment (staleness digest; unit of a settlement count) | `docs/DRAFTS_for_owner/comment_for_x402_4127.md:5-6`; `docs/OPEN_TASKS.md:241` | owner | — | **owner** |
| 37 | Watch Lumière PayCheck's paused queue | `docs/OPEN_TASKS.md:244` | third party | filed 02.12 | **open** |
| 38 | Rotate the production Base RPC key that was published on 04.12 | `docs/OPEN_TASKS.md:184-188`; `docs/DRAFTS_for_owner/OWNER_STEPS.md:12-69` | owner | published in `84b44e8`, 04.12.2026 | **deferred by the owner (see `docs/DRAFTS_for_owner/OWNER_STEPS.md:73-80`) — still listed as open in `docs/OPEN_TASKS.md:184`** |
| 39 | Mint a GitLab `read_api` token so the second pipeline can be read | `docs/OPEN_TASKS.md:189-190`; `docs/DRAFTS_for_owner/OWNER_STEPS.md:212` | owner | — | **open** |
| 40 | Set `DATABASE_URL` as a GitHub repository secret | `docs/OPEN_TASKS.md:191-192`; `docs/DRAFTS_for_owner/OWNER_STEPS.md:212` | owner | — | **open** |
| 41 | Delete the four retired secrets on the private `foresight-oracle` | `docs/OPEN_TASKS.md:193-194`; `docs/DRAFTS_for_owner/REPORT_2026-12-28.bg.md:101` | owner | — | **open** |
| 42 | Buy a domain, about $10 | `docs/OPEN_TASKS.md:195-198`; `docs/SESSION_2026-12-28_NOBODY_LINKS_TO_US.md:128`; `docs/SESSION_2026-12-25_THE_OUTSIDE_ANSWERED.md:139-141` | owner | blocks three things | **open** |
| 43 | Post the four X posts (`@aiagentsarchive`, `@x402` reply, Base post, Stripe post) | `docs/OPEN_TASKS.md:204`; `docs/DRAFTS_for_owner/OWNER_STEPS.md:316-361`; `docs/ROLLING_10_DAYS.md:911` | owner | figures perish daily | **open** |
| 44 | Finish the credit applications (Microsoft stopped at "no subscription"; AWS and Google open) | `docs/OPEN_TASKS.md:205-206`; `docs/SESSION_2026-12-25_THE_OUTSIDE_ANSWERED.md:138` | owner | — | **open** |
| 45 | Decide 402reviews seeding (who pays, how much) | `docs/OPEN_TASKS.md:207-209`; `docs/DRAFTS_for_owner/OWNER_STEPS.md:84-162` | owner | — | **open — two documents disagree about the direction of payment** |
| 46 | Create the Explee API key (a new credential in the owner's name) | `docs/OPEN_TASKS.md:210-211`; `docs/NEXT_ACTIONS.md:156-159,805`; `docs/ROLLING_10_DAYS.md:784` | owner | — | **open** |
| 47 | Meet the 29.12 payer-label expiry | `docs/OPEN_TASKS.md:215-216,252` | time | **29.12.2026** | **open — alarm exists (`scripts/remeasure_labels.py --check`)** |
| 48 | Decide the AI Lounge Pro trial | `docs/OPEN_TASKS.md:218,254`; `docs/DRAFTS_for_owner/AI_LOUNGE_STEPS.md:369-372` | owner | **07.01.2027** | **open** |
| 49 | Decide x402 North America 2027 early registration ($299) | `docs/OPEN_TASKS.md:219-221,255` | owner | **08.01.2027** | **open** |
| 50 | Take the January census snapshot | `docs/OPEN_TASKS.md:222-226,256` | us | **20.01.2027** | **open** |
| 51 | Reach the one measure: one payment from a stranger, for something expensive | `docs/OPEN_TASKS.md:279-281`; `docs/FOCUS_21DEC_AND_FORESIGHT.md:23` | time | **20.01.2027** | **open** |
| 52 | Edit the Glama description from three tools to eight | `docs/DRAFTS_for_owner/OWNER_STEPS.md:271-297`; `docs/TASKS_CONSOLIDATED_20DEC.md:110-114` | owner | stale since 03.11 | **owner** |
| 53 | Create the GitLab weekly pipeline schedule (`0 6 * * 1`) | `docs/DRAFTS_for_owner/OWNER_STEPS.md:216-255` | owner | 99 of 400 minutes left | **owner** |
| 54 | Publish the AI Lounge member product, stars and biography | `docs/DRAFTS_for_owner/AI_LOUNGE_STEPS.md:27-30,285-362` | owner | — | **owner** |
| 55 | Submit the AI Lounge launch form | `docs/DRAFTS_for_owner/AI_LOUNGE_STEPS.md:156-207` | owner | free until **31.12.2026** | **owner** |
| 56 | Book Base office hours (a Google Form, traction question first) | `docs/DRAFTS_for_owner/OFFICE_HOURS_BRIEF.md:3,10` | owner | sessions every Friday | **owner** |
| 57 | Post the three Discord messages (Glama support, PayAI `#general`, Coinbase `#help`) | `docs/DRAFTS_for_owner/discord_messages.md:24,38,65` | owner | — | **owner** |
| 58 | Post the X reply to `@xpayllc` | `docs/DRAFTS_for_owner/reply_to_xpayllc_micro_payments.md:35-39` | owner | post 28.12, 17.3K views | **owner** |
| 59 | Post the Reddit replies (nohumans, recipient-check, r/defi) | `docs/DRAFTS_for_owner/POST_THIS_nohumans_reply.md:1-7`; `docs/DRAFTS_for_owner/reply_to_r_x402_recipient_check.md:8-9`; `docs/DRAFTS_for_owner/reply_to_r_defi_stablecoin.md:7` | owner | — | **owner** |
| 60 | Post the reply to `@notorious_d_e_v` | `docs/DRAFTS_for_owner/note_to_notorious_dev.md:3-5` | owner | prepared 08.12 | **owner** |
| 61 | Post the CipherHouse case-study reply | `docs/DRAFTS_for_owner/reply_to_cipherhouse_case_study.md:4-5`; `docs/TASKS_AFTER_BUYER_AUDIT.md:329` | owner | — | **owner** |
| 62 | Send the PayAI offer letter | `docs/DRAFTS_for_owner/offer_to_payai.md:6` | owner | prepared 11.12 | **owner** |
| 63 | Put the three Base office-hours questions to the Base team | `docs/DRAFTS_for_owner/OFFICE_HOURS_BRIEF.md:34-58` | owner | asked at the session booked in row 56 | **open** |
| 64 | Post the reply to `axveritasprotocol` on PR #4508 | `docs/DRAFTS_for_owner/reply_to_pr4508.md:6-7` | owner | asked 11.12 01:30Z | **already posted 18.12 — this row was stale; the real owed item was the review, see #35** |
| 65 | Delete `GLM_API_KEY` / `OPENROUTER_API_KEY` from Render | `docs/SESSION_2026-12-28_NO_MORE_AI_VENDORS.md:95-99` | owner | — | **owner (nothing reads them)** |
| 66 | Fix the Foresight weekly schedule, which has never fired | `docs/SESSION_2026-12-28_NOBODY_LINKS_TO_US.md:8-26,121-123` | owner | Mondays 21.12 and 28.12 missed | **owner** |
| 67 | Perform the four repository clicks (invite → private → private → delete) | `docs/TASKS_CONSOLIDATED_20DEC.md:67-85`; `docs/DEMO_CAVEAT_AND_ORDER_20DEC.md:45-64` | owner | order matters for the first two | **owner** |
| 68 | Accept or fix the two-process deploy overlap | `docs/NEXT_ACTIONS.md:868` | us | — | **open (harmless)** |
| 69 | Decide whether `autoDeploy` should be a build filter instead of on | `docs/NEXT_ACTIONS.md:869` | us | — | **open** |
| 70 | Store the measurement window inside `KNOWN_PAYERS` labels | `docs/NEXT_ACTIONS.md:871` | us | promised publicly on #4367 | **open** |
| 71 | Explain the twenty on-chain transfers with no `payment_guards` row | `docs/NEXT_ACTIONS.md:872`; `docs/JOINT_NOTE_DRAFT.md:57-67` | us | measured 18.12.2026 | **open** |
| 72 | Run the pulse a second time so a real delta exists | `docs/TASKS_AFTER_BUYER_AUDIT.md:49-50` | time | first run 17.12 | **open** |
| 73 | Establish the CDP search baseline of 11 of 20 buyer-intent words | `docs/TASKS_AFTER_BUYER_AUDIT.md:150-152` | us | — | **open** |
| 74 | Pay a canary through the alias paths (~$0.05) so they enter the Bazaar | `docs/TASKS_AFTER_BUYER_AUDIT.md:154-157` | us | — | **open** |
| 75 | Change the 401 status code used for a funds failure | `docs/TASKS_AFTER_BUYER_AUDIT.md:175-177` | us | moves a published contract | **open** |
| 76 | Catch the next Render job failure rather than predict it | `docs/TASKS_AFTER_BUYER_AUDIT.md:214-223` | us | failed once, 16.12 10:05 | **open** |
| 77 | Continue the buyer-reputation record (0 of 10 external payers organic) | `docs/TASKS_AFTER_BUYER_AUDIT.md:235-278` | us | window 17.11–17.12 | **open** |
| 78 | Ask Agent Economy Report for their list | `docs/TASKS_AFTER_BUYER_AUDIT.md:326-327` | us | — | **open** |
| 79 | Claim the x402apis listing by pasting the token and pressing Verify | `docs/TASKS_AFTER_BUYER_AUDIT.md:320-323`; `docs/INSTRUCTIONS_FOR_NEXT_SESSION.md:17-18` | owner | — | **open — one document says it is already claimed** |
| 80 | Wait on Xona: whether x402 services on Base are planned | `docs/TASKS_AFTER_BUYER_AUDIT.md:325` | third party | — | **open** |
| 81 | Implement the `RELAYER` flag (1,000+ outgoing transfers to distinct addresses) | `docs/INSTRUCTIONS_FOR_NEXT_SESSION.md:14-15,81-83`; `docs/SESSION_REPORT_19DEC.md:98-100` | us | agreed with Sipiteno 19.12 | **open** |
| 82 | Measure the share of payers with a second settlement within seven days | `docs/INSTRUCTIONS_FOR_NEXT_SESSION.md:85-87`; `docs/SESSION_REPORT_19DEC.md:102-106` | us | — | **open** |
| 83 | Give Sipiteno the cause of our twenty unrecorded rows | `docs/INSTRUCTIONS_FOR_NEXT_SESSION.md:89-91` | us | promised 19.12 | **open** |
| 84 | Make the receiver address readable from one source everywhere | `docs/INSTRUCTIONS_FOR_NEXT_SESSION.md:93-94`; `docs/SESSION_REPORT_19DEC.md:116-119` | us | mistyped three times in a week | **open** |
| 85 | Prove the two new guards red without their fix | `docs/SESSION_REPORT_19DEC.md:112-114` | us | — | **open** |
| 86 | Fix or bound the 90-day full-history chain read | `docs/SESSION_REPORT_19DEC.md:121-123` | us | published to Sipiteno as a limit | **open** |
| 87 | Record the initial forecast probability and score that value | `docs/SESSION_2026-12-25_THE_OUTSIDE_ANSWERED.md:68,75-79,134-135` | us | — | **open** |
| 88 | Read the next Foresight run's summary | `docs/SESSION_2026-12-25_THE_OUTSIDE_ANSWERED.md:136-137` | us | — | **open** |
| 89 | Add a 30-to-90-day forecast cohort | `docs/SESSION_2026-12-25_THE_OUTSIDE_ANSWERED.md:80` | us | — | **open** |
| 90 | Publish a baseline beside the Brier score | `docs/SESSION_2026-12-25_THE_OUTSIDE_ANSWERED.md:81` | us | — | **open** |
| 91 | Check whether Foresight still runs | `docs/FOCUS_21DEC_AND_FORESIGHT.md:121-123` | us | not run since 19.12 | **open** |
| 92 | Decide what Foresight produces that can be sold, and to whom | `docs/FOCUS_21DEC_AND_FORESIGHT.md:124-126` | owner / us | — | **open** |
| 93 | Take a paid canary on `/api/v1/receiver-check` echoing the bazaar extension | `docs/FOCUS_21DEC_AND_FORESIGHT.md:127-130` | us | — | **open** |
| 94 | Build the `$25` census-delta route | `docs/TASKS_20DEC_PRICES_APPROVED.md:36-52`; `docs/DEMO_CAVEAT_AND_ORDER_20DEC.md:33` | us | price approved 20.12 | **done (stale in `docs/DEMO_CAVEAT_AND_ORDER_20DEC.md:33` — `README.md:108` prices it live)** |
| 95 | Run `x402conf resource` against `/api/v1/receiver-check` | `docs/TASKS_CONSOLIDATED_20DEC.md:95`; `docs/DEMO_CAVEAT_AND_ORDER_20DEC.md:73` | us | — | **open** |
| 96 | Send the free receiver-check sample to tjxoals | `docs/TASKS_CONSOLIDATED_20DEC.md:97`; `docs/TASKS_20DEC_PRICES_APPROVED.md:90` | us | before any payment | **open** |
| 97 | Rewrite the four line-count tests to check the pointer, not the length | `docs/TASKS_CONSOLIDATED_20DEC.md:47-63`; `docs/DEMO_CAVEAT_AND_ORDER_20DEC.md:80-81` | us | — | **open** |
| 98 | Re-run the funding trace on the seven unmeasured payers | `docs/TASKS_CONSOLIDATED_20DEC.md:38-43`; `docs/TASKS_20DEC_PRICES_APPROVED.md:73-82`; `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:113-119` | us | RPC budget limited the first run | **open** |
| 99 | Date and split every total read from `payment_attempts` before quoting it | `docs/DEMO_CAVEAT_AND_ORDER_20DEC.md:19-24,83-84` | us | — | **open** |
| 100 | Put the market number (median seller $0.04) into the pulse | `docs/TASKS_CONSOLIDATED_20DEC.md:118-133`; `docs/TASKS_20DEC_PRICES_APPROVED.md:115-116` | us | measured 18.12 | **open** |
| 101 | Answer CipherHouse with three corrections and one promise | `docs/TASKS_CONSOLIDATED_20DEC.md:8-43`; `docs/TASKS_AFTER_BUYER_AUDIT.md:329` | owner (paste) | his letter 18.12 17:13 | **open** |
| 102 | Ask x402warehouse whether they list without forcing their proxy | `docs/SESSION_2026-12-28_NOBODY_LINKS_TO_US.md:129` | us | — | **open** |
| 103 | Write the sentence that justifies the `verify-seller` price | `docs/SESSION_2026-12-28_NOBODY_LINKS_TO_US.md:130-131` | us | — | **open** |
| 104 | Rebuild `docs/OPEN_TASKS.md` properly | `docs/SESSION_2026-12-28_NOBODY_LINKS_TO_US.md:127` | us | stopgap of 27.12 | **done (stale in `docs/SESSION_2026-12-28_NOBODY_LINKS_TO_US.md:127` — rebuilt 28.12 per `docs/OPEN_TASKS.md:15`)** |
| 105 | Test whether a standard client can pay our own 402 | `docs/SESSION_2026-12-28_FIRST_PURCHASE.md:96-98` | us | — | **open** |
| 106 | Finish the Marx/Engels programme stages 2–3 | `docs/ROLLING_10_DAYS.md:778` | us | requested 25.11 | **open** |
| 107 | Decide whether to build an Olas Mech | `docs/ROLLING_10_DAYS.md:783`; `docs/NEXT_ACTIONS.md:471-485` | owner | deferred with numbers 25.11 | **open** |
| 108 | Decide whether to apply to Base Batches | `docs/ROLLING_10_DAYS.md:786` | owner | — | **open** |
| 109 | Implement the Robinhood Chain Permit2 settlement path | `docs/ROLLING_10_DAYS.md:803` | us | address created 29.11 | **open** |
| 110 | Buy the cheap Pathmint listing detector once it accepts payment | `docs/ROLLING_10_DAYS.md:777` | time | $0.01–$0.02 per call | **open** |
| 111 | Chase Agent Economy Report for their answer | `docs/ROLLING_10_DAYS.md:793` | third party | filed 01.12, quoted at 7 days | **open** |
| 112 | Chase CDP on Bazaar delisting (`coinbase/cdp-sdk#881`) | `docs/ROLLING_10_DAYS.md:794` | third party | reopened 01.12 | **open** |
| 113 | Fix F-03: paid content delivered on an unreadable receipt | `docs/REPORT_2026-11-04_WORK.bg.md:147`; `docs/ACTION_BOARD.md:294` | us | P0, open since 03.11 | **open** |
| 114 | Fix F-05: a reorg never reverses a credited payment | `docs/REPORT_2026-11-04_WORK.bg.md:44,148`; `docs/ACTION_BOARD.md:296` | us | — | **open** |
| 115 | Resolve F-01: three of six SKUs replaceable at $0 | `docs/REPORT_2026-11-04_WORK.bg.md:149`; `docs/ACTION_BOARD.md:292` | us | — | **open** |
| 116 | Fix F-08: one RPC provider, no fallback, no 429 cooldown | `docs/REPORT_2026-11-04_WORK.bg.md:153` | us | — | **open** |
| 117 | Fix F-09: one shared DB connection under a global lock | `docs/REPORT_2026-11-04_WORK.bg.md:153` | us | — | **open** |
| 118 | Fix F-10: `/health` depends on the DB | `docs/REPORT_2026-11-04_WORK.bg.md:154` | us | — | **open** |
| 119 | Fix F-11: free `/mcp/sse` holds a thread ≥15 s | `docs/REPORT_2026-11-04_WORK.bg.md:154-155` | us | — | **open** |
| 120 | Fix F-22: stats aggregate does 12 queries / 5 scans | `docs/REPORT_2026-11-04_WORK.bg.md:155` | us | ~41 s live | **open** |
| 121 | Fix F-23: blocking budgets exceed `--timeout 120` | `docs/REPORT_2026-11-04_WORK.bg.md:156` | us | — | **open** |
| 122 | Fix F-24: Stripe 80 s × 3 attempts | `docs/REPORT_2026-11-04_WORK.bg.md:156` | us | — | **open** |
| 123 | Fix F-25: `_stripe_payment_snapshot_loop` has no `try/except` | `docs/REPORT_2026-11-04_WORK.bg.md:157` | us | — | **open** |
| 124 | Add F-28: `render.yaml` has never been in git | `docs/REPORT_2026-11-04_WORK.bg.md:157,184`; `docs/ACTION_BOARD.md:326` | owner | — | **open** |
| 125 | Fix F-29: the admin token falls back to `SESSION_SECRET` | `docs/REPORT_2026-11-04_WORK.bg.md:158` | us | — | **open** |
| 126 | Fix F-31: missing indexes on `request_log` | `docs/REPORT_2026-11-04_WORK.bg.md:158` | us | — | **open** |
| 127 | Fix F-16: `X-Payment-Proof` is a reusable bearer token over public data | `docs/REPORT_2026-11-04_WORK.bg.md:162` | us | — | **open** |
| 128 | Fix F-17: double delivery under concurrency | `docs/REPORT_2026-11-04_WORK.bg.md:162` | us | — | **open** |
| 129 | Decide F-21: `KRISTO_FREE_TIER_LIMIT` = 0 or 1 in production | `docs/REPORT_2026-11-04_WORK.bg.md:163,180`; `docs/CONTEXT_AND_ROADMAP.md:437` | owner | affects all public claims | **open** |
| 130 | Remove F-37: the `min(0.01, base)` discount never triggers | `docs/REPORT_2026-11-04_WORK.bg.md:163` | us | — | **open** |
| 131 | Decide F-40: delete the second worktree `.kilo/worktrees/believed-dancer` | `docs/REPORT_2026-11-04_WORK.bg.md:164,181`; `docs/ACTION_BOARD.md:43` | owner | 54 commits back | **open** |
| 132 | Decide whether to cite the x402-trust badge on `/validation` | `docs/REPORT_2026-11-04_WORK.bg.md:182` | owner | — | **open** |
| 133 | Decide on paid channels: mcpmarket $69, CDP Bazaar $0.25 | `docs/REPORT_2026-11-04_WORK.bg.md:183`; `docs/ACTION_BOARD.md:385,397` | owner | $0 spent so far | **open** |
| 134 | Obtain a CoinGecko demo key and set `COINGECKO_API_KEY` | `docs/DISTRIBUTION_STATUS.md:89-91` | owner | removes the 429s | **open** |
| 135 | Get PayAPI approval to edit the listing price | `docs/DISTRIBUTION_STATUS.md:83` | third party | — | **done (stale in `docs/DISTRIBUTION_STATUS.md:83` — price fixed 24–26.11 per `docs/NEXT_ACTIONS.md:571`)** |
| 136 | Get a BlockRun integration agreement | `docs/DISTRIBUTION_STATUS.md:84` | third party | — | **open** |
| 137 | Submit to the MCP Registry | `docs/DISTRIBUTION_STATUS.md:85` | us | — | **done (stale in `docs/DISTRIBUTION_STATUS.md:85` — 6.3.2 published per `docs/ROLLING_10_DAYS.md:790`)** |
| 138 | Run the 1-personalised-message-a-day outreach campaign | `docs/DISTRIBUTION_STATUS.md:86-88` | us | — | **open** |
| 139 | Answer TASK.md's two open owner decisions (bot payment; catalogue text) | `TASK.md:39-43` | owner | refreshed 11.11 | **open** |
| 140 | Clear TASK.md's known debt (memory leak, frozen heartbeat, connection leak, SVG icon) | `TASK.md:47-50` | us | — | **open** |
| 141 | Register the 4 remaining routes in x402dash | `TASK.md:50` | us | limit 5/hour | **open** |
| 142 | Build Solana coverage (Tier 4) | `docs/TOMORROW.md:87-90` | us | gap grows with each rail | **open** |
| 143 | Build the `P0.0b` Phase 2 $29 plan — only when a quota is enforced | `docs/TOMORROW.md:85-86` | us | — | **open** |
| 144 | Run the GitHub sweep of every related repository | `docs/TOMORROW.md:94-109` | us | owner's request 11.12.2026 | **open** |
| 145 | Read `vAPI-Network/vapi-network`'s EIP-3009 payload construction | `docs/TOMORROW.md:113-117` | us | — | **open** |
| 146 | Ship an Agent Skill / Claude Code plugin | `docs/TOMORROW.md:119-122` | us | — | **open** |
| 147 | Chase the Serverdex claim (one GitHub click) | `docs/TOMORROW.md:78-79`; `docs/DIRECTORIES.md:21` | owner | — | **open** |
| 148 | Close or pursue the Chinese outreach (`hezuo@mail.wang.market`) | `docs/TOMORROW.md:80-81` | third party | — | **open** |
| 149 | Settle ACP's three open questions before building anything | `docs/ACP_MARKETPLACE_PLAN.md:98-107` | owner | decision: do not build the worker | **open (decision recorded: do not build)** |
| 150 | Chase x402 Micro-Grant issue #3719 ($3,000) | `docs/WATCH_LIST.md:7` | third party | submitted 07.10 | **open** |
| 151 | Chase the Glama tickets (#130688574, #135407564, #135407945) | `docs/WATCH_LIST.md:9` | third party | #135407945 since September | **open** |
| 152 | Confirm the Render env-guard fix on the next deploy | `docs/WATCH_LIST.md:10` | us | — | **open** |
| 153 | Chase `PulseFeed/x402` issue #3 | `docs/WATCH_LIST.md:11` | third party | open since 31.07 | **open** |
| 154 | Chase `x402scan` listing request #1270 | `docs/WATCH_LIST.md:12`; `docs/DIRECTORIES.md:14` | third party | submitted 08.10 | **open** |
| 155 | Check Xona's answer quality (step 2 was passed without reading the answer) | `docs/XONA_MERCHANT_LISTING.md:67-71` | us | — | **open** |
| 156 | Read Xona's wallet FAQ items | `docs/XONA_MERCHANT_LISTING.md:72-74` | us | — | **open** |
| 157 | Re-ask OMA3 the one question without the jargon | `docs/NEXT_ACTIONS.md:787,804` | third party | replied 01.12 | **open** |
| 158 | Settle the Blockchain IQ holiday contest entry | `docs/NEXT_ACTIONS.md:914-931,947-955` | time | entries closed **25.12.2026**; winners by 31.12 | **likely closed — no result recorded in any document read** |
| 159 | Get a rank on x402 Trust's board, not just a score | `docs/DIRECTORIES.md:16` | third party | re-measured 18.12 | **open** |
| 160 | Decide PR #13219 by closing the effort rather than the PR | `docs/LISTING_CHANNELS_AUDIT.md:166` | us / owner | a decision is pending | **open** |
| 161 | Complete and send the grant applications | `docs/GRANT_STEP_BY_STEP.md:15,35,63`; `docs/GRANT_SUBMISSION_PACK.md:106` | owner / us | — | **open** |
| 162 | Provide the owner's model key so OpenBot/AgentCore can be used | `docs/OPENBOT_AND_AGENTCORE.md:208` | owner | — | **open** |
| 163 | Start the buyer-agent work (written, deliberately not started) | `docs/INSTRUCTIONS_FOR_NEXT_SESSION.md:29-31`; `docs/TASK_BUYER_AGENT.md` | us / owner | owner said wait | **open (deliberately deferred)** |
| 164 | Revive Foresight (written, deliberately not started) | `docs/INSTRUCTIONS_FOR_NEXT_SESSION.md:29-31`; `docs/TASK_FORESIGHT_REVIVAL.md:23,71` | us / owner | patents deferred until a free EPO key | **open (deliberately deferred)** |
| 165 | Tell Agent Economy Report the outcome of the reconciliation | `docs/TASKS_SESSION_6.md:167-169` | us | — | **open** |
| 166 | Add the x402station recommendation block to the pulse, or confirm it exists | `docs/TASKS_SESSION_6.md:163-164` | us | — | **open** |
| 167 | Renew or accept the loss of the x402-list channel | `docs/ACTION_BOARD.md:250` | us | validity ended **05.11.2026** | **done (stale in `docs/ACTION_BOARD.md:250` — submitted and verified 03.11 per `docs/ACTION_BOARD.md:71`)** |
| 168 | PATCH the `nohumans.directory` listing (`has_sample` / `sample_query`) | `docs/ACTION_BOARD.md:251` | us | only channel with real external traffic | **open** |
| 169 | Evaluate the 30-day threshold rule that was due on 19.12 | `docs/ACTION_BOARD.md:412-433` | us | counting from 19.11.2026; **check 19.12.2026** | **open — no evaluation recorded anywhere in the documents read** |
| 170 | Provide the MOI/Mandate SDK and requirement format for one route | `docs/ACTION_BOARD.md:386` | third party | requested 18.11 | **open** |
| 171 | Complete the production deployment steps (Stripe keys, webhook secret, E2E, publish) | `PRODUCTION_DEPLOYMENT_REPORT.md:94-99` | us | — | **open (Replit-era checklist, likely stale)** |
| 172 | Work through the production-readiness checklist | `ops/production_readiness_checklist.md:4-12` | us | — | **open** |
| 173 | Work through QUICK_START's production checklist | `docs/QUICK_START.md:293-319` | us | v5-era document | **open (likely stale template)** |
| 174 | Execute the H1–H5 visibility fixes and the 30/60/90 plan | `docs/VISIBILITY_AND_TRAFFIC_STRATEGY.md:446-463` | us | — | **open** |
| 175 | Obtain an API token with `read_api` so the GitLab pipeline can be read rather than believed | `AGENTS.md:246-259` | owner | — | **open** |
| 176 | Correct the x402-list.com description teaching `X-Payment` instead of `PAYMENT-SIGNATURE` | `docs/ACTION_BOARD.md:66` | third party | fixed via update form; manual review | **done (stale in `docs/ACTION_BOARD.md:66` — submitted and verified per `docs/ACTION_BOARD.md:71`)** |
| 177 | Publish the npm client 1.0.1 | `docs/ACTION_BOARD.md:396` | owner | approved 03.11 10:56 | **done (stale in `docs/ACTION_BOARD.md:396` — 1.1.2 published per `docs/NEXT_ACTIONS.md:796`)** |
| 178 | Make `/launch` read its prices from `PLAN_PRICES` | `docs/ACTION_BOARD.md:27,45` | us | — | **done (stale in `docs/ACTION_BOARD.md:27`)** |
| 179 | Enable the IndexNow key live | `docs/ACTION_BOARD.md:28` | us | — | **done (stale in `docs/ACTION_BOARD.md:28` — `docs/DISTRIBUTION_STATUS.md:72` records 11 resources, 0 errors)** |

---

## Contradictions

Every entry below is two statements, in this repository, that cannot both be true about the same fact.

1. **The published Base RPC key — rotate it, or leave it.**
   `docs/OPEN_TASKS.md:184-188`: *"**The production Base RPC key — it was published.** … removal does not un-publish it and only rotation fixes it."*
   `docs/DRAFTS_for_owner/OWNER_STEPS.md:73-80` (translated): *"**STEP 1 — DEFERRED BY THE OWNER'S
   DECISION (09.12.2026).** We leave the key as it is. … the honest answer is that **the severity was
   exaggerated**"* — the step is deferred and the severity called exaggerated, while `docs/OPEN_TASKS.md:184` still carries it as the owner's first credential task and `docs/DRAFTS_for_owner/REPORT_2026-12-28.bg.md:96` lists it again as his to do.

2. **402reviews seeding — who pays whom, and how much.**
   `docs/OPEN_TASKS.md:207-209`: *"Their own page says **we pay them**: 0.50 per endpoint plus 0.12 for up to three calls, ≈$4.16 for nine"*.
   `docs/DRAFTS_for_owner/OWNER_STEPS.md:97-99` (translated): *"**They pay up to $1.00 per real attempt,
   the first 3 attempts are free, and the invitation gives 5 more — 8 in total.** Eight attempts at
   $1.00 is **up to ~$8.00** … **the difference is theirs, not ours**"*. The two documents disagree on the direction of the money and on the figure.

3. **How many charged paths the service has.**
   `docs/OPEN_TASKS.md:22`: *"**21 charged paths** — 14 products and 7 buyer-worded aliases"*; `docs/INDEX.md:74`: *"the catalogue is **14 products answering on 21 paths**"*.
   `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:9`: *"14 canonical paid paths + 5 worded aliases = **19 charged paths**"* (its own addendum at line 19 corrects it to 21);
   `docs/DRAFTS_for_owner/OWNER_STEPS.md:188`: *"Nine routes, $0.005 to $0.25"*;
   `docs/DRAFTS_for_owner/reply_to_cipherhouse_case_study.md` (via `docs/TASKS_CONSOLIDATED_20DEC.md:18`) records *"his was 52,510 against our 52,989"* for a catalogue figure that no other document names.

4. **How many MCP tools are served.**
   `README.md:164-172` lists **7 tools**; `docs/DRAFTS_for_owner/OWNER_STEPS.md:266` measures *"tool list: **8 tools**, CURRENT"* (translated); `docs/DRAFTS_for_owner/note_to_notorious_dev.md:75-77`: *"**Do not claim the MCP tool count is nine.** It is eight"*; `docs/ACTION_BOARD.md:41`: *"The live `/mcp` returns **exactly 3 tools**"*.

5. **Whether this session can post to GitHub.**
   `docs/DRAFTS_for_owner/comment_for_x402_4127.md:5-6`: *"**Not posted:** this session holds no GitHub credential."*
   `docs/DRAFTS_for_owner/reply_to_pr4508.md:6-7`: *"the fine-grained token this project holds can act only inside `kristo-intelligence-6` … so a comment on `x402-foundation/x402` needs the owner to paste it"*.
   `AGENTS.md:273-283`: *"**AND ON 11.12.2026 A SECOND TOKEN MADE THIRD-PARTY REPLIES POSSIBLE** … the classic token posted a comment to `x402-foundation/x402#4508` (**HTTP 201**, comment `7628767482`)"*.

6. **Sipiteno's reply — still owed, or already sent.**
   `docs/OPEN_TASKS.md:49`: *"**Sipiteno — a reply owed, 2 days**"*.
   `docs/POSTED/README.md:34-35`: *"`reply_sipiteno.md` … posted 28.12 11:54Z"* and *"`reply_sipiteno_28dec.md` … posted 28.12 12:06Z"*.

7. **Redzad — "nobody replied", or answered.**
   `docs/OPEN_TASKS.md:71-73`: *"**Redzad / Workflow Alpha — a direct ask, 30 days** … **Nobody replied.**"*
   `docs/POSTED/README.md:36`: *"`reply_redzad.md` … `8148267302` … 28.12 11:26Z"*; `docs/POSTED/reply_redzad.md:1`: *"Here is the measurement"*.

8. **Ernest's invoice identity.**
   `docs/PAYERS_MEASURED.md:28-29` (quoted at `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:92-94`): *"`0xee523a…2a3a` is Ernest, the auditor we paid **$15.0001**"*, in a file dated 19.11.
   `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:89-91`: *"the earlier invoice (**15.0002**, tx `0x56373299…5eb51fc6`, block 64599773) was paid 01.12"* and the 15.0001 is the **unpaid** December invoice.

9. **What the external ledger says, across five documents for the same fact.**
   `docs/OPEN_TASKS.md:24`: *"**17 paying strangers**; lifetime external revenue **$0.501** across 55 settlements"*;
   `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:66-67`: *"`external` **16 distinct payers / 53 settlements / $0.491**"*;
   `docs/JOINT_NOTE_DRAFT.md:70`: *"EXTERNAL payers **15**"*;
   `docs/DRAFTS_for_owner/note_to_notorious_dev.md:62`: *"lifetime external revenue is **0.326 USDC**"*;
   `docs/DRAFTS_for_owner/OFFICE_HOURS_BRIEF.md:20-21`: *"**217 on-chain settlements, $3.52 lifetime, 12 external payers, five of whom have paid twice**"*.

10. **The refusal census, four different figures.**
    `docs/OPEN_TASKS.md:27`: *"Refusal census, 30 days: **35 attempts, 15 settled, 20 refused**"*;
    `docs/DRAFTS_for_owner/OFFICE_HOURS_BRIEF.md:26-28`: *"**134 settled, 63 refused**"*;
    `docs/DRAFTS_for_owner/reply_to_plainsight.md:55`: *"Today's 7-day read is **28 attempts, 14 settled, 14 refused**"*;
    `docs/DRAFTS_for_owner/reply_to_r_x402.md:52-53`: *"**28 credentials presented, 14 settled, 14 refused**"*.
    (`docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:76-78` explains the census is a rolling window — but the documents state the numbers as properties of "the same source".)

11. **The published conversion figure.**
    `AGENTS.md:51`: *"the real figure is **0.0013% to 0.0051%**"*.
    `docs/DRAFTS_for_owner/reply_to_plainsight.md:37`: *"conversion | **0.0015%** of all · **0.0058%** of paid-route · **0.0055%** of challenges"*. The upper bounds disagree.

12. **The published test count.**
    `README.md:267,281` and `docs/INDEX.md:214`: **2219 tests**.
    `docs/DRAFTS_for_owner/REPORT_2026-12-28.bg.md:54` (translated): *"the tests we publish are now **2217**"*.
    `docs/OPEN_TASKS.md:28`: *"Suite **2203 passed, 16 skipped** (2219 collected)"*.

13. **Handora — why the links 404'd.**
    `docs/OPEN_TASKS.md:172-173`: *"every link in it returned 404 for nine days **because it needed `www`**"*; `docs/DRAFTS_for_owner/REPORT_2026-12-28.bg.md:29-30` (translated): *"all their links returned error 404, **because a 'www' was missing**"*.
    `docs/POSTED/reply_handora_28dec.md:13`: *"**And the 404s are gone at the root, not only at the `www`.** … `/`, `/llms.txt`, `/sell/x402` and `/.well-known/x402` all return **200 without the prefix now**"* — i.e. `www` was not the whole cause.

14. **Whether x402apis is claimed.**
    `docs/INSTRUCTIONS_FOR_NEXT_SESSION.md:17-18`: *"**The claim.** `x402apis` shows **"Claimed by its provider"**. **Our first listing that can be corrected without asking anybody.**"*
    `docs/TASKS_AFTER_BUYER_AUDIT.md:320-323`: *"**The claim is still unfinished**, and their reply now says why: … their fix is to sign in as `hristovdimitri2-hub`, copy the token from the claim page into `/.well-known/x402apis.txt` and press Verify."*

15. **Whether Foresight runs at all.**
    `docs/FOCUS_21DEC_AND_FORESIGHT.md:121-122`: *"**Check whether Foresight still runs.** *It has not run since 19.12."*
    `docs/SESSION_2026-12-25_THE_OUTSIDE_ANSWERED.md:26`: *"**The pipeline has since completed twice**; the state branch has moved for the first time in four months."*
    `docs/SESSION_2026-12-28_NOBODY_LINKS_TO_US.md:10-16`: *"`state` last moved on Thursday 24.12 — a manual dispatch. … **So the pipeline works and the trigger does not.**"*

16. **Whether the AI-vendor dependency (GLM / OpenRouter) still exists.**
    `docs/ROLLING_10_DAYS.md:897-905`: *"**The GLM balance is NOT empty** … `config.GLM_API_KEY` resolves through `OPENROUTER_API_KEY`, `services/ai_engine.py` is NOT on its offline fallback, and there is nothing to top up."* and `:914`: *"**Still his:** … and **top up the GLM balance**."*
    `docs/SESSION_2026-12-28_NO_MORE_AI_VENDORS.md:31-35,101`: *"`services/ai_engine.py` — **deleted**"*, *"`config.py` — `GLM_API_BASE`, `GLM_API_KEY`, `GLM_MODEL` deleted"*, *"**There is no key to buy, no balance to top up, and no price to check.**"*
    `docs/OPEN_TASKS.md:119-121` sides with the deletion: *"The AI-vendor dependency is gone and the monthly job is ours."*

17. **The Explee task — one paste, or not a paste at all.**
    `docs/NEXT_ACTIONS.md:156-159`: *"**Blocked on one owner action, and it is now one paste:** create the API key at `explee.com/app-auto-gtm/api-keys`"*.
    `docs/NEXT_ACTIONS.md:805`: *"**The Explee action is NOT one paste:** `/signup` and `/login` are 404 and the "free" credits need a card."*

18. **`OPEN_TASKS.md` section labels that no longer exist.**
    `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:69-70`: *"(`OPEN_TASKS.md` **P0.0** records the same class of loss…)"* and `:230-231`: *"`OPEN_TASKS.md` **P0.3** asserts the manifest 'has named nine routes since 26.11'"*.
    `docs/OPEN_TASKS.md` as rebuilt on 28.12 contains **no P0.x labels at all** — its sections are TIER 1/2/3, THE OWNER'S LIST, Waiting on a third party, Dated, Open questions with no owner yet.

19. **The 30-day stop rule versus what was shipped after it.**
    `docs/ACTION_BOARD.md:417-424`: *"If within 30 days there are not at least **3 different wallets** … we stop building new endpoints. **Counting starts:** 19.11.2026. **Check:** 19.12.2026."*
    `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:149-151`: *"four canonical paid routes were added **after** that run — `/api/v1/verify-seller/cached` (15.12), `/api/v1/since` (19.12), `/api/v1/receiver-check` (19.12), `/api/v1/census-delta` (20.12)"*. No document read records the 19.12 evaluation.

20. **How long the public `HANDOVER.md` pointer is — three different lengths in one file.**
    `docs/INDEX.md:34`: *"The pointer itself is **95 lines**, and this line is the freshness check"*.
    `docs/INDEX.md:92`: *"the public POINTER at the private record, **86 lines**"*.
    `docs/INDEX.md:108`: *"**Its length and its last section number are stated once, in §0 above**"* — while `HANDOVER.md` as committed is **94 lines** and ends at `*Last updated: 28.12.2026.*` (`HANDOVER.md:94`). The document that exists to catch stale copies states its own length inconsistently twice.

21. **Whether a seller needs a domain to complete the Handora claim.**
    `docs/POSTED/reply_handora.md:19`: *"**Does the claim file have to live on a domain we own?** We do not own a domain yet — that is a known open item here, about $10"*; `docs/OPEN_TASKS.md:197-198`: *"it decides item 4 of TIER 1: Handora's claim file may need a domain we own."*
    `docs/POSTED/reply_handora_28dec.md:11`: *"**a seller with no domain can complete the claim**, at least from an `onrender.com` host."*

22. **The dashboard's most prominent number against its own summary.**
    `docs/NEXT_ACTIONS.md:770`: the `/mcp` row reads *"27514/27514/**89280/0/0** — 89,280 paid calls with ZERO presented and ZERO settled"* while *"The same dashboard's own `summary` block says `all_time: count 203, usdc 2.618, payers 10`"* — one document, two incompatible statements about the same page.

23. **How many rows we hold in the indexes.**
    `README.md:277`: *"x402 registered: **11 resources** on x402scan"*;
    `docs/DIRECTORIES.md:16`: *"**18 listed endpoints (+5 delisted), grade B**"* at x402 Trust;
    `docs/DRAFTS_for_owner/OFFICE_HOURS_BRIEF.md:46-47`: *"**402 Index holds 26 of our rows with `domain_verified = 0` for every one**"*;
    `docs/NEXT_ACTIONS.md:850`: *"**402 Index holds 29 rows of ours, all 29 `domain_verified`**"*.

24. **The x402 Trust grade.**
    `README.md:151`: *"![x402 Trust: grade B, recommendation proceed]"*;
    `docs/NEXT_ACTIONS.md:778`: *"**x402 Trust grades us A and B on the paid routes**"*;
    `docs/DIRECTORIES.md:16`: *"grade B, avg trust 79.3 … *the record's "grade A 80.7, 4th of 25, 0 D/F" was contradicted already*"*.

---

## Promises with a date

Commitments made to a third party with a deadline attached, each with its `file:line`.

| promise | to whom | date | recorded at |
|---|---|---|---|
| The revenue statement, both ways: their attributed calls against whether each returned a usable answer | Sipiteno (Maryan K.) | **05.01.2027** | `docs/OPEN_TASKS.md:49-52,217`; `docs/POSTED/reply_sipiteno.md:11`; `docs/POSTED/reply_sipiteno_28dec.md:1-10`; `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:106-111` |
| The settled-never-delivered calls, named individually rather than as a rate — **nine on the ledger, six of them since 9 November** | Sipiteno | with the 05.01.2027 statement | `docs/POSTED/reply_sipiteno_28dec.md:7`; `docs/OPEN_TASKS.md:52`; `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:109-116` |
| Publish the joint note (their column pending) | Sipiteno, and Matthew Brace as reader | on arrival of their v3 numbers | `docs/JOINT_NOTE_DRAFT.md:3,81,149`; `docs/TASKS_CONSOLIDATED_20DEC.md:102-106`; `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:98-104` |
| The funding trace: "when the trace finishes, the count and the method go to you first" | CipherHouse | none stated — "not to hurry" | `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:113-119`; `docs/TASKS_20DEC_PRICES_APPROVED.md:73-82` |
| A free real receiver report for a receiver of their choosing | Tickspan (`tjxoals455@gmail.com`) | none stated; asked 19.12 and 21.12 | `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:129-136`; `docs/OPEN_TASKS.md:65-67` |
| The sample delivery with its exact output digest, timestamp and settlement transaction | Pharos | "the same day you tell me where to send them" | `docs/PHAROS_PACKAGE.md:3,29-47`; `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:121-127` |
| A bounded daily audit file (up to 100 addresses, one URL, with a digest) free, in exchange for one line of attribution | PayAI Network | none stated; offered 11.12 | `docs/DRAFTS_for_owner/offer_to_payai.md:41-47`; `docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md:138-144` |
| The same bounded offer, on Discord | Coinbase/CDP, PayAI | none stated | `docs/DRAFTS_for_owner/discord_messages.md:47-63,78-92` |
| A reciprocal free measurement of their surface if they ever sell on Base | Argus Lab | none stated | `docs/POSTED/reply_argus.md:16` |
| The licence note and the sample, in full | Pharos | see above | `docs/PHAROS_PACKAGE.md:9-27` |
| The 4 January sprint deadlines in the Solana opportunity list | Solana Labs incubator / dev3pack | **04.12.2026** and **03.12.2026** | `docs/NEXT_ACTIONS.md:795` |
| Entries close, and winners announced and paid | Blockchain IQ holiday contest | entries **25.12.2026 23:59 CT**; winners by **31.12.2026** | `docs/NEXT_ACTIONS.md:930` |
| AI Lounge launch is free until 31 December, then part of Pro | AI Lounge (owner's account) | **31.12.2026** | `docs/DRAFTS_for_owner/AI_LOUNGE_STEPS.md:161-162` |
| Three 30-day payer labels expire | internal alarm, read daily | **29.12.2026** | `docs/OPEN_TASKS.md:215-216,252` |
| The AI Lounge Pro trial decision | internal, two reminders set | **07.01.2027** | `docs/OPEN_TASKS.md:218,254` |
| x402 North America 2027 early registration closes | x402 Foundation | **08.01.2027** | `docs/OPEN_TASKS.md:219-221,255` |
| The January census snapshot is due, and it is the date of the one measure | internal / the market | **20.01.2027** | `docs/OPEN_TASKS.md:222-224,256,279-281` |
| Take the census snapshot on the 20th of every month | internal operator duty | **monthly, the 20th** | `docs/OPEN_TASKS.md:225-226` |
| The next signal-record checkpoint (100 scored signals supersedes the document) | internal | at 100 scored signals (99 on 26.11) | `docs/NEXT_ACTIONS.md:908-910` |
| The second census snapshot, which creates the first real delta product | internal | **20.12.2026** | `docs/NEXT_ACTIONS.md:909` |
| The 30-day stop rule check | internal (owner-adopted) | **19.12.2026** | `docs/ACTION_BOARD.md:424` |
| The x402-list listing validity | x402-list.com | **05.11.2026** | `docs/ACTION_BOARD.md:250` |
| The price-pilot revert (two seller-audit routes) | internal | **11.12.2026** | `TASK.md:37`; `docs/PAYAPI_AGENT_LISTING.md:104` |
| Ernest's seven-day access code and invoice expiry | Ernest | 7 days from 24.12.2026 | `docs/NEXT_ACTIONS.md:763`; `docs/OPEN_TASKS.md:42-46` |
| Payment "by the evening of 29.11", with a reminder set for 10:00 EET | Ernest | **29.11.2026** (met late, 01.12) | `docs/NEXT_ACTIONS.md:750`; `docs/ROLLING_10_DAYS.md:791` |
| The MOI/Mandate SDK, requirement format and "Signed Is Not Authorized" link | Piyush Maheshwari (MOI / Sarva Labs) | **18.11.2026** | `docs/ACTION_BOARD.md:386` |
| A referral blurb carrying their link, for $10–$25/month paid by the 15th | Jeremy Green / Blockchain IQ — **declined** | by the 15th of each month (terms not taken) | `docs/NEXT_ACTIONS.md:774` |

---

*Written 29.12.2026. Every row cites a `file:line` that was actually read or returned by search in this
repository. Where a row says "stale", the item is closed elsewhere and the citing document has not been
updated — exactly the class of mangled record this sweep exists to surface.*
