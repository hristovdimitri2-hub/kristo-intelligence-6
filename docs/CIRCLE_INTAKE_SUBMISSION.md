# The Circle Agent Marketplace intake — submission block (29.12.2026)

**Why this file is a block and not a sent form.** *The owner approved the submission on 29.12.2026. The
route is the intake form their own "Get listed" page names — `https://forms.gle/7YFzvdmMcn1JH5tF6`,
redirecting to a `docs.google.com/forms/d/e/1FAIpQLSeVGlFm-rglBEd8nPqWTdbg2XIe8jY7dd43iFC-FhP2WANQvQ/viewform`
— and **that form is never served to an anonymous client.** *Measured three times:* **HTTP 401 to a bare
request**, **HTTP 401 again on a later attempt**, and **once HTTP 200 to a browser-like request whose 1.25MB
body contained no `entry.` field ids and no form renderer at all** — *a sign-in wall rather than the form.*
**No field could therefore be read, and a submission could not be built, let alone sent: it is a person with
a browser, and the person is the owner.** *The first wording of this paragraph said "answers 401 to an
anonymous caller", which was the first measurement and not the whole one; the three attempts above are what
the record keeps.* **No alternative channel exists:** the whole Circle developer
documentation index (66KB of `llms.txt`) contains **no `mailto:`, no `support@`, no `contact` line at all**,
and the seller page names only the form.

**So the remaining work is paste, and this file exists to make it one sitting. Every value below is live
as of 29.12.2026.**

## The values

| field | value |
|---|---|
| Endpoint URL | `https://kristo-intelligence-api.onrender.com` |
| Payout wallet address | `0xB4FcF8ef52b5DC275924AeD2baE94FE6cb7fC844` |
| Short description | `Kristo Intelligence — pay-per-call market intelligence for AI agents over x402: on-chain seller verification, whale-flow, demand census and settlement analytics. 13 paid routes, $0.005 to $25 per call, USDC on Base. No keys, no signup: the agent hits the 402 and pays.` |
| OpenAPI specification | `https://kristo-intelligence-api.onrender.com/openapi.json` |
| Discovery card | `https://kristo-intelligence-api.onrender.com/.well-known/x402` |
| Category | `FINANCIAL_ANALYSIS` |
| Tags | `x402`, `crypto`, `market-data`, `onchain`, `settlement`, `defi` |
| Website | `https://kristo-intelligence-api.onrender.com` |
| Payout wallet | `0xB4FcF8ef52b5DC275924AeD2baE94FE6cb7fC844` (sanctions-screened during review — the owner approved this on 29.12) |
| Contact | `hristovdimitri2@gmail.com` |
| Price range | `$0.005 – $25.00 per call` |
| Networks accepted today | `eip155:8453` (Base) — and Arc is being added as a second accepted network the same evening |

**If a field asks for the number of endpoints: 13** — *thirteen distinct paid behaviours, measured by
`scripts/circle_discovery.py`'s sibling `scripts/unpaid_probe_host.py`, which calls all thirteen unpaid and
compares each challenge against the published price. Not twenty-one: the seven aliases are the same
handlers under a second path, and this project has already sent one correction to a directory over that
distinction.*

**If a field asks what makes the service different, the honest one-line answer is the delivery record:**
*`https://kristo-intelligence-api.onrender.com/api/v1/settlements/export` is free and pinned — one row per consumed claim with `settled` beside
`delivered` and a sha256 over the canonical rows.* **It read 220 settled / 211 delivered / 9 never
delivered on 29.12.2026, and Arc's own 18.12 article tells sellers to publish exactly that.** *It is also
the one column their catalogue has no field for.*

## What happens after it is submitted

1. Circle reviews it manually and sanctions-screens the payout wallet.
2. On approval the service appears in `agents.circle.com/services` and in the public Discovery API
   (`GET https://api.circle.com/v2/x402/discovery/resources`), and is health-checked continuously — *so it
   stays listed only while it answers.*
3. **Verification, and it is one command either way:** `python scripts/circle_discovery.py --are-we-in-it`
   looks for us by payout wallet, host name and product name. *Before the submission all three read zero;
   after approval at least one must read non-zero, and that is the check rather than an announcement.*

**Third-party alternative found while looking, recorded and not used:** *Circle's seller-integration page
names four platforms that onboard x402 sellers, and one of them — **Proceeds (`myproceeds.xyz`)** —
"helps sellers accept agent payments on Arc and other blockchains", which is precisely the second rail this
session is adding by hand.* *If Circle's review is slow, that is the channel to read next; nothing was
submitted to any of them.*
