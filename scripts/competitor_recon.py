"""
Competitive on-chain recon — read-only, public data only.

Given a receiver wallet address (ours or a competitor's `payTo`), pull every
incoming USDC transfer on Base directly from an RPC node (no explorer API
key needed) and aggregate WHO actually pays, HOW OFTEN, and HOW MUCH.

Why: x402 payments are public USDC transfers. Before spending an hour on
marketing, this tells you whether a competitor's "thousands of calls" is
real operator volume or noise — and lists the wallets that pay repeatedly
(the operators worth talking to).

Usage:
    python scripts/competitor_recon.py                          # our receiver, last 7 days
    python scripts/competitor_recon.py --address 0xabc... --days 30 --out report.json
"""

from __future__ import annotations

import argparse
import json
import os
import time
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional

BLOCK_TIME_SECONDS = 0.2  # MEASURED 09.11: Base is at 5 blocks/s, not 2
# ^ Was 2.0 ("Base mainnet ~2s blocks"), which made every `--days N` window cover
# N/10 days — a 30-day recon walked ~3 days of chain while its report said 30.
# Verified at head 55,269,652: head−1,000 / −10,000 / −100,000 all give exactly
# 0.2000 s/block. Reports produced BEFORE 09.11 were computed with the old
# divisor and cover a tenth of the window they name; they are not re-run here,
# they are superseded.
# Measured 17.09 on the public RPC (https://mainnet.base.org): a recipient-
# filtered eth_getLogs above ~1000 blocks answers **413 Payload Too Large**
# (5000-block chunks used to work — the endpoint tightened). Ranges are halved
# on refusal down to this floor; below it we stop and REPORT the gap, because
# an unscanned window must never be mistaken for "nobody paid".
MIN_CHUNK_BLOCKS = 100
# Was 1000 — which, with the honest 0.2 s divisor, turned `--days 30` into
# ~13,000 requests. MEASURED on a production-grade RPC (BASE_RPC_URL,
# api.developer.coinbase.com) with exactly this receiver filter: 1,000 blocks
# OK 0.25 s · 10,000 OK 0.34 s · 50,000 OK 0.36 s · 100,000 REFUSED
# (`-32602 query exceeds max block range 100000`). A receiver filter matches a
# handful of logs, so the limit is the range, not the result count — 50,000
# chunks turn a 30-day window into ~260 requests instead of 13,000. The adaptive
# halving above keeps this safe on a pickier RPC: it wastes a request, never a
# window.
DEFAULT_CHUNK_BLOCKS = 50_000
USDC_BASE = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
DEFAULT_RECEIVER = "0xd4cdA900839c0feD4374EE37EA0dbe8E4C6fd08f"
DEFAULT_RPC = "https://mainnet.base.org"
TRANSFER_TOPIC = (
    "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
)
USDC_DECIMALS = 6

# ── Payer taxonomy (behavioral, automatic) ─────────────────────────────────
# A payer's *outgoing fan-out* tells us what it is:
#   crawler  — pays >= 50 distinct receivers/week (ecosystem probe/router)
#   loop     — <= 10 receivers, high cadence (benchmark bot / machine cycle)
#   human    — everything else (unknown until proven)
# The launch signal stays: external_unique_payers in the HUMAN bucket.
CRAWLER_MIN_RECEIVERS = 50
LOOP_MAX_RECEIVERS = 10
LOOP_MIN_TXS = 10

