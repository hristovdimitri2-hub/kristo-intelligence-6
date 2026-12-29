"""
Kristo Intelligence v6 — Central Configuration
================================================

Single source of truth for critical constants (wallet addresses, RPC
endpoints, AI model selection, etc.).  Every module that needs these
values should import them from here rather than re-declaring them.

The Base fee-receiver address is bound as a HARD fallback so that even
if the environment variable is missing or empty, the system always
points to the correct on-chain wallet.
"""

from __future__ import annotations

import os

try:
    from eth_utils import to_checksum_address as _checksum
except ImportError:  # config се чете и извън пълния venv — identity fallback
    def _checksum(address: str) -> str:
        return address

# ── Base network fee receiver (HARD FALLBACK) ──────────────────────────────
# This is the wallet that receives the per-request micro-fee on Base (the amount
# comes from BASE_FEE_AMOUNT_USD below and is overridden per route by
# X402_PRICE_MAP — never a literal in this comment). It is used unconditionally
# when the BASE_FEE_RECEIVER environment variable is absent or empty.
#
# ROTATED 16.11.2026. The previous receiver (0xd4cdA900…d08f) was the address
# every settlement had landed in since the project began, and nobody held its
# private key: not the machine, not the git history, not the mailbox, not the
# browser wallet, not secrets/. The search is written up in HANDOVER §32, §33 and
# §63. Money could arrive there and never leave, so it was replaced with a wallet
# whose key we hold. The old address keeps whatever landed in it; this constant
# must never point back at it, because that would silently restore a receiver
# nobody can sign for.
# EIP-55 canonical form: every consumer (402 header, body mirrors, manifests,
# tests) inherits ONE spelling from here.
BOUND_BASE_FEE_RECEIVER = _checksum(
    "0xB4FcF8ef52b5DC275924AeD2baE94FE6cb7fC844")


def get_base_fee_receiver() -> str:
    """
    Return the Base fee-receiver address in canonical EIP-55 form.

    Priority:
      1. BASE_FEE_RECEIVER env var (if non-empty)
      2. BOUND_BASE_FEE_RECEIVER hard fallback
    Both paths pass through to_checksum_address so a stale-cased env value
    (e.g. set in Render) can never reintroduce the mismatched register.
    """
    env_val = os.getenv("BASE_FEE_RECEIVER", "").strip()
    raw = env_val if env_val else BOUND_BASE_FEE_RECEIVER
    try:
        return _checksum(raw)
    except Exception:
        return raw


# ── Base network constants ────────────────────────────────────────────────
BASE_RPC_URL = os.getenv("BASE_RPC_URL", "https://mainnet.base.org")
BASE_CHAIN_ID = int(os.getenv("BASE_CHAIN_ID", "8453"))
BASE_USDC_CONTRACT = os.getenv(
    "BASE_USDC_CONTRACT", "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
)
BASE_FEE_AMOUNT_USDC = float(os.getenv("BASE_FEE_AMOUNT_USDC", "0.005"))

# ── Arc network constants: a SECOND accepted rail, added 29.12.2026 ────────
#
# ONE SOURCE FOR TWO READERS, and that is the whole reason these live here rather
# than in `main.py` beside the Base constants. **The envelope that ADVERTISES Arc
# (`main.py::_x402_challenge_core`) and the code that SETTLES it
# (`services/connectors.py::settle_standard_payment`) must agree on the network,
# the asset and the EIP-712 domain**, and two copies of a payment term is how a
# service ends up offering a rail it cannot settle — *a buyer signs against one
# domain while the settle path verifies against another, and the refusal reads as
# the buyer's fault.*
#
# EVERY VALUE WAS READ OFF THE FACILITATOR ON 29.12.2026, not from a blog post:
# `GET x402.arclight.finance/supported` returns `{"x402Version": 2, "scheme":
# "exact", "network": "eip155:5042", "extra": {"name": "USDC", "version": "2",
# "assets": [{"symbol": "USDC", "address": "0x3600…0000", "decimals": 6}]}}`, and
# `/pricing` returns `{"creditUsd": 0.001, "gasMultiplier": 1.3,
# "freeCreditsPerWallet": 1000}`, while `/credits?payTo=<our receiver>` answered
# `{"freeCredits": 1000, "freeCreditsUsed": 0, "freeCreditsLeft": 1000}`.
#
# THE DOMAIN IS NOT BASE'S DOMAIN. Base USDC reports the name `USD Coin`; Arc USDC
# reports `USDC`, and the facilitator "refuses a crossed pair before it reads the
# chain". So the two `extra` objects must never be shared or refactored together.
ARC_NETWORK = os.getenv("ARC_NETWORK", "eip155:5042")
ARC_CHAIN_ID = int(os.getenv("ARC_CHAIN_ID", "5042"))
ARC_USDC_CONTRACT = os.getenv(
    "ARC_USDC_CONTRACT", "0x3600000000000000000000000000000000000000"
)
ARC_TOKEN_DOMAIN_EXTRA = {"name": "USDC", "version": "2"}
ARC_FACILITATOR_URL = os.getenv(
    "X402_ARC_FACILITATOR_URL", "https://x402.arclight.finance"
).rstrip("/")


