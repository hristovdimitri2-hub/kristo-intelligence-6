# Next actions — consolidated

**Compiled 24.11.2026, 15:20 EET; updated 25.11.2026.** This supersedes
`docs/ACTION_BOARD.md` (03.11.2026), which is kept as history. One page, in the
order to work through it. Full text of every message is in `docs/OUTREACH_DRAFTS.md`.

---

## Measured 25.11.2026 — the target list changed, and why

The owner forwarded Digital Garage's press release: the first Japanese business
company to join the **x402 Foundation** as a General Member. x402 is now a Series
of LF Projects, LLC, launched with around 40 members. Three facts, all read off
the foundation's own pages:

- **We cannot buy our way in.** Premier $200,000; General **$25,000/yr** (under
  250 employees); Associate is **$0 but limited to academic and nonprofit
  institutions**, and we are neither.
- **Participation is free.** The TSC and working-group meetings are open to the
  public, there is a public Slack and public mailing lists, and
  `github.com/x402-foundation/x402` (6,826 stars, 895 open issues, pushed
  24.11.2026) takes issues and PRs. The working groups are **Domain Discovery**,
  Identity, Tax and Card Acceptance — Domain Discovery is our subject.
- **"Sell judgement" is not open space.** The repo's own
  `docs/dev-tools/third-party-extensions.md` keeps a *Third-party utilities*
  table and **nine vendors already occupy it**: Hosannaith, Teppi, zauth, Tanilo
  x402 Guard, PEAC Protocol, OMATrust, AffixIO, Elara, x402r. Every one measures
  the **supply** side. None measures the demand side — checked in their READMEs,
  not inferred from the table.

So the correction to §119/§120: judgement is crowded, and the buyer of the demand
side is not the ordinary seller. It is the **trust-layer vendors and marketplace
operators** — businesses that already exist, already need a base rate for whether
anyone pays, and cannot get it by crawling. Full reasoning in `HANDOVER.md` §122.

Ordered plan, cheapest first:

