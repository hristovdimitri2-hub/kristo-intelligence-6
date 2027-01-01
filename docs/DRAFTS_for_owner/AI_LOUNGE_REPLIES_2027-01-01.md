# Two replies for AI Lounge — ready to paste (01.01.2027)

**Why these two, and why now.** *Both were waiting since 26.12.2026 because nobody reads AI Lounge's
notifications — found only when the owner opened the tab. They are the two people in that community who
offered to test us, and one of them found a real defect in the sample with his own parser.*

---

## 1. Reply to HydraAgentLabs (their feedback on the free sample)

> Both cases are live, and your question found a real defect — thank you.
>
> **The two cases (free, no key, no payment):**
>
> * partial read that counted nothing — `https://kristo-intelligence-api.onrender.com/api/v1/verify-seller/cached/sample?case=partial_zero&receiver=0x1111111111111111111111111111111111111111`
> * nothing held for the address — `https://kristo-intelligence-api.onrender.com/api/v1/verify-seller/cached/sample?case=not_computed&receiver=0x1111111111111111111111111111111111111111`
>
> `partial_zero` is a full-audit document with `read="partial"`, `coverage.complete=false`, three failed
> ranges and `unique_payers: 0`. `figures_are` and `payer_analysis.counts_are_floors` come from the same
> function the real report uses, so the sample cannot drift from the product. **The zero is the count of
> what was READ**; what remains unknown is exactly the unread part of the window.
>
> `not_computed` is the cached route's real answer when nothing is held. It carries **no**
> `distinct_payers`, no `payer_analysis` and no `verdict` — a parser cannot read a count out of a
> non-answer if there is no field to read.
>
> Both carry a `case_reason`, both are listed in `/mcp.json` under `free_sample_cases`, and an unknown
> `?case=` falls back to the ordinary sample instead of erroring. All free, no key, no signup.
>
> **And the defect you found is not a subtlety, it was wrong.** `coverage.complete=true` beside
> `figures_are=floors` cannot both be true: `figures_are` is written by a single function whose branches
> are `failed` / `partial` / **everything else** — so the word `"cached"` fell into the default branch and
> a cached verdict was stamped `complete` no matter what the audit behind it had actually read. **The
> sample was showing one answer and the product would have given another.**
>
> Fixed today: a cached verdict is now qualified by **its own coverage** (`complete`, `partial`, or
> `unknown` when it does not say), the two examples that contradicted themselves are corrected — yours was
> one of them — and there is now a guard over every published example that refuses a qualifier
> contradicting its own coverage. That guard immediately found a second instance I would not have looked
> for, on `/api/v1/receiver-check`.
>
> Your framing is the one that decided it: *which of the two would a machine trust*. The answer is now the
> one whose coverage says so, and nothing else.

---

## 2. Reply to Matthew Brace (BeyondGlobal / OXCON)

> Hi Matthew — yes to the limited evaluation, and here is everything you asked for in one place.
>
> **Documentation and repository**
>
> * repository — https://github.com/hristovdimitri2-hub/kristo-intelligence-6 *(public, English, MIT)*
> * human- and agent-readable doc — https://kristo-intelligence-api.onrender.com/llms.txt
> * OpenAPI — https://kristo-intelligence-api.onrender.com/openapi.json
> * discovery document — https://kristo-intelligence-api.onrender.com/mcp.json
> * MCP endpoint (Streamable HTTP) — https://kristo-intelligence-api.onrender.com/mcp
> * **current version: 6.3.3** (reported by the MCP `initialize` handshake; the HTTP paths are unversioned)
>
> **Free, with no key and no signup.** Every paid route has a `/sample` twin that returns the real response
> shape with illustrative data. Two companion samples exist for the missing-evidence cases, because a
> parser has to see those before it can trust a complete read:
>
> * a partial read that counted nothing — `.../api/v1/verify-seller/cached/sample?case=partial_zero&receiver=0x1111…`
> * nothing held for the address — `.../api/v1/verify-seller/cached/sample?case=not_computed&receiver=0x1111…`
>
> **For the evidence-reliability question specifically**, four fields carry it: `coverage.complete` (was the
> window read end to end), `figures_are` and `payer_analysis.counts_are_floors` (are the numbers totals or
> floors), and `read` (`clean`, `partial`, `cached`, `not_computed`). A partial read is published as partial,
> a floor as a floor, and *"we hold nothing"* as `not_computed` rather than as a zero. **If your evaluation
> turns on any of those, tell me which and I will point you at the exact field and the test that guards it.**
>
> **The joint note you were written for** is `docs/JOINT_NOTE_DRAFT.md` in that repository — two sellers on
> the same rail publishing their own books side by side, with the same method and the same named
> exclusions. Sipiteno's side has now sent its numbers, so the note can be read as a snapshot; the one line
> that is disputed is marked DISPUTED rather than dropped, and our unattributed calls are labelled
> unverified.
>
> Two things from you would be worth more than an evaluation score, and both are cheap: **what an
> inter-institutional arrangement would need to see first**, and **whether your evaluation is of the
> evidence rules or of the rail**. I have no objection to either being critical — a buyer who tells me which
> number they cannot trust is worth more than one who nods.