def arc_enabled() -> bool:
    """Is the Arc rail live right now? Read per call, so one host variable decides.

    *Advertised and not settleable* is the failure this gates: the catalogue would
    tell a buyer we accept Arc, the buyer would sign, and the refusal would be
    ours. It is read in exactly one place for that reason.
    """
    return str(os.getenv("X402_ARC_ENABLED", "1")).strip().lower() not in (
        "0", "false", "no", "off", "")


#: Base RPC endpoints to try IN ORDER when the primary does not answer.
#:
#: Added 06.11 after the payment monitor sat uninitialised for over FIFTEEN hours
#: and never recovered on its own: `_init_wallet` had exactly ONE url to try, so a
#: shared public endpoint that rate-limits (429) took the whole payment-detection
#: layer down with it, roughly 25 retries in a row on the same address. The
#: settlement rail has had a three-deep fallback chain for months; a dependency
#: that the entire inbound-payment path rests on deserves the same treatment.
#:
#: The primary is always BASE_RPC_URL and stays first, so nothing changes for an
#: installation that set only that. Override the tail with BASE_RPC_FALLBACKS
#: (comma-separated); an empty or unset value means the defaults below.
DEFAULT_BASE_RPC_FALLBACKS = (
    "https://base.drpc.org",
    "https://base-rpc.publicnode.com",
    "https://1rpc.io/base",
)


def base_rpc_candidates() -> tuple:
    """Every RPC worth trying: the primary first, then the fallbacks.

    Order-preserving and de-duplicated, so an operator who lists the primary
    again in BASE_RPC_FALLBACKS does not make the monitor dial it twice. Read at
    CALL time rather than import time: the monitor re-initialises on a retry, and
    a rotated endpoint must be picked up without a redeploy.
    """
    raw = os.getenv("BASE_RPC_FALLBACKS", "")
    tail = ([u.strip() for u in raw.split(",") if u.strip()]
            if raw.strip() else list(DEFAULT_BASE_RPC_FALLBACKS))
    out = []
    for url in [BASE_RPC_URL] + tail:
        if url and url not in out:
            out.append(url)
    return tuple(out)


# ── There is no AI-provider configuration here any more ───────────────────
#
# 28.12.2026, the owner's instruction: *"Искам всичката работа, която я върши
# GLM, вече да я вършим тук или да се върши самостоятелно, да не зависим от
# други програми, дали са платени, дали не са платени."*
#
# `GLM_API_BASE`, `GLM_API_KEY` and `GLM_MODEL` lived here. They configured a
# call to OpenRouter (`openai/gpt-4o-mini`) to write a two-sentence market
# bulletin out of three live numbers, and the sentence was shown to a customer
# under the label "AI анализ (GLM)". *So the variables named one provider, the
# endpoint was a second, the model was a third, and the customer was told a
# fourth thing.* The sentence is now built by `services/market_bulletin.py` from
# the numbers themselves: no key, no provider, no prices, and no failure mode of
# somebody else's account. `OPENROUTER_API_KEY` / `GLM_API_KEY` may still be set
# in a deploy environment; nothing reads them.