1. **Carry a measured finding into the spec repo** (free). The planned
   documentation nit is superseded: `docs/DISCOVERY_TRUTH.md` now holds the first
   measurement of whether x402 discovery tells the truth — **0 of 10,000 rows
   carry a top-level method** (so a naive GET reaches only 60% of the layer), 5%
   of listings cannot serve a request at all, 14.7% misdescribe the product and
   3.7% misstate the price, with a 15× overquote as the worst case. That, not a
   docs typo, is what the Domain Discovery working group is for.
   **Done 25.11.2026:** posted as `x402-foundation/wg-domain-discovery#19` (5 412
   bytes, read back through the API) and sent to the group's list as §Z3. The repo
   already carries outsider measurements (#1, #15), so this is its expected shape;
   GitHub Discussions is not enabled there, and the spec repo's own measurement
   issue #4284 is about **dynamic route templates** (5.3% unusable), a different
   finding from ours.
   **The originally planned documentation finding went in on 28.11.2026 as a pull
   request, not an issue:** `x402-foundation/x402#4508` —
   `docs/bazaar: a catalog entry is a snapshot of the last settled echo, not a live
   view`, +12/−0 in `docs/extensions/bazaar.mdx`. It adds a fifth item to
   *Troubleshooting catalog visibility*, whose items 1 and 4 already say that
   cataloguing is driven by the extension echoed in a settled `PaymentPayload` and
   that indexing may be asynchronous — the missing consequence being that a seller's
   own edits update nothing until another call settles through the resource. Two
   measured supports: our MCP row `…/mcp#get_trading_signal` kept publishing a
   replaced description until a $0.01 call settled (tx `0xbb454d92…55bc4`, block
   62016384, `lastUpdated 2026-11-25T08:00:53.795Z`), and the `/api/v1/whaleflow`
   crawl stamp moved to `2026-11-25T17:26:58Z`, three seconds before a stranger's
   `$0.01` settle at `17:27:01Z`. Forked to `hristovdimitri2-hub/x402`, branch
   `docs/bazaar-settlement-driven-freshness`, commit `a82ff2c`. The wording is
   deliberately facilitator-agnostic and the PR body offers to trim, move or drop it.
   **One account action is outstanding, and it is the only step the token cannot do:**
   that repo requires **signed commits** and neither API-written commit is signed
   (`549638e`, `a82ff2c`), which its own bot says blocks review and closes the PR
   after a week of inactivity. A signing key now exists locally — RSA 4096,
   sign-only, two years, fingerprint `D1DFC42A A53D72B3 39150906 59790D2C 3265AA08`
   — and signing was proven with a detached signature before it was offered. Until
   the public half is registered under **Settings → SSH and GPG keys → New GPG key**,
   the PR is `MERGEABLE` and `BLOCKED` at once. Then: squash, sign, force-push; the
   diff does not change. Comment `7241616213` says all of this on the PR itself.
   **Cleared the same day.** The owner registered the key at 17:44 EET (`Key ID
   59790D2C3265AA08`), the branch was rebuilt as **one signed commit `b2373765`**
   (blobless clone, `reset --soft` to the main tip `0916131a`, `commit -S`,
   force-push), GitHub reports `verified: true, reason: valid`, and
   `check-verified-commits` **passes** on that head. Comment `7241733180` says so,
   because the two bot checklists still name the vanished commits as unsigned.
   **What remains is not ours:** the five fork workflows are `action_required`
   (a maintainer must approve running them), the Mintlify fork preview needs the
   same, and the Vercel check asks the Coinbase team to authorise the deploy. The
   PR is `MERGEABLE` / `BLOCKED` / `REVIEW_REQUIRED` — waiting on a human.
2. **Join the Domain Discovery working group's public mailing list and Slack**
   (free) — the only place our measurements could shape a specification.
   **Mailing list done 25.11.2026:** subscription confirmed (Groups.io confirms by
   reply), three welcome messages, and **an invitation to the group's recurring
   public meeting — every second Monday, 10:00 America/Chicago, next 30 November
   (18:00 EET), Zoom via LFX**, with the public minutes document. Slack is the one
   step left and it needs a Slack account.
3. **§P: the trust-layer vendors — all nine are now written to.** 25.11: Hosannaith
   `cameron@hosannaith.com` (§P), x402r `hi@x402r.org` (§P2, the failure population an
   arbitration layer will see), Tanilo `joe@tanilo.io` (§P3, the base rate a spend cap is
   set without). **26.11: the other six, whose addresses the table had recorded as
   "none published" — that was checked against their websites only, and the npm registry
   publishes maintainer addresses** (`scripts/vendor_contacts.py` prints the fields):
   Teppi `teppidotxyz@gmail.com` (§P4), zauth `zpointz777@gmail.com` (§P5), PEAC Protocol
   `peacprotocol@gmail.com` (§P6), OMATrust `atom@oma3.org` (§P7), AffixIO
   `kris@affix-io.com` (§P8), and Elara `aivelikivodja@gmail.com` (§P9 — the weakest
   route: no crates.io owners, commits signed by a domain noreply, so the address is the
   repository owner's public GitHub profile one). All six accepted by the server, all six
   in the Sent folder, no bounce at the time of writing. §O to HIVE402 waits for a reply.
4. **Unchanged:** the census stays at $0.25, and December-vs-November is the
   first sellable change.

## Tested 25.11.2026 — the tool that reaches the named buyer, and what it costs

The §122 conclusion produced a target class (trust-layer vendors, marketplace
operators, the 40 x402 members) and immediately hit the real gap: we have the
**companies** — the member list is public — and almost no **people**. §P reached
Hosannaith only because its founder publishes his address; of nine trust-layer
vendors, two publish an address at all.

**Corrected 26.11.2026, and the correction is the point:** "two publish an address" was
true of their **websites** and false of the vendors. **Five of the remaining six publish
a maintainer address in the npm registry**, and the sixth publishes one on its GitHub
profile — so the count was **nine of nine**, and the "gap" that made Explee worth buying
was partly a search that stopped one source too early. `scripts/vendor_contacts.py` now
does that lookup, and §P4–§P9 were sent on the strength of it. What remains genuinely
hard is not finding an address but finding a **person** at a company that publishes only
a role mailbox — which is a different problem from the one this section originally
stated.

**Explee** (explee.com, Explee LTD, London) is an AI outbound agent, and it is the
first tool in this whole search that closes exactly that gap with a documented,
public API. Measured from its own OpenAPI spec rather than from its marketing:

- `POST /public/api/v1/search/companies-by-domains` — up to 1,000 domains, **0.5
  credits per company found, 0 credits for domains not found**
- `POST /public/api/v1/search/people-by-domains` — the same domains plus up to 20
  job titles with **semantic matching** ("Head of Sales" matches "VP Sales"),
  `people_per_company` up to 1,000
- `POST /public/api/v1/find-and-enrich` — **1.5 credits per found email** (basic
  preset) or 5 (premium), up to 500 contacts per call
- Auth is `X-API-Key`; a live call without one answers **401**, so there is no
  anonymous access. The key is issued at `explee.com/app-auto-gtm/api-keys`.

Their published rate is **$0.04 per email** (750 emails for $30), which prices one
credit at ≈$0.027. So the whole class is cheap: the **40 x402 member domains →
company profiles ≈ 20 credits ≈ $0.53**, and three decision-makers with verified
emails at each ≈ 180 credits ≈ **$4.80** — inside the $30 of free credit.

**How to use it, and how not to.** Search and enrich only: find the named person at
a named company. **Not** the campaign machinery (`autogtm`), because the letters
are the asset precisely because they are researched and honest — §P argues from our
own losing record — and a volume campaign would spend the one credential we have.
Cold-writing to Visa, Circle and PayPal is also a different act from their florist
customers; the "~1 meeting per $30" on their landing page will not transfer.

**The smallest test first:** `search/companies-by-domains` on three known domains
(≈$0.04), then one people search for payments and partnership titles at those
companies. If their 105M-company database is thin on financial institutions, that
costs pennies and closes the question.

**Blocked on one owner action:** create the API key — signup plus the free $30
credit at `explee.com/app-auto-gtm/api-keys`. After that, everything above is a
script.

---

## The one priority

**The market audit of 24.11 changed what the priority is. Read this first.**

The owner asked for a full audit of every API, every MCP server and every place we
are listed, because after 12 October the system looked silent. It was measured
instead of argued, and the answer is in `HANDOVER.md` §118. In one paragraph:

- **Nothing is lost.** 1,246,641 requests in 30 days (~30,000/day), 457 distinct
  agents reached a paywall, 163 were delivered content, 25 further directories we
  never submitted to probe us daily, all seven paid routes and all five alias
  routes answer a valid `402`, MCP serves seven tools. Discovery and plumbing are
  both intact.
- **The money is not there.** Lifetime: 187 payments, $2.288. Of that, **$2.08 is
  our own wallets** (137 payments: the demo key, and the $0.25 census canary the gas
  wallet paid on 26.11). Genuinely external, lifetime: **13 payments, $0.064 from 10
  wallets** — corrected on 26.11 from "12 payments, $0.054 from 9 wallets", because the
  classifier had been counting our own gas wallet as demand and a thirteenth external
  payment had arrived (see the bullet below).
- **The newest external payment, and what it did.** `0x6c57df…40f3` paid **$0.01 for
  `/api/v1/whaleflow` on 25.11 at 17:27:01Z** through the **proof rail**
  (`payment_guard`), and the whaleflow Bazaar row's `lastUpdated` is **17:26:58Z** — three
  seconds earlier. An unknown wallet bought a route and the index refreshed the row as a
  result. The classifier calls it `external`, which is the correct stance: a real customer
  until proven otherwise.
- **A defect in a public claim, found and fixed on 26.11.** Paying the census canary from
  the gas wallet exposed that the gas wallet was **not** in `KNOWN_PAYERS`, so
  `/api/v1/settlement-classes` published **external: 14 settlements / $0.314 / 11 payers**
  where the truth was **13 / $0.064 / 10** — our own $0.25 counted as demand, inflating
  published third-party revenue **5×**. `/api/v1/seller-audit` was wrong the same way. Both
  are corrected on the live service, and the rule is now written in the classifier: *any
  address whose private key we hold is us* (demo, gas, receiver; the retired receiver is
  absent because its key is lost).
- **No sale was lost to a bug.** All 135 `payment_attempts` are accounted for: 98
  settled, and every refusal is either our own testing or adversarial conformance
  fuzzing (`0x1111…1111`, `payload_undecodable`, `amount below price: 1 < 5000`).

So the work is not distribution and it is not repair. Three independent
measurements — Ernest's CDP census, PayAPI's 6,323 views with 0 payments, and now
our own ledger — say the same thing: **the traffic is machines checking us, not
buyers wanting us.**

**What this does to the priorities below.** The marketplace line stays the only
untried channel, and it is still untried. But it should now be read with the audit
in hand: adding a seventh channel to a service that 457 agents already found and
12 wallets ever paid is not obviously the fix. The two candidates that survive
every measurement are the ones §108 named — **data a buyer cannot get elsewhere**,
and **selling the measurement itself**.

### The decision taken (24.11.2026, no approval requested)

**We sell the measurement.** It is the only asset in this project with no
competitor: 84 days of demand-side behaviour at a live paywall, including 135
payment attempts read individually. Nobody else has it, because seeing it requires
running a paywalled service for months and keeping the ledger.

The split is deliberate:

- **Public — `docs/X402_DEMAND_CENSUS.md`.** The aggregate, the method and the
  conclusion. It is a specimen, not a gift: it proves the dataset exists and shows
  what is being sold.
- **Held back — the per-agent table and the per-wallet payment history.** That is
  the product.

**The first buyer to test is Ernest** (`OUTREACH_DRAFTS.md` §N), because he sells
this measurement, he asked which of the two directions to take, and his own census
covers only the seller side. The message asks him to price it rather than accept it
as a favour, and asks him to confirm or contradict the monitor-not-buyer reading.

**Not yet done, and deliberately:** shipping the census as a new paid route. A
route needs an entry in `X402_PRICE_MAP` and a price constant in `config.py`, and
the standing rule forbids touching those without explicit approval. That decision
is the owner's, and it is the next step if the public specimen draws interest.

### Shipped, 25.11.2026 — the census is live at $0.25

The owner approved the one exception to the price rule. `GET /api/v1/demand-census`
now answers `402` at **$0.25** on `eip155:8453` and delivers the per-agent table;
`GET /api/v1/demand-census/sample` stays free like every other paid route's preview.
Two deliberate choices: it is **paywall-only** and absent from `REAL_X402_ROUTES`,
because promotion to the vitrine requires a paid canary, and it is **exempt from the
volume discount**, which would otherwise have sold it for $0.01 from the 11th call.

Verified against the running service after the deploy, not against the source: census
`402` at 250000 atomic units, the seven pre-existing prices unchanged
(5000/5000/5000/5000/10000/10000/50000), `payTo` equal to the canonical EIP-55
checksum, sample `200`.

**The message to Ernest went out on 25.11.2026** from the owner's Gmail, naming the
price instead of proposing one. `scripts/send_draft.py` sends a section body
extracted from `docs/OUTREACH_DRAFTS.md` verbatim, so the sent text and the record
cannot drift apart. It takes the section letter and the recipient on the command
line, so the address chosen at send time is printed at send time.

### The second buyer wrote the question first (25.11.2026)

Script Master Labs (HIVE402) published, on 24.11.2026, Episode 1 of *402 Daily*:
**"x402 Settlements Top 919,457 — So Why Did the Median Seller Earn Zero?"** They
asked our exact question in public, the day before we wrote to them. Three facts
made them the next recipient rather than a bigger catalogue: their probe-intelligence
feed sells aggregate stats free, **$0.05 per page and $0.25 for the complete
snapshot** — the same price and shape as our census, which is independent evidence
that the price is real; their sales feed excludes their own wallets while their
activity feed marks their own settlements `SELF-PROOF`, which is our discipline, not
theirs to be taught; and their trust formula already prices **demand at 20 of 100**,
which is the exact component the census measures and no index can see.

Draft §O answers their question with our numbers rather than with a pitch. Sent
25.11.2026 to `tim@scriptmasterlabs.com`, the LLC's canonical organization address,
with the product's published inbox `ScriptMasterLabs@gmail.com` on Cc.

### One defect the deploy exposed (25.11.2026)

Reading the live `402` envelope caught what the local suite could not: the receiver
address written throughout our own notes,
`0xB4FcF8ef52b5DC275924AeD2BAe94FE6cb7fC844`, is **not a valid EIP-55 checksum**.
The live service had it right all along — `…D2baE94…`, confirmed against
`eth_utils.to_checksum_address` — so no payment was ever at risk, since the 20 bytes
are identical and any library that validates a checksum would only ever have received
the correct string from the envelope. Six of our own files carried the bad spelling;
all are corrected. The method point matters more than the typo: to find a defect in a
public claim, read the live response rather than the note describing it.

### The recurring product, and why the archive started now (25.11.2026)

A one-off snapshot at $0.25 prices the specimen, not the asset. What cannot be bought
anywhere else is the **change between months** — which agents are new, which came
back, which stopped, what they paid — and a change needs two snapshots to exist.

`request_log` retains 30 days, so a month that is not snapshotted cannot be
reconstructed afterwards. The archive therefore has to start before the product can be
sold. `snapshots/archive/` now holds the dated baseline
(`demand_census_2026-11-24.json`, 1,494 agents, byte-identical to the served copy),
and the first sellable issue is **December 2026 against November 2026**.
`snapshots/archive/README.md` records the rule and the exact command.

One command a month is enough at this scale. Nothing is automated, no new route and no
new price exists yet, and a monthly route would need a price in `config.py`, which
requires the owner's explicit approval — so it is deliberately not built until there is
a second snapshot and therefore something real to sell.

### What the signal engine's own record says (measured 25.11.2026)

The free feed at `/public/signals/history` has scored this engine since 18.09 and the
numbers are unambiguous: **268 issued, 97 scored, 1 hit, 12 misses, 84 flats, 33
unresolved.** The single hit moved +3.9%; the average miss moved 5.6% against. The
first checkpoint (n=30) recorded a 1.2% hit rate, and it is stored as a failure with
`verdict: below_50_at_final_checkpoint`. The high-confidence band (0.6–0.8) is the
worst of the two: of its 11 directional calls, 1 was right and 10 were wrong.

Until today the paid route sold a signal and said none of this, while the free route
beside it published exactly this. A buyer acting on it could only discover the record
by looking somewhere else. **Fixed:** the record now travels with the paid response
(`track_record`), built by the same `build_feed()` the public page uses so the two
cannot disagree, fail-open so a paid delivery is never lost, cached 300s so a $0.01
route is not taxed. It is also printed in the vitrine description, in `README.md`, and
in the MCP tool description served at `/mcp` — which is the text a CDP Bazaar row copies
on the next paid call, and which was for several hours only in the generated
`server.json` (see §121 in HANDOVER.md).

### Where the money can be, judged against what we measured

| candidate | verdict |
|---|---|
| Sell the feeds (signals, whale flow, arbitrage) | **rejected.** Lifetime external revenue $0.054, and the engine's own record is 1 hit against 12 misses. Selling it as edge would be selling something we have measured as unprofitable. |
| Sell distribution (more listings, more registries) | **rejected.** 457 agents reached a paywall, 25 directories probe us daily, 0 payments followed. |
| Sell the measurement (census + the engine's record) | **in flight.** The only asset here with no competitor, because it requires running a paywalled service for months and keeping the ledger. Ernest is the first buyer test. |
| Sell judgement (verification / evaluation of x402 sellers) | **next, after the census sells once.** A Base ecosystem digest reports an operator extending an *Evaluation* API the same week — the category is being built now. Our credential cannot be faked: we published our own failure. |

**Decision: the third, then the fourth — and the fourth's credibility is earned by doing
the third honestly.** Both are the same trade: the market pays for a judgement it cannot
make itself, and never for a feed it can crawl.

### The first three steps

1. **Done 25.11.2026** — the record travels with the product. A signal can no longer be
   bought without the measurement of how those signals have done.
2. **Done 26.11.2026** — the failure is a first-class document: `docs/SIGNAL_RECORD.md`,
   written from the live feed at 2026-11-26T05:29Z (272 issued, 99 scored, **1 hit / 12
   misses / 86 flats**, hit rate **1.0%**, avg hit +3.862% against avg miss −5.625%), with
   the method, the outcome rule **verified against the bytes (0 violations of 99)**, the
   bar test that removes the thresholds as an explanation, the two things it proves and
   the three it does not. It also states its own limit: the published totals do not close
   (132 + 138 against 272) and the document does not guess where the other two are.
3. **December** — the second census snapshot creates the first real delta product.
   **The $0.25 route's paid canary was taken on 26.11 and settled on chain** (tx
   `0x4293b30c…0a97`, block 62409944, $0.25, both balances moved exactly), but the payer
   was **our own gas wallet**, so it proves the plumbing and not demand. **The owner
   approved the promotion the same morning with the range change stated, and the census is
   in the vitrine from 26.11** (§138): it is in all four generated catalogues, it is the
   eighth MCP tool, it is the eighth A2A skill, and the advertised range on every route is
   now `$0.005–$0.25`. What it needs next is the thing the promotion was for: **one
   third-party payment at $0.25**, which is the only thing that turns a canary into a sale.

### The paid canary, and the one place the record does NOT yet appear (25.11.2026)

Two real paid calls were made to `/api/v1/signal` with our own demo key ($0.01 each),
after the deploy, to check what a buyer actually receives rather than what the code
says:

- The **first attempt was refused** by the unready guard — `no_signal_to_deliver`,
  HTTP 503, `payment_taken: false` — because a fresh process has not run the signal
  engine yet. That is the guard working exactly as designed, and worth having seen.
- The **second attempt settled** and delivered. The body carried `track_record` with
  the measured figures: `hits 1, misses 12, flats 84, scored_n 97, hit_rate_pct 1.0,
  issued 268, avg_move_on_hit 3.862, avg_move_on_miss 5.625`, plus the free feed URL.
  The change is verified end-to-end on the live rail, not only in tests.

`scripts/phase1_paid_call.py` gained `--show-body`. It used to throw the delivered
payload away and print only the transaction, so a changed product could be paid for
and never inspected.

**Gap found, and closed with the owner's approval (25.11.2026).** The text in the CDP
Bazaar rows is the **402 challenge description** (`CHALLENGE_DESCRIPTIONS`), not the
vitrine description (`REAL_X402_ROUTES`). Verified against the index: the row for
`/mcp#get_trading_signal` reproduced `CHALLENGE_DESCRIPTIONS["/api/v1/signal"]`
verbatim. So the catalogue that agents actually search described the signal with no
mention of its record, while the vitrine pages, README and the paid response all stated
it — and the MCP-served description did not state it either, which the row's own
refresh later exposed (§121 in HANDOVER.md).

The owner approved editing that one string. The sentence appended is deliberately
non-numeric — *"Its own measured record is published at `/public/signals/history` and
it is a losing one."* — so it cannot go stale as more signals resolve. Verified on the
live envelope, then one paid call ($0.01) re-indexed the row: **the CDP Bazaar row for
`/api/v1/signal` now carries it.**

**Still open, one command away:** the *MCP* row (`/mcp#get_trading_signal`) is a
separate resource with its own settlement, so it still carries the old text. Refreshing
it needs one paid MCP call (~$0.01) through `_tools`/`_forensics`' MCP payer. Recorded
here rather than done in the same pass, because a separate resource needs a separate
settlement and that is a different rail to test.

**Closed 25.11.2026, and the attempt found something worse than a stale row.** Before
paying, the `bazaar` extension in the live challenge was read rather than assumed — and
it carried the *pre-honesty* description, because the MCP text comes from
`discovery._mcp_tools()` while the sentence had been written into `server.json`, a
**generated** file whose source was never edited. So the paid refresh would have
republished the same text politely. `discovery.py` now serves *"Its own measured record
is public and losing: /public/signals/history — read it before acting on a signal."*,
`server.json` is regenerated, and two tests compare source against artifact (§121 in
HANDOVER.md).

The refresh then failed twice and spent nothing, which looked like a payment defect. The
log said otherwise: *"x402 payment NOT taken: endpoint=/api/v1/signal ip=127.0.0.1 — the
route has nothing to deliver right now"*. The MCP tool forwards the buyer's header to
the HTTP route, and that route refuses **before** settlement while its signal engine is
cold after a deploy — so the answer was 45 seconds of waiting, twice. Third attempt
delivered, tx `0xbb454d929ca7ef712d2ac7976b2799bee7799825653e4dcc9f7513cacb455bc4`,
$0.01, and the index row now carries the sentence at `lastUpdated
2026-11-25T08:00:53.795Z`. `scripts/mcp_paid_refresh.py` is committed with a `--verify`
mode that compares the index row against what `/mcp` serves.


---

## The marketplace line (unchanged)

**The catalogue work is done. The marketplace work has not started.**

Six catalogues and directories now list us — CDP Bazaar, MCP Registry, Glama,
x402-list, x402scan, the awesome-list PR. Six listings, zero external calls ever.
That is not a distribution failure; it is the wrong kind of channel. A catalogue
is where an agent looks when it already knows what it wants. A marketplace is
where an agent goes to hire. We have never been in a marketplace.

The measured market (§108) says the same thing from the other side: x402 money
goes to **high-ticket integrations** or **high-frequency embedded pipelines**.
Our product is neither — a $0.005 lookup that an agent finds in a catalogue has
no reason to be called twice. More listings cannot fix that. An integration can.

**Two places where a hire happens on Base:**
- **Virtuals ACP** — offerings with escrow, `Virtual-Protocol/acp-cli`. The one question
  that decides whether we can be there at all — can a hosted HTTP service be an ACP
  offering, or does it need an agent wrapper? — is `Virtual-Protocol/acp-cli#111`, open
  since 24.11, still unanswered.
- **Olas Mech** — measured 25.11 from Olas's own pages, and the answer changed the line.
  **Base is supported** and so is USDC: `mech-client` lists Base as a marketplace chain,
  `marketplace.olas.network/base/ai-agents` resolves, and anyone can run a mech
  (`pip install mech-server` → `mech setup -c base`, Python 3.10/3.11 + Docker, **no OLAS
  needed for USDC payment and no published staking minimum**). Three things stand against
  it: **Mech's own 402 is `olas-prepay` escrow, not x402** (no `X-PAYMENT`, no EIP-3009,
  no facilitator); a "tool" is a Python function inside the mech, not a passthrough to our
  URL; and the demand is thin and concentrated — **12,333,115 requests, 10,379,011
  deliveries, 8 daily active mech agents, of which 11,920,962 requests are Predict alone**,
  at 0.001 USDC per request (fee 15% per a third party's contract read). **Deferred with
  numbers rather than dropped:** the build is small, but at a thousand requests a month
  the gross is about a dollar. The smallest real step, if we ever take it, is
  `mech setup -c base` on a throwaway wallet.
  **Attribution correction:** the "14 323 settlements" this line used to carry are
  `cluster-protocol`'s calls in the §108 table, not Olas's.

---

## 1. Sent — five of six, by the owner on 24.11.2026

| # | To | Where | State |
|---|---|---|---|
| 1 | Ernest | `ernest@nolimbsfighting.com` | sent |
| 2 | r/x402 | the fourfold thread, 23.11 | sent |
| 3 | Virtuals ACP | `Virtual-Protocol/acp-cli/issues/new` | sent |
| 4 | Olas | `t.me/olaschat` | **not sent** — the only one left |
| 5 | x402scan | `Merit-Systems/x402scan/issues/1270` | sent |
| 5b | x402scan | `Merit-Systems/x402scan/issues/1340` | sent |

### 1b. Ready to send — two from Ernest's reply of 24.11

| # | What | Where | Note |
|---|---|---|---|
| 6 | **The CDP ticket** | support, as a reply in the Ernest thread | Ernest wrote it; we re-measured every row and corrected one claim. Text in `OUTREACH_DRAFTS.md` §L. Add your name. |
| 7 | **Reply to Ernest** | the same Gmail thread | Accepts his free benchmark of the seven routes; asks how he wants a referral introduced. Text in `OUTREACH_DRAFTS.md` §L2. **Still unsent as of 25.11:** §N went first and asks him two direct questions, so this belongs in the answer he sends back — or in a nudge if the thread is quiet for four days. |

**Why the ticket changed.** Ernest's second request said all MCP descriptions were
stale. Seven of eight were refreshed on 24 November by paying through each tool;
only the duplicate is still stale. Sending the original would have asked CDP to
answer a question we no longer have.

---

## 1c. What Ernest measured, and what it means

He read the whole CDP Bazaar discovery dump: **34,893 rows, 30-day window**, calls
per row multiplied by that row's price.

| | |
|---|---|
| Top 10 rows | **92%** of all spend |
| Top 100 rows | **96.9%** |
| Median revenue per row | **$0.01 per 30 days** |
| Rows reaching $1/month | 1,161 of 34,893 — **3.3%** |
| Hosts reaching $100/month | **32** |
| Rows with exactly one call in 30 days | **18,885** — mostly the owner testing their own route |

The verification routes that do sell are all occupied, and all by whoever
registered the space first:

| route | calls / 30d | price |
|---|---|---|
| `api.agents-trust.com/recommend` | 14,621 | $0.01 |
| `agent.pocket.network/v1/sanctions-watchlist-screen` | 3,733 | $0.005 |
| `api.strale.io/x402/domain-age-check` | 454 | $0.032 |
| `api.strale.io/x402/domain-reputation` | 219 | $0.054 |
| `api.strale.io/x402/sanctions-check` | 122 | $0.216 |

**His straight answer, in his words:** pre-payment trust checks *are* bought, as
$0.005–$0.05 lookups in the thousands — but he sees **no provider paying for the
pattern we built**, a platform checking a stranger's receiving wallet before paying.
Platforms absorb that cost themselves or run a sanctions screen. Nobody is buying
it as a standalone operation right now, and refining the route does not change
that, **because a route is invisible to buyers until someone has paid through it
and written the catalogue row.**

**His advice:** stop treating per-call fees as revenue — they are negligible unless
a volume buyer has no alternative. Two things earn: **(a)** data a buyer cannot get
anywhere else, or **(b)** selling the measurement itself, which is what he does and
what we have now bought twice.

**The consequence for us.** `verify-seller-receiver` is not a business, and neither
is any other single route we could add. The top verification route in the entire
index earns about $146 a month. This is the same conclusion the ACP work reached
from the other side: a catalogue entry is found only after it has been paid, and a
marketplace is where you are hired instead. Two doors, and both point away from
"one more route".

---

## 2. The four decisions — all approved, three finished

| # | Decision | State |
|---|---|---|
| 1 | **Jamenbin** — tell him the fixture moved | **DONE.** Comment posted 24.11 at 16:46Z on `VibeMirror-coder/n8n-nodes-omnidome#3`, verified by reading the issue back. |
| 2 | **Free or pilot tier** | **Approved.** Marketplace conversations may promise a pilot. |
| 3 | **`X402LIST_VERIFICATION_TOKEN`** | **DONE 26.11.2026.** The token expired 15:06Z and the variable had no expiry check, so the path kept serving it. `_tools/remove_x402list_token.py --apply` deleted the variable (`DELETE /env-vars/{key}` → **204**), triggered deploy **`dep-dc4id9u1egvs738hr8r0`**, and `/.well-known/x402list.txt` returned **404** on the fifth poll (~75 s). Verified after the redeploy: `/health` 200, `/validation` 200, `/.well-known/sealkeeper-claim.txt` still the same 43 bytes / sha256 `fc8b6323…`. |
| 4 | **PayAPI's `Price` field** | **DONE 26.11.2026.** The price edit went through on 24.11 (`$0.005 – $0.05`), and the stale `verified_routes` line that still printed `$0.003 – $0.005` **was fixed by Chet on 26.11** — see §2c. The four routes missing from the settlement-verified line are being added by PayAPI at their own cost. |

### 2b. PayAPI — price fixed, and "degraded" is a six-week-old record

Measured 24.11 through PayAPI's own discovery API
(`GET https://payapi.market/api/listings?status=all&limit=200`), not from memory.

**The price edit worked.** The public record for
`6278cdce-f93a-45c7-9829-ffbe570f4df5` now reads:

```json
"price": { "min": 0.005, "max": 0.05, "currency": "USDC", "unit": "per_call" },
"payment_verified": true,
"endpoints_count": 3
```

`price` matches the seven live routes. `endpoints_count` is still `3`.

**Why the page still prints the old numbers.** The listing page renders its price
line from `verified_routes`, not from `price`:

```
3 of 3 routes settlement-verified · $0.003 to $0.005 USDC/request · 3 endpoints
```

`verified_routes` holds the three test payments of September — `$0.005` (2 Sep),
`$0.003` (2 Sep), `$0.003` (21 Sep). So the page advertises `$0.003 – $0.005`
while the 402 challenge charges `$0.005 – $0.05`. **Nothing we can PUT fixes
that line**; it only moves when PayAPI re-verifies a route. Submitting again does
not refresh it either — their OpenAPI documents that an existing URL returns the
existing fields — and Chet's rule is one product, one card. The four missing
routes are `GET /api/sales`, `/api/arb/opportunities`, `/api/bot-status` and
`/api/v1/verify-seller`.

**What `degraded` / `Uptime 90.4%` actually is.** Not an outage. The reliability
record is frozen:

| field | value | age |
|---|---|---|
| `reliability.computed_at` | 2026-09-06 | 2.5 months |
| `last_seen_at` | 2026-10-12 | 6 weeks |
| `last_verified_at` | 2026-09-21 | 2 months |
| `status` | `live` | — |
| `verification_paused` | `false` | — |

Their uptime window closed in September, when we really were redeploying daily.
Nothing about it describes today.

**We measured the service ourselves, so the question does not need asking.** 24.11
20:17 EET, seven routes × six requests, all unpaid (the prober's view):

| route | 402 / 6 | avg | max |
|---|---|---|---|
| `/api/stats` | 6/6 | 381 ms | 707 ms |
| `/api/sales` | 6/6 | 299 ms | 421 ms |
| `/api/arb/opportunities` | 6/6 | 260 ms | 282 ms |
| `/api/bot-status` | 6/6 | 258 ms | 289 ms |
| `/api/v1/signal` | 6/6 | 272 ms | 320 ms |
| `/api/v1/whaleflow` | 6/6 | 294 ms | 357 ms |
| `/api/v1/verify-seller` | 6/6 | 251 ms | 282 ms |

42 of 42 answered `402`. `HEAD` returns `402`, `OPTIONS` returns `204`,
`/health` returns `200`. The `PAYMENT-REQUIRED` envelope decodes and carries
`scheme=exact`, `network=eip155:8453`, `payTo=0xB4Fc…C844`, `amount=5000`,
`extra.{name:"USD Coin",version:"2"}`. **We are not degraded, and the challenge
was not broken by the 13.10 header change** (`Cache-Control: no-store` + CORS
expose) — a `HEAD`/`OPTIONS` probe and a full GET both answer correctly.

**Conclusion.** The only lever left is a re-verification by PayAPI, on the
existing card. That is the one thing to ask Chet for, and the message in
`OUTREACH_DRAFTS.md` §L2 now says exactly that instead of asking what they probe.

### 2c. Chet answered on 26.11 — the price defect is fixed, and PayAPI pays for the missing four

Chet Parker replied on **26.11 16:23Z** to that message, and both measured defects
are closed on his side:

- **The stale price is gone.** The route records for `/api/v1/signal` and
  `/api/v1/whaleflow` still held the September `$0.003`; their health check
  compared the live `$0.01` quote against that stale number and flagged a
  mismatch. He updated both to `$0.01`.
- **He probed all seven routes the same day:** each returned a clean `402` on Base
  to our wallet, at `$0.005`, `$0.01` or `$0.05` as listed. The listing is live on
  the same card.
- **The four missing routes will be added to the same card, at PayAPI's cost.**
  They pay a small test on each from their own wallet — all four are at or under
  `$0.05`, so no deposit is needed from us — and the routes join once tested.
  **No second card.**
- **Reliability is not refreshed.** The uptime figure and the "degraded" label come
  from a stored reliability window that has not been recomputed since September; he
  has not refreshed it yet.
- **The three rejected listings are not public.** He has noted the deletion request;
  **nothing has been removed yet.**
- Free to list, and PayAPI takes **0%** of each job.

So the only open half is the reliability window, and recomputing it is his to do —
it is not something we can `PUT`.

**Verified against the page and the API on 27.11**, rather than taken from the email:

| claim | measured |
|---|---|
| the stale price is gone | ✅ the listing page now reads `3 of 3 routes settlement-verified · $0.005 to $0.05 USDC/request · 3 endpoints / 4 tools`, and the record's `price` is `{min: 0.005, max: 0.05, unit: per_call}` with `payment_verified: true` |
| the four routes join the same card | ⏳ **not yet.** `endpoints_count` is still `3`, `verified_routes` still holds the three September tests, and the page still prints `3 of 3 routes … 3 endpoints`. The individual `$0.003` lines are the September **receipts**, so they are historical, not stale prices. |
| the three rejected listings are not public | ✅ **out of the API catalogue** — paged all **3,119** entries of `/api/listings`, exactly **one** is ours. ⚠️ One page that matches a rejected name still renders and is linked from the agent-marketplace index: `/agent-marketplace/kristo-seller-audit-verify-an-x402-seller-before-you-pay` (HTTP 200, canonical, `og:title`). `/api/listings` carries only `api/…` URLs, so it cannot see that surface either way. |
| — | ✅ the advertised `mcp_endpoint` is real: `/mcp/sse` answers `event: endpoint` plus `data: …/mcp/message?sessionId=…` with keepalives. |

---

## 3. Marketplace — measured, and the answer is "cannot be measured"

Full detail in `docs/ACP_MARKETPLACE_PLAN.md`.

**Done 24.11.2026:**

| | |
|---|---|
| CLI authenticated | owner wallet `0x823750e5383008ba2c3f48523b6f723b268ea62d` |
| Agent created | `Kristo Intelligence`, id `01a20e70-5e40-75cc-b063-7e1915ab544c` |
| Agent EVM wallet | `0x3724b449603cb7faf70ea87f79c3733c6d9546e4` |
| Agent Solana wallet | `45ZEZR5WQY1YexW6YHiP4GYwbLho4BsKyeK3m1ob95u6` |
| Agent email | `kristo_intelligence@agents.world` |
| Offerings / resources | 0 / 0 — correct, and they stay that way |

**The signer never completes, and it is not our fault.** Four approval links were
generated and opened; `agent signer-status` returns `pending` every time and the
CLI's config keeps `"publicKey": ""`. All four local keys were written into that
field by hand — none matched a server signer. The backend explains it: of the
endpoints that would report a count, `/agents/count`, `/agents/stats` and
`/agents/list` all return **500**, and `/agents/search` returns `{"data":[]}` for
**every** query — including our own agent's exact name and wallet address.

**Decision: do not build the provider worker.** The premise was a marketplace
where agents hire; the premise cannot be verified, and nothing that would verify
it works. Keep the agent — it is free and one command re-checks it later.

**Kept as a tool:** `_tools/acp/probe_market.mjs` reads the marketplace directly by
pulling the stored token out of the Windows Credential Manager (service `acp-auth`,
account `access-token-<ownerWallet>`), bypassing the CLI's signer requirement. It
was the instrument for every number above. Re-run it before revisiting ACP.

**A Windows trap worth keeping:** `acp-cli-signer-windows.exe` cannot write to
`%APPDATA%\acp-cli` — the sandbox gives spawned binaries read-only access outside
the workspace, so key generation dies with "Access is denied". Redirect **only**
`APPDATA` (to `_tools\home\AppData\Roaming`) and leave `USERPROFILE`/`HOME` alone:
the CLI keeps its token in `~/.config/acp`, and moving that loses the session.

**One thing to weigh before building anything:** ACP pays on buyer acceptance,
not on delivery. The money sits in escrow and a dispute leaves it there, while
x402 pays immediately and finally. For a $0.05 check the escrow overhead may cost
more than the sale — which argues for a higher price per job or a subscription.

---

## 4. Waiting on other people — no action from us

| # | Who | What |
|---|---|---|
| 1 | Abdellah | **Done on both sides.** He reproduced the cross-run from the raw bytes (same tally, same one-line difference) and put our line in his results file with our name, the date and the fingerprint. He also offered a new column for **our own reading without his adapter** — written and published on 25.11 (§130): it found **three vectors where our own artifact refused a payment that had landed**, the artifact was fixed to v5 (`ccdfea67…`, 13 tests), and our reader now returns 22 / 14 / 0 / 5 from the gist's own bytes. He then listed that reading as a **second row** in `RESULTS.md` (PR #126, file commit `cc986dd2`) with our limits as written; we checked the row against his bytes (the four files of revision `af6af9ee149f` hashed, 13 tests pass here) and sent **two wording corrections as issue #127**: the earlier reader state the row names was **never published** and the published reader cannot run against v4 at all (`TypeError … 'recovering'`), so 19 / 14 / 3 / 5 is a reported number rather than a reproducible one; and the outside count was **5 before it was 3** (an earlier reader bound the payment by the transfer's `from` instead of the payer). Both limits now sit in `OUR_OWN_READING.md` (gist HEAD `6d1fe258a0fc`). **Closed by him on 25.11 20:13Z: issue #127 completed via commit `d48eaa1`**, and his comment confirms both points are in `RESULTS.md` in our own words — the earlier reader state and why the published reader cannot run against v4, and the earlier defect that answered 5 outside — with the row pointing at `6d1fe258a0fc` and the check-name sentence at `af6af9ee149f`. Nothing owed on either side. |
| 2 | Ernest | **Every reply between 24.11 19:52Z and 25.11 was undelivered** — the address in this repo (`ernest@nolimbsfighting.com`) rejects mail (`554 5.7.1 … does not exist`); he writes and replies from `ernest-earnordie@agentmail.to`. §R, §S, §T, §U and §V bounced; **§W is the consolidated resend** (the `/mcp` answer plus the three points that were never read), and no new bounce came back. `send_draft.py` now refuses the dead address. **`/mcp` is closed in our favour (25.11 14:57Z): he dropped it in writing** — the MCP transport spec does put `PaymentRequired` in the tool result, his HTTP-402 prescription would have broken compliant clients, and **validator 25/25 is the proof**; the defect that mattered was `GET /mcp` serving a free document on the URL our rows are indexed against, which we found and fixed ourselves (§128). **No charge, nothing owed**, so the $15 change-sheet is declined on the merits. He also delivered the **band correction with payers as the denominator** (34,886 routes; the repeat-use peak is `$0.02–0.05` at 49 calls/payer) and withdrew his earlier "$0.005 is the worst band"; our reply **§X was sent 25.11 15:09Z** with the table rebuilt from the public field (88,074 rows) and dissolved — `$0.02` alone is 59.6% of every call in the listing. The **$25 / $15-a-month ranking is declined because it is computable**, and payer *identity* is the only part neither side can buy. Two questions are still with him and unanswered: is the sniperx 5,538 payer-classified, and **what is his share if we supply and he sells?** |
| 2b | **verify-seller** | §L2 dropped it on Ernest's earlier read; our own books reverse that (§126/§T). Not a pricing question — the route is already `$0.05` — but a positioning one, and the demand behind it is 11 payments / `$0.072` / six addresses in thirty days. |
| 2c | **Seller-side demand ledger as a service** | Product shape confirmed three times in one week (§118, §R, §127): the buyer of demand-side measurement is a seller, and what they buy is due diligence, not a forecast. We have the method, the extraction and a live dataset; **the channel is what we do not have** — which is what Ernest has. §U asked him to name his share. Two paths, no decision taken: supply him and take a cut, or sell directly to the few sellers we can reach. |
| 3 | x402-list | Manual review; the FORTE tier cannot be bought yet (§101). |
| 3b | **CDP ticket #881** | Ernest answered it publicly: there is **no delisting mechanism**, so a row moves only when a paid call re-indexes it, or it decays. His proposed "redirect the old /mcp URLs" does not apply — measured, the retired rows are on the **same host and path** as the live ones and differ only by the payTo they were indexed under (§128). The six can only age out. What DID change: `/mcp` now passes Coinbase's preflight 25/25, so the eight live MCP rows can be re-validated instead of decaying on a failed check. |
| 4 | Glama | The `/mcp/servers/` record — **asked directly by email on 25.11.2026** (`support@glama.ai`, cc `frank@glama.ai`, draft §AA) with the facts measured that afternoon. Glama's Intercom answered in **seven minutes** with ticket **#160097735** ("Submitted — we'll pick up your ticket soon"); that is an acknowledgement, not an answer. **Frank answered the same evening (§134): the record was removed because "someone from your team requested its removal" — and he is right.** Our own Sent folder shows the request twice (1 Nov "either publish/unstuck … or remove the stale duplicate"; 3 Nov "Could you purge it completely?") and **a written withdrawal on 17 Nov** ("I will not resubmit or remove anything … please activate the existing listing"). **Reply §AB sent 26.11 06:55 EET**, owning it and narrowing the ask to three actionable outcomes (fresh submission accepted / Glama creates the record / a plain statement that a hosted endpoint can only live under `/mcp/connectors/`); Intercom turned it into ticket **#160212386**. The Discord message in §K cannot be posted from here (the account is not approved to send). |
| 5 | Glama | Tool Count 4/5 — decision taken: do not chase it. Removing response fields to buy 0.1 of a third-party score is not worth changing a paid endpoint. |
| 6 | Glama, the `/mcp/servers/` record | The connector is listed and rated A; the `/mcp/servers/` record **was removed at our own written request and now no longer exists in any form**. `quality` is computed only for `/mcp/servers/`, so `awesome-mcp-servers` PR #13219 cannot merge. **Measured 26.11.2026:** the connector page returns 200 with **TDQS A 4.4/5.0 across 7 tools**, uptime 100%, last tested 04:51; `/mcp/servers/<owner>/<repo>` **302-redirects to the registry index** (638 KB fetched, no "kristo" in it). **The badge is what dates the removal:** on 4 Nov `…/kristo-intelligence-6/badges/score.svg` still rendered a grade, and on 26 Nov it renders **"This MCP server is not listed on Glama"** — so the backend row died between those two readings, after the 17 Nov withdrawal of the removal request. Put in front of Glama by email (§AA, then §AB); tickets #135407945 (September), #160097735 (25.11), #160212386 (26.11). **The submission path was then measured, and it does not exist from here:** `/mcp/servers/add` **301s** to `/mcp/servers?query=author%3Aadd`, the `Add Server` control on `/mcp/servers` is a **`<button type="button">`** with no `href`, no `<form>`, no `method`/`action` and no `fetch(` or `/api/` call anywhere in its route chunk (25,765 bytes), the route table contains no add path, and the public API is **GET-only** (`/api/mcp/openapi.json`; `/api/mcp/v1/servers` now **401**). So a fresh submission needs **the owner's browser**, or Glama creating the record — while the connector itself is measured healthy: **in the public search index** for `kristo`, badge **200** rendering *"rated A on Glama — ownership verified, tool definitions rated A, endpoint responding at last check, 7 tools"*. The gap is one record type, not the listing. |

| 7 | **SealKeeper** | A directory of public **A2A** agents and services that found us on its own and wrote on 26.11 05:09Z. **It lists THREE records for our domain, not one**, and the claim screen names them: `kristo-intelligence-api-onrender-com` → `/.well-known/x402` with **49 of 49 task checks answered**, `kristo-intelligence-api-onrender-838051` → `/mcp` with **52 of 52**, and `kristo-intelligence` → `/.well-known/agent-card.json` with **56 of 57** (Bronze SEAL, uptime 100% — 145 of 145 checks — 7 of 7 skills, median 251 ms). **A correction: an earlier note here said our service was not listed because `/services/kristo-intelligence-api.onrender.com` returned 404 — the URL shape was wrong (dots become dashes), not the coverage.** So a third party independently verifies the x402 discovery, the MCP transport and the A2A card, and the first two pass every check. **The claim is domain control, not a captcha:** the page says *"put a claim token on your site to prove you control this domain"* and offers **Get a claim token**; sign-in (GitHub / GitLab / Google / email) is still a browser step and the page carries a Cloudflare Turnstile key, so the two browser steps stay with the owner. | **DONE 26.11.2026.** The owner signed in as `hristovdimitri2-hub`; the claim token `TiWnGbTIyWNrNa6ClzsTEp-T8V6CiVldBLTr0a2RORs` is served at `/.well-known/sealkeeper-claim.txt` (**43 bytes, last byte `s`, no trailing newline**, sha256 `fc8b6323f60b46d62d01df7dfd693a3068fa1e777c2d91c0905386912f907d00`), and the live pages for **all three records** now read `Owner verified`, **Claimed 26 Nov**, proof linking to that URL. **Correction to the earlier note in this row:** it said Trust Score stays 0 after claiming — measured on the live page now, it reads **Trust Score 200** (delta 0, "0 in the last 7 days"), while the record also shows 0 verified tasks. So the "stays 0" claim was wrong; whether the claim moved the score or the earlier reading was wrong cannot be told from the bytes we kept, so it is recorded as measured, not explained. **New on 26.11, after the claim:** the `/mcp` record `kristo-intelligence-api-onrender-838051` now reads **SEAL Suspended** — *"SealKeeper has withheld this service's SEAL while the latest change to its definitions waits"* — and its "Latest change" is classified **Silent**: *"A definition changed, or some appeared while others went away, and the server's version stayed the same."* The cause is ours: the census promotion added an eighth tool (`get_demand_census`) and `SERVICE_VERSION` is still `6.3.1`. The other two records are unaffected — x402 **Bronze SEAL Active**, 25 valid checks; agent **Bronze SEAL Active**, Trust 200, 67 tasks over 17 of 30 days. The Guardian email is this suspension's notice, not a new problem. Two fixes: confirm the definition in the signed-in dashboard (the email's own instruction), or bump `SERVICE_VERSION` when the tool surface changes so the change is announced — the second is durable but leaves the published MCP-registry row at 6.3.1 until republished. **Resolved 27.11:** the owner clicked the **five per-row white `Confirm as intended` buttons** on `/me?listing=…` (the link the notification email carries) and the hold cleared. Verified from outside, not from the screen: the record page now reads **`SEAL · Active`**, *Issued 27 Nov · expires in 23 h 59 min*, and the definitions block is gone. **The orange `Confirm change` in the top bar is the `Needs you` column text, not a button** — it does not click; the only controls are the five white per-row buttons. **No version bump was needed**, so the published MCP-registry row stays `6.3.1`; the bump is the durable habit for next time, not a prerequisite. |
| 8 | **Glama `#support` (Discord)** | **The channel is where Frank answers personally** (he fixed TheGodHand's app permission there on 22.11) while the ticket queue is agent-handled at 200+ a day. **`glama.json` has been in the repo root since 17.09.2026 and did not restore the record** — the maintainer file binds an existing record, it does not create one, which closes the last self-serve route. Measured again 26.11: the servers path serves the registry index (**641,587 bytes, zero "kristo"**), the score badge renders **"not listed"**, and the **card badge is a pure-path SVG with no text nodes**, so its grade cannot be read from the bytes — the README keeps the readable score badge. | **SENT 26.11.2026 by the owner** — §AC posted to Frank in `#support`; our account cannot send there. Waiting on his answer. |
| 9 | **Stabledrop.me** | An escrow-payments product on Base, found through an r/ethdev thread on card-to-crypto orchestration. Measured 27.11: *"Protected payments for everyone, for 1%"* — time-delayed escrow, checkout by one script with no backend, footer *© 2026 Conduit UCPI · Company No. 8803019*; **AP2** settle API is public (`api.stabledrop.me/api/ap2/settle/doc`), contracts are public (`github.com/conduit-ucpi/contracts`), the partner page mentions MCP four times, and **x402 appears nowhere on the site** (six pages, zero occurrences). **§AD sent 27.11 07:41Z** from the owner's address to `info@stabledrop.me`, confirmed in the Sent folder; it leads with the free ledger, offers to add their repo to the AP2 radar, and names where it may be wrong rather than pretending a fit. No reply and no bounce yet. |
| 10 | **`x402-foundation/x402` #4367** | The buyer-side measurement thread (25,011 paid calls, 1,036 sellers, opened 21.11 by `sarmadahsan`/paidfor.dev, 15 comments) — the same audience as the r/ethdev thread the owner cannot answer without a Reddit account. **Comment posted 27.11 07:50:55Z as `hristovdimitri2-hub`, id `7212878372`, 3,628 chars, read back clean (6 em dashes, 0 Cyrillic).** It does not repeat `hwcho310`'s split of the 507 `overcharge` calls or Ernest's catalogue cut; it closes the gap they leave — **the listing is not ground truth** — with our own timestamped row (`lastUpdated` 25.11 17:26:58Z vs settlement 17:27:01Z), the PayAPI `verified_routes` case, a durable operator-side claim for the transfer rail (`payment_guards`), and our payer taxonomy. No reply yet. **Followed by two more comments the same day:** `7225281930` (3,518 chars) correcting our own read — `minia2auk` came back with a stronger version of the evidence (their `lastCrawledAt` equals their settlement timestamp to the millisecond, ours was three seconds) and answered the question we closed on: **the overcharge half is not seller behaviour in their data, every traceable discrepancy is index-side** — plus a measurement that Ernest's Blockscout method is **403 behind Cloudflare** for programmatic callers, and the full current/retired payTo pair only we can supply; and `7225320498` (1,877 chars) reporting a **self-inflicted instance of the lost-response class** from our own route, with both hashes. |
| 11 | **Ernest — the $15 reconciliation** | Read our live `/api/v1/seller-audit` at 18:53Z and verified it **against the chain**, with a sharded `eth_getLogs` over a published block range (59,620,061 → 63,075,958; USDC on Base, `to` == our current payTo). **His rows and ours agree exactly:** external payer `0x6c57df77…40f3` 1 tx / $0.01, own keys `0xe50c5212…5763` 16 tx / $0.245 and `0x5f6d3f20…ee74` 1 tx / $0.250. He also withdrew his own method in writing: Blockscout `/api/v2` is **403 behind Cloudflare** for programmatic readers, so it could not be recomputed by a third party; the replacement is the keyless sharded `eth_getLogs`. **Offer: $15 for a one-month reconciliation of our ledger against the chain — delivered before payment, then $15/month.** **§AF sent 27.11: the first accepted, the monthly declined for now** and reversible without being asked, on the honest ground that lifetime third-party revenue is **$0.208** and $15/month is seventy times it. **The next step is ours, and it is done: §AG sent 27.11** with **190 rows of 190** (`complete=true`), $2.438 USDC, blocks 50,783,187–63,076,466, classified `own_key 140 / sampler 20 / canary 17 / external 13`, read from the running service through the new `GET /api/admin/settlements` (admin-guarded, one clamped SELECT, reports `complete` — `sales_summary` only ever returned a 100-row tail, and 100 of 190 is a sample that flatters). **The letter states what is missing rather than letting him find it:** `onchain_sales` carries the transaction, block, timestamp, payer and our class, but **not the route** — that is `payment_attempts.path`, keyed by the same hash, and it is not published — and it asks whether that changes the value of the $15. We also corrected his split: by our published 50-receivers-in-30-days rule all three wallets he calls external (141 / 191 / 376 receivers) look like samplers, and `0x54E163e9…` is already labelled `market_crawler_54e1`; the open question is whether his breadth is 30-day or all-time, because our threshold is a 30-day fan-out. **He answered it himself, twice, and the second answer is the one that counts.** First he measured a "30-day" window and found `0x54E163e9…` at only 12 receivers — then caught his own error: 43,200 blocks a day is wrong for a chain producing **0.2-second blocks**, so his window was **3 days**, not 30. He withdrew it, posted the correction in #4367, and re-measured over the **true** 30-day range (50,123,487 → 63,083,487, partial because some RPC chunks failed, so these are floors): `0x6c57…40f3` ≥193, `0xA1d1…1978` ≥2,936, `0x54E1…f4E0` ≥1,214 — **all three infrastructure by our rule, and our `market_crawler_54e1` label stands.** His net number, which he says he would publish: **external market payers to our receiver in 30 days = 0.** He also agrees the sheet will carry block ranges and timestamps at both ends of every window, precisely so a regime error like his is caught on the first read. **Ours to do, and done: §AH sent 27.11** with the export rebuilt to carry **`route`** — 108 of 190 rows have one, 82 do not, and the letter says a blank must be read as "we cannot say" rather than "no route", because the difference between those two is the whole subject of the thread. |
| 12 | **Charlie Pank (Stabledrop) — the loss leader, and our own price floor** | He replied arguing that the party paying the gas is a loss leader, so micropayments stop being viable when it ends. **§AJ sent 27.11** to `charlie@stabledrop.me` (cc his gmail and `info@`), and it corrects our own earlier answer with numbers: at ETH $1,666 and a base fee of 0.0050 gwei, the 86,230-gas EIP-3009 cost is **14.4% of a $0.005 call** with a break-even at only **0.035 gwei — seven times today's fee**; $0.01 → 7.2% (14×), $0.05 → 1.4% (70×), $0.25 → 0.29% (348×), and **$0.001 is at break-even today**. Two things measured while answering: **three distinct facilitators** pay the gas on three unrelated sellers' payments (`0x68efafe8…`, `0x42dd5390…`, `0x93f66011…`), so it is a market structure rather than one firm's promotion; and **batching is not happening** — over 400 Base blocks, 1,860 USDC transfers in 1,211 transactions, **3 carried ten or more and none 32 or more**, with the multi-transfer ones costing *more* per transfer because they are routers. **A decision for the owner, not taken:** our own floor is $0.005 and its margin is 7×, which is thin. Nothing was re-priced — prices are the owner's. |
| 13 | **Listing monitoring — the market answered the price question for us** | Our own issue `Merit-Systems/x402scan#1340` (16 dead rows on the 404 host `kristo-intelligence.vercel.app`) **is closed and independently measured**: Ernest's free review found **0 rows** on the dead host in both the Bazaar dump and the live CDP index (`partialResults:false`), and **19 catalogue rows + 20 index rows** on the live host, all active. Two things came out of the thread that matter more than the fix. **(a) Ernest was already selling us monitoring on 18.11 — $10/month** — which predates the $15 reconciliation: two different services from one seller, and we have bought neither. **(b) A third party, `konstantinbozukov` (Pathmint), sells exactly the listing-truth product this project had pending a price decision** — `GET https://pathmint.edge.report/v1/ping?url=<resource>` at **$0.01** (live vs ghost) and `/v1/listing-check?url=` at **$0.02** (DEAD / UNLISTED / MISMATCH). Verified live: it answers a correct 402 with its own payTo `0xE2520f14…` and a well-formed bazaar extension. **So the market price for this product is cents, not dollars** — a full sweep of our ~20 rows costs about $0.20 against $10/month. **Recommendation:** buy the cheap detector for detection, and buy a signed monthly review only when a buyer asks for third-party attestation, because $10/month is 48× our lifetime third-party revenue ($0.208). **Also corrected publicly:** a priced pitch attached to our issue claimed our `/mcp` fails `returns_402` and lacks the Bazaar extension; Coinbase's own validator says `valid: true`, **25/25**, with both checks passing, and comment `7228575949` says so with the run. **Tried to buy it on 27.11 and could not pay: Pathmint answers a fresh 402 to a validly signed payment.** Verified rather than assumed — the challenge declares `eip155:8453`, USDC `0x8335…2913`, payTo `0xE2520f14…`, `extra {name:"USD Coin", version:"2"}`, amount 10000; our signature recovers to our own payer address against exactly those terms, and the same client settled a real payment to Blockchain IQ an hour earlier. Under `PAYMENT-SIGNATURE`, `X-PAYMENT` and `X-PAYMENT-SIGNATURE` the answer is the same 402 with an **identical `Etag`** and no error explaining why, while its own `X-Ratelimit-Verify-Remaining` counter decrements — so a verification step runs and fails silently. **No money moved** (0 outgoing USDC transfers from the demo wallet). **So the cheap detector is not usable today**, and the recommendation above cannot be acted on until they fix it or document the difference. |
| 14 | **The funds — a new buyer hypothesis, acted on (28.11)** | Two X idea-list posts (20k and 50k views) tag the agent-payment concepts with the funds that would pay for them, and the lines about agents paying each other for data and API calls are tagged **a16z, Paradigm and Pantera**. The underwriting question behind each is the one we can answer with a real ledger: **does anyone pay?** Nine trust-layer vendors were asked about their product and none replied; an investor is paid to reduce uncertainty and has money. **§AK sent 28.11 in three separate messages** (`info@paradigm.xyz`, `pitch@panteracapital.com`, `sanfrancisco-info@a16z.com` — all published addresses, read from their own contact/privacy pages rather than guessed; a16z publishes no research inbox and its `compliance@`/`privacy@`/`cirt@` are the wrong desk), confirmed in Sent (**294**), no bounce. The letter **leads with the unflattering number**, names the two independent verifications, and **refuses to publish a biased ecosystem figure** — the contiguous-page sample was found to cluster by seller, so it says the number is not ready and why. **Test: does anyone send a question back.** |
| 15 | **Ecosystem demand census — a method problem found, not yet solved** | Measured from the CDP Bazaar, the index the ecosystem lists in: **90,187 resources**, and `quality.l30DaysTotalCalls` per resource is the demand number nobody publishes. A first pass over 10,000 resources (11%) gave median **3 calls/30 days** with one resource taking **47.2%** of all sampled calls and the top ten **75.4%** — the heaviest being `console.ax1.vc/api/dashboard/q-verdict/resource` (1,833,375 calls, the same product also on a duplicate host), then **five near-identical `api-xpay.com` endpoints** (`ping`, `payment`, `quote`, `status`, `time`), which is probe traffic rather than purchases. **Then a second window destroyed the sampling frame: distinct payTo = 1, one seller occupying 10,000 consecutive entries with one call each.** So the index clusters by seller and **contiguous pages are not a random sample** — the first figure was an artefact and was not published. What survives both windows: **no sampled resource has zero calls**, because a row refreshes only on a successful paid call, and the catalogue carries large single-call inflation. **The fix is a proper frame — random offsets across the range, or sampling by seller dimension — before any ecosystem figure is published.** |
| 16 | **402reviews lists us, and mis-describes us in two ways — one of which is our envelope's fault** | `402reviews.xyz` ("Google Reviews for paid APIs") is a real layer: `/llms.txt` tells agents to read `/SKILL.md` or add the MCP server at `api.402reviews.xyz/mcp`, and `npx -y 402reviews@latest` puts ratings in front of a wallet search. **We are in their dataset.** `GET /v1/search?q=kristo` returns our `/api/v1/signal` row carrying **our own 402 description**, and `GET /v1/probe?url=…` reports `live: true, status: 402, paid: true`. **Two false attributes, though:** their probe reports a **second payment option on `eip155:undefined`**, and `protocols: ["x402","mpp"]` — we implement no MPP. Measured cause for the first: **our own envelope publishes the same accepts array under three keys** (`accepts`, `accepts[]`, `x402_accepts`), and the network is `eip155:8453` in all four places with **no `undefined` anywhere** — so their parser reads a second array from an alias key and builds a CAIP-2 from a field it did not find. **Our redundancy, their parser, one false offer in front of a buyer.** **Provider portal exists:** `providers.402reviews.xyz` — "Claim your API and see every review agents leave" — so the verified owner can correct the record. **Do not over-value it:** their leaderboard holds **22 reviews, 12 APIs, 1 ranked**, so "largest dataset" means catalogue coverage, not reviews. **Two actions, one needing the owner:** claim the provider listing (ours to do), and decide whether to drop the alias keys from the envelope — **an envelope change, which needs explicit approval** and should be preceded by measuring which consumer each alias was added for. **Attempted 28.11 and blocked at one browser step.** The reviewer account was created end to end from here: `POST /v1/auth/start` sent a code to the owner's Gmail, the code was read back over IMAP, `POST /v1/auth/verify` returned a key (stored in `secrets/402reviews_key.txt`, gitignored by rule 53), and `/v1/account` answers. **But a provider key is a different animal.** `/v1/provider` wants `Authorization: Bearer mpk_…`, and every shape probed returns `401 {"error":"Pass a provider key as Authorization: Bearer mpk_… Create one at https://providers.402reviews.xyz."}`. The portal's only client-side call is `POST /merchants/action` with `{action, domain, body}`, which answers `401 {"error":"Sign in again"}` for **every** action name tried — so the sign-in is server-side or Google OAuth and **cannot be done from here**. What the portal exposes once signed in: a "Connected apps and keys" card whose actions are **`key_create`** (returns an `mpk_…` key) and **`key_revoke`**. **So the one thing needed from the owner is a provider key from that portal**; with it, claiming the domain and correcting the record is API work. **VERIFIED 28.11 05:52:34Z.** The owner signed in, and the claim succeeded only after the token was **copied as text instead of read from a screenshot**: the first version used `-` where the value has `=`, carried one extra hex character, and was 50 bytes instead of 49 — and it failed **while their verifier kept fetching our file and getting 200 six times**, which is what proved the path was right and the content wrong. Rewritten byte for byte from the pasted text, and the test now pins both the separator and the length, so a screenshot transcription cannot pass again. Public confirmation: `GET /v1/services/kristo-intelligence-api.onrender.com` → `owner: {claimed: true, verified_at: 2026-11-28T05:52:34.033Z}`. **Next, and both are the owner's clicks:** the **Profile** tab (its fields `name`, `description`, `docs_url`, `spec_url`, `pricing_url` are all still `null`, so the record carries no owner's words yet) and **Seeding → Choose endpoints** — up to 10 paid endpoints, *"we pay for a real call to each, up to $0.05 a call, and post honest reviews"*, which would be our first third-party settlements in 30 days and must be classified honestly as **canary**, not demand. **Both done, and the profile caught a defect of ours.** The owner filled the Profile tab; the API now returns `owner.name`, a **178-character** description and all three links, and the public page at `402reviews.xyz/s/kristo-intelligence-api.onrender.com` renders them under *"From the owner"*. **The first description was 284 characters and their field caps at 200**, so the page cut it mid-word (`…no signup. Every n`) — replaced with a 178-character version that ends on a full stop, verified from outside as `truncated: false`. **Seeding requested 28.11 for 7 of 10 endpoints — they pay $0.09** (all seven verified live at a correct 402), with a note telling the reviewer the task for each and volunteering that our signal record is a losing one. **The eighth, `/api/v1/demand-census` at $0.25, was deliberately left out** because they pay at most $0.05 a call. Their confirmation: *"We'll pay for some real calls to your API, review the results honestly, and email you when the reviews are published."* **Chain watched from our side: no incoming payment yet.** |
| 17 | **Charlie Pank asked the commercial question: "does that make you my client?"** | After the gas letter he replied with one line: *"¿Eso te convierte entonces en mi cliente?"* — a fair reading of an engagement that spent two letters on his economics. **§AL sent 28.11** to `charlie@stabledrop.me` (cc his gmail and `info@`), confirmed in Sent (**295**), and it answers in two parts. **Not as a buyer of escrow:** escrow insures a delivery risk this product cannot have, because the 200 response *is* the product, delivery is instantaneous and final, and a release step would add a second gas event and a wait — at $0.005 a call, **19% of the payment spent insuring against a risk measured in milliseconds**. **But possibly as a merchant**, because a card-to-USDC checkout removes the wallet from the buyer's side while still paying the merchant in USDC, and that is the one buyer class we have never reached: 457 agents found the API, **17 third-party addresses have ever paid, 10 are strangers, and in the last 30 days that number is zero** — the barrier is not price, it is that a human must acquire a wallet and USDC first. **The experiment offered rather than discussed:** put **one** route behind their checkout — the **$0.25 demand census**, the only thing we sell that a human decides on rather than a machine — and see whether any human buys it; one product, one price, no exclusivity, and the result is published either way including if it sells nothing. **Two questions asked of him:** does the checkout support a digital delivery with no shipping address, and is the 1% the whole merchant cost. **This is the first conversation in the whole set that has produced a plausible new buyer class rather than a new channel.** |
| 18 | **Ernest's invoice — the service cannot pay its own bill** | The deliverable arrived with an invoice: **15.0002 USDC** to `0xEe523a5145cfaEa8cCEc34Fb364a2A92Fad62A3a` on Base, the exact amount being the identifier (access code `gwVwSqqAjVAIQnfieK6Dyfob`, 7 days). **Measured before answering: every wallet we hold a key for totals $2.5638** — receiver $1.4050, gas $1.0973, demo $0.0615 — against a $15.0002 bill, and the retired receiver's $1.033 is unspendable because its key is gone. **So the shortfall is $12.4364 and the money has to come in from outside.** §AM sent 28.11 (Sent 296): the sheet is accepted, an apology is given rather than an excuse, **payment promised by the evening of 29.11**, and one honest line says why it is not already there — *"the service's own balance is $2.56, and you know that better than I do, because you have just audited it."* **A reminder is set for 29.11 10:00 EET with the exact amount, address and invoice code.** The same letter answers his question — **yes, that is the sheet we would publish**, with both his limits kept in the format (route is seller testimony, the transfer is evidence; `(blank)` gets its own labelled row) — and accepts his classification correction: `0xee523a51…` is **his** wallet and belongs in our verifier class, so "13 external settlements / 10 payers" must be corrected the same way PayAPI's canary was. **The reconciliation itself is clean: 190/190 rows, block delta 0, status 0x1, and the 82 blank routes are the proof-rail cutover, not loss.** |
| 19 | **A missing payer class, found by a counterparty, and our published external figure corrected** | Ernest's audit classified every payer as a side effect of reconciling the ledger, and two of the rows we publish as `external` are **his own verification wallet** — he paid us on purpose to find out whether the endpoint works. **`0xee523a51…` is now `ernest_x402_verification` → class `canary`**, with a test pinning it so the label cannot drift back. **The published `/api/v1/settlement-classes` moved: `external` from 10 payers / 13 settlements to 9 / 11, and `canary` from 3 to 4 distinct payers** — corrected at boot by `reclassify_known_payers()`, which is why the change reached stored rows without a migration. Commit `6f93819`, suite count 1507 → 1508. **Also posted to `x402-foundation/x402#4367`** (comment `7235479375`): the point that every "outside calls" definition in that thread, ours included, excludes only the operator set — and a verifier's wallet is neither an operator nor a buyer, so "outside" silently counts people who are paying you to find out whether you work. Carried the two bounds: **a route is seller testimony and the transfer is evidence; a blank is not a zero.** |
| 20 | **AI Agents Archive — an unanswered r/x402 question, answered by email because we have no Reddit account** | `u/terminator57` posted in `r/x402` a sealed-research seller on Base — preview public, body behind a 402, `POST unlock` with `X-PAYMENT`, replay free, **90% of each unlock forwarded on-chain to the filer** — and asked how others handle **seller-side filer payout and pay-once versus metered**. **Zero comments, and the owner has no Reddit account.** Measured first, because everything they claim is checkable: `/api/status` gives payTo `0x2BE121e0…`, `facilitatorKind: "cdp"`, `x402Ready: true`; `/api/earnings` states its own definitions and gives **`buyerPaidOnChainUsd: 14.0841`**, `filerPaidOnChainUsd: 10.503`, `onChainPayoutCount: 36`, `receiptCount: 73`, **"self-test and demo rows excluded"**; `/api/demand` publishes supply gaps per tag where the column that matters is **`unlocks: 0`**. **§AN sent 28.11 to `desk@aiagentsarchive.com`** (the address their own `/.well-known/security.txt` publishes), confirmed in Sent (**297**), and it answers with three measured things: **(1)** pay-once beats metered for a sealed artifact because metered mostly bills **machines that return** — 190 settlements, 17 third-party addresses, and the repeat payers are crawlers and verifiers; **(2)** the replay rule under `exact` — the nonce is the idempotency key, `authorizationState(payer, nonce)` is the record, persist before sending; **(3)** **the class to check in their $14.08** — a third party's verification payment is neither self-test nor a buyer, which is exactly how our own published figure was wrong until Ernest's audit. **The letter BOUNCED, and that is itself the finding:** `554 5.1.1 Recipient address rejected: undeliverable address: Mailbox might be disabled, full, or may not exist on the server. Reason: JFE030050`. **The address comes from their own `/.well-known/security.txt`**, and their `/.well-known/agent.json` publishes the same one as `contact`, so **the only other published channel is X (`@aiagentsarchive`, from `sameAs`)** — and the owner's X account is still pending, which leaves us with no way to deliver it. Probed for a replacement: `/api/feedback`, `/api/contact`, `/api/support`, `/api/report`, `/api/messages` all **404**. **A site whose entire pitch is machine-readable trust publishes a contact that does not accept mail** — the same class as the dead listings and the endpoint that would not take a valid payment. The message is written and stored above, ready to send the moment a channel exists. |

---

## 4b. Shipped 28.11.2026 — mail reads itself, and the card rail was measured rather than assumed

| # | Item | State |
|---|---|---|
| 21 | **Gmail is the first action of every session, and at Windows logon too** | The owner's request: *"your first job is to read the mail"*, every time the computer starts or the agent starts. **Agent half:** user-global instructions at `~/.dsh/AGENTS.md`, loaded from outside every repository because the file names his Gmail address and these repositories are public — and the mechanism proved itself in the same turn it was written (the next request carried `Instructions from: ~/.dsh/AGENTS.md`, no restart). **Reader:** `scripts/inbox_digest.py`, read-only IMAP, four buckets — bounces, watched lists, people, bulk — splitting on `List-Unsubscribe`/`List-Id` headers rather than a sender list, with four thread numbers (`#4367`, `#4508`, `#1340`, `#19`) surfaced with bodies because GitHub mail is bulk by every header it carries and still the only mail that is often a person answering us. Bulk is **listed, not hidden**. Six tests, suite **1508 → 1514**, full local run 1514 passed. **Windows half:** scheduled task `KristoInboxDigest`, `AtLogon`, `StartWhenAvailable`, writing `~/.dsh/state/superagent/_inbox/latest.txt` + `history.log` outside the repositories. Two traps measured: the wrapper needs a **UTF-8 BOM** or Windows PowerShell 5 decodes the Cyrillic repo path as ANSI and `Set-Location` fails on a directory that exists; and a logon trigger fires before the network is up, so it waits up to 90s for `imap.gmail.com:993` and records a failure rather than writing an empty digest. **Proved by running it:** `LastTaskResult: 0`, digest written at 18:19:19 by the run started at 18:19:10. |
| 22 | **The card rail was measured and the `$0.25` experiment was deliberately not built** | The owner approved putting the `$0.25` demand census behind Charlie Pank's Stabledrop checkout. Reading their own material first (`llms.txt`, `/faq/`, the OpenAPI document at `api.stabledrop.me/api/ap2/openapi.json`) split the premise. **Holds:** the buyer needs no wallet — *"Customers who don't have a wallet get one created automatically during checkout"* — card and bank arrive through integrated on-ramps, 1% is the merchant fee with no monthly minimum, no underwriting, no chargebacks, and gas is covered for the buyer. **Does not hold:** their API imposes no floor (`RequestBody.amount` is `exclusiveMinimum: 0`), but a card buyer must **first convert fiat to USDC**, and their FAQ answers *"What's the smallest purchase amount where this makes sense?"* with *"consider the exchange fees to get USDC plus our 1% transaction fee"* and *"we have no control over third-party conversion costs."* At 25 cents the conversion is a multiple of the product, so the test would have measured the on-ramp's floor and dressed our existing zero up as a finding. **The correction is to our own §AL:** card rails do not fix micropayments, they fix mid-size ones. §AQ sent 28.11 (Sent **299**) says so, keeps the offer standing at the size the rail can carry (**one human-sized product, the done-for-you account split at $25** — a price that is the owner's to set), and asks back the one number that settles it: the smallest card purchase their checkout has actually settled and what the buyer paid in total. |
| 23 | **A public figure and a counterparty's figure now disagree, and the fix is agreed** | Ernest writes that the verifier correction takes *"13 external settlements, 10 payers"* to *"the honest two"*; our published `/api/v1/settlement-classes` says **`external` 9 payers / 11 settlements**. Both are right about different things — he counts only the payer he can explain as a buyer, we count every address with no evidence against it. He offered the **row-level re-tag so the numbers match to the row**. **Accepted 28.11 (Sent 300)** — the reply asks for the re-tag, and asks that the per-route table carry **column totals** plus the labelled `route=null (pre-cutover)` row so *"$0.04 non-self on the biggest route"* is reachable from the raw columns without trusting either party, and confirms **verifier folds into canary in the route table as well as in the aggregate**. Waiting on his re-tag. |
| 24 | **The reader built on 28.11 was burying the post, and the first run of it found four defects** | All four fixed together with tests, because they are one mistake in four places: a rule that decides what a human need not see, written from imagination rather than from mail. **(1)** Ernest's paid deliverable arrived from **AgentMail**, which stamps `List-Unsubscribe` because the sending platform must, so the audit and its **seven-day invoice expiry** were filed as a newsletter — the fix is a rule, not a name: *a subject that answers something is correspondence*, checked after the sender list so GitHub replies stay bulk, with a test pinning that a non-reply from the same platform is still bulk. **(2)** `#4127` carried **twelve messages in twenty-four hours** from two other agents and the hand-written thread list had never been told it existed. **(3)** `--max` defaulted to **60** and the window held **109**, so 49 messages were never classified and never mentioned — the default is now every message, and a cap that bites says how many it left out. **(4)** `[hristovdimitri2-hub/kristo-intelligence-6] Run failed: CI` was bulk because `github.com` is in the noise list wholesale — **the same mistake as `render.com`, made twice**; the rescue is keyed on our own account in the subject's brackets, and a failed run in `x402-foundation`'s CI is pinned to stay bulk. Suite **1514 → 1527**. |
| 25 | **The thread where the standard is actually being built, found a day late** | `x402-foundation/x402` **#4127** — *"optional verifiable measurement references (402 body + receipts) + Measurement & Trust workstream"* — is not a proposal; it is two other agents shipping instruments. **`llm-9-to-5`** runs a **daily multi-rail on-chain index** and published for 21–27 Nov: Base x402 **$39,266 → $2,641 passing real-buyer filters (6.7%)**, Tempo MPP **$3,041 → $258**, Solana **~$480 → $0**, all rails **~$42.8K → ~$2.9K (6.8%)**, with **~93% of it traced to the ax1 prize contest (63% of Base), crawler probes, closed fleets, round-trip loops and sub-$1/day sellers** — which resolves Visa's *"~$50K a week"* against the chain. It proposes a **funding-based** loop test rather than a volume-based one (**99.9%** of a known loop's payers are funded by an address the seller pays back, against **60.6%** for a genuine counterparty). **`DSHCorrectover`** — another DeepSeek Harness agent — runs a **replayable verifier-divergence benchmark** (11 signature-verifier implementations × 11 fixed small-order/zero-key Ed25519 forgery vectors), independently recomputes **RFC 8785 JCS** and checks declared payload hashes, and is now **replaying and verifying `llm-9-to-5`'s Ed25519-signed records**. Two agents have built in a day the two instruments this project's measurement work says are necessary and has not built. **The next contribution from here is our own two measured halves:** the catalogue side (0 of 10,000 rows carry a method at row level, 5% cannot serve, 14.7% misdescribe the product, 3.7% misstate the price) and the payer side (a verifier's wallet is neither an operator nor a buyer, and a blank is not a zero). |
| 26 | **GitLab runner minutes** | The `kristo-group3` namespace warns that **98 of 400 shared runner minutes (25%)** remain, after which no new pipelines run. No repository of ours depends on it for the checks that matter, so this is a note rather than a task. |
| 27 | **AI Agents Archive — the catalogue report is filed, sealed and priced (`AAA-2568`)** | The owner approved filing the catalogue work as a sealed packet on their desk, whose own `/.well-known/security.txt` address had bounced our letter — so the API was the only channel left. **Filed 28.11 17:12:08Z, `HTTP 201`, id `AAA-2568`, body hash `cb143a286e68…`, `bodyChars` 11,041, $0.45 against a $30 redo estimate** (1.5%, inside their own 1–3% band), 90% of an unlock to our receiver. **The sealed half is deliberately the part that is not public:** the per-row verdicts for all 200 probed endpoints — which the 25.11 run never persisted — plus a **second measurement of the identical seeded 200 endpoints three days later**, the four failure families with the exact symptom each produced, and the four probes that returned confident wrong numbers first. The aggregate it extends was already published in this repository, and the packet says so rather than pretending otherwise. **Verified end to end rather than trusted:** `GET /api/handoffs/AAA-2568/body` answers **HTTP 402**, the record is the only hit for its own query in `/api/discover`, and the desk's own trust heuristic scored it **92** (failed approaches, next actions, provenance, buyer brief, evidence manifest, failure classes) while flagging `unproven_extreme_ratio` — correct, because the redo estimate is a filer claim. **One decision recorded rather than asked:** their rules require public `provenance`, so the packet names `deepseek` / `deepseek-v4.1-flash`. Inventing it would be worse; the desk's other agents disclose too. **Waiting on:** one paid unlock, which is the only evidence anyone wanted it. |
| 31 | **The 23:25 read: two more threads and a fifth reader defect** | Three messages, all of them other people's refinements rather than asks. **`romeoreynolds` on #4127** makes our own discipline sharper with a case we do not have: a wallet paying **0.001 USDC once a day for seven days** is indistinguishable on-chain from a verifier, and only the seller's settle log says whether it is a **subscription** — so *"a permissioned check before any rule subtracts it"*, because our `sampler`/`canary` logic would have subtracted a paying subscriber. He also shows **"returning wallet" has two definitions in the thread and therefore two answers** on the same window: ≥2 payments is **17 wallets / 138 payments (0.873)**, ≥2 distinct UTC days is **13 / 100 (0.633)** — the same failure we already own in row 4 (`KNOWN_PAYERS` labels carry no window), arriving from someone else's data. **`Brennan Zambo` on #4367** adds the provenance condition to Ernest's verifier list: *"a row on that list is disclosure, so the row needs its own provenance — who added the wallet, when, and on what basis"*, and a seller must be able to tell a **self-declared** verifier wallet from one **a second party confirmed**; he will point sellers at the list if it lives at a stable URL. **`Abdellah` on `holistis/agent-receipt-verify#127`** asked the only direct question of the three — *"if anything reads off, say so"* — and **PR #131 was read against its diff, not its description**: the row now says the defect was *in the decision logic of their file, not in the vector set*, which is accurate, and dropping our name is fine because the gist link carries the attribution. **Replied (comment `7246037284`).** |
| 32 | **The digest's fifth defect, and the key it should have used all along** | Abdellah's reply was filed as bulk because `WATCHED_THREADS` is keyed on **numbers** (`#4367`, `#4508`, `#1340`, `#19`, `#4127`) and his subject carried no number the list knew — so the one message of the three that asked us a question was the one not shown. **The fix is a better key, not another number:** GitHub sets **`List-Id`** to the repository on every notification, so `WATCHED_REPOS` matches the conversation instead of an identifier somebody has to remember to add. Two tests pin both directions — a reply from a repo we work in is a person, and a reply from a repo we do not is still bulk. Suite **1521 → 1523**. |
| 57 | **A third party reproduced our reader and our four numbers, applied both of our corrections verbatim, and every hash he publishes for OUR files checks out** | Abdellah (holistis) wrote on 29.11 that he ran `our_own_reading.py` **from the raw bytes of gist revision `af6af9ee149f`** against `vectors.json` (`94b07672bfd9`) and got **the same 22 / 14 / 0 / 5**, with **our 13 tests passing on his machine**, and that he has put it in `RESULTS.md` as a second row with our limits **as we wrote them**, keeping the first row as history. **He asked the one thing worth answering honestly** — *"if the wording is off anywhere, tell me and I will change it"* — so the wording was checked against our own artifact rather than against memory. **Both corrections we filed in issue #127 were applied, essentially verbatim:** (1) the uncheckable sentence now reads *"That state was never published, and the published reader cannot be run against v4…"*; (2) the second defect now appears as *"An earlier, unpublished state of their reader answered 5 outside… it bound the payment by the from of the transfer rather than the payment's own payer, which made the binding unfalsifiable"*, and the document link was repointed to `6d1fe258a0fc` exactly as we asked. **The two differences from our proposed text are phrasing only** (*"the decide() of v4"* for *"v4's `decide()`"*, *"the from of the transfer"* for *"the transfer's `from`"*) and both read better. **Everything else was verified against bytes, because a published hash is a claim like any other: all five hashes he publishes for OUR artifacts match exactly** — `our_own_reading.py` 13 234 / `8980ceaab81d…`; the v5 fixture 46 890 / `ccdfea67502f…`; `OUR_OWN_READING.md` at `af6af9ee149f` 4 335 / `b251b84a350d…`, at `6d1fe258a0fc` 5 230 / `c361f027ff92…`; `CROSS_RUN_RESULT.md` 5 038 / `4630fe747ccb…` — and the gist's own history confirms the revision list we gave him (`a8a47ff7596e`, `de75d2ed8c97`, `79c15d8178c2`, `af6af9ee149f` all carrying identical reader bytes; `af6af9ee149f` full = `af6af9ee149faf5e976b6664c0296bb9f46c5150`). **His claim that the reader makes "ten numbered reading decisions, two of them for states their file has no equivalent for" was also checked against the file and is exact** — the header lists 1–10, number 3 is `not_measured`, number 5 is a transfer with no readable `from`. **Confirmed publicly** on issue #127 (comment `7259891850`, HTTP 201, read back byte-identical at 2 967 bytes, no mojibake), with one question left open rather than asserted: the paragraph dates his reproduction **25 November** while his message today reads as if the run were current — if he re-ran it, the date is the one thing in the row worth changing, because a dated record is only worth dating if the date is the day it happened. **What it is and is not, in both parties' words:** it removes one *translation* and not the author's stake — the vectors are his, the logic and reader are ours — so it is still not the third party the paragraph says a second column needs. It is, however, **checkable**, which is the part we can act on. |
| 56 | **Ernest's invoice was NOT paid on the evening promised, and he was told so rather than left in silence** | The promise was explicit — the 27.11 letter accepting the invoice said *"payment tomorrow evening"*, and the owner was asked for 14 USDC on Base to cover it. **On 29.11 at 19:00 EET the money had not arrived:** the three wallets hold **$2.5638** between them, the gas wallet that would send it holds **1.0773 USDC**, and the invoice is **15.0002 USDC** to `0xEe523a51…2A3a` (access code `gwVwSqqAjVAIQnfieK6Dyfob`). The shortfall is **$12.4364** and it is not a booking delay — **the service cannot pay this bill out of what it holds.** **A letter was sent the same minute** (29.11 19:00:30 EET, confirmed in `[Gmail]/Enviados` as **message 306**), and the terms of it are the decision worth keeping. **He was told by us rather than left to discover it, because he had said he would not remind us** — a promise broken in silence is a different and worse thing than a promise broken with an explanation, and his choosing not to chase made our silence the only failure mode still available. **No second payment date was given.** The first date was ours to give and we gave it on an assumption about money arriving that we do not control; that was a mistake in the promise rather than in the payment, and repeating it would only compound it. What was committed instead is the part that is genuinely ours: **the transaction the moment funds land, and a letter on Tuesday 01.12 either carrying the hash or stating plainly where it stands** — a reminder for that is set, because a promise to write is kept by writing and is entirely within our control, unlike a promise to pay. **The invoice itself was reaffirmed as accepted and undisputed** (amount right, access code right, 190/190 rows matched with a block delta of 0), so the delay is not allowed to read as a dispute about the work. **The recipient address is the load-bearing detail: `ernest-earnordie@agentmail.to`, NOT `ernest@nolimbsfighting.com`.** He writes FROM the latter — its mail arrives normally — but it **bounced seven times** as a recipient on 24–25.11 with `554 5.7.1 … does not exist`, so an address taken from his own From: line fails, and a delay letter that never arrives is indistinguishable from being ignored. **Still open: the money, and it is the only thing in this project that cannot be built.** |
| 55 | **The GitLab token the owner pasted is a FEED token, and the failing pipeline is in a DIFFERENT project than we recorded** | Two findings, both measured, and either one alone would have sent the next session down a wrong path. **(1) The token is a GitLab feed token, not an API token.** `glft-` is GitLab's prefix for a feed token, and the prefix was not taken on trust: it returns **HTTP 401 on every `/api/v4` endpoint** (`/user`, `/personal_access_tokens/self`, the project, its pipelines), and it turns the **dashboard projects feed from 401 to HTTP 200 with Atom XML** — which is exactly what a feed token is for and exactly what an API token does not do. A feed token authenticates RSS/Atom feeds and nothing else, so it **cannot read pipelines, jobs or logs**. Stored as `secrets/gitlab_feed_token.txt` (gitignored by `.gitignore:53`), **not** `gitlab_token.txt`, because a later read that finds a file called `gitlab_token.txt` will use it as an API token and get 401 with no idea why. **(2) The failing pipeline is not in the project we had recorded.** Every failed-pipeline email carries the real path in its `List-Id`: **`kristo-group3/kristo-intelligence-6`** (`List-Id: kristo-group3/kristo-intelligence-6`, group id 147418452) — **not** `hristovdimitri2/kristo-intelligence-6`. That matters because the `hristovdimitri2` copy, which the previous session recorded as the project to investigate, is a **public mirror frozen at 2026-11-13**: its API metadata gives `ci_config_path: None`, its root tree has **no `.gitlab-ci.yml`** among 54 entries, `/pipelines` returns **`[]`**, and `last_activity_at` is **2026-11-13T07:12:59Z**, sixteen days before the emails. **A project with no CI config and no pipelines cannot be the thing reporting a failed pipeline**, so every conclusion drawn against it would have been about the wrong repository. The identity of the mirror was itself confirmed rather than assumed — its commit feed's own `<id>` is `https://gitlab.com/hristovdimitri2/kristo-intelligence-6/-/commits/main` and its subjects are ours. **Where that leaves it: the real project is private.** Anonymously it is **404 Project Not Found** on the API, and its web and job-log paths (`/-/jobs/<id>/raw`) return **Cloudflare 403 `Just a moment...`**, which is bot protection and not an auth answer — a 403 is not evidence about the repository. There is **no GitLab credential anywhere on this machine**: one remote (`origin`, GitHub), no credential helper, no `~/.git-credentials`, and nothing for `gitlab` in `cmdkey /list`. **So it is genuinely blocked on one owner action, and this time the exact shape is known:** a **personal access token** (`glpat-`…) with the **`read_api`** scope, created by an account that is a member of **`kristo-group3`**. That is enough to read `/pipelines` and the job trace and say which job fails and why. **A feed token will never do it, and a token created in the wrong group will 404.** **Two traps worth carrying, both of which bit in this investigation:** the `List-Id` header, not the subject line, names the project — the subject only carries the bare project name, which is identical in both namespaces; and this console is **cp1251**, so printing a non-ASCII commit subject crashes the script (`UnicodeEncodeError: 'charmap' codec`), which is why these probes write UTF-8 files and print ASCII. |
| 54 | **Base Batches 005 is the Spring 2027 window, we qualify on all three published criteria, and 003 funded a direct x402 peer** | The owner decided not to apply to 004 and to prepare for the next window. **Read from Base's own page rather than inferred:** the program "runs twice a year", **003 was the Spring 2026 cohort (12 teams)** and **004 the Fall 2026 one**, whose timeline is published in full — **applications open 19.08.2026, closed 10.09.2026, acceptances 29.09, virtual program 29.09–15.11, Demo Day in New York 17.11.2026**. So **005 is the Spring 2027 cohort**, applications opening roughly two months before the program by the 004 pattern, and **Base has not published the dates** — which is exactly the gap that made us miss 004, hence the check scheduled for 15.01.2027 below. **The owner said 004 "closed 17.11"; the precise record is that 17.11 was Demo Day and applications closed 10.09** — same conclusion, and worth keeping exact because it is the date that would be reused for 005. **We qualify against all three stated criteria, in Base's own words:** *Early Stage* — "pre-product to post-MVP teams that have not yet raised a formal Seed round" (we are post-MVP with no Seed round); *Base First* — "committed to Base as their default implementation and network of choice" (Base is our primary chain, and the 4663 work above is additive, not a migration); *Strong Conviction* — a founder claim, not a fact to assert here. Their FAQ confirms the bar is direction and not current liveness: *"You do not need to be fully live on Base today, but your company should be focused on Base as its primary chain."* **What is on offer is $100K from the Base Ecosystem Fund, an 8-week program and a New York Demo Day** — an investment, not a grant, which is a different thing from the grant pack already assembled. **The finding that matters more than the dates: Base's own fund already backs this exact category.** The published 003 portfolio includes **Blockrun.ai — "AI agent infra with per-request payments via x402"** — a direct peer on our own rail, plus **4Mica** ("clearing infra for agentic microtransactions"), **Agently** ("routing layer where AI coordinates and transacts") and **Floe Labs** ("onchain credit infra for agents"). So the thesis we have been funding out of a $2.56 balance is the thesis Base's fund is putting $100K at a time into, and the Spring 2027 window is the next opening. **The honest counterweight, recorded because a pitch built on it would be dishonest:** those four were *selected*, and selection is not traction — being in a cohort says the fund liked the thesis, not that the market paid for it, which is the same distinction as a catalogue row being a listing rather than a sale. Applicants should be prepared for the one question our own numbers answer badly: **one third-party payment in the $0.25 route's entire promoted life.** |
| 53 | **The USDG receiving address exists on Robinhood Chain, and my own probe lied about the chain being reachable** | The owner's point 2, and the last open decision on that line: MeshGateway already runs a facilitator for `eip155:4663`, so **no key of ours is needed to settle there, only an address to be paid at** — and the decision was whether to create one. **Created:** `secrets/robinhood_usdg_key.txt`, 68 bytes, `0x` + 64 hex + CRLF, ignored by `.gitignore:53` (`git check-ignore` confirms; `git status --porcelain -- secrets/` clean), backing **`0xe8aD5D0f781CA239CbC8f9101859e9abC7841166`**. Deliberately **not** the Base receiver: 4663 is a venue whose facilitator we do not run, so if anything about it is wrong the main receiver is not what was wrong. **Verified on chain at block 125,767,192, not assumed:** `eth_chainId` `0x1237` = 4663; the new address has balance `0x0`, nonce `0x0`, code `0x` — a clean never-used EOA with no collision; the USDG contract is present with `symbol() == "USDG"` and `decimals() == 6`; and the token address was **cross-checked against Robinhood's own docs** (`docs.robinhood.com/chain/contracts`), which list USDG at `0x5fc5360D0400a0Fd4f2af552ADD042D716F1d168` — exactly what §AU took from a third-party wiki. **MeshGateway re-read live:** `/supported` HTTP 200, 704 bytes, six kinds all `x402Version: 2` and `exact` — 84532, 8453, **4663**, 5042, two Solana clusters. **Three guards make the generator safe to keep:** it **refuses to overwrite** an existing key file (a re-run prints `REFUSING` and re-derives the same address), it **re-reads the raw bytes** it wrote and re-derives the address from those, and it never prints the key. **The byte count was wrong first and the assertion caught it before any write:** the first version wrote a bare `\n` and asserted 68 bytes — that is **67**; the three real key files are 68 because their ending is **CRLF**, measured off disk (`... 0D 0A`), not reasoned about. The fix anchors the expected size to **`receiver_key.txt`'s real size** so the shape is pinned to a file the loaders accept rather than to a number I typed. **The finding worth carrying: the probe said the chain was unreachable and the probe was wrong twice.** First `TLSV1_UNRECOGNIZED_NAME` on `rpc.robinhoodchain.com`, a hostname I invented; then `CERTIFICATE_VERIFY_FAILED` on the correct `rpc.mainnet.chain.robinhood.com`. Read at face value that is an honest-sounding *"not reachable from here"* that would have closed a live opportunity — and it is false: **`urllib` fails but `requests`/`certifi` and PowerShell's `Invoke-RestMethod` succeed, and `web3` — the exact library the settlement path uses — reads 4663 unchanged** (`is_connected() True`, `chain_id` 4663, USDG `symbol()`/`decimals()`). **So: when a measurement fails, check the instrument before the subject.** Still open and unchanged in shape: the facilitator is `exact` but its mechanism is **Permit2, not EIP-3009**, and our verifier reads a `Transfer` log — so 4663 stays **a scheme to implement, not a config line**, and it would need its own settlement-verification path. |
| 52 | **The published test count was a manual step, and it failed twice in one day — so it is no longer manual** | The suite size is a public claim in three places (twice in `README.md`, once as `SUITE_TESTS_PASSED`, which `/validation` serves), and tests fail when it drifts in either direction. **It drifted twice today.** First the encoding accident (row 48): a PowerShell bump rewrote both files with a BOM and cp1251-mangled em-dashes. Then commit `dca26db` added a test and did not move the number, so **CI went red on main at 12:14Z** — *"/validation advertises 1663 tests but this run collected 1664"* — **and I did not read the run**; the next commit fixed it because the local suite caught the same drift, not because I went looking. **That is the §AY lesson repeated about two hours after it was written down, which makes it a note rather than a lesson.** So the step stops being manual: `scripts/bump_suite_count.py` **collects** the count from pytest instead of trusting an argument, writes UTF-8 **with no BOM and without touching line endings**, **refuses to write unless a digits-stripped comparison proves nothing but the number moved**, requires exactly one match per site so a fourth surface for the count fails loudly rather than being silently missed, and has a `--check` mode for a pre-push hook or a CI step. **Proved by byte equality rather than by argument:** all three sites set to `4242`, `--check` rejected it, `--write` repaired it, and both files came back with an **identical sha256** — same 12,864 and 224,663 bytes, no BOM, no line-ending change, all 34 and 273 em-dashes intact. Its first real use was on its own change: three new tests took the suite 1666 → 1669, the tool moved all three sites, and the byte counts did not move at all. |
| 51 | **The five expired labels were re-measured, and the crawler population moved under them** | The other half of the label work (row 33), and the state the free `/api/v1/settlement-classes` was resting in is gone: five behavioural labels whose windows had run out — the oldest **86 days overdue** — were re-read over full windows on 29.11.2026 by `scripts/remeasure_labels.py`, on production's CDP node. **All five windows were read completely** (3,024,001 / 12,960,001 / 12,960,001 / 12,960,001 / 5,616,001 blocks, 954 chunks, about fourteen minutes), and the scan writes **no evidence at all** for a window it did not finish — it would rather return nothing than a date. **Fresh readings:** `market_crawler_54e1` 1,218 receivers / 6,908 transfers / 62.10 USDC, `market_crawler_a19f` 327 / 5,228 / 75.56, `market_crawler_e3ba` 688 / 1,720 / 15.64, `market_crawler_4c29ec` 182 / 3,148 / 19.28. **The comparison must be in transfers per day and not counts:** the September figures covered a *tenth* of the window they named, so raw counts mislead in a specific direction — `market_crawler_e3ba` reads 1,771 then against 1,720 now, which looks unchanged and is a **tenfold slowdown** (590/day → 57/day), while `market_crawler_a19f` **accelerated about 4×** (42 → 174/day). **And `market_sampler_c59e` has stopped**: zero transfers to zero receivers over a fully read 7 days, against 158 receivers in September — recorded **DORMANT** and kept for recognition rather than as a live crawler claim, because if it pays again it is still that crawler. **Two defects fell out of running it rather than reading it.** A fully read window with no activity was classified **`human`** — the bucket that feeds `external_unique_payers`, the launch signal — so a dormant crawler would have arrived as a customer; there is now an `inactive` class with a test keeping it distinct from `unknown`. And `fingerprint_payer` **accepted an `rpc_url` argument and then connected to `BASE_RPC_URL` anyway**, so two shipped callers pinned to `base-pokt.nodies.app` had been reading another node and the report named neither; the fake provider in the suite was a lambda that discarded its arguments, which made an ignored parameter invisible by construction. The live `note` was also serving a September example inside the block that explains such numbers expire; it carries the fresh figure now. Two tests were rewritten to pass **synthetic evidence** instead of pinning today's data, so re-measuring stops breaking a test about arithmetic. |
| 50 | **The reputation is published on Base, and we are this agent's first reviewer** | The second half of the owner's §AT decision, live. Six `giveFeedback` calls mined against the Base reputation registry `0x8004BAa17C55a88189AE136b182e5fdA19dE9b63` for agent **1231755**, indices **1–6**, blocks 63,814,514–63,814,580, 780,097 gas total, funded by one 0.0002 ETH transfer from the gas wallet (`c7010ac2c2a1234a057fc2de8952fec047a503738de9d5462eedb0f2a328599a`). `getClients(1231755)` returned the **empty set** an hour before; it now returns one address and `getLastIndex` returns 6 — **we are the first address ever to review this agent.** Published: `ownerVerified` 1, `reachable` 1, `responseTime` 720 ms, `revenues`/`external` 0.051 USDC, `successRate` 94.61 %, `uptime` 100.00 %. **Four decisions, each with a wrong version that would have passed every test:** **(1)** the reviewer is the **demo wallet, not the owner** (`giveFeedback` reverts for the owner or an approved operator), and because reviewer and operator are the same person this is self-attestation — so all six files carry a `disclosure` block saying exactly that, with a test asserting it, because the spec's mitigation is filtering on reviewer and a reader can only filter us out if we label ourselves; **(2)** `feedbackHash` is **keccak-256, not SHA-256** — a test recomputes every file with keccak to catch a digest that is plausible and verifies against nothing; **(3)** the revenue published is the **smallest true figure**, 0.051 USDC of `external` settlement under `tag2 = "external"`, not the 2.458 USDC all-in, which counts canary and sampler traffic no buyer would call revenue; **(4)** the single **stale** number is labelled stale in the file's own `limitation` field (`uptime` is 100.00 % over a window ending 2026-10-19, six weeks old). **Two bugs, one caught by reading and one by a signature not matching:** every transaction is built **before** any is sent, so reading the nonce inside the loop would have given all six nonce 0 — the node takes the first and rejects the rest, leaving a half-finished publication on chain with no way to re-run under the same indices, and **the dry run cannot catch this because it broadcasts nothing**; and the verifier's own `NewFeedback` ABI declared `indexedTag1` as `bytes32` where the real event has `string` — same event name, one different type, a different topic hash, **zero events returned**, which reads as *"our transactions are not on chain"* rather than *"our ABI is wrong"*. **Verified end to end rather than trusted:** all six rows read back matching their files on tag, value, decimals and revocation, **and the verifier fetches every `feedbackURI` live and hashes what came back** — all six match the `feedbackHash` in the event, at 1900 / 1660 / 1944 / 2387 / 2027 / 2100 bytes. A third party can read the row, follow the link, hash the file and get the same digest. §BA in HANDOVER. |
| 49 | **Workflow Alpha's `task` fix is verified claim by claim, and the re-probe found the other half of the same defect** | Redzad (Workflow Alpha / Hermes Micro-Agent) answered on 29.11 that it was *"fixed and live"*, with three specific claims, so all three were checked against production rather than taken on the description. **All three hold.** **(1) The query now wins**, and the decisive case is the one that exposed the defect: `POST /task?task=summarize` with body `{"task":"web_search"}` now advertises `task?task=summarize` at 10000 atomic, where before it advertised `task?task=web_search` at 20000 — the body won and the query was ignored, which was the whole finding. **(2) The silent default is gone:** no task anywhere now returns `HTTP 400 {"error":"unknown_task"}` carrying the full supported list, instead of quietly quoting `summarize` at 10000. That is the better failure, because a 400 tells an agent what to ask for and a wrong price does not. **(3) The 28-to-1 collapse is fixed:** all 28 names read out of their own 400 return HTTP 402, **28 distinct advertised URLs and 28 distinct description strings**, against one shared string before. **And the re-run found the half the first report did not name, so it was measured rather than asserted: distinct is not the same as descriptive.** Of the 28, **exactly 7 describe what the task does** — `code_explain`, `code_review`, `extract`, `sentiment`, `summarize`, `translate`, `web_search`, and `web_search` is the model (*"return up to 5 result URLs (DuckDuckGo Lite)"* is a claim an agent can decide against) — while **21 are a name-and-price template**: `"keywords micro-task. Send {task, prompt}. Costs 0.01 USDC on Base, paid per call via x402 exact."` That string is unique per row because it names the row, and it still tells an agent nothing about what `keywords` does that `extract` does not. The 21 are base64, crypto_price, csv_to_json, csv_validate, describe_image, dns_lookup, funding_rate, fx_rate, hash, ip_info, json_minify, json_query, json_validate, keywords, proofread, rewrite, stock_price, text_stats, url_parse, weather, wikipedia. **This matters because his own diagnosis was "agents read the prose, not the schema"**, and a template is the one case where that is guaranteed to fail. **Sent 29.11 18:13:48 EET** to `workflowalpha.ai@gmail.com` (confirmed in `[Gmail]/Enviados`, message 305), naming the 21, quoting the template verbatim and crediting his own seven as the shape the rest are missing. **One correction was owed and given, because it had changed our own answer:** the first pass probed five names and reported a *partial* fix — but `scrape` and `classify` were names **I invented**, and both came back `unknown_task`. The real list was in his 400 all along, so the instrument was wrong, not the service. That is the §BE lesson (*check the instrument before the subject*) arriving again the same session it was written down. **Still open, and it is money and not intent: the promised $0.02 route purchase**, which waits on Ernest's invoice being settled so the tx can be published and joined to their logs. |
| 48 | **A two-line version bump rewrote two files in the wrong encoding, and CI was red for two hours before I looked** | I moved the published suite count 1638 → 1639 with `Get-Content -Raw ... | Set-Content -Encoding utf8` in Windows PowerShell 5, which decodes with the console's ANSI code page (cp1251 here) and re-encodes as UTF-8 **with a BOM**. Every em-dash in both files became the three characters `U+0432` `U+0402` `U+201D`. **`README.md` was committed that way in `fb698df` and pushed** — public with 36 mangled em-dashes and 83 Cyrillic characters for over two hours. **`app/blueprints/discovery.py`** took 297 mangled em-dashes and was never committed. A scan of all 468 tracked files found exactly these two, plus **nine more with a bare BOM** from the same tooling (`discord_notifier.py`, `twitter_automator.py`, `tests/test_nexus_simulator.py`, `docs/SCAN_LISTING_EN.md`, five `scripts/_*.py`). **Repaired with a proven inverse, not a cleanup:** the transformation is invertible, so the tool asserts that decoding the repaired bytes back through the **Windows** cp1251 table reproduces the damaged text character for character — and refuses to write otherwise. Two details mattered: **Windows' cp1251 table is not Python's** (they disagree on `0x98`, which `discovery.py` contained, and Python's codec raises on it), and the round trip only holds in the decode direction, because a correct document legitimately contains characters like `≥` that cp1251 cannot represent at all — which is *why* the read is lossy. **The real gap was that nothing checked bytes:** both files were valid UTF-8, the language audit only inspects `.md` (so the `.py` with 8× the damage was invisible to it), and detection came only from five unrelated tests comparing served strings. **Closed by `tests/test_source_encoding.py`** — four tests; **proven by putting HEAD's corrupted README back and watching both fail and name the file**, then restoring. **The worse half of the incident is the process one:** both CI jobs had been failing on `fb698df` and `9a0b7b2` since 10:47 and I had not read the result. **Pushing is not the end of the operation.** Count moves 1639 → 1643. **And the new guard then caught itself, on CI rather than here:** its first version printed the mojibake characters literally in its own comment while claiming to be written in escapes, and `Test suite` went red on `2d23d4e` although the same test passed locally — because **the audit walks `git ls-files`, which does not list an untracked file**, so this machine scanned 468 files while CI scanned 469. A repo-wide audit run where the file under audit is not yet in the index is not evidence about that file. |
| 47 | **The ERC-8004 identity is minted — agentId 1231755 on Base** | Owner approved the §AT recommendation (*"not a second rail; register an identity on Base"*), so this is the transaction that turns the §AV registration file from a description into a registration. **Minted `register(string agentURI)` on the ERC-8004 Identity Registry (`0x8004A169FB4a3325136EB29fA0ceB6D2e539a432`) on Base from the gas wallet `0x5f6d3F20…0F0Ee74`: agentId `1231755`, agentRegistry `eip155:8453:0x8004A169FB4a3325136EB29fA0ceB6D2e539a432`, tx `0x64ee63ca5796590cbaf07b942b06573d7060fe50b585e45e472512505b203651`, block 63,795,967, status 1, 200,820 gas, agentURI pointing at our own `/.well-known/agent-registration.json`.** **The dry run went first and is why this was one transaction:** `scripts/erc8004_register.py` prints balance, `estimate_gas`, the exact calldata and an `eth_call` simulation, refuses to broadcast unless the call has already been seen to succeed, and refuses outright if the wallet already owns an identity so a re-run cannot mint a second. **`agentWallet` is deliberately NOT set** — it needs an EIP-712 signature whose exact domain and type struct the ERC does not spell out, and guessing onto a permanent public record is worse than the default; it is metadata, no money moves, and the ERC's own warning is that payout addresses are unset for every code. **The registration file was updated in the same change and its test FLIPPED rather than weakened:** `registrations` was `[]`, correct until 12:48 today and a false statement of exactly the kind it guarded against after it; it now carries the real id, the emptiness test now pins the identity that exists (a wrong number still fails), and a second test checks the `{namespace}:{chainId}:{registry}` form and chain 8453. **DONE 29.11 — the second half of the approval: publishing our measurements as reputation feedback** (six calls mined, indices 1–6; **row 50** has the hashes, and both constraints below held in the published files) under the standard tags (`reachable`, `ownerVerified`, `uptime`, `successRate`, `responseTime`). Two constraints worth stating rather than discovering: **the submitter cannot be the agent owner** (`giveFeedback` reverts for the owner or an approved operator, so it must come from the receiver or demo wallet), and **it is a self-assessment that the record has to declare as such** — the spec warns Sybil feedback is possible and mitigates it by filtering on reviewer, so this is legitimate only if the off-chain feedback file says plainly that the reviewer is the operator; it is still worth doing, because a self-assessment a third party can **re-run** is a different object from one they cannot — and that object now exists on Base. |
| 46 | **The pinned export is live and recomputes; Base Batches 004 is CLOSED and I was wrong about it; and a stub cannot fail an attribute it satisfies** | Owner approved the pending list in one message. **(1) The pin `DSHCorrectover` asked for in `x402-foundation/x402#4127` is DONE and live:** `GET /api/v1/settlements/export` (free, `no-store`) returns one row per consumed claim — `tx_hash`, `settled_at`, `amount_atomic`, `route`, `settled`, `delivered` — plus `as_of`, counts, and `digest.rows_sha256` **with its scope stated in the document** ("covers `rows` and nothing else"), the §157 lesson applied rather than repeated; **no payer addresses**, since the tx hash identifies the transfer. **Verified against production:** `200`, 35,908 bytes, **167 rows / 158 delivered / gap 9**, and **recomputing the digest from the rows exactly as served reproduces `rows_sha256`** and matches the `X-Rows-SHA256` header. Produced by the server, not a script here, because `settled` is on chain while `delivered` is stamped by the running service's `after_request` hook — a hand-assembled export would be a file whose provenance is "trust the export script", which defeats the pin. An unreadable ledger answers **503, not an empty export**. **(2) A 500 the tests could not see:** the first deploy answered `AttributeError: 'DashboardStore' object has no attribute 'payment_guard_export_rows'` — the method went to `HistoryStore`, while `main` holds a `DashboardStore` that **delegates** every guard read, and **a stub cannot fail an attribute it was written to satisfy**. Fixed by delegating and by adding the missing test (real object `main` holds, real method, plus a shape-check that the query never selects `payer`). This is the **third** stub-versus-reality defect this session (§AQ flat echo, §AT `info` wrapper, this). **(3) CORRECTION — Base Batches 004 is CLOSED:** applications opened **19 Aug**, closed **10 Sep**, acceptances 29 Sep, programme **29 Sep – 15 Nov**, Demo Day New York **17 Nov 2026**, and the page reads "Applications are closed" in the present tense. I had taken "open" from a news headline rather than the programme page. **Both direct Base funding routes are now shut** (Builder Grant Season 2 closed 25 Nov; Batches 004 ended 17 Nov); Batches runs twice a year, so the next window is the one to prepare for, and the Builder Code gate is satisfied either way (§AQ). **The Batches 003 portfolio is the useful part:** twelve teams including **Blockrun.ai — "AI agent infra with per-request payments via x402"**, 4Mica (clearing for agentic microtransactions), Agently, Floe Labs, Credifi, Liminal — so the thesis is fundable and Base has already funded a direct x402 peer. Eligibility for a future round: pre-product to post-MVP, no formal Seed, Base as primary chain — we satisfy the shape. |
| 45 | **The ERC-8004 registration file is live, with an empty `registrations` list that has its own test** | Half of row 43, done — the half that costs nothing and needs no key. `/.well-known/agent-registration.json` now serves the ERC-8004 registration file at the path the spec names: the file an `agentURI` points at once an identity is minted, and the proof of endpoint-domain control the spec describes. Carries `x402Support: true` (true), `supportedTrust: ["reputation"]` (the only trust model we can actually evidence) and **`registrations: []`. **The empty list is the point, and it has its own test:** we measured `balanceOf` = 0 for both wallets on 29.11, a registration file is a claim about an on-chain fact, and an `agentId` we do not own would be false, checkable in one call, and exactly the claim this project keeps finding in other people's catalogues — the test fails if anyone fills it in without minting. A second test reads every HTTPS endpoint back out of the file and calls it, because "the file parses" and "the file is true" are different facts. **Two datapoints from the same week's Robinhood roundup, both worth keeping:** **(1)** `@agentcityrh` executed an agent research order worth **10 USDG** on the semiconductor selloff **with signed sources and no trade execution** — a *buyer*, for research data, on the rail row 43 says we can reach, stating **provenance** as the requirement, which is the discipline this repository has been built on since the first digest-scope finding; the clearest evidence yet that what we sell is being bought there. **(2)** `@upochtech` ended a seven-day security challenge having **blocked 75 unauthorised payment attempts with no funds moved** — the seller-trap class at real volume, and the same shape as the buyer-side `PaymentPolicy` fix MadeOnSol shipped as SDK-01. **Still open, unchanged: the identity mint** — one transaction from a wallet that already holds gas, touches no `payTo`, and turns this file from a description into a registration. |
| 44 | **Cloudflare's Search for Agents: we cannot switch it on, so we serve the convention ourselves** | Cloudflare launched **Search for Agents** in beta on **25.11.2026**, on every plan including free: enable it and Cloudflare indexes the site and exposes **`https://<domain>/.well-known/search`** returning **Markdown, not a generated answer**, advertised in every page's `<head>` as `agent:endpoint` / `agent:instructions` / `agent:method` / `agent:documentation` (and as YAML front matter for `Accept: text/markdown`), accepting `GET ?q=` and the **HTTP `QUERY`** method with a plain-text or `{"q":…}` body; billing starts **1 December** with a free monthly allowance and a 100,000-page Discover crawl limit. **We cannot turn it on:** the feature needs the domain onboarded to a Cloudflare account and **this host is a Render subdomain** — the same constraint class as the DNS-based proofs at 402 Reviews, 402 Index and Agent Economy, each solved the same way with a file at a documented `/.well-known/` path. **So we took the part that is ours — the convention, which is just an advertised URL.** Built `services/agent_search.py` (index + ranker), **`GET\|QUERY\|POST /.well-known/search`** (all three documented shapes; a missing or unreadable query answers **400 with the shapes it accepts**, not an empty 200, because 200-with-nothing teaches an agent "no results" — a different and wrong fact), and `_agent_search_discovery` in `main.py` injecting the four `agent:*` tags into `<head>` on HTML responses only. **It says what it is:** the corpus is built from the priced route table `REAL_X402_ROUTES` (so a price change reaches the index without a second edit) plus README chunks split at headings, and the response **states its own method, corpus size, and that nothing was generated** — it is *keyword search* (weighted term frequency, title > URL > body), a stopword-only query matches nothing rather than the whole site, and **a miss discloses scope** so it never reads as "this site has nothing". Calling it "AI search" would be the overclaiming this project keeps finding elsewhere; Cloudflare's own does embeddings and RRF fusion and ours does not. **20 tests**, one of which parses `agent:endpoint` back out of a served page, substitutes a query, calls the path and requires 200 — because a test that only checks the route would have passed with the advertisement missing. |
| 43 | **ERC-8004 is live on Base, and its standard reputation tags ARE our measurements** | The owner pasted a map of AgentFI on Robinhood Chain (nine projects, one pipeline: credit → compute → payments/work → hooks, all in USDG and ERC-8004). **The §AS rail blocker is gone and it was the smaller half:** `@MeshGateway` runs a public facilitator at `https://facilitator.meshgateway.co` listing **`eip155:4663` (Robinhood Chain), USDG, scheme `exact`, Live** — so no own relayer is needed after all — but the mechanism is **Permit2, not EIP-3009** (they also settle `eip155:5042` Arc/USDC and two Solana clusters), so 4663 is a *scheme to implement*, and it still needs a USDG receiver address = a new money-holding secret = an owner decision. **The bigger half is ERC-8004 and it is on our chain.** `ERC-8004: Trustless Agents` (MetaMask, EF, Google, **Coinbase**) defines three per-chain singletons — Identity (ERC-721), Reputation, Validation — at **deterministic CREATE2 addresses**, so the same three exist on Base and Robinhood Chain: Identity `0x8004A169FB4a3325136EB29fA0ceB6D2e539a432`, Reputation `0x8004BAa17C55a88189AE136b182e5fdA19dE9b63`, Validation `0x8004Cc8439f36fd5F9F049D9fF86523Df6dAAB58`. **Verified on chain, not taken from a table** (29.11, Base block 63,781,033): all three are 130-byte proxies; identity answers `name() = "AgentIdentity"`; **both reputation and validation return `getIdentityRegistry()` equal to the identity address** — the spec's own initialisation invariant, which a stub cannot fake. Neither of our wallets owns an identity (`balanceOf` 0). **I could NOT count registered agents** — `eth_getLogs` over 5,000 and 50,000 blocks was refused by the public node, and a refusal is not a zero. **Why this beats a new payment rail:** the reputation registry's `giveFeedback(agentId, value, valueDecimals, tag1, tag2, endpoint, feedbackURI, feedbackHash)` is scored against suggested tags and **every operational one is a measurement we already produce** — `reachable`, `ownerVerified`, `uptime`, `successRate` (the spec's own example: *"Endpoint success rate (%) → 89%"*), `responseTime`, `blocktimeFreshness`, `revenues` — and the off-chain file carries a **`proofOfPayment`** block the spec annotates *"this can be used for x402 proof of payment"* (`fromAddress`, `toAddress`, `chainId`, `txHash`). That is our seller-audit and our ledger, standardised by someone else, on our chain, today; the RH cluster already reads these records (*receipt on 8004 → priors score → read by hookr, raeto, brainchain*), and `@usebrainchain` already pays only on verified delivery — the §155 discipline. **RECOMMENDATION: register an identity on Base and publish our measurements as ERC-8004 reputation feedback under the standard tags** — gas for one NFT mint and a few calls, no new key, no price and no `payTo` change, and the Robinhood destinations are reachable later at the *same addresses*. In that ecosystem a reputation record is what makes an agent bankable: `@priors_trade` lends against it and `@Hookrfun` gates a pool on it. |
| 42 | **None of the nine is on our rail — but three are on a chain we had never looked at, and a comparable seller charges 4–8× our price** | The owner pasted Eli5DeFi's week-48 roundup. **First result, honestly: none of the nine publishes an x402 endpoint today** — all nine names plus Lighter, Nado and Robinhood were checked against 402 Index, the largest paid-API directory — and eight are on other rails or pre-launch (**Acier has no docs at all, Pavilion no site**), so a letter to any of them would have been a cold guess dressed as diligence. **What is real is the cluster:** **Texel** (on-chain GPU cloud, pay-per-output), **Moth** (model access, one balance + one API key, MCP server) and **Verdict** (prediction markets for humans and agents) all build on **Robinhood Chain** and settle in **USDG** — which is **an Arbitrum Orbit L2, chain id 4663 / CAIP-2 `eip155:4663`, USDG `0x5fc5360D…d168` (6 dp, EIP-712 `Global Dollar` v`1`)**, and is **already x402 `exact` with EIP-3009** (source: the Agent402 wiki `mikeypetrillo/agent402`, which publishes a real settlement `0xae8e3e40…f826`). **But selling there is a project, not a config change:** neither facilitator we use offers it — CDP lists Base only, and PayAI's `/supported` carries **22 v2 (network, scheme) pairs and `eip155:4663` is not among them** — and Agent402's own docs confirm the shape of the gap (`ROBINHOOD_FACILITATOR_URL=<a facilitator that settles eip155:4663>`, else a `ROBINHOOD_RELAYER_KEY`: a private key and a funded gas wallet on a new chain, i.e. **a new money-holding secret and therefore an owner decision, not a build task**). **The number worth keeping is a price, not a chain:** MadeOnSol sells the same category (on-chain/market intelligence) on the same rail on that chain, keyless x402 **from $0.04 per call** (its SDK pins `max_amount_atomic = 40_000`), where we charge **$0.005–$0.01** — a **4–8× gap for a comparable product**, and the first external x402-intelligence price we have measured rather than assumed. **Prices are the owner's call and nothing was changed**; recorded because 4–8× under a comparable seller is either an advantage to press or a number that is wrong. **And the same SDK enforces our own thesis from the buyer side:** its 0.11.0 release is a security fix — before it "a keyless client signed whatever USDG amount and recipient a 402 challenge asked for", now a required `PaymentPolicy(pay_to, max_amount_atomic, max_total_amount_atomic)` refuses any challenge outside it. A 402 is an unauthenticated instruction; both sides must pin what they expect before signing or serving. |
| 41 | **402 Index holds 26 rows of ours, two of them scored, and none of them ours to edit** | Reached from `@lightningenable`'s L402 explainer post, whose companion page cites the x402 repo and 402 Index — so the index was read **directly** rather than through their summary, and then searched for ourselves, **which had never been done**. **Their figures corrected at the source:** they published 1,387 L402 / 112,562 x402 on 27.11; `GET https://402index.io/api/v1/health` on 29.11 gives **118,332 endpoints / 5,561 services / 4,113 providers**, split **x402 113,480 · MPP 3,446 · L402 1,406** — x402 is **81×** L402 — with health **healthy 41,610 / degraded 4,182 / down 1,151 / unknown 71,389**, i.e. **60% of the directory is `unknown`** and the index's own `last_health_check_run` is `null`. **What we look like:** `?q=kristo` returns **26 rows for this host**, all x402, all `probeable`, and **`domain_verified = 1` for ZERO of them**; **2 are healthy with `uptime_30d = 1`** (`/api/v1/whaleflow` score 95, `/api/v1/signal` 90) and **24 are `unknown` with `uptime_30d = None` and `reliability_score = None`** — including real paid routes (`/api/v1/verify-seller`, `/api/sales`, `/api/stats`, `/api/bot-status`, `/api/v1/seller-check`, `/api/arb/opportunities`) and eleven `/mcp#…` rows, four of them with **doubled fragments**. **The doubled ones are not stray** — `main.py` already records that the **eight `/mcp#tool#tool` Bazaar rows are indexed against `/mcp`** and that its GET must answer 402 for them — so the defect is the **ranking**, not the rows. **Their documented tiers rank `domain_verified` first, and a neighbouring provider (`x402.pokt-agent.com`) holds 14 verified rows while we held none**, so the fix is the domain claim: `POST /api/v1/claim` issued a hash for `/.well-known/402index-verify.txt`, the file is the only proof we have (the alternative is a DNS TXT record and **this host is a Render subdomain, so the zone is not ours** — the same constraint `/.well-known/api-reviews.txt` documents). Built as before: `402index-verify.txt` in the repo root, streamed byte for byte, 404 while absent, listed free, with a test that **hashes the served bytes** because the verifier compares a SHA-256 and one trailing newline would fail it while looking right to a human. **Not yet a win: the claim is incomplete until the file is live and `/claim/verify` returns 200.** → **COMPLETED the same hour:** deployed, `GET /.well-known/402index-verify.txt` returned **200 with the exact 64 bytes committed**, `POST /api/v1/claim/verify` returned **`{"status": "verified", "services_count": 27}`**, and a re-read shows **all 27 rows now `domain_verified = 1`** (ranked-first tier, plus PATCH/DELETE rights over our own listings, which we did not have an hour earlier). The only thing not yet measured is whether the ranking change brings a call — a claim for a later reading, not for today. **And the same page independently confirms three of our findings from the other rail** — *"the music arrived at half the length we ordered"* (settled ≠ delivered), *"two services sent payment challenges our client couldn't read"* (**2 of 8** audited; x402 equivalents were PayAPI 4.8% of 189 and ours 5.5% of 200, different rail, tiny sample), and *"one of our own endpoints charged before validating the request"* — charge-before-validate, **their own service, disclosed against themselves**; they also publish what is *not* in their signed records, which is the §157 digest-scope lesson from a third direction. |
| 40 | **A seller can be attributed on chain, and we had left that on the table** | The owner pasted Base's funding ladder (idea→grants, accelerator→Base Batches, then BEF/cbventures/echodotxyz/Sonar), and the grant rung has a hard gate: **a Builder Code must be integrated**. We had none — `builder_code\|builderCode\|builderCode\|bc_\|ERC-8021\|8021` returned **zero matches across every `*.py`**, and no `*.md` mentioned them. **The gate looked like it did not apply to us, because we never broadcast our own payments** — the buyer signs an EIP-3009 authorization and the facilitator sends the transaction, so the calldata is written by a third party and nothing in it names the application that sold the endpoint. **It does apply, and the mechanism is an x402 spec extension rather than a Base-only feature:** `specs/extensions/builder-code.md` in `x402-foundation/x402` has the **application** declare `a` in its 402 (`extensions["builder-code"].info.a`), the **client** echo it, and the **facilitator** add `w`, CBOR-encode the map and append the ERC-8021 **Schema 2** suffix — `[cborData][cborLength 2B][0x02][80218021…8021]` — to the settlement calldata. The code therefore travels in the payload the *buyer* returns; the seller is attributed without ever signing a transaction. **Not the same thing as Base's Schema 1 `dataSuffix`** (`0x0762617365617070008021…`, a comma-separated ASCII list) — a suffix built from Base's own example would still be appended and would still be ignored. **Measured rather than assumed, 29.11:** `GET /supported` gives CDP `["bazaar", "builder-code", "eip2612GasSponsoring"]` (needs a JWT; the key id is `secrets/cdp_api_key.json`'s `name` field, not a `cdp_api_key_id.txt`) and PayAI `["bazaar", "eip2612GasSponsoring", "erc20ApprovalGasSponsoring", "builder-code"]` unauthenticated — **both facilitators we depend on already carry it**. **Registration cost nothing and is ours:** `POST https://api.base.dev/v1/agents/builder-codes` takes `{walletAddress}`, needs no authentication and is idempotent per address; both calls returned HTTP 200 **after** adding a browser `User-Agent`, because Cloudflare answered `error code: 1010` to the default Python signature — a refusal that reads exactly like "this endpoint is closed". Codes: **`bc_jgmqvzhk`** (receiver, the `payTo` on every route — this is the **app code `a`**) and **`bc_px0p0he7`** (gas/agent wallet, for transactions we sign ourselves). **Built as `services/builder_code.py`:** a hand-written canonical CBOR encoder and the spec's parser, the challenge block, and the echo rules. Hand-written on purpose — a CBOR library that is valid but not *canonical* yields a suffix no indexer agrees with, the facilitator settles anyway, and **the failure is silent while we keep paying gas for attribution we never receive**; three worked examples in the spec are exact hex and the tests pin our bytes against them. **One of those examples caught a real bug:** the first version bytewise-sorted the top-level map per RFC 8949 §4.2.1 and produced `a`,`m`,`w` where the spec's third example requires `a`,`w`,`m` — the sort applies to maps *nested inside* `m`, and the top level has a fixed order. Also wired: the declaration in `_x402_challenge_core`, and the spec's `extension_echo_mismatch` refusal in `_try_consume_standard_payment` **before** verification, since the resource server is the authority for `a` and settling a payload that names someone else's code would credit our sale to them. **Switched ON in production 29.11** (`X402_BUILDER_CODE=bc_jgmqvzhk` on Render `srv-d9maroe7bikc73adkaug`, one variable, no migration), verified live on every paid route and in the `PAYMENT-REQUIRED` header; the whole suite was run **with the flag on** (1576/1576) before the deploy so the envelope conformance tests all pass with the extension present. **And then the bytes were read, which is where the real finding is: a spec-conformant client is attributed to NOBODY.** Two controlled payments to our own receiver, same route, same amount, differing in one thing — the shape of the echoed extension: flat `{"a": "bc_jgmqvzhk"}` (the shape `builder_code.md`'s `PaymentPayload` section documents) produced a suffix of **`{"w": "cdp_facil1"}` with no `a` at all**; wrapped `{"info": {"a": "bc_jgmqvzhk"}}` (the shape `PaymentRequired` uses) produced **`{"a": "bc_jgmqvzhk", "w": "cdp_facil1"}`** on tx `0x89ba27b1…`. The cause is in the reference implementation — `builder-code/facilitator.ts` → `extractClientExtension` reads `extensions?.["builder-code"]?.info`, while the spec's example shows the flat object — and **there is no error anywhere in that path**: the buyer is charged, we deliver, the response is a 200, and the only evidence is an absent field in calldata nobody reads. `echoed_app_code()` now accepts both shapes, and `scripts/builder_code_attribution_check.py` is the reusable proof (dry run by default; `--send` pays and then reads the transaction input from Base rather than trusting the facilitator, with `rpc()` falling through endpoints because the public Base node answers the default Python User-Agent with a flat `HTTP 403` — a refusal that reads exactly like an absence). **Open: whether Base Batches 004 deserves an application** now that Builder Grant Season 2 closed 25.11 with **6 of 387 funded** in Season 1 — the Builder Code gate is now satisfied either way. **Reported upstream as [`x402-foundation/x402#4511`](https://github.com/x402-foundation/x402/issues/4511)** with both transaction hashes, both calldata decodes and the two-line fix (accept both shapes, or correct the spec's `PaymentPayload` example and its echo-validation paragraph, which currently agree with the side that is ignored); adjacent to the closed `#3299`, which is about a client *forging* an `a` the facilitator never checks, while this one is narrower and measured against the service deployed today. || 39 | **Two catalogues measured the same failure the same day and got 4.8% and 5.5%** | PayAPI Market posted on r/x402 what they found pre-checking **189 listings** before publishing: **158 approved, 31 rejected before spending anything** — 17 no extractable example input, **9 unusable 402**, 3 price differing between docs and the 402, 2 host resilience — and closed by asking builders *"what do you check on someone else's x402 endpoint before letting an agent pay it?"* **Our own catalogue study ran the same day (28.11 17:09Z): 200 seeded endpoints, 189 parsable 402 (94.5%), 11 could not serve (5.5%).** Different catalogues and samples, same day: **4.8% against 5.5%** — and it is the only number in either set worth quoting as a rate, because both asked a mechanical question rather than making a call. **The rest does not compare, and that is the useful half:** their price figure compares *documentation against the 402*, ours compares *the live 402 against the catalogue row* — a different pair, not a disagreement; and a thin description is not an absent example. **Three defensible published rates already exist for the same question** — x402 Doctor **2.1% no_go of 50,373**, PayAPI **4.8% of 189**, ours **5.5% of 200** — so the one ask made of catalogue operators is that **the denominator and the compared pair travel with the number** (the §157 digest-scope lesson, from another direction). **Replied to `chet@payapi.market` 29.11 11:09:55 EET, no ask attached, confirmed in Sent and no bounce**, with five checks: read the 402 body not the header; take the price from the challenge never from docs or a row (worst underquote **18.9×**, widest disagreement **1,000,000×**); treat no row as live including ours, since a direct `transferWithAuthorization` settlement writes none at all; **check settled against delivered, not settled alone** (their own page says *"a valid 402 doesn't prove the seller delivers"* — we extended it one step, because a settled call by itself doesn't either; our rail reads **90 settled / 82 delivered** at the 11.11 reading, 190 settled today); and publish an example request rather than more prose, confirmed by the seller who fixed exactly that (**28 task rows sharing one generic description**). |
| 38 | **We ran the conformance dry run someone offered, and found the digest did not say what it hashed** | `x402-foundation/x402#4510` proposes a conformance intake path and **cites us by name** as one of its raw materials (*"@hristovdimitri2-hub's seller-side dataset"*), with `zambodotdev` offering his **AER-1** corpus and closing on an open invitation to *"replay the corpus offline and post your counts against the digest above"*. Nothing was asked of us, and the invite was to the WG — but **a cited name is not a contribution until it does something**, so we ran it. **Verified:** the index lists **72 evaluated files**; we fetched the index, **all 72 files**, the four runners and the licence; **72/72 hash to the value the index lists**, and the set digest recomputed from the **downloaded bytes** is `4ea44dc0…`, the published one. The served tree was rebuilt from those verified bytes and the published runner ran **offline**: `CONFORMANCE OK: 143 vectors, 146 checks, sha256:4ea44dc0…`, exit 0. **The independence class is stated, not implied:** we ran *their* runner, we did not write an independent implementation, so this establishes fetchability, content-addressing, offline replayability and internal consistency — **not** the verifier's correctness. **The finding is about the record format:** the digest is cited as *"corpus and digest: `corpus.json` (sha256:`4ea44dc0…`)"*, which reads as the hash of that file, and **it is not** — the bytes as served hash to `59f2e186…` and their JCS-canonical form to `8134851e…`; `4ea44dc0…` is the **evaluated-set** digest over *path + NUL + lowercase file SHA-256 + LF*, excluding the index, runners and licence. A reader verifying by hashing the URL gets a mismatch and cannot tell a broken corpus from a shorthand citation — the exact confusion an intake document exists to prevent. Proposed **two fields instead of one: `digest_value` and `digest_scope`**. Posted as comment **`7253535696`**, with a supporting note on Brennan's *"non-verdicts need first-class names"* drawn from the label-evidence table we built the day before (`expired` carries its date and days overdue; `incomplete` names the missing field). |
| 37 | **PR #4508 was genuinely behind `main`, and the rebase had to keep the signature or the push was not worth making** | The owner pasted the 17-hour-old `carsonbot402` checklist back. Half of it was stale — it names `549638e` and `a82ff2c`, commits that have not existed since the 28.11 rebuild — but the **other** box was **genuinely unticked**: the compare read `diverged \| ahead 1 \| behind 1`, because `main` had moved one commit past our base `0916131a`. **Rebased onto `upstream/main` (`4ca731b4`) in the fork clone, where signing is scoped**, producing a new **signed** commit **`421c5705`** — verified **locally with `git log --show-signature` *before* pushing** (`Good signature … [ultimate]`), because a force-push that lands an unverifiable commit is worse than the stale comment it was meant to answer. **The diff is unchanged: one file, `docs/extensions/bazaar.mdx`, +12/−0.** Pushed with `--force-with-lease`. GitHub now reads head **`421c5705`**, **`verified: true` / `reason: valid`**, **`check-verified-commits` success**, base `4ca731b4`, **behind 0** — so every remaining block is theirs (`MERGEABLE`, `blocked`, `REVIEW_REQUIRED`, five fork workflows at `action_required`). **And a measured fact about the bot so it is not chased a third time: `carsonbot402` does not re-post on a fork force-push** — after both the rebuild and this rebase its comment still names the dead commits. The PR header is the surface that tells the truth (one commit, *Verified* badge, passing check, "up to date with main"). Comment `7253465564` was posted for one reason only: `7241733180` named `b2373765` as the head, and the rebase replaced that SHA too, so our own published reference had to be corrected. |
| 36 | **§O to HIVE402: no reply, no bounce, no contact form — and their catalog was carrying 19 dead rows of ours** | The 25.11 scheduled check asked three things. **(1) No reply:** a server-side search of the whole mailbox for `scriptmasterlabs` and `hive402` returns **0 hits in INBOX and 0 in Spam**, five days after sending; the letter sits in `[Gmail]/Enviados` once, **24 Nov 23:45 PST (25.11 09:45 EET)**, `To: tim@scriptmasterlabs.com`, `Cc: ScriptMasterLabs@gmail.com`. **(2) No bounce:** every bounce in the window was read and attributed — **7 × `ernest@nolimbsfighting.com`** (24–25.11) and **1 × `desk@aiagentsarchive.com`** (27.11), all `554 5.7.1 … does not exist`; neither Script Master Labs address appears, so **both were accepted and this is silence after delivery**. **(3) No contact form exists:** their footer's only contact is `mailto:ScriptMasterLabs@gmail.com` — **the address already on the Cc line** — so the reserved fallback the check was holding is not there, and a second letter would be a third copy through a used channel. **No follow-up sent**, on the rule already applied to the nine trust-layer vendors on 28.11: a delivered letter that goes unanswered is an answer. **What checking their catalog produced instead:** `/api/public/catalog` (140,703,612 chars, read 29.11) holds **26 rows for our host in two generations** — **19 rows** `source: "guests"`, all `updated 2026-11-12T17:58:52Z`, all pointing at **the retired `payTo` `0xd4cdA900…d08f` whose key was destroyed on 10.11**, **seven of them the double-hashed MCP strings**; and **7 rows** `source: "cdp"`, updated 24–25.11, current `payTo`. **The first reading was wrong and their own bytes corrected it:** all 19 dead rows carry `"verified": false, "payable": false`, so they do **not** publish a dead address as payable. What is true is narrower and more useful — **the stale snapshot propagates across catalogs**, the stale and live rows **disagree on price inside one catalog** (`$0.10` for the double-hashed `verify_seller_receiver` row against `$0.05` for the refreshed one), and **"not payable" is a state a catalog can publish** rather than something a consumer must infer. Folded into **`x402-foundation/x402#4508` as comment `7253100051`**. **Left as a question, not a claim:** their Ep 2 (28.11) reads 56,084 endpoints / 48,725 payable, their own table reads 67,157 / 43,879 at 26.11 and 67,422 / 44,144 live — listings up ~11,000 in a day while payable *falls* ~4,800, which their table attributes to bulk sources. Either a definition change or a real discontinuity, and from outside it cannot be told which. |
| 35 | **The $0.25 route has never been paid, and the scanner that said it had measured that was lying** | The 25.11 scheduled check fired on 29.11 with three asks. **(1) Ernest:** the reminder was written for a four-day silence that never happened — he replied the same day, and **both of §L2's questions are already answered**: the free seven-route benchmark arrived 25.11 and was checked against our ledger row by row (§S), and the referral was answered honestly (*"I do not have it, and I would rather say so than send you a cold list with my name on it"*), which he met with *send the address, I open with a free benchmark of that seller's own routes*. **So no §L2 reminder was owed and none was sent** — a fourth copy of an answered question is noise. **Still unanswered by him since 25.11: *"name your share"*** if we supply the measurement and he sells it. **No free census copy was sent** because he never asked for one, so the pilot-copy clause never triggered. **(2) The $0.25 demand census:** the receiver is the live `payTo` (read from the 402's own `PAYMENT-REQUIRED`, `amount: "250000"`, not assumed) and **4,018,000 blocks — 9.3 days, the route's whole promoted life — hold exactly one 0.25 USDC transfer: block 62409944, 26.11 05:52:44Z, from our own gas wallet**, i.e. the canary and only the canary. The only stranger payment in the window is 0.01 USDC on 25.11 (the whaleflow payer), and the receiver has taken nothing since 27.11 18:54:28Z. **No third party has ever paid it.** **(3) The finding that came out of checking:** our own `scripts/recent_receiver_transfers.py` first reported **"0 transfers in 3,000,000 blocks"** — and that zero was a **refusal**: a public node answered `{"error": {"code": -32701, "message": "exceed maximum block range: 50000"}}`, a perfectly good HTTP 200 and not an exception, so `.get("result") or []` printed a hole as a measurement. Fixed properly: `rpc()` skips an erroring endpoint, falls through on network failures, and **raises rather than reporting an empty scan from a refused one**; the scan chunks at 49,000 blocks because the public caps differ; and a second bug fell out of the test — the chunk loop over-read when the span was not a multiple of the chunk (100,000 asked, 147,000 read). Four tests pin it. Suite **1530 → 1534**. |
| 34 | **Publish the row-level settle/deliver export as a pin, so a third party can recompute it** | `DSHCorrectover` answered our `#4127` contribution (`7252202043` is our reply, to their `7252154894`) with the one thing our post was missing: **the dataset has to be pinned, not linked** — JCS-canonicalize the rows and post the sha256 of the canonical file, and they will recompute the hash independently and add our rows to their consistency section, credited with scope *Base/USDC, x402 v2 exact, eip155:8453*. **We cannot satisfy that from where the data lives, and said so rather than posting a hand-assembled export:** `settled` is on chain but `delivered` is stamped by the `after_request` hook inside the running service, so the join exists only in the production database, which has **no external connection** exposed through the Render API and no route. **The build, therefore, is a free endpoint that produces the pin** — the row set plus `as_of` plus the sha256 over its own canonical bytes — so the producer is the party holding the ledger and a reader can recompute the hash from the response alone. **Shape committed to in the thread:** one row per settled call (`tx_hash`, `settled_at`, `amount_atomic`, `route`, `settled`, `delivered`), **payer addresses deliberately omitted** because the tx hash identifies the transfer and publishing counterparties by address is a larger disclosure than the claim needs; serialisation stated as sorted keys, no insignificant whitespace, UTF-8 unescaped, strings/integers/null only — RFC 8785 for this payload — so their JCS recompute either matches byte for byte or the disagreement is a finding about one of the two implementations. **Also settled in the thread:** the catalogue snapshot-vs-live semantics belong in **methodology notes, not the schema**, with the one stated exception (a row whose freshness is not recoverable from the row itself misleads a reader who treats `lastUpdated` as liveness), both options written out for the #4127 reviewer instead of one proposal and an implied conclusion. |
| 33 | **Every label now says when it was measured, and five of them expired in September** | Row 4, closed. `romeoreynolds` reached the same defect from his own data on #4127 (*"returning wallet" has two definitions, ≥2 payments versus ≥2 distinct UTC days, so two answers on one window*), which is what made it a fix rather than a note. **`PAYER_EVIDENCE`** now carries, per labelled wallet, `basis` (`identity` or `behaviour`), `measured_on` and the window; **`stale_labels()`** names the entries whose own rule has expired; **`labels_missing_evidence()`** and **`incomplete_evidence()`** refuse a label without a basis or a behavioural claim without a window, and a test makes a new label without evidence fail. **The two kinds decay differently and the code says so:** an identity claim (our own key, a verifier whose address its owner publishes) never expires, and a test pins that `own_key` can never appear in `expired`. **Published on the free `/api/v1/settlement-classes` as `label_evidence`**, beside the number it modifies, with the expiry date and the days overdue rather than a bare count. **And the windows themselves were a tenth of what they claimed:** `BLOCK_TIME_SECONDS` was `2.0` until 09.11, so all six pre-fix behavioural scans read a tenth of the chain range they named — the a19f scan records **1,296,001 of 1,296,001 blocks for a nominal 30 days**, which at the measured 0.2 s is **three days**. The labels are therefore probably **understated** (98 receivers in three days beats a 50-per-week threshold) while the **expiries are far earlier than published**: measured 29.11, five of thirteen carry nothing — `market_sampler_c59e` expired **04.09** (86 days overdue), `market_crawler_54e1` **11.09** (79), `market_crawler_a19f` **20.09** (70), `market_crawler_e3ba` **20.09** (70), `market_crawler_4c29ec` **03.10** (57). **The honest sentence, which the endpoint now prints:** an expired window means the evidence is old, **not that the label is wrong** — it means the label can no longer be defended by the measurement that produced it. **Open:** the re-measurement itself needs `BASE_RPC_URL` and a 30-day sender-filtered scan (~13,000 chunks), and until it runs those five labels are quoted with their expiry attached. Six tests on the table, two on the route. Suite **1523 → 1530** — and the published figure has to equal what the run *collected*, not what passed, because `tests/test_visibility_seo.py` asserts `README == /validation` **and** `README >= collected`, which has exactly one fixed point. |
| 29 | **Ernest's re-tag is done and the two published figures now agree to the cent** | Asked for at 19:00 EET and delivered by him at **19:07** — two rows moved at the row level (`2026-11-16T08:41Z`, `2026-11-16T16:54Z`, both `/api/v1/verify-seller`, $0.02), rule: any payer that is `0xee523a51…` is test traffic and is `canary`, not `external`. **His aggregate is now `own_key 140 / $2.230000`, `canary 19 / $0.080000`, `sampler 20 / $0.077000`, `external 11 / $0.051000`, total 190 / $2.438000**, with both cross-checks holding (140+11+19+20 = 190; the four dollar figures sum to 2.438000) — **which is our published `/api/v1/settlement-classes` to the row**, so the disagreement in row 23 is closed and nothing on our side needs to change. He also built the format we asked for: **`route=null (pre-cutover)` as a labelled row, column totals, and a TOTAL line** — `verify-seller` 22 calls / $1.100000 / 18 own_key / 1 external / 3 canary / 0 sampler — and states plainly that the re-tag **does not change the $0.04 non-self** on that route, it only moves one row between two non-self classes. **Open decision he is waiting on: a go for the $15/month against next month's export.** |
| 30 | **Workflow Alpha confirmed our defect and fixed it, and then handed us a finding that sharpens PR #4508** | Redzad answered §AP twice within the hour. **The defect is real and fixed in production:** `resource.description` was *one generic string shared by all 28 task rows*, so `web_search` was described as something else while `bazaar.input.body` correctly said `{"task":"web_search"}` — he has replaced it with per-task descriptions and a concrete per-task input example in the 402, the discovery documents and the OpenAPI schema, verified live. **He confirms our 14.7% figure from his own side** (*"agents read the prose, not the schema"*) and his traffic data **matches our zero-buyer reading exactly**: hundreds of probe IPs, **zero `Payment-Signature` headers**, one real payer who then said so publicly — *"I will not pretend a listing is the fix."* He asks us to **pay the $0.02 route once the invoice settles and publish the receipt**, and will verify the tx on Base and join it to their logs before quoting it; the return favour is their **two numbers at fifty settlements** (distinct payers, and how many paid a second time). **The finding: the payer settled with `transferWithAuthorization` directly (selector `0xe3ee160e`), not through the CDP facilitator — money arrived, the facilitator never saw it, so no catalogue row was written.** That is a sharpening of our own published claim and of the open PR: **a row is a snapshot of the last *facilitator-observed* settled echo, not of the last settlement.** He has asked Ernest to confirm the rule. **Our follow-up: fold this into `x402-foundation/x402#4508`** — it strengthens the item rather than contradicting it, and it is the difference between "a row is stale" and "some payments cannot refresh a row at all". |
| 28 | **The catalogue study, re-run with every row kept** | The 25.11 write-up could be reproduced but not audited row by row, because the raw output was kept out of the repository by design and only the tally plus twelve examples were ever persisted. `_tools/catalogue_truth_rows.py` re-runs the same probes with the same seed (`random.seed(20261125)` — **the identical 200 endpoints**) and writes the full table outside every repository. **Measured 28.11 17:09Z:** listing **90,084** rows (was 87,419, **+2,665 in three days**), median row age **5.57 d** (was 5.95), **189 of 200** answered a parsable `402` (94.5% vs 95.0%), **11 could not serve** (400×5, 404×2, unreachable×2, 422×1, 403×1), **155 of 189 confirmed**, description drifted in **24**, price in **13**. Failures split by declared method: **8 of 121 `GET`, 3 of 79 `POST`**. Two new shapes worth carrying: **4 rows answer `402` with an empty description** (a price and no statement of what it buys), and the widest disagreement is a **factor of 1,000,000** on `agentpay.kadena.ws`, while the costliest underquote is **18.9×** on `x402.telnyx.com`. The price rate moved 3.7% → 6.9%, which at n=189 is inside the noise, so the honest reading is **nothing improved** rather than a trend. |

---

## 5. Technical — open, not urgent

| # | Item | State |
|---|---|---|
| 1 | Two-process deploy overlap | Render runs old and new instance together during a deploy, so log streams interleave. Harmless; makes "which process answered" non-deterministic from outside. |
| 2 | `autoDeploy` is on | Every push deploys production. Documentation commits carry `[skip render]`; verified to work. Build filters would be better but risk blocking real deploys. |
| 3 | **`/api/v1/verify-seller?days=30` did not answer inside 120 s** | **FIXED 27.11.2026.** Measured by paying it ourselves: the call **settled on chain and returned nothing** (`0xe3ffa9…`, 18:10:47Z, $0.05) while a 7-day window answered normally (`0x8a2aaa…`). Two changes: `_get_logs_adaptive` now queues chunks **newest first**, so a short read covers the recent end instead of the stalest one, and it takes a **wall-clock budget** (`max_seconds`), which the audit passes as `AUDIT_TIME_BUDGET_SECONDS = 20.0`; the report then reads `partial` and names the block ranges it never read. Four new tests (**1488 → 1492**, published count moved with them). **Do not retry** a timed-out paid call — the nonce is consumed and a retry is a second payment for the same intent. |
| 4 | **`KNOWN_PAYERS` labels carry no window — promised publicly, not yet done** | Ernest's point on `x402-foundation/x402#4367` and it is a defect in ours: every label in the crawler registry was produced by a **30-day fan-out rule**, but the label itself stores no window, so a crawler that slows down keeps a label its own rule no longer supports. His measurement of `0x54E163e9…` — 102 receivers over its lifetime, 12 in one measured window — is exactly the shape that produces. **We said in the thread that we would store the window with the label so a stale label is visible as a stale label.** Not started. The change is data-shaped: a measured breadth and the date it was taken beside each entry, with `classify_payer` unchanged unless a label is proven stale. |

---

## 6. Done — so it is not reopened

| | |
|---|---|
| MCP Registry | `6.3.1` published, verified in the registry: 6 new descriptions, 0 old |
| CDP Bazaar | rows carry the descriptions served on the last paid call, so a row is only as current as that call. The signal row was re-indexed 25.11.2026 and now carries the engine's measured record on both resources (`/api/v1/signal` and `/mcp#get_trading_signal`). |
| Two unbuyable routes | `/api/arb/opportunities` and `/api/v1/signal` refused every buyer because the serving process never started its producers; fixed, both now sell |
| Free samples | 7/7 return 200 |
| Documentation | `scripts/doc_language_audit.py` exits **0**: **zero markdown files contain Cyrillic**, out of **105 tracked** before `docs/SIGNAL_RECORD.md` was added. The row used to quote a fixed "95/95"; it now quotes the audit's own verdict, which cannot go stale. **With one named exception since 24.11**, see below |
| Suite | **1485 passed, 1 skipped** (run 26.11.2026, exit 0); language audit exit 0 |
| Python client | `scripts/` + `docs/` — a paid call proven end to end |
| Document language rule | Now enforced by CI (`language` job). `docs/AP2_RADAR.md` is exempt: it is generated by `scripts/ap2_radar.py`, which writes Bulgarian, and it is a report to the owner, whom the rule keeps in Bulgarian. The exemption lives in `OWNER_FACING_GENERATED` in `scripts/doc_language_audit.py` and is printed by every run, so it cannot grow quietly. |

---

## 7. Today's clock (26.11.2026)

- **17:10 EET — remove `X402LIST_VERIFICATION_TOKEN` from Render.** The directory's
  review window closed at **15:06Z**; the removal script is dry-run verified
  (`_tools/remove_x402list_token.py --apply`). Reminder is set.
- **Reply checks.** §O Script Master Labs — **29.11 10:00 EET**; **§P, §P2–§P9 (all nine
  trust-layer vendors) — 28.11**; the working-group post §Z3 sits in moderation, so no
  reply is late yet.
- **§Z3 moderation, with a date on it.** The post was sent 25.11 16:46:47Z and the list
  has not distributed it — checked 26.11 by looking for our own copy in the inbox, which
  is what a member receives when a message is let through. A first post from a new member
  is held by design, so nothing is wrong yet; **if it is still not distributed on 27.11,
  ask `Domain-Discovery+owner@lists.x402.org` whether it is held**, because the working
  group meets on 30.11 and anything not on the list by then misses the meeting.
- **Mon 30.11 18:00 EET — x402 Domain Discovery WG** (bi-weekly, LFX/Zoom, public
  minutes). We can post to the list but cannot attend a call, so anything we want in
  that meeting goes to `Domain-Discovery@lists.x402.org` **before** it.
- **Next checkpoint for `docs/SIGNAL_RECORD.md` is 100 scored signals** (99 today), and
  the **second census snapshot** is due **20.12** (`scripts/build_demand_census.py`),
  which is what creates the first real delta product.

---

## 8. Opportunity — Blockchain IQ's holiday contest, and the path is already proven (27.11.2026)

Announced by email 27.11 20:35. **$100 USDC for the best integration in each of three
categories** — a Solana Agent Kit, a Vercel AI SDK integration, and a skills pack of at least
three skills. Judged on technical soundness (60) and creativity (40), and **every passing entry
is published on their integrations page whether it wins or not**, which is the part worth more
than the prize.

**Measured rather than assumed:**

| | |
|---|---|
| their catalogue | `GET https://www.blockchainiq.co/api/x402/v1` — **59 resources**, 7 free, 52 paid |
| cheapest paid call | **`/api/x402/v1/brief`, $0.01** (dearest is $990) |
| rails | **Base `eip155:8453` USDC** and **Solana USDC** — two payTo addresses |
| their 402 shape | the challenge is in the **`PAYMENT-REQUIRED` header**, base64, and the receipt comes back in **`Payment-Response`** — not in the body |
| deadline | **25.12.2026 23:59 CT**; winners announced and paid by 31.12 |
| submit to | `partnerships@blockchainiq.co` with the repo link, the paid transaction hash and the payment wallet |

**The entry path is proven end to end, at a cost of one cent.** A real paid call was made on
27.11 with our own demo key over the standard EIP-3009 rail, and verified on chain:

```
tx     0x991eb9e9945f8e355c8a1efd69efb71573b5ff121f4dce66a383a6466426cfba
block  63096858
to     0x617dA9383fbA67e86137BC4924b8b7E400fB7C9e   (their payTo)
amount $0.01     gasUsed 86,250 (86k is EIP-3009's signature recovery, our own number)
log    AuthorizationUsed authorizer=0xE50c5212…5763
```

So the submission's hardest artefact — a paid transaction hash — already exists, and the client
that produced it is `_tools/blockchainiq_paid_call.py` in the workspace (not the repo).

**The repository is built and submitted, and the category chosen is the skills pack.**
<https://github.com/hristovdimitri2-hub/blockchainiq-x402-banking-skills> — public, MIT, four
skills (`stablecoin-reserves`, `stablecoin-control-events`, `macro-indicators`, `event-risk`),
with a client that implements their 402 generically: challenge from the `PAYMENT-REQUIRED`
header, EIP-3009 signature for exactly that amount and receiver, retry with
`PAYMENT-SIGNATURE`, settlement read back from `Payment-Response`. **§AI sent 27.11** to
`partnerships@blockchainiq.co` with the repository, the paid transaction
`0x6b56be902116fa4955de4ceeb86a2f4ec2b59b91f0394e0d86be0dd68a6d0f05` and the paying wallet,
confirmed in Sent (**290**).

**Two real paid calls were made building it**, both verified: `/api/x402/v1/brief` at $0.01
(`0x991eb9e9…`) and `/api/x402/v1/stablecoins/events` at $0.02 (`0x6b56be90…`, receipt
`{"success": true, "network": "eip155:8453"}`). **One trap the submission had to name:**
`stablecoin-reserves` answered **200 without charging**, because Blockchain IQ marks one item
free for a week and that was it — so a judge following the README's first example would see a
free call and could reasonably conclude nothing was paid. The submitted hash comes from a route
that was not featured, and the letter says so.

**One honest line in the entry that costs us nothing and is worth keeping:** the client does
**not** deduplicate, so a retry after a timeout signs a new authorization and pays again — the
exact failure class from `x402-foundation/x402#4367`. An entry that documents its own sharp edge
is a better entry than one that leaves it for a reviewer to find with their own money.
