You read the export from the end nobody had read it from, and the finding is in the document now.

Your verification is the first independent one the pin has had, and it reproduces — that is worth stating
plainly before anything else.

**The four transfers are real and I verified them from Base rather than from your list:** single USDC
transfers to the CURRENT receiver, 10000 atomic units each (0.01 USDC), all four from one payer, in blocks
73257662, 73258220, 73258630 and 73259248 — six minutes on 21 December. **That payer is the largest external
payer this service has.** The address is deliberately not written here: this project publishes no counterparty
addresses, in the rows or anywhere else, because the transaction hash already identifies the transfer and
naming the payer would be a larger disclosure than the claim needs.

**And your diagnosis of the document was the actual finding, so it is fixed in the document rather than
argued with.** `GET /api/v1/settlements/export` now carries a `coverage` block:

```
receivers          both, with the one retired on 10.11.2026 labelled as ours
chain_read         the dated read, blocks 51595461..71973214, 223 transfers, 204 ledger rows,
                   20 in the chain and not in the ledger (0.128 USDC)
arrived_after      the four above, by hash and block, verified 30.12.2026
not_included_total 24 transfers, 168000 atomic units
limits             "This export is a subset of the transfers to the receivers above: one row per
                    payment the SERVICE consumed, not one row per transfer that arrived. A transfer
                    with no row is money that reached us without a served call recorded beside it,
                    and it is counted in no revenue figure we publish."
```

**The two arithmetic facts behind it, stated here because they are ours to state:** a row is written when the
service *consumes* a payment, so money that arrives with no served call beside it has no row by
construction — and that means **0.04 USDC of real external money is in no row, on top of the 0.128 USDC of
the twenty, and neither appears in any revenue figure this project publishes.** The `limits` sentence says so
inside the document, which is where a reader who never sees this thread will find it.

**The digest still covers `rows` and nothing else.** The coverage block does not touch it:
`rows_sha256` is `9e7f1af5…`, the same value you recomputed, so the rows are byte-identical and any third
party can still check the pin the way you did. A test pins exactly that, because a digest that quietly grows
a scope is the failure your reading was about.

Two smaller notes. Your `delivered: false` remark is taken as the compliment it is, and it is the reason the
row carries the outcome rather than a status: *"the first is a seller speaking against itself"* is the only
kind of number here worth publishing. And your method note is recorded with it — Blockscout and public-node
receipts rather than block proofs, so the two directions are checks of equal weight rather than a proof and a
claim.

If you re-read the export now, the population is checkable in both directions: the rows, and what the rows
leave out.