# ── x402 Product Prices ───────────────────────────────────────────────────
# Single source of pricing truth for all endpoints.
# These defaults can be overridden via environment variables.
KRISTO_STATS_PRICE = float(os.getenv("KRISTO_STATS_PRICE", "0.005"))       # /api/stats
KRISTO_SALES_PRICE = float(os.getenv("KRISTO_SALES_PRICE", "0.005"))       # /api/sales
KRISTO_ARB_PRICE = float(os.getenv("KRISTO_ARB_PRICE", "0.005"))         # /api/arb/opportunities
KRISTO_RUG_PRICE = float(os.getenv("KRISTO_RUG_PRICE", "0.003"))          # rug-risk endpoint
KRISTO_WHALE_PRICE = float(os.getenv("KRISTO_WHALE_PRICE", "0.01"))      # whale activity endpoint
KRISTO_SIGNAL_PRICE = float(os.getenv("KRISTO_SIGNAL_PRICE", "0.01"))    # /api/v1/signal
# Whale flow feed (built 09.09 per docs/WHALE_FLOW_SPEC.md — owner-approved).
# Kept at the canary-proven price tier. Existing prices are NOT touched.
KRISTO_WHALEFLOW_PRICE = float(os.getenv("KRISTO_WHALEFLOW_PRICE", "0.01"))

# ── Seller verification: the deepest audit, priced at $0.10 ───────────────
# This is the arbitrary-receiver audit. It reads the chain for ANY address a
# caller names, so unlike every route above it is not a cached lookup: a 7-day
# window is thousands of adaptive eth_getLogs chunks, and the price has to cover
# real RPC work.
#
# REVISED DOWN FROM $1.00 ON 07.11, ON EVIDENCE, AND THE EARLIER REASONING WAS
# WRONG IN A WAY WORTH RECORDING. The $1.00 case rested on a census of 143.8M
# x402 settlements (Zenodo 10.5281/zenodo.22726373) showing that payments of $1
# or more carry 72.5% of all value. That finding is real, but it answers the
# wrong question: it says where value is TRANSACTED, not what a buyer will pay
# for THIS KIND OF ANSWER.
#
# So the competition was measured instead, via nohumans.directory's own ranking
# (free, 07.11). The query cluster we would be listed in is uniformly cheap:
#
#   "verify an x402 endpoint before paying"  -> $0.001, 0.02, 0.002, 0.001, 0.02
#   "is this x402 seller safe to pay"        -> $0.005, 0.01, 0.02, 0.001, 0.005
#
# At $1.00 this route was 50x to 1000x above every visible competitor. Those
# competitors answer a DIFFERENT question -- "is this endpoint alive and well
# formed" (a preflight probe) rather than "is this receiving ADDRESS a real
# seller" (a seven-day on-chain read) -- but ranked search does not make that
# distinction, and a buyer filters by price.
#
# The neighbouring cluster does carry real prices ($0.02-$1.00, with live
# listings at $0.05, $0.10 and $0.40, and one $1.00 service ranking first for
# "how many unique payers does this wallet have"), so there is money above a
# cent. $0.10 sits inside that band: ~33x our cheapest route, which reflects
# that this is the most expensive work we sell, while staying in the range a
# buyer comparing this class of answer will actually consider.
#
# THE ABUSE ARGUMENT STILL HOLDS, AND IS NOW THE FLOOR. The free audit is fixed
# to our own receiver precisely so nobody can aim an open one at 1000 addresses
# and burn the RPC. At $0.10 that caller pays $100 rather than $1000: a weaker
# deterrent, but one that still prices a bulk scan well above its cost. This is
# deliberately NOT $0.05, which is the ceiling for the listing platform's
# included automatic purchase -- making our heaviest endpoint the cheapest thing
# we sell is not a trade worth the traffic.
#
# Overridable like every other price, and it does not touch an existing one.
# REVISED TO $0.05 ON 16.11, ON AN EXTERNAL AUDIT, AND THE PILOT IS OVER.
# Ernest (Earnordie.ai) paid two real calls and measured the market rather than
# arguing from first principles: across 34,890 Bazaar endpoints over 30 days the
# sub-$0.005 band averages ~$0.03 gross each while the $0.02-$0.06 band averages
# ~$2.25, and in the on-chain-data category that band averages ~$10.97 per
# endpoint against $0.02 below $0.005. Volume does NOT rise as price falls; the
# cheap bands are simply where the inactive endpoints are. The $0.01 pilot was
# therefore underpricing the only route here that does real RPC work per call.
#
# $0.05 is the top of his recommended $0.03-$0.05 range and half the old list.
# The paragraph above argued against exactly $0.05, on the grounds that it is
# the ceiling for a listing platform's included automatic purchase. That
# reasoning is kept rather than deleted, because it is still true — and it is
# now outweighed: the same audit shows the neighbouring band carries the money,
# and the 15-minute audit cache bounds what a repeat purchase costs to serve.
KRISTO_VERIFY_SELLER_PRICE = float(
    os.getenv("KRISTO_VERIFY_SELLER_PRICE", "0.05"))     # /api/v1/verify-seller

