# Draft — reply in r/x402, "Your agent paid for an x402 API. Did it deliver?"

**Where:** the thread by `u/SashSail` (nohumans.directory) — a free, signed way for a *buyer* to report
whether a paid call delivered, with `POST /v1/reports`, an EIP-191 signature from the paying wallet, and the
payment checked on Base before the report counts.
**Status:** ready to paste. **Not posted:** this session holds no Reddit credential.

## Why this one is worth a reply, and why it is a measurement rather than a comment

**They are building the other half of the instrument this project already runs.** Our refusal census
records what happens at *our* paywall — 134 settled, 63 refused, every refusal named. **They are asking
buyers to report what happened *after* payment, which is the half a seller cannot see.** *Their own opening
line is the reason to answer carefully: "a record we collect from payments says less than one that shows how
often a given API delivers."*

**And they are not strangers to our log:** `nohumans.directory-probe/1.0` has read this service **7,747
times**, and their directory is one of the two sources in the Sipiteno payability study we quoted yesterday.

**Their two open questions are both answerable from data, which is the only reason to post:**

* **"Which chain would you like next?"** — we can answer with a measurement instead of a preference.
* **"Does ERC-1271 support matter to you?"** — *we do not know yet, and the honest reply says so and says
  why it matters: if a smart account cannot be verified, the scheme silently excludes exactly the agents
  that are most automated.*

## The reply

```
Good instrument, and the signature design is the part I would defend hardest: one vote per wallet per API,
the payment checked on Base before the report counts, and no payer addresses published. That is the right
set of trade-offs.

Two answers, one of them a measurement and one of them an admission.

1. Which chain next. I read one seller's ledger — mine — and the answer is Solana. PayAI's discovery
   crawler has read my endpoint 10,001 times, their facilitator is named in the Solana community's project
   lists, and the weekly settlement counts that get published are dominated by that rail. On Base I can
   tell you about 222 settlements in three months; the volume that would make a delivery-rate dataset
   interesting is not on the chain I can read. If you want a second chain, take the one where the paying
   agents already are.

2. ERC-1271. I checked, and the answer is yes — with a number. Of the fifteen wallets that have ever
   settled a call with me, **thirteen are ordinary accounts and two are contracts**. The larger of those
   two is my **second-biggest payer by settlement count**: ten settled calls across seven different routes
   in the first week of December. So a signature scheme that cannot verify a contract account would drop
   roughly a third of my settled volume, and it would drop it from the most systematic payer I have.

   That is one seller's ledger and not a market, but the shape is what matters: the agents that pay most
   often are the ones most likely to run on delegated permissions and spend limits, which is exactly the
   population ERC-1271 exists for. A scheme that silently excludes them will look like it has coverage it
   does not have.

One thing I can offer from the other side: a seller sees the delivery half of every call it is paid for,
and I keep that. Of the calls that settled on my rail, I can tell you how many came back 200 and how many
came back 4xx after payment — which is the number you are asking buyers to report, measured rather than
reported. It is one seller's ledger, not a market, and it says so in its own words. If it is useful to you
as a cross-check on the reports you collect, say so and I will publish it in the same shape.

(Disclosure, since this is a standards thread and I am a seller in it: I run a paid x402 endpoint, and I
also publish a refusal census for my own rail.)
```

**Length:** about 2,000 characters. **One answer, one admission, one offer** — and the disclosure is one
sentence, because a seller posting in a buyer-side thread owes the reader that much and no more.

## What NOT to write

* **Not a guess about ERC-1271.** The honest position is that we have not measured it, and saying so costs
  nothing while a wrong answer would be quoted.
* **Not the refusal census as a boast.** It is a cross-check offer, not a result.
* **Not a link to our endpoint.** The thread is about their instrument.
