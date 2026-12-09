# Draft — reply to Plainsight, ready to send

**To:** `studio@netlobo.com` (Plainsight)
**Subject:** `Re: the split you asked for — withdrawn and re-derived, with its window`
**Status:** ready to send. **Not sent from here:** the mailbox tool is read-only by rule, and this
repository has no sender. Paste it, or tell a session to send it.

---

Hi,

You asked for the split behind `106,671 delivered on paid routes`, and it is the number you said
you would want in the product. **Withdraw the pair first: it was wrong, and the wrongness is mine.**

**WHAT WAS WRONG.** "Paid routes" in that figure meant the eight canonical paths **plus `/mcp`**, and a
`/mcp` 200 is not a delivery — it is the JSON-RPC handshake, the capability list, or an `initialize`.
Measured: `/mcp` took **141,557** requests in that window and **80,796 of them answered 200**, so
**99.85% of the "delivered" figure was protocol answers.** The set the paywall can actually charge for
is the eight canonical paths plus the five alias spellings.

**AND THE WINDOW IS GONE.** `request_log` now begins at **2026-11-09T15:47:24Z**, and the window we
published begins **2026-11-03**. Our own retention pass deleted the difference — 140,873 rows. **So the
old totals are unreproducible rather than merely mistyped, which by your standard (and now ours) means
they are not measurements.** Everything below is quoted over the window the table can still serve.

**THE NUMBERS, window 2026-11-09T15:47:24Z → 2026-12-03T17:19:44Z, read from the production ledger:**

| | |
|---|---|
| requests in the table | **975,343** |
| of which challenges (402) | **273,974** |
| requests on paid routes (8 canonical + 5 aliases) | **260,613** |
| of which delivered (200) | **125** |
| of which challenged (402) | **241,144** |
| of which other statuses (e.g. 400 on a bad parameter) | **19,344** |
| external settlements in the window | **15** |
| conversion | **0.0015%** of all · **0.0058%** of paid-route · **0.0055%** of challenges |

**So the split you asked for, on the set that can be charged:** 260,613 paid-route requests, of which
**125 delivered and 241,144 met a challenge** — the remainder are refusals at the protocol level rather
than at the paywall. The `187,366` in your letter was `294,037 − 106,671`, and that subtraction was
valid only under a rule that counted handshakes; **the honest pair is 241,144 and 125.**

**ON YOUR POINT 1 — THE CLASSIFICATION SCHEME.** You offered to build the refusal cut to our scheme
rather than inventing one, so here it is, live and free:

```
GET https://kristo-intelligence-api.onrender.com/api/v1/refusal-census?days=7
```

It answers with `totals` (attempts / settled / refused / distinct_payers), `by_outcome`
(`authorised`, `rejected`, `settle_failed`, `settled`), a `reference_digest` (sha256 over the rows it
was computed from, so you can tell a copied answer from a fresh one), and a `sum_check` (the classes
must add up to the attempts — a count whose unit is stated rather than assumed). Today's 7-day read is
**28 attempts, 14 settled, 14 refused, `sum_check.agrees: true`.** The scheme is deliberately thin at
the ends and says so in `cannot_say`: it cannot say **why** a client was refused beyond the `detail`
the rail recorded, it cannot say whether a refusal was a lost sale, anything before `recorded_since`
is out of reach, and it is one seller's refusals, not the market's.

**Those two fields are the answer to the two open items in `#4127`** — staleness of a copied record,
and the unit of a settlement count — which is why I am giving them to you rather than describing them.

**And yes to the cross-quote.** Your rail reading of 45,424 challenges → 328 settlements is a different
ledger, and two vantages on one event is how a number stays two-sided. If your walk of our payTo
disagrees with our 15, say so and publish both: **the disagreement would be the finding.**

— Dimitri
Kristo Intelligence · https://kristo-intelligence-api.onrender.com