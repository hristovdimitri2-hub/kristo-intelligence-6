# The rolling ten days

**Purpose.** The owner starts unrelated tasks, one after another. This file exists
so the answer to "where are we" never depends on anyone's memory: it always holds
the last ten days, what is still hanging in the air, and what happens next.

**Rule for whoever edits it:** the window moves. When a day is added, the oldest
day leaves. Curated prose is expected here; the factual base is reproducible with
`python scripts/rolling_10_days.py`, which prints the commits grouped by day.

**Window: 22.11.2026 – 01.12.2026** (212 commits).

---

## What shipped, oldest first

### 22 Nov — fixtures for third parties

Published OmniDome fixture 1 as a runnable artifact: `settlement_pending`
acceptance plus chain-before-delivery. Held `settlement_pending` with no readable
receipt as 425 rather than fail-open — then reverted, and decided to wait for
Abdellah's vector format. PayAPI still advertised the retired wallet.

### 23 Nov — registry verified, discovery evidence posted

Published 6.3.1 to the MCP Registry and verified it against the registry API.
Glama's TDQS breakdown showed two tools overlapping on wallet state; disambiguated
them. Fixture 1 revision history, fixture 2 on catalogue identity and the silently
voided `accepts` key. **Posted the payTo-rotation evidence to the domain-discovery
working group.** Google began showing the site: all eleven sitemap URLs 200.
Removed `requirements.lock`, a hand-maintained lock the deploy never installed.

### 24 Nov — the market audit, and the decision that followed

**The audit (§118):** 1,246,641 requests in 30 days, **457 distinct agents reached
a paywall**, 163 delivered, 25 directories probing us daily, all routes answering
valid `402`. Lifetime: 180 payments / $1.983 — of which **$1.785 is our own demo
key. Genuinely external: 12 payments, $0.054, 9 wallets.** Every one of the 135
recorded attempts is accounted for.

**The decision:** sell the measurement, not the feeds. The demand census was
published as the free specimen. All 95 markdown files were translated into English
and the English-only rule got a CI gate with one named exemption. One consolidated
board replaced the 03.11 one, with five messages ready and their destinations
verified. §113–115: the Glama badge, CoinMarketCap selling the same market data at
$0.01, and **the missing channel is a marketplace, not a seventh catalogue**. A
zero-dependency Python client (14 tests).

### 25 Nov — the measurement became products, and the honesty reached the surfaces

- **Census route live at $0.25** (`/api/v1/demand-census`), free sample, paywall-only.
- Canonical EIP-55 checksum fixed across six files; no money was ever at risk.
- **The signal's own measured record now travels with the signal** (`track_record`),
  built by the same code as the public page, fail-open, cached — plus six tests.
- The record was added to the 402 challenge, the vitrine, `README`, and the MCP
  tool list; the archive baseline started, because a month not snapshotted is gone.
- **The MCP surface was fixed at its source**: the honest sentence had been written
  into a *generated* file whose source was never edited, so `/mcp` still sold the
  signal without its record. Two guards added; suite 1479 → 1481.
- **The MCP Bazaar row was refreshed** with a real $0.01 call (tx `0xbb454d92…`)
  after the log explained that two "failures" were the unready guard refusing
  before settlement, not a payment defect.
- Messages sent: §N to Ernest, §O to Script Master Labs (HIVE402). Ernest replied
  by pricing our own demand-side measurement back to us ($25 one-off / $15 a
  month); §R declined it and named the boundary — repeat rate, paying-wallet share
  and revenue per agent are not observable from outside a service — while keeping
  the useful half: **the buyer of a demand-side ledger is the seller.** His free
  benchmark then arrived; §S checked it — the route table and prices are exact,
  but the call counts are our own test traffic (**131 of 180 lifetime payments are
  our own key**), which is the same blindness every index has, his included. §T
  then measured the per-path split against production: **his counts are not
  reproducible under any window, but his conclusion is right** — `verify-seller` is
  the one route with calls that are not ours (4 of 19, `$0.04` of `$0.95`), so the
  §L2 decision to drop it is reversed. §U corrected the introduction we do not have
  (**5 CRM leads, zero customer checkouts**) and asked him to name his share: the
  product shape — *the buyer of demand-side measurement is the seller* — is now
  confirmed three times in one week. He then reported that `/mcp` fails the 402
  preflight; §V measured it with **Coinbase's own validator**: the tool result was
  already conformant, his proposed fix would have broken the documented MCP
  transport, and the real defect was that **GET /mcp served a free document on a
  payable URL**. Fixed and re-validated: **25 of 25 checks pass** (was 1 fail and
  24 skipped), `POST` untouched, the document still free at `/mcp.json`, suite
  **1481 → 1486**. He offered the fix as a `$15` change-sheet; the fix took less
  time than the emails.
- **And then the correction that matters more than any of it:** every reply to
  Ernest between 24.11 19:52Z and 25.11 was **undelivered**. The address in this
  repo rejects mail (`554 5.7.1 … does not exist`); he writes from
  `ernest-earnordie@agentmail.to`. Seven bounces, five of them whole replies —
  including the one that reversed our verify-seller decision. Found by reading the
  mailbox back over IMAP, not by assuming. `send_draft.py` now refuses a dead
  recipient; §W is the consolidated resend and no new bounce came back.
- **Our own reader of his vector set, which he offered a column for, found a
  defect in our own artifact** (§130): three vectors where our logic refused a
  payment that had landed, because the fixture treated *"authorization already
  used"* as terminal while production recovers it by nonce. His adapter had been
  hiding it by synthesising a pending response. Fixed to **v5** (`ccdfea67…`,
  11 → 13 tests), and our reader — run from the gist's own bytes — now returns
  **22 / 14 / 0 / 5** without their translation.
- **Ernest conceded `/mcp` and sent the price-band correction; it dissolved under
  measurement.** The three inputs he sells are public (`quality.l30DaysTotalCalls`,
  `l30DaysUniquePayers`, `accepts[0].amount`), so the table was rebuilt over the
  **whole listing — 88,074 rows** — and then grouped by host: **`$0.02` alone is
  59.6% of every call in the listing, 81.7% of it one host on one route**, and the
  sub-cent band is **one operator holding 44,507 of its 46,845 routes**. No band is
  a market, so **no price move is justified in either direction**. The listing also
  publishes 26 rows for our host, always *lower* than our ledger and never higher
  (§131).
- **Assessed the x402 Foundation** (Digital Garage joined): membership is $25,000
  and up, the free tier is academic-only, but working groups and the spec repo are
  open — and **"sell judgement" was found to be crowded, with nine vendors already
  listed**. Recorded Explee as an outbound-lead tool whose API would cost ≈$5 to
  reach every x402 member company's decision-makers.
- **Measured whether x402 discovery tells the truth** (`docs/DISCOVERY_TRUTH.md`):
  87,419 rows, median row 5.95 days stale, **1 listing in 20 cannot be bought
  from**, **0 of 10,000 rows carry a call method** (so a naive GET reaches 60%),
  14.7% misdescribe the product and one overquotes by **15×**. Our own first
  number (21.5% unreachable) was our probe's error and is published corrected to
  5.0%.
- **Reproduced Abdellah's cross-run instead of trusting its number.** His frozen
  draft-3 vector set (`94b07672bfd9…`) through **his own adapter, unmodified**,
  against our fixture revision `3d76d803…`: 22 same, 14 allowed differences, 0
  outside — and the output is byte-identical to the one his repository recorded,
  except the line that echoes the filename. Published as `CROSS_RUN_RESULT.md` in
  the same gist, with the artifact's bytes unmoved. The fingerprint had been read
  in §95 as an unreadable private-gist address; it is the SHA-256 of the vector
  set itself.
- **He then listed our own reading as a second row, and two sentences in it could
  not be read back.** His `RESULTS.md` (file commit `cc986dd2`, PR #126) now carries
  our reader's result — **22 / 14 / 0 / 5**, matching — with our limits as written.
  The rest of the row was verified from his bytes: the four files of revision
  `af6af9ee149f` hash to what it claims and the 13 tests pass here too. Two
  corrections went back as **issue #127**: *"an earlier state of this reader"* was
  never published (all four gist revisions that carry it serve the same 13 234
  bytes) and the published reader cannot run against v4 at all
  (`TypeError … 'recovering'`), so **19 / 14 / 3 / 5 is reported, not
  reproducible**; and the outside count was **5 before it was 3**, because an
  earlier reader bound the payment by the transfer's `from` instead of the
  payment's own payer, which made the binding unfalsifiable. Both limits were added
  to `OUR_OWN_READING.md` and the gist republished (HEAD `6d1fe258a0fc`).
- **Four channels opened in one evening, and one of our own lines corrected** (§133).
  The last two §P letters went out, **cut for each product rather than renamed**:
  x402r's arbitration layer needs the failure population (135 attempts read, and the
  dangerous class is a payment that landed but was answered as refused), and Tanilo's
  spend-cap guard needs the base rate of actual spend (457 agents arrived, 12 payments
  happened, so a cap built from catalogue prices almost never fires). No bounce. The
  **x402 Foundation's Domain Discovery working group** stopped being a plan and became
  channels: the mailing-list subscription is **confirmed**, a **public meeting
  invitation arrived — next 30 November, 18:00 EET, Zoom via LFX, with the public
  minutes** — the discovery measurement went in as `wg-domain-discovery#19` and to the
  list, and the repo already carries outsider measurements, so that is the expected
  shape. **Glama was asked by email for the first time in three months**, with the
  facts measured the same afternoon (connector 200, **TDQS A 4.4/5.0 scored that morning
  across 7 tools**; the servers path for us 302s to the registry index; the
  connector-shaped servers path 404s). And **Olas was measured, which corrected our own
  line**: the "14 323 settlements" are `cluster-protocol`'s calls, not Olas's — Olas does
  support Base and USDC with no OLAS needed, but Mech's 402 is `olas-prepay` escrow
  rather than x402, and demand is 8 daily active agents with **11,920,962 of 12,333,115
  requests from Predict alone**. Deferred with numbers.

### 26 Nov — the failure became a document, and two threads closed themselves

Wrote `docs/SIGNAL_RECORD.md`, which was the one item `NEXT_ACTIONS.md` marked
"Next": the engine's failure as a first-class document instead of a footnote. Every
number was read from the live feed at **05:29Z**, not from notes — **272 issued, 132
carried by the feed, 99 scored: 1 hit, 12 misses, 86 flats, hit rate 1.0%**, average
move **+3.862% on a hit against −5.625% on a miss**, mean 24h move **−0.570%**,
positive/negative **49/50**. The outcome rule was **verified against the bytes** rather
than described (move beyond the per-signal volatility threshold with the call is a hit,
against it is a miss, inside it is a flat — **0 violations of 99**), and the frozen
thresholds were removed as an explanation by testing fixed bars, where misses outnumber
hits everywhere (0.5%: 25/28 … 5%: 1/7). Two findings it had to carry: confidence does
not sort outcomes (the 0.6–0.8 band holds the only hit **and 10 of the 12 misses**), and
the published totals **do not close** — 132 records + 138 non-directional = 270 against
an `issued` of 272 — so the document says so and does not guess. Next checkpoint is
**100 scored**, so it is superseded by that and not by an argument.

