# The x402 Pulse — 2026-12-17

**Built 2026-12-17T19:00:11Z from the public data of everyone who already measures this market.** *Every figure names its source and the date that source reported it. Our own position is computed from the field, never typed.*

**Free, and meant to be.** *Re-run `scripts/build_pulse.py` to reproduce every line; it is read-only on every source it reads.*

## 1. Market size

| what | value | source | as of |
|---|---|---|---|
| resources indexed | 182,004 | nsgoods | 2026-12-13T19:39:49 |
| hosts indexed | 6,274 | nsgoods | 2026-12-13T19:39:49 |
| resources in the last full scan | 50,723 | nsgoods | 2026-12-13T19:39:49 |
| scan coverage of the index | 27.9% | nsgoods | 2026-12-13T19:39:49 |
| median observed price | $0.005 | nsgoods | 2026-12-13T19:39:49 |
| resource rows in the CDP Bazaar | 1,000 | CDP Bazaar | 2026-12-17 |
| distinct hosts in the Bazaar | 579 | CDP Bazaar | 2026-12-17 |

### Read this before quoting any market percentage below

**Every rate in this document that comes from nsgoods is a rate over a SCAN, not over the catalogue.** *Their last full scan covered **27.9%** of the index — **50,723 of 182,004 resources** — and their own `/health` states both numbers beside each other.*

*That matters because the shape of a scan is not the shape of the index: a scanner that reaches 27.9% of hosts preferentially reaches the hosts that ANSWER. **So a high scan coverage and a high payability rate are partly the same fact** — reachable hosts get scanned, and scanned hosts get counted — and neither number says anything about the 72.1% nobody reached.*

**Nobody else publishes this caveat**, and it applies to every market figure quoted in this ecosystem — including the ones this project itself used before it started measuring for itself.

**Concentration of the catalogue:** *the largest single host holds **1.7%** of the 1,000 rows returned.*

### Two payabilities, and why they are not one number

| test | what it asks | value | denominator | who |
|---|---|---|---|---|
| structural | reachable + a well-formed 402 (+ Solana ATA existence) | **97.2%** | 50723 resources | nsgoods |
| functional | can it actually be PAID as listed | **24.5% unpayable** | 400 endpoints | x402check (our own, published separately) |

*An endpoint can answer a perfect 402 and still be unpayable: a wrong payTo, an asset the facilitator does not settle, an expired facilitator. The structural test cannot see any of those, and the functional test cannot see the rest of the catalogue.*

## 2. Payer concentration

*CipherHouse is the only source whose subject is the payer rather than the seller, which makes it the closest thing to a buyer-side instrument on this rail.*

| what | value | source | as of |
|---|---|---|---|
| classified payer addresses | 2,750 | CipherHouse | 2026-12-17 09:06:32 UTC |
| share behaving like scripts | 62.9% | CipherHouse | 2026-12-17 09:06:32 UTC |
| top-10 hosts' share of Bazaar rows | 11.8% | CDP Bazaar | 2026-12-17 |

**A correction they published about themselves, carried here because it is the same defect class this project keeps finding:** *their window math assumed 2 s blocks until 6 Dec, so figures published before then covered ~3 days, not 30*

### The one payer figure that a seller cannot see

**30.3% of classified payer addresses are *operator test* — payers whose public Base USDC funding traces back to the seller they pay.** *(their definition; 833 of 2,750 classified addresses, as of 2026-12-17 09:06:32 UTC)*

*The same sample, all four classes:* **169 agent · 833 operator test · 17 human** — *so the addresses that look human are 17 of 2,750, which is a different order of magnitude from every other class.*

*Their own words for why it matters:* **"Seller-side counts such as settlements, paying wallets or 'organic' filters see these payers as customers, because nothing in the payment itself says otherwise."**

**This is the dimension our own payer record does not have.** *That record classifies a payer by how widely it SENDS; this asks who FUNDED it. A payer funded by the seller it pays is an operator test on every seller-side measure, however narrowly it sends — the two tests are independent, and a seller cannot run this one from its own ledger.*

**Added on their recommendation** — *they read our letter, verified the two figures we quoted of theirs, and named this as the line that answers the organic question most directly.* **Their confound is carried with it:** *exchanges, x402 facilitators and high-volume routers fund many unrelated users, so a shared funder of that kind is recorded on the payer as a confound and never moves it into operator test or script on its own.*

## 3. Our place

*Computed from the field above at 2026-12-17T19:00:11Z. A null is ABSENT, which is not the same as being last.*

* **x402 Trust:** **not on the graded board** — *absent from the graded board.*
* **CDP Bazaar:** **1 rows** listed of 1,000 resources from 579 distinct hosts (**0.1%**).
  * Our listed paths: `/api/sales`
* **Price:** our floor is **$0.005** against a market median of **$0.005** — *at or below the median.*
* **As others rate us:** *Agent Economy reports **$0.15 settled (14d)** and **0 organic paying agents** of **6 paying wallets** — *the same conclusion our own chain read reached independently, from the other side.*
* Their rating for us: **CC**.

## 4. The day's deltas

*Against the pulse of 2026-12-17:*

| what | was | now | change |
|---|---|---|---|
| `field.bazaar_distinct_hosts` | 581 | 579 | -2 |
| `field.us.bazaar_rows` | 2 | 1 | -1 |

*The series is the product: this document is regenerated daily and each run appends one point.*

## Sources

| source | read | why not, if not |
|---|---|---|
| nsgoods | yes |  |
| cdp_bazaar | yes |  |
| x402_trust | yes |  |
| x402apis | yes |  |
| cipherhouse | yes |  |
| agent_economy | yes |  |
| obols | yes |  |
| payability_report | yes |  |
| our_ledger | yes |  |

*A source that could not be read is reported rather than omitted: an absent source and a zero are indistinguishable in a finished document, and only one of them is true.*

---

*Built by `scripts/build_pulse.py`. Every figure carries `source`, `as_of` and `method` in `docs/PULSE.json`. Nothing here is POSTed anywhere and no credential is sent to any source.*
