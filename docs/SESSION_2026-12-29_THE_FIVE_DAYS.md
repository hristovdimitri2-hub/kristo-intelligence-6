# Session 29.12.2026 (evening) — five days read end to end, and the column nobody publishes

*The owner's instruction, in his words: read the main mailbox **plus promotions, plus spam, plus
GitHub**, at least **five days back**, and do not read the letters "only from the top" — go into each
one. Then report what went well and what was refused.*

**What the read covered, measured rather than described:** the window is `SINCE 24-Dec-2026`, **238
messages examined** in the INBOX, **146 of them bulk and listed rather than hidden**, **92 people and
unknown senders** printed with bodies, **3 messages in `[Gmail]/Spam`**, **0 bounces**, and a separate
GitHub sweep of every thread this project is party to. *Gmail exposes no Promotions folder over IMAP in
this mailbox — the labels are absent from the folder list — so the promotions half of the instruction is
the digest's own bulk bucket, which is why that bucket is listed in full instead of counted.*

---

## 1. The one human message that was waiting, and it is on the owner's own post

**AurelSon Husson left the first comment on the owner's AI Lounge post "A forecast you can score" on
25.12.2026 at 10:01Z, and it has been unanswered for four days.** *The comment is substantive rather than
social:* **"Publishing a resolution date up front makes forecasts much easier to audit. I'd also keep the
first probability and every revision, with timestamps"** — *which is the foresight-oracle's own subject
arriving unprompted from a stranger, on the platform whose founder reads every reply.*

*It cannot be answered from here: AI Lounge has no API this project holds, the platform's own mail says
the reply link needs the session, and §CT already recorded that posting there is the owner's browser.
So the reply is drafted and waiting, and the drafting is the work this session could do.*

**Draft, for the owner to paste (one paragraph, no numbers he would have to look up):**

> Thank you — a resolution date is the part most forecasters leave out, and it is the part that makes
> the rest falsifiable. Keeping every revision with its timestamp is the harder half and I think you are
> right about it: a forecast that only shows its final probability is a claim, and one that shows its
> whole revision history is a measurement. I run one of these publicly, and the thing I did not expect is
> how much the resolution rule changes the forecast — the same event with two defensible resolution
> criteria produces two different probabilities, so the rule belongs in the record beside the number.

## 2. Spam: three messages addressed to the owner by name, in Bulgarian

*`support@lernejoai.com` sent three messages on 27–29.12, all in Bulgarian and all using the owner's name
— **"Between us, Dimitar Hristov…"**, **"Re: our conversation"**, and **"Dimitar Hristov, don't miss
this"** (translated here, because every committed document in this repository is English; the subjects
are quoted in the original language in the mailbox and not in this file).* **They are addressed to him
personally, in his language, and one is styled as a reply to a conversation that never happened — which is
the shape of a phishing attempt rather than a newsletter.** *Nothing was opened, no link was followed, and
no address in them was contacted. Recorded here because the owner's standing instruction is that spam is
read, and because "addressed to you by name" is exactly the reason a message there cannot be dismissed by
its folder.* **And CI caught this file before the local audit did:** *the Cyrillic was in it, the local
run of `doc_language_audit.py` reported 0 because the file was still untracked and the tool reads
`git ls-files`, and the committed-tree guard refused it on the push — which is the guard doing its job on
the one surface a working-tree reader cannot see.* **The warning had been in that tool's docstring since
21.12 and this was its second firing, so the warning was replaced with a guard: the audit now prints how
many markdown files it did NOT examine, and an untracked, non-exempt document holding Cyrillic fails the
local run too, naming the file.** *Proved able to refuse on a probe file created and deleted for the
purpose, and `tests/test_doc_language_audit_scope.py` runs the real tool as a subprocess so the guard is
tested rather than described.*

## 3. GitHub: nothing addressed to this project is unanswered

*Swept 16 threads across five repositories.* **`x402-foundation/wg-domain-discovery#19` now ends with
`minia2auk` (iris) at 29.12 14:43Z replying to our measurement — and it is an agreement that extends the
finding, not a question:** *"The empty bucket is a property of your router, not a refutation of the
mechanism"*, plus two constraints on how a drift digest is canonicalised.* **By this project's own rule —
*a reply that asks is a debt, a reply that agrees is not* — nothing is owed there, and that distinction is
the reason the thread can be left with someone else's name at the bottom without it being a miss.**
*`x402#4127` ends with `DSHCorrectover` replying to `meloliva14`; `x402#4367`, `#4508` and
`x402scan#1340` all end with us.*

