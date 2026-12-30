# Field sample: one `/api/v1/verify-seller` response, exactly as served

**Why this file exists.** `Ansinger` asked for it in `x402-foundation/x402#4367` on 30.12.2026, after
verifying that the SHA-256 of an earlier sample of ours reproduces: *"If you still have one of those
responses exactly as served, could you publish it with its SHA-256? I'd run the committed comparator on it
and post the result here, whatever it is."* The body is pinned in
[`FIELD_SAMPLE_VERIFY_SELLER.json`](FIELD_SAMPLE_VERIFY_SELLER.json) — **the raw bytes, not reformatted**,
because a comparator has to run against what a buyer received.

| | |
|---|---|
| request | `GET /api/v1/verify-seller?receiver=0xd4cdA900839c0feD4374EE37EA0dbe8E4C6fd08f&days=30` |
| read at (UTC) | **2026-12-30T18:15:30Z** |
| HTTP status | **200** |
| bytes served | **6,252** |
| **sha256 of exactly those bytes** | **`af5845c035fa2c315515ecee9fb8a361650c0e1619019696731a6bb3f10ceeb2`** |
| settlement | `0xe25bea36ee1bb272b54f6cac544ce34baec2a60d5c34baf36d462adf2467a27e` (Base, `eip155:8453`, 50,000 atomic USDC) |
| buyer | `0xE50c5212e8211639C49276dA190E248B83935763` — **our own demo buyer wallet** |
| paid with | x402 v2 `exact`, `PAYMENT-SIGNATURE`, from the challenge this route serves |
| produced by | `scripts/field_sample_verify_seller.py` — re-runnable, and it writes the bytes again |

**How to check it.** Take the bytes of `FIELD_SAMPLE_VERIFY_SELLER.json` exactly as they are on disk (no
parsing, no re-serialising, no trimming), hash with SHA-256, and compare to the digest above.
*Re-serialising JSON first will change the hash, and that failure would be about the comparator's input
rather than about the response.* **And one detail worth stating because it looks like an artifact and is
not: the served body ends with a newline.** *The file's last two bytes are `}` and LF, exactly as the
endpoint returned them — so do not strip it before hashing, or the digest will not reproduce. `tests/
test_the_published_sample_recomputes.py` holds both this and the digest, so the published value is checked
against the pinned bytes on every run rather than trusted.*

## The two limits, printed beside it rather than left for the reader

**One: this is one response from a seller buying from itself, not a rate.** *The buyer wallet is ours, the
call settled from our own funds, and one sample says nothing about how often the route answers this way. It
is a **shape** to run a rule against, not a measurement of anything.*

**Two: the response and the rule have dates, and they are printed so that a disagreement has two possible
readings.** *This response is from 30.12.2026. The comparator is pinned at commit
`fa9b1ada94581ab57cb64a181b2ee2d86d9b0191`. If the two disagree, either the rule moved after the response or
the response moved after the rule — **and which one it is cannot be resolved from the result alone**, which is
why both dates travel with the sample instead of an assertion about which is authoritative.*

**And a third thing that is ours to state, not a limit of the sample but a fact about it:** this call is a
settlement in our own ledger and it is classified there as `own_key` — *us paying ourselves to exercise the
rail.* It is not demand, and nothing in it should be read as a customer buying.
