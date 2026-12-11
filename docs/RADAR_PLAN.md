# The radar — what is reachable today, measured, and what it would take to read X

**Asked for by the owner on 11.12.2026:** *"there should be access to that X page, or a radar that sweeps
everything connected to our topic and reads it. For me that is mandatory."* **This file is the measured
answer, not a promise: which sources actually answer this machine, which do not, and what the radar can
therefore be.**

## What answers, and what does not — probed 11.12.2026

| source | result | usable |
|---|---|---|
| `api.github.com/repos/x402-foundation/x402/issues` | **200**, 10 items | **yes** — the standards body we are already in |
| `api.github.com/repos/x402-foundation/x402/commits` | **200**, 5 items | **yes** |
| `api.github.com/repos/coinbase/x402/commits` | **200**, 5 items | **yes** |
| `x402scan.com` | 200, HTML 2.2 MB | yes, with parsing |
| `docs.payai.network` | 200, HTML | yes |
| `blog.base.org` | 200, HTML | yes |
| `reddit.com/r/x402/new.json` | **403** | no |
| `reddit.com/r/x402/new/.rss` | **404** | no |
| `reddit.com/r/defi/new/.rss` | **429** | no |
| **X** | no credential, and the official API is a paid tier | **no** |

**So the honest shape of it: the half of the ecosystem that lives on GitHub and on the projects' own pages
is readable and can be swept daily. The half that lives on X and Reddit is not readable from this machine
at all** — *and Reddit is not merely blocked, it is hostile in three different ways at once (403 on JSON,
404 on RSS, 429 on the second request), which is worth knowing before anything is built on it.*

## What the radar can be, with no credential and no cost

**One script, one digest, the same three lines the mailbox report uses** — *what happened → is it for us →
what we do* — over:

1. **The x402 Foundation's own activity** — new issues, PRs and commits in `x402-foundation/x402`. *This is
   the standards body whose threads this project already answers in, and its activity is the earliest
   signal of where the protocol is going.*
2. **`coinbase/x402` and the PayAI organisation** — the two parties whose crawlers read us 10,001 and
   9,252 times.
3. **Our own rows in the directories** — a diff of what x402scan, x402-list, 402reviews, Serverdex and
   Glama publish about us, against what we serve. *That is the check that has caught a stale description
   or a wrong price on five surfaces this week.*
4. **The projects' own pages** — PayAI docs, Base blog, the CDP x402 docs.
5. **`web_search` on the day's x402 topics, run in-session** — which is how the Sipiteno payability study
   and the TRM Labs figure surfaced today, *and the only route that has ever reached X content at all,
   through what other sites quote.*

## What it would take to read X itself, and the decision that is the owner's

* **A paid X API tier** — the honest order of magnitude is a hundred dollars a month, against a service
  that has earned $3.54. **Not recommended.**
* **A credential from the owner's account** — technically possible, and it would let a session read the
  timeline he is reading. *It is also a credential with more reach than anything else this project holds,
  and today's lesson about the Render key applies to it.*
* **What is already happening and costs nothing: he forwards what he sees.** *That is not a workaround for
  a missing radar — it is the radar's human half, and it is why today produced five ecosystem items, three
  of which changed what this project believes.*

**The recommendation: build 1–4, keep 5 as an in-session habit, and treat X as a channel the owner reads
and forwards.** *A radar that covers the readable half honestly is worth more than one that claims to
cover everything and silently misses the half it cannot reach.*