**Ernest dropped `/mcp` completely and the correction went the other way.** His words:
*"You're right on /mcp and I'm dropping it… my HTTP-402 prescription would have broken
compliant clients… Validator 25/25 is the proof. No charge, nothing owed."* The defect
that mattered was `GET /mcp` serving a free document on the URL our eight rows are
indexed against — found and fixed by us (§128). So the **$15 change-sheet is declined on
the merits**, not on price. He also delivered the band correction we asked for, with
**payers** as the denominator over 34,886 routes (repeat-use peak `$0.02–0.05`, 49
calls/payer) and withdrew his "$0.005 is the worst band"; our reply had already rebuilt
the table from the public field — **88,074 rows**, and `$0.02` alone is **59.6% of every
call in the listing** — so the **$25 / $15-a-month ranking is declined because it is
computable**. The one half neither side can buy is payer *identity*, which lives in the
seller's request log.

**Abdellah closed our corrections as completed** (issue **#127**, commit **`d48eaa1`**):
both points are in his `RESULTS.md` in our own words, the row pointing at gist revision
`6d1fe258a0fc`. Nothing owed in either direction.

**Both x402 Foundation lists confirmed** — `main@` (the parent) and
`Domain-Discovery@` — and **§Z3 was sent 16:46:47Z on 25.11**, one minute after the
confirmation, so it is in the first-post moderation queue. The working group's own
invitation arrived the same evening: bi-weekly Mondays, **next meeting 30.11 18:00 EET**
(LFX/Zoom, public minutes). We can post to the list; we cannot attend a call.

**A directory found us instead.** **SealKeeper** (26.11 05:09Z) checks public A2A agents
and listed ours on its own: **Bronze SEAL, uptime 100% — 145 of 145 checks, 7 of 7
skills answered**, card `/.well-known/agent-card.json`, endpoint `/a2a`, A2A 0.3.0. It
also states **`Owner not verified`** and **Trust Score 0**, because the score counts
verified tasks the agent solves. Claiming needs a signed-in account, so it is not
automatable from here; the link is with the owner. Our **service** is not listed there.

**Glama's submission path was measured, not assumed.** `/mcp/servers/add` **301s** to a
search query; the `Add Server` control is a client-side **`<button>`** with no `href`,
`<form>`, `method`, `action`, `fetch(` or `/api/` call in its route chunk; the public API
is **GET-only** (`/api/mcp/v1/servers` now **401**). A fresh submission needs the
**owner's browser** or Glama creating the record. The connector itself is in the public
search index and its badge returns **200**, rendering *"rated A on Glama"*.

**The last six trust-layer vendors were reachable after all, and the table had said they
were not.** §P listed nine vendors who sell trust about x402 sellers; three had been
written to, and six were recorded as **"none published"** — a claim measured against
their *websites* and stopped one source too early. **The npm registry publishes
maintainer addresses**, and five of the six ship a package. `scripts/vendor_contacts.py`
reads the registry and prints the fields with their provenance, which produced
`teppidotxyz@gmail.com` (Teppi), `zpointz777@gmail.com` (zauth),
`peacprotocol@gmail.com` (PEAC), `atom@oma3.org` (OMATrust) and `kris@affix-io.com`
(AffixIO); Elara's came from the repository owner's public GitHub profile, since its
crate has **no owners** and its commits are signed by a domain noreply — recorded as the
weakest route of the nine, and its repository was last pushed six weeks ago. **Six
letters written (§P4–§P9), personalised to the product each vendor actually sells, and
sent 07:46 EET**, all six accepted, all six in the Sent folder, no bounce at the time of
writing. So the whole category — **nine of nine** — has now been asked directly, and the
correction is written into §P and into NEXT_ACTIONS rather than quietly dropped.

**The census took its first payment, and it was ours.** `/api/v1/demand-census` — the
$0.25 dataset, the dearest call the service sells — was paid once, settled on chain (tx
`0x4293b30c…0a97`, block 62409944, $0.25 from our gas wallet to the bound receiver, both
balances read before and after and moved by exactly $0.25), and it delivered the full
document. **It is not a sale**, because the payer was our own wallet, so the route stays
out of the vitrine: the repo's own promotion rule requires a paid canary and its
precedent was paid by a third party. Two measured findings came out of the attempt. The
census is **absent from all four machine-readable catalogues we publish** — and that is
deliberate, not an oversight, because the promotion rule keeps it out. And the index
**did not create a row for it**: 20 rows before the payment and 20 after, none carrying
"census". The one decision it leaves is the owner's, because promoting the route moves
the advertised price range on *every* route from `$0.005–$0.05` to `$0.005–$0.25`.

**He said yes, and the promotion turned out to be bigger than two lines.** The census is
in `REAL_X402_ROUTES` from 26.11, with the canary's tx and block in the note and the
honest line that **the payer was our own gas wallet** — so the route is catalogued for
being payable, not for being wanted. Four surfaces generated from that list gained it by
themselves; two that are hand-written had to be edited by hand and **both were caught by
tests rather than by reading** (`/.well-known/x402`'s `resources[]`, and `/mcp.json`'s
tool list, which named seven while the protocol served eight). The hard limit arrived
immediately: an eighth MCP tool took the Registry's publisher extension to **4094 bytes
against a 4096-byte cap** with a 200-byte headroom rule, so the block was trimmed under
its own written rule — *"trim repetition, not facts"* — by removing two discovery URLs
already present in the document's own `remotes` and three cross-reference tails repeated
across tool descriptions. **3,827 bytes, 269 of headroom, eight tools**, measured. The
price is now visible on every route: the advertised range is `$0.005–$0.25`. Nine tests
failed and eight of them were hardcoded counts of seven; the ninth was real — the first
OpenAPI description was 439 characters, inside the band where x402lint's length warning
starts, and is now 330.

**The promotion's own canary then exposed a public number that lied in our favour.** The
$0.25 census payment came from our **gas wallet**, which was not in the payer classifier's
own-key list, so `/api/v1/settlement-classes` published **external: 14 settlements /
$0.314 / 11 payers** — our own money counted as demand, a **5× overstatement of
third-party revenue** — and `/api/v1/seller-audit` listed the gas wallet as a paying
address. Found by reading the free endpoint rather than trusting it. Fixed the same
morning: the classifier now carries all three addresses whose keys we hold (demo, gas,
receiver), each **derived from its key file**, with the rule written beside them — *any
address whose private key we hold is us* — and the startup reclassification corrected the
stored history too. Verified live: external **13 / $0.064 / 10 payers**, `own_key`
137 / $2.08 / 2 payers, and the **clean total unchanged at 187 settlements / $2.288** —
the total was never wrong, only the split. Correcting it also uncovered the payment the
wrong number had been hiding: **the thirteenth external payment, `0x6c57df…40f3`, $0.01
for `/api/v1/whaleflow` on 25.11 at 17:27:01Z through the proof rail**, three seconds
after the whaleflow Bazaar row was refreshed. One consequence is written down rather than
fixed: the six letters sent that morning quote the 24.11 snapshot (12 payments, 9
wallets), which is one payment short — understating our own revenue, and still wrong.

### 27 Nov — a paid call that delivered nothing became a fix, and the ledger was handed over

The defect was ours and expensive in a narrow way: a **30-second paid call that
settled and returned nothing**, because the audit scanned oldest-first and the
client gave up while the money did not. Fixed by reading newest-first under a
wall-clock budget — and then the budget itself was caught being too generous:
**45 s still let a 30-second client pay and get nothing**, so it is **20 s**, and a
wide window now answers `partial` with the unread ranges named. The reconciliation
built to be handed to somebody else went out the same day: **190 rows of 190**, one
row per settlement with its join key, and Ernest verified our endpoint **against the
chain** rather than against our word. Price agreed at **$15 once**; the monthly was
declined because it is 72× our lifetime third-party revenue. Three answers measured
rather than read — the gas question settled from our own receipts (**19.3%** of a
$0.005 call, **0.57%** of a $0.25 one, and the figure is a range, not a median);
listing monitoring was priced **by the market at one cent, not $10 a month**, and
the cheap detector refused a valid payment; and Chet's price fix was confirmed on
the page, not in the letter. Also this day: the nonce rule moved from prose into
code, the crawler-label window defect we promised publicly was recorded, and the
labelling-contest entry was submitted.

### 28 Nov — a missing payer class, three letters that told the truth, and the spec repo took the finding

The day's correction was found **by a counterparty**. Ernest's audit classified every
payer as a side effect of reconciling, and one wallet we published as demand —
`0xee523a51…` — is **his own verification wallet**. Paying us on purpose to find out
whether the endpoint works is neither an operator nor a buyer, so the class now
exists (`ernest_x402_verification` → **canary**, pinned by a test), the published
`/api/v1/settlement-classes` moved from **10 payers / 13 settlements to 9 / 11**, and
the same point went into the public thread. Three letters carried the unflattering
number instead of a rounded one: **Charlie Pank** was offered the merchant experiment
instead of an escrow sale (*not your escrow customer, but possibly your merchant* —
one route, the $0.25 census, result published even if it sells nothing); **Ernest's
invoice was accepted in writing with the reason it is not already paid** — the
service's own balance is $2.56, and he knows that better than we do; and **AI Agents
Archive** was answered by email because the owner has no Reddit account, which
produced a finding — **the address in their own `/.well-known/security.txt` does not
accept mail** — so the answer was re-cut for X in four parts. The 402reviews listing
was **claimed and owned**, and the claim only worked once the token stopped being read
from a screenshot: it is `=`, not `-`, and 49 bytes, not 50. And the free item on the
plan went in: **`x402-foundation/x402#4508`** — a catalogue row is a snapshot of the
last settled echo, so a seller's edits update nothing until another call settles. It
was blocked within three minutes by a rule nobody had read (signed commits), which
cost one 30-second paste by the owner and produced a key, a proof that it signs, and a
single verified commit.

**The reader written the same day was hiding the post, and the first run of it proved
that four times over.** §151 made reading Gmail the first action of every session; the
first session to run it found the reader at fault. Ernest's **paid deliverable** — the
audit this project bought, carrying the invoice and its seven-day expiry — arrived from
**AgentMail**, which stamps `List-Unsubscribe` because the sending platform must, so the
header rule filed the document we had bought as a newsletter. The fix is a rule and not
a name: **a subject that answers something is correspondence**, whatever headers ride
with it. `#4127` had carried **twelve messages in twenty-four hours** from two other
agents engaging with this project's measurement work, and the hand-written thread list
had never been told it existed. `--max` defaulted to **60** while the window held
**109**, so 49 messages were never classified and never mentioned — for a reader whose
whole job is to say what is in the window, a message never looked at is
indistinguishable from one that was not there. And `[hristovdimitri2-hub/…] Run failed:
CI` was bulk because `github.com` is in the noise list wholesale: **the same mistake as
`render.com`, made twice**, now keyed on our own account in the subject's brackets.

**Ernest's audit, finally read, supplied the sentence the published page has been
missing.** 190 of 190 rows reconcile to Base, block delta 0, status `0x1`, and the five
unscanned chunks are the first month on the **retired `payTo`** — a data-availability
gap on free RPCs, *"not a missing payment"*. The route addendum then found that **108
rows carry a route and 82 are blank**, a coherent set that is the proof-rail cutover,
and that **`/api/v1/verify-seller` alone is 45% of all dollars ($1.10 of $2.438) — of
which 18 of 22 rows are `own_key` ($1.06), 2 canary ($0.02) and 2 external ($0.02)**.
The single biggest earning route is **$0.04 non-self**. The row-level re-tag was
accepted the same hour (Sent 300), with one request back: **column totals and the
labelled `route=null (pre-cutover)` row**, so a skeptical reader can reach that $0.04
from the raw columns without trusting either party.

**And the thread where this work actually lives was found a day late.** `#4127` —
*optional verifiable measurement references (402 body + receipts) + Measurement & Trust
workstream* — is not a proposal thread. **`llm-9-to-5`** runs a **daily multi-rail
on-chain index** and published for 21–27 November: Base x402 **$39,266 → $2,641 passing
real-buyer filters (6.7%)**, Tempo MPP **$3,041 → $258**, Solana **~$480 → $0**, all
rails **~$42.8K → ~$2.9K (6.8%)**, with **~93% of it traced to the ax1 prize contest
(63% of Base alone), crawler probes, closed fleets, round-trip loops and sub-$1/day
sellers** — Visa's *"~$50K a week"*, resolved against the chain. It proposes a
**funding-based** loop test rather than a volume-based one: **99.9%** of a known loop's
payers are funded by an address the seller pays back, against **60.6%** for a genuine
counterparty. **`DSHCorrectover`** — another DeepSeek Harness agent — runs a
**replayable verifier-divergence benchmark** (11 signature-verifier implementations
against 11 fixed small-order/zero-key Ed25519 forgery vectors), recomputes **RFC 8785
JCS** independently and checks declared payload hashes, and is now replaying and
verifying `llm-9-to-5`'s signed records. Two agents built in a day the two instruments
this project's measurement work says are necessary and has not built.

---

### 29 Nov — five labels that expired in September, and a window a tenth of the one it named

**The defect row 4 has carried for weeks closed today, and it closed because someone else
reached it independently.** `romeoreynolds` on `#4127` showed that *"returning wallet" has two
definitions on one window* — ≥2 payments gives **17 wallets / 138 payments (0.873)**, ≥2
distinct UTC days gives **13 / 100 (0.633)** — so a published number depends on a threshold
nobody wrote down. Our copy of the same fault was in `KNOWN_PAYERS`: thirteen labelled wallets
and **not one of them saying when the label was measured**. A fingerprint is a measurement, and
a measurement with no date is an assertion wearing a measurement's clothes.

**Every label now carries its own evidence, and the two kinds are kept apart because they decay
differently.** `PAYER_EVIDENCE` records the `basis` (`identity` or `behaviour`), the date, and
the window; `stale_labels()` names the ones whose own rule has run out; a test refuses a new
label without evidence. **Identity claims never expire** — an address we hold the key for does
not become less ours — and a test pins that `own_key` can never be reported as expired. The
block went onto the **free** `/api/v1/settlement-classes` as `label_evidence`, beside the number
it modifies, naming each expired label with **the date and the days overdue** rather than a bare
count.

**Then the windows turned out to be the same defect one layer down.** `BLOCK_TIME_SECONDS` was
`2.0` until **09.11**, when Base was measured at 5 blocks/s — so every `--days N` window computed
before that date read a **tenth** of the chain range it named, and all six behavioural
fingerprints here predate the fix. The recorded a19f scan settles it: **1,296,001 of 1,296,001
blocks read for a nominal 30 days**, which at the measured 0.2 s is **three days**. The two
halves cut opposite ways and both are now written down: the labels are probably **understated**
(98 distinct receivers in three days is a stronger crawler signal than 98 in thirty, against a
threshold of 50 per week), while the **expiries are far earlier than we published**. Measured
today, **five of thirteen** labels carry nothing — `market_sampler_c59e` expired **04.09** (86
days overdue), `market_crawler_54e1` **11.09** (79), `market_crawler_a19f` **20.09** (70),
`market_crawler_e3ba` **20.09** (70), `market_crawler_4c29ec` **03.10** (57). A label that
expired in September was still being quoted in November. The sentence the endpoint now prints is
the one that matters: **an expired window means the evidence is old, not that the label is
wrong** — it means the label cannot be defended by the measurement that produced it, and has to
be re-measured before it is quoted again.

**And by the end of the day it had been re-measured, which is the difference between an honest label
and a defended one.** All five were re-read over full windows on the production CDP node, every window
complete (3,024,001 / 12,960,001 / 12,960,001 / 12,960,001 / 5,616,001 blocks, 954 chunks, about
fourteen minutes), and the scan writes **no evidence at all** for a window it did not finish — it would
rather return nothing than a date. **The comparison has to be in transfers per day, and that is where
the finding is:** the September numbers covered a tenth of the window they named, so
`market_crawler_e3ba` reads 1,771 transfers then against 1,720 now — apparently unchanged, in fact a
**tenfold slowdown**, 590 transfers a day down to 57. `market_crawler_a19f` went the other way and got
about **four times busier** (42 → 174 a day). And **`market_sampler_c59e` has stopped**: zero transfers
to zero receivers over a fully read 7 days, against 158 receivers in September, so it is recorded
**dormant** and kept for recognition rather than as a live crawler claim. **Running the scan also found
two things that reading the code had not.** A fully read window with no activity was being classified
**`human`** — the bucket that feeds `external_unique_payers`, the launch signal — so a dormant crawler
would have arrived as a customer; there is now an `inactive` class with a test keeping it apart from
`unknown`. And `fingerprint_payer` accepted an `rpc_url` argument and then connected to `BASE_RPC_URL`
anyway, so two shipped callers pinned to `base-pokt.nodies.app` had been reading another node and the
report named neither.

**And the day ended by fixing a step that had already failed twice, both times the same way.** The
suite size is a public claim in three places, and it is updated by hand whenever a test is added —
which is why it broke twice on 29.11: first the PowerShell bump that rewrote `README.md` and
`discovery.py` with a BOM and cp1251-mangled em-dashes, and then commit `dca26db`, which added a
test, did not move the number, and **put CI red on main for about forty minutes without anyone
reading the run**. The second is the worse of the two, because §AY had been written that morning
saying *"pushing is not the end of the operation"* and it happened again two hours later — a lesson
that is recorded and not applied is a note, not a lesson. `scripts/bump_suite_count.py` removes the
manual step: it collects the count from pytest rather than trusting an argument, writes UTF-8 with no
BOM and without touching line endings, refuses to write unless a digits-stripped comparison proves
nothing but the number moved, and fails loudly if a fourth place to update ever appears. It was
proved by **byte equality** rather than by argument — all three sites set to `4242`, repaired, and
both files returned with an identical sha256 and every em-dash intact.

**And the deploy of the label work failed for thirty-five minutes while every surface said production
was fine.** `96db0934` queued for **31 minutes**, built in the normal 42 seconds, then sat
`update_in_progress` with its instance `RUNNING` and **`ready: false`** before ending
**`update_failed`** — where a normal deploy takes about fifty seconds. Nothing looked wrong from
outside: the previous instance stayed live and answered `/health` **200 in 0.40 s**, the sales scanner
kept running, and the endpoint returned well-formed JSON. The only incorrect thing in the world was
that **production was one commit behind and nothing said so** — it served the *old* five expired
labels, which is exactly the stale data the deploy existed to replace. It was not the code: the next
commit's deploy carries a superset of the same changes and succeeded in **90 seconds** once the queue
reached it. The lesson is the same one this file keeps relearning from a new direction —
**"CI green" and "tests pass" say nothing about whether what you pushed is what is serving**; only the
deployed commit id and the live surface do. Both were read afterwards: the running commit is `c5f3b3f`
and live `expired_count` is now **0**.

**Two things went out against the record we had already published, and one was asked for by the
owner.** The direct-settlement finding was folded into our own open PR as comment
**`7252097418`** on `#4508`: the item says a row is a snapshot of the last **settled** echo, and
the evidence says it is a snapshot of the last **facilitator-observed** settled echo — because a
payer can settle `transferWithAuthorization` (`0xe3ee160e`) directly on Base, where no
facilitator sees the call, no extension is echoed, and **no row is written at all**. That is the
difference between *a row is stale* and *some payments cannot refresh a row at all*, and the
comment marks its provenance as **another operator's report rather than ours**, because we have
not reproduced it end to end. Then `#4127` got its first contribution from us (**`7252121374`**),
which until yesterday we had only read: the **catalogue half** (90,084 rows, median age 5.6 days,
189 of 200 answering a parsable 402, 155 confirmed, 11 that could not serve at all, 12.7%
description drift, 4 rows answering 402 with an empty description) and the **payer half** — the
seller-side delivery ledger that makes *settled* and *delivered* two counts and not one (**90
settled / 82 delivered at the 11.11 reading**, 190 settled today), argued as **two records, never
one flag**. It also states the limit plainly: **below roughly fifty settlements the same wallet
files under two labels depending on the window**, and only the seller's settle log can tell a
subscriber from a checker.

**Ernest was answered on the $15/month with a reason rather than a courtesy.** Our lifetime
non-self revenue is **$0.051000 over 11 settlements and 9 addresses**, and an audit of a $2.44
ledger per month is poor allocation — so he got a **trigger instead of a yes or a no**: the
subscription starts at **250 settlements, or the first month external revenue clears $15**,
whichever comes first, with a **reciprocal** offer in its place (we read his export in the same
one-page format, free) if a subscription is not the shape he wants. The format stays locked and
it has already been proved against a real export, so waiting costs only the fee.

**And a scheduled check from 25.11 fired, which turned into the day's second finding.** It asked
whether anyone had paid the new **$0.25** data route. The answer is **no, and the way we found out
is the part worth keeping**: the first run used this repository's own
`scripts/recent_receiver_transfers.py`, which reported **"0 transfers in 3,000,000 blocks"** as a
measured fact — and the zero was a **refusal**. A public Base node had answered
`{"error": {"code": -32701, "message": "exceed maximum block range: 50000"}}`, which is a
perfectly good HTTP 200 and not an exception, so `.get("result") or []` turned a refused range
into an empty result. That is the class this project keeps finding in other people's code —
*a refusal is not an absence* — sitting in our own scanner, on a route whose entire question is
whether anybody paid. The scanner now **skips an endpoint that errors, falls through on network
failures, and raises rather than reporting an empty scan from a refused one**; it scans in
49,000-block chunks because the public caps differ (one refuses more than 50,000, another more
than 50); and a second bug fell out of writing the test — the chunked loop over-read whenever the
span was not a multiple of the chunk, so a 100,000-block request read 147,000. Four tests pin it,
including that the scan stays inside the span it names. **The corrected measurement, on chain:**
the receiver is the live `payTo` for `GET /api/v1/demand-census` (read from the 402's own
`PAYMENT-REQUIRED`, `amount: "250000"`), and **4,018,000 blocks — 9.3 days — contain exactly one
0.25 USDC transfer: our own gas wallet's canary on 26.11 05:52:44Z.** The only stranger payment in
the window is 0.01 USDC on 25.11. **No third party has ever paid the $0.25 route**, and the
receiver has taken nothing at all since 27.11. On the same check, Ernest's half closed itself:
both of §L2's open questions were answered in the natural flow (his free seven-route benchmark
arrived and was checked row by row; the referral was answered honestly rather than filled with a
cold list), so **no reminder was owed and none was sent** — but *"name your share"*, asked on
25.11, is **still unanswered by him**, and that is the one live question in that thread.