# Known non-customer payers: market reviewers running verification canaries.
# They are real on-chain settlements (kept in totals) but they are NOT
# operators — labelled so operator stats never overstate the customer base.
# Plus the market's known sampling infrastructure (fingerprinted 04.09 —
# see docs/RECON_FINDINGS.md): they pay EVERY endpoint continuously, so a
# payment from them is a HEARTBEAT (we're in the crawl set), never a
# launch signal.
KNOWN_PAYERS = {
    # 07.12.2026: vet402's RE-MEASUREMENT, and it was counted as a customer for a day.
    #
    # On 06.12 at 06:00:56Z this wallet paid 0.01 USDC for /api/v1/signal, and the dashboard
    # classified it `external` because a chain transfer cannot say who is behind a wallet.
    # It was reported to the owner as "a new external client, the eleventh distinct wallet".
    # **It is the third auditor we commissioned**, and Takeshi said so himself: *"vet402
    # bought /api/v1/signal once under the re-measure on December 6 at 06:00 UTC."*
    #
    # Identity, not behaviour: we know whose it is because the buyer told us, so the label
    # never expires. Class `canary` — a verification we asked for, never a launch signal.
    "0xc9c7b38c0942914fc8ea12063bc92dcd3b581670": "vet402_remeasurement",
    "0x7e6b6556322c4e26c567a867964ac793f5ee2b1c": "chet_payapi_verification",
    "0xc59e74ed6386b2a12d892fff2509a6965a0498dc": "market_sampler_c59e",
    "0x6777e11fb0a7917b8110b7dab9188aa3f6d23986": "market_crawler_6777",
    # Fingerprinted 08.09: 325 distinct receivers / 1281 tx / $11.32 (30d) —
    # paid our signal route once; same continuous-indexator class as 6777.
    # Its payment is a heartbeat ('in the crawl set'), never a launch signal.
    "0x54e163e9b8edda194d83f46add921bfa5fc5f4e0": "market_crawler_54e1",
    # PROMOTED 17.09 (sat in WATCHLIST as "operator_watch_a19f" since 09.09).
    # The 14.09 chain audit settled it: 125 outgoing USDC transfers to **98
    # DISTINCT receivers** in 30 days — past our own CRAWLER_MIN_RECEIVERS=50
    # threshold, i.e. market crawl infrastructure, not a customer. It stays a
    # real payer (2 payments to us, counted in the totals) but it is a HEARTBEAT
    # now: "human customers = 2" (0x4dB7, 0x902dcf34) must stay true, and the
    # OPERATOR-REPEAT deal trigger must never fire for a machine.
    "0xa19f621581dbc851a21d6179868111709a52accc": "market_crawler_a19f",
    # IDENTIFIED BY A THIRD PARTY, CONFIRMED BY US — AND IT IS THE SECOND KIND OF CRAWLER (01.01.2027).
    #
    # *Sipiteno, auditing our delivery and our classes, wrote: "Your three December payments from
    # 0xeda6…d776 came from a wallet we know as a catalogue tracker."* **Our ledger says sixteen, not
    # three** — and the shape is unmistakable once it is looked at: **16 settlements across 10 DISTINCT
    # routes, 2026-12-10 → 2026-12-31, one or two a day, $0.005–$0.01 each, $0.105 in total, every one
    # delivered.** *A buyer walks one route; this walks the catalogue.*
    #
    # **WHY OUR OWN FINGERPRINT DID NOT CATCH IT: this wallet does not FAN OUT.** *Every other `sampler`
    # here was found by outgoing fan-out — 50 or more distinct receivers in 30 days — which is the shape of
    # an indexator paying everybody. This one pays ONE seller, repeatedly, across that seller's whole
    # published list, so its fan-out is us.* **A crawler that only ever visits one shop looks exactly like a
    # loyal customer to a fan-out test, and that is the honest limit of the test we have been running.**
    # *The label is `sampler` because the class means "crawl infrastructure, a heartbeat, not demand", and
    # the second fingerprint is named here so the next reader knows there are two.*
    "0xeda6e1203f26d0e68a0d57c10317ae03a093d776": "market_crawler_eda6",
    # Fingerprinted 17.09 (30-day outgoing fan-out, sender-filtered get_logs,
    # 1,296,001/1,296,001 blocks read): **707 distinct receivers** / 1771 tx /
    # $15.85 — broader than 0x6777 (386) and 0x54e1 (325), i.e. the same
    # continuous-indexator class, so a machine by our own threshold (50).
    # Corroborating: its whole wallet was bootstrapped on 2026-09-03 by ONE
    # operator address (1.00 + 19.00 USDC from 0x4B5c7108…34F6 — the same
    # "1 + N" seeding we saw for A19F). It paid our $0.003 tier once
    # (2026-09-14 19:57 UTC, block 51313253) → heartbeat, never a launch signal.
    "0xe3badbd4f38214b9eae528a1a5398f6678f63fb3": "market_crawler_e3ba",
    # PROMOTED 02.10 — first seen on our receiver 02.10 13:12 UTC (one payment
    # of the $0.003 signal tier, block 52078713, tx 0x6abd9c30…fba7b). The
    # 30-day fingerprint settles it: **939 outgoing USDC transfers to 353
    # DISTINCT receivers in 13 days (≈197/week)** — seven times our own
    # CRAWLER_MIN_RECEIVERS=50 threshold — across $0.001–$5 tiers, with 57
    # receivers paid 2–36× (loop re-sampling). Corroborating: it never sent a
    # native tx (0 rows) — every payment is relayed via EIP-3009
    # transferWithAuthorization (selector 0xe3ee160e, submitter
    # 0x8F5cB67B…531), and it is funded by the SAME hub 0x6302d9e6…57 that
    # seeds a19f/54e1/e3ba/4dB7 ($0.01 on 02.10) plus $99.99 from 0x2CfF890f…
    # (19.09). Machine by our own threshold → HEARTBEAT, never a launch
    # signal; kept in the totals as a real settlement.
    "0x4c29ec4f680ca88d0019edbfe3a8ff5c80499494": "market_crawler_4c29ec",
    # ── OUR OWN DEMO KEY (09.11.2026) ──────────────────────────────────────
    #
    # HERE BECAUSE OF WHAT THE BOARD TOLD THE OWNER, and it was a lie by
    # omission. Nine settlements made by `scripts/phase1_paid_call.py` with
    # `DEMO_PRIVATE_KEY` — paying ourselves, to exercise the rail and to trigger
    # CDP Bazaar indexing — fell through to `external`, the class whose Bulgarian
    # label is **"истински клиент"**. The board showed nine customers where there
    # were nine self-payments, the owner looked at it, could not tell where the
    # money came from, and asked why.
    #
    # `own_key` is a NEW class rather than `canary` on purpose. A canary is
    # somebody ELSE verifying us — Chet's paid probes, the market samplers. This
    # is us paying ourselves. Both are "not a customer", and the owner should be
    # able to tell them apart without reading this file.
    "0xe50c5212e8211639c49276da190e248b83935763": "own_key",
    # ── OUR OTHER TWO WALLETS (26.11.2026) ─────────────────────────────────
    #
    # HERE BECAUSE THE SAME DEFECT HAPPENED AGAIN, IN THE OTHER DIRECTION, AND
    # THE PUBLIC NUMBER WAS THE THING THAT LIED. The gas wallet paid the $0.25
    # demand-census canary on 26.11 (tx 0x4293b30c…0a97). It was not in this
    # dict, so the classifier fell through to `external` — the class whose
    # published meaning is demand — and `/api/v1/settlement-classes` reported
    # **external: 14 settlements / $0.314 / 11 payers** where the truth was
    # **13 / $0.064 / 10**. A single self-payment inflated our published
    # third-party revenue by **5×**, which is precisely what the `own_key` class
    # was created for in November and precisely the dishonesty this file exists
    # to prevent. `/api/v1/seller-audit` was wrong in the same way: it counted
    # the gas wallet as one of "2 distinct paying addresses".
    #
    # THE RULE, so this is not a list of accidents: **any address whose private
    # key we hold is us.** Two are held — the gas wallet (`secrets/gas_wallet_key.txt`)
    # and the receiver itself (`secrets/receiver_key.txt`) — plus the demo key
    # above. The retired receiver 0xd4cdA900839c0feD4374EE37EA0dbe8E4C6fd08f is
    # NOT listed because its key is lost and it therefore cannot pay; if that
    # ever changes, it belongs here.
    #
    # The gas wallet address is public and appears in every settlement it pays;
    # only the key stays in `secrets/`. Verified by deriving the address from the
    # key file rather than copying it from a log.
    "0x5f6d3f20282a8958c6607d7e17dc8c83b1f0ee74": "own_key",
    "0xB4FcF8ef52b5DC275924AeD2baE94FE6cb7fC844": "own_key",
    # ── THIRD-PARTY VERIFIERS (12.11.2026) ─────────────────────────────────
    #
    # HERE FOR THE SAME REASON `own_key` IS, and the mistake was the same shape:
    # both wallets were landing in `external`, the class whose Bulgarian label
    # is **"истински клиент"**. They are not customers. They are measurement
    # services paying us ON PURPOSE to find out whether we deliver — the payment
    # is the instrument, not the demand. Counting them as customers overstates
    # the customer base on the board and in the public classifier, which is
    # exactly the dishonesty the classifier exists to prevent.
    #
    # Both addresses are published BY THEIR OWNERS, so this is not a guess:
    #
    #   settled.tools/llms.txt: "The scout identifies itself (user agent
    #   `SettledScout`, paying from 0xA1d1C0cf717402ff3651aA4873CcF96410B01978)"
    #   — 3 payments to us, all delivered, first 2026-10-14.
    #
    #   lumierepaycheck.org/v1/seller-test names this address as the payTo of
    #   the funded test, and its 402 is where we read it — 5 payments to us,
    #   first 2026-10-17, including the $0.01 at 2026-11-11T23:06:38Z that
    #   Lumiere's own maintainer confirmed was their test.
    #
    # Class `canary` (see PAYER_CLASSES) reads "наш тест" on the board, which is
    # the closest of the existing classes and is accurate: a third party
    # verifying us with a real payment. They stay in the totals as real
    # settlements — the money moved on chain — they just stop being counted as
    # demand.
    "0xa1d1c0cf717402ff3651aa4873ccf96410b01978": "settled_scout",
    "0xec2abd3eda89bed90124736e317e847d5fb6d034": "lumiere_paycheck_tester",
    # ── A THIRD-PARTY VERIFIER WHO TOLD US SO AFTER AUDITING THE LEDGER ────
    #
    # HERE BECAUSE THE PUBLISHED NUMBER WAS WRONG AND ONLY HE COULD SEE IT.
    # Ernest (earnordie) reconciled our 190-row export against Base row by row
    # — 190/190 matched, block delta 0, status 0x1 — and, doing it, classified
    # the payer of every row. Two of the rows we publish as `external` are **his
    # verification wallet**: he paid us ON PURPOSE to find out whether the
    # endpoint works, then said so in the invoice. He named a single address as
    # "the only genuine external payer" and left the rest uncalled.
    #
    # So our published `external` figure — 13 settlements / $0.064 / 10 payers —
    # counted verification traffic as demand, and **nothing in it announced
    # that**, which is the same failure mode as a Blockscout count that is short
    # by 17 and looks like every other number. A verifier's wallet is not an
    # operator wallet and it is not a buyer either. If "outside" excludes only
    # the operator set, it counts people who are paying you to find out whether
    # you work.
    #
    # Class `canary`, and he stays in the totals: the money moved on chain.
    "0xee523a5145cfaea8ccec34fb364a2a92fad62a3a": "ernest_x402_verification",
}

