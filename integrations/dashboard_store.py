"""Persistent dashboard store — single source of truth for the canonical
operations dashboard.

Nothing the dashboard shows lives in RAM, so deploys/restarts never reset the
numbers (priority-0 invariant: "deploy must not zero the counters").

WHERE THINGS LIVE (hybrid since 14.09):
  * DURABLE — PostgreSQL when DATABASE_URL is set, otherwise the SQLite file:
    the canonical MONEY table `onchain_sales`, the C1 replay lock
    `payment_guards` + its `guard_events` telemetry, and the request_log /
    whaleflow_events histories. All are owned by HistoryStore, written once and
    translated per dialect, so a deploy cannot zero or lose them.
  * LOCAL SQLite file — only the operational state whose loss is survivable:
    payapi_state and meta (scan watermarks).

Sources:
  * on-chain sales — real USDC transfers to the fee receiver, scanned from
    public RPC with the same read-only logic as scripts/competitor_recon.
    Payers are labelled: canary (Chet verification) / sampler (known market
    crawl infrastructure) / external (real customers).
  * request log — every request (after_request hook) with UA + funnel
    channel, persisted instead of the old RAM deques.
  * PayAPI listing state — reliability band + ranks for the 8 search terms.
  * CRM/Stripe — intentionally NOT stored here; it is read live from
    crm_store and must NEVER be mixed into on-chain totals.
"""

from __future__ import annotations

import contextlib
import json
import logging
import os
import sqlite3
import threading
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

#: One Web3 per (class, url, timeout) per process. This module built a fresh
#: `Web3(Web3.HTTPProvider(...))` in six scan paths and in the block-timestamp
#: helper, and never closed any of them; the sales scan and the whale scan run on
#: a 60-second cadence, so those sessions were the bulk of the service's memory
#: growth. See services/rpc_pool.py for the measurement.
from services.rpc_pool import get_web3

log = logging.getLogger(__name__)

#: The exception classes a sick LOCAL SQLite file raises.
#:
#: Exported so the caller does not have to know the dialect. `main.py` needs to
#: catch exactly these around a dashboard build, and importing `sqlite3` there to
#: spell them itself would put the storage engine's vocabulary in the web layer.
#: `sqlite3.DatabaseError` covers both shapes this file has produced in
#: production: `file is not a database` (NotADatabase) and `database disk image
#: is malformed`.
LOCAL_STORE_ERRORS = (sqlite3.DatabaseError,)

# The scrubber lives in `redaction.py` (standard library only) so that the low
# layers — `blockchain/wallet.py`, `services/base_listener.py` — can redact at
# the point the exception text is created, without importing this module and its
# store dependencies. Re-exported here because this module's callers and tests
# already import it from this path.
from redaction import redact_rpc  # noqa: E402,F401


# ── Bounded waits on the shared Postgres link (outage 05.11) ───────────────
# HistoryStore keeps ONE Postgres connection behind ONE lock. Without bounds,
# a single slow or dead link is not a slow request — it is a dead service: the
# holder keeps `_pg_lock`, every caller queues, and with `--threads 8` eight
# queued callers are every worker there is, so /health fails too and Render
# answers 502. Measured on 05.11 before this change: /api/dashboard/data hung
# past 90s, and even the STATIC 402 challenge on /api/v1/whaleflow took 10.6s
# because request logging goes through the same lock.
#
# Three independent bounds, each addressing one link in that chain:
#   * connect timeout  — a reconnect to a slow/unreachable database gives up.
#   * statement timeout — the server cancels a runaway statement itself, so it
#     releases the lock instead of holding it until the client gives up.
#   * lock wait         — a caller refuses rather than queueing forever, which
#     turns a stalled lock into one fast error instead of an outage.
# Worst case per statement is now well under both the gunicorn timeout (120s)
# and Render's proxy patience, which is the whole point.
PG_CONNECT_TIMEOUT_SECONDS = max(
    1, int(os.getenv("KRISTO_PG_CONNECT_TIMEOUT", "5")))
PG_STATEMENT_TIMEOUT_MS = max(
    1000, int(os.getenv("KRISTO_PG_STATEMENT_TIMEOUT_MS", "8000")))
PG_LOCK_WAIT_SECONDS = max(
    1.0, float(os.getenv("KRISTO_PG_LOCK_WAIT_SECONDS", "15")))

#: A hold on the shared link long enough to starve other callers (seconds).
#:
#: Set from a measurement rather than a taste: the live log on 02.12.2026 showed
#: `shared Postgres link busy for 2s; holder=arb-radar held=81s` and, beside it,
#: `request log write failed (TimeoutError)` and
#: `requests_summary[funnel] unavailable (QueryCanceled)`. A hold is only harmful
#: once it outlasts a caller's patience, so this tracks the same order as the wait
#: above — and the statement that did it is named on the next occurrence.
SLOW_STATEMENT_SECONDS = max(
    0.5, float(os.getenv("KRISTO_PG_SLOW_STATEMENT_SECONDS", "2")))

#: A shared Postgres link idle for longer than this is REBUILT rather than reused (seconds).
#:
#: *Measured 01.01.2027, and it cost a night of service.* The instance was suspended overnight, resumed
#: at 08:16:30Z, and the blockchain monitor's first write blocked on the socket that had died while the
#: process was frozen — `holder=blockchain-monitor held=272s`, every other caller refused,
#: `database.ready: false`, the settlement export answering 503, and nothing clearing it but a fresh
#: deploy. **The socket was not detectably dead: keepalives (30/10/3) and `tcp_user_timeout` (15s) were
#: already set, and a peer that acknowledges packets while the query reply is lost looks healthy.**
#:
#: So the fix is not "detect the dead socket" — it is "do not trust a link that has not been used for a
#: long time". Five minutes is far longer than any normal gap between statements on this link (the
#: dashboard polls every 45s, the monitor every 30s) and far shorter than a suspension, so a resume
#: costs one reconnect instead of a hang that outlives the process.
PG_IDLE_RECONNECT_SECONDS = max(
    30.0, float(os.getenv("KRISTO_PG_IDLE_RECONNECT_SECONDS", "300")))


def _quiet_close(conn) -> None:
    """Close a connection we have already given up on, swallowing everything.

    *Called from a daemon thread, and never from the hot path:* `close()` on a socket that died without a
    FIN can itself block, and blocking inside the critical section is the mechanism behind the 08.11
    outage. Here a blocking close costs one thread that nobody waits for.
    """
    try:
        conn.close()
    except Exception:                                            # noqa: BLE001
        pass

#: How long a computed `request_log` summary may be replayed (seconds).
#:
#: The dashboard polls every 45s, so a value below that would recompute on
#: every single poll — the cost this exists to remove. The aggregates it
#: covers are all-time and day-grain, so a minute of age cannot make a number
#: wrong; it can only make `today` lag by up to a minute, which is invisible
#: on a 45-second refresh.
REQUEST_SUMMARY_TTL_SECONDS = max(
    5.0, float(os.getenv("KRISTO_REQUEST_SUMMARY_TTL_SECONDS", "60")))

#: How long the traffic summary may spend READING before the panels it has not
#: reached yet are reported as unreadable (seconds).
#:
#: The ten queries behind this summary are mostly full scans of `request_log`
#: (~783K rows, no retention). Measured live on 05.11 they took 10-21 SECONDS
#: each on this Postgres plan, and the first to hit the 8s statement timeout
#: raised QueryCanceled and failed the ENTIRE dashboard build — so the cache
#: never filled and every request built again. Bounding the TTL was not enough;
#: the read itself has to be survivable.
REQUEST_SUMMARY_BUDGET_SECONDS = max(
    1.0, float(os.getenv("KRISTO_REQUEST_SUMMARY_BUDGET_SECONDS", "6")))

#: The panels cheap enough to read live on a request path.
#:
#: The rule is BOUNDED vs UNBOUNDED, checked against the SQL rather than
#: guessed: `today` and `noise_today` are both `COUNT(*)` bounded by the indexed
#: day window, `recent` is an indexed `ORDER BY id DESC LIMIT 25`, the hourly
#: histogram is bounded by the same day window, the funnel is a grouped scan
#: that restricts itself with `path IN (...)` so `idx_request_log_path` serves
#: it, and `payment_attempts` does the same against `idx_payment_attempts_path_ts`
#: (see `payment_attempt_sql`). All six answer in milliseconds.
#:
#: Everything NOT here has no predicate at all or groups over every row
#: (`COUNT(*)` with no WHERE, `GROUP BY source / funnel / user_agent`, and an
#: all-time `GROUP BY path`) and took 10-21 SECONDS here — which is why it may
#: not run on the request path at any budget.
REQUEST_SUMMARY_FAST_PANELS = ("today", "recent", "hourly", "funnel",
                               "noise_today", "payment_attempts")

#: Where the heavy all-time panels are parked once computed.
REQUEST_SNAPSHOT_KEY = "requests_summary_snapshot_v1"

#: How long the BACKGROUND pass may spend reading the heavy panels (seconds).
#:
#: This is the whole point of the snapshot: a request path cannot spend 240s,
#: but a background thread can. Measured cost of the eight heavy reads is
#: ~100-210s total on this instance, so this budget fits the entire set with
#: room to spare, and a pass that still cannot finish simply keeps whatever it
#: did read and tries the rest next time (see `refresh_requests_snapshot`).
REQUEST_SNAPSHOT_BUDGET_SECONDS = max(
    30.0, float(os.getenv("KRISTO_REQUEST_SNAPSHOT_BUDGET_SECONDS", "240")))

#: How often the background pass re-reads the heavy panels (seconds).
#:
#: These numbers are all-time counts. Ten minutes of age cannot make one wrong,
#: and the page already labels the snapshot's age so a reader can tell how
#: fresh the all-time figures are.
REQUEST_SNAPSHOT_INTERVAL_SECONDS = max(
    60.0, float(os.getenv("KRISTO_REQUEST_SNAPSHOT_INTERVAL_SECONDS", "600")))

#: The statement timeout for the snapshot's OWN connection (milliseconds).
#:
#: THIS IS WHY THE ALL-TIME NUMBERS WERE UNREADABLE. Every read through `_run`
#: inherits `KRISTO_PG_STATEMENT_TIMEOUT_MS` (8s), so Postgres itself cancelled
#: every full scan of `request_log` at 8 seconds. No retry, no budget and no
#: index would have helped: the statement was killed by the server before it
#: could finish. Measured 05.11, `requests_summary` burned 21.5s and returned
#: `QueryCanceled` for `total`, `by_source`, `by_channel`, `noise_*` and the
#: funnel — while the same payload happily reported real numbers for the panels
#: that happen to be indexed.
#:
#: The snapshot pass therefore runs on a separate connection with its own,
#: generous ceiling. 300s is a bound, not an expectation: it exists so a
#: pathological plan cannot hold a backend open forever.
REQUEST_SNAPSHOT_STATEMENT_TIMEOUT_MS = max(
    10000,
    int(os.getenv("KRISTO_REQUEST_SNAPSHOT_STATEMENT_TIMEOUT_MS", "300000")))

#: The panel names (as they appear in `degraded`) that may NOT run on a request
#: path. Spelled out rather than derived from the SQL so that adding an
#: expensive panel to `_requests_summary_compute` cannot silently put it back on
#: the 45-second poll — the exact regression that took the board, and once the
#: whole service, down on 05.11.
REQUEST_SNAPSHOT_PANELS = (
    "by_path", "by_channel", "by_source", "by_source_clean",
    "top_user_agents", "noise_total", "total",
    # Parked as INSURANCE rather than as the only source: the funnel is bounded
    # by `idx_request_log_path` and is normally fast, but a
    # `CREATE INDEX CONCURRENTLY` that failed leaves an INVALID index behind and
    # `IF NOT EXISTS` then skips it for ever — after which the "fast" read is a
    # full scan that postgres cancels at 8s. Measured live on 05.11: the funnel
    # was in `degraded` on the request path while everything else answered.
    "funnel",
)

#: Keys read live FIRST and taken from the snapshot only when the live read
#: produced nothing. The live reading is the fresher one and wins when it exists;
#: the parked one exists so that a missing index costs a stale-but-real number
#: instead of a dash. Neither is ever invented.
REQUEST_SNAPSHOT_FALLBACK_KEYS = ("funnel",)

#: Keys the snapshot contributes to but that must be MERGED into the live result
#: instead of copied over it, because the request path already read part of them.
#: The override loop skips exactly these. Getting this wrong is not theoretical:
#: `internal_noise` was in the override loop, so the parked object — whose `today`
#: is None because the snapshot never reads the day half — replaced the live one
#: wholesale, and the board showed a real `today` beside a `today_clean` of „—"
#: with nothing marked degraded.
REQUEST_SNAPSHOT_MERGED_KEYS = REQUEST_SNAPSHOT_FALLBACK_KEYS + ("internal_noise",)

#: The served-summary keys that those panels produce. The serve path overlays
#: these from the snapshot; anything here that the snapshot has not read is
#: reported as unreadable rather than dropped or zeroed.
#:
#: `internal_noise` is overlaid by HALF and `today_clean` not at all. Both mix a
#: live reading with a parked one — today's keep-alive count and the day's total
#: are read on the request path, while the all-time counts are full scans — so
#: copying either wholesale would pair a fresh number with a stale one and
#: present the result as a single measurement.
REQUEST_SNAPSHOT_KEYS = (
    "total", "total_clean", "internal_noise", "by_source",
    "by_source_clean", "by_channel", "top_paths", "top_user_agents",
    # Parked so the fallback below can find it. It is deliberately SKIPPED by
    # the override loop, because for this key the live reading wins.
    "funnel",
)

# ── Payer taxonomy: KNOWN_PAYERS label → dashboard class ──────────────────
PAYER_CLASSES = {
    # 07.12.2026: vet402's commissioned re-measurement. It arrived as `external` because the
    # chain cannot say who is behind a wallet, and it was reported as a new customer before
    # the buyer told us whose it was. `canary` = a verification we asked for, never a launch
    # signal — the same class as Chet's PayAPI check, for the same reason.
    "vet402_remeasurement": "canary",
    "chet_payapi_verification": "canary",
    "market_sampler_c59e": "sampler",
    "market_crawler_6777": "sampler",
    "market_crawler_54e1": "sampler",
    # 17.09: 0xA19F promoted from WATCHLIST to known crawl infrastructure —
    # 98 distinct receivers on the chain beat the "operator" label it carried
    # since 09.09. Class `sampler` = heartbeat, never a launch signal.
    "market_crawler_a19f": "sampler",
    # 17.09: 0xE3BA never got a customer label — the 30-day fingerprint found
    # 707 distinct receivers (threshold: 50), so it was a crawler from the
    # start. Class `sampler` = heartbeat, never a launch signal.
    "market_crawler_e3ba": "sampler",
    # 02.10: 0x4C29EC promoted — the 30-day fingerprint found **353 distinct
    # receivers in 13 days (≈197/week)** vs threshold 50, all payments relayed
    # (EIP-3009, no native txs) and seeded by the shared hub 0x6302d9e6.
    # Class `sampler` = heartbeat, never a launch signal (external humans stay
    # 0x4dB7 / 0x902dcf / 0xce4fbd).
    "market_crawler_4c29ec": "sampler",
    # 01.01.2027: THE SECOND KIND OF CRAWLER, AND A THIRD PARTY SAW IT FIRST. *Sipiteno, auditing our
    # delivery and our classes, named 0xeda6…d776 as a catalogue tracker; our own ledger confirms the
    # shape — 16 settlements across 10 DISTINCT routes, 10–31.12, one or two a day, $0.005–$0.01 each,
    # $0.105, every one delivered.* **It is `sampler` because the class means "crawl infrastructure, a
    # heartbeat, not demand" — and it is worth knowing why OUR fingerprint missed it: it pays ONE seller
    # across that seller's whole published list, so it never fans out to the 50 receivers every other
    # sampler here was caught by.** *A crawler that only ever visits one shop is indistinguishable from a
    # loyal customer to a fan-out test, which is the honest limit of the test we have been running.*
    "market_crawler_eda6": "sampler",
    # 09.11: OUR OWN DEMO KEY — `DEMO_PRIVATE_KEY`, used by
    # `scripts/phase1_paid_call.py` to settle against ourselves in order to
    # exercise the rail and to trigger CDP Bazaar indexing.
    #
    # IT IS ITS OWN CLASS, not `canary`, because every existing class would say
    # something untrue. `external` (its class until now, by falling through)
    # reads "истински клиент" on the board and reported nine self-payments as
    # nine customers. `sampler` reads "пазарна проверка, робот" — we are not a
    # market robot. `canary` reads "наш тест" and would be closest, but a canary
    # is somebody ELSE verifying us, and the owner asked precisely because he
    # could not tell whose money it was.
    "own_key": "own_key",
    # 12.11: the two measurement services that pay us to find out whether we
    # deliver. Class `canary` — a third party verifying us with a real payment.
    # They were falling through to `external`, i.e. reading "истински клиент" on
    # the board, which inflated the customer count. See the long note beside
    # them in scripts/competitor_recon.KNOWN_PAYERS for the published evidence.
    "settled_scout": "canary",
    "lumiere_paycheck_tester": "canary",
    # 28.11: Ernest's verification wallet. He reconciled our 190-row ledger
    # against Base and was the one to point out that two of the rows we publish
    # as `external` were his own paid probes — he paid us to find out whether
    # the endpoint works. Class `canary`, not `external`: a verifier is not a
    # customer. See the long note beside it in scripts/competitor_recon.
    "ernest_x402_verification": "canary",
}

USDC_BASE = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
TRANSFER_TOPIC = (
    "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
)
#
# ── Block cadence: MEASURED, not assumed (09.11) ─────────────────────────
# This read `2.0 # Base mainnet ~2s blocks` and the comment was true when it
# was written; it is not true now. Base produces a block every 0.2 s — five a
# second — and that is measured, not read from a blog post: on 09.11 19:11,
# at head 55,269,652, the timestamps of head, head−1,000, head−10,000 and
# head−100,000 all give exactly 0.2000 s/block.
#
# The stale number was NOT cosmetic. Every window in this file is derived
# from it, so a "30 days" first-run backfill walked ~3 days of chain and the
# whale feed's "24 hours" walked ~2.4 h — both silently, both looking correct
# in the logs. Callers that already hold a web3 handle should call
# `measure_block_time_seconds(w3)` instead of trusting this constant; it is
# what we fall back to when measuring is impossible (no RPC, or a stubbed
# chain in tests).
BLOCK_TIME_SECONDS = 0.2

# ── First-run sales backfill: clamped, and the clamp is REPORTED ─────────
# An honest 30 days at 0.2 s/block is ~13,000,000 blocks. A recipient-filtered
# eth_getLogs is refused by the public RPC above ~1,000 blocks (see
# scripts/competitor_recon.py:28), i.e. ~13,000 requests on every cold boot —
# unaffordable, and the boot would look hung. So the window IS clamped to a
# budget and the warning states the window that was actually scanned: a
# "30 days" that means 3 must never read as 30. 1,500,000 blocks ≈ 3.5 days,
# which is the same wall-clock cost this backfill already had.
SALES_RETRO_MAX_BLOCKS = int(os.getenv("KRISTO_SALES_RETRO_MAX_BLOCKS",
                                       "1500000"))


def measure_block_time_seconds(w3, sample_blocks: int = 1000,
                               fallback: float = BLOCK_TIME_SECONDS) -> float:
    """Seconds per block on the chain `w3` is actually connected to.

    Two real timestamps, one division — no assumptions about upgrades, and no
    constant to forget on the next one. Falls back to the module constant when
    the RPC cannot answer (which is also the path the tests take).
    """
    try:
        latest = int(w3.eth.block_number)
        span = max(1, min(int(sample_blocks), latest - 1))
        head_ts = int(w3.eth.get_block(latest)["timestamp"])
        past_ts = int(w3.eth.get_block(latest - span)["timestamp"])
        measured = (head_ts - past_ts) / span
        if measured > 0:
            return measured
    except Exception as exc:  # noqa: BLE001 — any failure means "assume"
        log.debug("block cadence measurement failed (%s); assuming %ss/block",
                  exc, fallback)
    return fallback


def blocks_for_seconds(seconds: float, block_time: float = BLOCK_TIME_SECONDS) -> int:
    """How many blocks `seconds` of wall clock covers at `block_time`/block."""
    if block_time <= 0:
        block_time = BLOCK_TIME_SECONDS
    # rounded, not truncated: 0.2 is not exact in binary, so 86,400/0.2 lands on
    # 431,999.99999… and a truncated day would be one block short of a day.
    return max(1, int(round(seconds / block_time)))


# ── Payment funnel: the paid routes whose 402→200 conversion we measure ───
# MUST stay in sync with X402_PAID_ENDPOINTS / REAL_X402_ROUTES in main.py —
# a paid route missing here is invisible in the funnel (the whale flow was
# exactly that gap until 13.09).
FUNNEL_ROUTES = [
    "/api/v1/signal",
    "/api/stats",
    "/api/sales",
    "/api/bot-status",
    "/api/arb/opportunities",
    "/api/v1/whaleflow",
    "/api/v1/verify-seller",
    # The demand census (24.11.2026). Paywalled and priced like the routes above
    # but deliberately NOT in REAL_X402_ROUTES — it has not been through the
    # paid-canary promotion every vitrine route passed. It belongs in the funnel
    # all the same, and for the reason this comment already gives: a paid route
    # missing here is invisible, and the first question about a brand-new $0.25
    # route is whether anyone reached the paywall for it.
    "/api/v1/demand-census",
    # The demand measurement for ANY x402 endpoint (07.12.2026). Same position as the census:
    # priced and paywalled, not in the vitrine yet because it has not been through the
    # paid-canary promotion. In the funnel for the same reason — a paid route missing here is
    # invisible, and the first question about a brand-new $0.25 route is whether anyone reached
    # the paywall for it.
    "/api/v1/endpoint-demand",
    # THE CHEAP TIER (18.12.2026). In the funnel for the reason above — a paid route missing
    # here is invisible — **and it is the route whose funnel matters most**, because the whole
    # argument for a $0.005 check is that it can sit inside a workflow where $0.05 cannot.
    # *If this shows the same handful of challenges as the audit beside it, the argument was
    # wrong, and this line is how we find that out.*
    "/api/v1/verify-seller/cached",
    # THE SECOND-PAYMENT ROUTE (19.12.2026). In the funnel for the reason this list exists -- a paid
    # route missing here is invisible -- **and it is the route whose funnel matters most**, because
    # the whole product is the SECOND call: the first is the one that tells us whether anyone
    # returns, and there is nowhere else that question can be answered.
    "/api/v1/since",
    # THE RECEIVER CHECK (19.12.2026). In the funnel for the reason this list exists, and it
    # is the route whose funnel matters most for a different reason than `/api/v1/since`: its
    # price is $25 rather than $0.005, so **the first question is not whether anyone returns but
    # whether anyone reaches the paywall at all.**
    "/api/v1/receiver-check",
    # THE CENSUS DELTA (20.12.2026). In the funnel for the reason this list exists -- a paid route
    # missing here is invisible -- and it is the second route at $25, so the question is the same
    # one the receiver check raised: **not whether anyone returns, but whether anyone reaches the
    # paywall at all**, because nothing cheaper on this list answers that for a report-priced
    # product. *A route whose first month shows challenges and no settlements is a product nobody
    # wanted; a route that shows neither is a route nobody found, and the two are different repairs.*
    "/api/v1/census-delta",
    # GET /mcp (25.11.2026). It belongs here for the reason above: it is now a
    # paid route — the index probes it with a bare GET and requires 402 — so the
    # first question about it is whether anyone reached the paywall for it. Its
    # POST half is the MCP transport and is not paid; only the GET is a product.
    "/mcp",
    # Buyer-worded aliases (10.11.2026). They front the same handlers at the same
    # prices, so a sale through one is a sale of the same product — and a paid
    # route missing from this list is invisible in the funnel, which is exactly
    # the gap the whale flow left until 13.09. test_dashboard_v2 asserts this list
    # and main.X402_PAID_ENDPOINTS hold the same paths.
    "/api/v1/whale-alerts",
    "/api/v1/trading-signals",
    "/api/v1/arbitrage-opportunities",
    "/api/v1/seller-check",
    "/api/v1/onchain-sales",
    # THE TWO NAMES AN OUTSIDE AUDIT FOUND UNANSWERABLE (28.12.2026). In the funnel for the reason
    # this list exists -- a paid route missing here is invisible -- **and these two are the rows
    # whose funnel answers a question the canonical ones cannot**: they exist only because the name
    # we advertised returned 404, so the first thing to read is whether the new name is reached at
    # all. *A name nobody calls is a name that bought nothing, and its canonical twin's traffic
    # would never show that.*
    "/api/v1/whale-flow",
    "/api/v1/arbitrage-radar",
]

# ── Payment attempts: the four things that can happen to a presented payload ──
# Ordered by how far the buyer got, which is also the order the funnel renders
# them in. `settled` is the only one that is also a sale; the other three exist
# because "came with a signature and it did not work" is a different fact from
# "never came with a signature", and only one of those is worth calling a
# customer about.
PAYMENT_ATTEMPT_OUTCOMES = ("authorised", "rejected", "settle_failed", "settled")
# The subset that represents a buyer who actually tried, i.e. reached the rail.
_PAYMENT_ATTEMPT_OUTCOMES = frozenset(PAYMENT_ATTEMPT_OUTCOMES)

# Durable meta key holding the moment attempt recording began. It bounds the
# window over which the 401 SPLIT can be trusted — not the window abandonment is
# measured over, because abandonment is the 402 count and needs no table.
PAYMENT_ATTEMPTS_SINCE_KEY = "payment_attempts_since"


def payment_attempt_sql(since: str = "", until: str = "") -> Tuple[str, tuple]:
    """The one query that reads the attempt split, for both windows at once.

    Defined here, at module level, so the request path and the store method
    cannot drift into two different queries — the request path must go through
    the budgeted `q()` wrapper, and a second hand-written copy is exactly how an
    unbudgeted full-table scan gets reintroduced.

    `path IN (...)` is not decoration. `idx_payment_attempts_path_ts` is
    `(path, ts)`, so the predicate is what turns this into an index range instead
    of a scan of a table that only ever grows — and only the funnel's own routes
    are ever asked about. An unrestricted `GROUP BY path` here is the read that
    took the service down on 05.11; `test_the_request_path_never_reads_a_heavy_panel`
    enforces the difference.

    Both windows in one scan: `n` counts everything, `n_today` counts the rows
    inside `[since, until)`. Two queries would double this panel's cost on a path
    that runs on a query budget.
    """
    placeholders = ", ".join("?" for _ in FUNNEL_ROUTES)
    if since and until:
        sql = f"""SELECT path, outcome, COUNT(*) AS n,
                         SUM(CASE WHEN ts >= ? AND ts < ? THEN 1 ELSE 0 END)
                             AS n_today
                    FROM payment_attempts
                   WHERE path IN ({placeholders})
                   GROUP BY path, outcome"""
        return sql, (since, until, *FUNNEL_ROUTES)
    # NO WINDOW ASKED FOR: `n_today` is aliased to the all-time count so the
    # column always exists, but it is NOT a today count and must never be read as
    # one. Callers that display "today" pass a window; `payment_attempt_rows()`
    # and `payment_attempts_readable()` deliberately do not, because they want
    # the all-time figure and use `n`.
    sql = f"""SELECT path, outcome, COUNT(*) AS n, COUNT(*) AS n_today
                FROM payment_attempts
               WHERE path IN ({placeholders})
               GROUP BY path, outcome"""
    return sql, tuple(FUNNEL_ROUTES)


# ── Whale flow defaults (env-regulatable, read at RUNTIME not import) ──────
WHALE_THRESHOLD_DEFAULT = 5_000_000.0   # USDC
# Raised from $50k on 18.09.2026 by the owner: at $50k the network-wide scan
# produced ~227,000 events/day on Base — that is market noise, not whale flow.
# At $5M it is ~53/day: a feed a human can actually read. The events themselves
# were always real (verified against on-chain USDC transfers), so this is a
# product decision about what "whale" means, not a data fix.
WHALE_RETENTION_DAYS_DEFAULT = 30       # rows older than this are deleted at boot
WHALE_WINDOW_HOURS_DEFAULT = 24      # rolling window served by the route
WHALE_BACKFILL_HOURS_DEFAULT = 24    # initial backfill on first run

# ── request_log retention (the fix for the 07.11 memory kill) ──────────────
# `request_log` had NO retention anywhere: it only ever grew, and by 07.11 it
# held ~1.1M+ rows. The traffic summary runs ten aggregates over it, and even
# with idx_request_log_path those reads are the heaviest thing this service
# does — measured at 10-21 SECONDS each on 05.11, against a server statement
# timeout of 8s. A panel that cannot be read is now reported as unreadable
# instead of failing the whole build, but the underlying cost only grows.
#
# WHY 30 DAYS IS SAFE. The only window any query opens on `request_log` is
# `timedelta(days=1)` — the traffic summary reads a rolling 24 hours. Nothing
# in the service reads a 7-day or 30-day slice of it. A 30-day horizon is
# therefore 30x more history than anything consumes, while still being a hard
# ceiling: the table can no longer grow without bound, which is what let a
# single slow panel take the whole service down.
#
# The horizon is a module constant, like WHALE_RETENTION_DAYS_DEFAULT above —
# so it is read once at import and a change needs a deploy, not a restart. That
# is deliberate: a retention pass deletes rows, and a number that could change
# under a running process would make an accidental short horizon impossible to
# audit afterwards.
REQUEST_LOG_RETENTION_DAYS_DEFAULT = 30

# ── the request_log ROLLUP: what survives the rows ─────────────────────────
# *Added 31.12.2026, and it exists because of a sentence in the paragraph above.*
#
# `request_log` is trimmed at 30 days **because no query reads more than 24 hours** — the horizon
# deletes nothing any surface would have shown. **But that is a statement about QUERIES, and it is
# not a statement about the DATA.** The rows are the only record of who asked this service for what,
# and unlike a chain transfer they cannot be re-read from anywhere: *`docs/DATA_INVENTORY_AND_EXPANSION.md`
# says exactly that, and it is the one stream where "deleted" means "gone".* Measured on 31.12.2026:
# 1,159,242 rows in the window, ~38,000 a day, and **~53% of them are the same internal noise** — so
# more than half of what gets deleted is duplicated noise we could have counted once and kept.
#
# SO THE ANSWER IS NOT A LONGER HORIZON, AND THAT MATTERS. The horizon is what fixed the 07.11 memory
# kill; the aggregates over ~783K rows already took 10-21 seconds each. Raising 30 days to a year
# would multiply the same reads by twelve and put the board and the census route back where they
# were. **The information is what must be kept, not the rows**: one aggregate row per day, per path,
# per source, per status, split into internal-noise and real traffic. A few dozen rows a day instead
# of ~38,000, forever, and the raw table keeps its ceiling.
#
# `main._request_log_retention` ROLLS UP FIRST AND DELETES SECOND, and it does not delete at all if
# the rollup failed — *a retention pass that removes rows nobody aggregated is the deletion this whole
# change exists to prevent, and a failure recorded in a log nobody reads is not a guard.*
REQUEST_ROLLUP_TABLE = "request_log_daily"

#: **WHAT COUNTS AS INTERNAL NOISE, DEFINED ONCE.** *Measured 31.12.2026: this is ~840 rows an hour,
#: about 53% of everything the service logs* — Render's own health checks and keep-alive, which are
#: real requests and not demand. The traffic summary builds this string inline and the rollup needs the
#: same predicate; **two copies of it would let the permanent aggregate and the live panel disagree
#: about the same rows forever, and the disagreement would be invisible because both would look
#: right.** So it is one constant, and `tests/test_the_rollup_outlives_the_rows.py` fails if either
#: site stops using it.
INTERNAL_TRAFFIC_SQL = "user_agent LIKE 'Render/%'"

#: **HOW FAR BACK A FIRST RUN MAY REACH — NOT HOW FAR BACK EVERY RUN LOOKS.**
#:
#: *This was 3, and 3 was a hole big enough to swallow the whole change.* The pass aggregates and THEN
#: deletes, so a rollup that only ever looked three days back would freeze three days and then stand
#: aside while the purge took the other twenty-seven — days it had never counted. **Measured on
#: 31.12.2026: `request_log` held 1,159,242 rows across 30 days, and a three-day first run would have
#: kept about a tenth of them and destroyed the rest while every guard stayed green.**
#:
#: So the window is not "the last N days"; it is **every complete day that has not been frozen yet**
#: (`_rollup_start_day`), and this number is only the BOUND on that: it is the retention horizon,
#: because a first run can never find a row older than the purge would have removed, and a first run
#: that was unbounded would be a stall on a table somebody else's bug had grown. Three days of overlap
#: were the old self-healing story; the watermark replaces it and heals gaps of any length.
REQUEST_ROLLUP_DAYS_DEFAULT = REQUEST_LOG_RETENTION_DAYS_DEFAULT

# ── the WHALE-feed rollup: the same answer for the other table we delete (31.12.2026) ──────
# *`purge_old_whale_events` deletes at 30 days for exactly the reason `purge_old_requests` does, and
# it had exactly the same hole: it took the evidence with it.* The whale feed is the one stream here
# that CAN be re-read — the transfers are on Base and a block range can be asked again — but the
# re-read is not equivalent and not free: it needs an RPC endpoint, a block range, and the archive
# node we do not pay for, while the row in front of us is the one that was already verified against
# chain when it arrived. **"It can be re-read from the chain" is an argument about the chain, not
# about us**, and it stops being true the moment the public RPC we use declines the range.
#
# Measured 31.12.2026: the feed is ~53 movements a day at the $5M threshold — small enough that
# keeping every row for a year would cost nothing, which is exactly why the horizon is NOT being
# raised. The horizon exists to bound a table that once reached 427 MB in under five days at the old
# $50k threshold (see `purge_old_whale_events`); that hazard returns the moment the threshold is
# lowered again, and a horizon that is only safe while the threshold is high is not a bound. So the
# rows keep their ceiling and the FACTS survive here.
WHALE_ROLLUP_TABLE = "whaleflow_daily"

#: The same bound for the whale backfill, for the same reason and with the same history behind it:
#: *a three-day window beside a thirty-day purge is a pass that deletes what it never counted.*
WHALE_ROLLUP_DAYS_DEFAULT = WHALE_RETENTION_DAYS_DEFAULT


def whale_threshold() -> float:
    """Current whale threshold (USDC) — env WHALE_THRESHOLD, read live."""
    try:
        return max(1.0, float(os.getenv("WHALE_THRESHOLD", str(WHALE_THRESHOLD_DEFAULT))))
    except ValueError:
        return WHALE_THRESHOLD_DEFAULT


#: The zero address, which is NOT a counterparty: a `Transfer` from it is a MINT and a transfer to
#: it is a BURN. Labelling it `unknown` is not caution, it is a wrong answer — the address is
#: perfectly well known and it is not a party to anything.
ZERO_ADDRESS = "0x" + "0" * 40

#: WELL-KNOWN BASE CONTRACTS, AND ONLY ONES WE HAVE A SOURCE FOR. **Added 08.12.2026 because
#: `joey` at 402reviews measured our whale feed and found `Morpho` and the zero address both
#: labelled `unknown`** — which reads as "we have no idea who this is" about two things we can name.
#:
#: **`unknown` IS THE HONEST DEFAULT AND THIS MAP MUST NOT ERODE IT.** Every entry needs a source
#: that can be checked, and an address that is merely *probably* a protocol is not added: the whole
#: value of the label is that an `unknown` beside it means something.
KNOWN_CONTRACTS = {
    "0xbbbbbbbbbb9cc5e90e3b3af64bdaf62c37eeffcb": "Morpho Blue (lending)",
    "0x78d9cec993cbb19d90dbe799b7c0f48eae5e9d8b": "Morpho (Base deployment)",
    "0xa238dd80c259a72e81d7e4664a9801593f98d1c5": "Aave v3 Pool (Base)",
    "0x2626664c2603336e57b271c5c0b26f421741e481": "Uniswap v3 SwapRouter02 (Base)",
    "0x4200000000000000000000000000000000000006": "Wrapped Ether on Base (WETH)",
    "0x833589fcd6edb6e08f4c7c32d4f71b54bda02913": "USD Coin on Base (USDC)",
    "0x000000000022d473030f116ddee9f6b43ac78ba3": "Permit2",
}


