# Xona Merchant — the listing, and what it is for

**Written 21.12.2026.** *A second place this service sells, on a rail that is not ours, opened because
the first place turned out to be invisible.*

---

## 1. What Xona is, in its own words

**Xona Merchant** (`merchants.xona-agent.com`) is the seller side of a Solana agent-commerce platform.
Its own three lines:

> *"Sell an API, a file, or what you know. You set the price."*
> *"Every time an AI agent uses it, the money goes straight to your wallet."*
> *"No Xona fee today, no monthly cost, no minimum payout."*

**The seller rules are one sentence:** *"Sell only what is yours, be honest about it, and nothing
illegal or harmful."*

**Payments arrive in USDC on Solana.** *Xona never holds the money — it goes from the buyer to the
seller's wallet at the moment of purchase, and there is no minimum to withdraw.*

**Measured 21.12.2026: 168 listings from 23 shops**, priced from $0.01 to $0.35 — *one of the 23 shops
is Xona's own demo, and its name spells "studio" in Latin letters and then uses a **Cyrillic kha
(U+0445)** where the "x" should be.* **A homoglyph in a shop name is worth noticing rather than
reproducing, so it is described here instead of copied** — *and the language audit refused the first
draft of this file for containing it, which is the audit doing its job on a character nobody would
have seen.*

---

## 2. What we listed, and why this shape rather than the obvious one

**Live since 21.12.2026:**

```
Checking an x402 seller before you pay it
merchants.xona-agent.com/r/kristo-intelligence/checking-an-x402-seller-before-you-pay
Knowledge · $0.05 per answer · 4,678 characters of notes
```

**The three things Xona offers a seller are "My data", "My API" and "What I know".** *The obvious
choice is "My API" — we have one, and Xona describes it as "you already have a service online, we put
a price in front of it".*

**IT IS THE WRONG CHOICE, AND THE REASON IS A CONFLICT RATHER THAN A PREFERENCE.** *Xona would become
the paywall: the buyer pays Xona on Solana and Xona calls our endpoint. Our endpoint also demands
payment — a Base 402 — so Xona would receive "pay me" from a service it has already charged for.*
**Serving that would need a token-authenticated path on our side, which is a real code change, and it
should not be made until something proves the channel is worth it.**

**"What I know" needs nothing from the service.** *We write the knowledge, Xona generates answers from
it, and we are paid per answer.* **The knowledge is genuinely ours and it is already public: the
method behind `/api/v1/receiver-check` is published, and what we sell there is the live chain read,
not the explanation of how to read it.** *So nothing is given away that was not already given.*

**$0.05, and the reasoning is about the first stranger rather than about the value.** *The marketplace
runs from $0.01 to $0.35; $0.05 matches the norm and matches our own `/api/v1/verify-seller`.* **A
first payment from somebody who is not us is the one piece of evidence this service has never had,
and a lower price maximises the chance of getting it.** *100 answers at $0.05 is $5.00, which is more
than the entire external revenue of this service to date.*

---

## 3. What is still open, stated rather than assumed

* **THE ANSWER QUALITY WAS NEVER CHECKED.** *Step 2 of the flow is "Try" — ask a question and see what
  a buyer would get. The question was chosen ("How can I tell a repeat customer from a relayer?")
  and the step was passed without the answer being read.* **So we do not know whether the platform
  answers well from our notes, and that is the whole product on this rail.** *It is one question and
  it costs nothing.*
* **The Solana wallet is Xona's own, created during setup** (`3MD8…Hr15`). *The FAQ items "Who controls
  my wallet?" and "How do I turn it into normal money?" were named and not read.* **Nothing has
  arrived in it, so nothing is at stake yet, and the answer is owed before anything does.**
* **The $500 USDC campaign running to 28.12.2026** — *for merchants, buyers and creators, divided
  between them. It was not a reason to open the shop and it is not a reason to chase it.*

## 4. Why this exists at all

**It is the answer to a measurement made the same evening.** *On the PayAI discovery list — 24,189
rows, 2,552 distinct hosts — this service appears 14 times, covering seven routes, and **not one of
them is a $25 product.*** **The cheap routes are indexed and the expensive ones are not, which is the
same fact as "613 agents reached a paywall and twenty ever paid": they find what is listed, and what
is listed is what somebody has already bought.** *A catalogue is filled by settlements, not by
declarations.*

**So a second shelf, on a rail that indexes differently, costs one evening and no money.** *Whether it
sells anything is now a measurement rather than an opinion.*
