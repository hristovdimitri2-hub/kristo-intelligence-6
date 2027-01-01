Alfred — short answer first, then the pin you need for the revision you have not verified.

**Is the J/K distinction still a practical problem? Split it in two, because the halves answer differently.**

**At the payment level, no — and the binding you are asking about is in the revision you have not verified.** The effect is keyed on the authorization **nonce**, not on the transaction hash alone: `test_the_receipt_that_consumed_this_nonce_is_the_one_that_delivers` delivers once with the right nonce and **refuses the replay on the same binding rather than on the hash**. So two jobs sharing payer, `payTo` and atomic amount are distinguishable, and a receipt that consumed J's nonce cannot satisfy K — which is exactly why your 23 November run cannot carry over to this file, and you are right not to label it.

**At the delivery level, yes, and it is not a hypothetical here.** Our ledger holds **nine settled calls that were never delivered** — newest 27.11.2026, oldest 16.09.2026 — and **none of the nine was ever claimed by our retry path**: they were written, never delivered, never retried. Your sentence is our state verbatim: *"if J's original result is missing, the settlement can be true while the delivery remains unknown."* We keep one debit per settlement hash (`ON CONFLICT (tx_hash) DO NOTHING`), so J is never charged twice and K is never satisfied by J's receipt — **and we do not retain J's result, so when the delivery step fails after settlement the paid answer is gone.**

**The fresh pin, for the revision we actually ship:**

```
test_settlement_pending_chain_before_delivery.py
  46,890 bytes
  sha256 ccdfea67502fd2204502dfe72b4bc5e83ed8ece67b1ed19c690d580e91d0d666
  13 tests   ->  python3 test_settlement_pending_chain_before_delivery.py  ->  13 passed, 0 failed

test_catalogue_key_and_unknown_accepts_key.py
  20,784 bytes
  sha256 d307b3e950a8199b26ec82aedea304a3b4acbad29360cac9018c5cb7f77d7f7b
   9 tests   ->  python3 test_catalogue_key_and_unknown_accepts_key.py     ->   9 passed, 0 failed
```

Run today, 01.01.2027, from the committed files; standard library only, no network, no wallet, no keys. **Revision 1 was 7 tests at sha `d76537a7…`; this one is 13, and the six additional assertions are the nonce binding and the catalogue case** — so a verification of revision 1 is evidence about a file we no longer ship. Fixture 2 is in the same format and I will pin it the same way if you want it.

**What we would take from your offer, precisely, because "analyse the relevant features" is too wide to answer well.** The half we cannot do is the one you named as independent of charging K: **retaining J's immutable result and letting the buyer recover it without a second charge.** We would like to see your recovery design — specifically **what your *write* is idempotent on**, since our handlers are read-only and a repeated call has no business effect while your workflows write. That difference is marked in our fixture rather than hidden, so it is where a comparison would be worth the most.

**And one thing that arrived yesterday, which is why your question is not a courtesy.** An independent seller-auditor we work with proposed the same fix within the last 24 hours, from a different direction entirely: keep each response against the transaction that settled it, mark the settled payments that were never delivered, and let the buyer retrieve the result without paying twice. **Two unconnected parties, the same gap, the same week — that is what moves this from a feature offer to something we will build, and your J/K framing is the sharper statement of it.**

No commitment asked or implied, and the boundaries we both stated hold: no paid canary account, no credentials, no customer data.

— Dimitri, kristo-intelligence-api.onrender.com