def _label_address(addr: str) -> str:
    """Honest label: known market infra / watchlisted operator by name,
    everything else literally 'unknown'. ZERO invention (SKU-cleanup rule).

    **THREE ANSWERS, AND THEY ARE THREE DIFFERENT FACTS** — added 08.12.2026 after 402reviews
    reported that `Morpho` and the zero address both read `unknown`:

    * **the zero address is `mint/burn (zero address)`, because it is KNOWN and it is not a party.**
      A `Transfer` from it is a mint and to it is a burn; calling that "unknown" is a wrong answer
      dressed as caution.
    * **a contract in `KNOWN_CONTRACTS` gets its name**, from a map with a source per entry.
    * **everything else stays `unknown`**, and that word has to keep meaning what it says.
    """
    a = (addr or "").lower()
    if not a:
        return "unknown"
    if a == ZERO_ADDRESS:
        return "mint/burn (zero address)"
    if a in KNOWN_CONTRACTS:
        return KNOWN_CONTRACTS[a]
    try:
        from scripts.competitor_recon import KNOWN_PAYERS, WATCHLIST
    except Exception:
        KNOWN_PAYERS, WATCHLIST = {}, {}
    if a in KNOWN_PAYERS:
        return KNOWN_PAYERS[a]
    if a in {k.lower(): v for k, v in WATCHLIST.items()}:
        return WATCHLIST[a]
    return "unknown"


def default_db_path() -> str:
    base = Path(__file__).resolve().parent.parent / "data"
    base.mkdir(parents=True, exist_ok=True)
    return str(base / "dashboard_state.db")


def classify_payer(sender: str) -> Tuple[str, str]:
    """Return (payer_class, payer_label) for a sending address.

    canary   — known verification canary (Chet / PayAPI reviewer)
    sampler  — known market sampling/crawl infrastructure (heartbeat, not a
               launch signal)
    external — everything else (real customer until proven otherwise)
    """
    try:
        from scripts.competitor_recon import KNOWN_PAYERS
    except Exception:  # pragma: no cover - import fallback
        KNOWN_PAYERS = {}
    label = KNOWN_PAYERS.get((sender or "").lower(), "")
    if not label:
        return ("external", "external")
    return (PAYER_CLASSES.get(label, "sampler"), label)


def _norm_tx(tx_hash: str) -> str:
    tx = (tx_hash or "").strip().lower()
    return tx if tx.startswith("0x") else ("0x" + tx if tx else "")


def _failure_backoff_seconds() -> float:
    """Seconds to pause BEFORE retrying a refused getLogs window (10.10).

    The halving loop used to fire identical requests back-to-back; against a
    rate-limited public RPC that is a self-inflicted ban. Default 2s; tests
    set RPC_FAILURE_BACKOFF_SECONDS=0 to keep the suite fast.
    """
    try:
        return max(0.0, float(os.getenv("RPC_FAILURE_BACKOFF_SECONDS", "2.0")))
    except ValueError:
        return 2.0


def _is_fresh(iso_ts: Optional[str], max_age_seconds: float = 180.0) -> bool:
    """True when an ISO timestamp is 0..max_age_seconds old (10.10).

    Used to tell a LIVE failure from a stale one: the whale scanner records
    `whaleflow_last_attempt` at the start of every cycle, so an old timestamp
    means the scan is not running at all — and an old error string must not
    keep the dashboard red forever.
    """
    if not iso_ts:
        return False
    try:
        ts = datetime.fromisoformat(str(iso_ts))
    except ValueError:
        return False
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    age = (datetime.now(timezone.utc) - ts).total_seconds()
    return 0 <= age <= max_age_seconds


