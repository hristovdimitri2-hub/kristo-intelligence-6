# POSTED — what we actually said, as it was said

**Why this directory exists.** `docs/OUTREACH_DRAFTS.md` is the record of what we *wrote*, and on
28.12.2026 an audit of our own outgoing claims found the difference the hard way: a whole live thread
(the Sipiteno / PaidByBots exchange of 25–26.12, with a 15% revshare in it) **was in no draft file at
all**, and three letters described a catalogue that had already changed. *A draft cannot tell you what
a reader received.*

So the texts that were **posted** are kept here verbatim, one file each, named for the thread rather
than for the draft section they came from. **A correction lives beside the text it corrects**, because
the pair is the evidence: the first letter is what the reader holds, and the second is what we owed
them.

**Reading rules:**

* **The character count is the check.** `scripts/gh_comment.py --repo <owner/name> --show <id>` prints
  the text back as the API serves it, with its length. *`--repo` is required and this line used to omit
  it: on 29.12.2026 the command as documented here failed, which is the same defect as a recipe that was
  written from one success and never run again.* **A green "posted" line means the request was accepted,
  which is not the same as the text being right on the page** — and on 28.12 a letter went out at **402
  characters** when 1957 was written, because the body had to be one fenced block.
* **A file here is a quotation, not a policy.** The current product facts are in
  `docs/OPEN_TASKS.md` and in the live documents; nothing in this directory is a source of truth about
  the catalogue.
* **Numbers in an old letter are old numbers.** The standing rule from the 28.12 audit: no figure is
  quoted from an old letter again, and every new letter carries the live number **with its window and
  its date**.

## 28.12.2026

| file | thread | comment | posted |
|---|---|---|---|
| `reply_argus.md` | our repo **#13** (Argus Lab — paid pilot declined, with the arithmetic) | `8147796306` | 28.12 10:50Z |
| `reply_handora.md` | our repo **#15** (Handora — every link in their invitation was a 404) | `8147796759` | 28.12 10:50Z |
| `reply_handora_28dec.md` | our repo **#15** — *second* reply: they answered, the claim file went up, the listing is live | `8149674469` | 28.12 12:06Z |
| `reply_sipiteno.md` | our repo **#16** (Sipiteno — the two defects, the $99 refusal, the 5 January statement) | `8148863271` | 28.12 11:54Z |
| `reply_sipiteno_28dec.md` | our repo **#16** — *second* reply: "does 5 January still work?" → yes, with the shape written down | `8149672770` | 28.12 12:06Z |
| `reply_redzad.md` | `Merit-Systems/x402scan` **#1340** (the 30-day-late unpaid probe they asked for) | `8148267302` | 28.12 11:26Z |
| `reply_minia2auk.md` | `x402-foundation/wg-domain-discovery` **#19** (the discovery-truth measurement) | `8148450558` | 28.12 11:40Z |
| `correction_x402scan_1340.md` | `Merit-Systems/x402scan` **#1340** — *correction*: "the seven routes" in our own 24.11 comment, against the 24.11 → 28.12 table | `8149711821` | 28.12 14:07Z |

**What the two second replies have in common:** both arrived **within two hours of the first**, from
people who had been written to and answered. *A reply on our own thread is the same obligation as a
letter* — and the reason they were not missed is that this project now asks the question
(`scripts/gh_threads.py`) instead of waiting for somebody to open a browser.

## 29.12.2026

| file | thread | comment | posted |
|---|---|---|---|
| `reply_mialbu_pr4508.md` | `x402-foundation/x402` **#4508** — the two review items the maintainer asked for on 15.12, and the correction that the first signed attempt was unsigned | `8188031224`, `8188083500` | 29.12 14:02Z, 14:04Z |
| `reply_x402_4367.md` | `x402-foundation/x402` **#4367** — no to funding a purchase round, with the measured balance; and for SYCEE the pinned per-call record at `96a1cd0` | `8188976127` | 29.12 14:36Z |
| `reply_argus_29dec.md` | our repo **#13** — *second* reply: a clean "no" accepted, the issue closed, the offer's honest state, and the reciprocal half standing unasked | `8185087759` | 29.12 12:13Z |
| `issue_circle_discovery.md` | **`circlefin/docs-examples` #19** — *an issue, not a comment, and the first thing this project has filed in a repository it does not control and is not party to*: Circle's Discovery API documents six categories and returns eleven (one documented value never returns), and no field in the whole listing schema describes delivery | `#19` (issue) | 29.12 18:47Z |

## 30.12.2026

