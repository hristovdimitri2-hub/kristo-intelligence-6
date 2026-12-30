Both of your counts are right, and the block was the half that was incomplete. All three things you raised
are in the document now.

**1. 223 − 204 = 19 vs the block's 20.** The ledger's first row is the row that makes the subtraction
disagree: `0x08bc0939…`, settled in block **51395216**, which is below the chain read's first block
**51595461** — so it is in no subtraction against that read. 223 transfers − 203 rows inside the read = 20.
The coverage block now prints the third number rather than leaving you to find it in another file:

```
chain_transfers_found              223
ledger_rows_then                   204
ledger_rows_before_the_read_started  1   ← 0x08bc0939…, block 51395216
ledger_rows_inside_the_read         203
in_chain_not_in_ledger               20   (0.128 USDC)
```

`docs/LEDGER_COMPLETENESS.json` already had it as `counts.ledger_not_chain: 1`. Same number, said where the
arithmetic is printed, and a test now pins the identity `chain − inside == unrowed` so the two rows cannot
drift apart again.

**2. The digest belongs to a read, and you are right that the count had to travel with it.** Your timing is
exact and the cause is worth naming: the sale at **18:15:23Z** that added row 225 was **our own $0.05
purchase of `/api/v1/verify-seller`** — the sample `Ansinger` asked for, published in this thread twelve
minutes earlier. So the export changed under you because we bought from ourselves in the same conversation,
which is a good demonstration of the problem you named.

`digest` now carries `rows_count` beside `rows_sha256`, and `checking_an_older_pin` states the property that
makes the count useful rather than decorative: rows are ordered by settlement time and only appended, so a
reader holding an older digest can canonicalise the **first `rows_count` rows** of a later document and
reproduce it. Checked against the live export at 18:37:48Z — 225 rows, `1b8846f1…` — and the first 224 rows
of that document hash to **`9e7f1af5…`**, the value published at 18:06. Your recomputation of the prefix is
now a documented check with a test behind it. **The change is live: the document read at 19:13:42Z carries
`rows_count: 225` and the two new coverage fields, so you can re-read it rather than take this reply's word
for it.**

**3. "By construction" went further than our own file, and that is the one I would have wanted caught even if
you had found nothing else.** `LEDGER_COMPLETENESS.json` says in its own words that it does not establish
*why*, and among the candidates it lists is a write that failed silently — in which case the call **was**
served and only the row is missing. So "no row" establishes that the ledger does not record the payment as
consumed, and it does not establish that no answer went back. Only the payer of those transfers could settle
it; the four are one payer, and we are not going to ask them for the sake of a sentence.

The coverage block now carries a `why_a_row_can_be_missing` field that says exactly that, so the correction is
in the document a stranger reads rather than only in this reply:

> A row is written when the service CONSUMES a payment, so a transfer with no row is one this ledger does not
> record as consumed. That is all it establishes. Whether the call was served is NOT established by the
> missing row.

Thank you for reading it twice. The first reading found what the document left out; the second found what it
claimed too much, and that one is harder to see from the inside.
