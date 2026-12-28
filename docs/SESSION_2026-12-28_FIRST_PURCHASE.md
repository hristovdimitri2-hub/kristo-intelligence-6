# 28.12.2026 — the first thing this project ever bought over its own rail

**At 07:27 UTC this service paid $0.05 in USDC on Base to `x402apis.com` and bought a sponsored slot
for `/api/v1/verify-seller`.**

    ok        true
    id        10
    endpoint  9069   "Kristo x402 seller audit"
    amount    $0.05
    shown_on  https://x402apis.com/  and  https://x402apis.com/categories/crypto

    receiver balance before   2.705000 USDC
    receiver balance after    2.655000 USDC      → exactly 0.05, and nothing else moved

**EVERY OTHER PAYMENT THIS ADDRESS HAS EVER MADE WAS TO ITSELF.** *Nine of the twenty-five wallets that
have touched this rail are in the ledger as `own_key` -- `scripts/phase1_paid_call.py` paying our own
paywall from `demo_private_key.txt` to exercise the flow and trigger Bazaar indexing.* **That is a
self-test wearing a customer's clothes.** This one is different in the only way that matters: the money
left, and somebody else received it.

**And it was bought with revenue.** *The 2.705 USDC in that wallet arrived as payments from strangers,
so the chain of events is: a stranger paid us, and we spent part of it on the rail that carried it.*

---

## What it cost to try, and the four defects found on the way

**The first attempt failed, and every failure was on the buyer's side of a 402.** *This project has spent
months verifying that its wall can be READ -- every crawler parses the challenge and the routes stay
listed -- and had never once exercised PAYING one.*

**1. Cloudflare refused the client outright.**

    Error 1010: Access denied — browser_signature_banned

*Fixed by naming the client honestly -- `kristo-x402-buyer/1.0 (+url)` -- rather than impersonating a
browser.* **A payment from an unidentified script is exactly what a directory is right to refuse.**

**2. The envelope was v1-shaped on a v2 challenge.**

    {"error": "No matching payment requirements"}

*We sent `scheme` and `network` beside `payload`.* **The v2 schema wants `accepted`: the whole
`accepts[0]` block echoed back, because the server compares the requirement the payer accepted against
the requirements it issued.** *That message is literal rather than vague, and it took a refusal to read
it properly.*

**3. The base64 encoding was wrong, and the answer was already in this repository.**

*`packages/x402-client-python/kristo_x402_client/__init__.py` carries this exact measurement, dated
04.12.2026:*

    base64url, padding stripped     -> 400 {"error":"invalid_payload"}
    standard base64, stripped       -> 400 {"error":"invalid_payload"}
    standard base64, WITH padding   -> 200, settled on chain

**"Measured 04.12.2026 by paying a real seller with our own money."** *This project paid an outside
seller once before, learned exactly this, wrote it into the client it publishes -- and the new script
hand-rolled `urlsafe_b64encode(...).rstrip("=")` anyway.*

**4. Four fields inside the signature were subtly different from our own working payer.**

    our _buyer_pay.py        the new script
    validAfter   0           now - 60
    validBefore  now + 55    now + maxTimeoutSeconds
    types        no EIP712Domain block
    accepted     dict(acc)   rebuilt field by field

*CDP refused all of it with `Error at "/paymentPayload/pay…"` -- a complaint that names the `payload`
field itself and says nothing about which part.* **Copying the working script's shape exactly made it
settle on the first try.**

---

## The lesson, which is worth more than the $0.05

**A WORKING EXAMPLE BEATS A CORRECT SCHEMA, AND WE HAD BOTH.**

*The library's `PaymentPayload` model was read, understood, and followed -- and it produced four
differences from the payer this repository already had, tested, and documented.* **The schema said what
a payload IS; `scripts/_buyer_pay.py` said what a payload has to BE for a facilitator to accept it.**

**AND THE SENTENCE THAT EXPLAINS WHY THIS WAS INVISIBLE FOR THREE MONTHS** is in our own client's
docstring:

> "A lenient server -- ours included, which decodes both alphabets -- hides the defect completely, so it
> was invisible from every test we had. **A client that only sends the form its own server happens to
> accept is a client that fails on the first seller who reads the spec strictly**, and nothing in the
> exchange explains why."

**OUR WALL IS LENIENT, AND THAT IS A PRODUCT RISK RATHER THAN A KINDNESS.** *Every test in this
repository pays us with a header we accept.* **None of them asks whether the header a STRICT seller
would reject also works here** -- so a buyer using our own published client could ship something that
works against us and fails twice before lunch on the next endpoint.

**THE OPEN QUESTION WORTH MORE THAN THE SLOT:** *we could not pay a standard endpoint with a hand-built
envelope in four attempts.* **Can a standard client pay us?** *That is testable against our own 402, and
it is the half of compliance this project has never checked.*