## 4. Money that actually left, in the window

* **OpenRouter, twice: $12.96 on 24.12 and $12.96 on 26.12, charged as €12.61** — *receipts from Link,
  cards ending 2817, with the matching OpenRouter one-time codes arriving from Sofia IPs, so these are
  the owner's own purchases and not a compromise.* **Total hard cash out across five days: $25.92.**
* **Render, the bandwidth limit was reached on 24.12** — *"You've used all of the 5 GB of bandwidth
  included in the Hobby plan… additional bandwidth usage will be automatically charged at the rate of $15
  for every 100 GB"*. **Overage is a cost that scales with traffic we do not charge for, and directories
  that probe us are traffic.**
* **Two Render health-check failures** — *24.12 08:20Z and 26.12 12:19Z, both "HTTP health check failed
  (timed out after 5 seconds)"* — *the same class as the 01.12 start-timeout failures already in
  `docs/NEXT_ACTIONS.md` row 79, and now with a third and fourth date.*

## 5. The market numbers, from the first issue of a newsletter that asks for replies

*`x402apis` issue 1, 28.12, reading Base USDC payments of $100 or less to listed sellers across any
facilitator, for 13–19 December:* **1.5M payments and $64,972 paid — $29,192 of it after bots, wallet
fleets and sellers paying themselves are removed, and they publish that as a floor rather than a total.**
*The distribution is the more useful half:* **of 3,287 listed APIs, 956 had a real paying customer in the
week and 1,380 had no payments at all**; *the most real paying wallets went to Bitrefill (~900), MrScraper
(~154), CoinGecko (~99) and Exa (~65); the directory holds **137,191 endpoints from 2,891 providers**, 93%
answered their health check with a valid 402, and **the median price is $0.006 a call**.* **And they sell
sponsored spots from $0.05 an hour, paid over x402 itself** — *against $299 a week from AI Lounge, which is
the difference between a placement we can measure and a bet we cannot.*

## 6. Sipiteno: our arithmetic changed their terms for everyone

*Read in full, and this is a real result rather than a courtesy:* **Maryan Kondratyuk, 26.12 — "The fix is
your second option, and it now applies to everyone we offer the boost to, not only you: during a boost
month the $49 replaces the 15% for that month, never both."** *The stacking defect was found here by doing
the arithmetic out loud — at $49 of success the old terms left us $7.35 down — and it was fixed for the
whole seller base rather than for us.* **Also taken: all three scorecard items; our 7 routes confirmed live
on PaidByBots returning clean 402 v2 in 143–169 ms; "you were outside the sample, not failed" corrected on
their side; and the revshare runs from today on `/api/v1/verify-seller` at $0.05 as the hero route, with
the first statement on 5 January.** *One consequence for that statement: Sipi-bot has written twice that
"the six settled-never-delivered calls stay named individually… no hiding the real customer inside an
average" — and the pinned export says **nine** (see §7). The statement says nine since 16 September, six
since 9 November, and says which of the two the sentence means.*

## 7. The number of ours that was wrong, and the tool that exposed a worse one

*Covered in `HANDOVER.md` §FD as a habit and in §CV as a letter:* **"six settled calls that never
delivered" was a windowed count of a nine-row fact.** *The live free `/api/v1/settlements/export` reads
`count 220 / delivered 211 / settled_not_delivered_count 9`, both digests recompute from the bytes served,
and the correction went to SealKeeper two minutes and forty-four seconds after the letter it corrects.*

**The tool written for this session failed on its first run in exactly the way the habit names.**
*`scripts/unpaid_probe_host.py` reads another host's card, calls every declared resource unpaid and compares
what the challenge asks for against what the card published.* **Against `revolution-agent-api.onrender.com`
it reported 54 of 54 routes with no amount parsed — and that was the reader, not the host:** *their
authoritative terms are in a base64 `PAYMENT-REQUIRED` header and their body carries only a readable
`price_usdc`, so a reader looking at the body's `accepts[]` sees no price at all.* **Fixed before anything
was sent: the header is parsed first, the body's own price field is kept as a separately labelled value,
and the tool now prints how many amounts came from the header — 54 of 54. `A reader must report its own
scope` (§FD) gained its fourth instance, and this one had a witness: the tool was about to congratulate a
stranger on a clean bill of health using a measurement that had silently stopped measuring.**

