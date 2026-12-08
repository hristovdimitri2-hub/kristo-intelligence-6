# Ready to post — reply to @notorious_d_e_v (PayAI / 402.org)

**Prepared 08.12.2026. The owner's standing permission covers project correspondence sent in his
name, so the text is here rather than described. Posting needs his X session; nothing here is
published by a session.**

**Every figure below is reproducible from the repository at `21379b0` or from the live service —
check each one before posting, because the first rule is that a number in an outgoing message must
come from the record and not from memory.**

---

## The X reply — 280 characters, and it goes under his post

> You listed records, invoicing and refunds. A seller that publishes all three, checkably:
> /api/v1/refusal-census - free, with a digest of the rows it counted
> /api/sales - gross, refunded and net, separately
> refund_policy in every 402
> 9 paid routes, from $0.005. No signup.

**Length check: 270 characters.** Fits, with room for one more line if it reads better broken
differently.

**And the first version of this file said "300 characters. TOO LONG" — a number WRITTEN rather than
MEASURED.** `AGENTS.md` §2 has the rule for exactly this: *a limit is a number, and a draft has to be
checked against it.* **The check was two lines of Python and I guessed instead, which is the same
defect as every hand-typed figure in this record.** A shorter variant, at **231 characters**, in case
the first reads too dense:

> You listed records, invoicing, refunds. A seller publishing all three, checkably:
> /api/v1/refusal-census (free, with a digest)
> /api/sales (gross, refunded, net - separately)
> refund_policy in every 402
> 9 routes from $0.005, no signup

---

## The longer version, if he wants a post rather than a reply

**`@notorious_d_e_v`'s checklist — discovery, delivery, security, trust, records, invoicing,
refunds, sovereignty — is the right list, and it is the reason this is worth saying out loud: one
seller publishes all of it, and the numbers it publishes say how small the market still is.**

> "If there are no transactions, there is no market" — agreed, and that is the part worth being
> honest about.
>
> We publish the three you named as the deal's hard parts.
>
> **Records.** A free endpoint, no wallet needed: the paywall's refusals, classified, over a stated
> window, with a sha256 digest of the exact rows counted. A timestamp says when you read it; a
> digest says what you read.
>
> **Invoicing.** `/api/sales` separates gross from refunded from net, and publishes the window its
> rows cover — because a settlement is money moved and a delivery is not the same thing.
>
> **Refunds.** Every 402 carries the policy: what qualifies, how it is paid, the precedent with its
> exact amount, and what does NOT qualify. The quality of a correct delivery is not covered, and it
> says so.
>
> Nine paid routes, $0.005 to $0.25, USDC on Base. No API key — the 402 is the checkout.
>
> **And the honest number, since you asked for transactions:** lifetime external revenue is 0.326
> USDC, and roughly nine tenths of that is other people measuring us rather than buying. We are the
> market's median, not an exception to it. That is why we publish the refusals — a market whose
> failures are invisible cannot be fixed.

---

## What NOT to claim

* **Do not claim demand.** Lifetime external revenue is 0.326 USDC, and the record shows ~90% of it
  is not customers. The post above says so; keep it.
* **Do not quote the funnel.** `P0.0d` is open: the published paid-route and delivered figures
  cannot be reproduced yet, and Plainsight was told exactly that rather than given a number.
* **Do not claim the MCP tool count is nine.** It is eight; `/api/v1/endpoint-demand` is
  deliberately not an MCP tool yet because the registry's 4096-byte cap needs 291 bytes trimmed
  first. Say "nine paid routes", which is true, and not "nine MCP tools", which is not.
* **Do not offer escrow or dispute windows.** The market data says our band is where the error costs
  less than the wait, and Stabledrop's own author says the same.

---

## Why this contact is worth the reply

* **He builds `@PayAINetwork`** — the facilitator we are already listed with — and is an active
  contributor to `@402.org`.
* **5,414 followers and a 3,800-member community**, and his post is a public call for exactly the
  things we publish.
* **His list and ours agree, item for item** — and the agreement is not a coincidence: both come
  from having run the rail and watched what breaks.
* **And it is a two-way door.** `wg-identity#58` — the signed receipt bound to the request — is the
  seller-side half of what SashSail's directory does for the buyer's side, and it is the idea his
  own checklist implies.