| file | thread | comment | posted |
|---|---|---|---|
| `reply_payto_proof_4740.md` | `x402-foundation/x402` **#4740** — *the `_x402-payto` DNS proposal, whose own open question is "how tenants of shared hosts could declare"*: answered by being one, with the proof published, verified from the served bytes, and five implementation notes for the next seller | `8215116688` | 30.12 08:33Z |
| `reply_witness_4367.md` | `x402-foundation/x402` **#4367** — *to the maintainer of WITNESS, who verified a 32-payment list against the chain in that thread*: the buyer-side mirror of our seller-side record, the one case their tool cannot construct (a transfer that settled and produced no answer — we hold nine), and why a list of payments made and a list of payments that worked are different lengths on purpose | `8224934249` | 30.12 15:00Z |
| `reply_witness_export_coverage_4367.md` | `x402-foundation/x402` **#4367** — *the same party, after verifying our pinned export's digest and finding that our two receivers had taken 248 transfers while the document carried 224*: the four unrowed transfers verified from Base by hash and block, the `coverage` block that now names the receivers, the chain-read range and the omissions, the 0.04 + 0.128 USDC that appears in no revenue figure, and the confirmation that `rows_sha256` is unchanged so the pin still recomputes | `8230032614` | 30.12 18:06Z |
| `reply_ansinger_sample_4367.md` | `x402-foundation/x402` **#4367** — *to the party who asked for one response published exactly as served, with its digest and its limits*: a bought `verify-seller` whose bytes are pinned unformatted, the sha256 of those bytes, the settlement that paid for it, and the two limits named before they are asked for | `8230285894` | 30.12 18:16Z |
| `reply_witness_second_reading_4367.md` | `x402-foundation/x402` **#4367** — *the same reviewer's second reading of the pinned export, one hour later*: the third number that makes 223 − 204 = 19 and the block's 20 agree, the row count that now travels with the digest (and that our own $0.05 sample purchase is what moved it), and the sentence that claimed more than our own completeness file does | `8231819949` | 30.12 19:13Z |
| `reply_ansinger_pass_4367.md` | `x402-foundation/x402` **#4367** — *the result of the comparator run the sample was published for*: `pass` with `follows_rules`, the digests equal, and the rule fingerprint unchanged before and after the call — plus our own answer to the same question, run against our own listings: 13 paid routes, 13 pass, 0 fail | `8232791461` | 30.12 19:52Z |
| `reply_witness_the_other_nine_4367.md` | `x402-foundation/x402` **#4367** — *to the buyer-side mirror, after they measured 9 of 60 runs where the buyer paid and had nothing*: the seller-side record of that shape (225 rows / 216 delivered / 9 settled and never delivered, settled and delivered as separate fields), and why **the two nines must not be added** — a race count and a ledger count are different facts, and the sum is a number nobody measured | `8233648880` | 30.12 20:26Z |

**What that comment is, and why it is the first of its kind here.** *The proposal exists because a 402
names a `payTo` address and a client has no independent way to know it is the seller's; the draft's own
text says verifiers **MUST NOT** accept a DNS record on a shared-hosting parent and names `onrender.com` as
the example.* **So this project is the hard case the draft describes, and the answer is not an argument:**
*the suffix was checked against the live Public Suffix List (private section, with `app.render.com`), the
file `/.well-known/x402-payto.json` was published with a signature from the receiving wallet, and the
signature was recovered from the bytes the deployed endpoint serves —
`scripts/verify_payto_proof.py`, 200, `domain` equals the host, `MATCH`.* *Five implementation notes travel
with it, and the sharpest is the one a naive deployment gets wrong: **a signature is bound to one host, so
serving the same signed file everywhere hands a verifier an `invalid` signature** — this service answers
`"payTo": []` with a note on any host other than the one the signature was made over.* **And the structural
point is stated from the tenant's side:** *`site_signed` is a ceiling rather than a stage for anyone on a
PaaS subdomain, because only the platform operator can create the `_x402-payto.<tenant>` label — so the
file is the deciding authority forever, and the whole defence against a compromised web server is the
verifier's history rule in the draft's section 7.*

**Why the Argus file was written a day late, and it is the defect this directory exists to catch.**
*The comment was posted at 12:13Z and closed the issue; by 16:30Z it was in **no file here at all**, and
this index had no 29.12 section — so the last word on a closed thread existed only on GitHub.* **It was
found by asking the question the routine never asked: is every comment we posted today in the directory
that is supposed to hold them?** *Two of the three were; the closing one, the only one that ends a
thread, was not.*

**Two facts from that thread that would otherwise have to be re-derived from GitHub**, *which is the
whole point of writing them down:*

* **The decline was not about money.** Igor passed on the unpaid engagement because our published data,
  in his words, offers **no research objective specific enough to justify a separate collaboration** —
  coverage verification, price binding, duplicate-settlement handling and receipt-versus-delivery are
  already inside Argus's existing methodology. *He understood and did not dispute the budget arithmetic;
  the missing thing was a question worth his lab's time.*
* **The channel and the condition.** He offered `argus.testlab@gmail.com` for asynchronous email, and the
  door is open **only** for due-diligence material if this ever goes to a funding round. *Nothing is owed
  to him and nothing should be sent until that condition is real.*