# ── WHEN EACH LABEL WAS MEASURED, AND WHETHER ITS OWN RULE STILL SUPPORTS IT ──
#
# Every entry in `KNOWN_PAYERS` is a claim, and until 29.11.2026 not one of them
# said **when** it was made. Two different kinds of claim live in that dict, and
# they decay differently:
#
#   * `identity` claims do not decay. `own_key` is "we hold this private key"; a
#     named verifier's address is published by its owner. Neither becomes less
#     true with age, so there is nothing to expire.
#   * `behaviour` claims DO decay, because the rule behind them is a measurement
#     over a window. `market_crawler_a19f` meant "125 outgoing transfers to 98
#     distinct receivers in 30 days", measured on **17.09.2026**; thirty days
#     later that window contained no data at all, so the label was being carried
#     by nothing — which is Ernest's point on `x402-foundation/x402#4367`, made
#     with `0x54E163e9…`: **102 receivers over its lifetime, 12 in one measured
#     window**. That is the shape a decayed behavioural label produces, and a
#     crawler that simply slows down keeps a label its own rule no longer
#     supports. **All five expired labels were re-measured on 29.11.2026 over
#     full windows** — `scripts/remeasure_labels.py` is the scan, and each entry
#     below now records what the fresh reading found.
#
# AND THE WINDOWS THEMSELVES ARE WRONG, IN THE SAME DIRECTION, FOR THE SAME
# REASON. `BLOCK_TIME_SECONDS` was 2.0 until 09.11.2026, when Base was measured
# at 5 blocks/s — so every `--days N` window computed before that date covered a
# **tenth** of the chain range it named (see the note at the top of this file).
# All six behavioural fingerprints here predate the fix, so `window_days` is what
# the scan *intended*, and `window_effective_days` is what it actually read. The
# recorded a19f scan makes this checkable rather than theoretical: it reports
# **1,296,001 of 1,296,001 blocks read** for a nominal 30 days, and 1,296,001
# blocks at the measured 0.2 s is **three days**.
#
# Read the consequence in both directions, because it cuts both ways. The LABELS
# are probably right and were arguably understated: 98 receivers in three days is
# a stronger crawler signal than 98 in thirty, and the threshold is 50 per week.
# But the EXPIRY can only be computed from the real span, so a nominal 30-day
# window that read three days of chain expired after three days, not thirty.
#
# So the window is stored beside the label and `classify_payer` is unchanged.
# `stale_labels()` names the entries whose own evidence has expired; a test
# refuses a new label without evidence, which is the only thing that stops this
# rotting back into a list of assertions. **Read the result honestly:** an expired
# window means the evidence is old, not that the label is wrong — it means the
# label can no longer be defended by the measurement that produced it, and has to
# be re-measured before it is quoted.
PAYER_EVIDENCE = {
    "0xc9c7b38c0942914fc8ea12063bc92dcd3b581670": {
        "label": "vet402_remeasurement",
        "basis": "identity",
        # IDENTITY, NOT BEHAVIOUR, so it never expires — we know whose wallet this is because
        # the buyer said so in writing, not because we fingerprinted a fan-out.
        "measured_on": "2026-12-06",
        "note": "vet402's commissioned re-measurement of /api/v1/signal, 0.01 USDC at "
                "2026-12-06T06:00:56Z, tx 0x7c79a4b8…, block 66,732,398. Takeshi: \"vet402 "
                "bought /api/v1/signal once under the re-measure on December 6 at 06:00 "
                "UTC.\" It arrived classified `external` and was reported to the owner as a "
                "NEW CUSTOMER — the eleventh distinct external wallet — before the buyer "
                "told us whose it was. **A chain transfer carries an address, not an "
                "identity, and a commissioned verification is not demand.** This is the "
                "third auditor in the external count, after 402reviews and the PayAPI probe.",
    },
    "0x7e6b6556322c4e26c567a867964ac793f5ee2b1c": {
        "label": "chet_payapi_verification",
        "basis": "identity",
        "measured_on": "2026-09-02",
        "note": "PayAPI's own $0.005 conformance test, first settled 2 Sep 2026 "
                "(HANDOVER §147). Named in correspondence, not inferred from a "
                "fan-out, so it does not expire.",
    },
    "0xc59e74ed6386b2a12d892fff2509a6965a0498dc": {
        "label": "market_sampler_c59e",
        "basis": "behaviour",
        # RE-MEASURED 06.12.2026. The previous measurement was 29.11 with a 7-day
        # window, so it expired exactly today, and the `dated` job in CI went red on it.
        # **THE FAIL MESSAGE WAS ONLY HALF THE REMEDY.** It said "Re-measure with:
        # python scripts/remeasure_labels.py" — and that script measures and prints; the
        # DATE and the COUNTS have to be written back here by hand. A gate whose printed
        # remedy does not clear it teaches the reader to ignore the gate, so the message
        # was fixed in the same change.
        "measured_on": "2026-12-29",
        "window_days": 7,
        "window_effective_days": 7,
        "receivers": 0,
        "transfers": 0,
        "note": "DORMANT, FIFTH CONSECUTIVE WINDOW. Re-measured 29.12.2026 over a FULLY READ 7 days "
                "(3,024,001/3,024,001 blocks, complete): zero outgoing USDC "
                "transfers to zero receivers. In September the same 7-day rule "
                "— which then covered 0.7 days — found 158 receivers and 48 "
                "transfers, so this wallet has stopped rather than slowed. The "
                "label is kept for RECOGNITION, not as a live crawler claim: if "
                "it pays us again it is still that crawler and not a human "
                "customer. A fully read window of silence is a measurement, not "
                "a gap, and the two must not be confused. Previous measurements: "
                "22.12.2026, 15.12.2026, 06.12.2026 and 29.11.2026, identical figures.",
    },
    "0x6777e11fb0a7917b8110b7dab9188aa3f6d23986": {
        "label": "market_crawler_6777",
        "basis": "behaviour",
        # RE-MEASURED 07.12.2026, over a FULLY READ 60 days (25,920,001/25,920,001 blocks,
        # complete) — and the difference is the whole point of this section.
        #
        # The label said **25 transfers**. The real figure is **1,758**, with **450** distinct
        # receivers and **1,757.79 USDC** moved in sixty days. **A seventy-fold understatement
        # in a published claim**, because the earlier reading's window was a fraction of what it
        # named — the same defect the note beside `a19f` records for September ("a scan that
        # asked for 30 days on a 2.0 s block time read three").
        #
        # And it had been running **34 days past its expiry** without the alarm noticing, because
        # `window_days` was `None` and `stale_labels` skips a label with no window. The window
        # was stated in this very note all along: "The 60-day reading that day found 1,673 txs".
        "measured_on": "2026-12-07",
        "window_days": 60,
        "receivers": 450,
        "transfers": 1758,
        "usdc": 1757.791186,
        "note": "Re-measured 07.12.2026 over a REAL 60 days (25,920,001/25,920,001 blocks, "
                "complete): 450 distinct receivers, 1,758 transfers, 1,757.79 USDC. Still a "
                "crawler on receivers — 450 is 52 a week, above our CRAWLER_MIN_RECEIVERS=50 "
                "band — and by money it is the largest actor we track. The 04.09 reading "
                "recorded 386 receivers and 25 transfers over a window that was a fraction of "
                "the 60 days it named; receivers roughly held (386 -> 450) while transfers "
                "multiplied, which is a machine that got busier rather than wider.",
    },
    "0x54e163e9b8edda194d83f46add921bfa5fc5f4e0": {
        "label": "market_crawler_54e1",
        "basis": "behaviour",
        "measured_on": "2026-12-29",
        "window_days": 30,
        "receivers": 1146,
        "transfers": 4316,
        "usdc": 36.706723,
        "note": "Re-measured 29.12.2026 over a REAL 30 days (12,960,001/"
                "12,960,001 blocks, complete), replacing the 29.11 reading. "
                "Still a crawler and still far above the 50/week threshold: "
                "1,146 receivers is 267 a week, and 6,908 transfers over 30 days "
                "is 230 a day against 4,316 now, i.e. 144 a day. **Both halves "
                "shrank together, which is the first time this wallet has done "
                "that** — receivers 1,218 -> 1,146 and transfers 6,908 -> 4,316, "
                "so it is fanning out more slowly rather than to fewer places. "
                "Ernest separately measured this wallet at 102 receivers over its "
                "lifetime and 12 in one window — the decay this field exists to "
                "make visible, now visible in our own two readings side by side.",
    },
    "0xa19f621581dbc851a21d6179868111709a52accc": {
        "label": "market_crawler_a19f",
        "basis": "behaviour",
        "measured_on": "2026-12-29",
        "window_days": 30,
        "receivers": 277,
        "transfers": 1961,
        "usdc": 28.58486,
        "note": "Re-measured 29.12.2026 over a REAL 30 days (12,960,001/"
                "12,960,001 blocks, complete). Still a crawler — 277 receivers is "
                "65 a week, above our CRAWLER_MIN_RECEIVERS=50 band — but the "
                "acceleration that made this the wallet to watch has reversed: "
                "5,228 transfers over 30 days (174 a day) is now 1,961, i.e. 65 a "
                "day, and the money moved fell from 75.56 to 28.58 USDC. The "
                "14.09 chain audit promoted it from WATCHLIST on a reading that "
                "was itself a fraction of the window it named, so the honest "
                "statement is that **the September acceleration was real and "
                "November was the top of it**. The label stays a crawler label on "
                "the receivers band, not on volume.",
    },
    "0xeda6e1203f26d0e68a0d57c10317ae03a093d776": {
        "label": "market_crawler_eda6",
        "basis": "behaviour",
        "measured_on": "2027-01-01",
        "window_days": 22,
        "settlements": 16,
        "routes": 10,
        "usdc": 0.105,
        "identified_by": "Sipiteno (sales@sipiteno.com), 01.01.2027, from their "
                         "catalogue-side view: \"a wallet we know as a catalogue tracker\"",
        "note": "**A THIRD PARTY NAMED IT AND OUR OWN LEDGER CONFIRMED THE SHAPE, which is a different "
                "kind of evidence from every other entry here and is labelled as such.** Our own "
                "measurement, 10-31.12.2026: **16 settlements across 10 DISTINCT routes**, one or two a "
                "day, $0.005-$0.01 each, $0.105 in total, every one delivered. *A buyer walks one route; "
                "this walks the list.* **IT IS NOT A FAN-OUT CRAWLER, which is why our fingerprint never "
                "caught it: it pays ONE seller across that seller's whole published catalogue, so it "
                "never reaches the 50-receiver band every other sampler here was found by.** The honest "
                "limit of that test is now written where the test is. *Sipiteno said three December "
                "payments; we see sixteen. The difference is not a disagreement about the wallet — it is "
                "a difference in what each side can see, and it was worth writing down rather than "
                "splitting.*",
    },
    "0xe3badbd4f38214b9eae528a1a5398f6678f63fb3": {
        "label": "market_crawler_e3ba",        "basis": "behaviour",
        "measured_on": "2026-12-29",
        "window_days": 30,
        "receivers": 3,
        "transfers": 3,
        "usdc": 0.022,
        "note": "**THE MEASUREMENT NO LONGER SUPPORTS THE LABEL.** Re-measured "
                "29.12.2026 over a REAL 30 days (12,960,001/12,960,001 blocks, "
                "complete): **3 receivers, 3 transfers, 0.022 USDC** — which our "
                "own classifier reads as `human`. A month earlier the same wallet "
                "fanned out to 688 receivers with 1,720 transfers, so this is not "
                "a threshold being niggled at; the crawler has stopped. **The "
                "label is kept for RECOGNITION only**, exactly as `c59e` is kept "
                "while dormant — because the alternative, renaming it, would "
                "silently move its settlements out of `sampler` and into "
                "`external`. **That move is a decision with a number attached and "
                "it is NOT taken here:** if it pays us again inside a window where "
                "it still reads human, the settlement belongs in `external` and "
                "the published external figure moves. Recorded as an open question "
                "in `docs/OPEN_TASKS.md`. History: 29.11.2026 measured 688 "
                "receivers / 1,720 transfers / 15.64 USDC over the same 30 days; "
                "the September reading it replaced covered three days while naming "
                "thirty, which is why the count was replaced then.",
    },
    "0x4c29ec4f680ca88d0019edbfe3a8ff5c80499494": {
        "label": "market_crawler_4c29ec",
        "basis": "behaviour",
        "measured_on": "2026-12-27",
        "window_days": 13,
        "receivers": 159,
        "transfers": 2593,
        "usdc": 14.676442,
        # THE TREND REVERSED, AND THE ENTRY BELOW CLAIMED IT WAS RISING.
        #
        # *The 12.12 reading was 212 receivers and 3,315 transfers, and it said the class held and
        # the trend was upward: "16 receivers a day now against 14 then".* **This one is down on
        # both -- 159 receivers and 2,593 transfers, about 12 receivers a day against 16.**
        #
        # **The class still holds:** 159 distinct receivers over a real 13 days is far above the
        # crawler threshold, and the scan was complete (5,616,001 of 5,616,001 blocks). *But the
        # direction reported a fortnight ago is wrong, and it is worth saying so in the entry rather
        # than quietly replacing the number.* **A measurement that only ever rises is a measurement
        # nobody is checking.**
        "note": "Re-measured 27.12.2026 over a REAL 13 days (5,616,001/5,616,001 "
                "blocks, complete). 2,593 transfers to 159 distinct receivers on "
                "$14.68 of USDC. **Down from the 12.12 reading of 212 receivers and "
                "3,315 transfers, which is the opposite of what that entry reported: "
                "it called the trend upward.** The class still holds -- 159 is more "
                "than twice the crawler threshold -- but 12 receivers a day is fewer "
                "than the 16 measured a fortnight ago, and a crawl rate is allowed to "
                "fall.",
    },
    "0xe50c5212e8211639c49276da190e248b83935763": {
        "label": "own_key", "basis": "identity", "measured_on": "2026-11-09",
        "note": "`secrets/demo_private_key.txt`.",
    },
    "0x5f6d3f20282a8958c6607d7e17dc8c83b1f0ee74": {
        "label": "own_key", "basis": "identity", "measured_on": "2026-11-26",
        "note": "`secrets/gas_wallet_key.txt`.",
    },
    "0xB4FcF8ef52b5DC275924AeD2baE94FE6cb7fC844": {
        "label": "own_key", "basis": "identity", "measured_on": "2026-11-26",
        "note": "`secrets/receiver_key.txt`.",
    },
    "0xa1d1c0cf717402ff3651aa4873ccf96410b01978": {
        "label": "settled_scout", "basis": "identity",
        "measured_on": "2026-10-14",
        "note": "Published by its owner in settled.tools/llms.txt, which names "
                "the user agent and the paying address together.",
    },
    "0xec2abd3eda89bed90124736e317e847d5fb6d034": {
        "label": "lumiere_paycheck_tester", "basis": "identity",
        "measured_on": "2026-10-17",
        "note": "Named as the payTo of lumierepaycheck.org/v1/seller-test, and "
                "confirmed as their test by the maintainer.",
    },
    "0xee523a5145cfaea8ccec34fb364a2a92fad62a3a": {
        "label": "ernest_x402_verification", "basis": "identity",
        "measured_on": "2026-11-16",
        "note": "Named by Ernest in the 28.11 seller audit: two rows we "
                "published as `external` are his verification wallet.",
    },
}