# ── THE CHEAP TIER'S PRICE: $0.005, DECIDED BY THE OWNER ON 15.12.2026 ──────
#
# WHY IT IS A SEPARATE CONSTANT AND A SEPARATE PATH, which is the decision §55 already
# reached and three sessions deferred: **the paywall prices by PATH, and the two modes share
# one path.** A different price on the same route would mean charging by query parameter,
# which makes every price in every document conditional -- and a conditional price is the one
# thing a buyer cannot check before paying.
#
# So the cheap product gets its own path. `?cached=1` keeps working exactly as it does today
# on the full-priced route; the new path is the product a catalogue can list with a price
# beside it.
#
# THE COST BASIS, measured 15.12 (§55): a cached call is ~1 request = $0.0001, so the margin
# at $0.005 is 50x. And it is the same number as `stats`, which keeps the catalogue legible:
# the cheap check is half a cent, the deep audit is five cents.
#
# THIS IS A CONSTANT AND NOT A LITERAL ANYWHERE ELSE for the same reason every other price
# is: a price typed into a route cannot be found by `git grep KRISTO_` and cannot be
# overridden from the dashboard.
KRISTO_VERIFY_SELLER_CACHED_PRICE = float(
    os.getenv("KRISTO_VERIFY_SELLER_CACHED_PRICE", "0.005"))  # /api/v1/verify-seller/cached

# ── The demand census: the measurement itself, at $0.25 ───────────────────
# Owner-approved on 24.11.2026 as a NEW route and a NEW price. Nothing here
# changes an existing price, the receiver, the commission or the 402 envelope.
#
# WHY THIS IS NOT PRICED WITH THE DATA ROUTES. Everything else in this file is a
# per-call lookup of something the market already publishes — a price, a spread,
# a transfer log. The census is the opposite: it is the demand side of a live
# x402 service, counted from our own ledger over the whole retention window,
# including the per-agent table (who arrived, when they first and last came,
# how often they were challenged and whether they ever paid). docs/
# X402_DEMAND_CENSUS.md publishes the aggregate and states in its section 5 that
# the per-agent table is the part we keep — that table is this product, and a
# dataset nobody else in this market can produce is not worth $0.005.
#
# WHY $0.25 SPECIFICALLY. The band was chosen against the same external audit
# that repriced the seller audit (see the note above): across 34,890 Bazaar
# endpoints over 30 days the sub-$0.005 band averages ~$0.03 gross per endpoint
# while the $0.02-$0.06 band averages ~$2.25, and volume does not rise as price
# falls — the cheap bands are simply where the inactive endpoints are. The
# census is read once to decide whether demand exists at all, so it sits above
# the per-call data tier rather than inside it, and at $0.25 it is the dearest
# single call this service sells.
#
# Overridable like every other price, and it does not touch one.
KRISTO_DEMAND_CENSUS_PRICE = float(
    os.getenv("KRISTO_DEMAND_CENSUS_PRICE", "0.25"))     # /api/v1/demand-census

# ── The demand measurement for ANY x402 endpoint (07.12.2026, owner-approved) ──
# `/api/v1/endpoint-demand?url=…` reads the named endpoint's own 402, takes the `payTo` it
# names, and serves the DATED aggregate of settlements to that address on Base — the window,
# the distinct payers, the coverage, and what the measurement cannot say.
#
# WHY IT IS PRICED WITH THE CENSUS AND NOT WITH THE PER-CALL DATA. The census answers "does
# demand exist in this market"; this answers "does demand exist for THIS endpoint", which is
# the same decision one endpoint down and is read once to decide whether to build or list. It
# is the only product here whose buyer does not have to be a DeFi customer — the same code
# measures a game shop, a weather API and a signal — and that is exactly the property the
# owner's condition asked for: something that can sell anything rather than only signals.
#
# IT IS ALSO THE FIRST ROUTE WHOSE INPUT IS A URL WE DO NOT CONTROL, so it is the first that
# can be asked about an endpoint we have never measured. The answer to that is a refusal that
# moves no money, not an empty product — see `_x402_unready_payload`.
#
# Overridable like every other price, and it does not touch one.
KRISTO_ENDPOINT_DEMAND_PRICE = float(
    os.getenv("KRISTO_ENDPOINT_DEMAND_PRICE", "0.25"))    # /api/v1/endpoint-demand

