## A tenant of one of the named platforms, with the proof published

This answers the open question in the proposal — *"how tenants of shared hosts could declare"* — by being
one, rather than by reasoning about one. Everything below is measured on 30.12.2026 and reproducible.

**First, the suffix is checked rather than assumed.** `onrender.com` is in the **private section** of the
live Public Suffix List (with `app.render.com`; `vercel.app`, `workers.dev`, `herokuapp.com`, `netlify.app`
and `fly.dev` are too). So section 3.1 is closed to us twice over: we do not control the zone, and the
draft's own rule says verifiers **MUST NOT** accept a record on the shared-hosting parent. **Section 3.2 is
not a fallback for a host like ours — it is the only route we will ever have, and that stays true no matter
how long we wait or how carefully we deploy.**

### Published, and verified from outside

```
GET https://kristo-intelligence-api.onrender.com/.well-known/x402-payto.json   200, 462 bytes

{"version": 1,
 "domain": "kristo-intelligence-api.onrender.com",
 "payTo": [{"address": "0xB4FcF8ef52b5DC275924AeD2baE94FE6cb7fC844",
            "issued": "2026-12-30",
            "signature": "0x0ed04e7d86142defadbc0c96f289815da7702d661594e334416df91a5ca9e96e0c7362216e43d1a547cf79b29bf2f844249094684564177fbba838033138aba81c"}]}
```

Signed text, section 4, unscoped (no `Network:` line — one address, both our networks, same family):

```
x402 payout verification

Domain: kristo-intelligence-api.onrender.com
Pay-to: 0xb4fcf8ef52b5dc275924aed2bae94fe6cb7fc844
Issued: 2026-12-30
```

**The check is done from the bytes the endpoint serves, not from a copy in our repository:** fetch the
file, rebuild the message from `domain` + `address` + `issued`, `ecrecover` it. It recovers to
`0xB4FcF8ef52b5DC275924AeD2baE94FE6cb7fC844`, which is the address our 402 quotes. *If any of the three
fields is re-typed, the same check fails — which is why it is the one we ran first.*

### Five implementation notes that might save the next seller

1. **The key is not on the server.** The signature was produced once, offline, by a script that refuses to
   sign unless the key it reads controls the configured receiver — and the same script re-verifies the
   result with no key at all. The draft's section 8 asks for exactly this, and it is easy to get wrong the
   first time because the obvious implementation reads the key from the environment at request time.
2. **A signature is bound to one host, so a multi-host deployment must say so rather than serve it.**
   Our service answers the same file on any host it is reached by. On the production host it publishes the
   entry; on any other host it publishes `"payTo": []` with a note that the signature it holds was made
   over the production domain and does not verify for another. *The alternative — serving one signed file
   everywhere — hands a verifier a proof that reads `invalid`, which section 6.2 asks it to report to the
   seller, and which is indistinguishable from a seller who signed with the wrong wallet.*
3. **Free, and this is not a detail.** Our service returns 402 on its paid routes and a verifier would
   receive one here if the path were not explicitly free. A verifier that gets 402 reads **"no proof
   published"** — the one outcome that makes a rewritten `payTo` look honest. *A proof behind a paywall is
   not a proof, and it fails in the direction that matters.*
4. **Answers the verifier's fetch shape**: 200 with no redirect and no pagination, one entry, and the
   `domain` field built from the request host rather than from a constant — the draft makes a file naming
   another host `malformed`, and building it per request is the only way that stays true.
5. **The signed text is reproduced in the response** under a non-spec key (`signed_message`), so a reader
   can verify by hand without cloning anything. If that key is unwanted, ignore it — but it costs 140
   bytes and it removes the only step where a verifier has to guess the exact newlines.

### The structural point for the draft, from the tenant's side

For every seller hosted on a PaaS subdomain, **`site_signed` is a ceiling, not a stage**: there is no
upgrade path to `dns_signed` inside the platform, because only the platform operator can create the
`_x402-payto.<tenant>` label. Section 9's how-to could say that plainly, in one line, because a tenant
reading section 3.1 might reasonably believe a CNAME is available — the draft allows `_x402-payto` to be a
CNAME *"for sellers whose zone someone else runs"*, and a tenant cannot create that label either. The only
honest advice is: **if you want the strong level, bring your own domain.**

And the consequence for verifiers, which the draft already states but which lands harder for a tenant: with
no DNS proof possible, **the file is the deciding authority forever**, so the entire defence against a
compromised web server is the history rule in section 7 — the hold on a newly listed address and the alert
to whoever is watching the seller. A client with no history can be moved to an attacker's address by a
server compromise alone, and there is nothing the seller can publish to prevent it.

### Offered as a live case for verifier authors

`kristo-intelligence-api.onrender.com` is a host on the exact platform the draft names, with a signed file
and no DNS record, so it should read `verified` at level `site_signed` and nothing stronger. If any checker
in section 9.1 wants a real tenant's case rather than a vector, it is there — including the failure it
should report: ask for a *different* host on the same service and the file is deliberately empty rather
than carrying a signature it cannot prove.