def labels_missing_evidence(payers: dict | None = None,
                            evidence: dict | None = None) -> list:
    """Labels in KNOWN_PAYERS with no evidence entry, or with a mismatched one.

    This is the guard, not the report: a label that cannot say when it was
    measured is an assertion, and the list of assertions is what the window field
    was added to stop growing. It must stay empty.
    """
    labels = {k.lower(): v for k, v in (payers if payers is not None
                                        else KNOWN_PAYERS).items()}
    facts = {k.lower(): v for k, v in (evidence if evidence is not None
                                       else PAYER_EVIDENCE).items()}
    problems = []
    for address, label in labels.items():
        record = facts.get(address)
        if record is None:
            problems.append({"address": address, "label": label,
                             "problem": "no evidence recorded"})
            continue
        if record.get("label") != label:
            problems.append({"address": address, "label": label,
                             "problem": "evidence says %r" % record.get("label")})
    return problems


def incomplete_evidence(evidence: dict | None = None) -> list:
    """Behavioural claims that cannot expire because they never had a window.

    Reported separately from `stale_labels` instead of being skipped inside it.
    A claim with a date but no window is not "fresh" — it is unexpirable, which
    is worse than stale, because it silently keeps a label the rule can never
    retire. `market_crawler_6777` is the one: the source notes 386 distinct
    receivers and does not state the range it measured them over, so the number
    is recorded and the window is honestly blank.
    """
    facts = evidence if evidence is not None else PAYER_EVIDENCE
    out = []
    for address, record in facts.items():
        if record.get("basis") != "behaviour":
            continue
        missing = []
        if not record.get("measured_on"):
            missing.append("date")
        if not record.get("window_days"):
            missing.append("window")
        if missing:
            out.append({"address": address, "label": record["label"],
                        "missing": missing})
    return out


