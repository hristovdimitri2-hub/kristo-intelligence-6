# The Pharos package — ready to send the same day they say yes

**Status: PREPARED, NOT SENT.** *The promise in section CB was verbatim: "If you still want the sample
and the licence note, they go out the same day you tell me where to send them."* **This is that
package, written in advance so the promise is keepable rather than aspirational.**

---

## 1. The licence note — one paragraph, as promised

> **The signals and market data served by Kristo Intelligence are provided for the internal use of the
> licensee and its agents. You may read them, act on them, store them, and pass them to your own
> systems and clients. You may not resell them as a data feed, republish them as your own product, or
> represent them as a third party's measurements. Attribution is welcome but not required. The data
> comes with no warranty of accuracy or fitness, and it is explicitly not financial advice — our own
> published track record is a losing one and it travels with every response so you can see that before
> you act. Either side may end this at any time; nothing is prepaid and nothing is owed on termination.**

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
| **the exact response body** of one `/api/v1/signal` call, byte for byte | `sha256` computed over the raw bytes as served, printed beside it |
| **the timestamp** | in the body (`issued_at`) and in our own record (`consumed_at`), so the two can be compared |
| **the settlement transaction** | the tx hash on Base, and the `AuthorizationUsed` nonce in the same transaction — *the EIP-3009 field that identifies a payment, which we learned is the only one that does* |
| **the 402 challenge they would have paid against** | the resource URL, the amount, and the `payTo`, so the price is checkable before they pay anything |
| **and what it does NOT prove** | *that the signal is good, or that the engine is correct.* **A sample proves the rail works, not the product. Saying so is part of the sample.** |

**HOW IT IS PRODUCED, so it is not a hand-built artifact:** *we run one real paid call from our own
demo buyer wallet to our own route, capture the body exactly as served, and publish the digest, the
timestamp and the settlement hash together.* **The call costs us $0.01 and it is the only honest way to
produce a sample that is a measurement rather than a description.**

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