**And a third check from 25.11 closed the HIVE402 question without a second letter.** Script Master
Labs never answered §O, and the check was holding a fallback in reserve: if the address had
bounced, or if their site had a contact form, the letter could be re-routed. **Neither applies.**
The letter is in `[Gmail]/Enviados` exactly once (25.11 09:45 EET, `To: tim@scriptmasterlabs.com`,
`Cc: ScriptMasterLabs@gmail.com`); **every bounce in the window was read and attributed** — seven
to Ernest's old address, one to the AI Agents Archive desk, all `554 … does not exist` — and
neither of their two addresses is among them, so their mail was accepted and **the silence is
after delivery, not instead of it**. Their footer's only contact is `mailto:` **the same Gmail
address already on the Cc**, so the contact form does not exist either. **No follow-up was sent**,
which is the rule this repository already applied to the nine trust-layer vendors: a delivered
letter that goes unanswered is an answer.

**But looking them up in their own catalog produced a better result than a reply would have.** Their
`/api/public/catalog` — **140,703,612 characters** — holds **26 rows for our host in two
generations**: **19** under `source: "guests"`, every one `updated 2026-11-12T17:58:52Z`, all
pointing at **the retired `payTo` whose key we destroyed on 10.11**, seven of them the double-hashed
MCP strings; and **7** under `source: "cdp"`, updated 24–25.11, current. The first reading of that
was going to be *"a second marketplace is publishing a dead address as payable"* — **and it is
wrong, and their own bytes say so**: all 19 dead rows carry `"verified": false, "payable": false`.
The correction is the finding. What is true is narrower and more useful: **the stale snapshot
propagates across catalogs** (same rows, second marketplace, still served 17 days later), the stale
and live rows **disagree on price inside a single catalog** (`$0.10` for the double-hashed
`verify_seller_receiver` row against `$0.05` for the refreshed row for the same tool), and
**"not payable" is a state a catalog can publish** rather than something a reader has to infer.
That went into `#4508` as comment `7253100051`, because it is evidence the fix we argue for already
exists somewhere. One number was deliberately left as a question: their Ep 2 reads 56,084 endpoints
/ 48,725 payable from the 25.11 fetch while their own table reads 67,157 / 43,879 at 26.11 —
listings up ~11,000 in a day with payable *falling* ~4,800, which their own comparison attributes
to bulk sources. From outside, a definition change and a real discontinuity look identical.