def stale_labels(today=None, evidence: dict | None = None) -> list:
    """Behavioural labels whose own measurement window has since expired.

    `days_overdue` is how long the label has been running on evidence that the
    rule no longer supports. Identity claims are never returned: an address we
    hold the key for does not become less ours.
    """
    if today is None:
        today = datetime.now(timezone.utc).date()
    elif isinstance(today, str):
        today = datetime.strptime(today, "%Y-%m-%d").date()
    facts = evidence if evidence is not None else PAYER_EVIDENCE
    out = []
    for address, record in facts.items():
        if record.get("basis") != "behaviour" or not record.get("measured_on"):
            continue
        # The effective span, not the requested one: a scan that asked for 30
        # days on a 2.0 s block time read three, and a window that was never read
        # cannot keep a label alive.
        window = record.get("window_effective_days") or record.get("window_days")
        if not window:
            continue
        measured = datetime.strptime(record["measured_on"], "%Y-%m-%d").date()
        # A window of N days measured on D covers D through D+N-1 inclusive, so
        # on D+N the measurement no longer describes today and the label is stale
        # from that morning — `>=`, not `>`.
        expires = measured + timedelta(days=int(window))
        if today >= expires:
            out.append({
                "address": address,
                "label": record["label"],
                "measured_on": record["measured_on"],
                "window_days": record.get("window_days"),
                "window_effective_days": record.get("window_effective_days"),
                "expired_on": expires.isoformat(),
                "days_overdue": (today - expires).days,
            })
    out.sort(key=lambda entry: -entry["days_overdue"])
    return out


# ── WATCHLIST: real-operator wallets we want to catch on a REPEAT payment ──
# NOT KNOWN_PAYERS — these are (probable) human operators, i.e. actual
# customers: they must stay counted as external. A second payment from a
# watchlisted wallet flips the trigger: "OPERATOR REPEAT" → operator-deal
# conversation (see NEW_OPERATOR_ANALYSIS).
# LESSON (17.09): this list is a JUDGEMENT, not a fact, and every judgement is
# revisable. 0xA19F lived here for 8 days until the chain proved it was a
# crawler (98 distinct receivers) — a machine was one repeat away from being
# offered a deal. Re-check WATCHLIST labels whenever the chain hands down a new
# verdict: fingerprint first, label second.
WATCHLIST = {
    "0x4db7aafbe797a39cd6cc4e7aa64d970f7f6e02b7": "operator_watch_4db7",
}