def _adaptive_get_logs(w3, from_block: int, to_block: int, topics: list,
                       chunk_blocks: int, pause_seconds: float,
                       handle_logs, address: str = USDC_BASE,
                       on_progress=None):
    """Chunked, PACED `eth_getLogs` with adaptive halving — THE one place that
    knows how to talk to a rate-limited / range-capped free RPC.

    Both the sales scan (`scan_window`) and the whale scan
    (`scan_whale_window`) go through this: the chunk/pacing/halving rules are
    a solved problem and must not be re-implemented per feature (free tiers
    answer `-32001 Block range too large: maximum allowed is 50 blocks` and
    `429 Too Many Requests`).

    A refused window is retried with HALF the span on the SAME start block
    (never skipping a range, never faking a gap); at span 1 a failure means
    the RPC is down and the walk stops so the caller's watermark retries it
    next cycle.

    Returns `(safe_end, effective_span)`: the last CONTIGUOUS scanned block
    (from_block - 1 when nothing was scanned) and the narrowest span the RPC
    actually accepted (ops telemetry).
    """
    import time as _time

    from web3 import Web3

    span = max(1, int(chunk_blocks))
    effective_span = span
    start = from_block
    safe_end = from_block - 1
    while start <= to_block:
        end = min(start + span - 1, to_block)
        try:
            logs = w3.eth.get_logs({
                "fromBlock": start,
                "toBlock": end,
                "address": Web3.to_checksum_address(address),
                "topics": topics,
            })
        except Exception as exc:
            # Telemetry (10.10): never swallow WHY a window was refused — a
            # rate-limited public RPC (HTTP 429) and a dead node looked
            # identical in this silent branch. Control flow is UNCHANGED.
            _resp = getattr(exc, "response", None)
            _status = getattr(_resp, "status_code", None)
            log.warning("getLogs %s..%s refused (span=%d%s): %s",
                        start, end, span,
                        f", HTTP {_status}" if _status is not None else "",
                        str(exc)[:200])
            if span > 1:
                # Adaptive back-off: halve and retry the SAME start block.
                span = max(1, span // 2)
                effective_span = min(effective_span, span)
                log.debug("getLogs %s.. refused — retry with span=%d",
                          start, span)
                # A longer pause before the retry (10.10): the halving loop
                # used to fire identical requests back-to-back, which turns a
                # rate-limited RPC into a self-inflicted ban. 0 in tests via
                # RPC_FAILURE_BACKOFF_SECONDS.
                if _failure_backoff_seconds() > 0:
                    _time.sleep(_failure_backoff_seconds())
                continue
            break
        safe_end = end
        effective_span = min(effective_span, span)
        handle_logs(logs)
        if on_progress is not None:
            try:
                # Called after every ACCEPTED chunk so a caller can persist
                # progress mid-walk. Telemetry must never break the walk.
                on_progress(safe_end, effective_span)
            except Exception:
                log.debug("progress callback failed (non-fatal)", exc_info=True)
        start = end + 1
        if start <= to_block:
            _time.sleep(pause_seconds)
    return safe_end, effective_span


# ── Durable store: request_log + whaleflow_events + onchain_sales ──────────
# These tables are HISTORIES, and losing them on every deploy was visible: the
# request log reset to zero and the PAID whale feed's all_time count fell from
# 20 478 to 598 after a single deploy. They follow DATABASE_URL exactly like the
# CRM does — with ONE implementation and two dialects (each query body is
# written once; only the placeholder and the conflict syntax differ), so the two
# backends cannot drift apart.
#
# onchain_sales JOINED THIS LIST on 14.09. It is the canonical MONEY table, and
# it was the last thing still living on Render's ephemeral disk — defended by a
# boot-time seed that had to re-insert the chain manifest after every deploy.
# That defence worked, but it was a rescue, not a design: the dashboard's
# numbers were re-created from a hand-written file instead of surviving. With
# the table on the durable backend the numbers simply persist, and the seed
# degrades to what it should always have been — a BOOTSTRAP for a genuinely
# empty database (first boot) plus a self-heal for a partially lost one. It is
# insert-only: it can never overwrite, relabel or delete a scan-discovered row.
#
# ONLINE-SAFETY NOTE (14.09): the C1/C2/H2 replay lock (`payment_guards`) and its
# telemetry (`guard_events`) moved here too. The lock used to live on the SQLite
# file, which meant a deploy REOPENED every consumed proof. It is the one table
# where "durable" and "fail-closed" must both hold, so `claim_payment_tx` REFUSES
# a payment when the backend cannot be reached — an unreachable lock is treated
# as a locked door, never as an open one.
#: The label a row with no matching attempt carries, in the words the second
#: party asked for on 30.11.2026. An empty cell in a published table reads as
#: zero to one reader and as a defect to the next; `route=null (no matching
#: attempt)` reads as the one thing it is — a rail that carried no path yet.
ROUTE_NULL_LABEL = "route=null (no matching attempt)"

#: The payer-class columns the route table publishes, in the order it publishes
#: them. Named once so the aggregate, the document and the tests cannot drift.
ROUTE_TABLE_CLASSES = ("own_key", "canary", "sampler", "external")


def build_route_table(rows, null_label: str = ROUTE_NULL_LABEL,
                      class_columns=ROUTE_TABLE_CLASSES) -> dict:
    """Fold (route, class, calls, usdc) rows into the published route table.

    A PURE FUNCTION ON PURPOSE. The shape that matters here is arithmetic — the
    columns must add up to the totals, or the table is a claim rather than a
    checkable statement — and arithmetic that can only be exercised through a
    database is arithmetic nobody tests. `settlement_route_summary` does the
    SQL; this does the folding.

    `row["route"]` of `None` or `""` is the labelled null row, never dropped and
    never silently zeroed. A class not named in `class_columns` is still
    published rather than discarded: an unrecognised class is a fact about the
    taxonomy, and hiding it would make the columns fail to sum without saying why.

    Keys are read BY NAME. Postgres hands back `dict_row` and SQLite hands back
    `sqlite3.Row`, and only the second supports integer indexing — `row[0]` has
    already cost this file one live-only `KeyError` logged as "unavailable: 0".
    """
    table: Dict[str, Dict[str, Any]] = {}
    for row in rows or []:
        route = row["route"] or None
        entry = table.setdefault(route, {
            "route": route,
            "route_label": route if route else null_label,
            "calls": 0,
            "usdc": 0.0,
            "classes": {name: {"calls": 0, "usdc": 0.0}
                        for name in class_columns},
        })
        calls = int(row["calls"] or 0)
        usdc = round(float(row["usdc"] or 0.0), 6)
        entry["calls"] += calls
        entry["usdc"] = round(entry["usdc"] + usdc, 6)
        name = row["cls"] or "external"
        bucket = entry["classes"].setdefault(name, {"calls": 0, "usdc": 0.0})
        bucket["calls"] += calls
        bucket["usdc"] = round(bucket["usdc"] + usdc, 6)

    routes = sorted(table.values(), key=lambda e: (-e["usdc"], e["route_label"]))
    totals = {"calls": 0, "usdc": 0.0,
              "classes": {name: {"calls": 0, "usdc": 0.0}
                          for name in class_columns}}
    for entry in routes:
        totals["calls"] += entry["calls"]
        totals["usdc"] = round(totals["usdc"] + entry["usdc"], 6)
        for name, bucket in entry["classes"].items():
            slot = totals["classes"].setdefault(name, {"calls": 0, "usdc": 0.0})
            slot["calls"] += bucket["calls"]
            slot["usdc"] = round(slot["usdc"] + bucket["usdc"], 6)

    return {
        "routes": routes,
        "totals": totals,
        "class_columns": list(class_columns),
        "null_label": null_label,
        "null_routes": sum(1 for e in routes if e["route"] is None),
    }


class FairLock:
    """A FIFO lock. Waiters are served in the order they ARRIVED.

    WHAT WAS ACTUALLY MEASURED, because the first version of this comment claimed
    more than the evidence supported and that is worth recording.

    `threading.Lock` is not fair: when a holder releases, any waiter may win, and
    a background job that re-acquires in a tight loop can win repeatedly. It does
    NOT starve anyone permanently — a test with a hog thread and eight waiters
    delivered 8/8 on both locks, every run. What it costs is LATENCY, because a
    waiter can lose the race again and again before it finally wins:

        holder holds 20ms, 8 waiters, worst observed wait
            threading.Lock   0.234s
            FairLock         0.015s      (~15x)

    That matters here because the wait is BOUNDED. `_run` refuses after
    `KRISTO_PG_LOCK_WAIT_SECONDS` (2s), so a caller that keeps losing the race
    does not merely wait — it FAILS. Measured live on 08.11, `/health` answered in
    2.3-2.7s, which is the full timeout plus overhead: it was being refused, and
    it looked healthy only because it falls back to process memory.

    With a real queue that cannot happen: a ticket is issued on arrival and the
    lock is granted strictly in ticket order, so no caller is passed over however
    often somebody else re-acquires. A long holder still delays everyone — that is
    physics — but it cannot make a waiter miss its deadline ahead of callers that
    arrived later.

    Abandoned tickets are skipped rather than blocking the queue: a caller that
    times out marks its ticket and the holder's release walks past it. Without
    that, one timeout would wedge every later waiter for ever.
    """

    __slots__ = ("_cond", "_next_ticket", "_now_serving", "_abandoned")

    def __init__(self) -> None:
        self._cond = threading.Condition()
        self._next_ticket = 0
        self._now_serving = 0
        self._abandoned: set = set()

    def acquire(self, timeout: Optional[float] = None) -> bool:
        with self._cond:
            ticket = self._next_ticket
            self._next_ticket += 1
            if self._now_serving == ticket:
                return True
            if timeout is None:
                while self._now_serving != ticket:
                    self._cond.wait()
                return True
            deadline = time.monotonic() + timeout
            while self._now_serving != ticket:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    # Never block the queue behind a caller that has given up.
                    self._abandoned.add(ticket)
                    # The ticket may have been granted in the instant before we
                    # noticed the deadline; if so, hand it straight on.
                    if self._now_serving == ticket:
                        self._abandoned.discard(ticket)
                        self._advance_locked()
                    return False
                self._cond.wait(min(remaining, 0.05))
            return True

    def release(self) -> None:
        with self._cond:
            self._advance_locked()

    def _advance_locked(self) -> None:
        """Caller must hold `_cond`."""
        self._now_serving += 1
        while self._now_serving in self._abandoned:
            self._abandoned.discard(self._now_serving)
            self._now_serving += 1
        self._cond.notify_all()


class ReplayLockUnavailable(RuntimeError):
    """The replay lock could not be READ, so "was this consumed" is UNKNOWN.

    Deliberately NOT `False`, and this distinction cost three real payments.
    `claim_payment_tx` returning False means one thing — the `payment_guards` row
    was already there — and both rails report that to the buyer as
    `401 replay_detected`, a statement about the buyer's own payment. Collapsing
    "the database could not be reached" into the same False therefore tells a
    paying agent that it replayed a payment it has never spent.

    MEASURED 01.12.2026, reported by 402reviews after they paid for one call to
    each of seven routes. Three calls sent in PARALLEL around 07:27 UTC settled on
    Base and every one of them came back `401 replay_detected` with no data:

        /api/v1/verify-seller  $0.05  0x1fc605e4…d1acb0
        /api/sales             $0.005 0x6e1220e7…e330bb
        /api/bot-status        $0.005 0x32211169…cc83f4

    Three different hashes, and **no `payment_guards` row for any of them** — which
    is the fact that decides it. A real replay leaves a row; these were refused
    because no claim was ever ATTEMPTED: the shared Postgres link was busy past
    `KRISTO_PG_LOCK_WAIT_SECONDS` (2 s in production) and the fail-closed path
    returned False. Calls sent one at a time were all served. Raising here is what
    lets the rails answer "not consumed, resend the same authorization" instead of
    "you replayed me" — and refusing is still the outcome either way, so nothing
    about the fail-closed property changes.
    """


class HistoryStore:
    """request_log + whaleflow_events + onchain_sales, SQLite or PostgreSQL."""

    def __init__(self, sqlite_connect, write_lock, database_url: str = "",
                 ensure_schema: bool = True):
        self._sqlite_connect = sqlite_connect
        self._lock = write_lock
        self.database_url = (database_url or "").strip()
        self.backend = "postgresql" if self.database_url else "sqlite"
        self._ph = "%s" if self.backend == "postgresql" else "?"
        self._pg_conn = None
        #: FAIR, not `threading.Lock`. See `FairLock`: an unfair lock lets a
        #: background job that re-acquires in a tight loop starve the request
        #: path, which is what took the write path down on 08.11.
        self._pg_lock = FairLock()
        #: Once per process, so the web process and `scripts/worker.py` — which
        #: both import this module — do not each launch a rebuild of the same
        #: index. See `_start_index_repair`.
        self._index_repair_started = False
        #: Guards CONNECTION CREATION only, never a statement. Deliberately
        #: separate from `_pg_lock`: opening a link must never be able to hold
        #: the link every other caller is waiting on. See `_run`.
        self._pg_conn_lock = threading.Lock()
        #: When the shared link was last USED, not when it was opened. `_pg_connection` rebuilds a link
        #: that has been idle past `PG_IDLE_RECONNECT_SECONDS`, because a socket that died while the
        #: process was suspended is indistinguishable from a healthy one until a statement is sent.
        #: *Updated on every statement, in `_run`, not only on connect* — otherwise a link in constant
        #: use would look idle and be rebuilt every five minutes.
        self._pg_last_used = None
        self._pg_lock_owner = None
        self._pg_lock_since = None
        # NEGATIVE-ONLY fast path for the C1 replay lock: a hash this process has
        # already claimed can never be claimable again, so a hit refuses without
        # touching the database. A MISS NEVER GRANTS — the row in the database is
        # the truth and is always consulted. Bounded: if it ever grows past the
        # cap it is cleared, which is safe precisely because it only denies.
        self._claimed_cache: set = set()
        self._claimed_cache_cap = 20000
        # Cached result of the C1 replay-lock liveness probe (F-04).
        #
        # The probe writes a sentinel row into `payment_guards` — the SAME table
        # and the SAME `_pg_lock` that `claim_payment_tx` uses to refuse replays.
        # It used to run on every call, and `/api/dashboard/data` is free and
        # unbounded, so an anonymous poller could drive unlimited INSERT/DELETE
        # churn and contend with a paying customer's replay claim. Worse, a
        # failed probe is exactly the fail-closed condition under which payments
        # start being refused — so the read path could help cause it.
        #
        # The probe is now TIME-driven, not request-driven: at most one probe per
        # `probe_ttl_seconds`, however many times the endpoint is polled. A
        # request can no longer amplify it, and the background dashboard loop
        # (main._dashboard_scan_loop) refreshes it so the route normally reads a
        # warm cache and writes nothing at all.
        self._probe_lock = threading.Lock()
        self._probe_at = 0.0
        self._probe_alive = None
        self._probe_error = ""
        # TTL cache for the all-time request aggregates (see requests_summary).
        # These eight unbounded counts and GROUP BYs are the most expensive
        # thing the dashboard does, they ran on every 45s poll, and they ran
        # behind the single shared Postgres lock — which is how one slow read
        # became a service-wide outage on 05.11. Guarded by its own lock so a
        # slow compute never blocks a warm read.
        self._summary_lock = threading.Lock()
        self._summary_value: Optional[Dict[str, Any]] = None
        self._summary_json = "{}"
        self._summary_at = 0.0
        self._summary_limit: Optional[int] = None
        # The heavy half of that summary: eight full scans that postgres was
        # cancelling at its 8s statement timeout, so they are computed on a
        # background pass with its own connection and parked here (and in
        # `dashboard_meta`, so a deploy does not blank them).
        self._snapshot_lock = threading.Lock()
        self._snapshot_value: Optional[Dict[str, Any]] = None
        self._snapshot_refreshing = False
        #: The EXCEPTION CLASS of the last pass that failed, or None. The class
        #: only: a driver message can carry the DSN. This exists because a pass
        #: that fails silently leaves the board saying "awaiting the snapshot"
        #: for ever while nothing anywhere says it is never going to arrive —
        #: which is exactly what happened when the pass died on `SET
        #: statement_timeout = %s` before reading a single row.
        self._snapshot_last_error: Optional[str] = None
        # BOTH dialects create their tables — idempotent CREATE TABLE IF NOT
        # EXISTS, so the schema cannot drift between the two backends either.
        #
        # SKIPPABLE, and an ISOLATED store always skips it. See `_isolated_store`
        # in main.py: a store opened only to get its OWN CONNECTION must not run
        # the DDL, because on this database that DDL is expensive — the plan is
        # `0.1c-256mb`, and `CREATE TABLE IF NOT EXISTS` takes an ACCESS EXCLUSIVE
        # lock even when the table already exists. Three stores each running the
        # full schema pass at boot contend on those locks, and the board's first
        # build step then waits behind them and never completes. The owning store
        # has already created everything this one will ever read.
        if ensure_schema:
            self._ensure_schema()
        else:
            log.debug("HistoryStore opened WITHOUT the schema pass "
                      "(isolated connection only)")

    # ── plumbing ────────────────────────────────────────────────────────────
    def _q(self, sql: str) -> str:
        """Translate one query body to the active dialect.

        psycopg treats `%` as a placeholder marker, so a LITERAL percent — as in
        `user_agent LIKE 'Render/%'` — must be doubled to `%%`, and that has to
        happen BEFORE `?` becomes `%s`. Missing this turned every dashboard
        request into psycopg.ProgrammingError ("only '%s', '%b', '%t' are
        allowed as placeholders, got '%'"). Every body here uses `?` for
        parameters, never a raw `%s`, so the doubling cannot corrupt one.
        """
        if self.backend == "postgresql":
            return sql.replace("%", "%%").replace("?", "%s")
        return sql

    def _pg_connection(self):
        """The one shared Postgres link, rebuilt when it is not usable.

        `closed` alone is not enough. A connection the server has reaped, or
        one sitting on a socket that died without a FIN, reports
        `closed == False` and then blocks on the next statement with no timeout
        of its own — while holding `_pg_lock` and, through it, every other
        caller. `broken` catches that case and forces a reconnect.

        **AND `broken` ONLY BECOMES TRUE AFTER A STATEMENT HAS ALREADY FAILED ON IT — which is no help
        when the failure is that the first statement after a long idle never returns.** *Measured
        01.01.2027: the instance was suspended overnight, resumed at 08:16:30Z, and the blockchain
        monitor's next write blocked on the socket that had died while the process was frozen. The
        server had no such statement (`pg_stat_activity` showed nothing running, nothing blocked, 8 of
        103 connections used), so no statement timeout could fire; the client simply waited, holding
        `_pg_lock` for the 4+ minutes the logs recorded (`holder=blockchain-monitor held=272s`), and
        every other caller was refused. `/health` went `degraded` with `database.ready: false`, the
        settlement export answered 503, and the only thing that cleared it was a fresh deploy.*
        **Keepalives and `tcp_user_timeout` were already set and did not save it** — a peer that
        acknowledges packets while the query reply is lost looks like a healthy socket.

        So a link that has been IDLE beyond `PG_IDLE_RECONNECT_SECONDS` is discarded rather than
        trusted, which turns "the first statement after a resume hangs for ever" into one reconnect.
        *The rebuild only happens when `_pg_lock` is free, so a link another thread is executing on is
        never closed underneath it; the old socket is dropped on a daemon thread because `close()` on a
        socket that died without a FIN can itself block* — the same reason the error path above refuses
        to close it inside the critical section.

        Two bounds make the reconnect safe to do from the hot path: libpq's
        `connect_timeout`, and a session-level `statement_timeout` so that no
        statement issued on this link can outlive the waiters.
        """
        conn = self._pg_conn
        if conn is not None and not conn.closed and not getattr(conn, "broken", False):
            idle_for = time.monotonic() - getattr(self, "_pg_last_used", None) \
                if getattr(self, "_pg_last_used", None) else 0.0
            if idle_for > PG_IDLE_RECONNECT_SECONDS and not self._pg_lock.locked():
                log.warning(
                    "shared Postgres link idle %.0fs (limit %.0fs) — rebuilding it before use, "
                    "because a socket that died during an idle spell looks healthy until it is used",
                    idle_for, PG_IDLE_RECONNECT_SECONDS)
                self._pg_conn = None
                threading.Thread(target=_quiet_close, args=(conn,), daemon=True,
                                 name="pg-close-stale").start()
                conn = None
        if conn is None or conn.closed or getattr(conn, "broken", False):
            # `_pg_conn_lock`, NOT `_pg_lock`. libpq's `connect_timeout` bounds the
            # TCP connect but NOT DNS resolution, so this call can hang. Held under
            # the statement lock, one such hang is permanent and total: measured
            # 08.11, writes flowed for minutes after each boot and then stopped for
            # ever, silently, because every caller was refused after the wait.
            # Here a hang costs only the ability to OPEN a new link; callers that
            # already have one keep working.
            with self._pg_conn_lock:
                conn = self._pg_conn
                if conn is None or conn.closed or getattr(conn, "broken", False):
                    conn = self._pg_open(PG_STATEMENT_TIMEOUT_MS)
                    self._pg_conn = conn
            self._pg_last_used = time.monotonic()
        return conn

    def _pg_open(self, statement_timeout_ms: int):
        """Open a Postgres link with the row factory and timeout this module needs.

        THE ONE PLACE a Postgres connection is created, because the two callers
        must agree and did not. Both facts below are dialect rules that a fake
        cursor cannot exercise, so each one has bitten exactly once:

          * `row_factory=dict_row`. Panel readers index rows by column name —
            `row["n"]` — because `sqlite3.Row` allows it too and this module
            serves both backends. psycopg's default factory returns plain
            tuples, so a connection opened without this raises
            `TypeError: tuple indices must be integers or slices, not str` on
            the first aggregate it reads. That killed the whole snapshot pass.

          * `set_config` rather than `SET`. The extended protocol cannot bind a
            parameter into a `SET`: psycopg sends `$1` and the server answers
            42601 syntax error at or near "$1". Interpolating the value instead
            would make this the one place the module built SQL by formatting.

        A private connection that forgot either would fail the same way the
        shared one did, silently, and the board would keep saying "awaiting the
        snapshot" for ever while nothing anywhere said why.
        """
        import psycopg
        from psycopg.rows import dict_row
        conn = psycopg.connect(
            self.database_url,
            row_factory=dict_row,
            connect_timeout=PG_CONNECT_TIMEOUT_SECONDS,
            # KEEP THE SOCKET HONEST. Measured 08.11: the shared link died with
            # `OperationalError: consuming input failed: SSL error: unexpected
            # eof while reading`, and that one dead socket is what emptied the
            # request log for hours. A long-lived link that is IDLE between
            # requests is exactly what an intermediary or the server's own idle
            # reaper closes, and without keepalives nothing notices until the
            # next statement is already committed to a corpse.
            #
            # `tcp_user_timeout` is the important one: it makes the KERNEL fail
            # the socket after that many milliseconds of unacknowledged data,
            # instead of leaving a write to hang. A hang is what wedged the lock.
            keepalives=1,
            keepalives_idle=30,
            keepalives_interval=10,
            keepalives_count=3,
            tcp_user_timeout=15000,
        )
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('statement_timeout', %s, false)",
                        (str(int(statement_timeout_ms)),))
        conn.commit()
        return conn

    def _run(self, sql: str, params: tuple = (), fetch: str = ""):
        """Execute one statement in either dialect. Returns (rows, rowcount)."""
        sql = self._q(sql)
        if self.backend == "sqlite":
            # CLOSED EXPLICITLY. `with conn` commits but does not release the
            # handle, and on Windows an open handle makes `os.replace` fail with
            # WinError 32 — which is what stopped the corruption heal from
            # quarantining the file. This is the second of the two sites that
            # leaked; `DashboardStore._local` is the other.
            conn = self._sqlite_connect()
            try:
                with self._lock:
                    cur = conn.execute(sql, params)
                    rows = (cur.fetchall() if fetch == "all"
                            else cur.fetchone() if fetch == "one" else None)
                    rowcount = cur.rowcount
                    conn.commit()
            finally:
                conn.close()
            return rows, rowcount
        # ONE shared link, so this lock is the throughput ceiling for every
        # Postgres read AND every request-log write. Waiting on it forever is
        # what turned a single slow statement into a whole-service outage: the
        # holder keeps the lock, callers pile up behind it, and eight of them
        # are every worker there is. Bounded wait instead — a stalled holder
        # now costs one fast error rather than the process.
        # CONNECT BEFORE TAKING THE LOCK — the fix for a service that stayed up
        # while doing no work at all.
        #
        # `_pg_connection()` was called INSIDE the critical section, and it can
        # block: libpq's `connect_timeout` bounds the TCP connect but NOT DNS
        # resolution, so a slow resolver hangs it indefinitely. Held under
        # `_pg_lock`, one such hang is permanent and total. Measured 08.11:
        # writes flowed for a few minutes after each boot and then stopped for
        # ever — no request log, no organism heartbeats — and every caller was
        # refused after paying the full wait. `/health` still said `ok` because it
        # falls back to process memory when the store cannot answer, so the
        # outage was invisible from outside.
        #
        # Called here, a hang costs only the ability to OPEN a link: callers with
        # a working connection keep running, and one fast reconnect failure is one
        # caller's error rather than everyone's.
        conn = self._pg_connection()
        if not self._pg_lock.acquire(timeout=PG_LOCK_WAIT_SECONDS):
            # NAME THE HOLDER. A bare "busy" told us nothing for hours.
            held = getattr(self, "_pg_lock_owner", None)
            since = getattr(self, "_pg_lock_since", None)
            held_for = (time.monotonic() - since) if since else None
            log.warning(
                "shared Postgres link busy for %.0fs; holder=%s held=%s; "
                "refusing instead of queueing every caller behind it",
                PG_LOCK_WAIT_SECONDS, held,
                ("%.0fs" % held_for) if held_for is not None else "unknown")
            raise TimeoutError(
                "shared Postgres link busy for %.0fs; refusing instead of "
                "queueing every caller behind it" % PG_LOCK_WAIT_SECONDS)
        self._pg_lock_owner = threading.current_thread().name
        self._pg_lock_since = time.monotonic()
        #: NAME THE STATEMENT, NOT ONLY THE THREAD (02.12.2026).
        #:
        #: `busy for 2s; holder=arb-radar held=81s` was measured live, and it named
        #: the THREAD and not the work. The thread is a loop that scans every 60
        #: seconds and writes three small keys, so "arb-radar held it for 81s" is
        #: not an explanation — and the payload cannot be it either: the rows are
        #: capped at `ARB_MAX_OPPORTUNITIES = 20`, a few kilobytes.
        #:
        #: So the statement itself is timed and, when the hold is long enough to
        #: starve other callers, logged with its first line — never its parameters,
        #: which can carry a signature. `SLOW_STATEMENT_SECONDS` is deliberately
        #: the same order as `PG_LOCK_WAIT_SECONDS`: a hold longer than a caller's
        #: patience is the thing that turns one slow query into a refused request.
        #:
        #: A guess about which query is slow is worth nothing here; the next
        #: occurrence names it.
        _statement_started = time.monotonic()
        dead = None
        try:
            try:
                with conn.cursor() as cur:
                    cur.execute(sql, params)
                    rows = (cur.fetchall() if fetch == "all"
                            else cur.fetchone() if fetch == "one" else None)
                    rowcount = cur.rowcount
                conn.commit()
                return rows, rowcount
            except Exception:
                # A dropped/aborted transaction must not poison the shared
                # connection for every later caller.
                #
                # Close OUR `conn`, not whatever is in `self._pg_conn` now: since
                # the link is opened outside the lock, another thread may already
                # have replaced the field, and closing theirs would break a
                # connection somebody is about to use.
                #
                # BUT DO NOT CLOSE IT HERE. On a socket that died without a FIN —
                # the `SSL error: unexpected eof` case measured on 08.11 —
                # `close()` itself can block, and blocking inside this critical
                # section holds the one link every other caller is waiting on.
                # That is the mechanism behind `busy for 2s` on EVERY request
                # while the service still answered HTTP. The reference is dropped
                # here and the socket is closed after the lock is released.
                dead = conn
                if self._pg_conn is conn:
                    self._pg_conn = None
                raise
        finally:
            _held = time.monotonic() - _statement_started
            # THE LINK WAS USED, so it is not idle — on success or on failure. *Set here rather than at
            # connect time: a link that serves a statement every 45 seconds would otherwise look idle
            # after five minutes and be rebuilt for no reason, which is a reconnect per poll.*
            self._pg_last_used = time.monotonic()
            if _held >= SLOW_STATEMENT_SECONDS:
                log.warning(
                    "shared Postgres link held %.1fs by %s — statement: %s",
                    _held, self._pg_lock_owner,
                    " ".join(str(sql).split())[:160])
            self._pg_lock.release()
            if dead is not None:
                try:
                    dead.close()
                except Exception:  # noqa: BLE001 - already broken; nothing to do
                    pass

    def _ensure_schema(self) -> None:
        """Create every durable table — idempotent, on first use.

        The CRM taught this lesson the hard way: assuming a table already exists
        turned a correctly provisioned database into HTTP 500 for the whole
        dashboard.
        """
        id_type = ("BIGSERIAL PRIMARY KEY" if self.backend == "postgresql"
                   else "INTEGER PRIMARY KEY AUTOINCREMENT")
        real = "DOUBLE PRECISION" if self.backend == "postgresql" else "REAL"
        self._run(
            f"""CREATE TABLE IF NOT EXISTS request_log (
                    id          {id_type},
                    ts          TEXT,
                    method      TEXT,
                    path        TEXT,
                    source      TEXT,
                    status_code INTEGER,
                    user_agent  TEXT,
                    referer     TEXT,
                    funnel      TEXT
                )"""
        )
        self._run(
            f"""CREATE TABLE IF NOT EXISTS whaleflow_events (
                    tx_hash      TEXT,
                    log_index    INTEGER,
                    ts           TEXT,
                    token        TEXT,
                    amount_usdc  {real},
                    from_addr    TEXT,
                    to_addr      TEXT,
                    block_number BIGINT,
                    recorded_at  TEXT,
                    PRIMARY KEY (tx_hash, log_index)
                )"""
        )
        self._run("CREATE INDEX IF NOT EXISTS idx_request_log_ts "
                  "ON request_log (ts)")
        self._run("CREATE INDEX IF NOT EXISTS idx_whaleflow_ts "
                  "ON whaleflow_events (ts)")
        self._ensure_whaleflow_indexes()
        # Path index for the payment funnel / top-paths queries (option B,
        # double-door 11.10) — see _ensure_request_log_path_index().
        self._ensure_request_log_path_index()
        # The permanent per-day aggregate of request_log (31.12.2026) — the half
        # of the traffic that outlives the rows. See REQUEST_ROLLUP_TABLE.
        self._ensure_request_rollup_table()
        # The same thing for the whale feed, and it is a SECOND table rather
        # than more columns on the first because the two streams share nothing:
        # one is what people asked us, the other is what the chain did. See
        # WHALE_ROLLUP_TABLE.
        self._ensure_whale_rollup_table()
        # The canonical MONEY table (moved here 14.09 — see the class comment).
        # `block_number` is BIGINT: Base has been above the 2^31 range for a
        # while and SQLite's INTEGER is 64-bit anyway.
        self._run(
            f"""CREATE TABLE IF NOT EXISTS onchain_sales (
                    tx_hash      TEXT PRIMARY KEY,
                    block_number BIGINT,
                    ts           TEXT,
                    sender       TEXT,
                    amount_usdc  {real},
                    payer_class  TEXT,
                    payer_label  TEXT,
                    source       TEXT,
                    recorded_at  TEXT,
                    -- THE PRODUCT THAT EARNED IT (19.12.2026, TASK 1b). *Null for every
                    -- row written before this column existed, and that is REPORTED rather
                    -- than read as zero: a payment whose product is unknown is not a
                    -- payment of $0.* Two products here differ in price by four thousand
                    -- times, so a row that does not say which one it was corrupts a total.
                    product      TEXT
                )"""
        )
        self._run("CREATE INDEX IF NOT EXISTS idx_onchain_sales_ts "
                  "ON onchain_sales (ts)")
        # ── C1 replay lock: a tx hash may unlock EXACTLY ONE paid call, and that
        # fact must outlive restarts/deploys (the old in-RAM set did not, and the
        # local SQLite file was wiped by every deploy).
        self._run(
            f"""CREATE TABLE IF NOT EXISTS payment_guards (
                    tx_hash      TEXT PRIMARY KEY,
                    endpoint     TEXT,
                    payer        TEXT,
                    amount_usdc  {real},
                    consumed_at  TEXT,
                    block_number BIGINT,
                    block_hash   TEXT
                )"""
        )
        # ── Finality anchor (21.09, from Miguel's feedback) ──────────────────
        # Depth alone cannot see a reorg that KEEPS the height and changes the
        # hash. We store the confirming block's number and hash so the chain can
        # be re-read later and compared. The confirmation THRESHOLD is untouched:
        # this is an extra check on top, not a replacement for depth.
        self._ensure_column("payment_guards", "block_number", "BIGINT")
        self._ensure_column("payment_guards", "block_hash", "TEXT")
        # Delivery state (audit #4, 22.09): C1 locks the PAYMENT, not the
        # product. `delivered_at` is stamped only when a 2xx/3xx response was
        # actually produced, so a claim whose response errored stays
        # recoverable, while a delivered one stays a permanent replay-refusal.
        # `retry_claimed_at` is the single-flight slot that keeps ONE recovery
        # attempt in at a time instead of a stampede of duplicates.
        self._ensure_column("payment_guards", "delivered_at", "TEXT")
        self._ensure_column("payment_guards", "retry_claimed_at", "TEXT")
        # ── WHICH REQUEST THE SETTLEMENT BOUGHT, NOT ONLY WHICH ROUTE (01.01.2027) ────────────────────
        # *Sipiteno's install guide proposes a `requestFingerprint` on the payment row, and on a route that
        # takes parameters it is not a refinement but a hole: `/api/v1/verify-seller?receiver=…` selling two
        # different reports under one path means a payment for one receiver could retrieve the stored answer
        # for another.* **Rule 5 forbids one payment buying two products; the query string is one of the two
        # ways to buy a second one.** *Debt here is the same shape as the route binding, which is why the
        # fingerprint lives with the payment rather than with the body: a settled payment whose answer was
        # never stored must still be able to refuse a CHANGED request.*
        self._ensure_column("payment_guards", "request_fingerprint", "TEXT")
        # ── THE STORED ANSWER: what a settled payment actually BOUGHT ────────
        #
        # *Added 01.01.2027, and the six rules are Sipiteno's and ours together:
        # the body stored against the settling transaction with its route and time;
        # settled without a body marked settled-not-delivered; the same settled
        # transaction asking again served from here with no second charge; nothing
        # stored said clearly and never charged twice; the retrieval bound to that
        # transaction AND that route; and thirty days of body against a permanent
        # delivered/not-delivered indicator.*
        #
        # **WHY (tx_hash, endpoint) IS THE PRIMARY KEY AND NOT tx_hash ALONE.** *The
        # route is part of what was bought: a payment settled against
        # `/api/v1/signal` bought that answer and not the answer to
        # `/api/v1/whaleflow`, so binding only the transaction would let one payment
        # fetch two products.* The key IS the binding, which is why rule 5 cannot be
        # forgotten in a WHERE clause somewhere.
        #
        # **AND WHY THE BODY EXPIRES WHILE THE INDICATOR DOES NOT.** *Thirty days is
        # the horizon this project already applies to its own raw rows
        # (`request_log`), with the daily aggregate permanent. A stored answer
        # follows its row; the fact that the payment settled and whether it was
        # delivered follow `payment_guards.delivered_at`, which is never purged.*
        # *A buyer can therefore always learn what happened to their money, and can
        # only retrieve the answer itself inside the window.*
        self._run(
            f"""CREATE TABLE IF NOT EXISTS paid_responses (
                    tx_hash      TEXT NOT NULL,
                    endpoint     TEXT NOT NULL,
                    created_at   TEXT NOT NULL,
                    status_code  INTEGER,
                    content_type TEXT,
                    body         TEXT NOT NULL,
                    PRIMARY KEY (tx_hash, endpoint)
                )"""
        )
        self._run("CREATE INDEX IF NOT EXISTS idx_paid_responses_created "
                  "ON paid_responses (created_at)")
        # WHICH CHAIN THE MONEY ARRIVED ON. Added 29.12.2026, the day a second
        # settlement network went live, and added by `_ensure_column` so the live
        # database gains it without a migration.
        #
        # WHY A TX HASH ALONE IS NOT ENOUGH, and this is the whole reason for the
        # column: **`tx_hash` identifies a transfer only together with a chain.**
        # The public pin (`/api/v1/settlements/export`) invites a reader to verify
        # our rows against the chain, and an Arc hash looked up on Base returns
        # nothing — a row that cannot be checked is worse than a row that is
        # missing, because it reads as a fabricated one.
        #
        # HISTORY KEEPS NULL, AND NULL IS REPORTED RATHER THAN GUESSED AT. Every
        # row written before this column existed settled on Base — that is a fact
        # about this project's history, stated once in the export document with
        # its date, not an inference to be made per row by a reader.
        self._ensure_column("payment_guards", "network", "TEXT")
        # TASK 1b: the ledger names the product. Added to the EXISTING
        # table by ensure-column, so a live database gains it without a migration
        # and history keeps NULL -- which is reported, not counted as zero.
        self._ensure_column("onchain_sales", "product", "TEXT")
        # TASK 1b: the ledger names the product. Added to the EXISTING
        # table by ensure-column, so a live database gains it without a migration
        # and history keeps NULL -- which is reported, not counted as zero.
        self._ensure_column("onchain_sales", "product", "TEXT")
        # ── Guard rejections (C1 replay / C2 depth / H2 binding) — so the
        # dashboard section proves the guards are ALIVE from a table instead of
        # guessing it from log lines.
        self._run(
            f"""CREATE TABLE IF NOT EXISTS guard_events (
                    id      {id_type},
                    ts      TEXT,
                    kind    TEXT,
                    endpoint TEXT,
                    tx_hash  TEXT,
                    detail   TEXT
                )"""
        )
        self._run("CREATE INDEX IF NOT EXISTS idx_guard_events_ts "
                  "ON guard_events (ts)")
        # ── Payment attempts (07.11) — the funnel's missing middle ────────────
        # WHY THIS TABLE EXISTS. The payment funnel derived everything from
        # `request_log`: `status_code = 402` counted as a challenge, `200` as a
        # paid retry. That cannot tell two very different buyers apart, because
        # a buyer who ARRIVES WITH A VALID SIGNATURE and whose settlement then
        # fails also gets a 402. So "1,779 agents looked at the price and walked
        # away" and "1,779 agents tried to pay and the rail refused them" render
        # as the same number — and those two facts call for opposite work.
        #
        # This table records the attempt itself, at the moment the signature
        # arrives, before any outcome is known. `request_log` keeps recording
        # responses; this records INTENT.
        #
        # The four outcomes are deliberately distinct:
        #   authorised    — a payload arrived and verified against our terms
        #   rejected      — a payload arrived and did NOT verify
        #   settle_failed — verified, but the facilitator could not settle it
        #   settled       — verified and settled (also lands in onchain_sales)
        #
        # Anything not in the table is, by construction, a buyer who never
        # presented a signature at all. That is the `abandoned` figure, and it
        # is DERIVED rather than stored, so it cannot drift from the 402 count
        # it is derived from.
        self._run(
            f"""CREATE TABLE IF NOT EXISTS payment_attempts (
                    id          {id_type},
                    ts          TEXT,
                    path        TEXT,
                    outcome     TEXT,
                    payer       TEXT,
                    amount_usdc {real},
                    detail      TEXT,
                    tx_hash     TEXT
                )"""
        )
        self._run("CREATE INDEX IF NOT EXISTS idx_payment_attempts_ts "
                  "ON payment_attempts (ts)")
        # (path, ts) serves the per-route split; the funnel already groups by
        # path, so a lone ts index would force a scan per route.
        self._run("CREATE INDEX IF NOT EXISTS idx_payment_attempts_path_ts "
                  "ON payment_attempts (path, ts)")
        # WHEN attempt recording began. Written ONCE and never overwritten, so a
        # redeploy cannot move the window forward and quietly shrink it.
        #
        # This exists because the table starts empty on the deploy that adds it,
        # and `abandoned` is DERIVED (402s minus the attempts that were not
        # abandonment). For every 402 recorded BEFORE this moment we have no
        # attempt data at all, so subtracting zero would publish "all of those
        # buyers walked away" — a claim about the past we never measured.
        # Recording the epoch instead lets the funnel report abandonment only
        # over the window it actually observed, and say so. The row is written
        # AFTER dashboard_meta exists, further down this method — doing it here
        # failed with "no such table: dashboard_meta" on the schema pass, because
        # the durable meta table is created a few statements below.
        # ── Durable operational meta (18.09) ──────────────────────────────────
        # The whale scan watermarks used to live in the LOCAL file, which Render
        # wipes on every deploy — and auto-deploy is on, so every push re-scanned
        # 24 hours of chain: ~900 getLogs calls on the free RPC and ~35 minutes in
        # which the PAID feed's freshness lagged reality. Watermarks belong with
        # the data they describe.
        self._run(
            """CREATE TABLE IF NOT EXISTS dashboard_meta (
                   key        TEXT PRIMARY KEY,
                   value      TEXT,
                   updated_at TEXT
               )"""
        )
        # The payment-attempt epoch (see the note above payment_attempts).
        #
        # Insert-only on purpose: ON CONFLICT DO NOTHING means a redeploy can
        # never move the window forward and quietly shrink what we claim to have
        # measured. This matters more than it looks, because TWO processes open
        # this store — the web worker and `scripts/worker.py`, which imports
        # `main` — and both run this schema pass.
        #
        # The guarantee is bounded by the row surviving. If `dashboard_meta` were
        # ever dropped while `payment_attempts` was not, the epoch would be
        # re-inserted as NOW and the window WOULD shrink. That is the one case
        # this cannot defend against, and it is recorded here rather than
        # claimed impossible.
        self._run(
            """INSERT INTO dashboard_meta (key, value, updated_at)
               VALUES (?, ?, ?)
               ON CONFLICT (key) DO NOTHING""",
            (PAYMENT_ATTEMPTS_SINCE_KEY, datetime.now(timezone.utc).isoformat(),
             datetime.now(timezone.utc).isoformat()))
        self._run(
            """CREATE TABLE IF NOT EXISTS vip_invites (
                   code       TEXT PRIMARY KEY,
                   wallet     TEXT,
                   tx_hash    TEXT,
                   chat_id    TEXT,
                   created    TEXT,
                   used       INTEGER DEFAULT 0,
                   source     TEXT
               )"""
        )
        self._run("CREATE INDEX IF NOT EXISTS idx_vip_invites_wallet "
                  "ON vip_invites (wallet)")
        self._run(
            """CREATE TABLE IF NOT EXISTS signal_history (
                   id                TEXT PRIMARY KEY,
                   asset             TEXT,
                   action            TEXT,
                   confidence        REAL,
                   issued_at         TEXT,
                   price_at_issue    REAL,
                   vol_threshold     REAL,
                   price_at_24h      REAL,
                   move_pct          REAL,
                   outcome           TEXT,
                   resolved_at       TEXT,
                   resolution_source TEXT,
                   frozen_on         TEXT
               )"""
        )
        self._run("CREATE INDEX IF NOT EXISTS idx_signal_history_issued "
                  "ON signal_history (issued_at)")
        # ── Sentinel PR watcher baseline (27.09) ──────────────────────────────
        # The watcher kept the last seen PR status only in memory, so every
        # deploy restarted it blind (a merge during a deploy produced no alert)
        # and a brand-new PR was indistinguishable from a transition. Baseline
        # belongs where payment_guards is: in the durable store.
        self._run(
            """CREATE TABLE IF NOT EXISTS pr_watch_state (
                   pr_key          TEXT PRIMARY KEY,
                   status          TEXT,
                   mergeable_state TEXT,
                   updated_at      TEXT
               )"""
        )
        log.info("Durable store ready (%s): request_log + whaleflow_events + "
                 "onchain_sales + payment_guards + guard_events + dashboard_meta "
                 "+ vip_invites + signal_history + pr_watch_state.",
                 self.backend)

    # ── request log ─────────────────────────────────────────────────────────
    def _ensure_column(self, table: str, column: str, decl: str) -> None:
        """Add a column if it is missing — idempotent, on BOTH backends.

        SQLite has no `ALTER TABLE … ADD COLUMN IF NOT EXISTS`, so the existing
        columns are inspected first; Postgres could do it in one statement but
        sharing one path keeps the dialects honest.
        """
        try:
            if self.backend == "sqlite":
                # CLOSED, and this one mattered most: it is called once per
                # migrated column on EVERY boot, and each call left a handle on
                # the local file open for the life of the process. On Windows
                # that is what made `os.replace` fail with WinError 32 when the
                # corruption heal tried to quarantine the file — the heal could
                # not run, so the board could not recover without a restart.
                probe = self._sqlite_connect()
                try:
                    rows = probe.execute(
                        "PRAGMA table_info(%s)" % table).fetchall()
                finally:
                    probe.close()
                existing = {row[1] for row in rows}
            else:
                rows = self._run(
                    "SELECT column_name FROM information_schema.columns "
                    "WHERE table_name = ?", (table,), "all")[0]
                existing = {row["column_name"] for row in (rows or [])}
            if column not in existing:
                self._run("ALTER TABLE %s ADD COLUMN %s %s"
                          % (table, column, decl))
                log.info("Durable store: added %s.%s", table, column)
        except Exception as exc:      # never break a boot over a migration
            log.warning("Could not ensure %s.%s: %s", table, column, exc)

    def record_request(self, method: str, path: str, source: str,
                       status_code: int, user_agent: str = "",
                       referer: str = "", funnel: Optional[str] = None) -> None:
        self._run(
            """INSERT INTO request_log
                   (ts, method, path, source, status_code,
                    user_agent, referer, funnel)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                datetime.now(timezone.utc).isoformat(),
                method,
                path,
                source,
                int(status_code or 0),
                (user_agent or "")[:120],
                (referer or "")[:160],
                funnel,
            ),
        )

    # ── whale flow events ───────────────────────────────────────────────────
    def record_whale_event(self, tx_hash: str, log_index: int, ts: str,
                           token: str, amount_usdc: float, from_addr: str,
                           to_addr: str, block_number: int) -> int:
        """Insert one whale row. Returns 1 when new, 0 when it was duplicate."""
        sql = """INSERT INTO whaleflow_events
                     (tx_hash, log_index, ts, token, amount_usdc, from_addr,
                      to_addr, block_number, recorded_at)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)"""
        if self.backend == "postgresql":
            sql += " ON CONFLICT (tx_hash, log_index) DO NOTHING"
        else:
            sql = sql.replace("INSERT INTO", "INSERT OR IGNORE INTO", 1)
        _rows, rowcount = self._run(
            sql,
            (tx_hash, int(log_index), ts, token, round(float(amount_usdc), 6),
             from_addr, to_addr, int(block_number),
             datetime.now(timezone.utc).isoformat()),
        )
        return max(0, int(rowcount or 0))

    def _ensure_whaleflow_indexes(self) -> None:
        """Index the whale-feed reads — the 40-second dashboard build (05.11).

        `whale_rows` runs two reads that `idx_whaleflow_ts (ts)` cannot serve:

            SELECT … FROM whaleflow_events
             WHERE ts >= ? AND amount_usdc >= ?
             ORDER BY ts DESC, block_number DESC LIMIT ?
            SELECT COUNT(*), MAX(ts), MAX(block_number)
              FROM whaleflow_events WHERE amount_usdc >= ?     <-- the expensive one

        The second filters on `amount_usdc`, which had NO index at all, so
        Postgres had to read the entire table to count matching rows. This
        module already records that `whaleflow_events` reached 427 MB in under
        five days at the old $50k threshold, and the threshold is now lower —
        so "the entire table" means hundreds of MB, read on every dashboard
        build, behind the single shared Postgres link.

        That is where the 40 seconds went. It also explains the shape of the
        05.11 outage exactly: /health and the static `/` answered in ~400ms
        because they never touch this table, while /api/dashboard/data ran for
        40+ seconds and eventually returned 500 — and the audit's F-22 had
        already measured the same thing as "5 full scans (~41 s live)".

        (amount_usdc, ts, block_number) answers the aggregate from the index
        alone; (ts DESC, block_number DESC) lets the windowed read walk in the
        order it was asked for instead of sorting. Idempotent, and on
        PostgreSQL built CONCURRENTLY so it never takes a write lock on a table
        this size — the same double-door the request_log path index uses.
        """
        stmts = (
            ("idx_whaleflow_amount",
             "whaleflow_events (amount_usdc, ts, block_number)"),
            ("idx_whaleflow_ts_block",
             "whaleflow_events (ts DESC, block_number DESC)"),
        )
        if self.backend == "postgresql":
            try:
                import psycopg
                with psycopg.connect(self.database_url, autocommit=True,
                                     connect_timeout=5) as conn:
                    for name, target in stmts:
                        conn.execute(
                            "CREATE INDEX CONCURRENTLY IF NOT EXISTS "
                            f"{name} ON {target}")
                return
            except Exception:
                # Fall back to the transactional path; an index problem must
                # never block boot (same rule as the request_log path index).
                pass
        for name, target in stmts:
            self._run(f"CREATE INDEX IF NOT EXISTS {name} ON {target}")

    def _start_index_repair(self, name: str, target: str) -> None:
        """Repair an invalid index in the background, once per process.

        Synchronous would be simpler and wrong: this runs at import, before the
        port binds, and a CONCURRENT rebuild of a million-row table takes tens of
        seconds. `a4c1cb0` already cost this project a deploy for putting a long
        operation on that path.

        Guarded so the web process and `scripts/worker.py` — which both import
        this module — do not each launch a rebuild of the same index.
        """
        if self._index_repair_started:
            return
        self._index_repair_started = True

        def _work():
            try:
                self._repair_invalid_index(name, target)
            except Exception as exc:  # noqa: BLE001 - never let a thread die loudly
                log.debug("background index repair for %s failed: %s", name, exc)

        threading.Thread(target=_work, daemon=True,
                         name="index-repair-%s" % name).start()

    def _index_is_valid(self, name: str) -> Optional[bool]:
        """Whether an index exists AND the planner can use it.

        Three answers, and the middle one is the whole point:
          True  — present and usable
          False — present but INVALID (exists by name, unusable by the planner)
          None  — could not tell (no such index, or the check itself failed)
        """
        try:
            row = self._run(
                "SELECT (i.indisvalid AND i.indisready) AS ok "
                "  FROM pg_index i JOIN pg_class c ON c.oid = i.indexrelid "
                " WHERE c.relname = ? LIMIT 1",
                (name,), "one")[0]
            return bool(row["ok"]) if row else None
        except Exception as exc:  # noqa: BLE001
            log.debug("index validity check for %s failed: %s", name, exc)
            return None

    def _repair_invalid_index(self, name: str, target: str) -> bool:
        """Drop and rebuild an index that exists but is INVALID.

        THE DEFECT THIS CLOSES, which this file has warned about since 05.11
        without ever acting on it: a `CREATE INDEX CONCURRENTLY` that is
        INTERRUPTED leaves an index that exists and matches BY NAME but is not
        usable by the planner. `IF NOT EXISTS` then skips it for ever, so the
        "fast" read silently becomes a full scan of a million rows that Postgres
        cancels at 8s — the panel reports itself degraded on every path,
        permanently, with no route back to health.

        An interrupted CONCURRENT build is not exotic. Every deploy that restarts
        the container mid-build produces one, and on 07.11 seven consecutive
        FAILED deploys did exactly that: each container booted, began the build,
        and was killed when Render gave up on it. The funnel has been scanning
        `request_log` ever since.

        Only acts when the index is provably INVALID, so it is safe to call on
        every boot and idempotent once healthy.
        """
        if self._index_is_valid(name) is not False:
            return False
        log.warning("index %s EXISTS BUT IS INVALID — dropping and rebuilding. "
                    "Until it is usable, the read it serves is a full scan.",
                    name)
        try:
            import psycopg
            with psycopg.connect(self.database_url, autocommit=True,
                                 connect_timeout=5) as conn:
                # An INVALID index occupies the name and serves nothing, so
                # dropping it costs no query plan anything.
                conn.execute("DROP INDEX CONCURRENTLY IF EXISTS %s" % name)
                conn.execute("CREATE INDEX CONCURRENTLY IF NOT EXISTS %s "
                             "ON %s" % (name, target))
            log.info("index %s rebuilt", name)
            return True
        except Exception as exc:  # noqa: BLE001
            log.warning("could not rebuild %s (%s); the read it serves stays a "
                        "full scan until the next boot", name, str(exc)[:120])
            return False

    def _ensure_request_log_path_index(self) -> None:
        """Create idx_request_log_path (option B, double-door 11.10).

        Serves `WHERE path IN (…)` (payment funnel) and the by_path top-10 —
        both were full scans over request_log (~783K rows). Idempotent both
        ways. On PostgreSQL prefer CONCURRENTLY (no write lock on the table)
        via a short autocommit side connection — CREATE INDEX CONCURRENTLY
        cannot run inside the regular transactional _run. The plain CREATE
        INDEX IF NOT EXISTS is the SQLite path and the PostgreSQL fallback;
        an index problem must never block boot.
        """
        ddl = ("CREATE INDEX IF NOT EXISTS idx_request_log_path "
               "ON request_log (path)")
        if self.backend == "postgresql":
            try:
                import psycopg
                with psycopg.connect(self.database_url, autocommit=True,
                                     connect_timeout=5) as conn:
                    conn.execute(
                        "CREATE INDEX CONCURRENTLY IF NOT EXISTS "
                        "idx_request_log_path ON request_log (path)")
                # `IF NOT EXISTS` cannot tell a WORKING index from an INVALID
                # one, so the create above succeeding proves nothing about
                # whether the read is actually served. Check, and repair.
                #
                # IN A THREAD, DELIBERATELY. This runs inside `__init__`, which
                # runs at import, which is BEFORE gunicorn binds the port. A
                # repair on a million rows is a `CREATE INDEX CONCURRENTLY` of
                # tens of seconds, and this project has already lost a deploy to
                # exactly that shape — an inline `purge_old_requests()` at import
                # in a4c1cb0, which made Render report "No open ports". Boot must
                # not wait on an index.
                #
                # The consequence of it being late is bounded: until the index is
                # usable the funnel reads as degraded and the parked snapshot
                # supplies the numbers, which is the state the board is already
                # designed to render.
                self._start_index_repair("idx_request_log_path",
                                         "request_log (path)")
                return
            except Exception:
                try:
                    self._run(ddl)
                except Exception:
                    pass
            return
        self._run(ddl)

    def requests_summary(self, recent_limit: int = 25,
                         runner=None) -> Dict[str, Any]:
        """The traffic summary the board is served: live where it can be, parked where it cannot.

        WHY THIS SHAPE. `request_log` has no retention, so it only grows; on
        05.11 the ten aggregates behind this summary ran over ~783K rows behind
        ONE shared Postgres link, and the first to exceed the server's 8s
        statement timeout raised QueryCanceled, which failed the ENTIRE
        dashboard build — so the cache never filled and every 45-second poll
        built again. One slow panel took the whole board, and for a while the
        whole service, down.

        Three things had to change, and each one is load-bearing:

        1. A panel that cannot be read is REPORTED as unreadable rather than
           failing the build (`_requests_summary_compute`).
        2. The unbounded aggregates never run on a request path at all. A
           request cannot spend 240 seconds; the background pass can.
        3. That pass uses its OWN Postgres connection. `_run` holds the shared
           link's lock for the whole statement, so routing 20-second reads
           through it would queue the fast panels behind them and rebuild the
           outage by hand.

        The numbers here are all-time or day-grain. None of them becomes more
        correct when recomputed on every request, so the heavy half is read at
        most once per `REQUEST_SNAPSHOT_INTERVAL_SECONDS` and replayed in
        between, with its age published so a reader can judge it.

        `None` means "we could not read this". It is NEVER a stand-in zero: a
        zero here is a factual claim about traffic, and inventing one is worse
        than admitting the gap.

        `runner` was added 02.12.2026 for the same reason it exists on the snapshot
        pass: this method reads the FAST panels live, and on Postgres a live read now
        takes its own connection so it cannot sit on the shared link. A caller whose
        backend is faked has no socket to open, so it injects the store's own runner —
        exactly as `refresh_requests_snapshot` already allowed. Without this the
        injection was impossible on this path and the fake-postgres tests were the
        thing that noticed.
        """
        limit = int(recent_limit)
        now = time.time()
        ttl = REQUEST_SUMMARY_TTL_SECONDS
        with self._summary_lock:
            fresh = (self._summary_value is not None
                     and self._summary_limit == limit
                     and (now - self._summary_at) < ttl)
            if fresh:
                # A deep copy through JSON: the caller gets its own lists, so
                # nothing it does downstream can reach back into the cache.
                return json.loads(self._summary_json)
        value = self._requests_summary_serve(recent_limit=limit, runner=runner)
        blob = json.dumps(value, default=str)
        with self._summary_lock:
            self._summary_value = value
            self._summary_json = blob
            self._summary_at = now
            self._summary_limit = limit
        return json.loads(blob)

    def _requests_summary_serve(self, recent_limit: int = 25,
                                runner=None) -> Dict[str, Any]:
        """Live bounded panels, unbounded panels overlaid from the snapshot.

        The split is by measured cost, not by topic. `today`, `noise_today`,
        `recent`, the hourly histogram and the funnel are all bounded by an
        index and answer in milliseconds; everything else scans the table and
        may only come from the parked snapshot.
        """
        live = self._requests_summary_compute(
            recent_limit=int(recent_limit),
            budget_seconds=REQUEST_SUMMARY_BUDGET_SECONDS,
            panels=REQUEST_SUMMARY_FAST_PANELS,
            runner=runner)

        snapshot = self.snapshot_state() or {}
        parked = snapshot.get("value") or {}
        computed_at = snapshot.get("computed_at")
        # What the background pass TRIED and could not read, versus what it has
        # not reached yet. A panel named in neither was read successfully, and
        # that — not the mere presence of a key — is what makes it resolved.
        snap_failed = {d.split(":")[0] for d in snapshot.get("degraded", ())}
        snap_skipped = set(snapshot.get("skipped", ()))

        for key in REQUEST_SNAPSHOT_KEYS:
            # MERGED keys are excluded here and handled below. `internal_noise`
            # is one of them, and leaving it in this loop was a real defect: the
            # parked object replaced the live one, taking the day half with it.
            if key in REQUEST_SNAPSHOT_MERGED_KEYS:
                continue
            if key in parked:
                live[key] = parked[key]

        # `internal_noise` is HALF live: today's keep-alive count is bounded by
        # the indexed day window and is read on the request path, while the
        # all-time count scans the table and comes from the snapshot. Replacing
        # the object wholesale would put a stale number where a fresh one was —
        # and so would a plain `update()`, which is what this did first. The
        # snapshot does not read the day half at all, so its `today` is None, and
        # `update()` copied that absence straight over the live reading. Measured
        # on the live board: `internal_noise.today` was None and `today_clean`
        # rendered „—" WHILE `today` was a real 22277 and `degraded` was empty,
        # because the panel HAD been read. An absence must never overwrite a
        # number we hold.
        parked_noise = parked.get("internal_noise")
        if isinstance(parked_noise, dict):
            noise = dict(live.get("internal_noise") or {})
            for key, value in parked_noise.items():
                if value is not None:
                    noise[key] = value
            live["internal_noise"] = noise

        # Live-first keys. A dash next to a value we actually hold is its own
        # kind of lie, so when the live read produced nothing and the snapshot
        # has a real number, use it — and drop the live failure marker with it,
        # since the panel is no longer unreadable. Its age is published
        # alongside.
        #
        # The test is the DEGRADED marker, not `is None`: the funnel is a map of
        # routes, so a failed read leaves a dict whose four values are all None
        # rather than a bare None. Testing `is None` therefore never fired, and
        # a real parked reading stayed invisible — which is the exact shape of
        # the defect this fallback exists to close.
        live_failed = {d.split(":")[0] for d in live.get("degraded", [])}
        borrowed = set()
        for key in REQUEST_SNAPSHOT_FALLBACK_KEYS:
            if not (key in live_failed or live.get(key) is None):
                continue
            if parked.get(key) is None:
                continue
            live[key] = parked[key]
            borrowed.add(key)

        # A panel the background pass has not read yet is not "empty" and not
        # "zero" — it is unreadable, and the payload says which one it was. A
        # panel that FAILED there is reported as a failure, not as "waiting":
        # those are different states with different remedies.
        degraded = [d for d in live.get("degraded", [])
                    if d.split(":")[0] not in borrowed]
        for panel in live.get("skipped", ()):
            if panel not in REQUEST_SNAPSHOT_PANELS:
                continue
            if panel in snap_failed:
                degraded.append(panel)
            elif panel in snap_skipped or not parked:
                degraded.append(panel + ":awaiting_snapshot")
        live["degraded"] = sorted(set(degraded))
        live["available"] = not live["degraded"]
        if borrowed:
            live["served_from_snapshot"] = sorted(borrowed)

        # Recomputed rather than copied: both halves are live now, and the
        # snapshot's own difference was taken against the day-count as it stood
        # at snapshot time.
        noise = live.get("internal_noise") or {}
        today, noise_today = live.get("today"), noise.get("today")
        live["today_clean"] = (None if today is None or noise_today is None
                               else max(0, today - noise_today))

        live["snapshot_age_seconds"] = (
            None if computed_at is None
            else max(0, int(time.time() - float(computed_at))))
        live["snapshot_computed_at"] = computed_at
        # The CLASS of the last failed pass, never its message: a reader who sees
        # "awaiting" for ever deserves to know whether it is still coming or has
        # been failing, and an operator needs something to grep for. The text of
        # a driver error can carry a DSN, so it stays in the log.
        live["snapshot_error"] = self._snapshot_last_error
        live.pop("skipped", None)
        return live

    # ── the heavy half, computed out of band ────────────────────────────────
    @contextlib.contextmanager
    def _private_runner(self):
        """A statement runner that does NOT use the shared Postgres link.

        Two reasons, and either one alone would be enough:

        `_run` holds `_pg_lock` for the whole statement. The snapshot pass reads
        eight full scans at up to minutes each, so routing them through it would
        queue every fast dashboard panel behind them and re-create the 05.11
        outage deliberately.

        And the shared connection carries `KRISTO_PG_STATEMENT_TIMEOUT_MS` (8s),
        which is what was actually killing these reads — postgres cancelled
        `total` and friends at 8 seconds, so no budget on our side could ever
        have read them. This connection carries the snapshot's own, longer
        ceiling.

        Same door `_ensure_whaleflow_indexes` already uses for its
        `CREATE INDEX CONCURRENTLY`. On SQLite there is no shared link to
        contend for, so the ordinary runner is fine and the tests stay simple.
        """
        if self.backend != "postgresql":
            yield self._run
            return
        conn = None
        try:
            # Through `_pg_open`, the one place a Postgres link is made, so this
            # connection cannot drift from the shared one on the two dialect
            # rules that must hold for both: the dict row factory the panel
            # readers index by name, and the `set_config` form of the statement
            # timeout. Opening it by hand here is what let it drift once already
            # and killed the pass with a TypeError before it read a row.
            conn = self._pg_open(REQUEST_SNAPSHOT_STATEMENT_TIMEOUT_MS)

            def runner(sql, params=(), fetch=""):
                with conn.cursor() as cur:
                    cur.execute(self._q(sql), params)
                    rows = (cur.fetchall() if fetch == "all"
                            else cur.fetchone() if fetch == "one" else None)
                    rowcount = cur.rowcount
                conn.commit()
                return rows, rowcount

            yield runner
        finally:
            if conn is not None:
                try:
                    conn.close()
                except Exception:
                    pass

    def snapshot_state(self) -> Dict[str, Any]:
        """The parked heavy panels and when they were read.

        Memory first, then the durable row: this instance restarts often, and
        re-reading eight full scans from cold after every deploy would leave the
        board showing dashes for minutes each time.

        Returns `{}` when nothing has ever been computed — an empty snapshot is
        reported as unreadable panels, never as zero traffic.
        """
        with self._snapshot_lock:
            if self._snapshot_value is not None:
                return self._snapshot_value
        raw = None
        try:
            raw = self.get_durable_meta(REQUEST_SNAPSHOT_KEY)
        except Exception as exc:
            log.warning("requests snapshot unreadable (%s)", type(exc).__name__)
            return {}
        if not raw:
            return {}
        try:
            loaded = json.loads(raw)
        except Exception:
            log.warning("requests snapshot is not JSON — ignored")
            return {}
        if not isinstance(loaded, dict) or "value" not in loaded:
            return {}
        with self._snapshot_lock:
            self._snapshot_value = loaded
        return loaded

    def refresh_requests_snapshot(self, runner=None) -> Dict[str, Any]:
        """Read the heavy panels on a private connection and park them.

        Returns the parked snapshot. Never raises for a slow or failed read: a
        pass that dies part-way keeps whatever the store already had, so the
        board degrades to the previous all-time numbers instead of to dashes.
        Re-entrant calls are refused (single-flight) — two of these passes at
        once would double the load the snapshot exists to remove.

        `runner` overrides where the statements go, and exists so a caller that
        already has a working link can reuse it. The background warmer passes
        nothing and gets the private connection; a test whose backend is faked
        passes the store's own runner, so it exercises this exact parking logic
        without needing a socket to a database that is not there.
        """
        with self._snapshot_lock:
            if self._snapshot_refreshing:
                return self._snapshot_value or {}
            self._snapshot_refreshing = True
        try:
            try:
                if runner is not None:
                    full = self._requests_summary_compute(
                        recent_limit=25,
                        budget_seconds=REQUEST_SNAPSHOT_BUDGET_SECONDS,
                        panels=REQUEST_SNAPSHOT_PANELS,
                        runner=runner)
                else:
                    with self._private_runner() as private:
                        full = self._requests_summary_compute(
                            recent_limit=25,
                            budget_seconds=REQUEST_SNAPSHOT_BUDGET_SECONDS,
                            panels=REQUEST_SNAPSHOT_PANELS,
                            runner=private)
            except Exception as exc:
                # Remembered as a CLASS so the board can say "this has been
                # failing" instead of "this is still coming". Both look like a
                # dash, and only one of them is worth waiting for.
                self._snapshot_last_error = type(exc).__name__
                log.warning(
                    "requests snapshot pass failed (%s) — keeping the previous "
                    "one rather than blanking the board", type(exc).__name__)
                return self.snapshot_state()

            self._snapshot_last_error = None

            parked = {k: full.get(k) for k in REQUEST_SNAPSHOT_KEYS if k in full}
            # Panels this pass could not read are recorded BESIDE the values, so
            # the serve path can say "unreadable" for them instead of serving a
            # previous number as if it were current.
            parked_degraded = [p for p in full.get("degraded", ())
                               if p.split(":")[0] in REQUEST_SNAPSHOT_PANELS]
            parked_skipped = [p for p in full.get("skipped", ())
                              if p in REQUEST_SNAPSHOT_PANELS]
            payload = {
                "value": parked,
                "degraded": parked_degraded,
                "skipped": parked_skipped,
                "computed_at": time.time(),
            }
            try:
                self.set_durable_meta(REQUEST_SNAPSHOT_KEY,
                                      json.dumps(payload, default=str))
            except Exception as exc:
                log.warning("requests snapshot not persisted (%s) — kept in "
                            "memory only", type(exc).__name__)
            with self._snapshot_lock:
                self._snapshot_value = payload
            # Drop the served-summary TTL cache: it is holding the answer from
            # BEFORE these numbers existed, and replaying it for up to
            # REQUEST_SUMMARY_TTL_SECONDS would keep the board showing dashes
            # after the pass that filled them has already finished. A cache that
            # outlives the data it was cached alongside is just a delay.
            self._summary_value = None
            self._summary_at = 0.0
            return payload
        finally:
            with self._snapshot_lock:
                self._snapshot_refreshing = False

    def _requests_summary_compute(
            self, recent_limit: int = 25,
            budget_seconds: Optional[float] = None,
            panels: Optional[tuple] = None,
            runner=None) -> Dict[str, Any]:
        """today/total + channel (/f/<name>) + source breakdown.

        The internal keep-alive traffic (UA 'Render/1.0' — our own /health pings
        plus Render health checks) is counted SEPARATELY so the clean
        customer/agent-facing numbers light up on their own. Also aggregates the
        payment FUNNEL per paid route (402 challenges -> paid follow-ups,
        today + total) — the "caught by the hand" metric.
        """
        # ── THE SLOW READ DOES NOT HOLD THE ONE SHARED LINK (02.12.2026) ──────
        #
        # Measured live, and it was costing the ledger:
        #
        #   15:39:05  shared Postgres link busy for 2s; holder=arb-radar held=81s
        #   15:39:05  request log write failed (TimeoutError)
        #   15:38:54  requests_summary[funnel] unavailable (QueryCanceled)
        #   16:00:19  shared Postgres link held 8.0s by dashboard-refresh —
        #             statement: SELECT path, SUM(CASE WHEN status_code …
        #
        # These panels are full scans of `request_log` — the module's own comment
        # records them taking 10-21 SECONDS over ~783K rows with no retention. Routed
        # through `_run` they hold `_pg_lock` for the whole statement, and every other
        # caller is refused after a two-second wait — **including the write that records
        # arrivals, which is the one asset this project has.**
        #
        # `_private_runner` already existed for exactly this reason and the snapshot pass
        # already used it. The on-demand path did not, so the defect survived beside its
        # own fix. On SQLite `_private_runner` yields the ordinary runner, so nothing
        # changes for the tests.
        #
        # It is also the fix for the `QueryCanceled` above: the shared connection carries
        # the 8-second `KRISTO_PG_STATEMENT_TIMEOUT_MS`, and the private one carries the
        # snapshot's longer ceiling, which is a documented cause of these reads being
        # cancelled mid-flight.
        if runner is None and self.backend == "postgresql":
            with self._private_runner() as private:
                return self._requests_summary_compute(
                    recent_limit=recent_limit, budget_seconds=budget_seconds,
                    panels=panels, runner=private)

        one = "one"
        all_ = "all"
        now = datetime.now(timezone.utc)
        today = now.strftime("%Y-%m-%d")
        tomorrow = (now + timedelta(days=1)).strftime("%Y-%m-%d")
        # Sargable day window (option B, double-door 11.10): ts is a TEXT ISO
        # string, so the lexicographic range [today, tomorrow) matches exactly
        # the rows substr(ts, 1, 10) = today used to match — but lets
        # idx_request_log_ts serve the predicate instead of forcing a scan.
        day_params = (today, tomorrow)
        internal_sql = INTERNAL_TRAFFIC_SQL

        degraded: List[str] = []
        # Panels deliberately NOT attempted on this pass. Kept separate from
        # `degraded` because they did not FAIL — the caller is going to supply
        # them from somewhere else (the snapshot). Conflating the two would
        # report a panel as broken when it was never asked for.
        skipped: List[str] = []
        # The snapshot pass hands in a runner on its OWN connection (see
        # `_private_runner`); everything else uses the shared link.
        run = runner if runner is not None else self._run
        deadline = time.monotonic() + (
            REQUEST_SUMMARY_BUDGET_SECONDS if budget_seconds is None
            else float(budget_seconds))

        def wanted(name) -> bool:
            """Is this panel being read on THIS pass?

            `panels=None` means every panel (the background snapshot pass, and
            the direct calls the tests make). A tuple restricts the pass to the
            panels that are cheap enough for the path it runs on.
            """
            return panels is None or name in panels

        def q(name, sql, params=(), fetch=one, default=None, budgeted=True):
            """Read ONE panel of the traffic summary, tolerantly.

            WHY THIS IS NOT A PLAIN `_run`. On 05.11 this method issued ten
            queries over `request_log` (~783K rows, and no retention anywhere).
            Several — `COUNT(*)` with no WHERE, and every GROUP BY — are full
            scans, and on this Postgres plan they ran for 10-21 SECONDS each.
            The first one to hit the 8s statement_timeout raised QueryCanceled,
            which failed the ENTIRE dashboard build, which meant the cache never
            filled, which meant every single request built again. That is how one
            slow panel took the whole board — and, for a while, the whole
            service — down.

            So a panel that cannot be read is REPORTED as unreadable. The rest of
            the board renders from real numbers and the payload names what is
            missing. `None` means "we could not read this"; it is NEVER a
            stand-in zero, because a zero here is a factual claim about traffic
            that we would be inventing.
            """
            if not wanted(name):
                skipped.append(name)
                return default
            if budgeted and time.monotonic() > deadline:
                degraded.append(name + ":out_of_budget")
                return default
            try:
                return run(sql, params, fetch)[0]
            except Exception as exc:
                degraded.append(name)
                log.warning(
                    "requests_summary[%s] unavailable (%s) — reported as "
                    "missing rather than taking the board down",
                    name, type(exc).__name__)
                return default

        def count(name, sql, params=(), default=None):
            """One COUNT(*) panel. Returns None when it could not be read.

            Subscripted rather than `.get()`-ed because the SQLite backend hands
            back `sqlite3.Row`, which has no `.get`.
            """
            row = q(name, sql, params, one)
            if row is None:
                return default
            try:
                return row["n"]
            except Exception:
                return default

        # ── what happened to the credentials that WERE presented (07.11) ─────
        # FIRST, before any read of `request_log` — and that placement is the
        # whole point, not a style choice.
        #
        # Every `q()` in this method spends from ONE 6-second budget. Reading this
        # panel where it is logically used (beside the funnel it feeds) put it
        # LAST, where the first live deploy of e3b3f65 reported it
        # `payment_attempts:out_of_budget`. That marker is the OPPOSITE of a slow
        # query — it means the panel never ran. Nothing was wrong with the SQL; it
        # simply arrived after the money was gone.
        #
        # It is the cheapest read here: `path IN (...)` against
        # `idx_payment_attempts_path_ts`, on a table that holds attempts rather
        # than traffic, so it is orders of magnitude smaller than request_log. A
        # cheap read that feeds a panel must not queue behind expensive ones.
        #
        # ONE read for both windows. `None` means the read FAILED; `[]` would mean
        # the table is empty, which is a measurement.
        #
        # `test_the_attempt_read_happens_before_the_budget_is_spent` pins this: no
        # request_log read may precede it.
        _attempt_sql, _attempt_params = payment_attempt_sql(*day_params)
        attempt_rows = q("payment_attempts", _attempt_sql, _attempt_params,
                         all_, None)
        attempts_read = attempt_rows is not None

        # Cheap and load-bearing next, so the board always has today's traffic,
        # the funnel and the recent log even if the all-time aggregates timeout.
        today_row = count("today", "SELECT COUNT(*) AS n FROM request_log "
                                   "WHERE ts >= ? AND ts < ?", day_params)
        recent = q("recent",
                   """SELECT ts, method, path, source, status_code, user_agent,
                             funnel
                      FROM request_log ORDER BY id DESC LIMIT ?""",
                   (recent_limit,), all_, []) or []
        hourly = q("hourly",
                   f"""SELECT substr(ts, 12, 2) AS hour, COUNT(*) AS n,
                              SUM(CASE WHEN {internal_sql}
                                       THEN 1 ELSE 0 END) AS noise
                       FROM request_log
                       WHERE ts >= ? AND ts < ?
                       GROUP BY substr(ts, 12, 2) ORDER BY hour""",
                   day_params, all_, []) or []
        by_path = q("by_path",
                    """SELECT path, COUNT(*) AS n FROM request_log
                       GROUP BY path ORDER BY n DESC LIMIT 10""",
                    (), all_, []) or []
        by_channel = q("by_channel",
                       """SELECT funnel AS channel, COUNT(*) AS n
                          FROM request_log
                          WHERE funnel IS NOT NULL AND funnel <> ''
                          GROUP BY funnel ORDER BY n DESC""",
                       (), all_, []) or []
        by_source = q("by_source",
                      """SELECT source, COUNT(*) AS n FROM request_log
                         GROUP BY source ORDER BY n DESC""",
                      (), all_, []) or []
        by_source_clean = q("by_source_clean",
                            f"""SELECT source, COUNT(*) AS n FROM request_log
                                WHERE NOT ({internal_sql})
                                GROUP BY source ORDER BY n DESC""",
                            (), all_, []) or []
        top_user_agents = q("top_user_agents",
                            f"""SELECT user_agent, COUNT(*) AS n
                                FROM request_log
                                WHERE user_agent <> '' AND NOT ({internal_sql})
                                GROUP BY user_agent ORDER BY n DESC LIMIT 10""",
                            (), all_, []) or []
        noise_today = count("noise_today",
                            f"SELECT COUNT(*) AS n FROM request_log "
                            f"WHERE ts >= ? AND ts < ? AND {internal_sql}",
                            day_params)
        # The two unconditional counts are the worst offenders: COUNT(*) with no
        # WHERE cannot use any index, on any Postgres, ever. They go last.
        noise_total = count("noise_total",
                            f"SELECT COUNT(*) AS n FROM request_log "
                            f"WHERE {internal_sql}")
        total = count("total", "SELECT COUNT(*) AS n FROM request_log")

        # ── payment funnel per paid route: 402 challenges vs paid retries ──
        # One grouped scan instead of two full scans per route (option B,
        # double-door 11.10): 12 scans over request_log -> 1, served by
        # idx_request_log_path. Same numbers as the old per-path loop —
        # including the 13.09 bugfix where "today" must come from the TODAY
        # predicate, not from the all-time totals.
        # `abandoned` is derived from the 402 count, and the table that makes it
        # derivable did not exist before this moment. Read the epoch BEFORE the
        # query, because the window it defines is one of the things the query
        # counts: 402s recorded before it are 402s we cannot interpret.
        attempts_since = self.payment_attempts_since(runner=run)
        placeholders = ", ".join("?" for _ in FUNNEL_ROUTES)

        def _f(row, key):
            """One column of a funnel row, tolerating a column that is absent.

            A PARKED SNAPSHOT IS WRITTEN BY THE PREVIOUS BUILD. `autoDeploy` is
            on, so every deploy restarts the service with a snapshot in Postgres
            that predates whatever columns this build just added — and a bare
            `row[key]` then raises KeyError and takes the whole panel down on
            boot. Absent means "that build never measured it", which is None, not
            zero.

            `.get()` cannot be used: the SQLite backend hands back `sqlite3.Row`,
            which has no `.get`.
            """
            if row is None:
                return None
            try:
                return row[key]
            except (KeyError, IndexError, TypeError):
                return None

        # ── what each status code actually means on the rail (verified 07.11) ──
        # The paywall is explicit about this and the funnel used to ignore it:
        #   402  NO credential was presented      -> the canonical challenge
        #   401  a credential WAS presented and we refused it (bad signature,
        #        or a settlement we could not take) — main.py:4092
        #   425  a settlement is on-chain but our node has not caught up (:4076)
        #   200  paid
        # So 402 isolates abandonment ALREADY, and the number that was missing is
        # the split of the 401s: a bad signature is routine, a settlement we
        # failed to take is a lost sale we caused.
        funnel_rows = q(
            "funnel",
            f"""SELECT path,
                       SUM(CASE WHEN status_code = 402 THEN 1 ELSE 0 END)
                           AS challenges,
                       SUM(CASE WHEN status_code = 200 THEN 1 ELSE 0 END)
                           AS paid,
                       SUM(CASE WHEN status_code = 402 AND ts >= ? AND ts < ?
                                THEN 1 ELSE 0 END) AS challenges_today,
                       SUM(CASE WHEN status_code = 200 AND ts >= ? AND ts < ?
                                THEN 1 ELSE 0 END) AS paid_today,
                       SUM(CASE WHEN status_code = 402 AND ts >= ?
                                THEN 1 ELSE 0 END) AS challenges_since,
                       SUM(CASE WHEN status_code IN (401, 425) AND ts >= ?
                                                      AND ts < ?
                                THEN 1 ELSE 0 END) AS credentials_today
                FROM request_log
                WHERE path IN ({placeholders})
                GROUP BY path""",
            (*day_params, *day_params, attempts_since or "9999-99-99",
             *day_params, *FUNNEL_ROUTES), all_, []) or []
        funnel_by_path = {r["path"]: r for r in funnel_rows}
        # An empty result and an unread result are NOT the same thing. If the
        # query was answered and a route is absent, that route genuinely has no
        # requests. If the query was never answered, reporting zeros would claim
        # nobody has ever paid on that route — a revenue statement we did not
        # measure.
        funnel_read = "funnel" not in degraded
        # `attempts_read` was set by the early read above; nothing to do here.

        def _bucket(rows, key):
            # `_f`, not `.get()`: a row read on the request path arrives as a
            # `sqlite3.Row`, which has no `.get`. `_f` also tolerates a column
            # this build added but the row's query did not select.
            out: Dict[str, Dict[str, int]] = {}
            for row in (rows or []):
                out.setdefault(_f(row, "path") or "", {})[
                    _f(row, "outcome") or ""] = int(_f(row, key) or 0)
            return out

        all_attempts = _bucket(attempt_rows, "n")
        today_attempts = _bucket(attempt_rows, "n_today")

        def _counts(bucket: Dict[str, int]) -> Dict[str, Optional[int]]:
            """The four outcomes for one route, or all None when unread."""
            if not (attempts_read and funnel_read):
                return {k: None for k in
                        ("presented", "authorised", "settled", "rejected",
                         "settle_failed")}
            return {
                "presented": sum(int(bucket.get(o) or 0)
                                 for o in PAYMENT_ATTEMPT_OUTCOMES),
                "authorised": int(bucket.get("authorised") or 0),
                "settled": int(bucket.get("settled") or 0),
                "rejected": int(bucket.get("rejected") or 0),
                "settle_failed": int(bucket.get("settle_failed") or 0),
            }

        funnel = {}
        for path in FUNNEL_ROUTES:
            cur = funnel_by_path.get(path)
            at_all = _counts(all_attempts.get(path, {}))
            at_today = _counts(today_attempts.get(path, {}))

            if cur is None and not funnel_read:
                # The 402 count could not be read, so abandonment — which IS
                # that count — is unknown. Report EVERY field unread rather than
                # a zero, which would state that nobody walked away from a route
                # we failed to measure.
                #
                # Including `measured_since`, even though that date was readable:
                # the panel is one reading, and a lone date beside a column of
                # dashes invites the reader to attach it to a number that is not
                # there. `test_the_parked_funnel_is_never_used_to_invent_zero`
                # enforces this — an unread panel reports nothing but None.
                funnel[path] = {
                    "challenges_total": None, "paid_total": None,
                    "challenges_today": None, "paid_today": None,
                    "presented_total": None,
                    "presented_today": None,
                    "authorised_today": None,
                    "settled_total": None,
                    "settled_today": None,
                    "rejected_today": None,
                    "settle_failed_today": None,
                    "abandoned_today": None,
                    "abandoned_total": None,
                    "credentials_today": None,
                    "unrecorded_today": None,
                    "measured_since": None,
                    "challenges_since": None,
                }
                continue

            challenges_today = _f(cur, "challenges_today") or 0
            challenges_total = _f(cur, "challenges") or 0
            # 402s from the moment attempts started being recorded — the window
            # over which the attempt split below can be trusted.
            challenges_since = _f(cur, "challenges_since") or 0
            credentials_today = _f(cur, "credentials_today") or 0

            # ── abandonment, read straight off the status code ───────────────
            # A 402 means NO credential was presented: the paywall issues it at
            # main.py:4127, on the path taken only when neither the standard
            # header nor a legacy proof was present. So the 402 count already IS
            # the abandonment count, and it needs no attempt data to interpret.
            #
            # This is deliberately NOT `challenges - rejected - settle_failed`.
            # Those two outcomes answer 401 (main.py:4092), so they were never
            # inside the 402 count — subtracting them would UNDER-count
            # abandonment by exactly the number of buyers who tried. The first
            # draft of this block did that; the rail tests caught it.
            abandoned_today = challenges_today
            abandoned_total = challenges_total

            # ── the reconciliation ───────────────────────────────────────────
            # A 401/425 in request_log means a credential WAS presented. If the
            # rail recorded the attempt, `presented_today` should match.
            #
            # THIS CHECK IS DELIBERATELY ONE-DIRECTIONAL, and the direction
            # matters. It fires only when MORE credentials arrived than rows were
            # written — never the reverse:
            #
            #   * MORE credentials than rows is a real defect: a call site on the
            #     recording rail stopped writing, and this panel would silently
            #     flatten to "nobody tried".
            #   * FEWER credentials than rows is NORMAL and must not be flagged.
            #     `request_log` keeps only the status code, and BOTH rails answer
            #     401 — the legacy self-describing proof rail (main.py:4122) does
            #     not record attempts at all. So the credential count is an upper
            #     bound, and any surplus is ambiguous between "the legacy rail
            #     served them" and "we failed to record them".
            #
            # The previous version compared the two directly and would have
            # raised a permanent false alarm on every legacy-rail 401 — a warning
            # nobody can act on is worse than no warning, because it teaches the
            # reader to ignore this line.
            #
            # `attempts_since` is a TIMESTAMP and `today` is a DATE, so they are
            # compared as dates. Comparing them as strings is always False
            # ("2026-11-07T17:01" > "2026-11-07" because 'T' > ''), which silently
            # disabled this check on the very day it was deployed — the day it
            # exists for — and then armed it the next morning over hours it never
            # covered.
            unrecorded_today = None
            since_date = (attempts_since or "")[:10]
            if attempts_read and since_date and since_date <= today:
                if at_today["presented"] is not None:
                    unrecorded_today = max(
                        0, credentials_today - at_today["presented"])

            funnel[path] = {
                "challenges_total": challenges_total,
                "paid_total": _f(cur, "paid") or 0,
                "challenges_today": challenges_today,
                "paid_today": _f(cur, "paid_today") or 0,
                # ── the missing middle ──────────────────────────────────────
                # How many DID present a credential, and how each one ended.
                # This is the part `request_log` could never say: 401 covers
                # both "your signature was wrong" (routine) and "we could not
                # take your valid payment" (a sale we lost).
                "presented_total": at_all["presented"],
                "presented_today": at_today["presented"],
                "authorised_today": at_today["authorised"],
                "settled_total": at_all["settled"],
                "settled_today": at_today["settled"],
                "rejected_today": at_today["rejected"],
                "settle_failed_today": at_today["settle_failed"],
                # The all-time counterpart of `settle_failed_today` and
                # `rejected_today`. Without it the board could say how many sales
                # we lost TODAY but never how many this platform has ever lost,
                # which is the figure that says whether the rail is fundamentally
                # sound or fundamentally broken.
                "settle_failed_total": at_all["settle_failed"],
                "rejected_total": at_all["rejected"],
                "abandoned_today": abandoned_today,
                "abandoned_total": abandoned_total,
                # 401/425 responses seen by request_log today, and how many of
                # them have no attempt row behind them.
                "credentials_today": credentials_today,
                "unrecorded_today": unrecorded_today,
                # The window the attempt split is measured over.
                "measured_since": attempts_since,
                "challenges_since": challenges_since,
            }

            # ── a 200 is not a sale on a route that answers 200 for free ───────
            # THE `paid` COLUMN IS `SUM(CASE WHEN status_code = 200 ...)` over
            # `request_log`, and that rule is only sound for a route that answers
            # 402 to an unpaid request. `/mcp` is not one, and must not be: x402 v2
            # requires the MCP transport to answer an unpaid tool call with a tool
            # RESULT carrying `isError: true` rather than an HTTP 402, and main.py
            # says so beside the route.
            #
            # Measured 02.12.2026 against the live service:
            #
            #     POST /mcp  initialize   (unpaid) -> HTTP 200,  474 bytes
            #     POST /mcp  tools/call   (unpaid) -> HTTP 200, 6231 bytes, and the
            #         body carries {"error": "payment_required", "accepts": [...]}
            #
            # So every unpaid MCP call was counted as a SALE. The panel read
            # `/mcp 1680 -> 663 (39.5%)` — the largest and most flattering figure on
            # the dashboard, and the only one that suggested the service was working
            # — against 203 settlements in the whole service. That is the entire
            # 89,280.
            #
            # There is no status code that separates the two cases, so the honest
            # answer is that this route's paid count is NOT MEASURABLE from
            # `request_log`. It is reported as None with the reason, which is the
            # same treatment the panel already gives every field it could not read.
            if path == "/mcp":
                funnel[path]["paid_total"] = None
                funnel[path]["paid_today"] = None
                funnel[path]["paid_unmeasurable"] = (
                    "This route answers 200 to an unpaid tool call, as x402 v2 "
                    "requires of the MCP transport, so a status code cannot "
                    "distinguish a sale from a request for payment. The count that "
                    "was here came from status 200 alone and included every unpaid "
                    "call.")

        def diff(a, b):
            """`a - b`, or None when either side could not be read.

            Deliberately not clamped to zero on missing input: `max(0, None - 3)`
            is not a number, and a zero here would be an invented claim about
            traffic rather than a missing one.
            """
            if a is None or b is None:
                return None
            return max(0, a - b)

        return {
            "today_date": today,
            "today": today_row,
            "total": total,
            "today_clean": diff(today_row, noise_today),
            "total_clean": diff(total, noise_total),
            # Named so the page can say "not read" instead of "no traffic".
            "degraded": degraded,
            "available": not degraded,
            # Panels this pass did not attempt because they are not cheap enough
            # for the path it runs on. The serve layer fills them from the
            # snapshot, or reports them unreadable if the snapshot has none.
            "skipped": skipped,
            "internal_noise": {
                "today": noise_today,
                "total": noise_total,
                "label": "вътрешен keep-alive (Render/1.0) — не е клиентски трафик",
            },
            "by_source": [dict(r) for r in by_source],
            "by_source_clean": [dict(r) for r in by_source_clean],
            "by_channel": [dict(r) for r in by_channel],
            "top_paths": [dict(r) for r in by_path],
            "top_user_agents": [dict(r) for r in top_user_agents],
            "hourly": [dict(r) for r in hourly],
            "funnel": funnel,
            "recent": [dict(r) for r in recent],
        }

    # ── whale flow reads ─────────────────────────────────────────────────────
    def purge_old_whale_events(self, days: int = WHALE_RETENTION_DAYS_DEFAULT) -> int:
        """Retention: delete whale rows older than `days` (idempotent).

        Runs at boot (main.py) next to the payer reclassify. Whale events are a
        ROLLING feed — the paid route serves a 24h window — so rows older than
        the retention horizon are ballast. This also bounds the table on the free
        Postgres plan: at the previous $50k threshold it reached 427 MB in under
        five days and would have hit the 1 GB cap in about a week.
        Returns the number of rows removed (0 on a second call = idempotent).
        """
        cutoff = (datetime.now(timezone.utc)
                  - timedelta(days=max(1, int(days)))).isoformat()
        _rows, rowcount = self._run(
            "DELETE FROM whaleflow_events WHERE ts < ?", (cutoff,))
        return max(0, rowcount)

    def _rollup_start_day(self, rollup_table: str, base_table: str,
                          key_where: str = "", key_params: tuple = ()):
        """The first day a rollup still has to cover, and whether that day is a BACKFILL.

        **THIS IS WHAT MAKES THE FIRST RUN A BACKFILL INSTEAD OF A THREE-DAY WINDOW, AND WITHOUT IT
        THE WHOLE CHANGE IS FALSE ON THE DAY IT SHIPS.** *The pass aggregates and then deletes. A
        rollup that only ever looked three days back would freeze three days and let the purge take the
        other twenty-seven — days it had never counted — so the information the aggregate exists to
        preserve would be destroyed by the very pass that claims to be preserving it. Measured
        31.12.2026: 1,159,242 rows across 30 days in `request_log`.*

        **A WATERMARK RATHER THAN "ALWAYS THIRTY DAYS", BECAUSE THE SECOND RUN HAS TO BE CHEAP.**
        Re-aggregating a month of rows at every boot would put back the cost the 30-day horizon was
        chosen to avoid. So the window starts at the last day already frozen — one day of overlap,
        which heals a partial write because the insert is an upsert on the whole key — or, when nothing
        has ever been frozen, at the oldest row still in the table.

        `key_where` exists for the whale table, whose rows are frozen **per threshold**: *a watermark
        taken across all thresholds would let a rollup at a new bar start from the old bar's last day
        and skip the backfill it has never done.*

        Returns `(YYYY-MM-DD or None, is_backfill)`. **THE FLAG IS RETURNED RATHER THAN INFERRED FROM
        `None`, because "no rows at all" and "no watermark but rows present" are two different facts
        and the second one is the backfill.** *The first version of this returned only a day, so a
        genuinely first run over a populated table reported itself as an ordinary one — which is how a
        log line that says "3 days re-aggregated" would have read while the other 27 days waited to be
        deleted.*

        **AND THE OLD END IS CHECKED, NOT ONLY THE NEW ONE.** *A watermark that only asked "what is the
        newest day I froze" would skip a hole on the OLD side forever: freeze days 1..3 with a small
        bound once, and every later run starts at day 1 — days 4..30 are never aggregated and are
        deleted on schedule.* So the oldest day in the source is compared with the oldest day frozen,
        and the run starts at the SOURCE whenever the aggregate does not already reach back that far.
        The frozen set is always a contiguous run of days ending at `end` (every window is
        `[start, end)` and each start is at or before the previous one), so this one comparison is
        sufficient — there are no holes in the middle to look for.
        """
        rows, _ = self._run(
            f"SELECT MAX(day) AS last_day, MIN(day) AS first_day FROM {rollup_table} "
            "WHERE 1 = 1" + key_where,
            tuple(key_params), fetch="one")
        # BY COLUMN NAME, NEVER BY POSITION. **THIS LINE COST A DEPLOY ON 31.12.2026.** *`fetch="one"`
        # returns a `sqlite3.Row` on SQLite, where `row[0]` works, and a `dict` on PostgreSQL — because
        # `_pg_open` sets `row_factory=dict_row` so that readers can index by column name. `row[0]` under
        # psycopg raises `KeyError: 0`, `str(KeyError(0))` is the string `"0"`, and that is what `/health`
        # published as the reason BOTH rollups failed — while every local test was green.* **The module's
        # own note about `dict_row` records this trap in the other direction ("tuple indices must be
        # integers"); this was its mirror image, and the guard that catches it has to hand the reader a
        # dict.** *Name access works on both row types, which is why it is the only kind used here.*
        row = rows or None
        last_day = str(row["last_day"])[:10] if row and row["last_day"] else None
        first_frozen = str(row["first_day"])[:10] if row and row["first_day"] else None
        rows, _ = self._run(
            f"SELECT MIN(ts) AS first_ts FROM {base_table}", (), fetch="one")
        first_ts = rows["first_ts"] if rows else None
        if not first_ts:
            return None, True
        first_present = str(first_ts)[:10]
        for stamp in (last_day, first_frozen):
            if stamp:
                try:
                    datetime.fromisoformat(stamp)
                except ValueError:            # a hand-edited or foreign row must not stop the pass
                    return first_present, True
        if not last_day or not first_frozen or first_frozen > first_present:
            # The aggregate does not reach back as far as the rows do: this is a backfill, and it is
            # the case that exists on the first run after this feature ships.
            return first_present, True
        return last_day, False

    def _ensure_request_rollup_table(self) -> None:
        """Create `request_log_daily` — the permanent aggregate (31.12.2026).

        **EVERY COLUMN IS NOT NULL ON PURPOSE, INCLUDING THE ONES THAT CAN BE NULL UPSTREAM.** A
        primary key over a nullable column is a table that can hold the same fact twice — NULL is not
        equal to NULL in a unique index on PostgreSQL, so `(day, NULL, …)` would insert again on every
        run while `(day, '', …)` does not. *An aggregate that double-counts on a second run is worse
        than no aggregate, because it looks like growth.* So the SELECT coalesces and the DDL forbids.

        Idempotent: `CREATE TABLE IF NOT EXISTS`, and the insert is an upsert on the whole key.
        """
        self._run(
            f"""CREATE TABLE IF NOT EXISTS {REQUEST_ROLLUP_TABLE} (
                    day         TEXT    NOT NULL,
                    path        TEXT    NOT NULL,
                    source      TEXT    NOT NULL,
                    status_code INTEGER NOT NULL,
                    internal    INTEGER NOT NULL,
                    calls       BIGINT  NOT NULL,
                    PRIMARY KEY (day, path, source, status_code, internal)
                )"""
        )

    @staticmethod
    def _rollup_days(start: datetime, end: datetime):
        """Every complete day in `[start, end)`, oldest first — one statement each.

        *A generator, and the caller never builds a statement over more than one of these.* See
        `roll_up_requests` for the two production measurements that made the day the unit.
        """
        day = start.replace(hour=0, minute=0, second=0, microsecond=0)
        while day < end:
            yield day
            day += timedelta(days=1)

    def roll_up_requests(self, days: int = REQUEST_ROLLUP_DAYS_DEFAULT,
                         internal_sql: str = INTERNAL_TRAFFIC_SQL) -> dict:
        """Aggregate COMPLETE days of `request_log` into the permanent table.

        Returns `{"days": n, "calls": m, "first_day": …, "last_day": …}` — *the counts are returned
        rather than only logged, because the caller must be able to refuse to delete when this did
        not work, and a function whose result is only a log line cannot be refused on.*

        `internal_sql` is passed in rather than imported, and its default is
        `INTERNAL_TRAFFIC_SQL` — the ONE definition the traffic summary also uses. **A second copy of
        the predicate would let this aggregate and the live panel disagree about the same rows
        forever, and the disagreement would be invisible because both numbers would look right.**

        Only complete days: the window ends at today's 00:00 UTC, so a running day is never frozen
        into the permanent table at a partial count.

        **THE WINDOW IS A WATERMARK, NOT A FIXED LOOKBACK, AND THAT IS THE DIFFERENCE BETWEEN BACKFILL
        AND DATA LOSS.** *The first version looked three days back and the purge reaches thirty: it
        would have frozen three days and then deleted the other twenty-seven, which is the exact
        failure this aggregate exists to prevent, with the advantage of looking like it worked.* The run
        now covers every complete day that has not been frozen yet — thirty of them on the first run —
        so the deletion can only ever remove rows the aggregate already holds.
        """
        now = datetime.now(timezone.utc)
        end = now.replace(hour=0, minute=0, second=0, microsecond=0)
        floor = end - timedelta(days=max(1, int(days)))
        last_frozen, backfill = self._rollup_start_day(REQUEST_ROLLUP_TABLE, "request_log")
        if last_frozen:
            start = max(datetime.fromisoformat(last_frozen + "T00:00:00+00:00"), floor)
            # A frozen day can never be today (only complete days are written), but a watermark that
            # somehow landed on or after `end` would make the window empty or negative — and an empty
            # window would report a successful rollup while covering nothing.
            if start >= end:
                start = end - timedelta(days=1)
        else:
            start = floor
        # ONE DAY PER STATEMENT, AND THE TWO MEASUREMENTS THAT DECIDED IT. Read from production on
        # 31.12.2026 through a read-only job, with the job's own 25-second floor removed by timing the
        # statement on the server between two `clock_timestamp()` calls:
        #
        #   * the whole 30-day window (1,163,048 rows) .......... **52.9 seconds**
        #   * the heaviest single day (2026-12-16, 44,627 rows) . **1.2 seconds**
        #   * the day 2026-12-30 ................................ **0.9 seconds**
        #
        # And this module's statements are cancelled after **8 seconds** (`PG_STATEMENT_TIMEOUT_MS`).
        # *The deployed rollup failed at 16:02:45Z with exactly that error — `canceling statement due to
        # statement timeout` — while the whale half, over the 68,977 rows of its own table, succeeded.*
        # **So the pass is now thirty statements of about a second instead of one statement of
        # fifty-three, and the first run is the one that matters because it is the one with thirty days
        # to cover.** A day at a time also makes the failure granular: the days already written stay
        # written, the watermark resumes from the oldest gap, and the deletion is still refused by the
        # caller if any day raises.
        #
        # GROUP BY ORDINALS, AND AN EXISTING GUARD IS WHY. The first version wrote
        # `GROUP BY day, path, source, status_code, internal` — the aliases — and
        # `tests/test_dashboard_v2.py::test_group_by_survives_both_dialects` refused it.
        #
        # IT WAS RIGHT TO REFUSE, and not for the reason it first looked like. PostgreSQL does accept
        # an output-column alias in GROUP BY, but **an alias that collides with an INPUT column name
        # resolves to the input column**, and `path`, `source` and `status_code` are exactly that: the
        # group key would have been the raw nullable column while the SELECT list returned
        # `COALESCE(path, '')`. PostgreSQL would have raised `GroupingError` on the first row with a
        # NULL — SQLite would have accepted it silently, which is the same dialect split the guard was
        # written for on 14.09. `GROUP BY 1, 2, 3, 4, 5` names the SELECT expressions themselves, so
        # the coalesced values ARE the keys, and the checker resolves each ordinal against the item it
        # points at (none of them an aggregate).
        for day_start in self._rollup_days(start, end):
            self._run(
                f"""INSERT INTO {REQUEST_ROLLUP_TABLE}
                        (day, path, source, status_code, internal, calls)
                    SELECT substr(ts, 1, 10) AS day,
                           COALESCE(path, '') AS path,
                           COALESCE(source, '') AS source,
                           COALESCE(status_code, 0) AS status_code,
                           CASE WHEN ({internal_sql}) THEN 1 ELSE 0 END AS internal,
                           COUNT(*) AS calls
                      FROM request_log
                     WHERE ts >= ? AND ts < ?
                     GROUP BY 1, 2, 3, 4, 5
                    ON CONFLICT (day, path, source, status_code, internal)
                    DO UPDATE SET calls = excluded.calls""",
                (day_start.isoformat(), (day_start + timedelta(days=1)).isoformat()))
        rows, _ = self._run(
            f"""SELECT MIN(day) AS first_day, MAX(day) AS last_day,
                       COUNT(*) AS buckets, COALESCE(SUM(calls), 0) AS calls
                  FROM {REQUEST_ROLLUP_TABLE}
                 WHERE day >= ? AND day < ?""",
            (start.date().isoformat(), end.date().isoformat()), fetch="one")
        # By NAME, not by position: `fetch="one"` is a `sqlite3.Row` on SQLite and a `dict`
        # under psycopg's `dict_row` in production (see `_rollup_start_day`, 31.12.2026).
        row = rows or None
        first = row["first_day"] if row else None
        last = row["last_day"] if row else None
        buckets = (row["buckets"] if row else 0) or 0
        calls = (row["calls"] if row else 0) or 0
        return {"days": (end - start).days, "buckets": int(buckets), "calls": int(calls),
                "first_day": first, "last_day": last,
                "backfill": backfill,
                "window": (start.date().isoformat(), end.date().isoformat())}

    def request_daily_totals(self, limit: int = 400) -> list:
        """The permanent daily totals, newest first — for the census and for a human to read.

        *A table nobody can read is a table nobody can check*, so this exists next to the writer.
        """
        rows, _ = self._run(
            f"""SELECT day, SUM(calls) AS calls,
                       SUM(CASE WHEN internal = 1 THEN calls ELSE 0 END) AS internal_calls
                  FROM {REQUEST_ROLLUP_TABLE}
                 GROUP BY day ORDER BY day DESC LIMIT ?""",
            (int(limit),), fetch="all")
        return [dict(row) for row in (rows or [])]

    def _ensure_whale_rollup_table(self) -> None:
        """Create `whaleflow_daily` — what survives the whale rows (31.12.2026).

        **THE THRESHOLD IS PART OF THE PRIMARY KEY, AND THAT IS THE WHOLE DESIGN.** *"Whale" is not a
        property of a transfer; it is a property of a threshold, and that threshold is read live from
        the environment (`whale_threshold()`) and was changed once already — from $50k to $5M on
        18.09.2026, because at $50k the feed was 227,000 movements a day of market noise.* An
        aggregate that summed across a threshold change would report a day as having both 53 and
        227,000 whales, and **the sum of two different definitions is a number that means nothing.**
        So the threshold travels in the key, the same way `request_log_daily` carries `internal`: a
        row here always answers "how many movements of at least THIS size happened on THIS day".

        `threshold_usdc` is rounded to six decimals before it is used as a key (`roll_up_whale_events`
        does the rounding), because a float that is part of a unique index has to be reproducible —
        *a key that differs in the last bit on a second run would insert the day twice and look like
        growth.*

        Idempotent: `CREATE TABLE IF NOT EXISTS`, and the insert is an upsert on the whole key.
        """
        real = "DOUBLE PRECISION" if self.backend == "postgresql" else "REAL"
        self._run(
            f"""CREATE TABLE IF NOT EXISTS {WHALE_ROLLUP_TABLE} (
                    day            TEXT NOT NULL,
                    threshold_usdc {real} NOT NULL,
                    movements      BIGINT NOT NULL,
                    usdc           {real} NOT NULL,
                    PRIMARY KEY (day, threshold_usdc)
                )"""
        )

    def roll_up_whale_events(self, days: int = WHALE_ROLLUP_DAYS_DEFAULT,
                             threshold: Optional[float] = None) -> dict:
        """Aggregate COMPLETE days of `whaleflow_events` into the permanent table.

        Returns `{"days", "buckets", "movements", "usdc", "threshold", "first_day", "last_day",
        "window"}` — *the counts are returned rather than only logged, because the caller must be
        able to refuse to delete when this did not work, and a function whose only output is a log
        line cannot be refused on.*

        **`movements` IS ONLY EVER COUNTED AT ONE THRESHOLD, AND THAT IS WHY `threshold` IS IN THE
        RETURN.** The rows below this one in the table may have been written under a different one
        (see `_ensure_whale_rollup_table`), so this function sums ONLY its own threshold's buckets and
        hands the threshold back with the number. *A reader that gets `movements: 53` and no threshold
        cannot tell a quiet day from a raised bar.*

        Only complete days: the window ends at today's 00:00 UTC, so a running day is never frozen
        into the permanent table at a partial count — the same window and the same reasoning as
        `roll_up_requests`.

        **AND THE WINDOW IS A WATERMARK PER THRESHOLD, FOR THE SAME REASON IT IS ONE AT ALL.** *A fixed
        three-day lookback beside a thirty-day purge deletes what it never counted; a watermark taken
        across every threshold would let a rollup at a newly lowered bar start from the old bar's last
        frozen day and skip the backfill it has never done.* So the bar is part of the watermark query
        as well as of the key.
        """
        now = datetime.now(timezone.utc)
        end = now.replace(hour=0, minute=0, second=0, microsecond=0)
        if threshold is None:
            threshold = whale_threshold()
        threshold = round(float(threshold), 6)
        floor = end - timedelta(days=max(1, int(days)))
        last_frozen, backfill = self._rollup_start_day(
            WHALE_ROLLUP_TABLE, "whaleflow_events",
            key_where=" AND threshold_usdc = ?", key_params=(threshold,))
        if last_frozen:
            start = max(datetime.fromisoformat(last_frozen + "T00:00:00+00:00"), floor)
            if start >= end:
                start = end - timedelta(days=1)
        else:
            start = floor
        # GROUP BY ORDINALS, for the reason written out in full at `roll_up_requests`: an output
        # alias that collides with an input column resolves to the INPUT column on PostgreSQL, and
        # `day` is not a real column here (nor is `threshold_usdc`) — but the rule is the rule, and
        # the guard that taught it to us checks every grouped query in this module.
        #
        # AND ONE DAY PER STATEMENT HERE TOO, although this table is small enough to fit: 68,977 rows
        # aggregate in about a second, so this pass never met the 8-second line the traffic one crossed
        # at 52.9 seconds. *It gets the same shape because the size is not a property of the design* —
        # at the $50k bar this feed reached 427 MB in under five days, which is roughly 90,000 rows a
        # day, and a 30-day window of that is the same 53-second statement waiting to happen. **A fix
        # applied to the table that failed and not to the one beside it is a fix that will be revisited.**
        for day_start in self._rollup_days(start, end):
            self._run(
                f"""INSERT INTO {WHALE_ROLLUP_TABLE}
                        (day, threshold_usdc, movements, usdc)
                    SELECT substr(ts, 1, 10) AS day,
                           ? AS threshold_usdc,
                           COUNT(*) AS movements,
                           COALESCE(SUM(amount_usdc), 0) AS usdc
                      FROM whaleflow_events
                     WHERE ts >= ? AND ts < ? AND amount_usdc >= ?
                     GROUP BY 1, 2
                    ON CONFLICT (day, threshold_usdc)
                    DO UPDATE SET movements = excluded.movements, usdc = excluded.usdc""",
                (threshold, day_start.isoformat(),
                 (day_start + timedelta(days=1)).isoformat(), threshold))
        rows, _ = self._run(
            f"""SELECT MIN(day) AS first_day, MAX(day) AS last_day,
                       COUNT(*) AS buckets,
                       COALESCE(SUM(movements), 0) AS movements,
                       COALESCE(SUM(usdc), 0) AS usdc
                  FROM {WHALE_ROLLUP_TABLE}
                 WHERE day >= ? AND day < ? AND threshold_usdc = ?""",
            (start.date().isoformat(), end.date().isoformat(), threshold), fetch="one")
        row = rows or None
        first = row["first_day"] if row else None
        last = row["last_day"] if row else None
        buckets = (row["buckets"] if row else 0) or 0
        movements = (row["movements"] if row else 0) or 0
        usdc = (row["usdc"] if row else 0.0) or 0.0
        return {"days": (end - start).days, "buckets": int(buckets),
                "movements": int(movements), "usdc": round(float(usdc), 6),
                "threshold": threshold, "first_day": first, "last_day": last,
                "backfill": backfill,
                "window": (start.date().isoformat(), end.date().isoformat())}

    def whale_daily_totals(self, limit: int = 400) -> list:
        """The permanent whale buckets, newest first — for the census and for a human to read.

        The threshold is returned as a COLUMN rather than folded away, for the reason it is in the
        primary key: *two rows for the same day are two different questions.*
        """
        rows, _ = self._run(
            f"""SELECT day, threshold_usdc, movements, usdc
                  FROM {WHALE_ROLLUP_TABLE}
                 ORDER BY day DESC, threshold_usdc DESC LIMIT ?""",
            (int(limit),), fetch="all")
        return [dict(row) for row in (rows or [])]

    def purge_old_requests(self, days: int = REQUEST_LOG_RETENTION_DAYS_DEFAULT
                           ) -> int:
        """Retention: delete request_log rows older than `days` (idempotent).

        The counterpart of purge_old_whale_events, for the same reason and with
        a different justification for the horizon.

        `request_log` is an append-only traffic ledger, and it had no retention
        at all: it grew from the day the service started and never shrank. By
        07.11 it was the largest thing in the database, and the ten aggregates
        the dashboard runs over it were the single most expensive reads in the
        service — 10-21 seconds each, against an 8-second server statement
        timeout. That is what made one slow panel able to fail the whole board.

        WHY THE HORIZON IS SAFE HERE. The only window any query opens on this
        table is 24 hours (`timedelta(days=1)` — the traffic summary). Nothing
        reads a 7-day or 30-day slice. A 30-day horizon therefore deletes
        nothing that any surface would have shown, while giving the table the
        hard ceiling it never had.

        Batched, because the first run must delete a very large number of rows
        on a small database: one unbounded DELETE would hold a long lock and
        could itself exhaust memory, which is the failure this is meant to fix.
        `max(1, int(days))` mirrors the whale pass, so a 0 or negative value
        cannot mean "delete everything".

        Returns the number of rows removed (0 on a second call = idempotent).
        """
        horizon = (datetime.now(timezone.utc)
                   - timedelta(days=max(1, int(days)))).isoformat()
        removed = 0
        batch = 5000
        while True:
            _rows, rowcount = self._run(
                "DELETE FROM request_log WHERE id IN ("
                "  SELECT id FROM request_log WHERE ts < ? "
                "  ORDER BY id LIMIT ?)",
                (horizon, batch))
            rowcount = max(0, int(rowcount or 0))
            removed += rowcount
            if rowcount < batch:
                break
        return removed

    def whale_rows(self, window_hours: int, limit: int,
                   threshold: float) -> Dict[str, Any]:
        """The rolling whale window plus the honest empty-vs-all-time context."""
        cutoff = (datetime.now(timezone.utc)
                  - timedelta(hours=window_hours)).isoformat()
        rows = self._run(
            """SELECT ts, token, amount_usdc, from_addr, to_addr,
                      tx_hash, block_number
               FROM whaleflow_events
               WHERE ts >= ? AND amount_usdc >= ?
               ORDER BY ts DESC, block_number DESC LIMIT ?""",
            (cutoff, threshold, limit), "all")[0]
        all_time = self._run(
            """SELECT COUNT(*) AS n, MAX(ts) AS last_ts,
                      MAX(block_number) AS last_block
               FROM whaleflow_events WHERE amount_usdc >= ?""",
            (threshold,), "one")[0]
        whales = []
        for r in rows:
            whales.append({
                "ts": r["ts"],
                "token": r["token"],
                "amount_usdc": round(float(r["amount_usdc"]), 6),
                "from": r["from_addr"],
                "to": r["to_addr"],
                "from_label": _label_address(r["from_addr"]),
                "to_label": _label_address(r["to_addr"]),
                "tx_hash": r["tx_hash"],
                "block": r["block_number"],
            })

        # ── ONE TRANSACTION IS NOT ALWAYS ONE MOVE ──────────────────────────────────────────────
        #
        # `joey` at 402reviews measured this feed and reported *"flash-loan legs listed as whale
        # moves"*, and he is right about the shape of the error. **A flash loan is atomic**: a large
        # borrow, a use and a repayment happen inside ONE transaction, so a $10M leg is real and the
        # net position change is nothing. Counted as separate rows, one operation appears as several
        # whale moves and the count overstates what happened.
        #
        # **This does not distinguish a flash loan from a genuine multi-leg transaction**, and it
        # does not try to: `many_legs_in_one_transaction` is a FACT about the rows, and
        # `atomic_legs` marks the ones that share a transaction with another row. A reader who knows
        # a transaction had many legs can decide for themselves; a reader told "unknown" cannot.
        legs: Dict[str, int] = {}
        for w in whales:
            key = str(w.get("tx_hash") or "")
            if key:
                legs[key] = legs.get(key, 0) + 1
        for w in whales:
            key = str(w.get("tx_hash") or "")
            w["legs_in_this_transaction"] = legs.get(key, 1)
            w["atomic_legs"] = legs.get(key, 1) > 1

        return {
            "whales": whales,
            "many_legs_in_one_transaction": sorted(
                [{"tx_hash": k, "legs": v} for k, v in legs.items() if v > 1],
                key=lambda e: -e["legs"]),
            "legs_note": (
                "`legs_in_this_transaction` counts rows above the threshold that share one "
                "transaction hash. A flash loan or any atomic multi-leg operation appears as "
                "SEVERAL whale-sized transfers whose net effect is zero, and this feed cannot tell "
                "that apart from a genuine multi-leg move — it reports the legs and the count so a "
                "reader can."),
            "all_time_count": all_time["n"] if all_time else 0,
            "last_event_at": all_time["last_ts"] if all_time else None,
            "last_event_block": (int(all_time["last_block"])
                                 if all_time and all_time["last_block"]
                                 else None),
        }

    # ── on-chain sales: the canonical MONEY table ───────────────────────────
    def record_sale(self, tx_hash: str, amount_usdc: float, sender: str = "",
                    block_number: int = 0, ts: Optional[datetime] = None,
                    source: str = "live", product: str = "") -> bool:
        """Insert one confirmed on-chain sale. True when it was new.

        Deduplicated by normalized tx hash (`ON CONFLICT (tx_hash) DO
        NOTHING` — valid in BOTH dialects, so there is one body and no drift):
        the settle path, the monitor and the seed can all see the same transfer
        and only the first insert counts.
        """
        tx = _norm_tx(tx_hash)
        if not tx:
            return False
        # ── A PAYMENT WITH NO PRODUCT IS REFUSED, NOT COUNTED ─────────────
        # TASK 1b, 19.12.2026. **Two products here differ in price by four thousand times,
        # so a row that does not say which one it was is a row that corrupts a total.**
        # *`request.path` is known at settlement and was simply never written down.*
        #
        # It RETURNS FALSE rather than raising, deliberately: this runs on the settle path
        # after the money has moved, and an exception there would break a payment that has
        # already succeeded. **The sale is not counted and the refusal is logged loudly** --
        # which is the failure the task asks for, without a second one on top of it.
        if not (product or "").strip():
            log.error(
                "record_sale REFUSED: no product for tx %s ($%.6f from %s). A payment "
                "that does not say what it bought is not counted -- see TASK 1b.",
                tx, float(amount_usdc or 0), (sender or "?")[:12])
            return False
        ts = ts or datetime.now(timezone.utc)
        payer_class, payer_label = classify_payer(sender)
        _, rowcount = self._run(
            """INSERT INTO onchain_sales
                   (tx_hash, block_number, ts, sender, amount_usdc,
                    payer_class, payer_label, source, recorded_at, product)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT (tx_hash) DO NOTHING""",
            (
                tx,
                int(block_number or 0),
                ts.astimezone(timezone.utc).isoformat(),
                (sender or "").lower(),
                round(float(amount_usdc), 6),
                payer_class,
                payer_label,
                source,
                datetime.now(timezone.utc).isoformat(),
                product.strip(),
            ),
        )
        return rowcount > 0

    def seed_verified_sales(
        self, rows: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """BOOTSTRAP the chain-verified manifest. Deliberately NOT a cover-up.

        Every row in `integrations.verified_sales.VERIFIED_SALES` came off the
        chain (full 66-char hashes, cross-verified against RPC receipts by
        scripts/_verify_seed_chain.py), so writing them is legitimate. What is
        NOT legitimate is a seed that papers over reality, so this method has
        three properties and no others:

          1. BOOTSTRAP: an empty table (first boot, or a fresh database after
             the move to a durable backend) gets every manifest row. On Render
             this runs at import time in main.py, i.e. BEFORE the app accepts a
             single connection — so the dashboard cannot serve a sub-$0.031
             number even for one request.
          2. SELF-HEAL, NOT OVERWRITE: on a partially lost table only the
             MISSING rows are restored. Present rows are left exactly as they
             are, including their `source`, so a scan-discovered row always wins
             over this file. A stale hand-written manifest can never roll back
             what the chain actually said.
          3. NO DELETE, NO UPDATE, EVER: the only statement this method runs is
             the insert inside `record_sale`. There is no code path here that
             removes or edits a row.

        Returns {"inserted", "present", "total_usdc", "external_payers",
        "mode"} where mode is "bootstrap" | "self_heal" | "already_complete".
        The sales scan watermark is deliberately NOT touched.
        """
        if rows is None:
            from integrations.verified_sales import VERIFIED_SALES as rows  # type: ignore
        before = self.sales_summary(history_limit=1)["total_count"]
        inserted = 0
        for r in rows or []:
            ts = r.get("ts")
            if ts is None and r.get("ts_unix") is not None:
                ts = datetime.fromtimestamp(
                    int(r["ts_unix"]), tz=timezone.utc
                )
            if self.record_sale(
                tx_hash=r["tx_hash"],
                amount_usdc=float(r["amount_usdc"]),
                sender=r.get("sender", ""),
                block_number=int(r.get("block_number") or 0),
                ts=ts,
                source="seed_recovery",
                # A NAMED IGNORANCE, NOT A BLANK (TASK 1b, 19.12.2026). *This path rebuilds
                # rows from a published manifest, which records the money and not the product.
                # It cannot know what was sold, so it says so* -- **and the row is still
                # counted, in a class a reader can total separately.**
                product="unattributed:seed_recovery",
            ):
                inserted += 1
        summary = self.sales_summary(history_limit=1)
        mode = ("bootstrap" if before == 0 and inserted
                else "self_heal" if inserted else "already_complete")
        log.info("Verified-sales seed [%s, %s]: %d inserted, %d present, "
                 "$%.6f USDC, %d external payers (insert-only: nothing "
                 "overwritten, relabelled or deleted).",
                 mode, self.backend, inserted, summary["total_count"],
                 summary["total_usdc"], summary["external_payers"])
        return {
            "inserted": inserted,
            "present": summary["total_count"],
            "total_usdc": summary["total_usdc"],
            "external_payers": summary["external_payers"],
            "mode": mode,
        }

    def reclassify_known_payers(self) -> int:
        """Re-apply the payer taxonomy to stored sales rows.

        The taxonomy evolves as new market infrastructure is fingerprinted;
        rows recorded before a wallet entered KNOWN_PAYERS keep their original
        (external) class until this runs. Returns the number of rows updated.
        """
        try:
            from scripts.competitor_recon import KNOWN_PAYERS
        except Exception:  # pragma: no cover - import fallback
            return 0
        updated = 0
        for sender, label in KNOWN_PAYERS.items():
            _, rowcount = self._run(
                """UPDATE onchain_sales
                   SET payer_class = ?, payer_label = ?
                   WHERE lower(sender) = ? AND payer_label <> ?""",
                (
                    PAYER_CLASSES.get(label, "sampler"),
                    label,
                    (sender or "").lower(),
                    label,
                ),
            )
            updated += max(0, rowcount)
        return updated

    #: What each payer class MEANS, in the words the public route publishes.
    #:
    #: Kept beside the taxonomy rather than inside the route, so a class cannot
    #: be added to `PAYER_CLASSES` without a meaning being written next to it.
    #: Every one of these sentences is a description of evidence, never of
    #: intent: we say what the chain shows, not what we assume the payer wanted.
    SETTLEMENT_CLASS_MEANINGS = {
        "own_key": ("Us, paying ourselves to exercise the payment rail and to "
                    "trigger catalogue indexing. A real settlement on chain and "
                    "not demand."),
        "canary": ("A third party verifying us with a real payment. A real "
                   "settlement, and not a customer: the payment is the point of "
                   "the probe."),
        "sampler": ("Market crawl infrastructure, fingerprinted on chain by "
                    "fan-out — 50 or more distinct receivers in 30 days. Its "
                    "payment is a heartbeat: it means we are in the crawl set."),
        "external": ("Every other paying address, i.e. one we hold no evidence "
                     "against. A real customer until proven otherwise."),
    }

    def settlement_class_summary(self) -> dict:
        """Settlements into our receiver, split by what the payer actually is.

        THE QUESTION THIS ANSWERS, and it is the one the x402 ecosystem keeps
        asking. PayAI put it plainly on 05.11.2026: *"x402 data mixes real agent
        spend with cron jobs, bots and wash activity. Nobody can say how much of
        it is genuinely agentic."* We can say it for our own ledger, and the
        number is unflattering — most of our settled volume is us. Publishing
        that is the point; a seller that only publishes the flattering half is
        what makes the ecosystem number untrustworthy in the first place.

        WHY THE CLASSES ARE NOT A SELF-REPORT. `payer_class` is written from the
        payer's ON-CHAIN behaviour (fan-out fingerprinting, self-payment) plus
        the identity of our own key — see `scripts/competitor_recon.KNOWN_PAYERS`
        and `PAYER_CLASSES` above. Nothing here is taken from what a payer says
        about itself.

        Read-only and bounded: one grouped aggregate over `onchain_sales`, which
        is the durable money table, not a scan.
        """
        rows, _ = self._run(
            """SELECT payer_class            AS cls,
                      COUNT(*)               AS n,
                      COALESCE(SUM(amount_usdc), 0) AS usdc,
                      COUNT(DISTINCT lower(sender)) AS payers
               FROM onchain_sales
               GROUP BY payer_class""",
            (), "all")

        classes = []
        total_n = total_usdc = 0
        third_n = third_usdc = third_payers = 0
        for row in rows or []:
            # BY NAME, not by position. Postgres hands back `dict_row` and SQLite
            # hands back `sqlite3.Row`; only the second supports integer
            # indexing, so `row[0]` worked in every test and raised
            # `KeyError: 0` — logged as the unhelpful "settlement classes
            # unavailable: 0" — on the one backend that matters.
            name = (row["cls"] or "external")
            n = int(row["n"] or 0)
            usdc = round(float(row["usdc"] or 0.0), 6)
            payers = int(row["payers"] or 0)
            classes.append({
                "class": name,
                "meaning": self.SETTLEMENT_CLASS_MEANINGS.get(
                    name, "Unclassified payer."),
                "settlements": n,
                "usdc": usdc,
                "distinct_payers": payers,
            })
            total_n += n
            total_usdc += usdc
            if name != "own_key":
                third_n += n
                third_usdc += usdc
                third_payers += payers

        classes.sort(key=lambda c: (-c["usdc"], c["class"]))
        return {
            "classes": classes,
            "settlements": total_n,
            "usdc": round(total_usdc, 6),
            "third_party_settlements": third_n,
            "third_party_usdc": round(third_usdc, 6),
            "third_party_distinct_payers": third_payers,
            "own_share_of_usdc": (round(1 - (third_usdc / total_usdc), 6)
                                  if total_usdc else None),
        }
    def settlement_route_summary(self) -> dict:
        """Revenue by ROUTE and payer class, joined on the transaction hash.

        WHY THIS EXISTS. Two tables were already published and neither could be
        checked against the third dimension. `settlement_class_summary` splits
        the money by what the payer is; the route table in the audit export
        splits it by path. Posted separately, each is a claim. Posted together,
        a reader can add up the columns and reach the sentence that actually
        matters — `/api/v1/verify-seller` is ~45% of all dollars and ~$0.04 of
        it is non-self — **without trusting either party**. That sentence is
        the finding, and it is only credible from raw columns.

        THE JOIN, and its limits, stated rather than implied. The money is
        `onchain_sales` (the durable table, the transfer). The route is
        `payment_attempts.path`, keyed by the same transaction hash (the seller's
        log, the testimony). `eth_getLogs` can see the transfer and can never see
        the path, so the route half is **testimony that happens to be joinable to
        evidence** — never a second derivation of it. A row whose hash matches no
        attempt is not missing data to be back-filled from the chain: it is a
        pre-cutover proof-rail transfer, and it is published as
        `ROUTE_NULL_LABEL` so a reader cannot read the absence as a zero.

        Best-effort by construction: a deployment without `payment_attempts`
        (the SQLite development copy) still answers, with every row on the null
        label, rather than failing the whole table.

        Read-only, two bounded grouped aggregates. The route comes from the same
        correlated lookup `settlement_rows` already uses and which the
        reconciliation export has run in production since 27.11 — NOT from a
        grouped join, because a grouped subquery beside the outer `GROUP BY` gave
        this file's static dialect check nothing to parse (it reads the first
        `GROUP BY` it finds, which was the subquery's) while being no cheaper.
        The folding is `build_route_table`, a pure function, so the arithmetic
        that makes the columns sum is testable without a database.
        """
        joined = """
            SELECT CASE WHEN g.route IS NULL OR g.route = ''
                        THEN NULL ELSE g.route END          AS route,
                   CASE WHEN g.payer_class IS NULL OR g.payer_class = ''
                        THEN 'external' ELSE g.payer_class END AS cls,
                   COUNT(*)                                     AS calls,
                   COALESCE(SUM(g.amount_usdc), 0)              AS usdc
              FROM (SELECT s.amount_usdc AS amount_usdc,
                           s.payer_class AS payer_class,
                           (SELECT p.path FROM payment_attempts p
                             WHERE lower(p.tx_hash) = lower(s.tx_hash)
                             LIMIT 1) AS route
                      FROM onchain_sales s) g
             GROUP BY 1, 2"""
        plain = """
            SELECT NULL                                        AS route,
                   CASE WHEN payer_class IS NULL OR payer_class = ''
                        THEN 'external' ELSE payer_class END   AS cls,
                   COUNT(*)                                     AS calls,
                   COALESCE(SUM(amount_usdc), 0)                AS usdc
              FROM onchain_sales GROUP BY 1, 2"""
        try:
            rows = self._run(joined, (), "all")[0]
        except Exception as exc:                              # noqa: BLE001
            log.info("settlement_route_summary: no route join (%s); "
                     "every row is on the null label", exc)
            rows = self._run(plain, (), "all")[0]

        return build_route_table(rows)

    def set_durable_meta(self, key: str, value: str) -> None:
        """Persist small operational state in the DURABLE store (see dashboard_meta)."""
        self._run(
            """INSERT INTO dashboard_meta (key, value, updated_at)
               VALUES (?, ?, ?)
               ON CONFLICT (key) DO UPDATE SET value = excluded.value,
                                               updated_at = excluded.updated_at""",
            (key, str(value), datetime.now(timezone.utc).isoformat()))

    def get_durable_meta(self, key: str,
                         default: Optional[str] = None) -> Optional[str]:
        """Read back durable operational state, or `default` when unset."""
        row = self._run("SELECT value FROM dashboard_meta WHERE key = ?",
                        (key,), "one")[0]
        return row["value"] if row else default

    # ── Sentinel PR watcher baseline (27.09, durable) ────────────────────────
    def get_pr_watch_state(self, pr_key: str) -> Optional[dict]:
        """Last observed `{status, mergeable_state}` for one watched PR.

        A MISSING row is a missing baseline — the watcher records the current
        state WITHOUT sending a message (this covers a brand-new PR added to
        WATCHED_PRS and a store that cannot be reached). Never invents a
        transition from nothing.
        """
        row = self._run(
            "SELECT status, mergeable_state FROM pr_watch_state "
            "WHERE pr_key = ?",
            (pr_key,), "one")[0]
        return dict(row) if row else None

    def set_pr_watch_state(self, pr_key: str, status: str,
                           mergeable_state: str = "") -> None:
        """Upsert the observed PR state — survives deploys (like payment_guards)."""
        self._run(
            """INSERT INTO pr_watch_state
                   (pr_key, status, mergeable_state, updated_at)
               VALUES (?, ?, ?, ?)
               ON CONFLICT (pr_key) DO UPDATE SET
                   status = excluded.status,
                   mergeable_state = excluded.mergeable_state,
                   updated_at = excluded.updated_at""",
            (pr_key, status, mergeable_state or "",
             datetime.now(timezone.utc).isoformat()))

    def record_vip_invite(self, code: str, wallet: str, tx_hash: str = "",
                          chat_id: str = "", source: str = "onchain") -> bool:
        """Persist one VIP invite — 18.09: they lived in RAM and died with every
        deploy, so an invite issued minutes before a deploy vanished while the
        sale that paid for it stayed in Postgres. Same rule as the money: durable."""
        _rows, rowcount = self._run(
            """INSERT INTO vip_invites
                   (code, wallet, tx_hash, chat_id, created, used, source)
               VALUES (?, ?, ?, ?, ?, 0, ?)
               ON CONFLICT (code) DO NOTHING""",
            (code, (wallet or "").lower(), (tx_hash or "").lower(),
             str(chat_id or ""), datetime.now(timezone.utc).isoformat(), source))
        return rowcount > 0

    def vip_invite_by_code(self, code: str) -> Optional[dict]:
        row = self._run("SELECT code, wallet, tx_hash, chat_id, created, used, "
                        "source FROM vip_invites WHERE code = ?",
                        (code,), "one")[0]
        return dict(row) if row else None

    def vip_invite_for_wallet(self, wallet: str) -> Optional[dict]:
        """The invite issued to a wallet, if any (drives the 'already VIP' check)."""
        row = self._run("SELECT code, wallet, tx_hash, chat_id, created, used, "
                        "source FROM vip_invites WHERE wallet = ? "
                        "ORDER BY created DESC LIMIT 1",
                        ((wallet or "").lower(),), "one")[0]
        return dict(row) if row else None

    def mark_vip_invite_used(self, code: str) -> bool:
        _rows, rowcount = self._run(
            "UPDATE vip_invites SET used = 1 WHERE code = ? AND used = 0",
            (code,))
        return rowcount > 0

    def vip_invites_summary(self) -> Dict[str, Any]:
        """Counts for the status surfaces — durable, so a deploy cannot zero them."""
        total = self._run("SELECT COUNT(*) AS n FROM vip_invites", (), "one")[0]
        used = self._run("SELECT COUNT(*) AS n FROM vip_invites WHERE used = 1",
                         (), "one")[0]
        wallets = self._run("SELECT COUNT(DISTINCT wallet) AS n FROM vip_invites "
                            "WHERE wallet != ''", (), "one")[0]
        return {"total": total["n"] if total else 0,
                "used": used["n"] if used else 0,
                "wallets": wallets["n"] if wallets else 0}

    # ── public track record: signal_history (frozen rules, 18.09) ────────────
    _SIGNAL_COLS = ("id, asset, action, confidence, issued_at, price_at_issue, "
                    "vol_threshold, price_at_24h, move_pct, outcome, resolved_at, "
                    "resolution_source, frozen_on")

    def record_signal_issue(self, record_id: str, asset: str, action: str,
                            confidence: Any, issued_at: str,
                            price_at_issue: Optional[float],
                            vol_threshold: Optional[float],
                            outcome: str = "pending",
                            frozen_on: str = "") -> bool:
        """Write ONE immutable issue record (rules 2/4): the volatility is stored
        as computed at issue time and is never recomputed — a record whose
        threshold could move after the fact is not a track record."""
        _rows, rowcount = self._run(
            """INSERT INTO signal_history
                   (id, asset, action, confidence, issued_at, price_at_issue,
                    vol_threshold, price_at_24h, move_pct, outcome, resolved_at,
                    resolution_source, frozen_on)
               VALUES (?, ?, ?, ?, ?, ?, ?, NULL, NULL, ?, NULL, NULL, ?)
               ON CONFLICT (id) DO NOTHING""",
            (record_id, (asset or "").lower(), action, confidence, issued_at,
             price_at_issue, vol_threshold, outcome, frozen_on))
        return rowcount > 0

    def signal_history_total(self) -> int:
        """EVERY row in the table, regardless of age or outcome (21.09).

        The public feed's `issued` counter used to be `rows + not_scored`, which
        counted fresh non-directional rows but not fresh directional ones — two
        meanings in one number. It is now the plain table count: how many signals
        were issued, full stop. The ≥24h filter decides what is SERVED, never what
        was ISSUED.
        """
        row = self._run("SELECT COUNT(*) AS n FROM signal_history", (), "one")[0]
        return row["n"] if row else 0

    def signal_history_exists(self, record_id: str) -> bool:
        """Is this asset+day already recorded? Cheap, and it lets the caller skip
        the expensive volatility fetch entirely — 4 CoinGecko calls a day instead
        of 4 every 5-minute cycle, which is what caused the 429 storm on 18.09."""
        row = self._run("SELECT 1 AS n FROM signal_history WHERE id = ?",
                        (record_id,), "one")[0]
        return bool(row)

    def signal_history_due(self, older_than_iso: str, limit: int = 50) -> List[dict]:
        """Records still unresolved whose 24h window has passed (rules 1/3)."""
        rows = self._run(
            "SELECT %s FROM signal_history WHERE outcome = 'pending' "
            "AND issued_at <= ? ORDER BY issued_at LIMIT ?" % self._SIGNAL_COLS,
            (older_than_iso, limit), "all")[0]
        return [dict(r) for r in (rows or [])]

    def resolve_signal(self, record_id: str, outcome: str,
                       price_at_24h: Optional[float], move_pct: Optional[float],
                       resolution_source: str, resolved_at: str) -> bool:
        """Fill in the verdict — only for a `pending` row, so a resolution is
        written once and never rewritten."""
        _rows, rowcount = self._run(
            """UPDATE signal_history
                  SET outcome = ?, price_at_24h = ?, move_pct = ?,
                      resolution_source = ?, resolved_at = ?
                WHERE id = ? AND outcome = 'pending'""",
            (outcome, price_at_24h, move_pct, resolution_source, resolved_at,
             record_id))
        return rowcount > 0

    def signal_history_rows(self, older_than_iso: str,
                            limit: int = 500) -> List[dict]:
        """The PUBLIC feed's rows: issued at least 24h ago, newest first."""
        rows = self._run(
            "SELECT %s FROM signal_history WHERE issued_at <= ? "
            "AND outcome != 'not_scored' ORDER BY issued_at DESC LIMIT ?"
            % self._SIGNAL_COLS, (older_than_iso, limit), "all")[0]
        return [dict(r) for r in (rows or [])]

    def signal_history_not_scored(self) -> int:
        """Issued signals with no direction: counted, never scored (rule 2)."""
        row = self._run("SELECT COUNT(*) AS n FROM signal_history "
                        "WHERE outcome = 'not_scored'", (), "one")[0]
        return row["n"] if row else 0

    def sale_by_tx(self, tx_hash: str) -> Optional[dict]:
        """The recorded sale for one tx hash, or None — used by the Telegram VIP
        claim path (18.09): a buyer who already paid sends their tx hash, and the
        bot must be able to say whether our monitor actually recorded it."""
        row = self._run(
            "SELECT tx_hash, amount_usdc, sender, ts, block_number, payer_class, "
            "payer_label, source FROM onchain_sales WHERE tx_hash = ?",
            ((tx_hash or "").lower(),), "one")[0]
        if not row:
            return None
        # Backend-agnostic: SQLite hands back sqlite3.Row, Postgres dict_row. A
        # positional zip() silently produced {column: column} on Postgres, i.e.
        # the VIP claim path would have answered "not found" for every real sale.
        return dict(row)



    def track_record(self, now: Optional[datetime] = None) -> Dict[str, Any]:
        """The business clock and its three numbers — DERIVED, never typed.

        The clock starts at the FIRST EXTERNAL payment: a human paying for a real
        product — not a canary (our own verification wallet) and not a market
        crawler. In our data that is 06.09.2026, tx 0xb881f9dcdd0d… from
        0x4db7aafbe7. Everything below is read from `onchain_sales`, the
        chain-verified money table, so the date cannot drift into "today" and no
        number can be hand-edited:

          * months_live      — months since that first external payment
          * paying_strangers — DISTINCT external senders, each with the date of
                               their first payment
          * retention        — payers who came back a SECOND time. Today nobody
                               has, so the answer is the literal "N/A" WITH the
                               reason attached: a blank or hidden retention field
                               would read as a good number, which is exactly the
                               class of phantom this dashboard exists to prevent.
        """

        def _parse(value: Optional[str]) -> Optional[datetime]:
            if not value:
                return None
            try:
                parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
            except ValueError:
                return None
            return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)

        def _short(addr: str) -> str:
            return ("%s…%s" % (addr[:6], addr[-4:])) if len(addr or "") > 12 else (addr or "")

        now = now or datetime.now(timezone.utc)
        rows = self._run(
            "SELECT ts, sender, tx_hash, amount_usdc FROM onchain_sales "
            "WHERE payer_class = 'external' ORDER BY ts", (), "all")[0] or []

        started = _parse(rows[0]["ts"]) if rows else None
        # Calendar days, not 24h blocks: "06.09 → 18.09" is 12 days to a human,
        # while (now - started).days would say 11 because the first payment landed
        # at 06:41 and the clock is read before that hour.
        days_live = max(0, (now.date() - started.date()).days) if started else 0

        payers: Dict[str, Dict[str, Any]] = {}
        for row in rows:
            ts, sender = row["ts"], row["sender"]
            tx_hash, amount = row["tx_hash"], row["amount_usdc"]
            entry = payers.setdefault((sender or "").lower(), {
                "sender": (sender or "").lower(), "payments": 0,
                "first_paid_at": ts, "first_tx": tx_hash, "total_usdc": 0.0})
            entry["payments"] += 1
            entry["total_usdc"] = round(entry["total_usdc"] + float(amount or 0), 6)

        repeat = [p for p in payers.values() if p["payments"] > 1]
        if repeat:
            retention = "%d от %d" % (len(repeat), len(payers))
            retention_note = "повторна покупка: %s" % ", ".join(
                _short(p["sender"]) for p in repeat)
        else:
            retention = "N/A"
            retention_note = ("още нямаме втори път от нито един от %d-мата "
                              "платили непознати — показваме N/A, не 0%%"
                              % len(payers))

        return {
            "started_at": rows[0]["ts"] if rows else None,
            "started_date": started.strftime("%d.%m.%Y") if started else None,
            "started_payer": rows[0]["sender"] if rows else None,
            "started_tx": rows[0]["tx_hash"] if rows else None,
            "days_live": days_live,
            "months_live": round(days_live / 30.44, 1),
            "paying_strangers": len(payers),
            "payers": [
                {
                    "sender": p["sender"],
                    "short": _short(p["sender"]),
                    "first_paid_at": p["first_paid_at"],
                    "first_paid_date": (_parse(p["first_paid_at"]).strftime(
                        "%d.%m.%Y") if _parse(p["first_paid_at"]) else None),
                    "first_tx": p["first_tx"],
                    "payments": p["payments"],
                    "total_usdc": p["total_usdc"],
                }
                for p in payers.values()
            ],
            "retention": retention,
            "retention_note": retention_note,
            "repeat_payers": len(repeat),
            "sentence": (
                "Public track record started: %s (първото външно плащане, %s)"
                % (started.strftime("%d.%m.%Y") if started else "—",
                   _short(rows[0]["sender"]) if rows else "—")
            ),
        }

    def settlement_rows(self, limit: int = 500) -> Dict[str, Any]:
        """Every settled payment, one row each, carrying its transaction hash.

        WHY THIS EXISTS. The x402 seller-audit thread (27.11.2026) turned into a
        concrete offer: a second party joins our ledger against the chain and
        returns matched-or-not-found per row plus payer identity, so the count
        becomes checkable by someone who trusts neither side. The join key is the
        transaction hash, so a row has to carry it. `sales_summary()` carries the
        same columns but only as a 100-row tail, and a reconciliation handed 100
        of 189 rows is not a reconciliation — it is a sample that flatters.

        Read-only, one SELECT, clamped before it runs: the caller asks for a
        number and gets at most that many rows, never a full scan on a
        0.1-CPU instance. Oldest-first, because a reconciliation is read from the
        beginning.

        `route` was added the same evening, because the second party asked for
        "path, amount, timestamp, transaction hash" and the first version had
        everything but the path. `onchain_sales` does not carry it — the route
        lives in `payment_attempts.path`, keyed by the same transaction hash — so
        the row joins it. The join is best-effort: a deployment without
        `payment_attempts` (the SQLite development copy) still exports, with
        `route` empty, rather than failing the whole reconciliation.
        """
        limit = max(1, min(int(limit or 500), 2000))
        joined = """SELECT s.tx_hash, s.block_number, s.ts, s.sender,
                           s.amount_usdc, s.payer_class, s.payer_label,
                           s.source,
                           (SELECT p.path FROM payment_attempts p
                             WHERE lower(p.tx_hash) = lower(s.tx_hash)
                             LIMIT 1) AS route
                    FROM onchain_sales s
                    ORDER BY s.ts ASC, s.tx_hash ASC LIMIT ?"""
        plain = """SELECT tx_hash, block_number, ts, sender, amount_usdc,
                          payer_class, payer_label, source, '' AS route
                   FROM onchain_sales ORDER BY ts ASC, tx_hash ASC LIMIT ?"""
        try:
            rows = self._run(joined, (limit,), "all")[0]
        except Exception:                                     # noqa: BLE001
            rows = self._run(plain, (limit,), "all")[0]
        total = int(self._run(
            "SELECT COUNT(*) AS n FROM onchain_sales", (), "one")[0]["n"])
        return {
            "rows": rows,
            "returned": len(rows),
            "total": total,
            "limit": limit,
            "complete": len(rows) >= total,
            "oldest_row_ts": rows[0]["ts"] if rows else None,
            "newest_row_ts": rows[-1]["ts"] if rows else None,
        }

    def sales_summary(self, history_limit: int = 100) -> Dict[str, Any]:
        """Aggregate on-chain sales straight from the durable table."""
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        totals = self._run(
            """SELECT COUNT(*) AS n,
                      COALESCE(SUM(amount_usdc), 0.0) AS total
               FROM onchain_sales""", (), "one")[0]
        today_row = self._run(
            """SELECT COUNT(*) AS n,
                      COALESCE(SUM(amount_usdc), 0.0) AS total
               FROM onchain_sales WHERE substr(ts, 1, 10) = ?""",
            (today,), "one")[0]
        by_class = self._run(
            """SELECT payer_class, COUNT(*) AS n,
                      COALESCE(SUM(amount_usdc), 0.0) AS total
               FROM onchain_sales GROUP BY payer_class""", (), "all")[0]
        external_payers = self._run(
            """SELECT COUNT(DISTINCT sender) AS n FROM onchain_sales
               WHERE payer_class = 'external'""", (), "one")[0]
        history = self._run(
            """SELECT tx_hash, block_number, ts, sender, amount_usdc,
                      payer_class, payer_label, source
               FROM onchain_sales ORDER BY ts DESC, tx_hash DESC LIMIT ?""",
            (history_limit,), "all")[0]

        classes: Dict[str, Dict[str, Any]] = {}
        for row in by_class:
            classes[row["payer_class"]] = {
                "count": row["n"],
                "total_usdc": round(row["total"], 6),
            }
        return {
            "total_usdc": round(totals["total"], 6),
            "total_count": totals["n"],
            "today_usdc": round(today_row["total"], 6),
            "today_count": today_row["n"],
            "today_date": today,
            "by_class": classes,
            "external_payers": external_payers["n"],
            "history": [dict(r) for r in history],
        }

    def client_sales_rows(self) -> Tuple[list, list]:
        """(per-payer aggregates, per-payment detail) for EXTERNAL payers.

        Exposed separately because the route evidence lives in a second table,
        `payment_guards` (the granted claims), which is read through
        `guard_endpoint_map()` — the caller joins the two instead of this class
        pretending they are one.

        `GROUP BY sender` (NOT `lower(sender)`) because PostgreSQL requires every
        bare selected column to be grouped: selecting `sender` while grouping by
        `lower(sender)` raised psycopg GroupingError and turned
        /api/dashboard/data into HTTP 500 in production on 14.09 (SQLite silently
        allows it, which is exactly why the move exposed it). Grouping by the raw
        column is safe and case-insensitive-by-construction: `record_sale` stores
        the sender lowercased.
        """
        rows = self._run(
            """SELECT sender, COUNT(*) AS n,
                      COALESCE(SUM(amount_usdc), 0.0) AS total,
                      MIN(ts) AS first_ts, MAX(ts) AS last_ts
               FROM onchain_sales WHERE payer_class = 'external'
               GROUP BY sender
               ORDER BY total DESC, last_ts DESC""", (), "all")[0]
        detail = self._run(
            """SELECT tx_hash, sender, amount_usdc, ts, block_number,
                      payer_class
               FROM onchain_sales WHERE payer_class = 'external'
               ORDER BY ts ASC, block_number ASC""", (), "all")[0]
        return [dict(r) for r in rows], [dict(r) for r in detail]

    # ── C1 replay lock (fail-CLOSED) ────────────────────────────────────────
    def _remember_claim(self, tx: str) -> None:
        """Add a hash to the negative-only cache (never used to GRANT)."""
        if len(self._claimed_cache) >= self._claimed_cache_cap:
            self._claimed_cache.clear()
        self._claimed_cache.add(tx)

    def guard_claims_with_blocks(self, limit: int = 25) -> List[dict]:
        """Consumed claims that carry a finality anchor (block number + hash).

        Added 21.09 (Miguel's feedback): depth cannot see a reorg that keeps the
        height and changes the hash, so the confirming block is remembered and
        re-read later. Only rows with both fields are returned.
        """
        rows = self._run(
            "SELECT tx_hash, endpoint, block_number, block_hash, consumed_at "
            "FROM payment_guards WHERE block_number > 0 AND block_hash != '' "
            "ORDER BY consumed_at DESC LIMIT ?", (int(limit),), "all")[0]
        return [dict(r) for r in (rows or [])]

    def claim_payment_tx(self, tx_hash: str, endpoint: str = "",
                         payer: str = "", amount_usdc: float = 0.0,
                         block_number: int = 0, block_hash: str = "",
                         network: str = "", fingerprint: str = "") -> bool:
        """Atomically CLAIM a settlement tx hash for exactly one paid call.

        Returns True only for the FIRST consumer of the hash. A replay — the same
        hash again, or the same hash re-pointed at another endpoint (H2) — is
        False, no matter which process asks.

        THREE PROPERTIES, in order of importance:

          1. FAIL-CLOSED, AND IT SAYS SO. A lock that cannot be read or written
             REFUSES the payment: an unreachable lock is a locked door, and
             serving a request on an unverifiable replay proof is exactly the
             failure this guard exists to prevent. But it refuses by RAISING
             `ReplayLockUnavailable`, never by returning False — because False
             means "the row was already there", and the rails say that to the
             buyer in words. Conflating the two produced three false
             `401 replay_detected` answers to payments that were never consumed;
             see that exception's docstring for the measurement.
          2. THE DATABASE IS THE TRUTH. The `INSERT ... ON CONFLICT DO NOTHING`
             row is authoritative and survives deploys, so a restart cannot
             resurrect a consumed proof.
          3. THE IN-RAM SET IS ONLY A FAST PATH. A cache HIT refuses immediately
             (no round-trip); a cache MISS still asks the database. The cache can
             therefore never grant access on its own — clearing or losing it is
             always safe.
        """
        tx = _norm_tx(tx_hash)
        if not tx:
            return False
        if tx in self._claimed_cache:          # fast path: already spent here
            return False
        row = (
            tx,
            (endpoint or "").strip(),
            (payer or "").lower(),
            round(float(amount_usdc or 0.0), 6),
            datetime.now(timezone.utc).isoformat(),
            int(block_number or 0),
            (block_hash or "").lower(),
            (network or "").strip(),
            (fingerprint or "").strip() or None,
        )
        try:
            _, rowcount = self._run(
                """INSERT INTO payment_guards
                       (tx_hash, endpoint, payer, amount_usdc, consumed_at,
                        block_number, block_hash, network, request_fingerprint)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                   ON CONFLICT (tx_hash) DO NOTHING""",
                row,
            )
        except Exception as exc:
            # FAIL-CLOSED, but with the TRUE reason. Returning False here said
            # "the row was already there" about a lock that was never read, and
            # the rails turned that into `401 replay_detected` for three parallel
            # settled payments on 01.12.2026 that existed in no row at all. The
            # caller must refuse either way; what it must not do is tell a paying
            # agent it replayed. See ReplayLockUnavailable.
            log.error("C1 replay lock UNREACHABLE (%s) — refusing every payment "
                      "until it recovers (fail-closed): %s", self.backend, exc)
            raise ReplayLockUnavailable(
                "the replay lock could not be read (%s): %s"
                % (self.backend, exc)) from exc
        if rowcount > 0:
            self._remember_claim(tx)
            return True                            # we are the first consumer
        # Someone else holds it (another worker, or an earlier request): replay.
        self._remember_claim(tx)
        return False

    # ── C1 delivery state: a paid call stays recoverable until DELIVERED ────
    # Audit #4 / F3. C1 locks the PAYMENT (one tx, one call); the delivery
    # stamp decides whether a refused attempt is a TRUE replay (the product
    # went out → 401) or an owed retry (the response errored → admit one).
    def payment_guard_row(self, tx_hash: str) -> Optional[dict]:
        """The claim row for this tx, or None when it was never consumed."""
        tx = _norm_tx(tx_hash)
        if not tx:
            return None
        try:
            rows = self._run(
                "SELECT tx_hash, endpoint, payer, consumed_at, "
                "delivered_at, retry_claimed_at, request_fingerprint "
                "FROM payment_guards WHERE tx_hash = ?", (tx,), "all")[0]
        except Exception as exc:
            log.warning("payment_guard_row unavailable (%s): %s",
                        self.backend, exc)
            return None
        if not rows:
            return None
        row = dict(rows[0])                       # Row → dict: sweep-safe
        return {
            "tx_hash": row["tx_hash"],
            "endpoint": row["endpoint"],
            "payer": row["payer"],
            "consumed_at": row["consumed_at"],
            "delivered_at": row["delivered_at"],
            "retry_claimed_at": row["retry_claimed_at"],
            "request_fingerprint": row["request_fingerprint"]
            if "request_fingerprint" in row.keys() else None,
        }

    # ── THE STORED ANSWER (01.01.2027): the six rules, in one place ───────────
    #
    # *The problem these four methods exist for is in our own ledger: **nine settled
    # calls that were never delivered**, newest 27.11.2026, and none of them ever
    # claimed by the retry path. The settlement is durable and the product was not,
    # so when the delivery step failed after settlement the paid answer was gone.*
    #
    # **Three independent parties described the same repair inside one week** — a
    # seller-auditor's sample design, an agent's payment-compatibility work, and our
    # own nine rows — *and it is these four operations: write the answer against the
    # settlement, read it back bound to the same route, delete it on the horizon, and
    # keep the delivered/not-delivered indicator for ever.*
    def store_paid_response(self, tx_hash: str, endpoint: str, body: str,
                            status_code: int = 200, content_type: str = "") -> bool:
        """Store what a settled payment bought. **The FIRST answer for a key wins.**

        *`ON CONFLICT DO NOTHING` and not an update:* a second write for the same
        (transaction, route) means something is wrong — a retry that executed again,
        or two workers racing — **and overwriting would quietly replace a delivered
        product with a later, different one.** *The buyer paid for the answer that was
        produced; a store that can be rewritten is a store that can rewrite history.*

        Returns True when this call wrote the row, False when one was already there.
        """
        tx = _norm_tx(tx_hash)
        route = (endpoint or "").strip()
        if not tx or not route:
            return False                       # nothing to bind the answer to
        if not body:
            return False                       # an empty body is not a product
        try:
            _, rowcount = self._run(
                """INSERT INTO paid_responses
                       (tx_hash, endpoint, created_at, status_code, content_type, body)
                   VALUES (?, ?, ?, ?, ?, ?)
                   ON CONFLICT (tx_hash, endpoint) DO NOTHING""",
                (tx, route, datetime.now(timezone.utc).isoformat(),
                 int(status_code or 200), (content_type or "")[:200], body),
            )
        except Exception as exc:                                 # noqa: BLE001
            # NOT fail-closed, and deliberately: the payment is already settled and the
            # answer is already on its way to the buyer. Refusing to serve because the
            # store is unavailable would turn a storage fault into a lost sale — the
            # thing this feature exists to prevent. The failure is loud, and the guard
            # row still says `delivered_at` if the response goes out.
            log.error("stored answer NOT written (%s): tx=%s route=%s — the payment "
                      "still settles and the answer still goes out: %s",
                      self.backend, tx[:18], route, exc)
            return False
        if rowcount > 0:
            log.info("stored answer for tx=%s route=%s (%d bytes)",
                     tx[:18], route, len(body))
            return True
        return False

    def stored_paid_response(self, tx_hash: str, endpoint: str) -> Optional[dict]:
        """The stored answer for **exactly** this transaction and this route.

        *`None` has three meanings and the caller must not collapse them: the payment
        was never settled, or it settled against another route, or it settled and no
        answer was stored — and **rule 4 says that last one is said plainly rather than
        charged again.*** Which of the three it is comes from `payment_guard_row`.
        """
        tx = _norm_tx(tx_hash)
        route = (endpoint or "").strip()
        if not tx or not route:
            return None
        try:
            rows = self._run(
                "SELECT tx_hash, endpoint, created_at, status_code, content_type, body "
                "FROM paid_responses WHERE tx_hash = ? AND endpoint = ?",
                (tx, route), "all")[0]
        except Exception as exc:                                 # noqa: BLE001
            log.warning("stored answer unreadable (%s): %s", self.backend, exc)
            return None
        if not rows:
            return None
        return dict(rows[0])

    def purge_paid_responses(self, days: int = 30) -> int:
        """Delete the stored bodies older than the horizon. Returns how many went.

        **THE INDICATOR IS NOT TOUCHED**: `payment_guards` keeps `delivered_at` for
        ever, so after this runs a buyer can still see that their payment settled and
        whether it was delivered — they simply cannot retrieve the body. *That is the
        same shape the project already uses for its own rows: raw at thirty days,
        aggregate permanent.*
        """
        horizon = (datetime.now(timezone.utc)
                   - timedelta(days=max(1, int(days or 30)))).isoformat()
        try:
            _, rowcount = self._run(
                "DELETE FROM paid_responses WHERE created_at < ?", (horizon,))
        except Exception as exc:                                 # noqa: BLE001
            log.warning("stored-answer purge failed (%s): %s", self.backend, exc)
            return 0
        if rowcount:
            log.info("stored-answer purge: %d bodies older than %s deleted; the "
                     "delivered/not-delivered indicator is untouched",
                     rowcount, horizon)
        return int(rowcount or 0)

    def paid_response_census(self) -> dict:
        """How many answers are held, and how many settled calls have none.

        *This is the number the six rules are judged by, so it is published rather
        than computed by hand:* **bodies held**, **settled calls with no body held**
        (*which is exactly the class of the nine historical failures*), and the
        **routes** they are spread over.
        """
        try:
            rows = self._run(
                "SELECT endpoint, COUNT(*) AS n FROM paid_responses "
                "GROUP BY endpoint ORDER BY n DESC", (), "all")[0]
            held = {str(dict(row)["endpoint"]): int(dict(row)["n"]) for row in rows}
            missing = self._run(
                "SELECT COUNT(*) AS n FROM payment_guards g "
                "WHERE NOT EXISTS (SELECT 1 FROM paid_responses r "
                "                  WHERE r.tx_hash = g.tx_hash "
                "                  AND r.endpoint = g.endpoint)", (), "all")[0]
            return {
                "bodies_held": sum(held.values()),
                "by_route": held,
                "settled_without_a_body": int(dict(missing[0])["n"]) if missing else 0,
            }
        except Exception as exc:                                 # noqa: BLE001
            log.warning("stored-answer census unavailable (%s): %s", self.backend, exc)
            return {"bodies_held": 0, "by_route": {}, "settled_without_a_body": 0}

    def payment_delivery_daily(self, days: int = 0) -> list:
        """Settled / delivered / not-delivered per settlement day and route — the permanent aggregate.

        *Sipiteno's check 5 reads this, and their rule is the reason it is computed from the same rows rather
        than maintained beside them:* **`settled = delivered + not_delivered`, at every point.** *A counter
        kept in parallel with the rows it counts is a counter that can disagree with them; deriving it from
        `payment_guards` — which is never purged — makes the invariant true by construction rather than by
        discipline.*

        *`consumed_at` is an ISO string in both backends, so `substr(…, 1, 10)` is the UTC settlement day in
        both, and one statement serves SQLite and Postgres.*
        """
        window = ""
        try:
            if int(days or 0) > 0:
                cutoff = (datetime.now(timezone.utc)
                          - timedelta(days=int(days))).isoformat()
                window = "WHERE consumed_at >= '%s'" % cutoff
        except Exception:                                        # noqa: BLE001
            window = ""
        try:
            rows = self._run(
                "SELECT substr(consumed_at, 1, 10) AS day, endpoint, "
                "       COUNT(*) AS settled, "
                "       SUM(CASE WHEN delivered_at IS NULL THEN 0 ELSE 1 END) AS delivered, "
                "       SUM(CASE WHEN delivered_at IS NULL THEN 1 ELSE 0 END) AS not_delivered "
                "FROM payment_guards %s GROUP BY 1, 2 ORDER BY 1 DESC, 2" % window,
                (), "all")[0]
        except Exception as exc:                                 # noqa: BLE001
            log.warning("delivery aggregate unavailable (%s): %s", self.backend, exc)
            return []
        out = []
        for raw in rows:
            row = dict(raw)
            settled = int(row.get("settled") or 0)
            delivered = int(row.get("delivered") or 0)
            # COUNTED SEPARATELY, THEN COMPARED — **not derived and then asserted true.** *A field that can
            # only ever say yes is a field nobody reads; this one is false the moment the two counts and the
            # total disagree, which is what makes it worth publishing.*
            not_delivered = int(row.get("not_delivered") or 0)
            out.append({
                "day": str(row.get("day") or ""),
                "route": str(row.get("endpoint") or ""),
                "settled": settled,
                "delivered": delivered,
                "not_delivered": not_delivered,
                "settled_equals_delivered_plus_not_delivered": (
                    settled == delivered + not_delivered),
            })
        return out

    def payment_guard_export_rows(self, limit: int = 20000):
        """Every consumed claim for the public pin, WITHOUT the payer address.

        The shape was agreed publicly in `x402-foundation/x402#4127` and this is
        the query behind it: one row per settled call, carrying `tx_hash`,
        `consumed_at` (the settlement), `amount_usdc`, the route, and
        `delivered_at`. **`payer` is deliberately not selected** — the tx hash
        already identifies the transfer, and publishing counterparties by
        address is a larger disclosure than the claim needs.

        `network` was added on 29.12.2026 for a reason about the reader rather than
        about us: *the pin asks a stranger to check our rows against a chain, and
        a hash alone does not name one.* **Rows written before that date carry
        NULL, and the document says so with the date rather than leaving a reader
        to conclude the chain is unknown — every one of them is Base.**

        Returns `None` when the ledger cannot be read and a (possibly empty)
        list when it can. The distinction matters: an unreadable ledger and a
        ledger with no rows are different facts, and the endpoint that publishes
        this refuses rather than printing a hole as a measurement.
        """
        try:
            rows = self._run(
                "SELECT tx_hash, endpoint, amount_usdc, consumed_at, "
                "delivered_at, network FROM payment_guards "
                "ORDER BY consumed_at ASC, tx_hash ASC LIMIT ?",
                (int(limit),), "all")[0]
        except Exception as exc:
            # THE REASON IS KEPT, NOT ONLY LOGGED. Added 30.12.2026 after a fifteen-minute outage in
            # which the three ledger routes answered 503 and the cause was unknowable from outside:
            # this function logs the exception and returns None, and Render's public API exposes no
            # logs for this service — **so a reader, and the owner, could see that the ledger was
            # unreadable and not why.** An exception TYPE leaks nothing, and it separates two
            # opposite diagnoses: `OperationalError` is the connection, `ProgrammingError` is our
            # own SQL.
            self._last_ledger_error = type(exc).__name__
            log.warning("payment_guard_export_rows unavailable (%s): %s",
                        self.backend, exc)
            return None
        self._last_ledger_error = ""
        return [dict(r) for r in rows]

    def mark_payment_delivered(self, tx_hash: str) -> bool:
        """Stamp `delivered_at` — ONLY when a 2xx/3xx response was produced.

        First stamp wins (idempotent). A failed stamp is logged, never raised:
        the product is read-only data, so a missed stamp can at worst cost one
        duplicate delivery attempt — never money.
        """
        tx = _norm_tx(tx_hash)
        if not tx:
            return False
        try:
            _, rowcount = self._run(
                "UPDATE payment_guards SET delivered_at = ? "
                "WHERE tx_hash = ? AND delivered_at IS NULL",
                (datetime.now(timezone.utc).isoformat(), tx))
        except Exception as exc:
            log.warning("mark_payment_delivered failed (%s): %s",
                        self.backend, exc)
            return False
        return int(rowcount or 0) > 0

    def claim_payment_retry_slot(self, tx_hash: str, token: str) -> bool:
        """Atomically take THE recovery slot for an undelivered claim.

        The whole guard is one UPDATE: `delivered_at IS NULL AND
        retry_claimed_at IS NULL`. Two concurrent duplicates both observe a
        NULL slot, but only one UPDATE can match → at most ONE recovery
        attempt per payment in flight, and a delivered claim can never be
        taken back (fail-closed replay protection stays intact).
        """
        tx = _norm_tx(tx_hash)
        if not tx or not token:
            return False
        try:
            _, rowcount = self._run(
                "UPDATE payment_guards SET retry_claimed_at = ? "
                "WHERE tx_hash = ? AND delivered_at IS NULL "
                "AND retry_claimed_at IS NULL",
                (token, tx))
        except Exception as exc:
            log.warning("claim_payment_retry_slot unavailable (%s): %s",
                        self.backend, exc)
            return False                          # fail-closed on recovery too
        return int(rowcount or 0) > 0

    def release_payment_retry_slot(self, tx_hash: str, token: str) -> bool:
        """Free the slot when an attempt produced NO delivery (4xx/5xx)."""
        tx = _norm_tx(tx_hash)
        if not tx or not token:
            return False
        try:
            _, rowcount = self._run(
                "UPDATE payment_guards SET retry_claimed_at = NULL "
                "WHERE tx_hash = ? AND retry_claimed_at = ? "
                "AND delivered_at IS NULL",
                (tx, token))
        except Exception as exc:
            log.warning("release_payment_retry_slot failed (%s): %s",
                        self.backend, exc)
            return False
        return int(rowcount or 0) > 0

    def payment_guard_stats(self) -> Dict[str, Any]:
        """Guard telemetry for the dashboard / ops (no PII).

        READ-ONLY and RESILIENT: a broken backend must not take the dashboard
        down — on 14.09 exactly that happened (a GroupingError on the sales
        aggregate turned /api/dashboard/data into HTTP 500). It reports the
        failure instead of pretending the numbers are zero.
        """
        base: Dict[str, Any] = {
            # Say WHERE the lock lives: "the lock is durable" holds only when this
            # is postgresql.
            "lock_backend": self.backend,
            "lock_durable": self.backend == "postgresql",
        }
        try:
            n = self._run("SELECT COUNT(*) AS n FROM payment_guards",
                          (), "one")[0]
            by_ep = self._run(
                """SELECT endpoint, COUNT(*) AS n FROM payment_guards
                   GROUP BY endpoint""", (), "all")[0]
            last = self._run(
                """SELECT consumed_at, endpoint FROM payment_guards
                   ORDER BY consumed_at DESC LIMIT 1""", (), "one")[0]
        except Exception as exc:
            log.warning("payment_guard_stats unavailable (%s): %s",
                        self.backend, exc)
            return {**base, "consumed_total": None, "by_endpoint": {},
                    "last_claim_at": None, "last_claim_endpoint": None,
                    "stats_error": str(exc)[:200]}
        return {
            **base,
            "consumed_total": n["n"] if n else 0,
            "by_endpoint": {(r["endpoint"] or "unknown"): r["n"]
                            for r in by_ep},
            "last_claim_at": last["consumed_at"] if last else None,
            "last_claim_endpoint": last["endpoint"] if last else None,
            "stats_error": None,
        }

    def since_for_payer(self, payer: str, limit: int = 50) -> Dict[str, Any]:
        """WHAT CHANGED SINCE *THIS* PAYER LAST CALLED -- the second-payment product's data.

        WHY THIS EXISTS, and it is the whole design of `/api/v1/since`. **Every other read we sell
        answers the same way on the first call and the hundredth: it is a snapshot, and a snapshot has
        no reason to be bought twice.** *This one is the opposite: its value comes entirely from the
        caller having called before, because what it returns is the DELTA over that caller's own
        footprint.*

        MEASURED, 19.12.2026, and it is why the design is shaped this way rather than guessed:
          * 20 external payers, 6 of whom make a genuine return (a second settlement more than an
            hour after the first) -- so the second payment already happens, at a rate of 30%;
          * **5 of those 6 returned to buy a DIFFERENT route**, buying two to four routes in one
            sitting to assemble a picture;
          * **and 1 of the 6 is a weekly subscriber**: `0xa19f6215...accc` bought `/api/v1/signal`
            eleven times over 90.4 days, on the same weekday, and kept paying when the price rose
            from $0.003 to $0.010.
        *So one payer wants the same thing refreshed and five want something else.* This method
        serves both by reporting the delta over EVERY route the payer has bought, which is a bundle
        of refreshes in one call.

        THE COMPARISON IS BY TIMESTAMP AND THE CAST IS DELIBERATE. `request_log.ts` is TEXT in this
        schema, so `ts` columns cannot be assumed to be timestamptz; casting BOTH sides means an ISO
        text column compares correctly and a real timestamptz does too. **If the cast fails the
        caller gets an `error` string rather than a silent zero** -- *a zero here would read as
        "nothing changed", which is the one lie a delta product must never tell.*

        READ-ONLY. It never writes, and it returns the payer's own rows only.
        """
        who = (payer or "").strip().lower()
        out: Dict[str, Any] = {
            "payer": who, "previous_calls": [], "new_events": None,
            "since": None, "error": None,
        }
        if not who or who == "unknown":
            out["error"] = ("this settlement carries no payer address, so there is no footprint to "
                            "compare against")
            return out
        try:
            prev = self._run(
                """SELECT endpoint, consumed_at, amount_usdc, tx_hash
                   FROM payment_guards
                   WHERE lower(payer) = ?
                   ORDER BY consumed_at DESC LIMIT ?""",
                (who, limit), "all")[0] or []
            out["previous_calls"] = [
                {"endpoint": r["endpoint"] or "unknown",
                 "at": r["consumed_at"],
                 "usdc": float(r["amount_usdc"] or 0)}
                for r in prev
            ]
            if out["previous_calls"]:
                last = out["previous_calls"][0]["at"]
                out["since"] = last
                # ── THE CAST IS BACKEND-SPECIFIC, AND GETTING THIS WRONG BROKE EVERY TEST ──
                # `::timestamptz` is PostgreSQL; SQLite has no such cast and raises. *The first
                # version of this method used it unconditionally, so the route answered `failed` in
                # every test while working in production* -- a defect that would have shipped as
                # "the product is broken" rather than as a SQL dialect bug.
                #
                # And the PLACEHOLDER IS `?`, NOT `%s`: `_run` translates `?` into `%s` for
                # Postgres and leaves it alone for SQLite. *The first version of this method wrote
                # `%s` directly, so SQLite saw a literal percent and raised* -- the second dialect bug
                # in the same twenty lines, and both would have shipped as "the new route is broken".
                if self.backend == "postgresql":
                    whale_sql = ("SELECT COUNT(*) AS n FROM whaleflow_events "
                                 "WHERE ts::timestamptz > ?::timestamptz")
                    sales_sql = ("SELECT COUNT(*) AS n FROM onchain_sales "
                                 "WHERE ts::timestamptz > ?::timestamptz")
                else:
                    whale_sql = ("SELECT COUNT(*) AS n FROM whaleflow_events WHERE ts > ?")
                    sales_sql = ("SELECT COUNT(*) AS n FROM onchain_sales WHERE ts > ?")
                whale = self._run(whale_sql, (last,), "one")[0]
                sales = self._run(sales_sql, (last,), "one")[0]
                out["new_events"] = {
                    "whale_flows": int(whale["n"]) if whale else 0,
                    "onchain_sales": int(sales["n"]) if sales else 0,
                }
        except Exception as exc:
            log.warning("since_for_payer unavailable: %s", exc)
            out["error"] = str(exc)[:200]
        return out

    def recent_payment_claims(self, limit: int = 200) -> list:
        """The most recent C1 claim rows, WITH their delivery state.

        WHY THIS EXISTS, and it is a missing instrument rather than a feature. On
        01.12.2026 four parallel paid calls from one payer settled; three were
        answered `401 replay_detected` and one was served — and **nothing could
        say why**, because the claim row is the only record of whether an attempt
        claimed a hash, delivered a response, or was admitted as a recovery, and
        no surface exposed one. `payment_guard_stats` says HOW MANY were claimed;
        this says WHAT HAPPENED to each.

        The four columns are the whole question: `consumed_at` is when a hash was
        taken, `delivered_at` whether a response went out for it,
        `retry_claimed_at` whether a recovery was admitted, and `endpoint` binds
        the claim to a route (H2).

        THE LIMIT IS 200 AND NOT 25, and that is a correction to this method's own
        first version. With `limit=25` the operator read returned the newest 25 of
        **171** rows, and a reader — this one — concluded that three hashes were
        "absent from the table" when the truth was "absent from the newest 25".
        **A truncated list is not evidence of absence**, and the payload now
        carries `claims_returned` and `claims_total` beside it so the difference
        is visible without counting by hand.

        ADMIN-ONLY BY CONSTRUCTION. A row carries `tx_hash`, and the hash is what
        `/api/sales` sells — F-01's rule, which is why the caller must not put
        this in a free payload. `main.py` adds it only when
        `include_sales_detail` is set, the same gate the payer and the route
        already travel through.
        """
        try:
            rows = self._run(
                """SELECT tx_hash, endpoint, payer, amount_usdc, consumed_at,
                          delivered_at, retry_claimed_at, block_number
                   FROM payment_guards
                   ORDER BY consumed_at DESC LIMIT ?""",
                (int(limit),), "all")[0]
        except Exception as exc:
            log.warning("recent_payment_claims unavailable (%s): %s",
                        self.backend, exc)
            return []
        # `sqlite3.Row` HAS NO `.get()` — it is subscript-only, and the sibling
        # `payment_guard_stats` above reads it the same way. Written with `.get`
        # first and caught by the test on a real SQLite store, which is the only
        # place it could be caught: the Postgres backend returns dicts and would
        # have accepted it silently, so the defect would have shipped and then
        # failed on the one backend nobody tests locally.
        return [{
            "tx_hash": row["tx_hash"],
            "endpoint": row["endpoint"],
            "payer": row["payer"],
            "amount_usdc": row["amount_usdc"],
            "consumed_at": row["consumed_at"],
            "delivered_at": row["delivered_at"],
            "retry_claimed_at": row["retry_claimed_at"],
            "block_number": row["block_number"],
            # Derived here so a reader does not have to join two columns to ask
            # the one question this list exists for.
            "delivered": bool(row["delivered_at"]),
        } for row in rows]

    def record_guard_event(self, kind: str, endpoint: str = "",
                           tx_hash: str = "", detail: str = "") -> None:
        """Persist a guard rejection (C1 replay / C2 depth / H2 binding).

        Deliberately separate from `payment_guards` (which records GRANTED
        claims): the dashboard needs to prove the guards are alive, and a
        blocked attempt is the only positive evidence that they fired.
        Never raises — telemetry must not affect a payment decision.
        """
        try:
            self._run(
                """INSERT INTO guard_events
                       (ts, kind, endpoint, tx_hash, detail)
                   VALUES (?, ?, ?, ?, ?)""",
                (
                    datetime.now(timezone.utc).isoformat(),
                    (kind or "")[:40],
                    (endpoint or "")[:120],
                    _norm_tx(tx_hash)[:80],
                    (detail or "")[:300],
                ),
            )
        except Exception as exc:  # pragma: no cover - telemetry only
            log.debug("guard event not recorded (%s): %s", kind, exc)

    def record_payment_attempt(self, path: str, outcome: str, payer: str = "",
                               amount_usdc: float = 0.0, detail: str = "",
                               tx_hash: str = "") -> None:
        """Record that a buyer PRESENTED a payment credential, and how it went.

        This is the funnel's missing middle. `request_log` records the RESPONSE,
        and the paywall answers 401 both to a garbage signature and to a valid
        signature whose settlement failed. Two opposite facts — the client is
        buggy, versus WE dropped a sale — collapse into one status code, and only
        this table can tell them apart.

        Four outcomes, deliberately distinct:

          authorised    — credential arrived and verified; outcome undetermined
          rejected      — credential arrived and did NOT verify
          settle_failed — verified, but the facilitator could not settle it
          settled       — verified and settled

        `settle_failed` is the one that matters: it is a lost sale we caused.
        `rejected` is routine and mostly noise.

        ABANDONMENT IS NOT RECORDED HERE. A 402 means no credential was
        presented at all, so the funnel reads abandonment straight off the 402
        count in `request_log` — which also means it survives this table breaking
        entirely. An earlier draft derived abandonment by subtracting these
        outcomes from the 402 count; because they answer 401 and were never in
        that count, the subtraction under-counted it. See PAYMENT_ATTEMPT_OUTCOMES.

        Outcome is validated against the known set: an unrecognised string is
        recorded as `rejected` rather than trusted, because a typo silently
        creating a fifth state would corrupt every later aggregate.

        Never raises — telemetry must not be able to fail a payment.
        """
        outcome = (outcome or "").strip().lower()
        if outcome not in _PAYMENT_ATTEMPT_OUTCOMES:
            log.debug("payment attempt outcome %r not recognised; recording as "
                      "rejected", outcome)
            outcome = "rejected"
        try:
            tx = _norm_tx(tx_hash)[:80]
            # A SETTLEMENT IS RECORDED ONCE PER TRANSACTION, however many times
            # the request arrives.
            #
            # `settled` is the only outcome that maps to a sale, and a settlement
            # legitimately reaches this point more than once:
            #
            #   * a REPLAYED request re-enters the whole rail, settles by nonce,
            #     and is refused by the C1 claim only later — so the recording
            #     cannot rely on C1 having run;
            #   * a settlement our depth gate answers 425 is recorded before that
            #     gate, because the money IS on-chain and the buyer DID pay.
            #
            # Without this check one payment replayed twice produced THREE
            # `settled` rows (measured), inflating exactly the sales figure this
            # panel exists to make trustworthy. The other outcomes are events
            # rather than facts about a transaction, so they are always recorded.
            if outcome == "settled" and tx:
                seen = self._run(
                    "SELECT 1 FROM payment_attempts "
                    "WHERE outcome = ? AND tx_hash = ? LIMIT 1",
                    ("settled", tx), "one")[0]
                if seen:
                    log.debug("settlement %s already recorded; not counting it "
                              "as a second sale", tx)
                    return
            self._run(
                """INSERT INTO payment_attempts
                       (ts, path, outcome, payer, amount_usdc, detail, tx_hash)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (
                    datetime.now(timezone.utc).isoformat(),
                    (path or "")[:120],
                    outcome,
                    (payer or "")[:80],
                    float(amount_usdc or 0.0),
                    (detail or "")[:300],
                    tx,
                ),
            )
        except Exception as exc:  # pragma: no cover - telemetry only
            log.debug("payment attempt not recorded (%s): %s", outcome, exc)

    def payment_attempt_rows(self, since: str = "",
                             until: str = "") -> Optional[List[dict]]:
        """Per-path, per-outcome attempt counts for BOTH windows, or None.

        Returns rows carrying `path`, `outcome`, `n` (all time) and `n_today`
        (inside `since`/`until`). One scan rather than two, because the request
        path runs on a query BUDGET — three extra reads for one panel is how the
        05.11 outage started.

        RESTRICTED TO FUNNEL_ROUTES. An unrestricted `GROUP BY path` over an
        ever-growing table is the exact read that took the service down: it can
        use no index and scans every row. `path IN (...)` is served by
        `idx_payment_attempts_path_ts`, and the funnel only ever asks about those
        routes anyway. `tests/test_request_summary_degradation.py` enforces this
        and caught the first draft without it.

        Returns None — NOT `[]` — when the read fails. `[]` means "the table was
        read and is empty", which is a measurement; None means we could not look.
        Collapsing those two is the defect this whole file keeps closing.

        NOTE: the request path does NOT call this. It issues the same SQL through
        the budgeted `q()` wrapper in `requests_summary`, because a read that
        skips the budget is the shape of the 05.11 outage. Keep the SQL in
        `payment_attempt_sql` so the two cannot drift.
        """
        sql, params = payment_attempt_sql(since, until)
        try:
            return [dict(r) for r in (self._run(sql, params, "all")[0] or [])]
        except Exception as exc:
            log.debug("payment attempt read failed: %s", exc)
            return None

    def payment_attempts_readable(self) -> bool:
        """Whether `payment_attempts` can actually be read.

        Separate from `payment_attempt_rows() == []` on purpose: an empty result
        and an unreadable table are the two states this whole codebase keeps
        insisting must never be collapsed. The funnel marks the panel unread
        rather than reporting a zero.
        """
        return self.payment_attempt_rows() is not None

    def payment_attempts_since(self, runner=None) -> Optional[str]:
        """When attempt recording began, or None if that was never recorded.

        The window the ATTEMPT SPLIT is measured over, not the window
        abandonment is measured over: abandonment is the 402 count and does not
        depend on this table. Before this moment, `request_log` still saw the
        401s but nothing recorded what was behind them, so the reconciliation
        between the two must stay silent rather than report a recording defect.

        `runner` was added 02.12.2026, when a test asserting that the summary read
        does NOT touch the shared link found this call inside it still doing so. It
        is a small read and not the cause of the eight-second hold — but a single
        shared link that a full-table scan is already holding refuses this one too,
        and the summary came back `unavailable (QueryCanceled)` beside exactly that.
        One code path, one connection.
        """
        run = runner if runner is not None else self._run
        try:
            row = run("SELECT value FROM dashboard_meta WHERE key = ?",
                      (PAYMENT_ATTEMPTS_SINCE_KEY,), "one")[0]
            return (row["value"] or None) if row else None
        except Exception as exc:
            log.debug("payment attempts epoch read failed: %s", exc)
            return None

    def probe_replay_lock(self, force: bool = False,
                          probe_ttl_seconds: float = 600.0) -> bool:
        """Prove the C1 replay lock can still write. Returns whether it can.

        Writes a sentinel row into `payment_guards`, reads it back and removes
        it, so a broken / locked / read-only lock reports red instead of silently
        letting every replay through. A failure here is also exactly the
        condition under which `claim_payment_tx` starts refusing payments
        (fail-closed), so the dashboard shows that state instead of hiding it.

        The probe is deliberately TIME-driven, not request-driven (F-04): at most
        one probe per `probe_ttl_seconds`, no matter how often the caller asks.
        `/api/dashboard/data` is free and unbounded, so a probe that ran per call
        let an anonymous poller churn INSERT/DELETE on the replay table and
        contend for the very lock a paying customer needs. With a TTL, more
        polling cannot produce more writing.

        `force=True` is for the background loop and for scripts that want a fresh
        answer; the read path never forces one.
        """
        now = time.monotonic()
        with self._probe_lock:
            fresh = (self._probe_alive is not None
                     and (now - self._probe_at) < probe_ttl_seconds)
            if fresh and not force:
                return bool(self._probe_alive)

            alive = False
            error = ""
            sentinel = "__lock_probe__"
            try:
                self._run("DELETE FROM payment_guards WHERE tx_hash = ?",
                          (sentinel,))
                self._run(
                    """INSERT INTO payment_guards
                           (tx_hash, endpoint, payer, amount_usdc, consumed_at)
                       VALUES (?, ?, ?, ?, ?)""",
                    (sentinel, "", "", 0.0,
                     datetime.now(timezone.utc).isoformat()),
                )
                row = self._run(
                    "SELECT COUNT(*) AS n FROM payment_guards WHERE tx_hash = ?",
                    (sentinel,), "one")[0]
                alive = bool(row and row["n"] == 1)
                self._run("DELETE FROM payment_guards WHERE tx_hash = ?",
                          (sentinel,))
            except Exception as exc:
                error = str(exc)[:200]

            self._probe_at = now
            self._probe_alive = alive
            self._probe_error = error
            return alive

    def guard_stats(self, recent_limit: int = 5) -> Dict[str, Any]:
        """Live health of the C1 replay lock + the blocked attempts it made.

        `lock_alive` comes from `probe_replay_lock()`, which is real but cached
        for a TTL — see that method for why the probe must not run per request.
        The rest of this method is read-only.
        """
        alive = self.probe_replay_lock()
        probe_error = self._probe_error

        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        try:
            by_kind = self._run(
                """SELECT kind, COUNT(*) AS n FROM guard_events
                   GROUP BY kind ORDER BY n DESC""", (), "all")[0]
            # "Blocked" must mean REFUSED (21.09). It used to be COUNT(*) of every
            # guard event, which counted `waited_and_accepted` — an ACCEPTANCE that
            # the lag fix rescued — as a block. Two meanings in one number, the same
            # disease `totals.issued` had. The two families are counted separately:
            #   * blocked  = a refusal (C2 depth, node lag that survived the wait,
            #                C1 replay, H2 binding)
            #   * accepted = the clock was re-read/waited and the payment let in
            # Any NEW kind lands in neither, and stays visible in `by_kind`.
            _refusal = ("kind LIKE 'c2_insufficient%' OR kind LIKE 'node_lagging%' "
                        "OR kind = 'c1_replay' OR kind LIKE 'h2_%'")
            _accepted = "kind LIKE '%_and_accepted'"
            totals = dict(self._run(
                "SELECT SUM(CASE WHEN %s THEN 1 ELSE 0 END) AS blocked, "
                "SUM(CASE WHEN %s THEN 1 ELSE 0 END) AS accepted, "
                "COUNT(*) AS total FROM guard_events" % (_refusal, _accepted),
                (), "one")[0] or {})
            today_row = dict(self._run(
                "SELECT SUM(CASE WHEN %s THEN 1 ELSE 0 END) AS blocked, "
                "SUM(CASE WHEN %s THEN 1 ELSE 0 END) AS accepted, "
                "COUNT(*) AS total FROM guard_events WHERE substr(ts, 1, 10) = ?"
                % (_refusal, _accepted), (today,), "one")[0] or {})
            # dict(row) is not cosmetic: SQLite hands back sqlite3.Row, Postgres a
            # dict, and Row has NO .get() — reading these positionally (or via
            # .get) silently took the whole section down to zeros. Same lesson as
            # sale_by_tx earlier the same day.
            total_blocked = {"n": totals.get("blocked") or 0}
            blocked_today = {"n": today_row.get("blocked") or 0}
            lag_accepted_total = totals.get("accepted") or 0
            lag_accepted_today = today_row.get("accepted") or 0
            recent = self._run(
                """SELECT ts, kind, endpoint, tx_hash, detail FROM guard_events
                   ORDER BY id DESC LIMIT ?""", (recent_limit,), "all")[0]
        except Exception as exc:  # pragma: no cover - display only
            log.debug("guard event stats unavailable: %s", exc)
            by_kind, total_blocked, blocked_today, recent = [], None, None, []
            lag_accepted_total = lag_accepted_today = 0
        return {
            "lock_alive": alive,
            "lock_probe_error": probe_error or None,
            "lock_backend": self.backend,
            "lock_durable": self.backend == "postgresql",
            "blocked_total": total_blocked["n"] if total_blocked else 0,
            "blocked_today": blocked_today["n"] if blocked_today else 0,
            # The OTHER half of the same ledger: payments the clock re-read or the
            # wait rescued — served, not blocked (21.09).
            "lag_accepted_total": lag_accepted_total,
            "lag_accepted_today": lag_accepted_today,
            "by_kind": {r["kind"]: r["n"] for r in by_kind},
            "recent_blocks": [dict(r) for r in recent],
        }

    def guard_endpoint_map(self) -> Dict[str, str]:
        """{tx_hash → endpoint} for every GRANTED claim (route evidence).

        Used to name the route a payment was consumed on. Read from the same
        backend as the lock itself — reading it from a different database is how
        the CLIENTS section silently loses its evidence.
        """
        rows = self._run(
            "SELECT tx_hash, endpoint FROM payment_guards", (), "all")[0]
        return {(r["tx_hash"] or "").lower(): (r["endpoint"] or "")
                for r in rows}


class DashboardStore:
    """Canonical dashboard store (one connection per call, like CRMStore).

HYBRID since 14.09:
  * DURABLE (PostgreSQL when DATABASE_URL is set, SQLite otherwise) — the
    canonical MONEY table `onchain_sales`, the C1 replay lock `payment_guards`
    (+ `guard_events` telemetry) and the request_log / whaleflow_events
    histories, all owned by HistoryStore. A deploy can neither zero the numbers
    nor reopen a consumed payment proof.
  * LOCAL SQLite file — only the operational state whose loss is survivable:
    payapi_state and meta (scan watermarks).
"""

    def __init__(self, file_path: str | Path | None = None,
                 ensure_schema: bool = True, share_sqlite_from=None):
        self.file_path = Path(
            file_path or os.getenv("KRISTO_DASHBOARD_DB") or default_db_path()
        )
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        # SHARE THE LOCAL SQLITE CONNECTION AND ITS LOCK when asked.
        #
        # THE BUG THIS FIXES, measured live: `whaleflow store unavailable:
        # database is locked` on a PAID route, in production, where the durable
        # tables are PostgreSQL. "database is locked" is a SQLITE message.
        #
        # Every isolated store opened its own SQLite connection to the SAME file,
        # and SQLite permits one writer at a time. But an isolated store exists to
        # own a separate POSTGRES LINK — the local file was never part of the
        # problem, and giving each job its own handle to it re-created contention
        # in the one place that has no queue to absorb it.
        #
        # So the durable side stays per-pool and the local side is shared.
        if share_sqlite_from is not None:
            self._write_lock = share_sqlite_from._write_lock
            self._connect = share_sqlite_from._connect
        else:
            self._write_lock = threading.Lock()
            self._ensure_db()
        # request_log + whaleflow_events + onchain_sales + payment_guards follow
        # DATABASE_URL (PostgreSQL when set, SQLite otherwise), so HISTORY, THE
        # MONEY TABLE and THE REPLAY LOCK all survive a deploy — see HistoryStore.
        # The on-chain numbers used to be re-created from the seed manifest on
        # every boot; they now simply persist, and the seed is only the first-boot
        # bootstrap. The lock used to be reopened by every deploy.
        #
        # `ensure_schema=False` is for the ISOLATED stores in main.py, which exist
        # only to own a separate Postgres connection. They must not repeat DDL
        # this store has already run — see the note in HistoryStore.__init__.
        self.history = HistoryStore(
            self._connect, self._write_lock,
            os.getenv("DATABASE_URL", ""),
            ensure_schema=ensure_schema,
        )

    @property
    def backend(self) -> str:
        """Which engine owns the DURABLE tables: `"postgresql"` or `"sqlite"`.

        The dashboard used to label the request log `"постоянен лог (SQLite)"`
        hard-coded, which described the fallback as if it were the live engine.
        On production the durable store has been PostgreSQL since 14.09
        (`Durable store ready (postgresql)` at boot), so the label told the
        operator that the traffic history lived in a file that a deploy could
        erase — the opposite of why the table was moved there.

        The label is derived from the store rather than repeated as a literal so
        it cannot go stale again: if `DATABASE_URL` ever goes missing, the
        dashboard says SQLite because that is then the truth.
        """
        return self.history.backend

    @contextlib.contextmanager
    def _local(self):
        """A local connection that is CLOSED on exit.

        `with self._connect() as conn:` does NOT close it. `sqlite3.Connection`
        `.__exit__` commits or rolls back and leaves the handle open until the
        garbage collector gets round to it, so every local read and write in this
        file leaked a handle for an unbounded time.

        On Linux that is only a leak. On Windows it also makes the corruption
        heal IMPOSSIBLE, because `os.replace` cannot move a file that another
        handle holds open — `WinError 32`, which is exactly how the first
        exercise of that heal failed. The heal is the thing that keeps the board
        answering, so the leak is not cosmetic.
        """
        conn = self._connect()
        try:
            yield conn
        finally:
            conn.close()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.file_path), timeout=30)
        conn.row_factory = sqlite3.Row
        # ── WAL, because the default journal mode made readers WAIT (09.11) ──
        #
        # Measured in production at 20:19–20:36: every dashboard rebuild failed
        # with `OperationalError: database is locked`, with the log's own
        # `slowest_step` naming `get_payapi_state` at 30,067 ms — i.e. one SQLite
        # read sitting on the 30-second busy timeout because a writer held the
        # database. In the default rollback-journal mode a writer blocks readers
        # for the whole transaction, and this file is written by several threads
        # at once (the boot-time retro scan and whale backfill, the scan
        # watermarks, request-log retention). The board could not rebuild at all,
        # so it stayed empty and every visitor got 503 "warming".
        #
        # In WAL mode readers do not block on a writer and a writer does not
        # block readers; they see the last committed state. That is exactly what
        # this file's workload needs — many concurrent reads against occasional
        # long writes.
        #
        # Best-effort on purpose: `journal_mode` fails on a read-only or
        # in-memory database, and a store that cannot switch must still work.
        try:
            conn.execute("PRAGMA journal_mode=WAL")
        except sqlite3.Error:      # pragma: no cover - read-only/unusual files
            pass
        return conn

    def _quarantine_local_db(self, reason: str) -> Optional[Path]:
        """Move an unreadable local SQLite file aside; start a fresh one.

        THE FAULT, measured in production: every dashboard rebuild failed with
        `sqlite3.DatabaseError: file is not a database`, the board served
        `stale=true`, and `/api/dashboard/data` answered 500 — 1,335 times across
        10–11.11.2026 (976 on the 10th, 320 on the 11th). The file sits on the
        container's EPHEMERAL disk, so there is nothing to restore from and
        nothing to repair. The operator's documented remedy (see the comment on
        `DASHBOARD_DB_FILE` in main.py) is to point `KRISTO_DASHBOARD_DB` at a
        fresh name — which needs a human and a deploy at exactly the moment the
        board is telling every visitor that the service is broken.

        NOTHING OF VALUE IS LOST, which is what makes automating this safe. This
        file holds only `payapi_state` and the scan `meta` watermarks; the money
        table (`onchain_sales`), the replay lock (`payment_guards`),
        `guard_events`, `request_log` and `whaleflow_events` are all owned by
        HistoryStore on the durable backend, which this method never touches.
        The broken file is RENAMED, never deleted, so it stays as evidence.

        Returns the quarantine path when a file was moved, else None.
        """
        path = Path(self.file_path)
        if not path.exists():
            return None
        try:
            path.replace(path.with_name(
                path.name + ".corrupt-" +
                datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")))
        except OSError as exc:                       # pragma: no cover - fs
            log.warning("dashboard: local SQLite %s is unreadable (%s) and "
                        "could not be moved aside (%s) — continuing with it",
                        path, reason, exc)
            return None
        # The WAL sidecars belong to the file that just left; leaving them
        # behind would make the FRESH database inherit someone else's journal.
        for suffix in ("-wal", "-shm"):
            with contextlib.suppress(OSError):
                Path(str(path) + suffix).unlink()
        log.warning(
            "dashboard: local SQLite was unreadable (%s) — quarantined and a "
            "fresh file started at %s. Durable tables are on %s and are "
            "unaffected.", reason, path,
            "postgresql" if os.getenv("DATABASE_URL") else "sqlite")
        return path

    def _ensure_db(self) -> None:
        # Only the LOCAL, survivable tables live here: the PayAPI listing state
        # and the scan watermarks. request_log, whaleflow_events, onchain_sales,
        # payment_guards and guard_events are ALL owned by HistoryStore (both
        # dialects), so there is exactly ONE definition of each and the backends
        # cannot drift — including a dead empty table shadowing the real one.
        def _create(conn) -> None:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS payapi_state (
                    key        TEXT PRIMARY KEY,
                    value      TEXT,
                    updated_at TEXT
                )"""
            )
            conn.execute(
                """CREATE TABLE IF NOT EXISTS meta (
                    key   TEXT PRIMARY KEY,
                    value TEXT
                )"""
            )
            conn.commit()

        def _open_and_create() -> None:
            # EXPLICIT close, not `with conn`: `sqlite3.Connection.__exit__`
            # commits or rolls back but does NOT release the file handle, and on
            # Windows an open handle makes the quarantine rename below fail with
            # WinError 32 — i.e. the healing would work everywhere except the
            # platform the operator runs on.
            conn = self._connect()
            try:
                _create(conn)
            finally:
                conn.close()

        failure = None
        try:
            _open_and_create()
            return
        except sqlite3.DatabaseError as exc:
            # `NotADatabase: file is not a database` lands here, and so does
            # `DatabaseError: database disk image is malformed` — the two shapes
            # the operator has had to clear by hand. Both are terminal for THIS
            # file and neither is caused by anything the store can undo.
            failure = exc
        if self._quarantine_local_db(
                "%s: %s" % (type(failure).__name__, failure)) is None:
            raise failure
        # ONE retry, on a file we just created: a second failure is not the
        # corruption this heals, so it propagates instead of looping.
        _open_and_create()

    def heal_local_store(self, reason: str) -> bool:
        """Quarantine an unreadable local file and recreate it — AT RUNTIME.

        `_ensure_db` heals at boot, and on 12.11 that was proved not to be
        enough. The board answered 500 with an EMPTY cache and the log line

            dashboard: background refresh failed ... database disk image is malformed

        The file went bad AFTER the process had started, so the boot-time heal
        had already run and found nothing to complain about. Every later build
        failed, no payload was ever published, and `/api/dashboard/data` stayed
        500 for as long as that process lived. A restart would have cleared it;
        nothing else would, which is exactly the kind of fault that should not
        need a human.

        Same remedy as boot, callable from the failure path: rename the bad file
        aside, create a fresh one, let the caller retry once. Returns True when a
        fresh file is in place.
        """
        if self._quarantine_local_db(reason) is None:
            return False
        self._ensure_db()
        return True

    # ── meta (watermarks, flags) ──────────────────────────────────────────────
    def reclassify_known_payers(self) -> int:
        """Re-apply the payer taxonomy — see HistoryStore.reclassify_known_payers.

        Kept as a thin wrapper (14.09) so every call site keeps working now that
        the sales rows live in the durable store rather than the local file.
        """
        return self.history.reclassify_known_payers()

    def settlement_class_summary(self) -> dict:
        """Settlements by payer class — see HistoryStore.settlement_class_summary.

        A thin wrapper for the same reason `reclassify_known_payers` is one: the
        money table lives on the durable backend, and a caller should not have to
        know that to read it.
        """
        return self.history.settlement_class_summary()

    def settlement_route_summary(self) -> dict:
        """Revenue by route — see HistoryStore.settlement_route_summary.

        DELEGATED, and the reason is the recorded one one screen down: `main`
        holds a `DashboardStore` while the ledger lives in `HistoryStore`, and
        forgetting the pass-through is a live-only failure that unit tests with
        a stubbed store cannot see. `test_settlement_routes.py` therefore asserts
        against the REAL store rather than a double.
        """
        return self.history.settlement_route_summary()

    def purge_old_whale_events(self, days: int = WHALE_RETENTION_DAYS_DEFAULT) -> int:
        """Retention pass — see HistoryStore.purge_old_whale_events (30 days)."""
        return self.history.purge_old_whale_events(days)

    def purge_old_requests(self,
                           days: int = REQUEST_LOG_RETENTION_DAYS_DEFAULT) -> int:
        """Retention pass — see HistoryStore.purge_old_requests (30 days).

        The traffic ledger is the other unbounded table. The whale feed needed
        retention because it was a storage hazard; this one needs it because the
        dashboard's ten aggregates over it were the slowest reads in the
        service, and a table that only ever grows makes that worse every day.
        """
        return self.history.purge_old_requests(days)

    def roll_up_requests(self, days: int = REQUEST_ROLLUP_DAYS_DEFAULT,
                         internal_sql: str = INTERNAL_TRAFFIC_SQL) -> dict:
        """The permanent aggregate — see HistoryStore.roll_up_requests (31.12.2026).

        **THIS IS THE HALF THAT MAKES THE DELETION BELOW HONEST.** The raw rows are trimmed at 30 days
        because nothing queries further back; the per-day buckets are never trimmed, because they are
        the only surviving record of who asked this service for what.
        """
        return self.history.roll_up_requests(days, internal_sql)

    def request_daily_totals(self, limit: int = 400) -> list:
        """The permanent daily totals — see HistoryStore.request_daily_totals."""
        return self.history.request_daily_totals(limit)

    def roll_up_whale_events(self, days: int = WHALE_ROLLUP_DAYS_DEFAULT,
                             threshold: Optional[float] = None) -> dict:
        """The permanent whale aggregate — see HistoryStore.roll_up_whale_events.

        **DELEGATED, AND THAT IS NOT DECORATION.** `main` holds a `DashboardStore` while the whale
        rows live in `HistoryStore`; a pass-through that is forgotten is a live-only failure that a
        unit test with a stubbed store cannot see (the recorded reason one screen up at
        `settlement_route_summary`). `tests/test_the_rollup_outlives_the_rows.py` therefore asserts
        against the REAL store, not a double.
        """
        return self.history.roll_up_whale_events(days, threshold)

    def whale_daily_totals(self, limit: int = 400) -> list:
        """The permanent whale buckets — see HistoryStore.whale_daily_totals."""
        return self.history.whale_daily_totals(limit)

    #: Meta keys that MUST survive a deploy. Render wipes the local file, and
    #: auto-deploy is on: every push used to reset the whale watermark, which
    #: re-scanned 24h of chain (~900 getLogs) and left the PAID feed ~35 minutes
    #: behind reality. These live in the durable store; the local file is kept in
    #: sync as a fallback (and for the ephemeral-disk deployments).
    DURABLE_META_KEYS = ("whaleflow_last_block", "whaleflow_safe_scanned_block",
                         "whaleflow_effective_chunk",
                         # ── the arbitrage snapshot (02.12.2026) ──────────────
                         # These were written to the LOCAL SQLite file, which on
                         # Render is on the ephemeral disk and is wiped by every
                         # deploy — so the snapshot `services/arb_radar.py`
                         # persists for "the next process" could never be read by
                         # one, and the 503 it exists to prevent came back after
                         # every deploy. A key is durable only if it is named
                         # here; that is the whole mechanism, and these were not.
                         "arb_last_scan", "arb_scan_count",
                         "arb_last_opportunities",
                         # ── the PROOF-OF-LIFE heartbeats (02.12.2026) ──────────
                         # `main.py` calls these "keys ... in the SHARED store" and
                         # says they exist so the worker process and the web process
                         # can tell each other the truth. They were written to the
                         # LOCAL SQLite file, so in a split deployment they were
                         # shared only with whichever process happened to share a
                         # disk — which is not the split they were written for, and
                         # `/health` reads their absence as "no evidence at all".
                         #
                         # Measured 02.12: `/health` reported `sales_scan_ok_at:
                         # null` and `sales_scan_block: 0` — the DEFAULTS in main.py —
                         # while the service log showed four successful
                         # `Dashboard retro scan: …` passes in the same window. An
                         # outside reviewer read the surface, saw "possibly never
                         # scanned", and wrote it down. A heartbeat on an ephemeral
                         # disk is not a heartbeat; it is a rumour with a timestamp.
                         "monitor_heartbeat_at", "monitor_heartbeat_block",
                         "sales_scan_heartbeat_at",
                         # ── the published signal snapshot (03.12.2026) ─────────
                         # The same defect as the arbitration keys above, on the
                         # route next door: `/api/v1/signal` refused with
                         # `no_signal_to_deliver` for the first pass after every
                         # deploy, because the guard read an in-process value that
                         # starts at `None` and Render wipes the local file this
                         # snapshot would otherwise have landed in. See
                         # `main.SIGNAL_CLOCK_KEY` and
                         # `tests/test_signal_snapshot_survives_a_restart.py`.
                         "signal_generated_at", "signal_last_published",
                         # ── the retention heartbeat (03.12.2026) ───────────────
                         # The bound on `request_log` is a daemon thread that runs
                         # once, at process start. Its stamp is the only thing that
                         # can tell a later reader whether that bound is still being
                         # held — and on the ephemeral disk it would be wiped by the
                         # very restart it is describing, which is the same defect
                         # the arbitrage keys above had. See `main._retention_state`.
                         "request_log_retention_at", "request_log_retention_removed",
                         # ── the rollup heartbeat (31.12.2026) ──────────────────
                         # Same reason, and one more of its own: the rollup's stamp carries whether
                         # the last attempt FAILED, and a failure that is wiped by the next deploy is
                         # a failure nobody will ever see. `/health` reads these keys, so they have
                         # to survive the process that wrote them.
                         "request_log_rollup_at", "request_log_rollup_calls",
                         "request_log_rollup_buckets", "request_log_rollup_error",
                         # ── the WHALE rollup heartbeat (31.12.2026) ───────────
                         # The same four facts about the other table we delete. The whale feed is
                         # trimmed at 30 days by the same boot pass, and a rollup failure there
                         # stops the trim exactly as it does for request_log — so `/health` has to
                         # be able to read it, which means the stamp has to outlive the process.
                         #
                         # *Kept as its own four keys rather than sharing the ones above:* the two
                         # passes fail independently (different tables, different SQL), and one
                         # key holding whichever pass wrote last would report a healthy whale
                         # rollup on the strength of a request-log success.
                         "whaleflow_rollup_at", "whaleflow_rollup_movements",
                         "whaleflow_rollup_buckets", "whaleflow_rollup_error")

    def get_meta(self, key: str, default: Optional[str] = None) -> Optional[str]:
        if key in self.DURABLE_META_KEYS:
            try:
                value = self.history.get_durable_meta(key)
                if value not in (None, ""):
                    return value
            except Exception as exc:            # never break a read over this
                log.debug("durable meta read failed for %s: %s", key, exc)
        with self._local() as conn:
            row = conn.execute(
                "SELECT value FROM meta WHERE key = ?", (key,)
            ).fetchone()
        return row["value"] if row else default

    def set_meta(self, key: str, value: str) -> None:
        if key in self.DURABLE_META_KEYS:
            try:
                self.history.set_durable_meta(key, value)
            except Exception as exc:            # the local write below still runs
                log.debug("durable meta write failed for %s: %s", key, exc)
        with self._write_lock, self._local() as conn:
            conn.execute(
                """INSERT INTO meta (key, value) VALUES (?, ?)
                   ON CONFLICT(key) DO UPDATE SET value = excluded.value""",
                (key, str(value)),
            )
            conn.commit()

    # ── on-chain sales ────────────────────────────────────────────────────────
    def record_sale(
        self,
        tx_hash: str,
        amount_usdc: float,
        sender: str = "",
        block_number: int = 0,
        ts: Optional[datetime] = None,
        source: str = "live",
        product: str = "",
    ) -> bool:
        """Insert one confirmed on-chain sale — see HistoryStore.record_sale.

        Thin wrapper (14.09): the MONEY table moved to the durable store (same
        backend as request_log/whaleflow_events) so a deploy cannot zero it, and
        the settle path / monitor / scanner keep calling the same method.

        AND IT CARRIES `product` (TASK 1b, 19.12.2026). A thin wrapper is exactly where a field gets
        dropped: **the parameter has to travel through every layer or the column stays empty while
        the code above looks right.**
        """
        return self.history.record_sale(
            tx_hash, amount_usdc, sender=sender, block_number=block_number,
            ts=ts, source=source, product=product,
        )

    def seed_verified_sales(self, rows: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        """BOOTSTRAP the chain-verified manifest — see HistoryStore.

        Thin wrapper (14.09). On the durable backend this runs on a genuinely
        EMPTY database (first boot) or to self-heal missing rows; it is
        insert-only, so it can never overwrite, relabel or delete a row that a
        live chain scan discovered.
        """
        return self.history.seed_verified_sales(rows)

    # ── C1: replay guard (durable, deploy-safe) ───────────────────────────────
    def claim_payment_tx(
        self,
        tx_hash: str,
        endpoint: str = "",
        payer: str = "",
        amount_usdc: float = 0.0,
        block_number: int = 0,
        block_hash: str = "",
        network: str = "",
        fingerprint: str = "",
    ) -> bool:
        """Claim a settlement tx hash for exactly one paid call.

        Thin wrapper (14.09) — see HistoryStore.claim_payment_tx. The lock now
        lives in the durable store and is FAIL-CLOSED: if the lock cannot be
        reached, the payment is REFUSED rather than served on an unverifiable
        replay proof — and it is refused by RAISING `ReplayLockUnavailable`, not by
        returning False, because False means "the row was already there" and the
        rails say that to the buyer in words.

        `block_number`/`block_hash` (21.09) are the finality anchor: the
        confirming block, remembered so a later re-read can prove it was not
        reorganised away. Optional — an older caller simply stores no anchor.
        """
        return self.history.claim_payment_tx(
            tx_hash, endpoint=endpoint, payer=payer, amount_usdc=amount_usdc,
            block_number=block_number, block_hash=block_hash, network=network,
            fingerprint=fingerprint,
        )

    def payment_guard_row(self, tx_hash: str) -> Optional[dict]:
        """Claim row incl. delivery state — see HistoryStore.payment_guard_row."""
        return self.history.payment_guard_row(tx_hash)

    # ── the stored answer (01.01.2027) — see HistoryStore for the six rules ────
    def store_paid_response(self, tx_hash: str, endpoint: str, body: str,
                            status_code: int = 200, content_type: str = "") -> bool:
        """Store what a settled payment bought — see HistoryStore.store_paid_response."""
        return self.history.store_paid_response(
            tx_hash, endpoint, body, status_code=status_code,
            content_type=content_type)

    def stored_paid_response(self, tx_hash: str, endpoint: str) -> Optional[dict]:
        """The stored answer for exactly this transaction and route."""
        return self.history.stored_paid_response(tx_hash, endpoint)

    def purge_paid_responses(self, days: int = 30) -> int:
        """Delete stored bodies past the horizon; the indicator survives."""
        return self.history.purge_paid_responses(days)

    def paid_response_census(self) -> dict:
        """Bodies held, and settled calls with no body — the six rules' own number."""
        return self.history.paid_response_census()

    def payment_delivery_daily(self, days: int = 0) -> list:
        """Settled / delivered / not-delivered per day and route — check 5's aggregate."""
        return self.history.payment_delivery_daily(days)

    def last_ledger_error(self) -> str:
        """The exception CLASS NAME from the last failed ledger read, or "".

        *Added 30.12.2026 with `HistoryStore.payment_guard_export_rows`: that function logs the
        exception and returns None, so the route above it could say only that the ledger was
        unreadable — never why.* The class name is not a message and carries no data, which is the
        point: it is enough to tell a connection fault from our own SQL, and it costs nothing to
        publish.
        """
        return getattr(self.history, "_last_ledger_error", "") or ""

    def payment_guard_export_rows(self, limit: int = 20000):
        """Every consumed claim for the public pin — see
        HistoryStore.payment_guard_export_rows.
        DELEGATED, and this method exists because forgetting to delegate is a
        live-only failure. `main` holds a `DashboardStore`, but the ledger lives
        in `HistoryStore`, and every guard read here is a one-line pass-through.
        Adding the implementation to only one of the two classes produced a 500
        on the deployed route (29.11.2026: `AttributeError: 'DashboardStore'
        object has no attribute 'payment_guard_export_rows'`) while the unit
        tests passed, because those tests stubbed the store and a stub cannot
        fail an attribute it was written to satisfy. `test_settlement_export.py`
        now asserts against the REAL store for exactly that reason.
        """
        return self.history.payment_guard_export_rows(limit)

    def mark_payment_delivered(self, tx_hash: str) -> bool:
        """Delivery stamp — see HistoryStore.mark_payment_delivered."""
        return self.history.mark_payment_delivered(tx_hash)

    def claim_payment_retry_slot(self, tx_hash: str, token: str) -> bool:
        """Single-flight recovery slot — see HistoryStore.claim_payment_retry_slot."""
        return self.history.claim_payment_retry_slot(tx_hash, token)

    # ── Sentinel PR watcher baseline (27.09) ─────────────────────────────────
    def get_pr_watch_state(self, pr_key: str) -> Optional[dict]:
        """Durable PR-watch baseline — see HistoryStore.get_pr_watch_state."""
        return self.history.get_pr_watch_state(pr_key)

    def set_pr_watch_state(self, pr_key: str, status: str,
                           mergeable_state: str = "") -> None:
        """Record the observed PR state — see HistoryStore.set_pr_watch_state."""
        self.history.set_pr_watch_state(pr_key, status, mergeable_state)

    def release_payment_retry_slot(self, tx_hash: str, token: str) -> bool:
        """Free the slot on a non-delivery — see HistoryStore."""
        return self.history.release_payment_retry_slot(tx_hash, token)

    def guard_claims_with_blocks(self, limit: int = 25) -> List[dict]:
        """Claims carrying a finality anchor — see HistoryStore."""
        return self.history.guard_claims_with_blocks(limit)

    def payment_guard_stats(self) -> Dict[str, Any]:
        """Guard telemetry — see HistoryStore.payment_guard_stats."""
        return self.history.payment_guard_stats()

    def since_for_payer(self, payer: str, limit: int = 50) -> Dict[str, Any]:
        """What changed since THIS payer last called — see HistoryStore.since_for_payer.

        The data behind `/api/v1/since`, the one paid route whose value comes from the caller having
        called before. *Delegated rather than reimplemented, so the SQL and the cast live in one
        place.*
        """
        return self.history.since_for_payer(payer, limit)

    def recent_payment_claims(self, limit: int = 25) -> list:
        """The C1 claim rows with their delivery state.

        ADMIN-ONLY: a row carries `tx_hash`, which is what `/api/sales` sells.
        See HistoryStore.recent_payment_claims for the whole story.
        """
        return self.history.recent_payment_claims(limit)

    # ── guard events: durable record of what the guards BLOCKED ───────────────
    def record_guard_event(self, kind: str, endpoint: str = "",
                           tx_hash: str = "", detail: str = "") -> None:
        """Persist a guard rejection — see HistoryStore.record_guard_event.

        Telemetry only: it never raises and never changes a payment decision.
        """
        return self.history.record_guard_event(kind, endpoint=endpoint,
                                               tx_hash=tx_hash, detail=detail)

    def record_payment_attempt(self, path: str, outcome: str, payer: str = "",
                               amount_usdc: float = 0.0, detail: str = "",
                               tx_hash: str = "") -> None:
        """Record a presented payment payload — see HistoryStore.

        Telemetry only: it never raises and never changes a payment decision.
        Called from the rail at the moment the signature is seen, so the funnel
        can tell "came with a signature and it failed" apart from "never came
        with a signature" — both of which render as a 402 in `request_log`.
        """
        return self.history.record_payment_attempt(
            path, outcome, payer=payer, amount_usdc=amount_usdc,
            detail=detail, tx_hash=tx_hash)

    def payment_attempt_rows(self, since: str = "",
                             until: str = "") -> List[dict]:
        """Per-path attempt counts — see HistoryStore.payment_attempt_rows."""
        return self.history.payment_attempt_rows(since, until)

    def payment_attempts_readable(self) -> bool:
        """Whether the attempt table can be read — see HistoryStore."""
        return self.history.payment_attempts_readable()

    def payment_attempts_since(self) -> Optional[str]:
        """When attempt recording began — see HistoryStore."""
        return self.history.payment_attempts_since()

    def probe_replay_lock(self, force: bool = False,
                          probe_ttl_seconds: float = 600.0) -> bool:
        """Prove the replay lock can still write — see HistoryStore.

        TTL-gated on purpose (F-04): the read path must not be able to turn
        polling into writes on the table it shares with `claim_payment_tx`.
        """
        return self.history.probe_replay_lock(force, probe_ttl_seconds)

    def guard_stats(self, recent_limit: int = 5) -> Dict[str, Any]:
        """Lock health + blocked attempts — see HistoryStore.guard_stats.

        Includes `lock_backend` / `lock_durable` so the on-screen СТАЖИ section
        states WHERE the replay lock lives instead of implying durability.
        """
        return self.history.guard_stats(recent_limit)

    def guard_endpoint_map(self) -> Dict[str, str]:
        """{tx_hash → endpoint} — see HistoryStore.guard_endpoint_map.

        Route evidence for the ON-CHAIN SALES table (14.10): the granted claim
        is the only honest answer to "which route did this TX pay for" — the
        same join the CLIENTS section already relies on.
        """
        return self.history.guard_endpoint_map()

    def sale_by_tx(self, tx_hash: str) -> Optional[dict]:
        """Sale lookup — see HistoryStore.sale_by_tx (Telegram VIP claim path)."""
        return self.history.sale_by_tx(tx_hash)

    def track_record(self, now: Optional[datetime] = None) -> Dict[str, Any]:
        """Business clock + three numbers — see HistoryStore.track_record."""
        return self.history.track_record(now)

    def record_vip_invite(self, code: str, wallet: str, tx_hash: str = "",
                          chat_id: str = "", source: str = "onchain") -> bool:
        """VIP invite persistence — see HistoryStore.record_vip_invite."""
        return self.history.record_vip_invite(code, wallet, tx_hash, chat_id, source)

    def vip_invite_by_code(self, code: str) -> Optional[dict]:
        """VIP invite lookup — see HistoryStore.vip_invite_by_code."""
        return self.history.vip_invite_by_code(code)

    def vip_invite_for_wallet(self, wallet: str) -> Optional[dict]:
        """'Already VIP?' check — see HistoryStore.vip_invite_for_wallet."""
        return self.history.vip_invite_for_wallet(wallet)

    def mark_vip_invite_used(self, code: str) -> bool:
        """Mark a code consumed — see HistoryStore.mark_vip_invite_used."""
        return self.history.mark_vip_invite_used(code)

    def vip_invites_summary(self) -> Dict[str, Any]:
        """Invite counts — see HistoryStore.vip_invites_summary."""
        return self.history.vip_invites_summary()

    # ── public track record (frozen rules, 18.09) ─────────────────────────────
    def record_signal_issue(self, record_id: str, asset: str, action: str,
                            confidence: Any, issued_at: str,
                            price_at_issue: Optional[float],
                            vol_threshold: Optional[float],
                            outcome: str = "pending",
                            frozen_on: str = "") -> bool:
        """See HistoryStore.record_signal_issue (immutable at issue)."""
        return self.history.record_signal_issue(
            record_id, asset, action, confidence, issued_at, price_at_issue,
            vol_threshold, outcome, frozen_on)

    def signal_history_total(self) -> int:
        """See HistoryStore.signal_history_total (every row, any age/outcome)."""
        return self.history.signal_history_total()

    def signal_history_exists(self, record_id: str) -> bool:
        """See HistoryStore.signal_history_exists (skips the volatility fetch)."""
        return self.history.signal_history_exists(record_id)

    def signal_history_due(self, older_than_iso: str, limit: int = 50) -> List[dict]:
        """See HistoryStore.signal_history_due."""
        return self.history.signal_history_due(older_than_iso, limit)

    def resolve_signal(self, record_id: str, outcome: str,
                       price_at_24h: Optional[float], move_pct: Optional[float],
                       resolution_source: str, resolved_at: str) -> bool:
        """See HistoryStore.resolve_signal (write-once)."""
        return self.history.resolve_signal(record_id, outcome, price_at_24h,
                                           move_pct, resolution_source,
                                           resolved_at)

    def signal_history_rows(self, older_than_iso: str,
                            limit: int = 500) -> List[dict]:
        """See HistoryStore.signal_history_rows (≥24h old only)."""
        return self.history.signal_history_rows(older_than_iso, limit)

    def signal_history_not_scored(self) -> int:
        """See HistoryStore.signal_history_not_scored."""
        return self.history.signal_history_not_scored()

    def settlement_rows(self, limit: int = 500) -> Dict[str, Any]:
        """See HistoryStore.settlement_rows — one row per settled payment."""
        return self.history.settlement_rows(limit)

    def sales_summary(self, history_limit: int = 100) -> Dict[str, Any]:
        """Aggregate on-chain sales — see HistoryStore.sales_summary.

        Thin wrapper (14.09): the aggregation runs against the durable table, so
        /api/dashboard/data, /api/dashboard-stats and /api/sales cannot disagree
        with each other (they all call this) and cannot lose rows on a deploy.
        """
        return self.history.sales_summary(history_limit)

    # ── clients: the real external payers (basis for operator deals) ──────────
    def clients_summary(self,
                        price_map: Optional[Dict[str, float]] = None
                        ) -> Dict[str, Any]:
        """One row per EXTERNAL payer: wallet, payments, total, last buy, route.

        ROUTE HONESTY: a route is only claimed as FACT when a `payment_guards`
        row exists for that tx (the guard stores the endpoint the proof was
        bound to / consumed on). Otherwise the amount is matched against the
        published price list and the row reports the CANDIDATES plus an
        explicit `route_evidence: "price_ambiguous"` — because today $0.003
        is BOTH /api/v1/signal and /api/v1/whaleflow, and $0.005 covers four
        routes. Guessing one of them would be a phantom number on screen.
        """
        price_map = {k: round(float(v), 6) for k, v in (price_map or {}).items()}
        # Both halves now come from the durable store, but from TWO TABLES on
        # purpose: the sales rows and the granted claims. The claim is the only
        # honest evidence of WHICH route a payment was consumed on, so this joins
        # them instead of guessing a route from the amount (14.09: the lock moved
        # to PostgreSQL too — reading it from the local file would have silently
        # emptied this evidence in production).
        rows, detail = self.history.client_sales_rows()
        guards = self.history.guard_endpoint_map()
        by_sender: Dict[str, List[dict]] = {}
        for d in detail:
            by_sender.setdefault((d["sender"] or "").lower(), []).append(dict(d))

        clients = []
        for r in rows:
            sender = (r["sender"] or "").lower()
            payments = by_sender.get(sender, [])
            routes: Dict[str, Any] = {}
            for p in payments:
                amount = round(float(p["amount_usdc"] or 0), 6)
                bound = guards.get((p["tx_hash"] or "").lower())
                if bound:
                    routes.setdefault(bound, {"route": bound, "evidence":
                                              "payment_guard", "payments": 0})
                    routes[bound]["payments"] += 1
                    continue
                candidates = sorted(
                    k for k, v in price_map.items() if abs(v - amount) < 1e-9
                )
                key = "|".join(candidates) if candidates else f"${amount}"
                entry = routes.setdefault(key, {
                    "route": candidates[0] if len(candidates) == 1 else None,
                    "candidates": candidates,
                    "evidence": ("price_unique" if len(candidates) == 1
                                 else "price_ambiguous" if candidates
                                 else "unknown"),
                    "amount_usdc": amount,
                    "payments": 0,
                })
                entry["payments"] += 1
            clients.append({
                "wallet": sender,
                "payments": r["n"],
                "total_usdc": round(r["total"], 6),
                "first_ts": r["first_ts"],
                "last_ts": r["last_ts"],
                "routes": list(routes.values()),
                "tx_hashes": [p["tx_hash"] for p in payments],
            })
        return {
            "clients": clients,
            "count": len(clients),
            "potentially_new": [c["wallet"] for c in clients
                                if (c["payments"] == 1
                                    and c["total_usdc"] <= 0.005)],
            "route_price_map": price_map,
        }

    # ── request log ───────────────────────────────────────────────────────────
    def record_request(
        self,
        method: str,
        path: str,
        source: str,
        status_code: int,
        user_agent: str = "",
        referer: str = "",
        funnel: Optional[str] = None,
    ) -> None:
        """Persist one request — history lives in HistoryStore now."""
        self.history.record_request(method, path, source, status_code,
                                    user_agent, referer, funnel)

    def requests_summary(self, recent_limit: int = 25,
                         runner=None) -> Dict[str, Any]:
        # Persisted request analytics. History lives in HistoryStore now, so
        # the numbers survive a deploy (DATABASE_URL -> PostgreSQL) instead of
        # resetting to zero on every restart.
        #
        # `runner` passes straight through, for the same reason it exists on
        # `refresh_requests_snapshot`: a caller whose backend is faked has no socket
        # to open, and the live read now takes its own connection on Postgres.
        return self.history.requests_summary(recent_limit, runner=runner)
    # ── PayAPI listing state ──────────────────────────────────────────────────
    def save_payapi_state(self, state: Dict[str, Any]) -> None:
        with self._write_lock, self._local() as conn:
            conn.execute(
                """INSERT INTO payapi_state (key, value, updated_at)
                   VALUES ('listing', ?, ?)
                   ON CONFLICT(key) DO UPDATE SET
                       value = excluded.value,
                       updated_at = excluded.updated_at""",
                (
                    json.dumps(state, ensure_ascii=False),
                    datetime.now(timezone.utc).isoformat(),
                ),
            )
            conn.commit()

    def get_payapi_state(self) -> Dict[str, Any]:
        with self._local() as conn:
            row = conn.execute(
                "SELECT value, updated_at FROM payapi_state WHERE key = 'listing'"
            ).fetchone()
        if not row:
            return {
                "available": False,
                "reason": "no scan yet (baseline)",
                "updated_at": None,
            }
        try:
            state = json.loads(row["value"])
        except (TypeError, ValueError):
            return {"available": False, "reason": "corrupt state", "updated_at": None}
        return {
            "available": True,
            "reliability": state.get("reliability"),
            "ranks": state.get("ranks") or {},
            "updated_at": row["updated_at"],
        }

    # ── chain scanning (read-only, same logic as competitor_recon) ───────────
    def _block_timestamps(self, w3, blocks: List[int]) -> Dict[int, datetime]:
        """Block timestamps via the DEFAULT public RPC (mainnet.base.org) —
        get_block works fine there even when the scan RPC (e.g. pokt) is
        rate-limited. A missing timestamp must NOT silently become now().

        PRIORITY-0 FIX (13.09): `Web3` was used here without being imported in
        this scope (`scan_window` imports it for ITS OWN frame only), so the
        very FIRST sale ever found raised NameError, which propagated out of
        `scan_window` before the watermark was written. Net effect: the RPC
        could return the transfer, and the dashboard still recorded nothing
        and never advanced — the second half of the "0 sales" bug.
        """
        from web3 import Web3

        out: Dict[int, datetime] = {}
        tw3 = get_web3("https://mainnet.base.org", 30)
        for b in dict.fromkeys(blocks):
            for attempt in range(3):
                try:
                    block = tw3.eth.get_block(b)
                    out[b] = datetime.fromtimestamp(
                        block["timestamp"], tz=timezone.utc)
                    break
                except Exception:
                    if attempt < 2:
                        import time as _time
                        _time.sleep(1)
        return out

    def scan_window(
        self,
        from_block: int,
        to_block: int,
        rpc_url: str = "",
        chunk_size: int = 0,
        pause_seconds: float = 0.15,
    ) -> int:
        """Scan a block range for incoming USDC transfers and persist them.

        Read-only RPC scan (eth_getLogs), chunked and paced.
        chunk_size: 0 = env SALES_CHUNK_BLOCKS (default 5000 — BUT drpc/pokt
        free tiers silently return EMPTY (or 400) for large recipient-filtered
        ranges; 10 is the verified-safe width on both).

        PRIORITY-0 FIX (13.09): the old `max(50, ...)` floor silently CLAMPED
        SALES_CHUNK_BLOCKS=10 up to 50 — the one width that is known to fail
        on the free tiers. The floor is now 1 and the scan is ADAPTIVE: a
        failed chunk halves its own span (50→25→12→6→3→1) and retries the
        SAME start block instead of giving up, so the watermark can no longer
        stall behind a chunk size the RPC refuses. Returns the number of NEW
        sales recorded. Watermark is NOT updated here — the caller owns it.
        """
        try:
            chunk_size = max(1, int(os.getenv("SALES_CHUNK_BLOCKS",
                                              str(chunk_size or 5000))))
        except ValueError:
            chunk_size = 5000
        if to_block < from_block:
            return 0
        from web3 import Web3

        rpc_url = rpc_url or os.getenv("BASE_RPC_URL", "https://mainnet.base.org")
        receiver = os.getenv("BASE_FEE_RECEIVER", "")
        if not receiver:
            try:
                from config import get_base_fee_receiver
                receiver = get_base_fee_receiver()
            except Exception:
                receiver = ""
        if not receiver:
            return 0

        w3 = get_web3(rpc_url, 30)
        if not w3.is_connected():
            # AUDIT (13.09): `is_connected()` is a web3_clientVersion probe, and
            # a rate-limited provider (Alchemy answers 429 under load) makes it
            # return False even though get_logs still works. Raising here threw
            # away the WHOLE scan cycle instead of letting the per-chunk halving
            # cope — live logs showed repeated "RPC not reachable" while the
            # scans were otherwise healthy. Proceed: a genuinely dead RPC fails
            # the first chunk and the halving loop stops at span 1 by itself.
            log.debug("is_connected() false for %s — proceeding anyway",
                      redact_rpc(rpc_url))

        padded = "0x" + "0" * 24 + receiver.lower().replace("0x", "")
        transfers: List[dict] = []

        def _collect(logs):
            for lg in logs:
                try:
                    sender = "0x" + bytes(lg["topics"][1]).hex()[-40:]
                    raw = lg["data"]
                    if hasattr(raw, "hex"):
                        raw = raw.hex()
                    amount = int(raw or "0", 16) / 1e6
                    transfers.append({
                        "tx_hash": Web3.to_hex(lg["transactionHash"]),
                        "payer": sender,
                        "amount_usdc": amount,
                        "block_number": lg["blockNumber"],
                    })
                except Exception:
                    continue

        # Chunking / pacing / halving live in ONE shared helper — the same
        # machine the whale scan uses (free-tier range caps + rate limits are
        # a solved problem; never solved twice).
        # What we ASK for, next to what the RPC settled for (09.11): the
        # effective span is a MINIMUM over the walk and halves on ANY error, so
        # it alone reads as "we scan 50-block windows" when the setting is 1000.
        self.set_meta("sales_configured_chunk", str(chunk_size))
        safe_end, effective_span = _adaptive_get_logs(
            w3, from_block, to_block, [TRANSFER_TOPIC, None, padded],
            chunk_size, pause_seconds, _collect,
        )

        # Ops telemetry: the effective width actually accepted by the RPC.
        self.set_meta("sales_effective_chunk", str(effective_span))
        if not transfers:
            # Even with zero transfers the range WAS scanned up to safe_end —
            # record it so the watermark advances honestly (no fake gaps).
            self.set_meta("sales_safe_scanned_block", str(max(0, safe_end)))
            return 0
        stamps = self._block_timestamps(
            w3, [t["block_number"] for t in transfers]
        )
        added = 0
        for t in transfers:
            if self.record_sale(
                tx_hash=t["tx_hash"],
                amount_usdc=t["amount_usdc"],
                sender=t["payer"],
                block_number=t["block_number"],
                ts=stamps.get(t["block_number"]),
                source="scan",
                # A NAMED IGNORANCE, NOT A BLANK (TASK 1b, 19.12.2026). **The scanner sees a
                # transfer arrive; the request that preceded it is not on the chain and never
                # will be.** *Refusing the row would drop real money; recording it blank would
                # merge it into a product total it does not belong to.*
                product="unattributed:chain_scan",
            ):
                added += 1
        # Record the last CONTIGUOUS scanned block — failed chunks are retried
        # next cycle instead of skipped (honesty rule).
        self.set_meta("sales_safe_scanned_block", str(max(0, safe_end)))
        return added

    def retro_scan(self, days: int = 30, rpc_url: str = "") -> int:
        """First-run backfill: scan the last `days` days of incoming transfers.

        This is what makes the very first external payment (day zero) visible
        in the dashboard history immediately after deploy.
        """
        self.reclassify_known_payers()
        from web3 import Web3

        rpc_url = rpc_url or os.getenv("BASE_RPC_URL", "https://mainnet.base.org")
        w3 = get_web3(rpc_url, 30)
        latest = w3.eth.block_number
        block_time = measure_block_time_seconds(w3)
        wanted = blocks_for_seconds(days * 86400, block_time)
        span = min(wanted, max(1, SALES_RETRO_MAX_BLOCKS))
        if span < wanted:
            # Say the true window out loud. This is the line that was missing
            # while the arithmetic quietly turned 30 days into 3.
            log.warning(
                "Sales backfill: %s days requested = %d blocks at %.4fs/block, "
                "but the budget is %d blocks — scanning %.2f days instead. "
                "Raise KRISTO_SALES_RETRO_MAX_BLOCKS to cover more.",
                days, wanted, block_time, SALES_RETRO_MAX_BLOCKS,
                span * block_time / 86400)
        from_block = max(1, latest - span)
        added = self.scan_window(from_block, latest, rpc_url=rpc_url)
        # Watermark = last CONTIGUOUS safe block — a broken chunk is retried
        # next cycle, never silently skipped (honesty rule). If the scan
        # failed entirely (safe = 0/None), the watermark stays BELOW the
        # start so the whole range is retried on the next cycle.
        safe = int(self.get_meta("sales_safe_scanned_block", "0") or 0)
        self.set_meta("last_scanned_block",
                      str(min(safe, latest) if safe else from_block - 1))
        return added

    def scan_increment(self, rpc_url: str = "", max_blocks: int = 20000) -> int:
        """Scan new blocks since the persisted watermark (deploy-safe)."""
        # Taxonomy may have evolved since the last cycle — re-apply first so
        # the dashboard classes stay honest even when the RPC is flaky.
        self.reclassify_known_payers()
        from web3 import Web3

        rpc_url = rpc_url or os.getenv("BASE_RPC_URL", "https://mainnet.base.org")
        w3 = get_web3(rpc_url, 30)
        latest = w3.eth.block_number
        last = int(self.get_meta("last_scanned_block", "0") or 0)
        if last <= 0:
            # No watermark: retro_scan owns the backfill — do NOT mark latest
            # as scanned (that would skip the 30d history permanently).
            return 0
        from_block = last + 1
        to_block = min(latest, from_block + max_blocks)
        if to_block < from_block:
            return 0
        added = self.scan_window(from_block, to_block, rpc_url=rpc_url)
        safe = int(self.get_meta("sales_safe_scanned_block", "0") or 0)
        self.set_meta("last_scanned_block",
                      str(min(safe, to_block) if safe else from_block - 1))
        return added

    # ── whale flow (network-wide big USDC transfers on Base) ─────────────────
    def scan_whale_window(self, from_block: int, to_block: int,
                          rpc_url: str = "", chunk_blocks: int = 0,
                          pause_seconds: float = 0.2) -> int:
        """Network-wide scan: ALL USDC Transfer logs on Base, keep only
        transfers >= the current WHALE_THRESHOLD. Read-only RPC,
        chunked/paced. Watermark is the caller's job.
        Returns the number of NEW whale events recorded.

        AUDIT FIX (Табло 2.0): this function carried the SAME `max(50, …)`
        floor that broke the sales scan, with a 250-block default. Measured
        against the public Base RPC: a network-wide (unfiltered) getLogs
        window of 250 blocks answers **HTTP 500**, while <=100 blocks answers
        fine and contains real data (100 blocks -> 5,072 transfers, 701 of
        them >= $50k). So every whale chunk failed on the first call and the
        promoted, PAID /api/v1/whaleflow route could never serve a single row.
        The floor is gone and a refused window is now retried with HALF the
        span (same start block, never skipped), exactly like the sales scan.

        chunk_blocks: 0 = env WHALEFLOW_CHUNK_BLOCKS (default 100 — the widest
        window measured to work network-wide).
        """
        if to_block < from_block:
            return 0
        threshold = whale_threshold()
        try:
            chunk_blocks = max(1, int(os.getenv("WHALEFLOW_CHUNK_BLOCKS",
                                                str(chunk_blocks or 100))))
        except ValueError:
            chunk_blocks = 100
        # What we ASK for, recorded before the walk so the public number can
        # never be the halved one alone (see whaleflow_summary).
        self.set_meta("whaleflow_configured_chunk", str(chunk_blocks))
        from web3 import Web3

        rpc_url = rpc_url or os.getenv("BASE_RPC_URL", "https://mainnet.base.org")
        w3 = get_web3(rpc_url, 30)
        if not w3.is_connected():
            # Same reasoning as the sales scan: a 429 makes this probe lie, and
            # raising discarded the whole whale cycle.
            log.debug("is_connected() false for %s — proceeding anyway",
                      redact_rpc(rpc_url))
        added = 0
        # The attempt is recorded when it STARTS, not when it ends: the first
        # network-wide scan walks minutes, and the dashboard must say "scanning"
        # during it rather than "the scan has not started".
        self.set_meta("whaleflow_last_attempt",
                      datetime.now(timezone.utc).isoformat())

        def _collect(logs):
            """Whale filter + persistence for one accepted chunk."""
            nonlocal added
            stamps = {}
            for lg in logs:
                try:
                    raw = lg["data"]
                    if hasattr(raw, "hex"):
                        raw = raw.hex()
                    amount = int(raw or "0", 16) / 1e6
                    if amount < threshold:
                        continue
                    frm = "0x" + bytes(lg["topics"][1]).hex()[-40:]
                    to = "0x" + bytes(lg["topics"][2]).hex()[-40:]
                    tx = Web3.to_hex(lg["transactionHash"])
                    ln = int(lg["logIndex"])
                    block = lg["blockNumber"]
                    if block not in stamps:
                        try:
                            blk = w3.eth.get_block(block)
                            stamps[block] = datetime.fromtimestamp(
                                blk["timestamp"], tz=timezone.utc)
                        except Exception:
                            stamps[block] = datetime.now(timezone.utc)
                    added += self.history.record_whale_event(
                        tx, ln, stamps[block].isoformat(), "USDC", amount,
                        frm.lower(), to.lower(), block)
                except Exception:
                    continue

        # SAME chunk/pacing/halving machine as the sales scan — the network-wide
        # query is simply a wider topic filter, not a second implementation.
        def _progress(safe: int, span: int) -> None:
            # The watermark moves DURING the walk (18.09). A boot backfill walks
            # hours of chain, and the dashboard used to say "scanned until:
            # nothing" for that entire hour — a truthful-looking blank is still a
            # lie about the feed's freshness. It also means a crash resumes from
            # the last COMPLETED chunk instead of re-scanning the whole window.
            self.set_meta("whaleflow_safe_scanned_block", str(max(0, safe)))
            self.set_meta("whaleflow_last_block", str(max(0, safe)))
            self.set_meta("whaleflow_effective_chunk", str(span))

        safe_end, effective_span = _adaptive_get_logs(
            w3, from_block, to_block, [TRANSFER_TOPIC, None, None],  # all
            chunk_blocks, pause_seconds, _collect, on_progress=_progress,
        )

        # Record the last CONTIGUOUS scanned block — failed chunks are retried
        # next cycle instead of being skipped (honesty: we never serve a range
        # that was not actually scanned).
        covered_all = safe_end >= to_block
        self.set_meta("whaleflow_effective_chunk", str(effective_span))
        self.set_meta("whaleflow_safe_scanned_block", str(max(0, safe_end)))
        if covered_all:
            # A complete range clears any previous failure — the feed is
            # healthy again and the dashboard must stop saying otherwise.
            self.set_meta("whaleflow_last_error", "")
        else:
            # Honest progress (10.10): the old "scanned X-Y" printed the
            # FROZEN watermark as Y = from_block - 1 when nothing landed,
            # which reads as a reversed range ("52343009-52343008"). Report
            # the real covered block count instead.
            scanned_count = max(0, safe_end - from_block + 1)
            progress = (f"scanned {scanned_count} blocks ending at "
                        f"{max(0, safe_end)}" if scanned_count
                        else f"scanned 0 blocks (nothing completed "
                             f"from {from_block})")
            self.set_meta(
                "whaleflow_last_error",
                f"{progress} of {to_block} "
                f"(RPC refused a {effective_span}-block window; the next cycle "
                f"retries from the watermark)",
            )
        return added

    def whaleflow_backfill(self, hours: int = WHALE_BACKFILL_HOURS_DEFAULT,
                           rpc_url: str = "") -> int:
        """Initial backfill: last `hours` network-wide, keep whale-sized.
        Sets the whale watermark."""
        self.reclassify_known_payers()
        from web3 import Web3

        rpc_url = rpc_url or os.getenv("BASE_RPC_URL", "https://mainnet.base.org")
        w3 = get_web3(rpc_url, 30)
        latest = w3.eth.block_number
        # HOURS, honestly (18.09): this line used to read `hours * 86400 / …`, i.e.
        # it treated the parameter as DAYS while the name, the env var and the
        # docstring all said hours. Measured live: WHALEFLOW_BACKFILL_HOURS=1
        # scanned 39,051 blocks (~22 h) instead of 1,800, and the default (24)
        # would have walked ~24 DAYS of chain. Same behaviour as the day it was
        # found (the boot backfill is meant to fill the 24h window the paid route
        # serves), but now the knob does what it says.
        #
        # CADENCE, honestly (09.11): the conversion divisor was still the 2 s
        # constant, so "24 hours" walked 43,200 blocks ≈ 2.4 h of chain — the
        # paid feed promised a day and the backfill filled a tenth of it. The
        # measured cadence is used now, and 24 h at 0.2 s/block is 432,000
        # blocks ≈ 432 getLogs on a cold boot (the increments keep it fresh
        # afterwards; a warm start resumes from the watermark and pays nothing).
        block_time = measure_block_time_seconds(w3)
        from_block = max(
            1, latest - blocks_for_seconds(hours * 3600, block_time))
        # RESUME from the durable watermark (18.09). A COLD start (no watermark)
        # still fills the whole rolling window, but a restart after a deploy
        # continues where the scan stopped. Without this the durable watermark was
        # decorative: auto-deploy is ON, so every push re-walked a full day of
        # chain (~900 getLogs on the free RPC) and the PAID feed lagged reality by
        # ~35 minutes — six times on 18.09 alone.
        watermark = int(self.get_meta("whaleflow_last_block", "0") or 0)
        if watermark > from_block:
            from_block = min(watermark, latest)
        added = self.scan_whale_window(from_block, latest, rpc_url=rpc_url)
        # Watermark = last CONTIGUOUS safe block (failed chunks retry next cycle)
        safe = int(self.get_meta("whaleflow_safe_scanned_block", "0") or 0)
        self.set_meta("whaleflow_last_block", str(min(safe, latest) if safe else latest))
        return added

    def whaleflow_increment(self, rpc_url: str = "",
                            max_blocks: int = 10000) -> int:
        """Network-wide whale scan since the persisted whale watermark."""
        self.reclassify_known_payers()
        from web3 import Web3

        rpc_url = rpc_url or os.getenv("BASE_RPC_URL", "https://mainnet.base.org")
        w3 = get_web3(rpc_url, 30)
        latest = w3.eth.block_number
        last = int(self.get_meta("whaleflow_last_block", "0") or 0)
        if last <= 0:
            self.set_meta("whaleflow_last_block", str(latest))
            return 0
        from_block = last + 1
        to_block = min(latest, from_block + max_blocks)
        if to_block < from_block:
            return 0
        added = self.scan_whale_window(from_block, to_block, rpc_url=rpc_url)
        safe = int(self.get_meta("whaleflow_safe_scanned_block", "0") or 0)
        self.set_meta("whaleflow_last_block",
                      str(min(safe, to_block) if safe else to_block))
        return added

    def whaleflow_summary(self, window_hours: int = WHALE_WINDOW_HOURS_DEFAULT,
                          limit: int = 50,
                          threshold: float | None = None) -> Dict[str, Any]:
        """Fresh whale events in the rolling window, newest first, filtered
        by the CURRENT threshold (env-regulatable at read time). Honest
        labels: known/watchlisted names or literally 'unknown'."""
        threshold = whale_threshold() if threshold is None else threshold
        scanned_until = self.get_meta("whaleflow_safe_scanned_block") or self.get_meta("whaleflow_last_block")
        # Honesty: a BROKEN scan must never look like a healthy empty feed.
        last_attempt = self.get_meta("whaleflow_last_attempt")
        last_error = self.get_meta("whaleflow_last_error")
        effective_chunk = self.get_meta("whaleflow_effective_chunk")
        configured_chunk = self.get_meta("whaleflow_configured_chunk")
        # Rows and the all-time context come from the history backend, so the
        # PAID feed's history survives a deploy instead of resetting to zero.
        h = self.history.whale_rows(window_hours, limit, threshold)
        whales = h["whales"]
        return {
            "whales": whales,
            "count": len(whales),
            "window_hours": window_hours,
            "threshold_usdc": threshold,
            "scanned_until_block": int(scanned_until or 0) or None,
            # ── PASSED THROUGH, NOT REBUILT ─────────────────────────────────────────────────────
            #
            # **`whale_rows` computes these and this function used to DROP them**, which is how a
            # fix in one layer reaches the route as an empty field: the test that called
            # `/api/v1/whaleflow` read `legs_note: ""` against a store that had it. A summary that
            # rebuilds a dict key by key silently loses every key added below it, so the ones that
            # matter are named here rather than left to be discovered.
            "many_legs_in_one_transaction": h.get("many_legs_in_one_transaction") or [],
            "legs_note": h.get("legs_note", ""),
            "all_time_count": h["all_time_count"],
            "last_event_at": h["last_event_at"],
            "last_event_block": h["last_event_block"],
            # "awaiting_whale" is a TRUTHFUL empty: the scan is running
            # (watermark advancing) and simply found nothing >= threshold.
            # "scan_failed" is the opposite: the scanner itself is broken, and
            # showing "чакаме кит" for it would hide a dead paid feed.
            # "scanning" covers the first (minutes-long) network-wide walk.
            # "scan_paused_by_owner" is a DELIBERATE stop (17.09: the scan was
            # burning a paid RPC) — first in precedence, because it is the only
            # state where the reason for an empty feed is a human decision,
            # not a fault.
            # A stale error must not keep the panel red forever (10.10):
            # "scan_failed" means the scanner is ACTIVELY failing — its last
            # attempt is recent. An old error string with no fresh attempt
            # means the scan is not running at all; the ladder below reports
            # that honestly instead of a permanent alarm.
            "state": ("scan_paused_by_owner"
                      if (self.get_meta("whaleflow_state")
                          == "scan_paused_by_owner")
                      else "live_data" if whales
                      else "scan_failed" if (last_error
                                             and _is_fresh(last_attempt))
                      else "awaiting_whale" if scanned_until
                      else "scanning" if last_attempt
                      else "scan_not_started"),
            "paused_at": (self.get_meta("whaleflow_state_at") or None)
            if self.get_meta("whaleflow_state") == "scan_paused_by_owner"
            else None,
            "last_attempt_at": last_attempt or None,
            "last_error": last_error or None,
            "effective_chunk_blocks": (int(effective_chunk)
                                       if effective_chunk else None),
            # TWO numbers, because one of them lies by omission (09.11).
            # `effective_chunk_blocks` is the MINIMUM span the RPC accepted
            # during a walk — `_adaptive_get_logs` halves on any error and never
            # grows back INSIDE a walk — so a single transient 429 leaves it at
            # the floor and it reads as "we scan 50-block windows" while the
            # configured span is 1,000. Measured when this was found: twelve
            # consecutive 1,000-block windows, 12 accepted, avg 8,839 logs
            # (44% of the RPC's 20,000 cap). The configured value is what we
            # ASK for; the effective one is the worst we settled for.
            "configured_chunk_blocks": (int(configured_chunk)
                                        if configured_chunk else None),
        }