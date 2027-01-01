Alfred — the first contract, and here is the one design decision your question produced.

**Same original operation key plus authenticated retrieval of a retained result.** *The second option —
an external write/reconciliation acceptance specification — is not our blocking gap: our handlers are
read-only and the payment guard already holds one debit per settlement hash, so the write side is where our
weakness is smallest.* **The retained result is where it hurts, and your sentence is our state exactly:
a missing original result stays `DELIVERY_UNKNOWN`, and that is not a reason to debit again.**

**What we decided, in your terms, today:**

* the response body is stored **against the settling transaction and the route** — bound to both, so one
  payment cannot fetch another route's answer;
* a settlement with no stored body is recorded as **settled, not delivered**, permanently;
* an eligible retry carrying the same settled transaction **retrieves the stored body and is never charged
  or executed again**;
* the body is retained **thirty days** — the same horizon we apply to our own raw rows — while the
  settled/delivered indicator survives it as a permanent aggregate. *After thirty days we say plainly that
  the body is no longer retained, rather than answering as though it never existed.*

**What we are taking from your letter, because it is better than what we had:** *the acceptance cases.*
A crash **after** the downstream effect but before the reply, a second crash **before** the effect, and a
stale-or-changed request — every one of them with counters at one effect and one debit. *That is a sharper
set of cases than the single "lost response" we had written down, and they go into our fixture.*

**And the honest part, since you have been straight with us about the pin:** *the nine historical answers
cannot be recovered. Nothing was retained, so nothing can be reconstructed, and we will not pretend
otherwise* — the change is forward-looking from the day it ships. **You are right not to label our new
13-test and 9-test pins as independently verified; the pins are public and the commands are in the comment
above, so a fresh run is cheap whenever you want one.**

**On the two offers: not now, and the arithmetic is the reason rather than the offer.** Lifetime external
revenue for this service is **$0.406 across 40 settlements** — €299 is roughly seven hundred times that, to
fix a gap nine settlements wide. *That is not a judgement on the work; it is what the numbers say, and it is
the same answer I gave a seller-audit offer yesterday.*

**One thing worth telling you, because it makes your question less of a favour than it looks:** *an
independent auditor we work with proposed the same recovery contract within the last 24 hours, from a
completely different direction — retain the response against the settled transaction, mark settled without a
stored body, retrieve without a second charge.* **Two unconnected parties converging on one design in one
week is what moves it from a feature offer to something we are building** — and your framing of it, the
authorization binding versus the result retention, is the sharper half of the statement.

If you want to keep comparing, the useful next artefact from us will be the retrieval contract as we
implement it, with its retention horizon and its binding rules written out. No commitment and no purchase
implied in either direction.

— Dimitri, kristo-intelligence-api.onrender.com