def operator_repeats(transfers: list[dict],
                     watchlist: dict | None = None) -> list[dict]:
    """Watchlisted payers with >= 2 payments in the given transfer list.

    Pure function; returns [{'payer', 'label', 'txs', 'total_usdc'}] sorted
    by total desc. Empty list = no repeat yet (first-touch customers only).
    """
    watch = {k.lower(): v for k, v in (watchlist if watchlist is not None
                                       else WATCHLIST).items()}
    by_payer: dict[str, list[float]] = {}
    for t in transfers:
        payer = str(t.get("payer") or "").lower()
        if payer in watch:
            by_payer.setdefault(payer, []).append(
                float(t.get("amount_usdc") or 0.0))
    out = [
        {
            "payer": payer,
            "label": watch[payer],
            "txs": len(amounts),
            "total_usdc": round(sum(amounts), 6),
        }
        for payer, amounts in by_payer.items() if len(amounts) >= 2
    ]
    out.sort(key=lambda e: -e["total_usdc"])
    return out

# Transfers above this are almost certainly not per-call x402 payments
# (settlements, treasury moves, exchange flows) — flagged as noise, not hidden.
LARGE_TX_NOISE_THRESHOLD_USDC = 1000.0


def _pad_topic(address: str) -> str:
    """Encode an address as a 32-byte log topic."""
    addr = address.lower().replace("0x", "")
    if len(addr) != 40:
        raise ValueError(f"bad address: {address}")
    return "0x" + "0" * 24 + addr


def _decode_amount(data) -> float:
    """Decode ERC-20 Transfer data (raw uint256) into USDC units."""
    if hasattr(data, "hex"):          # HexBytes (web3 v7)
        raw = bytes(data)
    else:
        raw = bytes.fromhex(str(data).replace("0x", "") or "00")
    return int.from_bytes(raw or b"\x00", "big") / (10 ** USDC_DECIMALS)


def _get_logs_adaptive(
    w3,
    Web3,
    query: dict,
    chunk_size: int = DEFAULT_CHUNK_BLOCKS,
    min_chunk: int = MIN_CHUNK_BLOCKS,
    pause_seconds: float = 0.15,
    progress: bool = False,
    max_seconds: Optional[float] = None,
    max_in_flight: int = 4,
) -> tuple:
    """Run a get_logs query over its whole range, halving refused chunks.

    The public Base RPC answers **413 Payload Too Large** for recipient-filtered
    ranges above ~1000 blocks (measured 17.09; 5000-block chunks worked in the
    past). The old code dropped such chunks and moved on — which is exactly how
    the weekly monitor came to report an EMPTY week: an unread window is not an
    empty one.

    TWO RULES LEARNED THE EXPENSIVE WAY (27.11.2026):

    * **Chunks are queued newest first.** A caller asking for "the last 30 days"
      is asking about the recent end of the range, so a scan that stops early
      must have read the newest blocks. The previous order scanned forward, so a
      short read answered from the stalest part of the window and said nothing
      about it.
    * **`max_seconds` is a wall-clock budget.** With ranges capped near 1000
      blocks a 30-day window is roughly 13,000 chunks and cannot finish inside a
      buyer's HTTP timeout. Measured: a paid call to
      `/api/v1/verify-seller?days=30` settled on chain and returned nothing to a
      client that gave up at 120s (`0xe3ffa8f9…`, 27.11 18:10:47Z). With a budget
      the same call answers quickly, reports `complete=false`, and names the
      ranges it did not read. A timeout is not an answer.

    Returns (logs, coverage) where coverage carries requested_blocks,
    scanned_blocks, failed_ranges, split_retries, chunks, `reason` and
    `complete`.
    """
    from_block, to_block = query["fromBlock"], query["toBlock"]
    logs: List = []
    failed: List[list] = []
    retries = 0
    scanned = 0
    chunks = 0
    started = time.monotonic()
    stopped_early = False
    queue: List[tuple] = []
    end = to_block
    while end >= from_block:                       # newest first, deliberately
        begin = max(from_block, end - chunk_size + 1)
        queue.append((begin, end))
        end = begin - 1
    # ── BOUNDED CONCURRENCY, AND THE ORDER IS STILL NEWEST FIRST ────────────────────────────────
    #
    # MEASURED 08.12.2026, and this is the whole of `verify-seller`'s ~10 s: `pause_seconds` is
    # 0.15 and the old loop slept it after EVERY chunk. A 7-day window on Base is 3,024,000 blocks
    # at 0.2 s per block, which is 61 chunks at the 50,000-block size — **so 61 x 0.15 = 9.15
    # seconds of pure sleep before any RPC latency at all.** joey at 402reviews measured the route
    # at ~10 s and called it too slow; he was measuring a `time.sleep`.
    #
    # The pause exists to be rate-friendly, and the honest replacement is a WIDTH: `max_in_flight`
    # chunks read at once IS the rate control, and it costs wall clock proportional to the count
    # divided by the width instead of the count times a constant.
    #
    # A LOCK GUARDS THE SHARED STATE rather than a queue library, because the refusal path MUTATES
    # the queue — a refused chunk is replaced by its two halves at the FRONT, so the newer half is
    # retried first — and that decision has to stay in one place. Workers take a chunk under the
    # lock, do the RPC outside it, and put the result back under it.
    import threading

    lock = threading.Lock()
    exhausted = False

    def _take():
        """The next chunk, or None when there is nothing left or the budget is spent."""
        nonlocal stopped_early, exhausted
        with lock:
            if not queue:
                return None
            if max_seconds is not None and time.monotonic() - started > max_seconds:
                stopped_early = True
                failed.extend([[a, b] for a, b in queue])
                queue.clear()
                exhausted = True
                return None
            return queue.pop(0)

    def _worker():
        nonlocal scanned, chunks, retries
        while True:
            item = _take()
            if item is None:
                return
            start, end = item
            try:
                rows = w3.eth.get_logs(dict(query, fromBlock=start, toBlock=end))
            except Exception as exc:                                # noqa: BLE001
                width = end - start + 1
                with lock:
                    if width > min_chunk:
                        mid = start + width // 2 - 1
                        queue.insert(0, (start, mid))       # older half queued second
                        queue.insert(0, (mid + 1, end))     # newer half retried first
                        retries += 1
                    else:
                        print(f"[warn] get_logs {start}-{end} failed: {exc}")
                        failed.append([start, end])
                continue
            with lock:
                logs.extend(rows)
                scanned += end - start + 1
                chunks += 1
                if progress and chunks % 100 == 0:
                    total = to_block - from_block + 1
                    print(f"[..] scanned {100.0 * scanned / total:.0f}% (block {end}, "
                          f"{chunks} chunks, {len(logs)} txs)")

    width = max(1, int(max_in_flight))
    workers = [threading.Thread(target=_worker, daemon=True) for _ in range(width)]
    for worker in workers:
        worker.start()
    for worker in workers:
        worker.join()
    del exhausted  # read only by the closure above; named here so a linter sees it used
    requested = to_block - from_block + 1
    # The scan runs newest-first so a short read is a USEFUL one; the result is
    # handed back oldest-first, so no existing caller sees a new ordering.
    logs.sort(key=lambda lg: (lg.get("blockNumber", 0), lg.get("logIndex", 0)))
    return logs, {
        "requested_blocks": requested,
        "scanned_blocks": scanned,
        "failed_ranges": failed,
        "split_retries": retries,
        "chunks": chunks,
        "complete": not failed and scanned == requested,
        "reason": "time_budget" if stopped_early else None,
    }


