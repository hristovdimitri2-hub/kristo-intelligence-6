# The Pharos package — ready to send the same day they say yes

**Status: THE SAMPLE NOW EXISTS AND HAS BEEN SENT.** `docs/PHAROS_SAMPLE.json` holds one real
paid call, settled on Base, with its body, digest, transaction and EIP-3009 nonce — produced
29.12.2026 and sent to `contact@pharoscortex.com` as §CQ. *The promise in section CB was
verbatim: "If you still want the sample and the licence note, they go out the same day you
tell me where to send them."* **It was kept late rather than kept well:** §CD went out on
19.12 carrying the live 402 challenge, which is not the sample this package specifies, and
the settled sample below took another ten days because the demo wallet did not hold the price
of the route this document named. **Both halves of that are corrected here: the route, and
the licence.**

---

## 1. The licence note — one paragraph, and it must be the one we SENT

> **A buyer may read, store, redistribute and act on any response this service delivers,
> including commercially and inside a product of their own, with no attribution and no
> per-seat limit. What a buyer may not do is resell the raw responses as a market data feed to
> third parties, or present them as their own generated signals. Everything else is permitted,
> including quoting them at length. There is no key, no account, no signup and nothing to
> revoke, so the licence is the whole of the agreement between us and it does not expire.**

**This is the text of §CD, sent to them on 19.12.2026, and it is the one they hold.** *The
paragraph that stood here until 29.12.2026 granted internal use only and forbade republishing
the data as their own product — narrower on the commercial use, and never sent to anyone.*

> **Corrected, and the reason matters more than the wording.** Two documents in this repository
> each called themselves "the licence note", and they granted different rights: one let the
> licensee act on the data commercially inside its own product, the other restricted it to
> internal use and its agents. **A party reading both would not know what they had been
> granted**, and the one that governs is the one that was actually sent. The draft that was
> never sent is withdrawn rather than quietly left beside it. **The rule this leaves behind: a
> licence is one paragraph, stated once, and any second copy is a defect.**

**What it deliberately does NOT do, and each absence is a decision rather than an oversight:**

* **it does not purport to license anything we do not own.** *The chain data behind a signal is public;
  the measurement and the presentation are ours. The note claims only the second.*
* **it does not ask them to indemnify us for their trading.** *They are running a financial agent with
  somebody else's $1,000; that risk is theirs and a data licence is not the instrument that moves it.*
* **it does not require a signature to start.** *The note is the terms; paying for a call is acceptance.*

---

## 2. The sample delivery — what we will actually send

**The promise was a sample delivery "with its exact output digest, timestamp and settlement
transaction, so you can verify it independently before committing to anything".** *A digest is only
worth something if the reader can recompute it, so the specification of how to recompute it travels
with the sample.*

| what they get | how they check it |
|---|---|
| **the exact response body** of one `/api/v1/since` call, byte for byte | `sha256` computed over the raw bytes as served, printed beside it |
| **the timestamp** | in the body (`since`, and this route's own `paid_at` in `your_routes`) and in our own record (`request_sent_at`), so the two can be compared |
| **the settlement transaction** | the tx hash on Base, and the `AuthorizationUsed` nonce in the same transaction — *the EIP-3009 field that identifies a payment, which we learned is the only one that does* |
| **the 402 challenge they would have paid against** | the resource URL, the amount, the `payTo`, the asset, the network and `maxTimeoutSeconds`, so the price is checkable before they pay anything |
| **and what it does NOT prove** | *that the signal is good, or that the engine is correct.* **A sample proves the rail works, not the product. Saying so is part of the sample.** |

**WHICH ROUTE, and this document named the wrong one until 29.12.2026.** *It said `/api/v1/signal`
at $0.01 throughout. The route that was actually sampled is **`/api/v1/since` at $0.005**, for
three reasons, in the order they decided it:*

1. **it is the route this section's own arithmetic is about** (§3 below), and the one §CD told them
   to point an agent at;
2. **it is the route whose answer is about the payer** — it returns what changed since *their* last
   settlement, so a body they can compare against their own payment is a stronger sample than a
   market snapshot that is identical for every buyer;
3. **and it is half the price.** The demo wallet held 0.001515 USDC and the gas wallet 0.007292,
   which is **0.008807 in total — less than the $0.01 the named route costs**, so the route this
   document specified could not have been sampled at all without moving money out of the published
   `payTo` receiver. **A promise that can only be kept by an unexplained outflow from the published
   receiver is worth less than a cheaper sample of the route the reader would use anyway.**

**HOW THE SAMPLE WAS PRODUCED, so it is not a hand-built artifact:** *one real paid call from our
own demo buyer wallet to our own route, the body captured exactly as served, and the digest, the
timestamps and the settlement hash published together — the script is the caller, not an editor.
It costs us $0.005 and it is the only honest way to produce a sample that is a measurement rather
than a description.* **And the call is our own money to our own receiver, so it proves the rail
moved and proves nothing about demand: the artifact says that in its own `what_this_does_not_prove`,
above the fold.**

**AND THE ONE THING WE WILL NOT DO**, restated because it will come up: *we will not sign or bundle a
receipt for a payment that is not ours.* **A receipt attesting that Kristo served something is honest;
a receipt attesting that somebody else's payment is good is a claim about a party we cannot see.**

---

## 3. What we told them about the arithmetic, so nobody is surprised later

```
/api/v1/since at $0.005
  every 5 minutes   288/day   $1.44/day   ~$43/month
  every hour         24/day   $0.12/day   ~$3.60/month
their pilot principal: $1,000  ->  $43 is 4.3% of it, which is too much for a data line
the realistic band: $3-14 a month
```

**And the value that is not money, stated plainly because it is the reason this matters more than the
revenue:** *they would be the first agent that POLLS us — which is the first real test of
`/api/v1/since`, and the first recurring payment this service has ever had.* **Our entire lifetime
revenue is $3.55 and our repeat-payer rate, with exclusions applied, is 26.7% of fifteen external
payers.**

---

## 4. And one thing their own offer taught us

*Their `demo_prompts.executed_self_test_1` carries `truth_label: SELF_TEST_NOT_EXTERNAL_REVENUE`.*
**They label their own demo traffic as demo traffic.** *Their revenue disclosure reads $0.002 lifetime
external from two paid canary receipts and $0 organic.*

**That is the same disclosure we publish about ourselves and ours is not better.** *When we send the
sample, the sentence to include is the one already sent: that our ten external payers in thirty days
include none that returns, and that their honesty about their own numbers is the reason we are
comfortable publishing beside them.*
