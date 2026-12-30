@Ansinger — here is one, published exactly as served, with its digest and the two limits you named.

**The sample:** `GET /api/v1/verify-seller?receiver=0xd4cdA900839c0feD4374EE37EA0dbe8E4C6fd08f&days=30`, read
**2026-12-30T18:15:30Z**, HTTP **200**, **6,252 bytes** as served.

```
sha256 of exactly those bytes
af5845c035fa2c315515ecee9fb8a361650c0e1619019696731a6bb3f10ceeb2

settlement  0xe25bea36ee1bb272b54f6cac544ce34baec2a60d5c34baf36d462adf2467a27e
            Base, eip155:8453, 50000 atomic USDC, paid over x402 v2 exact
```

**Pinned here:** https://github.com/hristovdimitri2-hub/kristo-intelligence-6/blob/main/docs/FIELD_SAMPLE_VERIFY_SELLER.json
— the raw bytes, not reformatted, because your comparator has to run against what a buyer received. *Hash the
file on disk exactly; re-serialising the JSON first changes the hash, and that failure would be about the
comparator's input rather than about the response.* The companion
[`FIELD_SAMPLE_VERIFY_SELLER.md`](https://github.com/hristovdimitri2-hub/kristo-intelligence-6/blob/main/docs/FIELD_SAMPLE_VERIFY_SELLER.md)
carries the same table and the re-runnable script that produced it.

**The two limits, printed beside it as you asked rather than left for you to add.** One: **this is one
response from a seller buying from itself, not a rate** — the buyer wallet is ours, the call settled from our
own funds, and it is a shape to run a rule against and not a measurement of anything. Two: **the response and
the rule both have dates and both are printed** — this response is 30.12.2026, your comparator is pinned at
`fa9b1ada…`, and if they disagree then either the rule moved after the response or the response after the
rule, and that cannot be resolved from the result alone.

**One more thing that belongs to us and not to you: the settlement is in our own ledger and it is classified
there as `own_key`** — us paying ourselves to exercise the rail. *It is not demand.* Our public ledger says so
per row rather than leaving a reader to assume otherwise, and this call is one of the rows that makes the
"mostly us" figure true.

Run it and post the result here either way. If it fails, the failure is worth more to us than a pass: a rule
we cannot satisfy is a rule we would rather know about now, and the digest above means the exact bytes you
tested stay available for the argument.