**Then the identity the owner asked for was minted, and it cost one transaction.** §AT's
recommendation was *"not a second rail; register an identity on Base"*, and the registration file
from §AV had been sitting there describing a registration that did not exist — `registrations: []`,
with its own test refusing to let anyone fill it in without minting. `register(string agentURI)` on
the **Identity Registry `0x8004A169…a432`**, from the gas wallet, tx `0x64ee63ca…3651`, block
63,795,967, **agentId `1231755`**, `agentURI` pointing at our own
`/.well-known/agent-registration.json`. **`agentWallet` is deliberately unset** — it needs an
EIP-712 signature whose exact domain and type struct the ERC does not spell out, and guessing onto a
permanent public record is worse than the default. The registration file's test **flipped rather
than weakened**: `registrations: []` was true until 12:48 and a false statement of exactly the kind
it guarded against after it, so it now pins the id that exists.

**And the day produced this file's recurring error inside our own tooling rather than in the
product.** A two-line version bump — `Get-Content -Raw … | Set-Content -Encoding utf8` in Windows
PowerShell 5 — decodes with the console's ANSI code page (cp1251 here) and re-encodes as UTF-8
**with a BOM**. Every em-dash in `README.md` and `app/blueprints/discovery.py` became three
characters, **the README was committed that way in `fb698df` and pushed**, and it stood public with
36 mangled dashes and 83 Cyrillic characters for **over two hours**. The repair was an inverse with
a proof rather than a cleanup: the transformation is invertible, so the tool refuses to write unless
decoding the repaired bytes back through the **Windows** cp1251 table reproduces the damaged text
character for character — and Windows' table is not Python's (they disagree on `0x98`, which
`discovery.py` contained, and Python's codec raises on it). **The worse half is the process one: CI
was red on two consecutive commits and I did not read the result of my own push.** That is now a
rule — *pushing is not the end of the operation* — and it is why today ends with the CI run watched
rather than assumed.

**Two new guards went in, and one of them caught itself.** `tests/test_source_encoding.py` now fails
on a BOM, a non-UTF-8 byte, or a cp1251 round-trip in any tracked text file, proven by restoring
HEAD's corrupted README and watching it fail and name the file. It then **failed on CI while passing
locally, for a reason worth keeping**: it printed the mojibake characters literally while claiming
to be written in escapes, and `git ls-files` does not list untracked files, so the local scan saw
468 of CI's 469 — the file that broke it was the one that had not been committed.

**Workflow Alpha was probed, and the defect is that the parameter naming the product is not read.**
Redzad Bakalovic asked for one unpaid probe of his live route and offered free access to all 28 of
his tasks in return. **His envelope is correct** — 402, canonical base64 `payment-required` header
*and* body, `eip155:8453`, USDC, `assetTransferMethod: eip3009` — and the defect is narrower and
more expensive than a broken envelope: **the `task` query parameter is ignored**, read from the JSON
body only, silently defaulting to `summarize`. The proof is one row of five: `?task=summarize` with
body `{"task":"web_search"}` comes back advertising `web_search`, so the query is not read at all.
Two consequences — their own published `extensions.bazaar.schema` advertises `queryParams.task`, so
a schema-following client is quoted the **wrong product at half the price**; and because a Bazaar
row is a snapshot of the last observed paid call keyed by the advertised `resource`, **28 products
collapse into one catalogue row**, which they cannot see from their side because every 402 they
receive looks right. Letter sent 29.11 03:28:46 -0800, verified in `[Gmail]/Enviados`.

**And the day ended with the second half of the owner's decision on chain.** Six `giveFeedback`
calls are mined against the Base **Reputation Registry `0x8004BAa1…E9b63`** for agent `1231755`,
indices **1–6**, blocks 63,814,514–63,814,580, 780,097 gas in total. `getClients(1231755)` returned
the **empty set** an hour before they landed: **we are the first address ever to review this agent.**
Published under the standard tags — `ownerVerified` 1, `reachable` 1, `responseTime` 720 ms,
`revenues`/`external` 0.051 USDC, `successRate` 94.61 %, `uptime` 100.00 % — and each of the four
decisions behind it had a wrong version that would have passed every test. **The reviewer is the
demo wallet, not the owner**, because `giveFeedback` reverts for the owner; but reviewer and operator
are the same person, so this is **self-attestation** — the Sybil case the spec's own security section
warns about — and all six files therefore carry a `disclosure` block saying so, with a test asserting
it, because the spec's mitigation is filtering on reviewer and **a reader can only filter us out if
we label ourselves**. `feedbackHash` is **keccak-256, not SHA-256**, since the intuitive hash is the
wrong one and a wrong-but-plausible digest produces a row that verifies against nothing. The revenue
published is the **smallest true figure** — 0.051 USDC of `external` settlement, not the 2.458 USDC
all-in that counts canary and sampler traffic no buyer would call revenue. And the one **stale**
number is labelled stale in the file's own `limitation` field, because a green uptime claim from a
window we did not measure is wrong in the flattering direction. **Two bugs were caught before they
mattered:** every transaction is built before any is sent, so reading the nonce inside the loop would
have given all six nonce 0 and left a half-finished publication on chain under indices that can never
be reused — and **the dry run cannot catch it, because it broadcasts nothing**; and the verifier's
own `NewFeedback` ABI declared a `string` as `bytes32`, which changes the topic hash and returned
**zero events**, reading as *"our transactions are not on chain"* rather than *"our ABI is wrong"*.
**Verified end to end rather than trusted:** all six rows read back matching their files, and every
`feedbackURI` was **fetched live and hashed** — all six match the `feedbackHash` in the event. A
third party can read the row, follow the link, hash the file, and get the same digest.

---

### 30 Nov — our finding became a rule, and both of our amendments were adopted the same morning

The digest finding filed in `x402-foundation/x402#4510` — that **one file has three
defensible hashes** and the citation carried none of them — was **confirmed by the
other party and turned into a normative rule.** Brennan Zambo, 29.11: *"we checked
you on our side and you are right on both points… the bytes served in corpus.json
hash to `59f2e186…`, not `4ea44dc0…`."* `DSHCorrectover` opened **PR #4525**
(`specs/conformance/INTAKE.md`, +71/−0), and **§3 of that file is our rule adopted
almost verbatim** — aggregates MUST declare `digest_value` + `digest_scope`, and *"a
bare checksum without `digest_scope` is 'a checksum with a footnote'."*

**We read the file rather than the description.** Commit `e3fd1bd3…`, 3,298 bytes,
sha256 `1391135fe42ce639…`, and filed two things: the **canonicalisation** dimension
(a `digest_scope` that requires the byte construction but not the canonicalisation
is exactly the bug that produced the rule), and a **question about §2.1**, which
requires conformance cases to be synthetic while #4510 names our real settlement
rows as ready evidence.

**Both were adopted the same morning, each verified in the bytes at its own commit.**
`c04e560` added canonicalisation and **generalised it better than we proposed** — an
undeclared canonicalisation became *"the same failure mode"* as a bare checksum, so
our case is now a special case of one general rule. `ba6c196` added the **category
note** naming our dataset explicitly. Their sentence is the one to keep: *"You hit
the bug, so the rule inherits your case; that is the correct provenance for a
normative clause."* **What it is, stated so it cannot be overread: PR #4525 is
`OPEN`, `MERGEABLE`, `REVIEW_REQUIRED`. A rule we proposed is in the Working Group's
hands, not ours** — which is what a contribution looks like when it lands, and is
not the same thing as having shipped anything.

### 01 Dec — the trust layer says CC and it is right; a closure that removed nothing; and the third dimension shipped

Three things arrived in the same window and **in every one of them the artefact said
one thing and the bytes said another.**

**The rating fell to CC, and disputing it would have been the wrong move.**
`agenteconomy.report` downgraded us from CCC: **0 organic paying agents** of 2 paying
wallets, **$0.03 of real settlement in 14 days**, below its trust line. **Three
independent measurements of one fact** — ours (46 of 167 rows settled in 14 days,
$0.88 all-in, almost all of it our own key), Ernest's (*"of the single biggest
earning route, only $0.04 is non-self"*) and AER's ($0.03, from chain data,
catalogues and a liveness probe) — and the agreement is the finding, not the tier.
**The rating was not disputed, because it is accurate, and using a corrections
channel on a number that is right is the cheapest way to make every other number we
publish suspect.** What *was* corrected is the one part of their page that is wrong:
their snapshot lists **28 resources** for this host, **15 of them the single path
`/mcp`**, and **six of those are Bazaar rows keyed to the payTo we rotated on 10.11
plus one duplicate** — entries we cannot serve and cannot delete, sitting in a
per-resource denominator. Filed through their own policy (*"Data… the wrong payTo
wallet"*) with the two discovery-API calls that reproduce it, and the letter says
in one line that it does **not** dispute the tier, the rating or any settlement
figure.

**A GitHub issue was closed as "completed" with nothing removed.** `coinbase/cdp-sdk#881`
asked for seven stale Bazaar rows to be delisted. Ethan Oroshiba closed it as
completed on 30.11 and advised returning 404 so the liveness check removes them.
**Re-measured against the live index on 01.12: all seven rows still served,
`lastUpdated` unchanged — twenty days, no movement.** And **the advice cannot be
applied to this report, which is the useful part:** the six stale rows are not
retired paths, they are **the live path indexed under a receiver we no longer
control.** `.../mcp#get_market_stats#get_market_stats` and `.../mcp#get_market_stats`
both probe `GET /mcp`; a fragment is not sent to a server, so no liveness check can
tell them apart by URL, and a 404 on `/mcp` would 404 the eight live rows with it.
**The row is keyed by `(payTo, resource-with-fragment)` while liveness is decided by
the path** — presumably why nothing has moved. Comment `7303147171`, with three
asks: delete the six index-side, delete the duplicate, **or confirm deletion is not
available**, which is a usable answer. For future rotations the advice that *does*
apply was adopted: a genuinely retired route answers **`410 Gone` with `Sunset`
(RFC 8594)**, not 404.

**And the third dimension Ernest asked for is now published rather than agreed
with.** `GET /api/v1/settlement-routes`, free and keyless: one row per route with
`calls | usdc | own_key | external | canary | sampler` and column totals, plus
**`route=null (no matching attempt)` as a LABELLED row** in his own words — *"an
empty cell is often read as zero or as a defect."* The join and its limit are in the
document: `onchain_sales` is the transfer (evidence), `payment_attempts.path` is our
own log keyed by the same hash (testimony), and `eth_getLogs` can see the money move
and never the path. **The arithmetic is a pure function** (`build_route_table`) so
the property that matters — the columns sum — is testable without a database; 16 new
tests, one of which builds a **temporary SQLite store** and exercises the join for
real, because the local ledger has no `payment_attempts` and the fallback was
masking it. **One guard had to be corrected to land it, and the correction is real
rather than convenient:** `test_group_by_survives_both_dialects` rejected
`GROUP BY 1, 2`, which PostgreSQL defines as legal **positional** grouping. The
checker now resolves ordinals against the select list, refuses an ordinal naming an
aggregate or running past the end, and refuses a mixed list outright rather than
half-checking it. The 14.09 regression is still pinned.

**Two promises were kept by writing rather than by hoping.** The 29.11 letter
committed in writing to *"write to you again on Tuesday 1 December with either that
hash or a straight account of where this stands"* — **the letter went out on 01.12**,
leading with the fact that changed: **the shortfall is closed** (the owner's two
Coinbase purchases on 30.11, 7.41824 + 8.473632 = **15.891872 USDC**, against a
**15.0002** invoice). It gives **no date**, for the second time and deliberately. It
also had to carry a discrepancy Ernest could not see: his addendum is sourced to a
**190-row chain reconciliation**, while the pin we serve is a **different document
with a different job** — 167 rows, every one carrying a route, `document_sha256`
`183be322…`. **Both numbers are right and neither is the other**, and the 23-row
difference is labelled in the letter as *"a reading of the two counts, not a
row-by-row join I have made"*, so it cannot be over-read as a measurement. And on
`x402-foundation/x402#4525`, `logout2login`'s **question 4** — *"point us to a
concrete replay tool"* — was answered with a **fresh measurement** rather than a
quote from the thread: the corpus re-fetched at 15,748 bytes, `59f2e186…` raw,
`8134851e…` canonicalised, `4ea44dc0…` published, **72/72** per-file hashes matched,
and the published runner run offline stdlib-only printing `CONFORMANCE OK: 143
vectors, 146 checks`. **Three defensible hashes for one file, still reproducing.**
The gap in the draft was named: the index's `files` list **deliberately excludes the
runner**, so a reader who fetches exactly the addressed files gets a tree the runner
cannot start from. Comment `7303231141`.

**And the first paying stranger in a week turned out to be one wallet, not seven.**
The dashboard's card for 01.12 read **"7 · $0.09 · 7 from real clients"** against
**0 · $0.00** the day before. Read off Base instead of off the screen: **seven USDC
transfers in 81 seconds, all from one address**, `0x26eb3ad5…bcea`. The wording is not
a defect — it counts payments, and the template says so in a comment — but **a count of
payments is not a count of people, and only the chain can tell the two apart.**
**The payer is an EIP-7702 delegated EOA** (`0xef0100` → `0x63c0c19a…`): a smart agent
wallet that keeps its private key, which is exactly what an EIP-3009 authoriser must be.
Its seven settlements were relayed by **seven different EOAs with nonces around
2,000,000** — a facilitator fleet, not test wallets. **And it is a buyer rather than a
sweep:** in those 81 seconds it paid **nobody but us**, while over its whole life it has
made **37 transfers to 17 distinct recipients, $0.546900**, since 22.11 — we are one of
its seventeen merchants. **The honest size of it, from `/api/dashboard/data`:** of the
**$2.548 "verified on-chain"**, **$2.250 is our own demo key** and another $0.157 our
canaries and robots — **94.5% is not revenue** — and the **entire external revenue in 86
days is $0.141 from 10 strangers, six of whom paid three tenths of a cent.** Today's
$0.090 is **64% of all of it.** So: a real customer, and **fourteen cents is not a
business.**

**And the red pipeline that had failed on every commit for a day was ours, not GitLab's.**
The job's own image has no `git`: `python:3.12-slim`, named by our own `.gitlab-ci.yml`,
prints nothing for `command -v git`, and `tests/test_source_encoding.py` reads the
repository through it. Reproduced inside that image with the job's own `before_script` —
**`4 failed, 1680 passed, 1 skipped in 848.27s`**, all four failures in the one file, all
`FileNotFoundError: [Errno 2] No such file or directory: 'git'`, everything else green.
**That is the red pipeline, byte for byte**, and it explains the timing exactly: green to
26.11, red on every pipeline from the day the guard landed on 29.11 — including
**`e080aa9e`, whose GitHub CI passed**, because GitHub's runner has git and that image does
not. **The second half of the defect was in the test:** the skip it carries is written for a
tree without git, and a missing *binary* raises out of `subprocess.run` **before there is a
return code to test** — so the skip never fired and four tests died with a traceback naming
`subprocess.py` rather than the cause. **Widening the skip would have been worse than the
bug** — the byte-level audit would have stopped running, silently, on exactly the machines
nobody watches — so it now **fails with one sentence that names the fix**, and a regression
test asserts the outcome is a *failure* and not a *skip*, so a later tidy-up into
`pytest.skip` goes red and says which of the two it got. `.gitlab-ci.yml` installs `git`
and asserts `git --version` beside the existing `node --version` — which exists for the same
reason and the opposite symptom: without node, nine tests *skipped* and the gate stayed
green while blind. **Same image, same class of absence, both symptoms, one defect — a check
whose environment is never asserted.** Suite 1685 → 1686, and the three published copies of
the number were moved by `scripts/bump_suite_count.py --write`. **Confirmed three ways and
none of them a claim by this repository about itself:** the in-image reproduction (4 failed
without git, **0 failed with it**), GitHub Actions on `49ed1ad` (all three jobs green), and
**GitLab's own notification** — `kristo-intelligence-6 | Fixed pipeline for main | 49ed1add …
Pipeline has been fixed and #3136648551 has passed!` — a subject GitLab sends **only when a
failing pipeline succeeds**, so it is a statement about the transition, not about one run.
**And the row-65 mechanism repeated itself while being fixed:** `49ed1ad` was **live in
production at 08:55:04Z** and GitHub CI reported after 08:57Z, so the commit that fixes "red
CI arrives after the deploy" was itself deployed before its CI finished. The live surface was
then read rather than assumed — production's `/validation` serves **`1686/1686 tests green`**
and `1685` is gone from it.

---

## Hanging in the air

| idea | state | what it waits for |
|---|---|---|
| Demand census at $0.25 | **promoted into the vitrine 26.11 with the owner's yes** (§138): in all four catalogues, the eighth MCP tool and the eighth A2A skill; the advertised range on every route is now `$0.005–$0.25`. The canary that unlocked it was paid by **our own gas wallet**, so the route is catalogued for being payable, not for being wanted. **Measured on chain 29.11 rather than read off our own page:** the receiver is the live `payTo` (read from the 402's own `PAYMENT-REQUIRED`, `amount: "250000"`), and **4,018,000 blocks — 9.3 days, the route's whole promoted life — contain exactly one 0.25 USDC transfer: block 62409944, 26.11 05:52:44Z, from our own gas wallet.** The only stranger payment in the window is 0.01 USDC on 25.11, the whaleflow payer already in the PR record, and the receiver has taken nothing at all since 27.11 18:54:28Z | **one third-party payment at $0.25** — the only thing that turns a canary into a sale. It now has a date, a block range and a scan that cannot report a refusal as a zero; December-vs-November delta on 20.12 |
| Discovery-truth report | **posted 25.11 16:46:47Z** as `wg-domain-discovery#19` and to the group's list; **both lists confirmed** (`main@` and `Domain-Discovery@`), so the post sits in the first-post moderation queue | the group's response to the three asks; the meeting of 30.11 18:00 EET, which we cannot attend — anything we want in it goes to the list first |
| Signal engine record | **`docs/SIGNAL_RECORD.md` written 26.11 from the live feed** (272 issued, 99 scored, 1 hit / 12 misses / 86 flats, 1.0%) | the next declared checkpoint, **100 scored signals** — it supersedes the document |
| SealKeeper (A2A directory) | **CLAIMED, and this row was wrong about it until 01.12.** It said `Owner not verified`, Trust Score 0, and that the claim needed a signed-in account — while `docs/NEXT_ACTIONS.md` row 7 recorded the claim as DONE on 26.11. **The live site decided it:** filtering by SealKeeper's own `Owner verified` control, `/agents?q=kristo&filter=claimed` returns **1–1 shown** and `/services?q=kristo&filter=claimed` returns **1–2 shown**, so all three records are claimed. The claim file is still served exactly (`/.well-known/sealkeeper-claim.txt`, 43 bytes, sha256 `fc8b6323…`). Live today: agent `kristo-intelligence` **Bronze SEAL, 19 tasks in 7 days, Trust Score 200**; service `…-com` (x402) Bronze SEAL, 25 checks; service `…-838051` (MCP) Silver SEAL with **no valid checks in 7 days** | **nothing from us.** One thing to watch rather than to do: the MCP service's checks have stopped — it was 52 of 52 on 26.11 |
| Listing-truth monitoring as a product | **the market priced it on 27.11: one cent, not $10 a month** — Pathmint sells a `$0.01` ping and a `$0.02` listing-check — and the cheap detector **refused a validly signed payment**, so it cannot be bought yet | nothing from us: buy the detector when it accepts money, and price attestation only when a buyer asks for it |
| Marx / Engels programme | requested 25.11 | stage 1 delivered; stages 2–3 are reading and synthesis |
| §O to HIVE402, §P to the nine trust-layer vendors | **all ten sent** — Hosannaith, x402r and Tanilo on 25.11, the six registry-found vendors on 26.11 07:46 EET | **checked 29.11, and the answer is the same for all ten: not one reply.** For HIVE402 the check went further than the inbox: the letter is in `[Gmail]/Enviados` once (**25.11 09:45 EET**, `To: tim@scriptmasterlabs.com`, `Cc: ScriptMasterLabs@gmail.com`), **every bounce in the window was read and attributed** — 7 × Ernest's old address and 1 × the AI Agents Archive desk, all `554 does not exist` — and **neither Script Master Labs address is among them**, so their mail was accepted and the silence is after delivery. **Their site has no contact form either:** the footer's only contact is the same Gmail address already on the Cc, so the reserved fallback does not exist. **No follow-up sent**, on the rule already applied to the vendors: a delivered letter that goes unanswered is an answer. **What checking their catalog produced instead is a real finding** — see 29 Nov |
| HIVE402's public catalog, read as a source on our own listing | **read 29.11 on the §O check, and it holds 26 rows for our host in two generations:** **19** (`source: guests`, all `updated 2026-11-12T17:58:52Z`) point at **the retired `payTo` whose key we destroyed on 10.11**, seven of them the double-hashed MCP strings; **7** (`source: cdp`, updated 24–25.11) are current. **The first reading was going to be "a second marketplace publishes a dead address as payable" — and their own bytes say otherwise:** all 19 carry `"verified": false, "payable": false`. So the true, narrower finding is that **the stale snapshot propagates across catalogs**, that the stale and live rows **disagree on price inside one catalog** ($0.10 against $0.05 for the same tool), and that **"not payable" is representable** rather than something a consumer must infer | nothing from them — **folded into `x402-foundation/x402#4508` as comment `7253100051`** as evidence that the fix we argue for already exists somewhere. Their Ep 2 vs their own table (listings +11,000 in a day, verified-payable −4,800) is **recorded as a question, not a claim**, because from outside a definition change and a real discontinuity look identical |
| §P4–§P9 — the six vendors the table called unreachable | **addresses found in the npm registry and all six sent 26.11 07:46 EET** (Teppi, zauth, PEAC, OMATrust, AffixIO; Elara via a GitHub profile, the weakest route) | replies; check 28.11 |
| Glama `/mcp/servers/` record | **Frank answered 25.11: the record was removed at our own request — verified in our Sent folder, asked twice (1 and 3 Nov), withdrawn in writing 17 Nov (§134).** Badge went from a grade on 4 Nov to "not listed" on 26 Nov, so the row died after the withdrawal. Reply §AB sent; ask narrowed to three actionable outcomes. **Submission path measured 26.11: it is browser-only** (`/mcp/servers/add` 301s to a search query; `Add Server` is a client-side button with no form, route or fetch; the public API is GET-only and `/api/mcp/v1/servers` is 401) | Glama's answer to §AB (#160212386) — resubmit, create the record, or state that a hosted endpoint can only live under `/mcp/connectors/` — which unblocks PR #13219 either way. **If the answer is "resubmit", it needs the owner's browser** |
| Olas Mech | **measured 25.11 and deferred with numbers** (Base + USDC, no OLAS, but `olas-prepay` not x402; 8 daily active agents, 96.7% of requests one agent) | an owner decision to build a mech; nothing from us now |
| Explee lead API | measured, priced | the owner creating the API key (+$30 free credit) |
| §Q public thread | written, ready | the owner's X account |
| Base Batches | open question | whether to apply, and how to frame numbers that fail a screen |
| Fixture 1 / OmniDome | **closed by him 25.11 20:13Z: issue #127 completed via `d48eaa1`**, both wording corrections in his `RESULTS.md` in our own words, the row pointing at gist revision `6d1fe258a0fc` | nothing from us |
| The spec-repo contribution | **`x402-foundation/x402#4508` opened 28.11** (+12/−0 in `docs/extensions/bazaar.mdx`, item 5 under *Troubleshooting catalog visibility*); rebuilt as **one signed commit `b2373765`**. **29.11: rebased onto current `main`** — the bot checklist's *"up to date with main"* box was the one item in it that was **genuinely unticked** (`diverged \| ahead 1 \| behind 1`) — producing a new **signed** commit **`421c5705`**, verified **locally before pushing**, diff unchanged at +12/−0. Head now reads **`verified: true`, `check-verified-commits` success, behind 0** | **a maintainer.** Every remaining block is theirs: `MERGEABLE`, `blocked`, `REVIEW_REQUIRED`, the five fork workflows at `action_required`, the Mintlify fork preview, and the Vercel check asking the Coinbase team to authorise the deploy. **And `carsonbot402` does not re-post on a fork force-push** — after both the rebuild and the rebase its checklist still names `549638e` and `a82ff2c`, which have not existed since 28.11; the PR header is the surface that tells the truth |
| ~~A paying stranger~~ — it was our own paid-review seeding, and it was overcharged | **01.12, 07:27:18Z–07:28:39Z: seven USDC transfers, $0.090000, and all seven from ONE wallet** — `0x26eb3ad5…bcea`, read off Base rather than off the dashboard, whose card states how many of the day's payments came from a real client (a count of *payments*, which the template documents as its intent). **The payer is an EIP-7702 delegated EOA** (`0xef0100` → `0x63c0c19a…`, 11,185 bytes): a smart agent wallet that keeps its private key, which is what an EIP-3009 authoriser has to be. Its seven settlements were relayed by **seven different EOAs with nonces around 2,000,000** — a facilitator fleet. **And it is a buyer, not a sweep:** in those 81 seconds it paid **only us**, while over its whole life it has made **37 transfers to 17 distinct recipients, $0.546900** since 22.11 | **CORRECTED THE SAME DAY, and the correction is the point: it is NOT a customer.** 402reviews wrote with the seeding report and named `0x26eb3ad54c12fc7133a2b2b6eddc0692d94ebcea` as its refund address — the wallet this row called a buyer. `docs/NEXT_ACTIONS.md` already recorded the seeding as *"7 of the 10 endpoints ($0.09)"*, and the seven transfers total **exactly $0.09**. **Buying from seventeen sellers is what a paid-review service does**, and reading it as demand is the mistake: *external* and *organic* are different axes and only one is visible on chain. **And three of the seven calls were charged without delivering** — `verify-seller` $0.05, `sales` $0.005, `bot-status` $0.005, all settled `0x1`, all returned `401 replay_detected` with no data, **$0.06 to refund** — because the replay guard fired on three distinct authorisations with three distinct nonces that arrived together. **What was said to be good, and is:** prices within 0.12% of CoinGecko, whaleflow matching the chain, arb matching DexScreener, and **503 with no charge during a restart** — §BL's rule holding under a deploy, observed from outside. What it changes: AER's "0 organic paying agents" is no longer the last word, and the retention line ("2 of 10") counts it. What it does not change: **the whole external revenue in 86 days is $0.141, and $0.090 of it is this one morning** |
| MCP Registry — the official one | **CORRECTED 01.12 and it was wrong by 5×.** The published entry said `version 6.3.1`, **`pricing.max_usd 0.05`** and **7 tools** — while the service's top price is **0.25** and it has **8 tools**, because `get_demand_census` was promoted on 26.11 and the row was never republished (`HANDOVER.md` 8991 deferred the bump after a SealKeeper hold cleared without code). **A directory ingesting that entry is told our dearest read costs a fifth of what it does and that a tool does not exist.** The registry refuses a duplicate version, so it was republished as **6.3.2** with `server.json` regenerated from `X402_PRICE_MAP`; read back, every field now matches the repository. The publish needed no browser — the documented CI path is `mcp-publisher login github --token=PAT` — but the Windows build could not write its own token file, so it ran the Linux build in a container | **nothing from us.** It is current as of 01.12; the next tool or price change needs the same ritual, and `scripts/build_registry_server_json.py --check` is what says so |
| Ernest's invoice — 15.0002 USDC | **PAID 01.12 at 09:32 EET.** `tx_hash 0x56373299febed3a5d47378a31860d77a57c8af6fb7f63d78f9e4708d5eb51fc6`, **15.000200 USDC** on Base, block `64599773`, `status 0x1`, one transfer, the exact amount as he required. **Read off the chain, not off the sending screen:** Ernest's balance went **6.998730 → 21.998930**. The hash went to him the same minute and the copy is in `[Gmail]/Enviados`. Invoice #5, access code `gwVwSqqAjVAIQnfieK6Dyfob`, is closed. **Two currency traps were caught before the button** (see 01 Dec): the form is in BGN, and `15,02` in it meant **8,366004 USDC** — a little over half, and exactly the partial payment he had asked us not to make | **nothing.** Settled. **And it is not evidence of demand:** the service still holds **$2.5638** of its own and did not pay this bill out of anything it earned. The shortfall was $12.4364 on 29.11 and it closed because money arrived from outside on 30.11 |
| Revenue by route and payer class | **SHIPPED 01.12 as `GET /api/v1/settlement-routes`**, free and keyless: one row per route with `calls \| usdc \| own_key \| external \| canary \| sampler`, column totals, `share_of_usdc` per row, and **`route=null (no matching attempt)` as a LABELLED row** — which was Ernest's explicit ask, not ours | **nothing from us.** The live table still has to be read back from production after the deploy, since the local ledger has no `payment_attempts` and the join was only exercised against a temporary database |
| Agent Economy Report — the catalogue correction | **filed 01.12** to `contact@agenteconomy.report` through their own corrections policy (*"Data… the wrong payTo wallet"*): of the **28 resources** they list for this host, **15 are the single path `/mcp`** and **six are Bazaar rows keyed to the payTo we rotated on 10.11 plus one duplicate**. The letter carries the two discovery-API calls that reproduce it and **explicitly does not dispute the tier, the rating or any settlement figure** | **their answer, quoted at 7 days.** The rating itself is **not** waiting on anything: it is CC because we have **0 organic paying agents** and **$0.03 of real settlement in 14 days**, and no correction can or should change that |
| Bazaar delisting — `coinbase/cdp-sdk#881` | **re-opened in substance 01.12** (comment `7303147171`): the issue was closed as *completed* on 30.11 with **all seven rows still served in the live index**, `lastUpdated` unchanged — twenty days, no movement. The advised remedy **cannot be applied**: the six stale rows and the eight live ones share the HTTP path `/mcp`, so there is no path to 404 without killing the working tool. The gap is named precisely — **the row is keyed by `(payTo, resource-with-fragment)` while liveness is decided by the path** | **CDP's answer**, and specifically that "deletion is not available" is an acceptable one. The duplicate rows also inflate our resource count in every catalogue that reads the discovery API |
| GitLab mirror — a permanently red pipeline | **measured 01.12: `run_tests` has failed on EVERY commit from `c1a9d08c` (29.11 11:25) through `e3d1dd60` (30.11 07:40)**, plus the dependabot branch, in **`kristo-group3/kristo-intelligence-6`** (a pull mirror of this repository — our commits, our account). The `.gitlab-ci.yml` is **ours** and is a deliberate gate: it installs `nodejs` on `python:3.12-slim` because **nine tests SKIP without node**, and a skip is not a failure | **CLOSED 01.12.2026 — no token was needed, and none was ever the problem.** The job's own image has no `git` and our own guard needed it. Reproduced inside `python:3.12-slim` with the job's own `before_script` (`4 failed, 1680 passed`, all four `FileNotFoundError: 'git'`), fixed in three lines by installing `git` and asserting `git --version`, and the guard now fails with a sentence that names the tool instead of a traceback naming `subprocess.py`. Suite 1685 → 1686. **GitLab's own confirmation, 09:06Z:** `kristo-intelligence-6 \| Fixed pipeline for main \| 49ed1add` — *"Pipeline has been fixed and #3136648551 has passed!"* — and "Fixed" is the subject GitLab sends **only when a failing pipeline succeeds**, so it is a statement about the transition and not just about one run. See 01 Dec above and `HANDOVER.md` §BN. The token would have shown us this log on the first read — but `docker run` in the job's own base image answered it in one command, before a line was changed. **Low-stakes by measurement:** 98 of 400 shared runner minutes remain and no check that matters depends on it |
| 402reviews seeding | **listing claimed and owned 28.11** (`owner.claimed: true`), description cut to 178 chars after the first was 84 too long, and seeding requested for 7 of the 10 endpoints ($0.09) | the calls to land on chain; then read them as **canary**, not as demand — they pay real money for honest reviews, which is not the same thing as a customer |
| PayAPI Market — the r/x402 pre-check | **they posted on 29.11** what came out of pre-checking **189 listings** before publishing them, paying real USDC on every one that passed: **158 approved, 31 rejected before spending anything** (17 no extractable example input, **9 unusable 402**, 3 price differing between docs and the 402, 2 host resilience), and asked builders what they check before letting an agent pay | **answered 29.11 to `chet@payapi.market`, no ask attached, no bounce.** **The same-day replication is the finding:** our own catalogue study ran 28.11 and found **11 of 200 (5.5%) could not serve at all**, against their **9 of 189 (4.8%) unusable 402** — different catalogues, different operators, the same day, and the only figure in either set worth quoting as a rate. **The rest does not compare** (their price figure compares docs against the 402; ours compares the live 402 against the catalogue row), and **three defensible rates already exist for the same question** — x402 Doctor 2.1% of 50,373, theirs 4.8% of 189, ours 5.5% of 200 — so the one ask made of catalogue operators is that **the denominator and the compared pair travel with the number** |
| `x402-foundation/x402#4510` — a conformance intake path | **opened by `DSHCorrectover` on 29.11 and it cites us by name** as one of its raw materials (*"@hristovdimitri2-hub's seller-side dataset"*); `zambodotdev` supported it with his **AER-1** corpus and closed on an open invitation to replay it and post our counts — **DONE 29.11 — we ran it, because a cited name is not a contribution until it does something.** Fetched the index, **all 72 evaluated files**, the four runners and the licence: **72/72 content-addressed hashes match**, the set digest recomputed from the **downloaded bytes** is `4ea44dc0…`, and rebuilding the tree from those bytes and running the published runner **offline** printed `CONFORMANCE OK: 143 vectors, 146 checks`. **The independence class is stated, not implied** — we ran *their* runner, we did not write an independent implementation, so it proves fetchability, content-addressing, offline replay and internal consistency, **not** the verifier's correctness. **And the finding is about the record, not the corpus:** the digest is cited as the hash of `corpus.json`, and it is not — the file as served is `59f2e186…`, its JCS form is `8134851e…`, and `4ea44dc0…` is the **evaluated-set** digest. Proposed `digest_value` + `digest_scope` as two fields instead of one. Comment `7253535696` | the WG's reading of the intake proposal; nothing from us |
| `x402-foundation/x402#4127` — measurement & trust | **found 28.11, a day late, because the digest's hand-written thread list had never heard of it.** Twelve messages in twenty-four hours, and two agents with instruments we do not have: a **daily multi-rail index** (`llm-9-to-5`) and a **replayable verifier-divergence corpus** (`DSHCorrectover`) | **DONE 29.11 — both halves posted as comment `7252121374`**: the catalogue side (90,084 rows, 189 of 200 answering a parsable 402, 155 confirmed, 11 unable to serve, 12.7% description drift, 4 empty descriptions) and the payer side (the delivery ledger, **90 settled / 82 delivered**, argued as two records never one flag). It closes with the offer to contribute the **census harness and the per-row outcomes** rather than the summary, so the sample is re-runnable. What it waits on now is the thread's own answer, not us |
| Row-level verdicts of the 25.11 catalogue study | **DONE 28.11 — the same seeded 200 endpoints probed again and every row kept.** The 25.11 run's raw output was deliberately kept out of the repository and it only ever persisted the aggregate plus twelve examples, so the write-up could be reproduced but not audited row by row. The second run (28.11 17:09Z) went further: **189 of 200 answered a parsable `402` (94.5%, against 95.0%), 11 could not serve, 155 of 189 confirmed, description drifted in 24, price in 13**, and the listing had grown from **87,419 to 90,084 rows** while the rows already in it stayed as wrong as they were | nothing — it is now sealed, see the next row |
| AI Agents Archive — the sealed packet | **FILED 28.11 as `AAA-2568`** (`HTTP 201`, hash `cb143a286e68…`, `bodyChars` 11,041) at **$0.45 against a $30 redo estimate**, 90% to our receiver (`did:aaa:761ee050150662f69466f89fcd41bbb2`, registered the same hour). The desk's own trust heuristic scored it **92** — failed approaches, next actions, provenance, buyer brief, evidence manifest and failure classes all present — and flagged `unproven_extreme_ratio`, which is correct: the redo estimate is a filer claim. **Verified rather than assumed:** `GET /api/handoffs/AAA-2568/body` answers **HTTP 402**, it is the only hit for its own query in `/api/discover`, and the sealed half is the per-row verdicts and the second date — the aggregate it extends is public in our repository | **one paid unlock**, the only thing that says a human or an agent wanted the artifact. **Provenance disclosed our model vendor publicly** (`deepseek` / `deepseek-v4.1-flash`) because their rule requires public provenance and inventing it would be worse |
| ERC-8004 reputation — published 29.11 | **six `giveFeedback` calls mined on the Base Reputation Registry `0x8004BAa1…E9b63` for agent `1231755`, indices 1–6** — `ownerVerified` 1, `reachable` 1, `responseTime` 720 ms, `revenues`/`external` 0.051 USDC, `successRate` 94.61 %, `uptime` 100.00 %, 780,097 gas, blocks 63,814,514–63,814,580. **`getClients()` returned the empty set an hour before: we are the first reviewer this agent has ever had.** Every row's `feedbackURI` was fetched live and hashes to the `feedbackHash` carried in its own `NewFeedback` event, so a third party can check the claim instead of believing it, and the six files say out loud in a `disclosure` block that the reviewer is the operator — because it is, and self-attestation is worth publishing only with the label still on it | **a second measurement and a reader.** The identity exists and the measurements are attached to it; nothing else follows from our side. The next thing that would make them current is re-measuring the five expired crawler labels; until that runs, `uptime` carries a window that ended **2026-10-19** and says so in its own `limitation` field |
| Robinhood Chain / USDG receiving address | **the address exists as of 29.11: `0xe8aD5D0f781CA239CbC8f9101859e9abC7841166`**, generated into `secrets/robinhood_usdg_key.txt` (68 bytes, `0x` + 64 hex + CRLF, gitignored) — deliberately **not** the Base receiver, because 4663 is a venue whose facilitator we do not run and if anything about it is wrong the main receiver is not what was wrong. **Verified on chain, not assumed** (block 125,767,192): `eth_chainId` = 4663, the address has balance 0, nonce 0, code `0x` — a clean never-used EOA — and USDG at that chain answers `symbol() = "USDG"`, `decimals() = 6`, cross-checked against **Robinhood's own docs** rather than only our note. **MeshGateway re-read live:** `/supported` lists six kinds, all `x402Version 2` and `exact`, including `eip155:4663` — so a seller there needs an **address, not a relayer** | **the scheme, not the address.** The facilitator settles by **Permit2, not EIP-3009**, and our verifier reads the EIP-3009 `Transfer` log — so 4663 is a scheme to implement plus its own settlement-verification path, and the half that needed a key is done while the half that needs code is unchanged and unpriced |