**And the sample that closed the day, bought with real money rather than illustrated.** *Ansinger asked for
one response published exactly as served, with its digest and its limits; the answer is
`GET /api/v1/verify-seller` for a third-party receiver, read `2026-12-30T18:15:30Z`, HTTP 200, **6,252
bytes**, sha256 `af5845c035fa2c315515ecee9fb8a361650c0e1619019696731a6bb3f10ceeb2`, with the settlement that
paid for it named in the same comment.* **Two details are the point of pinning raw bytes.** *The file is
stored as served and not re-serialised, because reformatting the JSON before hashing changes the hash and
that failure would be about the comparator's input rather than about our response; and the sample is
reproducible by `scripts/field_sample_verify_seller.py`, which bought the route again on retry with the
same signature and nonce — safe, because a replay is refused rather than charged twice.*

**And the reply that corrects one of our own published sentences, which is the class of comment this
directory has the least of.** *`0xelligator` re-read the export at 18:24:26Z and found three things. The third
is the one worth recording here: **the coverage block said the omitted transfers were unserved "by
construction", and our own `LEDGER_COMPLETENESS.json` says in its own words that the cause is unknown —
naming a write that failed silently among the candidates, in which case the call WAS served and only the row
is missing.*** **So a corrected sentence went back into a thread where the claim had been made, rather than
being quietly fixed in the code:** *"no row" establishes that the ledger does not record the payment as
consumed, and it does not establish that no answer went back — and only the payer could settle it, which is
not a question worth asking them for the sake of a sentence.* The document now carries that as a field a
stranger reads (`why_a_row_can_be_missing`), the digest carries `rows_count` so an older pin stays checkable
against a later read, and the coverage block carries the third number that makes its own arithmetic
reproducible. *Ten guards in `tests/test_the_export_names_its_population.py`.*

**And the comparator result the sample was published for, which arrived the same evening and named the one
thing a shape rule cannot see.** *`Ansinger` ran the frozen rule against the pinned bytes at 19:12Z: **`pass`
with `follows_rules`**, body digest equal to ours, and — the part that makes a pass worth anything —
**the rule fingerprint identical before and after the call**, so the result cannot be read as a rule loosened
to fit us.* **He flagged what it does not cover, and it is ours to state: the response itself says its window
was not read completely, and a shape rule must not pretend to see that.** *So the reply points at the place
where delivery is published as its own fact* (`/api/v1/settlements/export`: 225 rows, 216 delivered, 9 settled
and never delivered, with `settled` and `delivered` as separate fields) — *because "a `null` where the rule
promises an array" is a rule violation and is not evidence that a buyer was harmed, and those two claims are
kept in two places on purpose.*

**And the same question asked of our own listings, because a third party's finding about another seller is a
question for every seller in the thread.** *`Sarmad Siddiqui` reported nine responses on one route that failed
the seller's own published schema; rather than read that as news about somebody else, we asked whether **the
sample WE publish obeys the rule WE publish** — and answered it from the live listings: **13 paid routes
checked, 13 pass, 0 fail**, the pinned served body of `/api/v1/verify-seller` included, with the route count
printed beside the result.* **The trap was hit first and is the reason to trust the answer:** *the first
version of `scripts/selfcheck_output_schema.py` read `extensions.bazaar.schema.properties.output` as the rule
and reported **all thirteen routes failing** on `'type' is a required property` — that object is a descriptor,
and the rule is the `example` inside it, as Ansinger said in this thread on 28 December.* **A checker that
fails everything is a checker to doubt before a service to accuse**, *which is why the convention and a
deliberately failing case are both pinned in
`tests/test_the_seller_sample_obeys_the_rule_it_publishes.py`.*

**And the last comment of the day exists because two nines appeared in one thread and neither is the other.**
*`0xelligator` measured, on a local chain with Circle's USDC code and simulated sellers, that a nonce derived
from the purchase stops the double payment entirely — 0 double out of 60 against 60 out of 60 for the x402
Python defaults — and reported the half that stays open: **in 9 of those 60 runs the first payment had won, the
seller did not recognise the nonce, and the buyer had paid and had nothing.*** **This project publishes a
seller-side record with the same number in it** — 225 rows, 216 delivered, **9 settled and never delivered** —
*and the reply says plainly that they must not be added: theirs is a race outcome measured in a controlled run,
ours is a ledger statement that no delivery was recorded, and **the sum of a race count and a ledger count is a
number nobody measured.*** **It also uses the correction he asked for an hour earlier as the reason to read our
own nine more weakly than it looks:** *a row can be missing because a write failed silently, so `delivered:
false` is a lower bound on unanswered purchases and not a count of buyers who were harmed — which is what
`why_a_row_can_be_missing` now says inside the document.*