def fetch_incoming_transfers(
    rpc_url: str,
    receiver: str,
    usdc_contract: str = USDC_BASE,
    from_block: int = 0,
    to_block: Optional[int] = None,
    chunk_size: int = DEFAULT_CHUNK_BLOCKS,
    pause_seconds: float = 0.15,
    stats: Optional[dict] = None,
    days: int = 7,
    max_seconds: Optional[float] = None,
    max_in_flight: int = 4,
) -> List[dict]:
    """Fetch incoming USDC transfers to `receiver` via eth_getLogs.

    Read-only and rate-friendly. Chunks are ADAPTIVE: when the node refuses a
    range (public Base RPC → 413 above ~1000 blocks), the range is halved and
    both halves are retried down to MIN_CHUNK_BLOCKS. A weekly 7-day window
    therefore gets scanned end to end instead of silently returning nothing.

    Pass `stats` (dict, filled in place) for the coverage report:
    rpc_url / from_block / to_block / requested_blocks / scanned_blocks /
    failed_ranges / split_retries / reason / complete. `complete=False` means the
    window was NOT fully read — silence is not proof that nobody paid.

    `days` is how far back to look when the caller does not name a from_block.
    It defaults to 7 so every existing caller is unchanged. It exists because
    the window used to be HARDCODED to 7 days here while callers reported
    whatever window they had been asked for: a report headed "last 30 days"
    that had in fact read 7 is a claim the scan did not support. A caller who
    wants a different window now gets the window it says it read, or the
    coverage block tells it the read was short.

    `max_seconds` bounds the wall clock. Unbounded (the default) a wide window
    runs for many minutes and a buyer's client gives up long before the answer,
    which is how a paid call settles and delivers nothing. Bounded, the scan
    reads the newest blocks first and reports `reason="time_budget"`.

    Returns a list of {tx_hash, payer, amount_usdc, block_number}.
    """
    from web3 import Web3

    w3 = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={"timeout": 30}))
    if not w3.is_connected():
        raise ConnectionError(f"RPC not reachable: {rpc_url}")

    latest = w3.eth.block_number
    if to_block is None:
        to_block = latest
    lookback_days = max(1, int(days or 7))
    if from_block <= 0 or from_block > to_block:
        from_block = max(1, to_block - int(lookback_days * 86400 / BLOCK_TIME_SECONDS))
    else:
        # The caller pinned the range. Do not claim a day-window we did not use.
        lookback_days = None
    if stats is not None:
        # Publish the window actually used, so a report can never state a window
        # wider than the one the scan walked.
        stats["lookback_days"] = lookback_days

    padded = _pad_topic(receiver)
    logs, coverage = _get_logs_adaptive(
        w3, Web3,
        {
            "fromBlock": from_block,
            "toBlock": to_block,
            "address": Web3.to_checksum_address(usdc_contract),
            "topics": [TRANSFER_TOPIC, None, padded],
        },
        chunk_size, pause_seconds=pause_seconds, progress=stats is not None,
        max_seconds=max_seconds, max_in_flight=max_in_flight,
    )
    transfers: List[dict] = []
    for lg in logs:
        try:
            sender = Web3.to_checksum_address(
                "0x" + bytes(lg["topics"][1]).hex()[-40:]
            )
            transfers.append({
                "tx_hash": Web3.to_hex(lg["transactionHash"]),
                "payer": sender,
                "amount_usdc": _decode_amount(lg["data"]),
                "block_number": lg["blockNumber"],
            })
        except Exception:
            continue
    if stats is not None:
        stats.update({"rpc_url": rpc_url, "from_block": from_block,
                      "to_block": to_block})
        stats.update(coverage)
    return transfers


def fingerprint_payer(
    rpc_url: str,
    payer: str,
    usdc_contract: str = USDC_BASE,
    days: int = 7,
    chunk_size: int = 5000,
) -> dict:
    """Behavioral fingerprint: WHERE ELSE does this payer send USDC?

    Outgoing fan-out classifies the payer automatically:
      crawler (>= CRAWLER_MIN_RECEIVERS receivers) — ecosystem probe; pays
      every x402 service it indexes, arrives regardless of price (H2 refuted
      04.09: it pays across the whole price range).
      loop (<= LOOP_MAX_RECEIVERS, >= LOOP_MIN_TXS) — benchmark/machine cycle;
      the ONLY observed comparative shopping on the market.
      human — everything else; this bucket feeds external_unique_payers.
    """
    from web3 import Web3

    # `rpc_url` WAS IGNORED HERE until 29.11.2026: the call went to
    # `BASE_RPC_URL` (or the public node) whatever the caller passed, so a run
    # pinned to one endpoint silently read another and the report named neither.
    # Two shipped callers pass an explicit RPC, and the parameter is the first
    # thing any reader believes. Fall back to the environment only when the
    # caller genuinely passed nothing.
    w3 = Web3(Web3.HTTPProvider(
        rpc_url or os.getenv("BASE_RPC_URL", DEFAULT_RPC),
        request_kwargs={"timeout": 30},
    ))
    to_block = w3.eth.block_number
    from_block = max(1, to_block - int(days * 86400 / BLOCK_TIME_SECONDS))
    padded = "0x" + "0" * 24 + payer.lower().replace("0x", "")
    receivers: Dict[str, List[float]] = {}
    logs, coverage = _get_logs_adaptive(
        w3, Web3,
        {"fromBlock": from_block, "toBlock": to_block,
         "address": Web3.to_checksum_address(usdc_contract),
         "topics": [TRANSFER_TOPIC, padded, None]},
        chunk_size, pause_seconds=0.05)
    for lg in logs:
        recv = "0x" + bytes(lg.topics[2]).hex()[-40:]
        amt = _decode_amount(lg["data"])
        receivers.setdefault(recv, []).append(amt)

    n_recv = len(receivers)
    n_tx = sum(len(v) for v in receivers.values())
    if n_recv >= CRAWLER_MIN_RECEIVERS:
        kind = "crawler"
    elif n_recv <= LOOP_MAX_RECEIVERS and n_tx >= LOOP_MIN_TXS:
        kind = "loop"
    elif not coverage["complete"]:
        # A window we could NOT read must never be sold as a "human" payer —
        # that bucket is what feeds the launch signal (external_unique_payers).
        kind = "unknown"
    elif n_tx == 0:
        # A FULLY READ window with no outgoing USDC at all is not a human
        # customer either: there is no behaviour in it to classify. Measured
        # 29.11.2026 on `market_sampler_c59e` — 3,024,001 of 3,024,001 blocks
        # read, zero transfers — and the first version of this function called
        # that "human". A dormant crawler must not land in the one bucket that
        # feeds the launch signal, and silence is not evidence of a customer.
        kind = "inactive"
    else:
        kind = "human"
    return {
        "payer": payer,
        "window_days": days,
        "distinct_receivers": n_recv,
        "total_txs": n_tx,
        "total_usdc": round(sum(sum(v) for v in receivers.values()), 6),
        "top_receivers": sorted(
            (
                {"receiver": r, "txs": len(v), "total_usdc": round(sum(v), 6)}
                for r, v in receivers.items()
            ),
            key=lambda e: (-e["txs"], -e["total_usdc"]),
        )[:10],
        "classification": kind,
        "scan_complete": coverage["complete"],
        "scan_failed_ranges": coverage["failed_ranges"],
        "scan_blocks": f"{coverage['scanned_blocks']}/{coverage['requested_blocks']}",
    }