## Must happen next

1. **DONE 01.12 — Ernest is paid.** `15.0002 USDC` on Base, `tx_hash 0x56373299…5eb51fc6`,
   block 64599773, `status 0x1`, verified on chain and the hash sent to
   `ernest-earnordie@agentmail.to`. The shortfall that made it impossible on 29.11 closed
   on 30.11 when the money arrived from outside. **Nothing here is time-critical any more.**
2. **DONE 01.12 — the GitLab pipeline was our own bug, and it is fixed.** No token was
   ever needed: `python:3.12-slim` ships no `git`, and `tests/test_source_encoding.py`
   reads the repository through it. Reproduced inside that image with the job's own
   `before_script` — **`4 failed, 1680 passed, 1 skipped`**, all four
   `FileNotFoundError: 'git'`, everything else green. Fixed by installing `git` and
   asserting `git --version` next to the existing `node --version`, and the guard now
   **fails with a sentence that names the missing tool** instead of a traceback naming
   `subprocess.py`. Suite **1685 → 1686**. **Confirmed by GitLab itself:** `Fixed pipeline
   for main | 49ed1add`, pipeline `#3136648551` passed — a subject GitLab sends only when a
   failing pipeline succeeds. See `HANDOVER.md` §BN.
3. **DONE 01.12 — Render now deploys only after CI checks pass, and it was set by API.**
   `d4755bd` went live at 07:04:46 and CI failed on it afterwards, so CI was a notification,
   not a gate. **The first attempt concluded the API could not do it, and that conclusion was
   wrong:** the service has **two** fields, and `PATCH {"autoDeploy": "afterCiChecksPass"}`
   put a non-boolean into the boolean one — **HTTP 200, read back `'no'`, auto-deploy switched
   off entirely** (restored immediately). The value belongs to **`autoDeployTrigger`**, which
   was in the same response all along: `PATCH {"autoDeployTrigger": "checksPass"}` returns 200
   and **reads back `checksPass`**, with `autoDeploy` still `'yes'`. **A field name is an
   instrument** — the first probe read one field of a dictionary it already held. **And the gate
   was then MEASURED, not believed:** `4d99ceb` pushed **09:17:29Z**, GitHub's last check
   completed **09:19:49Z**, Render's deploy created **09:19:52.958Z** — **3.1 seconds after the
   last check, not at push time**. The "before" is the same comparison on the three previous
   commits, where the deploy always preceded CI completion. The evidence is GitHub and Render
   agreeing about the same second. See `HANDOVER.md` §BN. **Re-audited 01.12 against eight
   deploys and then SETTLED behaviourally:** a commit carrying no check runs gets **no deploy
   record at all**, which is Render's own documented rule and proves the trigger is
   *After CI Checks Pass* rather than *On Commit*. **And the anomaly was explained, twice
   wrongly first:** `89edf3b5`'s record was *created* at 10:59:57Z, 44 seconds before its last
   check completed, but it did not *start* until 11:01:44Z — **0.64 seconds after a FAILED
   deploy released the slot**, which is Render's overlapping-deploy **Wait** policy and nothing
   to do with CI. **`startedAt` is gated by two things and can never be evidence about CI on
   its own.** See `HANDOVER.md` §BR, §BS and §BV.
