# The reply to `axveritasprotocol` on PR #4508 — ready to paste

> **SUPERSEDED 29.12.2026 — DO NOT PASTE THIS. There is nothing owed here.**
> This draft answers the question they asked on **11.12**, and that answer was **already posted on
> 18.12** (comment `7848671560`): it adopted their 37-characters-to-29 finding into item 5 of the
> document, quoted the wording, and named their case as the evidence. **They replied to that on 13.12 and
> we spoke last.** Two things in the status line below are also wrong as of 29.12:
> **the classic token CAN post to `x402-foundation/x402`** (measured 11.12, comment `7628767482`), and
> **the six failing checks on this PR are fork/infra noise, not ours** — six runs, each with zero jobs and
> no log, none of them reading `docs/`, with four unrelated forks in the identical state.
> *Kept as the record of what was asked and how it was answered, not as a paste.*
>
> **Second correction, added 29.12.2026 after the pull request was read properly for the first time:
> "nothing owed here" was true of THIS draft and false of the pull request.** A maintainer
> (`mialbu`) had put **`CHANGES_REQUESTED`** on it on **15.12** — a *review*, which lives at
> `/pulls/{n}/reviews` and which no reader in this project had ever fetched — and its first item had
> been announced as done in the 18.12 comment and never committed. **Both items are in the branch now
> (signed `e7312cbbea`), the reviewer is answered in comment `8188031224`**, and the record of that is
> in `HANDOVER.md` §FD and §FG. **Nothing here is owed; something there was.**

**Where:** https://github.com/x402-foundation/x402/pull/4508#issuecomment-7606555963 — a question asked on
our own documentation PR, 11.12.2026 01:30 UTC.
**Status:** ready. **Not posted:** the fine-grained token this project holds can act only inside
`kristo-intelligence-6` (measured 10.12: `403 Resource not accessible by personal access token`), so a
comment on `x402-foundation/x402` needs the owner to paste it or a classic token with `public_repo`.

## What they asked, and what the answer actually is

Their row kept `serviceName = "Axveritas"` after a settled $0.001 call, while **tags and description did
update** and the live 402 carries `resource.serviceName = "Pay x402 without a wallet (Axveritas)"`. They
ask whether `serviceName` is fixed at first indexing, whether a seller can change it, or whether the
documentation should say so.

**The answer that fits both the documentation and their observation is that the row is a snapshot of the
last settled echo — per field.** The docs already say cataloging happens when a facilitator processes a
`PaymentPayload` **that includes the echoed `bazaar` extension**, and that *"a server-side declaration alone
catalogs nothing if no paying client echoes it."* **So a field that did not change is the field the settled
payload did not carry** — which is a client-side echo gap, not a first-index freeze. *That is testable by
them in one place: what their paying client echoes.*

**What could NOT be verified from here, and is therefore not claimed:** our own row's `serviceName` against
the Bazaar's copy of it. The discovery document returned **100 rows** of a population far larger than that,
and our three apparent matches were other sellers. *So the reply says what the documentation supports and
names the one check that would settle it, rather than asserting an indexing behaviour nobody here has
observed.*

## The comment

```
That is a useful observation, and I think it is consistent with what item 5 says rather than an exception
to it — but the distinction matters, so let me state it precisely.

The catalog entry is a snapshot of the last settled echo, PER FIELD. Cataloging is driven by the
`PaymentPayload` a paying client sends, and the echoed `bazaar` extension is what gets written; a
server-side declaration alone catalogs nothing. So a field that did not change is, most likely, a field the
settled payload did not carry — which would make this a client-side echo gap rather than `serviceName`
being frozen at first index.

The check that would settle it is on your side and it is one thing: does your paying client echo the whole
`bazaar` block from the 402, or only the fields it recognises? If it echoes a subset, then the fields it
omits keep their previous value while the ones it sends are refreshed — which is exactly the pattern you
describe, tags and description moving while serviceName stays.

I cannot speak for the facilitator's indexing internals, and I would rather not guess at them. What I can
add to the documentation is the sentence that follows from your case: if a field did not update after a
settled call, check what your client echoed before concluding the index is stale. If you would like, I will
add that line to item 5 — it is your observation and it is worth a sentence.
```

**Length:** about 1,500 characters. **It offers the documentation change rather than claiming the fix**, and
it asks them for the one fact that decides between the two explanations.

## What NOT to write

* **Not "it is frozen at first index."** We have not observed that, and asserting it would put a wrong
  sentence into a specification.
* **Not "the facilitator should fix it."** The evidence points at the echo, and a comment blaming the
  index would be a comment that has to be walked back.
* **Not a link to our own service.** The PR is about the specification.