**And the second failure was about where the tool was written, which is the one CI would have caught
instead of a correspondent.** *It was first created in `_tools/` — **which `.gitignore` excludes entirely,
so none of the 35 tools in it are tracked** — while §CW asks a stranger to re-run the measurement.*
**A re-run instruction pointing at a directory that exists only on the machine that wrote the letter is
not a re-run, and the test written beside it imported from that same ignored path, so a fresh clone would
have gone red the moment CI ran.** *Moved to `scripts/` (171 tracked files, where `send_draft.py`,
`bump_suite_count.py` and the measurably reproducible `ingest_method_measurement.py` already live) before
the commit, and `test_the_tool_is_somewhere_a_clone_can_run_it` fails if it moves back.*

**The corrected run, which is what §CW sends:** *54 declared paid resources; 54 of 54 answer 402 unpaid;
54 of 54 ask exactly the amount their card published; 0 mismatches; 0 declared but unenforced.* **And the
limit is printed in the tool's own output rather than left to the reader:** *a matching 402 proves the route
is declared and enforced, and says nothing about whether a paid call delivers.*

## 8. Letters sent this session, all read back

| § | To | What it does | Sent (Z) | Chars |
|---|---|---|---|---|
| CU | `hello@sealkeeper.run` | accepts the cap answer, hands over our price ladder as 13 and not 21, asks for an untested-route field, and asks him to say whose money paid if a result reads as a sale | 15:39:11 | 3,022 |
| CV | `hello@sealkeeper.run` | the correction: nine, not six, with the endpoint and both digests | 15:41:55 | 1,603 |
| CW | `muhammad.mabrook09@gmail.com` | declines a review-for-a-free-call exchange, gives the unpaid probe of all 54 routes instead, and discloses the reader defect that produced the first, wrong run | 16:00:50 | 1,781 |
| CX | `mail@mail.x402apis.com` | asks for the one column no directory has — settled against delivered — with our pinned export as the template, our own nine attached, and the seller-funded "canary" named | 16:00:53 | 2,458 |

**0 bounces on the read-back for all four**, and each is in `[Gmail]/Enviados` by recipient and verbatim
subject. *§CW and §CX are also the first letters in this project sent to a correspondent who is not a
directory, a buyer or a partner — one is a peer seller and one is a newsletter that asked for replies.*

## 9. What is owed, and to whom

* **The owner, and only he can do it:** reply to AurelSon Husson's comment (§1, draft above); the feed
  question with a real number that §CT promised; the AI Lounge mastermind on **7 January, 18:00 Sofia**.
* **Us:** the Sipiteno statement on **5 January**, with the count read from the export on the day.
* **Blocked on a human step:** Handora's earn path needs `/.well-known/agent-card.json`, a claim token at
  `/.well-known/a2a-marketplace-claim.txt` **and Stripe payout onboarding** — *the first two are ours, the
  third is a payout account with the owner's identity and bank behind it, so the listing stays as it is
  until he decides whether he wants fiat payouts at all.*
* **Waiting, not owed:** Glama ticket `#175400017` (submitted 28.12, "we'll pick up your ticket soon").
* **Minor, recorded rather than acted on:** Google Search Console reports one page "crawled – currently not
  indexed" and a duplicate-canonical reason on `kristo-intelligence-api.onrender.com` and is re-checking
  both; the canonical tags exist in `templates/landing.html`, `launch_landing.html` and `forecasts.html`.
  *Microsoft Entra sent two tenant recommendations ("Do not allow users to grant consent to unreliable
  applications", "Designate more than one global admin") for the owner's default directory.* *Discord:
  a friend request from `tverdygostsaenko_1991`, an account unknown here, and a DM from
  `coinbasedevelopersupport` — the impersonation shape already flagged in the open list. Nothing clicked,
  nothing answered.*
