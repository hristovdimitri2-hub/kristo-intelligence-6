# The inbox we never opened — 28.12.2026

**What this session found, and it was not a product defect.** This project reads its mailbox every
morning and its open tasks every session. **It had never read the issues on its own repository.**
Measured today: four threads open, not one of them carrying a single reply from us.

| # | who | what they sent | age | what we owed |
|---|---|---|---|---|
| 13 | **Argus Lab** (`igor-vii`) | a paid pilot: a sealed, hash-pinned adversarial battery on our seller surface | 19 days | an answer |
| 14 | **Dependabot** | bump `certifi` 2026.10.23→2026.11.20 and `psycopg` 3.3.9→3.3.11 | 14 days | a merge — **all four checks were green the whole time** |
| 15 | **Handora** (`december1st`) | a free listing on a Base-settling agent marketplace | 9 days | an answer |
| 16 | **Sipiteno** (`Sipi-bot`, Maryan) | a free x402 seller audit, with a $99 Launch Sprint behind it | 8 days | an answer — *from the correspondent we write to daily* |

**The mailbox had a reader and this had none.** `scripts/inbox_open_threads.py` asks a mailbox *"what
is still owed"* rather than *"what arrived recently"*; nothing asked the same question of GitHub.
`scripts/gh_threads.py` now does, and the first thing it printed was this table. **A letter answered
in an hour and an issue never opened are the same letter from the other side** — and the second kind
was invisible precisely because somebody was watching somewhere else.

**The near-miss is worth recording too.** The newest comment on `x402-foundation/x402#4127`
(27.12) reads *"Thank you for supplying the frozen fixture"* and measures a 412-byte record whose
sha256 it verifies. It is addressed to **DSHCorrectover**, whose fixture lives in
`DSHCorrectover/x402-frozen-fixture` — a commit that is not in our repository. **A reply that thanks
nobody in particular is not addressed to us**, and answering it would have claimed credit for another
party's work in public. *The commit hash is what settled it, and it took one command.*

---

## What was answered, and with what

**#13 Argus Lab — declined the paid pilot, and the reason is arithmetic rather than the work.**
Lifetime external revenue is $0.491; a "symbolic fee" audit is a multiple of everything the market
has paid this service, so it is not a decision this session can take. *What was offered instead is
worth more to a buyer than our cooperation:* every artifact his battery would test is already public
and digest-bearing — the free refusal census with `reference_digest`, `sum_check` and `cannot_say`,
the sales ledger with gross/refunded/net separated, the two seller-audit routes, and
`docs/BUYER_REPORT.md`. **He can produce the sealed record without us.**

**#15 Handora — answered with a measurement instead of a request.** Every actionable link in their own
invitation returns 404 (`/llms.txt`, `/sell/x402`, `/.well-known/x402`) while the root answers 200
JSON. Measured with `scripts/_handora_probe.py`. *This is the second invitation this project has
received whose single link did not resolve, and the first one cost four weeks of believing a listing
was in progress.* Three questions were asked instead: the working address, whether the claim file
needs a domain we own, and confirmation that nothing needs a wallet signature.

**#16 Sipiteno — the audit they offered was already run on 20.12, and its worst finding is fixed and
verified.** `docs/SIPITENO_AUDIT_OF_US_20DEC.md` records an **8/10, the best discovery position they
have measured**, and the defect that costs most: two advertised names returning 404. *Both now answer
402 at the right price (see below).* The $99 Launch Sprint is declined with the same arithmetic —
**~200× the $0.491 of external revenue, and ~27× the $3.743 the paywall has processed including its
own test traffic**; the denominator is the whole answer, and only the external figure is the market —
and the 5 January statement is named as the next deliverable owed.

**#14 Dependabot — merged**, and the merge is where the third case of the two-token rule was found:
the fine-grained token can read and comment in the owner's repositories but holds no
`Contents: write`, so `PUT /pulls/N/merge` answers 403 while every check run is green. The classic
token's `public_repo` covers a public repository, and `scripts/gh_merge.py` falls back to it **on a
403 only, and says which token answered** — *a silent fallback is how a reader loses track of what is
actually authorized.*

---

## What was fixed, and verified rather than claimed

**The two names that did not resolve.** `/api/v1/whale-flow` and `/api/v1/arbitrage-radar` answered
404; `/api/v1/whaleflow` and `/api/arb/opportunities` answered 402. *Sipiteno's own words for why it
matters: a buyer agent following the documentation and getting a 404 does not conclude "two routes
are misnamed", it concludes the seller is unreliable —* **and it is right to.**

The first attempt (20.12) added the two paths and four guards refused it. They were right: an alias
is a route with a description, a when-to-use line, tags, its own published name and a funnel entry.
**This time all five places changed in one commit**, and the alias set is now published on the MCP
manifest from the same builder `/.well-known/x402` uses.

**And the manifest had lost nine charged paths.** `/api/mcp/manifest` named **12 of the 21** paths the
paywall charges for, having lost `/mcp` — the MCP surface itself — and `/api/v1/endpoint-demand`. The
hand-written list's own comment predicted it in as many words (*"a route promoted into
`REAL_X402_ROUTES` does not appear here by itself"*), and it had happened twice.

**Both now have a guard that was seen to refuse.** `tests/test_the_manifest_names_everything_we_charge_for.py`
is proved against four poisoned copies — a removed route, a price that is not the charged one, an
alias posing as a product, an alias priced off its canonical — and `tests/test_open_tasks_file.py`
gained a negative control for the dated alarms it asserts.

**The instruments that found all of this, all read-only and all in the repository:**
`scripts/gh_threads.py` (who spoke last in every thread, and whether we are owed an answer),
`scripts/gh_merge.py` (merge only behind green checks), `scripts/route_status.py` (what each
advertised name answers right now), `scripts/manifest_vs_catalogue.py` (the price map, the manifest we
render, and production, compared), `scripts/_handora_probe.py` (read the destination before repeating
a link somebody quoted to us).

---

## What is still owed, from the same audit

An audit of the outgoing letters (`docs/AUDIT_OUTGOING_CLAIMS_28DEC2026.md`) found that the stalest
claims this project has are the ones it made about itself, to about twenty recipients. Its own order
of work is in `docs/OPEN_TASKS.md` TIER 1 and TIER 2, and the three that matter most are: **Ernest's
24.12 invoice for 15.0001 USDC is unpaid and unanswered**, the **stale-price correction** has never
gone to the nine trust vendors and three funds still holding "seven routes, $0.005 to $0.05", and a
**whole live thread** — the Sipiteno/PaidByBots scorecard exchange of 25–26.12, carrying a 15%
revshare agreement and a 5 January statement — **exists only in a session file, not in the letter
record.**
