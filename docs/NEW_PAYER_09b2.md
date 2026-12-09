# NEW PAYER — the third external payment (09.09)

## The chain: the exact facts

| Field | Value |
|---|---|
| Amount | **0.003 USDC** (= GET /api/v1/signal) |
| When | **09.09, 10:21:25 UTC** |
| Tx | `0xb66077d16909973aa1a2d049…` |
| **Payer** | **`0xA19F621581DBc851a21D6179868111709a52aCCC`** |

⚠️ **Address correction:** the task specified `0xB2Bd29925C…b371B` — that address does
NOT match the payment to our payTo. The on-chain chain is unambiguous: the payer is
`0xA19F6215…aCCC` (tx 0xb66077d1…). If 0xB2Bd was seen elsewhere (x402scan / another
listing), that is a separate payment to a DIFFERENT payTo — not ours.

## Monitor verdict (listing_monitor, 09.09)

```
*** LAUNCH SIGNAL: external human/unknown payer detected ***
    external payers: 2  | payments: 2  | total 0.006 USDC
    0x4dB7AAFbe797a39Cd6Cc4E7aa64d970F7F6E02B7  1 txs, 0.003 USDC
    0xA19F621581DBc851a21D6179868111709a52aCCC  1 txs, 0.003 USDC
HEARTBEAT (in the set): chet_payapi_verification — 4 txs, 0.014 USDC over 7d.
HEARTBEAT (in the set): market_crawler_54e1 — 1 txs, 0.003 USDC over 7d.
```

Treasury now: **$0.023 / 7 transfers** (4 canary + 2 external + 1 crawler heartbeat).

## Fingerprint of 0xA19F6215 (30-day outgoing USDC scan)

| Metric | Value | Taxonomy |
|---|---|---|
| Distinct recipients | **104** | **crawler band** (threshold ≥50) — but borderline |
| Total tx | 112 | moderate cadence |
| Total amount | $1.66 | micro range |
| Top recipient | 5 tx / $0.011 | low concentration |

**The profile is nearly identical to 0x4dB7** (100 recipients / 145 tx / $1.67): a
moderate multi-API operator that is trying the whole ecosystem. The difference of 100
vs 104 recipients flips the class (human ↔ crawler) — the taxonomy is coarse at that
boundary. **We read it as: a second independent moderate operator**, not as the known
infrastructure (not Chet, not the sampler 0xC59E, not the crawler 0x6777 / 0x54E1).

## First funding: BLOCKED (documented)

- The public RPC cannot sustain full-contract USDC get_logs for 90 days (the scan ran
  >11 min without completing — stopped).
- Basescan static HTML: "Funded By: N/A" (loaded via JS).
- **1-click check for you:** Basescan → the address → the "First Funded / Funded By"
  row in the browser. Reconstruction is also possible with a Basescan API key (free
  tier).

## Our logs (the request behind the payment)

- The payment is recorded: chain (7 tx) + persistent request log (SQLite on Render).
- **Limitation:** the public `/api/dashboard/data` returns only the last 25 requests —
  the 10:21 row is deep below the health ping (see the pulse below). It is available
  from the database directly (admin/DB read) or via a future time filter.
- The format the client received: signal schema (action, confidence, price_usd,
  reasoning) — verified by 4 canaries.

## The pulse: 1967 → 2540 requests today (5× yesterday) — BREAKDOWN

| Source | Count | What it is |
|---|---|---|
| **/health (`Render/1.0`)** | **1549** | **our own keep-alive + Render health checks — NOT clients** (self-monitoring is noisy) |
| `/api/v1/signal` | 177 | the crawlers (0x54E1, 0xA19F) + probes |
| `/.well-known/x402` + `/openapi.json` + `/robots.txt` | 346 | **indexers** — the effect of awesome-merge (#10), x402scan, PR #13219: agents/catalogs discover the discovery |
| `/api/bot-status` + `/api/stats` + `/api/sales` | ~104 each | paid route probes (the crawlers pay here too) |
| Channels (/f/…) | 0 | we have no channel-attributed traffic yet |

**Conclusion:** the "5× growth" is 60% self-ping noise + a real jump in
indexer/agent probes from the listings (an expected effect of PR #10/#13219). The real
client signal remains the payment.

## VERDICT

**A second independent moderate multi-API operator** — a profile almost a copy of
0x4dB7 (the same amount, the same route, the same ecosystem activity). It is NOT a
repeat of 0x4dB7 (different wallet), NOT a known crawler — but it is in the crawler
band of the taxonomy, so we watch the return: **a second payment from 0xA19F6215 = an
operator deal conversation** (the same trigger as for 0x4dB7). The two "moderate
operators" + the 2 crawler heartbeats = the API is already in 3 independent ecosystem
cycles.

---

# RETURN — the trigger fired, the premise did not hold (measured 09.12.2026)

**The trigger this document armed has fired, ten times over, and the reading it was
armed on is refuted.** `0xA19F6215…aCCC` paid us on **16.09, 23.09, 30.09, 07.10,
14.10, 21.10, 28.10, 04.11, 11.11 and 09.12** — weekly, always between 02:26 and
02:47 UTC, and **today's payment is the first at $0.01 rather than $0.003, which is
our own price change for `/api/v1/signal` being absorbed by an automated buyer.**
*The "operator deal conversation" was never held, and the reason is that there was
nothing to hold it with.*

## The same measurement the verdict above rested on, taken again

A 30-day outgoing scan read 104 distinct recipients and called it *"crawler band —
but borderline"*, then resolved the borderline towards *operator*. The same scan over
**3 days** on 09.12.2026:

| Address | distinct recipients / 3 days | transfers | total | average |
|---|---|---|---|---|
| `0xA19F6215…aCCC` | **243** | 482 | $7.0295 | **$0.0146** |
| `0x4dB7AA…2bb7` (the other "operator") | **0** | 0 | $0.0000 | — |

**243 distinct sellers in three days at 1.5 cents each is not an operator, it is a
market-wide prober** — the shape the dashboard's own classifier already gives it
(`sampler`, *"market probe, robot — not a customer"*), and the classifier was right
while this document was wrong. And the address it was compared to has **not moved
USDC in three days at all**: `0x4dB7AA…2bb7` paid once on 06.09 and stopped, so its
half of the same trigger is armed on a dormant wallet.

## What is corrected, and what is not

* **Corrected:** the classification. The taxonomy boundary at ~100 recipients is not
  "borderline" — it is the wrong side of it. A wallet paying hundreds of distinct
  sellers per week at micro amounts is infrastructure, and *"an operator deal
  conversation"* was a plan to convert a crawler into a customer. **There is nothing
  to convert, and the item leaves the pipeline.**
* **Corrected:** the inference from one 30-day snapshot. 104 recipients in 30 days and
  243 in 3 days are not the same object at different resolutions — the second is
  twenty-odd times the first, so the 09.09 window was read as a rate when it was a
  floor.
* **NOT corrected, and it is the more uncomfortable half:** **the payer that returns
  most often is not counted as a customer at all.** It has now paid **eleven times**,
  and the dashboard excludes it from the eleven external payers *and* from the
  **4-of-11 retention** figure, because it is classed `sampler`. **That exclusion is
  correct** — it is a robot — but it means the number that reads as demand and the
  behaviour that reads as loyalty are two different populations, and only one of them
  is a buyer. The four that do count are `0x6a0b…4518` (3×), `0x7722…5e4a` (2×),
  `0x171d…0fca` (6×) and `0x26eb…bcea` (10×).