# ── THE RECEIVER CHECK (19.12.2026, owner-set prices) ─────────────────────
# THE FIRST PRODUCT HERE THAT IS NOT A PER-CALL DATA READ. Every other paid route answers a question
# about the market or about a seller and is priced per call. **This one answers a question about THE
# BUYER'S OWN RECEIVER** -- *"what is happening to this address"* -- and it is priced per REPORT,
# because a report is what it is.
#
# WHY A ONE-OFF AND A SUBSCRIPTION RATHER THAN ONE NUMBER. A receiver's history is a snapshot when it
# is asked for and a moving picture afterwards, and the two are different jobs. One report answers
# "what happened in this window"; the subscription answers "tell me when it changes", which is the
# question that actually recurs. *Two prices because they are two questions.*
#
# AND THE ONE-OFF IS THE SMALLER NUMBER ON PURPOSE. $25 for one address over one window is meant to be
# cheap enough to buy to settle an argument. *The subscription costs twice that a month because it is
# the one that keeps being useful.*
KRISTO_RECEIVER_CHECK_PRICE = float(
    os.getenv("KRISTO_RECEIVER_CHECK_PRICE", "25.00"))       # /api/v1/receiver-check, one report
KRISTO_RECEIVER_CHECK_MONTHLY_PRICE = float(
    os.getenv("KRISTO_RECEIVER_CHECK_MONTHLY_PRICE", "50.00"))  # up to five receivers, re-run

# ── THE CENSUS DELTA (20.12.2026, owner-approved at $25 a month) ──────────
# THE THIRD PRODUCT, AND THE ONLY ONE THAT IS A SERIES RATHER THAN A SNAPSHOT.
#
# The receiver check answers "what happened to this address", once. This answers **"what changed in
# this market since last month"**, and the answer is only meaningful against a previous reading.
# *One snapshot is a picture; two are the start of a row.*
#
# WHY IT CANNOT BE COPIED, and this is the whole product rather than a boast: **the comparison needs
# two monthly snapshots taken from inside the service.** *Anyone can read a catalogue today; nobody
# else has last month's reading of THEIR OWN rail, because nobody else counted it and published how.*
# **The archive is the asset, not the current file** -- which is why `snapshots/archive/` was the part
# that had to leave the public repository first.
#
# WHY $25 AND NOT MORE OR LESS. *The same as the one-off receiver check, so a buyer never has to work
# out which of our products is the dearer one* -- and recurring, because a delta has value only as a
# series. **A single month's change is a curiosity; twelve are a trend.**
KRISTO_CENSUS_DELTA_PRICE = float(
    os.getenv("KRISTO_CENSUS_DELTA_PRICE", "25.00"))     # /api/v1/census-delta, per month

#: THE BASELINE THE DELTA IS MEASURED FROM, as a snapshot date.
#:
#: **This moves every month, and it moving is the product rather than maintenance.** *The report says
#: which two readings it compares, so the number is reproducible by anyone holding the same two files
#: -- and a baseline that silently followed "the previous snapshot" would make an old report
#: unreproducible the moment a new month arrived.* **A dated baseline is what lets a subscriber keep
#: last month's report and still check it.**
KRISTO_CENSUS_DELTA_BASELINE = os.getenv("KRISTO_CENSUS_DELTA_BASELINE", "2026-11-24")

# ── Human products (NOT x402 routes) ──────────────────────────────────────
# The Telegram VIP-analysis unlock is paid in USDC like a route but is a HUMAN
# product, so it is deliberately NOT in X402_PRICE_MAP. It lives here anyway so
# the bot's button and message can never quote a number of their own.
KRISTO_VIP_ANALYSIS_PRICE = float(
    os.getenv("KRISTO_VIP_ANALYSIS_PRICE", "0.10"))          # Telegram VIP unlock