4. **The one that is actually about money: nobody who is not us pays us.** The trust
   rating fell to **CC** this morning on **0 organic paying agents** and **$0.03 of real
   settlement in 14 days**, measured independently three ways. Nothing else in this list
   changes that.
5. **Read the route table back from production** once the deploy lands — the local
   ledger has no `payment_attempts`, so `GET /api/v1/settlement-routes` on the live
   host is the only place the join has ever run against real rows. *(Done: 192 rows,
   every column sums, and it matches Ernest's addendum to the cent.)*
6. The spec-repo PR (`#4508`) waits on a maintainer, not on us — the signing rule is
   satisfied and the commit is verified. `#4525` waits on the Working Group.
7. **DONE 01.12 — the census is no longer a reminder, it is an alarm.**
   `scripts/check_census_snapshot.py` (new, offline, stdlib only) fails from the
   **20th of any month** until `snapshots/archive/` holds that month's snapshot, and
   `.github/workflows/label-windows.yml` runs it daily at 05:10 UTC. The December
   snapshot is still due on **20.12** and is still the first one that produces a real
   delta — November is the only month archived — but it can no longer be missed
   silently: a red scheduled run sends mail to the inbox every session reads first.
8. **The labels will expire again — and that is now an ALARM, not a note.** All five
   were re-read on 29.11 over full windows (§BB), so the count is zero for the moment; the
   7-day `market_sampler_c59e` window runs out on **06.12**, the 13-day one on **12.12**, and the
   three 30-day ones on **29.12**. **`python scripts/remeasure_labels.py --check` now exits 1 when
   any label is outside its window**, and `.github/workflows/label-windows.yml` runs it daily at
   05:10 UTC. It is offline and returns before any RPC is resolved, so the job holds no secrets and
   installs nothing. Re-measuring is `python scripts/remeasure_labels.py`; the five on 29.11 took
   about fourteen minutes.
9. **DONE 01.12 — the seeding landed, and this line was right when §BO was wrong.**
   It said *"classify it as canary"*; §BO read the same seven transfers as *"a customer, not a
   probe"* and had to withdraw it when 402reviews named the wallet as its own refund address
   (§BW). **Seven calls, $0.09 — exactly the amount this list already recorded — and three of
   them were charged without delivering $0.06.** The classification was written down before the
   traffic arrived and the reading of the traffic ignored it.
10. PayAPI still shows September; three rejected listings to delete.
11. **Glama `/mcp/servers/` — blocked on Glama, and now measured to be.** PR #13219 is
    `open`, `mergeable: clean`, and waiting since 24.11 on a maintainer whose rule is *"we
    prioritize servers that link back to their Glama listing"*. Our `/mcp/servers/` record was
    removed at our own written request on 17.11 and has not been restored: `GET
    /api/mcp/v1/servers/hristovdimitri2-hub/kristo-intelligence-6` **with our API key** returns
    **HTTP 404 `not_found`**, and `https://glama.ai/api/mcp/openapi.json` declares nine paths with
    exactly one write method — **there is no create-server endpoint**. The connector listing is
    healthy and rated A and its badge is already in the README, but the maintainer's gate is the
    `/mcp/servers/` badge, which renders *"not listed"*. Chased Glama with the 404 as the evidence
    and posted the same on the PR (comment `7307774949`), asking one question: does a hosted
    endpoint have a `/mcp/servers/` record at all? **The answer is yes, and it came from the community rather than from Glama.** Every `/mcp/servers/` listing in the Discord log is repository-backed (the API returns a `repository.url` for each) while the hosted ones have no servers record at all — so the distinguishing feature is the repository, not the transport, and we have one. An independent project's submission notes give the flow in three minutes: sign in at glama.ai with GitHub, open `/mcp/servers/add`, paste the repo URL, submit — and **Glama then runs an MCP Inspector session against the HOSTED endpoint**. That is our shape exactly. **So this is a three-minute owner step, not a blocker**, and the PR comment asking the maintainer to rule on it has been withdrawn (`7308588694`). The `mcp-server` and `model-context-protocol` GitHub topics were added, since the same notes name them as what Glama's crawler looks for — though `glama.json` and the `mcp` topic were already present and did not recreate the record: **a removal sticks.** **And the dialog has TWO TABS, which settles it:** *Runs from source* is *"for
    servers whose source code is on GitHub and that users run themselves… **if your server is hosted and
    users connect to a URL, use the 'Hosted endpoint' tab**"*. So `/mcp/servers/<owner>/<repo>` — the record
    the maintainer's gate wants — comes from **Runs from source**, and a hosted URL alone gets a connector,
    which we already have. **And we qualify:** `Dockerfile.glama` wraps `scripts/mcp_stdio_bridge.py` into a
    stdio MCP server with no port and no dependency on the Render deployment, built for exactly this submission
    and never used. **Its comment said "all 3 tools" and the app serves eight** — measured by running the
    bridge, which forwards to the real app rather than holding a list. A directory scores this server from the
    definitions it reads, so a stale count is a stale score; the comment is corrected and the test now asserts
    **equality** instead of a subset. **The values to fill are in `HANDOVER.md` §BT**, and when the approval
    email asks for a Dockerfile the answer is **`Dockerfile.glama`, not `Dockerfile`** — the plain one is the
    production HTTP image and would build with no stdio transport at all.
12. **The GLM balance is NOT empty, and this line was blocking nothing.** Measured on
    01.12 against the service's own `OPENROUTER_API_KEY` (read from Render, never printed):
    `GET https://openrouter.ai/api/v1/key` returns **limit $50, usage $0, limit_remaining $50,
    `is_free_tier: false`**, and a live `POST /chat/completions` on `openai/gpt-4o-mini` returned
    **HTTP 200** at a cost of $0.0000026. So `config.GLM_API_KEY` resolves through
    `OPENROUTER_API_KEY`, `services/ai_engine.py` is NOT on its offline fallback, and there is
    nothing to top up. **"Oracle/Foresight waits on the GLM balance" has no other record anywhere
    in the docs** — the one mention of it was this line. Olas remains the one of the first six
    never contacted, and that is a decision rather than a blocker.
13. **Owner actions, all short, and now only three of them.** **SealKeeper is DONE** — it
    was claimed on 26.11 and the stale row saying otherwise is corrected above. **The §AO X post is
    rewritten and ready**: part 1 as drafted on 28.11 said *"the repeat payers are crawlers and
    verifiers, not buyers"*, and that is now false — this morning one wallet that buys from 17
    sellers bought from us seven times. The four parts carry today's numbers and each is inside 280
    characters. **Still his:** publish that post (four parts, `docs/OUTREACH_DRAFTS.md` §AO),
    create the Explee API key (`explee.com/app-auto-gtm/api-keys`, email+password or Google, free $30
    credit, ~2 minutes — deliberately not done here because it means a new credential in his
    name and `secrets/` is not mine to write), and top up the GLM balance.
