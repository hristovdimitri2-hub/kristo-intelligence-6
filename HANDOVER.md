# HANDOVER

**This is the public summary. The full running record is private.**

---

## Why this file is short

The full `HANDOVER.md` — 24,967 lines of running notes — is kept in
**`kristo-intelligence-data`**, a private repository. It was removed from this one on **19.12.2026**,
together with the data files it described, in a history rewrite.

**The code stays public; the data does not.** That split is deliberate and it is the same rule the
service applies to its own routes: *a thing that answers a question about somebody's business is not
the same thing as the code that answers it.*

What the full record contains and this one does not:

* **payer and settlement profiles** — who pays, how much, how often, and which wallets are ours;
* **the census snapshot and its monthly archive** — *the archive is the part that cannot be rebuilt:
  the current month can be regenerated from public sources by anyone patient, but "what changed since
  November" exists only because somebody took the picture;*
* **internal analysis of counterparties**, written while the positions were still open;
* **operational notes about a retired key**, including the instruction never to publish that it was
  lost.

**No private key, no seed phrase and no credential is in either repository.** A scan of all 1,287
commits on 19.12.2026 found none: *the one PEM-shaped line is a 30-character code reference with no
body, and the two `PRIVATE_KEY=` occurrences are placeholders.*

---

## What this project is

**Kristo Intelligence** — pay-per-call market data for AI agents, on Base, settled in USDC through
x402. No signup, no API key.

```
https://kristo-intelligence-api.onrender.com
```

**Fourteen paid HTTP routes** from $0.005, and **eight MCP tools** over a streamable-HTTP endpoint at
`/mcp`. Plus one product priced by the report rather than by the call: a receiver check at $25, which
answers *"what is happening to this address"* for a caller who names their own.

**Every figure the service publishes states its own denominator and its own limits.** That is not
decoration: it is the product's argument, and the route descriptions carry it because a number
published without its limits is the number that misleads.

---

## Where to read more

| document | what it is |
|---|---|
| `README.md` | what the service does, the routes, and the prices |
| `docs/SESSION_PROTOCOL.md` | how a session starts, and the habits that keep it honest |
| `docs/INDEX.md` | the map of the public documents |
| `docs/JOINT_NOTE_DRAFT.md` | a note two sellers publish together about their own books |

**The private repository is not mirrored anywhere public.** *A clone made before 19.12.2026 still holds
the old history, and that cannot be undone — which is why the removal was done when it was.*

---

*Last updated: 19.12.2026.*