def recv_addr(lg) -> str:  # pragma: no cover - helper
    return "0x" + bytes(lg.topics[2]).hex()[-40:]


def classify_transfers(
    transfers: List[dict],
    *,
    large_threshold_usdc: float = LARGE_TX_NOISE_THRESHOLD_USDC,
    known_payers: Optional[Dict[str, str]] = None,
) -> dict:
    """Pure aggregation: who pays, how often, how much — with noise flags.

    Noise policy: transfers >= large_threshold_usdc are NOT per-call x402
    payments (treasury/exchange/settlement flows); they go into a separate
    bucket so headline operator stats stay honest.

    Known payers (market reviewers running verification canaries) are real
    settlements but NOT operators: they are split into their own bucket so
    external-customer stats never overstate the customer base.
    """
    known = {k.lower(): v for k, v in (known_payers if known_payers is not None else KNOWN_PAYERS).items()}
    if not transfers:
        return {
            "total_txs": 0, "total_usdc": 0.0, "unique_payers": 0,
            "external_unique_payers": 0, "known_verification_txs": 0,
            "avg_check_usdc": 0.0, "repeat_payers": [], "payers": [],
            "known_verifications": [],
            "noise": {"large_txs": [], "large_tx_count": 0},
        }

    by_payer: Dict[str, List[float]] = {}
    large: List[dict] = []
    for t in transfers:
        amount = float(t.get("amount_usdc") or 0.0)
        if amount >= large_threshold_usdc:
            large.append(t)
            continue
        by_payer.setdefault(t["payer"], []).append(amount)

    # Split known verifiers out of the operator bucket.
    known_txs = 0
    known_bucket = []
    operators: Dict[str, List[float]] = {}
    for payer, amounts in by_payer.items():
        if payer.lower() in known:
            known_txs += len(amounts)
            known_bucket.append({
                "payer": payer,
                "label": known[payer.lower()],
                "txs": len(amounts),
                "total_usdc": round(sum(amounts), 6),
            })
        else:
            operators[payer] = amounts

    payers = [
        {
            "payer": payer,
            "txs": len(amounts),
            "total_usdc": round(sum(amounts), 6),
            "avg_usdc": round(sum(amounts) / len(amounts), 6),
        }
        for payer, amounts in operators.items()
    ]
    payers.sort(key=lambda e: (-e["total_usdc"], -e["txs"]))

    paid_txs = len(transfers) - len(large) - known_txs
    total = sum(sum(v) for v in operators.values())
    return {
        "total_txs": paid_txs,
        "total_usdc": round(total, 6),
        "unique_payers": len(by_payer),
        "external_unique_payers": len(operators),
        "known_verification_txs": known_txs,
        "avg_check_usdc": round(total / paid_txs, 6) if paid_txs else 0.0,
        "repeat_payers": [e for e in payers if e["txs"] >= 2],
        "payers": payers,
        "known_verifications": known_bucket,
        "noise": {
            "large_txs": [
                {"tx_hash": t["tx_hash"], "payer": t["payer"],
                 "amount_usdc": round(t["amount_usdc"], 2)}
                for t in large
            ],
            "large_tx_count": len(large),
        },
    }


def _summary(report: dict, address: str, days: int) -> str:
    lines = [
        f"== On-chain recon: {address} (last {days}d) ==",
        f"Micro-payment txs: {report['total_txs']}  |  total {report['total_usdc']} USDC"
        f"  |  unique payers: {report['unique_payers']}"
        f"  |  avg check: {report['avg_check_usdc']} USDC",
    ]
    if report["repeat_payers"]:
        lines.append("Repeat payers (operators — talk to these):")
        for e in report["repeat_payers"][:10]:
            lines.append(f"  {e['payer']}  {e['txs']} txs, {e['total_usdc']} USDC total")
    else:
        lines.append("Repeat payers: none in window")
    if report.get("known_verification_txs"):
        for e in report.get("known_verifications", []):
            lines.append(f"Known verifications (excluded from operator stats): "
                         f"{e['label']}: {e['txs']} txs, {e['total_usdc']} USDC")
    if report["noise"]["large_tx_count"]:
        lines.append(
            f"Noise: {report['noise']['large_tx_count']} large transfer(s) "
            f"(>= {LARGE_TX_NOISE_THRESHOLD_USDC:g} USDC) excluded from stats"
        )
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="On-chain USDC payment recon (read-only)")
    ap.add_argument("--address", default=DEFAULT_RECEIVER, help="receiver wallet to analyze")
    ap.add_argument("--days", type=int, default=7, help="lookback window in days")
    ap.add_argument("--rpc", default=os.getenv("BASE_RPC_URL", DEFAULT_RPC))
    ap.add_argument("--contract", default=USDC_BASE)
    ap.add_argument("--chunk", type=int, default=DEFAULT_CHUNK_BLOCKS,
                    help="initial blocks per eth_getLogs call; ranges are halved "
                         "automatically when the node refuses them")
    ap.add_argument("--out", default="", help="write JSON report here")
    args = ap.parse_args(argv)

    from web3 import Web3
    w3 = Web3(Web3.HTTPProvider(args.rpc, request_kwargs={"timeout": 30}))
    if not w3.is_connected():
        print(f"RPC not reachable: {args.rpc}")
        return 2
    to_block = w3.eth.block_number
    from_block = max(1, to_block - int(args.days * 86400 / BLOCK_TIME_SECONDS))
    print(f"Scanning blocks {from_block}..{to_block} ({args.days}d)...")

    transfers = fetch_incoming_transfers(
        args.rpc, args.address, args.contract,
        from_block=from_block, to_block=to_block, chunk_size=args.chunk,
    )
    report = classify_transfers(transfers)
    report["address"] = args.address
    report["window_days"] = args.days
    report["from_block"] = from_block
    report["to_block"] = to_block
    report["generated_at"] = datetime.now(timezone.utc).isoformat()

    print(_summary(report, args.address, args.days))
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=2)
        print(f"Report saved: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())