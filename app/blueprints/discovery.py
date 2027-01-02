"""
Discovery blueprint: x402 / OpenAPI / llms.txt / MCP / health endpoints.

These routes are the machine-readable discovery layer for AI agents and
monitoring. They are intentionally free (no x402 paywall) so the service
can be indexed and health-checked without payment.

Routes extracted from main.py (audit item #5, 2026-08-24):
  - GET /health
  - GET /.well-known/x402.json
  - GET /openapi.json
  - GET /llms.txt
  - GET /mcp.json
  - GET /api/mcp/manifest

Lazy import pattern: shared state and helpers live in main.py; each route
imports them at request time to avoid circular imports at module load.
"""
from __future__ import annotations

import html
import json
import logging
import os
import queue
import secrets
import threading
import time
from datetime import datetime, timedelta, timezone

from flask import Blueprint, Response, current_app, jsonify, request

# ── GLAMA ROUTER: the tools we sell there, and the key that proves a call is one of its (01.01.2027) ──
#
# *Glama Router charges its own buyers out of their Glama balance and pays the seller 80% monthly, and it
# sends `X-Glama-Key` with every call a buyer pays for.* Its requirement, in its own words: **"Have the tools
# you sell check for it … Refuse the call if they differ, if the header is missing, or if `GLAMA_KEY` is not
# set."**
#
# **OPT-IN BY ENVIRONMENT, DELIBERATELY.** *An empty `GLAMA_SOLD_TOOLS` sells nothing and enforces nothing,
# so a missing key cannot turn a working tool into a refused one by accident* — the day a tool is listed with
# them is the day it starts asking for their key, and not before.
GLAMA_SOLD_TOOLS = frozenset(
    name.strip() for name in (os.getenv("GLAMA_SOLD_TOOLS", "") or "").split(",") if name.strip())

#: Where a refused caller is sent. *The template is Glama's own, from its seller instructions, and it is
#: configurable because the seller slug in it is theirs to change and not ours to guess.*
GLAMA_SELLER_TOOL_URL = ((os.getenv("GLAMA_SELLER_TOOL_URL", "") or "").strip()
                         or "https://glama.ai/router/sellers/kristo-intelligence-base/tools/")
if not GLAMA_SELLER_TOOL_URL.endswith("/"):
    GLAMA_SELLER_TOOL_URL += "/"

#: The refusal, with the tool's name at the end — Glama's wording, not a paraphrase of it.
GLAMA_REFUSAL = "This tool is paid per call. Get it at %s%s"


#: THE WALLET PROOF, AND WHY IT IS A SIGNATURE RATHER THAN THE ADDRESS (13.12.2026).
#:
#: SealKeeper's rule, quoted from their own page: *"Each entry of `ownershipProofs` is a signature over the
#: origin of the file's URL… On an EVM network, sign the message with EIP-191 `personal_sign`, using the key
#: of your `payTo` wallet. The proof is `0x` and 130 hex digits."* And: **"A bare address proves nothing."**
#:
#: This file served `[X402_RECEIVER_ADDRESS]` — a bare address in the field that asks for a signature —
#: which is why SealKeeper reported *"Prove your pay-to wallet · Not proved yet"* while every other Silver
#: step was met.
#:
#: The message is the ORIGIN and nothing else: for
#: `https://kristo-intelligence-api.onrender.com/.well-known/x402` the signed text is
#: `https://kristo-intelligence-api.onrender.com`, with no path and no trailing slash. It was computed once,
#: offline, from `secrets/receiver_key.txt`, and is shipped as a public constant because **a signature is not
#: a secret** and the key is not on the production host. Anyone can verify it recovers to the receiver —
#: including the test beside it, which needs no key at all.
#:
#: IF THE SERVICE EVER MOVES TO ANOTHER ORIGIN, THIS MUST BE RE-SIGNED: the message is the origin, so a new
#: domain invalidates the proof. That is the one maintenance rule attached to it.
X402_OWNERSHIP_PROOF = (
    "0xd93d5fc39cf60090e0cee18377e8f7556dd0b7aa3a59610cc55f3fbb3d21ffef40add4010d815de80285cdf66202471f9314237eb9672eb17410fa46408b52c61b"
)

# ── THE PAYOUT PROOF: `x402payto1`, signed by the receiving wallet (30.12.2026) ──
#
# WHY IT EXISTS, IN THE PROPOSAL'S OWN WORDS: *"A 402 names the `payTo` address, and the client has no
# independent way to know it belongs to the seller. If the response is rewritten in transit or on a
# compromised server, the agent pays someone else."* The **x402 Payout Proofs** draft lets a seller state
# which addresses are its own in a place an attacker who only controls the HTTP response cannot change.
#
# AND IT NAMES OUR SITUATION AS THE HARD CASE. The DNS route is `_x402-payto.<host>`, and the draft's own
# text says verifiers **MUST NOT** accept a record on a shared-hosting parent — *"anything in the private
# section of the Public Suffix List, e.g. `onrender.com`, `workers.dev`, `vercel.app`"* — *"because one
# customer's record there says nothing about another's subdomain".* **`onrender.com` is in that list
# (measured 30.12.2026 against the live Public Suffix List), our zone is Render's and not ours, and so
# section 3.2's well-known file is not a fallback for us — it is the only route we will ever have.**
#
# THE MESSAGE IS FIXED BY THE SPEC AND IS REPRODUCED HERE VERBATIM, because a signature whose text is not
# written down beside it is a signature nobody can re-derive: section 4, UTF-8, no trailing newline, and
# no `Network:` line because this proof is unscoped (one address, both our networks, same chain family):
#
#     x402 payout verification
#     <blank line>
#     Domain: kristo-intelligence-api.onrender.com
#     Pay-to: 0xb4fcf8ef52b5dc275924aed2bae94fe6cb7fc844
#     Issued: 2026-12-30
#
# THE KEY IS NOT ON THIS HOST, which is the draft's own security requirement: *"the signature comes from
# the payout wallet itself, not from a key on the API server… Signing a proof is a one-time, offline step,
# repeated only when rotating."* It was signed once, offline, by `scripts/sign_payto_proof.py` reading
# `secrets/receiver_key.txt`; the script refuses to sign if that key does not control the configured
# receiver, and `--check` re-verifies the result with no key at all.
#
# IF THE SERVICE MOVES TO ANOTHER HOST, THIS MUST BE RE-SIGNED — the domain is inside the signed text, so
# a new host name invalidates the proof rather than merely relocating it.
X402_PAYTO_PROOF_DOMAIN = "kristo-intelligence-api.onrender.com"
X402_PAYTO_PROOF_ISSUED = "2026-12-30"
X402_PAYTO_PROOF_SIGNATURE = (
    "0x0ed04e7d86142defadbc0c96f289815da7702d661594e334416df91a5ca9e96e0c7362216e43d1a547cf79b29bf2f844249094684564177fbba838033138aba81c"
)


def x402_payto_proof_message(domain: str, address: str, issued: str) -> str:
    """Section 4's message, rebuilt from the values that are published.

    Shared by the route, the test and `scripts/sign_payto_proof.py`'s logic, so the text a verifier
    reconstructs and the text that was signed cannot drift: *a second copy of a signed message is a
    signature that verifies here and nowhere else.*
    """
    return ("x402 payout verification\n"
            "\n"
            "Domain: %s\n"
            "Pay-to: %s\n"
            "Issued: %s" % (domain.lower(),
                            address.lower() if address.startswith("0x") else address,
                            issued))

discovery_bp = Blueprint("discovery", __name__)


# ── The health check's read budget ─────────────────────────────────────────
# WHY THESE EXIST. Render's deploy gate polls /health on the NEW instance and
# fails the deploy if it is not satisfied within its own timeout. Five deploys
# failed that way on 01–02.12.2026, each `update_failed` about fifteen and a
# half minutes in, while /health answered 200 from outside throughout — and
# Render's own log for one of them says both `==> Timed Out` and
# `==> Detected service running on port 10000`, which is a service that started
# and was never accepted.
#
# `_dependency_state()` is what /health calls, and it does two pieces of real
# store I/O: `crm_store.is_healthy()` (a `SELECT 1`, which a psycopg connect
# attempt can stretch to the 5s connect timeout) and three `get_meta` reads
# behind the shared link's lock. Those are the right things to ask on /ready and
# the wrong things to ask on a liveness check, because **a liveness check must
# not depend on a shared resource that another instance is holding**. Measured
# from outside at rest, /health took 450–1069 ms; under deploy contention the
# tail is the connect timeout, and a platform probe that waits five seconds for
# a database it does not need is a deploy that fails for no reason.
#
# So /health reads a cache, and the cache is refreshed with a budget. A stale
# answer is re-used rather than waited for, and the budget is short enough that
# the route cannot be the reason a deploy fails.
HEALTH_READ_BUDGET_SECONDS = max(
    0.05, float(os.getenv("KRISTO_HEALTH_READ_BUDGET_SECONDS", "0.3")))
#: Default ZERO on purpose, and production sets it. A non-zero TTL means /health
#: can report a dependency answer up to that many seconds old — which is the
#: right trade for a platform probe and the wrong one for a test that changes
#: `_wallet_state` and expects the next call to see it. Zero keeps every caller
#: honest; the bound above is what keeps the route fast either way.
HEALTH_CACHE_TTL_SECONDS = max(
    0.0, float(os.getenv("KRISTO_HEALTH_CACHE_TTL_SECONDS", "0")))

#: The last dependency read, and when it was taken. One writer at a time.
_DEPENDENCY_CACHE: dict = {"at": 0.0, "state": None}
_DEPENDENCY_CACHE_LOCK = threading.Lock()


def _memory_dependency_state():
    """The dependency picture from THIS process's memory and nothing else.

    Used when nothing has been read yet. It deliberately reports the database as
    not ready rather than guessing: "we have not looked" and "it is up" are
    different answers, and the caller can see which one it got from
    `database.checked_at`.
    """
    crm_ready, blockchain_ready, monitor_ready, wallet, backend = (
        _dependency_state(memory_only=True))
    return (crm_ready, blockchain_ready, monitor_ready, wallet, backend)


def _cached_dependency_state(budget: float | None = None):
    """`_dependency_state()` bounded by `budget` seconds, falling back to cache.

    Never waits longer than the budget for a fresh read. The read runs on a
    daemon thread so an abandoned one cannot hold the request open, and it is
    started only when the cache is stale, so the common path — a platform probe
    every thirty seconds against a ten-second TTL — is a dictionary read.
    """
    budget = HEALTH_READ_BUDGET_SECONDS if budget is None else budget
    now = time.monotonic()
    with _DEPENDENCY_CACHE_LOCK:
        cached = _DEPENDENCY_CACHE["state"]
        age = now - _DEPENDENCY_CACHE["at"]
    if cached is not None and age < HEALTH_CACHE_TTL_SECONDS:
        return cached

    box: dict = {}

    def _read():
        try:
            box["state"] = _dependency_state()
        except Exception:                                          # noqa: BLE001
            # A read that cannot answer is not an exception on the endpoint the
            # platform health-checks; the cache keeps whatever it had.
            log.debug("health: dependency read failed", exc_info=True)

    worker = threading.Thread(target=_read, daemon=True,
                              name="health-dependency-read")
    worker.start()
    worker.join(timeout=budget)
    if "state" in box:
        with _DEPENDENCY_CACHE_LOCK:
            _DEPENDENCY_CACHE["state"] = box["state"]
            _DEPENDENCY_CACHE["at"] = time.monotonic()
        return box["state"]
    if cached is not None:
        return cached
    return _memory_dependency_state()


def _dependency_cache_age():
    """Seconds since the last dependency read, or None if there has never been one."""
    with _DEPENDENCY_CACHE_LOCK:
        if _DEPENDENCY_CACHE["state"] is None:
            return None
        return round(max(0.0, time.monotonic() - _DEPENDENCY_CACHE["at"]), 3)


def _prime_dependency_cache():
    """Fill the cache in the background so the first probe does not pay for it.

    Started at import rather than at first request: Render begins polling as soon
    as the port is bound, and the first probe is the one that decides the deploy.
    """
    def _run():
        try:
            state = _dependency_state()
        except Exception:                                          # noqa: BLE001
            return
        with _DEPENDENCY_CACHE_LOCK:
            _DEPENDENCY_CACHE["state"] = state
            _DEPENDENCY_CACHE["at"] = time.monotonic()

    threading.Thread(target=_run, daemon=True,
                     name="health-cache-prime").start()


# ── Test-suite facts published on /validation ──────────────────────────────
# ONE place, deliberately. These two values used to be typed twice — once into
# the JSON facts block and once into the HTML panel — so /validation could (and
# did) keep advertising "550/550 tests green, last run 2026-10-30" long after the
# suite had grown past it. On a page whose entire job is to state facts someone
# can check, a stale count is the worst possible defect.
#
# UPDATE BOTH VALUES TOGETHER, AND `scripts/bump_suite_count.py` NOW WRITES BOTH.
#
# THE DATE HAD NO WRITER UNTIL 28.12.2026, AND THE NUMBER DID. *Measured live that day:
# `/validation` served `passed: 2204` next to `last_run: "2026-11-29"` -- four weeks apart,
# on a page whose entire job is to state facts someone can check.* **The count was guarded
# by a test that collects the suite; the date was guarded by nothing, so it stayed at the
# day somebody last remembered to type it.** Both are now sites in the same script, so the
# date moves whenever the count does, and `digits_stripped` already proves the rewrite
# changed nothing but the digits.
#
# *What this does NOT catch: a count that never moves while the tests keep changing. The
# count test catches that, which is why the date can safely ride along with it.*
SUITE_TESTS_PASSED = 2432
SUITE_LAST_RUN = "2027-01-01"

#: The uptime window this page publishes, as a dated measurement — not a live
#: counter. It lives here, next to the suite figures and for the same reason: the
#: page used to type "23 of 23 days green" into the HTML as well as into the JSON
#: facts, so the two could disagree, and the number never said when those 23 days
#: ended. Both read these now, and a test moves them to prove the HTML follows the
#: data rather than coincidentally matching it.
UPTIME_DAYS_GREEN = 23
UPTIME_DAYS_TOTAL = 23
UPTIME_MEASURED_TO = "2026-10-19"

#: The version this service reports about ITSELF — in the OpenAPI document, in
#: the MCP `initialize` handshake, and, through the generator, in the published
#: `server.json`. It used to be three different numbers at once: the OpenAPI
#: document said 6.0.0, the MCP handshake said 1.0.0, and `server.json` — the
#: artifact a registry actually publishes — said 6.2.0. A registry, an MCP
#: client or an agent that compares versions therefore saw us as OLDER than we
#: are and had no reason to re-read anything we had changed. That is a
#: visibility bug, not a cosmetic one.
#:
#: The x402 protocol version lives beside it in the manifest and is a different
#: thing; it is not this.
SERVICE_VERSION = "6.3.3"


def _sample_disclaimer(endpoint: str) -> str:
    """The price a free sample quotes must be the price its route charges.

    Every /sample route used to carry a typed "$0.005 USDC" in this sentence.
    When /api/v1/whaleflow moved to the $0.003 tier the other five were updated
    and that one was not, so the free sample handed to a prospective buyer
    overquoted the product by 67% — and a sample's disclaimer is the first thing
    that buyer reads. Generated from the price map now, so it cannot drift again.
    """
    from main import BASE_FEE_AMOUNT_USDC, X402_PRICE_MAP

    price = float(X402_PRICE_MAP.get(endpoint, BASE_FEE_AMOUNT_USDC))
    return ("Static example of the response schema for discovery and agents; live "
            "values require a paid call ($%.3f USDC, x402 on Base)." % price)


def _dearest_route_price() -> float:
    """The most expensive paid route — generated, never typed into prose."""
    from main import REAL_X402_ROUTES

    return max(float(route["price_usdc"]) for route in REAL_X402_ROUTES)


def _cheapest_route_price() -> float:
    """The cheapest paid route — generated, never typed into prose.

    A single flat "price per call" cannot be true for six routes with two
    different prices. When one has to be quoted anyway (an older field kept for
    compatibility, a headline, a tier), it must be the CHEAPEST, because the two
    ways of being wrong are not symmetrical: understating makes a payer send too
    little and get an honest 401 with their money untouched, while overstating
    makes them send too much and it is NOT refunded. The 402 response always
    states the exact amount, so the headline only ever needs to not overstate.
    """
    from main import REAL_X402_ROUTES

    return min(float(route["price_usdc"]) for route in REAL_X402_ROUTES)


def _route_price(endpoint: str) -> float:
    """The paywall's price for ONE paid route, from the paywall's own map.

    `X402_FEE_USDC` / `MICRO_FEE_USDC` are flat aliases. Quoting one of them for
    a route the paywall prices differently advertises a number we do not charge,
    and both are environment-overridable, so the only safe source is
    `X402_PRICE_MAP` — the same dict `_x402_paywall` reads to build the 402.
    This is the rule `_mcp_tools` already followed; it is shared now so a new
    surface cannot quietly go back to the alias.
    """
    from main import X402_FEE_USDC, X402_PRICE_MAP

    return float(X402_PRICE_MAP.get(endpoint, X402_FEE_USDC))


#: How long a successful dashboard chain read stays evidence that the chain is
#: reachable. The scan loop runs every 60s (KRISTO_DASHBOARD_SCAN_INTERVAL, floor
#: 30), so ten minutes tolerates nine consecutive missed cycles: long enough not to
#: flicker on one slow RPC call, short enough that a genuinely dead chain stops
#: being reported as readable.
SALES_SCAN_FRESH_SECONDS = 600


def _fresh_stamp(raw, now=None) -> bool:
    """Is this ISO stamp recent enough to count as proof of life?

    A missing, empty, unparseable or future stamp is NOT proof. An absence must
    never be promoted into a healthy dependency — the rule this audit applies to
    every other surface, and the one /health broke on 07.11 by reading memory that
    could never hold the stamp in the first place.
    """
    if not raw:
        return False
    try:
        stamp = datetime.fromisoformat(str(raw))
    except (TypeError, ValueError):
        return False
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=timezone.utc)
    age = ((now or datetime.now(timezone.utc)) - stamp).total_seconds()
    return 0 <= age <= SALES_SCAN_FRESH_SECONDS


def _sales_scan_is_fresh(wallet: dict, now=None) -> bool:
    """Did the in-process dashboard scan read the chain recently enough?"""
    return _fresh_stamp(wallet.get("sales_scan_ok_at"), now)


def _dependency_state(memory_only: bool = False):
    """Read the two dependencies of this service, and say how they are.

    Returns (crm_ready, blockchain_ready, monitor_ready, wallet, backend), where
    `wallet` also carries the SHARED-store stamps under `shared_*` keys.

    `memory_only=True` skips BOTH pieces of store I/O — the `is_healthy()` probe
    and the three `get_meta` reads — and answers from this process's memory. It is
    what /health uses, through `_cached_dependency_state()`, so that a liveness
    check cannot be held open by a shared link another instance is using. /ready
    and every other caller keep the full read, because readiness genuinely is
    about the dependencies and a 503 is the right answer when one is down.

    THE ANSWER CANNOT COME FROM THIS PROCESS'S MEMORY ALONE FOR /READY (07.11). The
    recommended deployment runs the background loops in a SEPARATE worker process —
    scripts/worker.py's own diagram: web is HTTP-only
    (`KRISTO_DISABLE_BACKGROUND_THREADS=true`), worker is background-only
    (`KRISTO_WORKER_MODE=true`), and POSTGRES is the shared state. `_wallet_state`
    is process-local, so in that topology the web process's copy can never hold the
    monitor's or the scan's stamps, and /health reported `blockchain.ready: false`
    with `last_block_checked: 0` for over fifteen hours while the worker was
    demonstrably scanning that same chain every minute and writing
    `last_scanned_block` into Postgres. The alarm was about where we looked.

    So each answer is: this process's memory OR the shared store, whichever proves
    liveness. The `__main__` dance stays for the single-process case (the lazy
    `import main` copy keeps its defaults because the env guard skips its threads,
    and reading it reports a false "degraded").

    `blockchain_ready` answers "is the chain reachable" — the dependency, and what
    callers act on. `monitor_ready` answers "is the dedicated payment monitor
    running" — one component, with a redundant sibling. Reporting only the second
    as if it were the first cried wolf; reporting only the first would hide a real
    monitor failure. Both are published so neither can hide the other.

    Every read is defensive: this is the pair of endpoints that has to keep
    answering while the thing being read is broken, so a store that cannot report
    its own backend must not turn into an exception here.
    """
    import sys as _sys

    _entry = _sys.modules.get("__main__")
    if str(getattr(_entry, "__file__", "") or "").replace("\\", "/").rsplit("/", 1)[-1] == "main.py":
        _lock = _entry._lock
        _wallet_state = _entry._wallet_state
        crm_store = _entry.crm_store
        dashboard_db = getattr(_entry, "dashboard_db", None)
        heartbeat_keys = (
            getattr(_entry, "MONITOR_HEARTBEAT_KEY", "monitor_heartbeat_at"),
            getattr(_entry, "MONITOR_HEARTBEAT_BLOCK_KEY", "monitor_heartbeat_block"),
            getattr(_entry, "SALES_SCAN_HEARTBEAT_KEY", "sales_scan_heartbeat_at"),
            getattr(_entry, "RETENTION_HEARTBEAT_KEY", "request_log_retention_at"),
            getattr(_entry, "RETENTION_REMOVED_KEY",
                    "request_log_retention_removed"),
            getattr(_entry, "ROLLUP_HEARTBEAT_KEY", "request_log_rollup_at"),
            getattr(_entry, "ROLLUP_CALLS_KEY", "request_log_rollup_calls"),
            getattr(_entry, "ROLLUP_BUCKETS_KEY", "request_log_rollup_buckets"),
            getattr(_entry, "ROLLUP_ERROR_KEY", "request_log_rollup_error"),
            getattr(_entry, "WHALE_ROLLUP_HEARTBEAT_KEY", "whaleflow_rollup_at"),
            getattr(_entry, "WHALE_ROLLUP_MOVEMENTS_KEY", "whaleflow_rollup_movements"),
            getattr(_entry, "WHALE_ROLLUP_BUCKETS_KEY", "whaleflow_rollup_buckets"),
            getattr(_entry, "WHALE_ROLLUP_ERROR_KEY", "whaleflow_rollup_error"),
        )
    else:
        from main import _lock, _wallet_state, crm_store, dashboard_db
        from main import (MONITOR_HEARTBEAT_KEY, MONITOR_HEARTBEAT_BLOCK_KEY,
                          SALES_SCAN_HEARTBEAT_KEY, RETENTION_HEARTBEAT_KEY,
                          RETENTION_REMOVED_KEY, ROLLUP_HEARTBEAT_KEY,
                          ROLLUP_CALLS_KEY, ROLLUP_BUCKETS_KEY, ROLLUP_ERROR_KEY,
                          WHALE_ROLLUP_HEARTBEAT_KEY, WHALE_ROLLUP_MOVEMENTS_KEY,
                          WHALE_ROLLUP_BUCKETS_KEY, WHALE_ROLLUP_ERROR_KEY)
        heartbeat_keys = (MONITOR_HEARTBEAT_KEY, MONITOR_HEARTBEAT_BLOCK_KEY,
                          SALES_SCAN_HEARTBEAT_KEY, RETENTION_HEARTBEAT_KEY,
                          RETENTION_REMOVED_KEY, ROLLUP_HEARTBEAT_KEY,
                          ROLLUP_CALLS_KEY, ROLLUP_BUCKETS_KEY, ROLLUP_ERROR_KEY,
                          WHALE_ROLLUP_HEARTBEAT_KEY, WHALE_ROLLUP_MOVEMENTS_KEY,
                          WHALE_ROLLUP_BUCKETS_KEY, WHALE_ROLLUP_ERROR_KEY)
    from config import BASE_CHAIN_ID

    try:
        crm_ready = False if memory_only else bool(crm_store.is_healthy())
    except Exception:
        # An unreachable store answers "not ready", it does not take /health down.
        crm_ready = False
    with _lock:
        wallet = dict(_wallet_state)

    # The shared store, where the worker process publishes the same facts. Read
    # defensively and in one place: a store that cannot answer yields no evidence
    # rather than an exception on the endpoint the platform health-checks.
    #
    # Skipped entirely when `memory_only`, which is the whole point of that flag:
    # these three reads queue behind the shared link's lock, and a liveness check
    # has no business queueing behind a resource another instance is holding.
    monitor_key, monitor_block_key, scan_key, retention_key, retention_removed_key = (
        heartbeat_keys[:5])
    (rollup_key, rollup_calls_key, rollup_buckets_key, rollup_error_key) = (
        heartbeat_keys[5:9])
    # The whale four (31.12.2026). A SEPARATE SLICE, not more names in the one above: the two rollups
    # fail independently, and a reader that took them from one set of keys could not tell which pass
    # the numbers came from. *The slices are positional, so `tests/test_the_rollup_outlives_the_rows.py`
    # asserts that each store's keys land in the group its block reads — a silent off-by-one here would
    # publish the traffic counts under the whale heading.*
    (whale_rollup_key, whale_rollup_movements_key, whale_rollup_buckets_key,
     whale_rollup_error_key) = heartbeat_keys[9:13]
    # The IN-PROCESS stamps first. `_wallet_state` is keyed by the same names, so
    # they are already in `wallet` — captured here before the shared reads below
    # overwrite the keys, because the shared read is the one that can be skipped
    # (`memory_only`) and the local one is the one that cannot.
    local_retention_at = wallet.get(retention_key)
    local_retention_removed = wallet.get(retention_removed_key)
    wallet["shared_monitor_heartbeat_at"] = None
    wallet["shared_monitor_heartbeat_block"] = None
    wallet["shared_sales_scan_heartbeat_at"] = None
    if not memory_only:
        try:
            if dashboard_db is not None:
                wallet["shared_monitor_heartbeat_at"] = (
                    dashboard_db.get_meta(monitor_key, "") or None)
                wallet["shared_monitor_heartbeat_block"] = (
                    dashboard_db.get_meta(monitor_block_key, "") or None)
                wallet["shared_sales_scan_heartbeat_at"] = (
                    dashboard_db.get_meta(scan_key, "") or None)
                # The shared stamp WINS when it exists: in the split deployment
                # the pass runs in the worker and this route runs in the web
                # process, which is the whole reason it is persisted.
                wallet[retention_key] = (
                    dashboard_db.get_meta(retention_key, "")
                    or local_retention_at)
                wallet[retention_removed_key] = (
                    dashboard_db.get_meta(retention_removed_key, "")
                    or local_retention_removed)
                # ── the rollup stamps (31.12.2026) ───────────────────────────
                # The same rule as the retention stamp above, and the failure is
                # written down rather than implied: `ok` is False when the last
                # attempt carried an error, and the error's own words travel with
                # it. A rollup that failed means request_log is NOT being trimmed,
                # which is a storage risk that must not read as a healthy pass.
                wallet[rollup_key] = (
                    dashboard_db.get_meta(rollup_key, "") or wallet.get(rollup_key))
                wallet[rollup_calls_key] = (
                    dashboard_db.get_meta(rollup_calls_key, "")
                    or wallet.get(rollup_calls_key))
                wallet[rollup_buckets_key] = (
                    dashboard_db.get_meta(rollup_buckets_key, "")
                    or wallet.get(rollup_buckets_key))
                wallet[rollup_error_key] = (
                    dashboard_db.get_meta(rollup_error_key, "")
                    or wallet.get(rollup_error_key) or "")
                # ── the whale rollup stamps (31.12.2026) ─────────────────────
                # Same rule again, on the other table we delete. Read from the shared store first for
                # the same reason: the pass runs in whichever process started, and `/health` may be
                # answered by the other one.
                wallet[whale_rollup_key] = (
                    dashboard_db.get_meta(whale_rollup_key, "")
                    or wallet.get(whale_rollup_key))
                wallet[whale_rollup_movements_key] = (
                    dashboard_db.get_meta(whale_rollup_movements_key, "")
                    or wallet.get(whale_rollup_movements_key))
                wallet[whale_rollup_buckets_key] = (
                    dashboard_db.get_meta(whale_rollup_buckets_key, "")
                    or wallet.get(whale_rollup_buckets_key))
                wallet[whale_rollup_error_key] = (
                    dashboard_db.get_meta(whale_rollup_error_key, "")
                    or wallet.get(whale_rollup_error_key) or "")
        except Exception:
            pass
    # Aged HERE rather than in the route, so `/health` stays a dictionary read of
    # an already-computed picture — the property that stopped five deploys failing
    # on a database another instance was holding (see the route's docstring).
    try:
        from main import _retention_state
        wallet["retention_block"] = _retention_state(
            wallet.get(retention_key), wallet.get(retention_removed_key))
    except Exception:                                              # noqa: BLE001
        wallet["retention_block"] = None
    try:
        from main import _rollup_state
        wallet["rollup_block"] = _rollup_state(
            wallet.get(rollup_key), wallet.get(rollup_calls_key),
            wallet.get(rollup_buckets_key), wallet.get(rollup_error_key))
    except Exception:                                              # noqa: BLE001
        wallet["rollup_block"] = None
    try:
        # The same function with a different unit — *the count travels with the noun, so a reader of
        # `/health` cannot mistake 53 whale movements for 53,000 page requests.*
        from main import _rollup_state
        wallet["whale_rollup_block"] = _rollup_state(
            wallet.get(whale_rollup_key), wallet.get(whale_rollup_movements_key),
            wallet.get(whale_rollup_buckets_key), wallet.get(whale_rollup_error_key),
            unit="movements")
    except Exception:                                              # noqa: BLE001
        wallet["whale_rollup_block"] = None


    memory_monitor_ready = bool(
        wallet.get("rpc_connected")
        and wallet.get("chain_id") == BASE_CHAIN_ID
        and wallet.get("receiver_valid")
    )
    monitor_ready = bool(memory_monitor_ready
                         or _fresh_stamp(wallet.get("shared_monitor_heartbeat_at")))
    # The chain is readable if ANY scanner proves it, in ANY process.
    blockchain_ready = bool(
        monitor_ready
        or _sales_scan_is_fresh(wallet)
        or _fresh_stamp(wallet.get("shared_sales_scan_heartbeat_at"))
    )
    return (crm_ready, blockchain_ready, monitor_ready, wallet,
            getattr(crm_store, "backend", "unknown"))


@discovery_bp.route("/health")
def health():
    """Service liveness check (free, no paywall).

    Liveness, and only liveness: this answers 200 whenever the process is alive to
    answer it, which is what platform health checks (Render, Docker) and the
    keep-alive loop act on. The state of the two dependencies is reported in the
    body — `status` is "degraded", and `database`/`blockchain` say which one — so
    the sentinel still raises its Telegram alert on a change. Readiness, the thing
    that is genuinely false when a dependency is down, is /ready.

    WHY IT NO LONGER READS THE STORE (02.12.2026). It used to call
    `_dependency_state()` directly, which does a `SELECT 1` through the CRM store
    and three `get_meta` reads behind the shared link. Five Render deploys failed
    on 01–02.12 with `update_failed` after fifteen and a half minutes, and Render's
    own log for one says both `==> Timed Out` and `==> Detected service running on
    port 10000` — a service that started and was never accepted. A platform probe
    waits for this route, this route waited for a database another instance was
    holding, and the deploy failed for a reason that had nothing to do with the
    code being deployed.

    It now reads a cache that a bounded background read fills, so the route cannot
    be held open by a shared resource at all. The dependency picture is still in
    the body and `read_seconds_ago` says how old it is, so nothing is hidden and
    the stale case is distinguishable from the down case.

    Why the code changed (F-10 in docs/PERFORMANCE_AND_ARCHITECTURE_AUDIT.md, and
    the audit's own recommendation 9): this used to answer 503 when the database
    was unreachable. A restart cannot repair a database, so the only things a 503
    bought were a cold start and this service being marked down. Measured with the
    store unreachable: /health was the only endpoint of eighteen that changed —
    /validation, /llms.txt, /mcp.json, /sitemap.xml, /robots.txt, /agents.json,
    /openapi.json and /mcp all still answered 200, because none of them needs a
    database. Discovery is the surface that has to stay up for anyone to find us at
    all, and it was being taken down to no purpose. Blockchain connectivity was
    already reported informationally for exactly this reason; the database is now
    treated the same way.
    """
    crm_ready, blockchain_ready, monitor_ready, wallet, backend = (
        _cached_dependency_state())
    return jsonify(
        status="ok" if crm_ready and blockchain_ready else "degraded",
        service="up",
        database={"backend": backend, "ready": crm_ready},
        # OUTSIDE the `database` block on purpose. `database` describes the
        # database, and its exact shape is asserted by
        # tests/test_integration.py::test_health_endpoint — a contract worth
        # keeping. How old this reading is is a property of the health response,
        # not of the database, so it lives here. `source` says whether the answer
        # came from a store read or from memory alone, which is the difference
        # between "the database is down" and "we have not managed to look yet".
        dependencies_read={
            "seconds_ago": _dependency_cache_age(),
            "source": "store" if _dependency_cache_age() is not None else "memory",
        },
        blockchain={
            "ready": blockchain_ready,
            "network": wallet.get("network", "Base Mainnet"),
            "chain_id": wallet.get("chain_id"),
            "fee_receiver": wallet.get("fee_receiver"),
            # `ready` above answers "is the chain reachable". This answers "did the
            # dedicated payment monitor start", which is a different question about
            # one redundant component. Both are reported so the split cannot hide a
            # monitor failure — see _dependency_state for why they were separated.
            "monitor_ready": monitor_ready,
            # The other scanner's proof of life, and how far it has read. If
            # monitor_ready is false and this is recent, the chain is demonstrably
            # fine and the alarm is about the monitor, not about Base.
            #
            # These report the FRESHEST evidence from either place the fact can live
            # — this process's memory or the shared store the worker writes — because
            # in the split deployment only the latter is ever populated here.
            "sales_scan_ok_at": (wallet.get("shared_sales_scan_heartbeat_at")
                                 or wallet.get("sales_scan_ok_at")),
            "sales_scan_block": wallet.get("sales_scan_block") or 0,
            # ── WHICH HALF IS EMPTY (02.12.2026) ──────────────────────────────
            # The line above reports the freshest of TWO sources, so a null says
            # "no evidence" without saying where the evidence is missing. Measured
            # 02.12: `/health` answered `sales_scan_ok_at: null` with
            # `sales_scan_block: 0` — the DEFAULTS in `main.py`, i.e. "never
            # published" — while the service log showed four successful
            # `Dashboard retro scan: …` passes inside the same window. An outside
            # reviewer read that surface, wrote "possibly never scanned", and had
            # no way to tell the two cases apart.
            #
            # Each source is now reported SEPARATELY and as an explicit `null`
            # rather than omitted, so the next reader can distinguish a scan that
            # never reported from a store that cannot be read — which is the
            # difference between a broken loop and a broken link to it.
            "sales_scan_ok_at_local": wallet.get("sales_scan_ok_at"),
            "shared_sales_scan_heartbeat_at":
                wallet.get("shared_sales_scan_heartbeat_at"),
            "shared_monitor_heartbeat_at":
                wallet.get("shared_monitor_heartbeat_at"),
            # WHY the monitor is not ready. Redacted at write time (redact_rpc):
            # a paid endpoint carries its api key in the path. Publishing it here
            # is the difference between an alarm and an alarm with a cause.
            "rpc_error": wallet.get("rpc_error"),
            "monitor_heartbeat_at": (wallet.get("shared_monitor_heartbeat_at")
                                     or wallet.get("last_check_time")),
            # Where the payment monitor has scanned up to, and when it last
            # looked. Added because there was no way to see this from outside at
            # all: the figure lives in the paid /api/stats wallet block, so nobody
            # - including us - could tell whether the thing that detects incoming
            # payments was keeping up or had silently stopped.
            #
            # Read from this process's memory plus one bounded shared-store read
            # (the same kind crm_store.is_healthy() above already does). Deliberately
            # NOT an RPC call: /health is what the platform restarts us on.
            "monitor": {
                "last_block_checked": (wallet.get("last_block_checked")
                                       or int(wallet.get("shared_monitor_heartbeat_block") or 0)),
                "last_check_time": (wallet.get("last_check_time")
                                    or wallet.get("shared_monitor_heartbeat_at")),
            },
        },
        # ── THE BOUND ON `request_log` (03.12.2026) ────────────────────────────
        # `request_log` is the only table with no natural limit; what limits it is
        # a DELETE that runs ONCE, at process start. Until today the only evidence
        # that the bound held was the shape of the data — measured 03.12: 1,121,511
        # rows, 5,277 older than 30 days, none older than 60, the oldest at exactly
        # 30.0 days, which is the signature of a pass that ran at the last boot.
        #
        # That is an assumption about restarts, and nothing was watching it. Here
        # it is watched: `overdue` is true when the stamp is older than
        # `KRISTO_RETENTION_OVERDUE_HOURS` (48 by default) or when there is no
        # stamp at all, and `reason` says which. `overdue: null` means the
        # dependency read has not run yet — NOT "false" — because "we have not
        # looked" and "it is fine" are different answers, which is the same
        # distinction `dependencies_read.source` already makes.
        retention=(wallet.get("retention_block") or {
            "last_run_at": None,
            "removed": None,
            "age_hours": None,
            "overdue": None,
            "reason": "the dependency read has not run yet",
        }),
        # ── THE AGGREGATE THAT MAKES THE BOUND HONEST (31.12.2026) ────────────
        # The 30-day horizon above deletes rows that cannot be re-read from anywhere. What makes that
        # acceptable is `request_log_daily`: one permanent row per day, path, source, status and
        # traffic-class, written BEFORE the deletion and never deleted itself. So this block is not
        # decoration — **`ok: false` means the last rollup failed, the deletion was therefore skipped,
        # and the bound on request_log is not being held.** *A reader has to be able to see both halves
        # in one place, or the same endpoint would report a healthy retention pass over a stream whose
        # information is being thrown away.*
        rollup=(wallet.get("rollup_block") or {
            "last_run_at": None,
            "counted": None,
            "unit": "rows",
            "buckets": None,
            "ok": None,
            "overdue": None,
            "age_hours": None,
            "reason": "the dependency read has not run yet",
        }),
        # ── THE SAME TWO HALVES FOR THE WHALE FEED (31.12.2026) ───────────────
        # `purge_old_whale_events` deletes at 30 days on the same boot pass, so it has the same hole
        # and the same answer: the aggregate is written first, the deletion is skipped if it failed,
        # and this block is where a reader can see which of the two happened. `unit` says `movements`
        # because a whale movement and a page request are not interchangeable counts, and because the
        # threshold those movements were counted at lives in the table's key rather than here.
        whale_rollup=(wallet.get("whale_rollup_block") or {
            "last_run_at": None,
            "counted": None,
            "unit": "movements",
            "buckets": None,
            "ok": None,
            "overdue": None,
            "age_hours": None,
            "reason": "the dependency read has not run yet",
        }),
    ), 200


@discovery_bp.route("/ready")
def ready():
    """Readiness (free, no paywall): 200 only when both dependencies are usable.

    This is the honest half of the pair that /health used to conflate. 503 here
    means "do not send me traffic" and is the correct answer while the database or
    the chain connection is unusable; it is separate from liveness precisely so a
    database blip cannot trigger a restart that cannot fix it.

    Kept separate rather than deleted because something should still be able to ask
    the question, and because a monitor that wants to alert on readiness now has a
    status code to read instead of parsing prose.

    Do NOT point the platform health check at this route. Its 503 is addressed to a
    load balancer deciding whether to send traffic, and a restart cannot repair a
    database or a rate-limited public RPC any more than it could before - pointing a
    restarter here would recreate F-10 under a new name. /health is the route for
    that, and it is liveness only on purpose.
    """
    crm_ready, blockchain_ready, monitor_ready, wallet, backend = _dependency_state()
    ready_now = bool(crm_ready and blockchain_ready)
    return jsonify(
        ready=ready_now,
        status="ready" if ready_now else "not_ready",
        service="up",
        database={"backend": backend, "ready": crm_ready},
        blockchain={"ready": blockchain_ready, "chain_id": wallet.get("chain_id"),
                    "monitor_ready": monitor_ready},
    ), 200 if ready_now else 503


@discovery_bp.route("/validation")
def validation():
    """Public validation page (free, no paywall): checkable facts only.

    HTML by default; JSON when the client sends Accept: application/json.
    Every figure is either derived from the live route table (the price range)
    or an externally linked record (third-party audit) — the page states facts
    and points at sources, nothing promotional.
    """
    from main import REAL_X402_ROUTES

    # The page used to publish a single "price_usd_per_call" taken from
    # KRISTO_SIGNAL_PRICE, so it advertised $0.003 while four of the six routes
    # charge $0.005 — a buyer who read the trust page and then called /api/stats
    # was billed 67% more than the page promised. It also called those prices
    # "unchanged since launch", which was never true: /api/sales was $0.05 on
    # 2026-08-29. A trust page does not get to round its own price down.
    _prices = sorted(float(route["price_usdc"]) for route in REAL_X402_ROUTES)
    price_floor, price_ceiling = (_prices[0], _prices[-1]) if _prices else (0.0, 0.0)
    # Counted, not typed. This note read "six routes across two tiers" while the
    # page below it headed the same table "7 live x402 routes" and the tiers were
    # three — the trust page contradicting itself two paragraphs apart.
    _route_count = len(REAL_X402_ROUTES)
    _tier_count = len(set(_prices))

    # health() returns (response, code) — unwrap before reading the payload.
    hv = health()
    h = (hv[0] if isinstance(hv, tuple) else hv).get_json() or {}
    status = h.get("status") or "unknown"
    audit = {
        "date": "2026-10-18",
        "source": "Reddit",
        "transfers": 20,
        "total_usdc": 0.225,
        "result": "exact match with our ledger",
        "report": ("https://x402.nsgoods.org/proof/"
                   "payability-report-2026-10-18.json"),
    }
    facts = {
        "status": "operational" if status == "ok" else status,
        "uptime": {"days_green": UPTIME_DAYS_GREEN,
                   "days_total": UPTIME_DAYS_TOTAL,
                   "measured_to": UPTIME_MEASURED_TO},
        "price_usd_per_call_min": price_floor,
        "price_usd_per_call_max": price_ceiling,
        "price_note": (f"{_route_count} routes across {_tier_count} tiers; "
                       "the exact atomic amount is "
                       "stated in every 402 challenge and per route in "
                       "endpoints[] below"),
        "third_party_audit": audit,
        "links": {
            "documentation": "/openapi.json",
            "quickstart": "/api/v1/quickstart",
            "payment_history": "/dashboard",
        },
        # x402 Trust — live values read from https://x402-trust.com/trust/search
        # on LAST_CHECKED (grades/scores/ids are their measurements, not ours).
        "x402_trust": {
            "profile": "https://x402-trust.com/endpoint/139372",
            "search": "https://x402-trust.com/trust/search?q=kristo",
            "badge": (
                '<a href="https://x402-trust.com/endpoint/139372">'
                '<img src="https://x402-trust.com/badge.svg?resource='
                'https%3A%2F%2Fkristo-intelligence-api.onrender.com%2Fapi'
                '%2Fstats" alt="x402 Trust — independent reliability grade, '
                'see the linked profile for the current value">'
                "</a>"
            ),
            "claim": "4/4 complete (Claim, Email confirmed, Domain file "
                     "seen, verified)",
            "scoring_note": (
                "Their published model, read from their leaderboard: "
                "0.45 × technical reliability + 0.30 × spec compliance "
                "+ 0.25 × economic reputation, where technical reliability is "
                "itself 0.45 × uptime + 0.40 × observed age + 0.15 × latency. "
                "The probes are theirs and the score is recomputed at least "
                "every 24 h, so the linked pages and the badge are the live "
                "values and are authoritative. This block used to describe a "
                "four-part model that appears nowhere on their site, and to "
                "type a per-endpoint grade list that went "
                "stale in the direction that flattered us: it said grade A on "
                "six routes while every live grade was B. We no longer "
                "re-publish somebody else's moving measurement."
            ),
            "leaderboard": "https://x402-trust.com/trust/leaderboard",
            "grades_live_at": (
                "https://x402-trust.com/trust/search?q=kristo"),
            "manage": (
                "https://x402-trust.com/verify/"
                "kristo-intelligence-api.onrender.com"),
        },
    }

    # ---- Нови секции за validation страницата (локални данни, без payment пипане) ----
    from datetime import datetime, timezone
    from main import _real_routes_payload
    _endpoints = []
    for _r in _real_routes_payload():
        _ep = _r.get("endpoint")
        _endpoints.append({
            "path": _ep,
            "name": _r.get("name", ""),
            "method": _r.get("method", "GET"),
            "price_usdc": float(_r.get("price_usdc", 0)),
        })
    facts["endpoints"] = _endpoints
    facts["wellknown_links"] = {
        "trust_file": "/.well-known/x402-trust.txt",
        "x402_discovery": "/.well-known/x402.json",
    }
    facts["test_suite"] = {
        "passed": SUITE_TESTS_PASSED, "total": SUITE_TESTS_PASSED,
        "framework": "pytest",
        "last_run": SUITE_LAST_RUN,
        "note": "%d/%d tests green; adversarial audit 23/23 (mystery-agent "
                "simulation)" % (SUITE_TESTS_PASSED, SUITE_TESTS_PASSED),
    }
    # Последните реални settled трансакции (on-chain USDC -> payTo, Base;
    # източник: eth_getLogs, 30.10.2026) — външни платеци, без нашия demo портфейл.
    facts["recent_payments"] = [
        {"settled_at": "2026-10-30T07:59Z", "amount_usdc": 0.005,
         "payer": "0x54e163e9b8edda194d83f46add921bfa5fc5f4e0",
         "label": "nohumans.directory · nohumans-scout",
         "tx": "0xfcfea4afd8c1fd3793a334c7c96ad194f83949d77728206da6ff5d218eea34ef"},
        {"settled_at": "2026-10-30T08:02Z", "amount_usdc": 0.005,
         "payer": "0x54e163e9b8edda194d83f46add921bfa5fc5f4e0",
         "label": "nohumans.directory · nohumans-scout",
         "tx": "0xeb209e4d84c8d3c96e00367812da7c6256bc5166d069f03deb2494fea745716b"},
        {"settled_at": "2026-10-30T08:02Z", "amount_usdc": 0.005,
         "payer": "0x54e163e9b8edda194d83f46add921bfa5fc5f4e0",
         "label": "nohumans.directory · nohumans-scout",
         "tx": "0x276c983e68d6c9391d6b58a44d3daa867f8dddb35ea93859d644980968148b96"},
        {"settled_at": "2026-10-30T11:20Z", "amount_usdc": 0.003,
         "payer": "0xa1d1c0cf717402ff3651aa4873ccf96410b01978",
         "label": "organic buyer",
         "tx": "0x7f8bcea72e6c3b2dfeb1912c48cb74daa8cf8bbbf7df9ccd1021236c6fb4102c"},
    ]
    # "Recent" is a claim, so let a reader check it. On 2026-11-03 the newest row
    # here was already 4.7 days old, and a settlement list that has stopped moving
    # is read — fairly — as a dead product. The dates were always in the rows;
    # what was missing was one field saying where the list ends, so nobody has to
    # infer it. The page does not get to imply activity it cannot show.
    facts["payments_as_of"] = max(
        (p["settled_at"] for p in facts["recent_payments"]), default=None)
    facts["payments_count"] = len(facts["recent_payments"])
    facts["last_updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    _ep_rows = "\n".join(
        f"<tr><td><code>{e['path']}</code><br>"
        f"<span style=\"color:var(--muted);font-size:12px\">{e['name']}</span></td>"
        f"<td>${e['price_usdc']:.3f}</td></tr>"
        for e in _endpoints)
    # There was a `_trust_rows` list here rendering each route's x402 Trust grade
    # and score into the HTML. It is gone deliberately: those are somebody else's
    # measurements, recomputed daily, and a typed copy of them is how this page
    # came to advertise grade A on six routes while every live grade was B — a
    # stale copy that flattered us, on the one page whose whole job is checkable
    # facts. The badge below is served live; the per-endpoint grades are one link
    # away and are theirs to state, not ours to cache.

    wants_json = request.accept_mimetypes.best_match(
        ["text/html", "application/json"]) == "application/json"
    if wants_json:
        return jsonify(facts)

    ok_cls = "ok" if facts["status"] == "operational" else "warn"
    # Absolute URLs for the crawler-facing tags. Built from the live host so the
    # page stays correct on Render, on a custom domain and in local tests alike.
    _site_root = request.host_url.rstrip("/")
    _canonical = _site_root + "/validation"
    _og_image = _site_root + "/static/og/kristo-og.png"
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Validation — Kristo Intelligence</title>
<meta name="description" content="Checkable facts about the Kristo Intelligence x402 API: live status, uptime, on-chain payment history and third-party trust profiles. Free to read, no signup.">
<link rel="canonical" href="{_canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Kristo Intelligence">
<meta property="og:title" content="Validation — Kristo Intelligence">
<meta property="og:description" content="Checkable facts about the Kristo Intelligence x402 API: live status, uptime, on-chain payment history and third-party trust profiles.">
<meta property="og:url" content="{_canonical}">
<meta property="og:image" content="{_og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Validation — Kristo Intelligence">
<meta name="twitter:description" content="Checkable facts about the Kristo Intelligence x402 API, free to read.">
<meta name="twitter:image" content="{_og_image}">
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "WebPage",
  "name": "Validation — Kristo Intelligence",
  "url": "{_canonical}",
  "isPartOf": {{ "@type": "WebSite", "name": "Kristo Intelligence",
                 "url": "{_site_root}/" }}
}}
</script>
<style>
  :root {{ --bg:#0a0e14; --panel:#11161f; --border:#232c3b; --text:#d7dde6;
           --muted:#8b96a5; --accent:#38bdf8; --green:#34d399; --amber:#fbbf24; }}
  body {{ background:var(--bg); color:var(--text); margin:0; padding:40px 20px;
          font-family:'Segoe UI',system-ui,sans-serif; font-size:15px;
          line-height:1.55; }}
  main {{ max-width:720px; margin:0 auto; }}
  h1 {{ font-size:19px; font-weight:600; letter-spacing:.3px; }}
  h1 span {{ color:var(--accent); }}
  .panel {{ background:var(--panel); border:1px solid var(--border);
            border-radius:12px; padding:20px 24px; margin:16px 0; }}
  dl {{ margin:0; }}
  dt {{ color:var(--muted); font-size:11px; text-transform:uppercase;
        letter-spacing:1px; margin-top:16px; }}
  dt:first-child {{ margin-top:0; }}
  dd {{ margin:5px 0 0; }}
  .ok {{ color:var(--green); font-weight:600; }}
  .warn {{ color:var(--amber); font-weight:600; }}
  a {{ color:var(--accent); }}
  code {{ font-family:ui-monospace,Consolas,monospace; font-size:13px;
          background:#0f172a; border:1px solid var(--border);
          border-radius:6px; padding:1px 6px; }}
  table {{ border-collapse:collapse; width:100%; margin-top:8px; font-size:13px; }}
  th, td {{ border:1px solid var(--border); padding:6px 8px; text-align:left; }}
  th {{ color:var(--muted); font-size:11px; text-transform:uppercase; letter-spacing:1px; }}
  footer {{ color:var(--muted); font-size:12px; margin-top:22px; }}
</style>
</head>
<body>
<main>
  <h1>KRISTO <span>INTELLIGENCE</span> — validation</h1>
  <div class="panel">
    <dl>
      <dt>Service status</dt>
      <dd class="{ok_cls}">{facts["status"]}</dd>
      <dt>Uptime</dt>
      <dd>{facts["uptime"]["days_green"]} of {facts["uptime"]["days_total"]} days
        green, to {facts["uptime"]["measured_to"]}</dd>
      <dt>Price</dt>
      <dd>${price_floor:.3f}–${price_ceiling:.3f} per call, depending on the
        route — the 402 challenge states the exact amount before you pay
        (<a href="/llms.txt">per-route prices</a>)</dd>
      <dt>Third-party audit — Reddit, {audit["date"]}</dt>
      <dd>{audit["transfers"]} transfers, {audit["total_usdc"]} USDC —
        {audit["result"]}.
        Report: <a href="{audit["report"]}">payability-report-{audit["date"]}.json</a></dd>
      <dt>Documentation</dt>
      <dd><a href="/openapi.json">OpenAPI</a> ·
          <a href="/api/v1/quickstart">quickstart</a></dd>
      <dt>Payment history</dt>
      <dd><a href="/dashboard">on-chain payments (dashboard)</a></dd>
    </dl>
  </div>
  <div class="panel">
    <dl>
      <dt>x402 Trust — provider profile</dt>
      <dd><a href="https://x402-trust.com/endpoint/139372">endpoint 139372
            (profile)</a> · <a
            href="{facts['x402_trust']['grades_live_at']}">all our endpoints,
            live grades</a> · <a href="{facts['x402_trust']['manage']}">manage
            listing</a></dd>
      <dt>Badge (auto-updates with their score)</dt>
      <dd><a href="https://x402-trust.com/endpoint/139372"><img
            src="https://x402-trust.com/badge.svg?resource=https%3A%2F%2Fkristo-intelligence-api.onrender.com%2Fapi%2Fstats"
            alt="x402 Trust — independent reliability grade, see the linked profile for the current value"
            height="20"></a></dd>
      <dt>Claim status</dt>
      <dd class="ok">4/4 complete — Claim ✓ · Email confirmed ✓ ·
          Domain file seen ✓ · verified ✓</dd>
      <dt>What x402 Trust measures</dt>
      <dd>Their published model: <b>0.45 × technical reliability + 0.30 × spec
          compliance + 0.25 × economic reputation</b>, where technical
          reliability is itself 0.45 × uptime + 0.40 × observed age + 0.15 ×
          latency. The probes and the score are theirs, recomputed at least
          every 24 hours; the badge above and the
          <a href="https://x402-trust.com/trust/leaderboard">leaderboard</a> carry
          the live values, and the per-endpoint grades are on
          <a href="{facts['x402_trust']['grades_live_at']}">their pages</a>.
          <b>We do not re-publish their grades here</b> — this block used to type
          a per-endpoint grade list, and it went stale in the direction that
          flattered us.</dd>
    </dl>
  </div>
  <div class="panel">
    <dl>
      <dt>Paid endpoints &amp; prices — {_route_count} live x402 routes</dt>
      <dd><table>
        <tr><th>Endpoint</th><th>Price</th></tr>
        {_ep_rows}
      </table>
      Discovery files: <a href="/.well-known/x402-trust.txt">/.well-known/x402-trust.txt</a>
      ∙ <a href="/.well-known/x402.json">/.well-known/x402.json</a>
      — the prices above are ours; the reliability grades behind
      <a href="{facts['x402_trust']['grades_live_at']}">those links</a> are
      x402 Trust's, read live on their site.</dd>
    </dl>
  </div>
  <div class="panel">
    <dl>
      <dt>Test suite</dt>
      <dd class="ok">{SUITE_TESTS_PASSED}/{SUITE_TESTS_PASSED} tests green (pytest) — last run {SUITE_LAST_RUN}</dd>
      <dd>Adversarial audit: 23/23 (mystery-agent simulation)</dd>
    </dl>
  </div>
  <div class="panel">
    <dl>
      <dt>Recent settled payments (on-chain USDC → payTo, Base)</dt>
      <dd><table>
        <tr><th>Settled (UTC)</th><th>Amount</th><th>Payer</th><th>Label</th><th>Transaction</th></tr>
        <tr><td>2026-10-30 07:59</td><td>0.005 USDC</td><td><code>0x54e163e9…5f4e0</code></td><td>nohumans.directory · nohumans-scout</td><td><a href="https://basescan.org/tx/0xfcfea4afd8c1fd3793a334c7c96ad194f83949d77728206da6ff5d218eea34ef">0xfcfea4af…a34ef</a></td></tr>
        <tr><td>2026-10-30 08:02</td><td>0.005 USDC</td><td><code>0x54e163e9…5f4e0</code></td><td>nohumans.directory · nohumans-scout</td><td><a href="https://basescan.org/tx/0xeb209e4d84c8d3c96e00367812da7c6256bc5166d069f03deb2494fea745716b">0xeb209e4d…5716b</a></td></tr>
        <tr><td>2026-10-30 08:02</td><td>0.005 USDC</td><td><code>0x54e163e9…5f4e0</code></td><td>nohumans.directory · nohumans-scout</td><td><a href="https://basescan.org/tx/0x276c983e68d6c9391d6b58a44d3daa867f8dddb35ea93859d644980968148b96">0x276c983e…48b96</a></td></tr>
        <tr><td>2026-10-30 11:20</td><td>0.003 USDC</td><td><code>0xa1d1c0cf…01978</code></td><td>organic buyer</td><td><a href="https://basescan.org/tx/0x7f8bcea72e6c3b2dfeb1912c48cb74daa8cf8bbbf7df9ccd1021236c6fb4102c">0x7f8bcea7…4102c</a></td></tr>
      </table></dd>
    </dl>
  </div>
  <footer>Last updated: <b>{facts["last_updated"]}</b> (UTC) · Each figure above links
    to its source; the JSON view is at <code>Accept: application/json</code> on this URL.</footer>
</main>
</body>
</html>
"""
    return page


# Shared styling for the human-facing pages below. A plain string, so the CSS
# braces stay literal inside the f-strings that interpolate it.
_PAGE_CSS = """
  :root { --bg:#0a0e14; --panel:#11161f; --border:#232c3b; --text:#d7dde6;
           --muted:#8b96a5; --accent:#38bdf8; --green:#34d399; --amber:#fbbf24; }
  body { background:var(--bg); color:var(--text); margin:0; padding:40px 20px;
          font-family:'Segoe UI',system-ui,sans-serif; font-size:15px;
          line-height:1.55; }
  main { max-width:760px; margin:0 auto; }
  h1 { font-size:19px; font-weight:600; letter-spacing:.3px; }
  h1 span { color:var(--accent); }
  h2 { font-size:12px; text-transform:uppercase; letter-spacing:1px;
        color:var(--muted); margin:0 0 12px; font-weight:600; }
  .panel { background:var(--panel); border:1px solid var(--border);
            border-radius:12px; padding:20px 24px; margin:16px 0; }
  table { width:100%; border-collapse:collapse; font-size:14px; }
  th, td { text-align:left; padding:7px 10px 7px 0;
            border-bottom:1px solid var(--border); vertical-align:top; }
  th { color:var(--muted); font-size:11px; text-transform:uppercase;
        letter-spacing:.6px; font-weight:600; }
  code { background:#0d1117; border:1px solid var(--border); border-radius:5px;
          padding:1px 5px; font-size:13px; }
  a { color:var(--accent); text-decoration:none; }
  a:hover { text-decoration:underline; }
  .price { white-space:nowrap; font-weight:600; }
  .ok { color:var(--green); }
  ul { padding-left:18px; margin:8px 0 0; }
  li { margin:4px 0; }
  footer { color:var(--muted); font-size:12px; margin-top:26px;
            border-top:1px solid var(--border); padding-top:14px; }
"""

_CONTACT_EMAIL = "hristovdimitri2@gmail.com"


def _human_page_head(title: str, description: str, path: str,
                     site_root: str) -> str:
    """The crawler-facing head shared by the human pages, so the tags cannot drift."""
    canonical = site_root + path
    og_image = site_root + "/static/og/kristo-og.png"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Kristo Intelligence">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{description}">
<meta name="twitter:image" content="{og_image}">
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "WebPage",
  "name": "{title}",
  "url": "{canonical}",
  "isPartOf": {{ "@type": "WebSite", "name": "Kristo Intelligence",
                 "url": "{site_root}/" }}
}}
</script>
<style>{_PAGE_CSS}</style>
</head>
<body>
<main>
"""


@discovery_bp.route("/pricing")
def pricing():
    """The pricing page directories check for, built from the live route table.

    x402-list.com lists a reachable pricing page among its site-and-docs signals.
    This path answered 404, which cost a signal and left an agent with only
    llms.txt to read. Every figure below comes from REAL_X402_ROUTES — the same
    table the 402 challenges are built from — so this page cannot advertise a
    price the service will not charge.
    """
    from main import (FREE_TIER_LIMIT, REAL_X402_ROUTES, VIP_MONTHLY_USDC,
                      VIP_THRESHOLD_USDC)

    site_root = request.host_url.rstrip("/")
    ordered = sorted(REAL_X402_ROUTES,
                     key=lambda r: (float(r["price_usdc"]), r["endpoint"]))
    rows = "".join(
        f"<tr><td><code>{html.escape(r['endpoint'])}</code></td>"
        f"<td class='price'>${float(r['price_usdc']):.3f}</td>"
        f"<td>{html.escape(r.get('description') or r.get('name') or '')}</td>"
        f"<td><a href=\"{html.escape(r['endpoint'])}/sample\">free sample</a></td>"
        f"</tr>"
        for r in ordered)
    cheapest = float(ordered[0]["price_usdc"])
    dearest = float(ordered[-1]["price_usdc"])

    if FREE_TIER_LIMIT:
        free_line = (f"{FREE_TIER_LIMIT} free call per client; after that every "
                     "unpaid call returns HTTP 402.")
    else:
        free_line = ("No free calls. Every unpaid call to a paid route returns "
                     "HTTP 402 with the terms — a quote, not a charge.")

    page = _human_page_head(
        "Pricing — Kristo Intelligence",
        f"Six x402 routes on Base, ${cheapest:.3f} to ${dearest:.3f} USDC per "
        "call. Pay per call, no API key, no signup, no subscription. Free "
        "samples and machine-readable specs included.",
        "/pricing", site_root)
    page += f"""
<h1>Pricing <span>— pay per call, nothing else</span></h1>
<div class="panel">
  <h2>Paid routes — USDC on Base, x402</h2>
  <table>
    <tr><th>Endpoint</th><th>Price</th><th>Returns</th><th>Try it</th></tr>
    {rows}
  </table>
  <p>{free_line} No API key, no account, no subscription: the price of a call is
     stated in its own HTTP 402 challenge before you pay anything, and the same
     figure appears here, in <a href="/llms.txt">llms.txt</a> and in
     <a href="/openapi.json">openapi.json</a>.</p>
  <p>Range: <b>${cheapest:.3f}–${dearest:.3f} USDC</b> per call. Payment settles
     on Base; nothing is billed later.</p>
</div>
<div class="panel">
  <h2>How you pay — two rails</h2>
  <ul>
    <li><b>Preferred: <code>PAYMENT-SIGNATURE</code></b> (x402 v2). Sign an
        EIP-3009 <code>transferWithAuthorization</code> and retry; a facilitator
        verifies and settles it. No gas, and nothing waits on a block.
        <code>X-PAYMENT</code> is accepted as the v1 name.</li>
    <li><b>Alternative: <code>X-Payment-Proof</code></b>. Send USDC yourself and
        supply the proof. Self-describing, but it waits <b>12 confirmations,
        about 2.5 seconds</b> before the data is released.</li>
  </ul>
  <p>Status codes: <code>402</code> no credential · <code>401</code> credential
     unusable · <code>425</code> settlement in flight, retry · <code>200</code>
     paid and delivered.</p>
</div>
<div class="panel">
  <h2>Free — no payment, no key</h2>
  <ul>
    <li>The six <code>/sample</code> routes: one real payload shape per paid
        route, with a marker making clear it is an example.</li>
    <li><a href="/health">/health</a> · <a href="/validation">/validation</a>
        (live status, uptime, on-chain payment history) ·
        <a href="/llms.txt">/llms.txt</a> ·
        <a href="/openapi.json">/openapi.json</a> ·
        <a href="/agents.json">/agents.json</a> ·
        <a href="/mcp.json">/mcp.json</a> ·
        <a href="/.well-known/x402.json">/.well-known/x402.json</a></li>
  </ul>
</div>
<div class="panel">
  <h2>Human products — separate, bought with a card</h2>
  <ul>
    <li>Research plans and the monthly VIP are sold through Stripe on the
        <a href="/launch">launch page</a>. They are Telegram products.</li>
    <li><b>The monthly VIP (${int(VIP_MONTHLY_USDC)}) does not unlock the
        API.</b> API access is per call, in USDC on Base, at the prices above.</li>
    <li>A <b>single</b> USDC transfer of at least ${VIP_THRESHOLD_USDC} to the
        receiver generates a Telegram VIP invite code. No API route costs
        anything near that, so ordinary per-call usage will not reach it —
        that threshold is for large one-off transfers.</li>
  </ul>
</div>
<footer>Prices are generated from the same table the payment challenges are
  built from. Machine-readable: <a href="/llms.txt">llms.txt</a> ·
  <a href="/openapi.json">openapi.json</a> ·
  <a href="/.well-known/x402.json">.well-known/x402.json</a> ·
  <a href="/validation">validation</a> · <a href="/terms">terms</a> · <a href="/privacy">privacy</a></footer>
</main>
</body>
</html>
"""
    return page


@discovery_bp.route("/privacy")
def privacy():
    """What this service records about the people who call it -- and what it cannot record.

    ADDED 19.12.2026 because Glama's publisher panel said "Privacy policy: Not provided" and scored
    Completeness 4/5 while the other two rows scored 5/5. *A directory asking for the page is a
    reminder, not the reason: a service that takes money from strangers should say what it keeps.*

    THE POLICY IS SHORT BECAUSE THE TRUTH IS SHORT. **There are no accounts, no signup and no API
    keys**, so there is no identity here to protect -- *we never learned who you are.* What we hold is
    request metadata and the on-chain payment, and *the chain half is public whether we hold it or
    not.*
    """
    site_root = request.host_url.rstrip("/")
    page = _human_page_head(
        "Privacy — Kristo Intelligence",
        "What the Kristo Intelligence x402 API records: no accounts, no API keys, request metadata "
        "kept 30 days, and payments that are public on Base.",
        "/privacy", site_root)
    page += f"""
<h1>Privacy <span>— short, because the truth is short</span></h1>

<div class="panel">
  <h2>There is no account, so there is no identity</h2>
  <p>This API has <b>no signup, no login and no API key</b>. You do not tell us who you are, and we
     do not ask. <b>We hold no name, no email address and no password for any caller</b>, because no
     caller ever gives us one.</p>
</div>

<div class="panel">
  <h2>What is recorded when you call</h2>
  <p>For every request we keep: <b>the route</b>, <b>the time</b>, <b>the response status</b>, and
     the <b>payment details</b> needed to prove the call was paid for. Our own request log is kept
     for <b>30 days</b> and then deleted — <i>that retention is mechanical: eleven audit rows were
     permanently unanswerable on 19.12.2026 because our own rule had already deleted the evidence.</i></p>
  <p>We do <b>not</b> record request bodies, we do <b>not</b> use tracking cookies, we do <b>not</b>
     run analytics on visitors, and we do <b>not</b> sell or share anything with anybody.</p>
</div>

<div class="panel">
  <h2>The payment is public, and that is not our choice</h2>
  <p>Payments settle in USDC on <b>Base</b>. <b>Every one of them is on a public blockchain</b>, visible
     to anyone with a block explorer, <i>permanently</i>. That is how the rail works rather than
     something we decide: <b>a payer's address, the amount and the time are public whether this
     service exists or not.</b></p>
  <p>We publish aggregate figures about our own revenue — counts, totals and dates. <b>We do not
     publish an identity behind any address, because we do not have one.</b></p>
</div>

<div class="panel">
  <h2>If you write to us</h2>
  <p>Letters to the address published on <a href="/">the front page</a> are kept, because a
     correspondence record is the point of correspondence. <b>We do not add senders to any list, and
     there is no newsletter.</b> Ask and we will delete your letter.</p>
</div>

<div class="panel">
  <h2>Why we are telling you all of this</h2>
  <p>Because the honest answer is unusually short, and a short honest answer is worth more than a long
     careful one. <b>There is very little here to have a policy about.</b> Where there is something —
     the 30-day log and the letters — it is stated above with its actual limit rather than a promise
     we would have to keep.</p>
  <p>Terms, including what the data is and is not, are on <a href="/terms">/terms</a>.</p>
</div>

<div class="panel">
  <h2>Contact</h2>
  <p>The address is on <a href="/">the front page</a>. A correction to this page is welcome and will be
     made.</p>
</div>
"""
    return page


@discovery_bp.route("/terms")
def terms():
    """The terms page directories check for, and the honest fine print.

    Also 404 before. Kept deliberately plain: what we license, what the data is
    not, what a payment does and does not buy.
    """
    site_root = request.host_url.rstrip("/")
    page = _human_page_head(
        "Terms — Kristo Intelligence",
        "Terms for the Kristo Intelligence x402 API: MIT-licensed code, data "
        "provided as is, not financial advice, pay-per-call in USDC on Base.",
        "/terms", site_root)
    page += f"""
<h1>Terms <span>— short, and meant to be read</span></h1>
<div class="panel">
  <h2>The software</h2>
  <p>This repository is released under the <b>MIT licence</b> — see
     <a href="https://github.com/hristovdimitri2-hub/kristo-intelligence-6/blob/main/LICENSE">LICENSE</a>.
     You may use, copy, modify and redistribute it, including commercially,
     provided the copyright notice and permission notice are kept.</p>
</div>
<div class="panel">
  <h2>The data and the API</h2>
  <p>Every response is provided <b>as is</b>, without warranty of any kind,
     express or implied, including merchantability or fitness for a particular
     purpose. Figures are derived from third-party sources — market feeds, RPC
     providers and public chain data — and can be delayed, incomplete or wrong.
     Each response states when it was produced and, where relevant, the block it
     was read at; check those fields rather than assuming freshness.</p>
</div>
<div class="panel">
  <h2>Not financial advice</h2>
  <p>Nothing served here is investment, legal or tax advice, or a
     recommendation to buy or sell anything. Signals and flow data are
     <b>inputs to your own judgement</b>, not instructions. You are solely
     responsible for any decision you take and for complying with the laws that
     apply to you.</p>
</div>
<div class="panel">
  <h2>Paying</h2>
  <ul>
    <li>Calls are paid per call in <b>USDC on Base</b> over x402. There is no
        account, no key and no recurring charge.</li>
    <li>An HTTP <code>402</code> is a <b>quote, not a charge</b>. Nothing is
        taken until you authorise a payment.</li>
    <li>A settled payment is delivered once. Replaying the same credential is
        rejected by design rather than served twice.</li>
    <li>Settled on-chain transfers cannot be reversed by us, and we cannot
        recover funds sent to a wrong address. Check the address in the 402
        challenge against <a href="/validation">/validation</a> before paying.</li>
  </ul>
</div>
<div class="panel">
  <h2>Card purchases (Stripe)</h2>
  <p>Research plans and the monthly VIP are sold through Stripe and are
     <b>Telegram products</b>; they do not unlock the API. Refund requests go to
     <a href="mailto:{_CONTACT_EMAIL}">{_CONTACT_EMAIL}</a> and are handled case
     by case. The monthly VIP is a subscription and can be cancelled.</p>
</div>
<div class="panel">
  <h2>Privacy and acceptable use</h2>
  <ul>
    <li>The API sets no accounts and no tracking cookies. Requests are logged
        for rate limiting, abuse prevention and the counters published on
        <a href="/validation">/validation</a>.</li>
    <li>Payments are on a public chain. Payer addresses and amounts are public
        and are not private data.</li>
    <li>Do not use the service unlawfully, attempt to bypass payment, or resell
        it in a way that misrepresents what it is.</li>
    <li>We may change prices, routes or availability. The price of a call is
        always the one in its own 402 challenge at the moment you call.</li>
  </ul>
</div>
<footer>Questions: <a href="mailto:{_CONTACT_EMAIL}">{_CONTACT_EMAIL}</a> ·
  <a href="/pricing">pricing</a> · <a href="/llms.txt">llms.txt</a> ·
  <a href="/validation">validation</a> · <a href="/">home</a></footer>
</main>
</body>
</html>
"""
    return page


@discovery_bp.route("/api/v1/signal/sample")
def signal_sample():
    """Free sample: input schema + representative output (no payment).

    Отговаря на nohumans warning `no_sample_query` (01.11.2026): агентите
    виждат реалната форма на отговора ПРЕДИ да платят. Static example —
    NOT live data; live values require a paid call ($0.003, x402 on Base).
    """
    return jsonify({
        "input": {
            "type": "http",
            "method": "GET",
            "queryParams": {},
            "note": ("No parameters — GET /api/v1/signal takes no query "
                     "params (empty queryParams schema)."),
        },
        "output_example": {
            "generated_at": "2026-11-01T10:00:00+00:00",
            "signals": [
                {"token": "ETH", "action": "monitor", "confidence": 0.62,
                 "price_usd": 2387.78,
                 "reasoning": "Range-bound; volume flat vs 24h average.",
                 "note": ""},
                {"token": "ONDO", "action": "hold", "confidence": 0.55,
                 "price_usd": 0.87,
                 "reasoning": "No fresh catalyst; uptrend intact.", "note": ""},
                {"token": "KAITO", "action": "monitor", "confidence": 0.50,
                 "price_usd": 1.42,
                 "reasoning": "Sideways; waiting for breakout volume.",
                 "note": ""},
                {"token": "DEGEN", "action": "monitor", "confidence": 0.48,
                 "price_usd": 0.0042,
                 "reasoning": "Low-liquidity drift; no entry signal.",
                 "note": ""},
            ],
        },
        "paid_route": "/api/v1/signal",
        "disclaimer": _sample_disclaimer("/api/v1/signal"),
    }), 200


@discovery_bp.route("/api/stats/sample")
def stats_sample():
    """Free static sample of GET /api/stats (no payment)."""
    return jsonify({
        "input": {"method": "GET", "parameters": [],
                  "parameters_note": "No parameters — call as-is.",
                  "example_url": request.host_url.rstrip("/") + "/api/stats"},
        "output_example": {
            "date": "2026-11-01",
            "requests_today": 120, "requests_total": 5400,
            "sales_today": 3, "sales_total_usdc": 0.011,
            "top_paths": [{"path": "/api/v1/signal", "count": 70},
                          {"path": "/api/stats", "count": 30}],
            "market": {"eth_usd": 2387.78, "fear_greed": 61},
        },
        "paid_route": "/api/stats",
        "disclaimer": _sample_disclaimer("/api/stats"),
    }), 200


@discovery_bp.route("/api/v1/whaleflow/sample")
def whaleflow_sample():
    """Free static sample of GET /api/v1/whaleflow (no payment)."""
    return jsonify({
        "input": {"method": "GET", "parameters": [],
                  "parameters_note": "No parameters — call as-is.",
                  "example_url": request.host_url.rstrip("/") + "/api/v1/whaleflow"},
        "output_example": {
            "chain": "base",
            "min_amount_usd": 5000000,
            "transfers": [
                {"amount_usd": 12500000, "token": "USDC",
                 "from": "0x1111111111111111111111111111111111111111",
                 "to": "0x2222222222222222222222222222222222222222",
                 "counterparty_label": "exchange-hot-wallet",
                 "tx": "0x…64-hex", "block": 43200000},
            ],
        },
        "paid_route": "/api/v1/whaleflow",
        "disclaimer": _sample_disclaimer("/api/v1/whaleflow"),
    }), 200


#: Where the published forecasts live. *A named constant rather than a path built inside the
#: handler, so a test can point it at an empty directory and prove the route SAYS SO instead of
#: pretending the payload is there.*
FORECASTS_PUBLISHED_FILE = None

#: Where the external verifications live. Same shape, same reason: a test can point it somewhere
#: empty and prove the route admits it rather than inventing an answer.
VERIFICATIONS_PUBLISHED_FILE = None


@discovery_bp.route("/api/v1/verifications")
def verifications_published():
    """What other people measured about this service — free, and including what cost us marks.

    OWNER REQUEST, 25.12.2026: *"why not put these into the platform, so whoever opens the dashboard
    sees what measurements external audits have made, and which routes work. And every time
    something like this happens, it gets added."*

    **The complaint underneath it was exact: six independent verifications had accumulated over the
    previous month and not one of them was anywhere a user could see.** *They lived in GitHub threads
    and in letters.* **A finding that exists only in a conversation is a finding nobody can act on,
    and a stranger deciding whether to pay us cannot read our inbox.**

    AND IT CARRIES THE FINDINGS THAT COST US MARKS. *The 88/100 is in here, with the missing point
    named and the reason given for it.* **A page carrying only the flattering entries would be an
    advertisement; this one is worth reading because every line can be checked at the URL beside it.**
    *Which is also why every entry names who measured it and when: a verification with no author is
    an assertion.*
    """
    path = VERIFICATIONS_PUBLISHED_FILE or os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "data", "external_verifications.json")
    try:
        with open(path, encoding="utf-8") as fh:
            payload = json.load(fh)
    except FileNotFoundError:
        # NOT A 404, for the same reason as the forecasts: "nothing recorded yet" and "this does not
        # exist" are different answers, and an agent that reads the first comes back.
        return jsonify({
            "ok": False,
            "error": "verifications_not_published_yet",
            "message": "No external verifications have been recorded to this deployment yet.",
        }), 503
    except (OSError, ValueError) as exc:
        log.error("verifications payload unreadable: %s", exc)
        return jsonify({"ok": False, "error": "verifications_unreadable",
                        "message": "The published verifications could not be read."}), 503
    return jsonify(payload), 200



@discovery_bp.route("/api/v1/forecasts")
def forecasts_published():
    """Foresight's forecasts, free to read — and the free read is the point.

    ── WHY A FREE ROUTE EXISTS IN A PAID API ────────────────────────────────────
    OWNER DECISION, 24.12.2026, in his own words: *"Let us put the forecasts out as a free address so
    agents can see them. That is the visibility test: does anybody read them at all. If nobody reads
    them for free, nobody will pay."*

    **That is the whole design. A free read is not generosity; it is the cheapest demand measurement
    this project can buy.** *Every other product here is behind a 402, so we cannot tell a product
    nobody wants from a product nobody can find. This one we can: `request_log` counts it, and a
    route nobody calls is a fact rather than a theory.*

    ── WHAT IS SERVED, AND WHY IT IS SERVED WHOLE ───────────────────────────────
    *The payload is written by `foresight export-forecasts` in the sibling repository and committed
    here as a file.* **A deliberately crippled free tier would measure nothing but the crippling** --
    so every forecast goes out complete: the claim, its probability, the date it becomes checkable,
    and `steelman`, which is the strongest argument AGAINST the claim.

    **And `calibration` is present and null rather than absent.** *The record is one week old, so
    there is no Brier score yet.* **An absent field reads as "not measured"; a null one with a reason
    reads as "measured, and there is nothing to report yet"** -- and the second will still be true in
    three months, when the number arrives and is published in the same field.

    ── WHAT IS NOT SERVED ───────────────────────────────────────────────────────
    **Nothing about who buys anything.** *No payer, no address, no request count, no cost.* The
    publisher drops the internal row ids too, and a test in that repository refuses the payload if
    one ever reappears. *A free read is a read, not an inventory.*
    """
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "data", "forecasts_published.json")
    path = FORECASTS_PUBLISHED_FILE or path
    try:
        with open(path, encoding="utf-8") as fh:
            payload = json.load(fh)
    except FileNotFoundError:
        # NOT A 404. "This has not been published yet" and "this does not exist" are different
        # answers, and an agent that reads the first will come back.
        return jsonify({
            "ok": False,
            "error": "forecasts_not_published_yet",
            "message": ("No forecasts have been published to this deployment yet. The weekly export "
                        "writes them; this route serves whatever the last export left here."),
        }), 503
    except (OSError, ValueError) as exc:
        log.error("forecasts payload unreadable: %s", exc)
        return jsonify({"ok": False, "error": "forecasts_unreadable",
                        "message": "The published forecasts could not be read."}), 503
    return jsonify(payload), 200


@discovery_bp.route("/api/sales/sample")
def sales_sample():
    """Free static sample of GET /api/sales (no payment)."""
    return jsonify({
        "input": {"method": "GET", "parameters": [],
                  "parameters_note": "No parameters — call as-is.",
                  "example_url": request.host_url.rstrip("/") + "/api/sales"},
        "output_example": {
            "note": "on-chain USDC settlements to the receiver (Base)",
            "sales": [
                {"settled_at": "2026-10-30T08:02:00+00:00",
                 "amount_usdc": 0.005,
                 "payer": "0x54e163e9b8edda194d83f46add921bfa5fc5f4e0",
                 "tx": "0xeb209e4d…5716b"},
            ],
        },
        "paid_route": "/api/sales",
        "disclaimer": _sample_disclaimer("/api/sales"),
    }), 200


@discovery_bp.route("/api/v1/seller-audit")
def seller_audit():
    """Free, honest on-chain audit of THIS service's own receiver.

    WHAT IT IS FOR. Measured demand, from a directory that logs what agents
    search for, puts seller trust at the very top: `seller conformance`,
    `settlement ledger` and `funded sellers`, each asked by ~50 independent
    client addresses over eight consecutive days. Their own summary of the gap:
    a search with no good answer is a service nobody is selling yet. This
    publishes the report those queries are asking for — about ourselves, in the
    exact shape any seller would receive.

    WHY IT ONLY AUDITS OUR OWN RECEIVER. The engine in services/seller_audit.py
    reads any receiver's incoming USDC on Base; that broader form is a paid
    product. This route is its free proof, and deliberately cannot be aimed at a
    thousand addresses by one caller.

    WHY IT READS THE SHARED STORE AND NOT THE CHAIN. The rows come from the
    monitor's continuous chain scan, which both processes share through Postgres.
    A chain sweep here would put a multi-second eth_getLogs walk inside an HTTP
    request path, and worse, it would repeat the split fixed in dc39a61: the
    worker would warm its own memory and this process would read an empty one.

    "COULD NOT LOOK" IS NEVER PUBLISHED AS "FOUND NOTHING". Whether the window
    was read end to end is a question about the MONITOR's health, not about this
    table, so coverage comes from the SHARED heartbeat. No heartbeat and no rows
    is `partial`, never a zero — and an unreadable store is `failed`, with its
    reason, rather than an exception on a page meant to be read by a stranger.
    """
    from services.seller_audit import build_audit, MAX_AUDIT_DAYS, MIN_AUDIT_DAYS

    import sys as _sys

    _entry = _sys.modules.get("__main__")
    _is_main = (str(getattr(_entry, "__file__", "") or "")
                .replace("\\", "/").rsplit("/", 1)[-1] == "main.py")
    if _is_main:
        dashboard_db = getattr(_entry, "dashboard_db", None)
        receiver = getattr(_entry, "X402_RECEIVER_ADDRESS", "") or ""
        heartbeat_key = getattr(_entry, "SALES_SCAN_HEARTBEAT_KEY",
                                "sales_scan_heartbeat_at")
    else:
        from main import dashboard_db, X402_RECEIVER_ADDRESS
        from main import SALES_SCAN_HEARTBEAT_KEY
        receiver = X402_RECEIVER_ADDRESS or ""
        heartbeat_key = SALES_SCAN_HEARTBEAT_KEY

    try:
        days = int(request.args.get("days") or 7)
    except (TypeError, ValueError):
        days = 7
    days = max(MIN_AUDIT_DAYS, min(MAX_AUDIT_DAYS, days))

    cutoff = (datetime.now(timezone.utc)
              - timedelta(days=days)).isoformat()

    rows: list = []
    store_error = ""
    try:
        if dashboard_db is None:
            store_error = "no_shared_store_configured"
        else:
            summary = dashboard_db.sales_summary(history_limit=1000)
            rows = list((summary or {}).get("history") or [])
    except Exception as exc:
        store_error = f"store_unreadable: {type(exc).__name__}"

    # Was the window actually read? That is the monitor's answer, published to the
    # shared store, not something this table can assert about itself.
    scanned_recently = False
    try:
        if dashboard_db is not None:
            scanned_recently = _fresh_stamp(dashboard_db.get_meta(heartbeat_key))
    except Exception:
        scanned_recently = False

    transfers = []
    for row in rows:
        try:
            ts = str(row.get("ts") or "")
            if cutoff and ts and ts < cutoff:
                continue
            transfers.append({
                "tx_hash": row.get("tx_hash") or "",
                "payer": row.get("sender") or "",
                "amount_usdc": float(row.get("amount_usdc") or 0.0),
                "block_number": row.get("block_number") or 0,
            })
        except (TypeError, ValueError):
            continue

    coverage = {"complete": bool(scanned_recently and not store_error)}
    # The old expression was `store_error or ("" if scanned_recently else "")`:
    # both branches returned "", so the reason for incomplete coverage was never
    # passed. Keep the honest split: a store that cannot be read is `failed`
    # (the table is not evidence at all), while a store that is fine but has no
    # fresh monitor heartbeat is `partial` (the window was not read end to end).
    # The heartbeat reason rides in `coverage.reason`, so it is stated without
    # turning a readable-but-unread window into a failed read.
    failed = store_error
    if not scanned_recently and not store_error:
        coverage["reason"] = "no_recent_scan"
    report = build_audit(transfers, coverage, receiver=receiver, days=days,
                         failed_reason=failed)
    report["source"] = ("this service's own monitor records, written to the shared "
                        "store as the chain was scanned")
    report["scope_note"] = ("Free and fixed to this service's own receiver. The same "
                            "engine reads any receiver on request.")
    return jsonify(report), 200


@discovery_bp.route("/api/v1/verify-seller")
@discovery_bp.route("/api/v1/verify-seller/cached")
def verify_seller():
    """PAID: the same honest audit, for any receiver the caller names.

    TWO PATHS, TWO PRICES, AND THE SECOND IS THE CHEAP TIER -- added 18.12.2026, step 2 of
    five in `docs/PLAN_CACHED_VERDICT.md`.

    *WHY THE CHEAP PRODUCT IS A PATH AND NOT A MODE.* §55 decided the cached verdict costs
    **$0.005** and then concluded it could not be shipped, because *"a different price on the
    same route is impossible without the paywall charging by mode."* **That is true, and the
    answer is not to teach the paywall a second dimension -- a price that depends on a query
    parameter is a price no buyer can check before paying.** *So the cheap product gets its
    own path, priced from the same single source as everything else.*

    **`/api/v1/verify-seller/cached` ALWAYS serves the cached verdict and NEVER scans**, whether
    or not the caller adds `?cached=1`. *That is the whole product: a lookup cheap enough to
    run before every payment, which at $0.05 for the deep audit it could not be.*
    **`/api/v1/verify-seller` keeps working exactly as it did, `?cached=1` included**, so no
    existing caller changes behaviour and no price moves.

    THE MECHANISM IS UNCHANGED AND ALREADY BUILT: it answers from `services.audit_store`, and
    when there is nothing cached the answer is `read: "not_computed"` — *a statement about US,
    never a zero, because a buyer must not receive our ignorance dressed as their reputation.*

    This is the broader form the free route above points at. It reads the chain
    directly rather than the shared store, because the receiver is not ours and
    no monitor of ours is already sweeping it.

    WHY IT COSTS WHAT IT COSTS. A 7-day window is thousands of adaptive
    eth_getLogs chunks, so this is the only route we sell that does real RPC work
    per call instead of serving a snapshot. The price and the census behind it
    live at KRISTO_VERIFY_SELLER_PRICE in config.py; what matters here is that
    the amount is read from the same single price source as every other route, so
    the challenge cannot quote a number of its own.

    THE GUARDS ARE THE PRODUCT'S HONESTY, not decoration:
      - the address must parse, or we would read a padded topic for a typo and
        report a clean zero for an address that does not exist
      - `days` is clamped to the engine's own bounds, never trusted
      - the window actually walked is reported back in `coverage.lookback_days`,
        so a report can be checked against the scan instead of believed
      - a chain failure is `read: "failed"` with its reason. It is never an
        exception, an empty report, or a zero: a buyer who paid $1 and got
        "\"distinct payers\": 0" because the RPC blinked has been told a lie, and
        the one thing this product cannot do is tell that particular lie.

    The free sibling exists on purpose. An agent should be able to see the exact
    report shape, including how coverage is stated, before paying a hundred times
    what our other routes cost.
    """
    from services.seller_audit import (
        audit_receiver, cached_audit, store_audit, stamp_figure_status,
        DEFAULT_AUDIT_DAYS, MAX_AUDIT_DAYS, MIN_AUDIT_DAYS,
    )

    raw = (request.args.get("receiver") or "").strip()
    if not raw:
        return jsonify({
            "ok": False,
            "error": "receiver_required",
            "message": ("Name the Base address to audit, e.g. "
                        "?receiver=0x1111111111111111111111111111111111111111"),
            "free_sample": request.host_url.rstrip("/") + "/api/v1/verify-seller/sample",
        }), 400

    # Validate before anything else. Reading logs for a malformed address would
    # return an empty set, which this engine would honestly label a clean read —
    # a truthful statement about an address that is not one.
    receiver = raw
    try:
        from web3 import Web3
        if not Web3.is_address(raw):
            raise ValueError("not an address")
        receiver = Web3.to_checksum_address(raw)
    except Exception:
        return jsonify({
            "ok": False,
            "error": "invalid_receiver",
            "message": ("`receiver` must be a 40-hex-character EVM address, "
                        "with or without the 0x prefix."),
            "received": raw[:64],
        }), 400

    try:
        days = int(request.args.get("days") or DEFAULT_AUDIT_DAYS)
    except (TypeError, ValueError):
        days = DEFAULT_AUDIT_DAYS
    days = max(MIN_AUDIT_DAYS, min(MAX_AUDIT_DAYS, days))

    # A cached report is served as-is and says so: the age is in the payload, and
    # a 15-minute-old on-chain read of a slow-moving address is not a stale fact,
    # it is the same fact.
    hit = cached_audit(receiver, days)
    if hit is not None:
        # STAMPED AT SERVE TIME, NOT ONLY AT BUILD TIME. A report cached before the
        # floor marker existed would otherwise be served without it — so the caveat
        # would be missing from exactly the answers produced before we learned to
        # write it. The same replay defect the arbitrage rows had, in this route.
        stamp_figure_status(hit)
        hit["served_from_cache"] = True
        return jsonify(hit), 200

    # ── THE CHEAP PATH ALWAYS TAKES THE CACHED BRANCH ─────────────────────────
    #
    # `request.path` decides, not a query parameter, because the PATH is what the paywall
    # priced: the cheap route costs $0.005 and therefore may never scan, and the full route
    # costs $0.05 and may. **A caller cannot buy the cheap product and receive the expensive
    # one**, and cannot buy the expensive one and be served from cache by accident.
    #
    # This is why the two paths share one handler rather than two: the report shape, the
    # guards and the honesty rules are identical by construction, so they cannot drift --
    # the same reason `/mcp` and `/mcp/message` share `_mcp_dispatch`.
    _cheap_path = request.path.rstrip("/").endswith("/verify-seller/cached")
    # ── THE CHEAP TIER'S MECHANISM, AND IT NEVER SCANS ────────────────────────
    #
    # MEASURED 13.12.2026 (§51, §52): one full audit is 63 RPC requests over a 7-day
    # window and 5.9 seconds, so **a check that runs before every payment cannot be
    # this.** The market's cheap leaders are called 76 to 120 times per payer because
    # they sit inside a workflow; ours is called four times because it is a detour.
    # *A lookup an agent can afford before every payment stops being a detour.*
    #
    # So `?cached=1` answers from the cache and REFUSES TO SCAN. **When there is
    # nothing cached the answer is `not_computed`, which is a statement about US, and
    # never a zero, which would be a statement about the address.** *A buyer must not
    # receive our ignorance dressed as their reputation.*
    if _cheap_path or (request.args.get("cached") or "").strip().lower() in (
            "1", "true", "yes"):
        return jsonify({
            "ok": True,
            "receiver": receiver,
            "days": days,
            "read": "not_computed",
            "served_from_cache": False,
            "computed_at": None,
            "message": ("No audit of this address is held right now, and this mode does not "
                        "read the chain. Call the route without `cached=1` for a full audit."),
            "would_cost": ("one full audit: 63 RPC requests over a 7-day window, measured "
                           "13.12.2026 — which is why a per-payment check cannot do it"),
        }), 200

    report = audit_receiver(receiver, days)
    # Idempotent, and it makes the guarantee unconditional: whatever `audit_receiver`
    # returned, the body that leaves here carries the marker.
    stamp_figure_status(report)
    report["served_from_cache"] = False
    report["source"] = ("the chain, read on demand for the address you named "
                        "(eth_getLogs on USDC transfers to that exact address)")
    report["scope_note"] = ("Reads any receiver on request. The free route "
                            "/api/v1/seller-audit is the same engine fixed to "
                            "this service's own address.")
    report["buyer_note"] = (
        "A distinct paying address is not a distinct customer, and a clean read "
        "is not an endorsement: this reports who paid, never whether the seller "
        "is honest. Read `coverage` before the headline — if `complete` is false, "
        "the window was not read end to end and the figures are a floor."
    )
    store_audit(receiver, days, report)
    return jsonify(report), 200


@discovery_bp.route("/api/v1/receiver-check/sample")
def receiver_check_sample():
    """Free sample of the receiver check -- and the only sample here for a route the CALLER names.

    THE SHAPE COMES FROM THE ONE SOURCE, `_BAZAAR_OUTPUT_EXAMPLES`, like every other sample's. *A
    free sample showing a shape the paid route no longer returns teaches a buyer to expect the wrong
    document.*

    AND THIS SAMPLE HAS ONE JOB THE OTHERS DO NOT: **it must show the six limits**, because they are
    the product rather than a disclaimer. *A buyer who reads only this page should come away knowing
    what the report cannot claim.*
    """
    from main import _BAZAAR_OUTPUT_EXAMPLES

    example = dict(_BAZAAR_OUTPUT_EXAMPLES["/api/v1/receiver-check"])
    example["notes"] = [
        "`receiver` is REQUIRED and it is YOUR address, not ours -- the report is about the address "
        "you name.",
        "Every transfer is deduplicated by transaction hash AND log index, never by transaction "
        "alone: one transaction can carry several transfers.",
        "Every payer is classified ON-CHAIN as EOA, CONTRACT or DELEGATED, with the delegate printed "
        "for a delegation. A relayer (1,000+ distinct destinations) is named as one.",
        "The six `cannot_claim` lines are part of every report, paid or free. Read them before "
        "quoting any number above.",
        "A real report for a receiver you pick is available free before you pay -- ask.",
    ]
    return jsonify({
        "input": {
            "type": "http", "method": "GET",
            "queryParams": {
                "receiver": "The USDC receiver to report on (0x + 40 hex). Required.",
                "days": "Window in days. Optional.",
            },
            "example_url": (request.host_url.rstrip("/") + "/api/v1/receiver-check" + "?receiver="
                            "0x1111111111111111111111111111111111111111&days=30"),
        },
        "output_example": example,
        "paid_route": "/api/v1/receiver-check",
        "disclaimer": _sample_disclaimer("/api/v1/receiver-check"),
    })


@discovery_bp.route("/api/v1/census-delta/sample")
def census_delta_sample():
    """Free sample of the census delta -- the document shape, and all five limits with it.

    THE SHAPE COMES FROM THE ONE SOURCE, `_BAZAAR_OUTPUT_EXAMPLES`, like every other sample's: *a
    free sample that showed a shape the paid route no longer returns would teach a buyer to expect
    the wrong document*, and this route's whole product is the document.

    AT $25 THE SAMPLE HAS TO CARRY THE LIMITS, not a taste of the numbers. **A buyer deciding
    whether this is worth a month's price must be able to read what the report cannot say before
    paying**, so the five `cannot_say` lines travel in the example itself -- including the two that
    would otherwise be read as sales claims: a stopped agent may be a rename, and the payment rows
    MIX OUR OWN TEST TRAFFIC WITH CUSTOMERS, so nothing in the report is revenue.

    THE NUMBERS ARE ILLUSTRATIVE AND THE SAMPLE SAYS SO WHERE THE DOCUMENT DOES: the movements are
    the product, so the free copy publishes the shape and not the reading.
    """
    from main import _BAZAAR_OUTPUT_EXAMPLES

    example = dict(_BAZAAR_OUTPUT_EXAMPLES["/api/v1/census-delta"])
    example["notes"] = [
        "No query parameters: the two readings compared are named by the service, not chosen by "
        "the caller, so a plain GET is the whole request.",
        "Every figure states its month, its window and its denominator, and whether it is a total "
        "or a MINIMUM. `new_agents` is the minimum: an agent that arrived and left inside the "
        "month was captured by neither reading.",
        "The five `cannot_say` lines are part of every report, paid or free. Read the fourth "
        "twice: the payment rows mix our own test traffic with customers, so nothing here is "
        "revenue until the payer is known not to be ours.",
        "The report is built from two archived files rather than from a live query, which is what "
        "makes it reproducible: `python scripts/census_delta.py --json out.json` prints the same "
        "document, and the document names the two readings it compared.",
        "The dates and counts above are illustrative. The live document names the two readings, "
        "so a subscriber can re-check last month's report against the same two files.",
    ]
    return jsonify({
        "input": {
            "type": "http",
            "method": "GET",
            "queryParams": {},
            "note": ("No parameters. The baseline is a date this service carries rather than an "
                     "argument: the report names the two readings it compares, so last month's "
                     "report stays reproducible after a new month is archived."),
            "example_url": request.host_url.rstrip("/") + "/api/v1/census-delta",
        },
        "output_example": example,
        "paid_route": "/api/v1/census-delta",
        "disclaimer": _sample_disclaimer("/api/v1/census-delta"),
    })


@discovery_bp.route("/api/v1/since/sample")
def since_sample():
    """Free sample of the second-call product, and the only sample here with NO parameters.

    THE SHAPE COMES FROM THE ONE SOURCE, like every other sample's: `_BAZAAR_OUTPUT_EXAMPLES`. *A free
    sample that shows a shape the paid route no longer returns teaches a buyer to expect the wrong
    document.*

    AND THE SAMPLE HAS ONE JOB THE OTHERS DO NOT: it must make the PRECONDITION legible. **A buyer who
    reads only this page has to be able to tell that the delta appears on the second call and not the
    first**, or the first call looks like a product that did not work.
    """
    from main import _BAZAAR_OUTPUT_EXAMPLES

    example = dict(_BAZAAR_OUTPUT_EXAMPLES["/api/v1/since"])
    example["notes"] = [
        "This route takes NO query parameters: your footprint comes from the payment itself, not "
        "from the URL.",
        "On a first call it answers read='first_call' with the current state and `new_events` null, "
        "because there is no history to compare against.",
        "On a later call it answers read='delta' with the change since YOUR previous settlement.",
        "A failed read answers read='failed' with `new_events` null, never a zero: 'nothing changed' "
        "is indistinguishable from a quiet period.",
        "It reports two event streams over your own window. It is not a market summary and not a "
        "live feed.",
    ]
    return jsonify({
        "input": {
            "type": "http",
            "method": "GET",
            "queryParams": {},
            "note": ("No parameters. The window and the routes come from the settlement that paid "
                     "for this call."),
            "example_url": request.host_url.rstrip("/") + "/api/v1/since",
        },
        "output_example": example,
        "paid_route": "/api/v1/since",
        "disclaimer": _sample_disclaimer("/api/v1/since"),
    })


#: The missing-evidence cases this sample can show, asked for by a consumer by name (01.01.2027).
_SAMPLE_CASES = ("partial_zero", "not_computed")


def _sample_case_document(case, base_url, paid_path, cheap):
    """One companion sample for one missing-evidence case, in the shape the real route returns.

    **Built from the same `main._BAZAAR_OUTPUT_EXAMPLES` dicts the routes use and from the same
    `figure_status` derivation the reports use** — *a sample that teaches a buyer a shape, a field or a
    caveat the product no longer produces is worse than no sample, which is the defect this route's own
    comment has recorded since December.*
    """
    from main import _BAZAAR_OUTPUT_EXAMPLES
    from services.seller_audit import figure_status

    if case == "not_computed":
        # FIELD FOR FIELD from the real cached branch in `verify_seller` below: *a sample whose shape
        # differs from the answer is a sample that lies to a parser.*
        return {
            "input": {
                "type": "http", "method": "GET",
                "queryParams": {"receiver": "Base address to audit (0x + 40 hex). Required.",
                                "case": "partial_zero | not_computed — one of these two companion cases."},
                "example_url": ("%s%s?case=not_computed&receiver="
                                "0x1111111111111111111111111111111111111111" % (base_url, paid_path)),
            },
            "output_example": {
                "ok": True,
                "receiver": "0x1111111111111111111111111111111111111111",
                "days": 7,
                "read": "not_computed",
                "served_from_cache": False,
                "computed_at": None,
                "message": ("No audit of this address is held right now, and this mode does not "
                            "read the chain. Call the route without `cached=1` for a full audit."),
                "would_cost": ("one full audit: 63 RPC requests over a 7-day window, measured "
                               "13.12.2026 — which is why a per-payment check cannot do it"),
            },
            "paid_route": paid_path,
            "case": "not_computed",
            "case_reason": (
                "THE ZERO IS OURS, NOT THE ADDRESS'S. `not_computed` means this service holds no audit of "
                "that address and this mode does not read the chain — it is never a statement that the "
                "address has no payers. An agent must treat it as UNKNOWN: retrying, escalating to the "
                "full audit, or refusing to decide. A parser that maps it to 0 has invented evidence, "
                "which is the one failure this route exists to make impossible."),
            "disclaimer": _sample_disclaimer(paid_path),
        }

    # ── partial_zero: a partial read that happened to observe NOTHING ────────────────────────────────
    label, note = figure_status("partial")
    report = dict(_BAZAAR_OUTPUT_EXAMPLES["/api/v1/verify-seller"])
    report.update({
        "read": "partial",
        "figures_are": label,
        "figures_are_note": note,
        "coverage": {"complete": False, "lookback_days": 7, "scanned_blocks": 81150,
                     "failed_ranges": 3, "split_retries": 2},
        "payer_analysis": {
            "total_txs": 0,
            "total_usdc": 0.0,
            "unique_payers": 0,
            "external_unique_payers": 0,
            "known_verification_txs": 0,
            "repeat_payers": 0,
            "avg_check_usdc": 0.0,
            "noise": {"large_txs": 0, "large_tx_count": 0},
            "counts_are_floors": label == "floors",
            "counts_are_floors_note": note,
        },
        "verdict": ("Partial read: part of the window could not be read, so the zero here is "
                    "\"we have not finished looking\", never \"there are none\"."),
        "served_from_cache": False,
    })
    report["notes"] = [
        "Only incoming USDC transfers on Base to this exact address are read.",
        "A `partial` read reports its figures as a floor, never as a zero — and a floor of zero is "
        "not a zero.",
        "`coverage.complete = false` is the field that says so; `figures_are` and "
        "`payer_analysis.counts_are_floors` repeat it where the numbers are read.",
    ]
    return {
        "input": {
            "type": "http", "method": "GET",
            "queryParams": {"receiver": "Base address to audit (0x + 40 hex). Required.",
                            "case": "partial_zero | not_computed — one of these two companion cases."},
            "example_url": ("%s%s?case=partial_zero&receiver="
                            "0x1111111111111111111111111111111111111111" % (base_url, paid_path)),
        },
        "output_example": report,
        "paid_route": paid_path,
        "case": "partial_zero",
        "case_reason": (
            "A ZERO ON A PARTIAL READ IS NOT A ZERO. `coverage.complete = false` with three failed "
            "ranges means the scan did not finish; `unique_payers: 0` is therefore the count of what was "
            "READ, and the number of payers may be anything from zero upward. What remains unknown is "
            "exactly the part of the window that could not be read — so the answer is `partial` with "
            "`figures_are: \"floors\"`, and an agent should treat the figure as a lower bound rather than "
            "as evidence of absence. This is the case a complete read can never show it, and the one a "
            "parser is most likely to read as a clean zero."),
        "disclaimer": _sample_disclaimer(paid_path),
    }


@discovery_bp.route("/api/v1/verify-seller/sample")
@discovery_bp.route("/api/v1/verify-seller/cached/sample")
def verify_seller_sample():
    """Free sample of the $1.00 seller-verification report.

    Static, like every other sample here. It shows the shape AND the honesty
    rules — `coverage.complete` false with a `partial` read — because a buyer
    needs to see that an incomplete read is published as incomplete before
    trusting a complete one.

    **AND THE MISSING-EVIDENCE CASES, ASKED FOR BY NAME (01.01.2027).** *HydraAgentLabs tested this sample
    with their own parser on 26.12.2026 and wrote that their main ambiguity was "how `coverage.complete =
    true` coexists with `figures_are = floors`", asking for companion JSON for two cases — a partial read
    that observed **zero** payers, and `not_computed` — "each with a reason explaining what remains
    unknown", because that "would let agents test missing evidence without a paid request".* **A sample
    that only ever shows a complete read teaches a parser that a partial one is a zero**, so both cases are
    served from this route, chosen by `?case=`, built from the same example dicts the real routes use, and
    carrying a reason rather than a decoration.
    """
    from services.seller_audit import MAX_AUDIT_DAYS, MIN_AUDIT_DAYS
    # THE SHAPE COMES FROM THE ONE SOURCE, NOT FROM A SECOND COPY OF IT. This route
    # used to carry its own hand-written example, and the two copies had already
    # drifted: four `notes` here against two in `_BAZAAR_OUTPUT_EXAMPLES`, and the
    # floor marker added on 09.12 appeared in neither until this line existed.
    # *A free sample that shows a shape the paid route no longer returns is a sample
    # that teaches a buyer to expect the wrong document.* Only the longer `notes`
    # list is this route's own, because a free sample can afford to explain more.
    from main import _BAZAAR_OUTPUT_EXAMPLES

    example = dict(_BAZAAR_OUTPUT_EXAMPLES["/api/v1/verify-seller"])
    example["notes"] = [
        "Only incoming USDC transfers on Base to this exact address are read.",
        "Transfers at or above the large-transfer threshold are counted as "
        "treasury/exchange flows, not as per-call payments.",
        "Known reviewer/verification addresses are counted separately so they "
        "cannot inflate the customer count.",
        "A distinct paying address is not a distinct customer: one operator "
        "can pay from several wallets, and several agents can share one.",
        "`figures_are` (and `payer_analysis.counts_are_floors`) say whether the "
        "numbers are totals or FLOORS. On a `partial` read they are floors.",
    ]

    # WHICH PRODUCT THIS SAMPLE DESCRIBES, decided by the path, because the two paths are two
    # prices for one shape. Measured 18.12.2026: the moment the cheap sample was mounted on the
    # shared view it advertised `paid_route: /api/v1/verify-seller` at $0.05 -- **a free sample
    # overquoting its own product by 10x, which is the exact defect the whaleflow sample had
    # (67%) and the reason the disclaimer is generated from the price map.**
    _cheap = request.path.rstrip("/").endswith("/cached/sample")
    # ── ONE OF THE TWO MISSING-EVIDENCE CASES, when the caller names one (01.01.2027) ────────────────
    # *An unknown value falls through to the ordinary sample rather than to an error: a free sample that
    # 400s on a typo teaches a parser nothing and costs a buyer a round trip.*
    _case = (request.args.get("case") or "").strip().lower().replace("-", "_")
    if _case in _SAMPLE_CASES:
        return jsonify(_sample_case_document(
            _case, request.host_url.rstrip("/"),
            "/api/v1/verify-seller/cached" if _cheap else "/api/v1/verify-seller", _cheap)), 200
    _paid_path = ("/api/v1/verify-seller/cached" if _cheap
                  else "/api/v1/verify-seller")
    _example = dict(_BAZAAR_OUTPUT_EXAMPLES[_paid_path])
    if _cheap:
        # The cheap sample explains the ONE thing a buyer of it needs to know that the full
        # sample does not: that a miss is `not_computed` rather than a zero.
        _example["notes"] = [
            "This is the CACHED verdict: it answers from an audit store and never reads the "
            "chain, which is why it costs $0.005 rather than $0.05.",
            "When nothing is cached for the address the answer is read='not_computed' -- a "
            "statement about US, never a zero about the address.",
            "The full 7-day scan, with coverage and every guard, is /api/v1/verify-seller.",
            "A distinct paying address is not a distinct customer: one operator can pay from "
            "several wallets, and several agents can share one.",
        ]
    else:
        example = _example

    return jsonify({
        "input": {
            "type": "http",
            "method": "GET",
            "queryParams": {
                "receiver": "Base address to audit (0x + 40 hex). Required.",
                "days": f"window in days, {MIN_AUDIT_DAYS}-{MAX_AUDIT_DAYS}, "
                        "default 7. Optional.",
            },
            "example_url": (request.host_url.rstrip("/") + _paid_path + "?receiver="
                            "0x1111111111111111111111111111111111111111&days=7"),
        },
        "output_example": _example,
        "paid_route": _paid_path,
        # The disclaimer is generated from the price map, like every other
        # sample's: a typed price here is how the free sample for
        # /api/v1/whaleflow once overquoted its own product by 67%. The
        # `partial` case below is extra honesty this route needs and the others
        # do not, so it is carried alongside the generated sentence rather than
        # replacing it.
        "disclaimer": (_sample_disclaimer(_paid_path)
                       + " The `partial` case looks like this: read \"partial\", "
                         "coverage.complete false, and a verdict saying the "
                         "figures are a floor rather than a zero."),
    }), 200


@discovery_bp.route("/api/bot-status/sample")
def bot_status_sample():
    """Free static sample of GET /api/bot-status (no payment)."""
    return jsonify({
        "input": {"method": "GET", "parameters": [],
                  "parameters_note": "No parameters — call as-is.",
                  "example_url": request.host_url.rstrip("/") + "/api/bot-status"},
        "output_example": {
            "status": "ok",
            "heartbeat_at": "2026-11-01T10:00:00+00:00",
            "subscribers": 12,
            "commands_processed": 48,
            "service_wallet": {"state": "active"},
        },
        "paid_route": "/api/bot-status",
        "disclaimer": _sample_disclaimer("/api/bot-status"),
    }), 200


@discovery_bp.route("/api/arb/opportunities/sample")
def arb_sample():
    """Free static sample of GET /api/arb/opportunities (no payment)."""
    return jsonify({
        "input": {"method": "GET", "parameters": [],
                  "parameters_note": "No parameters — call as-is.",
                  "example_url": request.host_url.rstrip("/") + "/api/arb/opportunities"},
        "output_example": {
            "refresh_seconds": 60,
            "opportunities": [
                {"pair": "WETH/USDC", "buy_dex": "Uniswap V3",
                 "sell_dex": "Aerodrome", "spread_pct": 0.42,
                 "gross_profit_pct": 0.38,
                 "refreshed_at": "2026-11-01T10:00:00+00:00"},
            ],
        },
        "paid_route": "/api/arb/opportunities",
        "disclaimer": _sample_disclaimer("/api/arb/opportunities"),
    }), 200


@discovery_bp.route("/api/v1/demand-census/sample")
def demand_census_sample():
    """Free static sample of GET /api/v1/demand-census (no payment).

    THIS SAMPLE IS THE SCHEMA, NOT A PREVIEW OF THE DATA, and the difference is
    the whole reason the sample exists. The paid document's value is its
    per-agent table; nothing here may disclose an agent that actually calls us,
    so the example row is invented and the figures are illustrative. What a
    buyer gets for free is the ability to see EXACTLY which keys a $0.25
    document will carry — which is what decides whether the call is worth
    making at this price — and the method by which they were counted.

    Read from main's own output example rather than retyped here, so the free
    page and the 402 challenge can never describe two different documents. The
    price in the disclaimer is generated by `_sample_disclaimer` from the
    paywall's own map, for the reason recorded there.
    """
    from main import _BAZAAR_OUTPUT_EXAMPLES

    return jsonify({
        "input": {"method": "GET", "parameters": [],
                  "parameters_note": "No parameters — call as-is.",
                  "example_url": (request.host_url.rstrip("/")
                                  + "/api/v1/demand-census")},
        "output_example": _BAZAAR_OUTPUT_EXAMPLES["/api/v1/demand-census"],
        "paid_route": "/api/v1/demand-census",
        "schema_note": (
            "The live call returns this document with this service's own "
            "figures, including the full per-agent list. The window is "
            "reported from MIN/MAX of the source data, never assumed."),
        "disclaimer": _sample_disclaimer("/api/v1/demand-census"),
    }), 200


@discovery_bp.route("/api/v1/endpoint-demand/sample")
def endpoint_demand_sample():
    """Free static sample of GET /api/v1/endpoint-demand (no payment).

    THE SAMPLE IS THE SCHEMA, AND FOR THIS ROUTE THAT IS THE WHOLE DECISION. Its buyer is
    deciding whether to measure a market, and what decides that is the shape of the answer —
    whether the window travels with the figure, whether the coverage says a chunk was refused,
    and whether the limits are stated. **The `cannot_say` block is the part worth reading before
    paying**, because a demand figure that does not say what it cannot say is a number a buyer
    will over-trust. The example is the illustrative one from the 402 challenge, so the free
    page and the paid envelope cannot describe two different documents.
    """
    from main import _BAZAAR_OUTPUT_EXAMPLES

    return jsonify({
        "input": {"method": "GET",
                  "parameters": ["url"],
                  "parameters_note": ("`url` is required: the x402 endpoint to measure, as a "
                                      "full https URL."),
                  "example_url": (request.host_url.rstrip("/")
                                  + "/api/v1/endpoint-demand"
                                    "?url=https://example.test/api/paid")},
        "output_example": _BAZAAR_OUTPUT_EXAMPLES["/api/v1/endpoint-demand"],
        "paid_route": "/api/v1/endpoint-demand",
        "schema_note": (
            "The live call returns this document about the endpoint you name, with the window "
            "read from the rows themselves and the coverage stating whether any chunk was "
            "refused. An endpoint nobody has measured is refused with `payment_taken: false` "
            "rather than sold an empty aggregate."),
        "disclaimer": _sample_disclaimer("/api/v1/endpoint-demand"),
    }), 200


# ── A2A (Agent2Agent) surface ───────────────────────────────────────────────
# An Agent Card at the standard path, plus a JSON-RPC endpoint that does one
# real, useful, honest thing: it answers a request for one of our data products
# with that product's FREE SAMPLE and the exact terms to buy the live one.
#
# WHY IT DOES NOT DELIVER THE PAID DATA ITSELF. These products are sold per call
# through the x402 paywall on the HTTP routes. An A2A endpoint that handed the
# live payload over for free would give the product away; one that claimed to
# sell it with no payment rail would be lying. So the skill really is "show me
# the shape and the price" — which is exactly what the free /sample routes
# already answer — and the paid path stays where it is and is pointed to
# explicitly. Nothing here invents data and nothing here undercuts the paywall.
#
# THE CARD MUST NOT DESCRIBE MORE THAN THIS. `streaming` and `pushNotifications`
# are declared FALSE, and no security scheme is advertised, because neither is
# implemented and this endpoint needs no credential. A card that advertises a
# method answering -32601 is precisely the "card pointing at a non-working
# endpoint" failure the card exists to avoid.
A2A_PROTOCOL_VERSION = "0.3.0"
A2A_AGENT_VERSION = "1.0.0"

# ── ERC-8004 agent identity ─────────────────────────────────────────────────
#: The agentId minted on Base, 29.11.2026, block 63,795,967, tx
#: `0x64ee63ca5796590cbaf07b942b06573d7060fe50b585e45e472512505b203651`.
#: It is a constant rather than a lookup because the registration file is served
#: on every request and a chain read per request would be a new failure mode for
#: a fact that changes once.
ERC8004_AGENT_ID = 1231755
#: `{namespace}:{chainId}:{identityRegistry}` — the spec's globally unique agent
#: identifier. The registry address is the same on every supported chain.
ERC8004_AGENT_REGISTRY = (
    "eip155:8453:0x8004A169FB4a3325136EB29fA0ceB6D2e539a432")

#: Tasks live in memory and expire. This surface is a discovery convenience, not
#: a system of record, and a task that outlives its process is gone — saying so
#: is better than a lookup that appears to succeed and silently invents one.
A2A_TASK_TTL_SECONDS = 3600
A2A_MAX_TASKS = 500
_a2a_tasks: dict = {}
_a2a_task_lock = threading.Lock()


def _a2a_sample_builders() -> dict:
    """Paid route -> the view function that builds its free sample.

    Looked up rather than listed twice: a route with no sample is dropped from
    the catalogue below instead of being advertised and then 404ing.
    """
    return {
        "/api/v1/signal": signal_sample,
        "/api/stats": stats_sample,
        "/api/v1/whaleflow": whaleflow_sample,
        "/api/sales": sales_sample,
        "/api/bot-status": bot_status_sample,
        "/api/arb/opportunities": arb_sample,
        "/api/v1/verify-seller": verify_seller_sample,
        # The census was promoted into REAL_X402_ROUTES on 26.11.2026 and its
        # free sample existed from 24.11; without this row the catalogue would
        # have skipped the route it was promoted for, which is exactly the
        # "advertised and then 404ing" case this dict exists to prevent.
        "/api/v1/demand-census": demand_census_sample,
        # The endpoint demand measurement (07.12.2026). Its sample exists for the same reason the
        # census's does, one level further out: the buyer is deciding whether to MEASURE a market,
        # and the shape of the answer — the window, the coverage, the `cannot_say` block — is what
        # the decision turns on. Without this row the A2A catalogue would skip a route that is in
        # the vitrine, which is the "advertised and then 404ing" case this dict exists to prevent.
        "/api/v1/endpoint-demand": endpoint_demand_sample,
        # THE CHEAP TIER (18.12.2026). It shares `verify_seller_sample`, which is path-aware
        # and therefore describes the CHEAP product when called from its own sample route —
        # *one builder, two products, and the builder reads `request.path` rather than being
        # copied.* Without this row the A2A catalogue would skip a route that is in the
        # vitrine, the "advertised and then 404ing" case this dict exists to prevent.
        "/api/v1/verify-seller/cached": verify_seller_sample,
        # THE SECOND-PAYMENT ROUTE (19.12.2026). Without this row the A2A catalogue would skip a
        # route that IS in the vitrine, which is the "advertised and then 404ing" case this dict
        # exists to prevent.
        "/api/v1/since": since_sample,
        # THE RECEIVER CHECK (19.12.2026). Without this row the A2A catalogue would skip a route
        # that IS in the vitrine -- the "advertised and then 404ing" case this dict prevents.
        "/api/v1/receiver-check": receiver_check_sample,
        # THE CENSUS DELTA (20.12.2026). Without this row the A2A catalogue would skip the one
        # product here whose free sample is the ONLY way to read the limits before paying $25 --
        # which is the case this dict exists to prevent, at the price where it matters most.
        "/api/v1/census-delta": census_delta_sample,
    }


def _a2a_products(base_url: str) -> list:
    """The catalogue: the single public vitrine, joined to the paywall's prices.

    Prices come from `_route_price` — the same map the 402 reads — for the reason
    recorded there: a discovery surface that quotes an alias can advertise a
    number no caller is ever charged.
    """
    from main import REAL_X402_ROUTES

    builders = _a2a_sample_builders()
    out = []
    for route in REAL_X402_ROUTES:
        endpoint = route["endpoint"]
        if endpoint not in builders:
            continue
        out.append({
            "id": route["id"],
            "name": route.get("name", ""),
            "description": (route.get("description") or "").strip(),
            "endpoint": endpoint,
            "method": route.get("method", "GET"),
            "price_usdc": _route_price(endpoint),
            "sample": "%s/sample" % endpoint,
            "live_url": base_url + endpoint,
        })
    return out


def _a2a_tokens(product: dict) -> set:
    """The words that should select this product from a plain-language request."""
    last = product["endpoint"].rstrip("/").rsplit("/", 1)[-1]
    words = {product["id"].lower(), last.lower()}
    words.update(part.lower() for part in product["id"].split("-"))
    words.update(word.lower().strip(",.") for word in product["name"].split())
    return {word for word in words if len(word) >= 3}


def _a2a_pick(text: str, products: list):
    """The product a request asks for, or None when it is not clear.

    Scored by the total length of the matching tokens, so a longer, more
    specific word beats an incidental short one. Returning None for an unclear
    request is deliberate: answering with the wrong product would be a
    fabricated answer wearing the costume of a helpful one, and the caller can
    read the full catalogue instead.
    """
    low = (text or "").lower()
    best, best_score = None, 0
    for product in products:
        score = sum(len(tok) for tok in _a2a_tokens(product) if tok in low)
        if score > best_score:
            best, best_score = product, score
    return best


def _a2a_sample_payload(endpoint: str):
    """The free sample for one route, or None if it cannot be produced.

    The sample views already own the shape and the price disclaimer, so they are
    CALLED rather than re-described. Re-typing the schema here is how the two
    copies drift, and a sample that disagrees with the live response is worse
    than no sample.
    """
    builder = _a2a_sample_builders().get(endpoint)
    if builder is None:
        return None
    try:
        built = builder()
        response = built[0] if isinstance(built, tuple) else built
        return response.get_json()
    except Exception as exc:                      # noqa: BLE001
        return {"unavailable": type(exc).__name__}


def _a2a_how_to_pay(base_url: str) -> dict:
    """Machine-readable purchase terms — the same facts the 402 carries."""
    from main import (X402_CHAIN_ID, X402_RECEIVER_ADDRESS, X402_USDC_CONTRACT)

    return {
        "protocol": "x402",
        "version": "2",
        "network": "eip155:%d" % X402_CHAIN_ID,
        "chain": "base",
        "chain_id": X402_CHAIN_ID,
        "asset": "USDC",
        "token_contract": X402_USDC_CONTRACT,
        "pay_to": X402_RECEIVER_ADDRESS,
        "price_per_call_usdc": _cheapest_route_price(),
        "price_max_usdc": _dearest_route_price(),
        "flow": [
            "GET the live URL with no credential; it answers 402",
            "read PAYMENT-REQUIRED (or the JSON body): accepts[0].amount is "
            "ATOMIC USDC (6 decimals) — 3000 means $0.003, not $3000",
            "sign an EIP-3009 transferWithAuthorization for accepts[0].amount "
            "to accepts[0].payTo",
            "retry the same URL with the PAYMENT-SIGNATURE header",
        ],
        "terms": "%s/.well-known/x402" % base_url,
        "discovery": {
            "openapi": "%s/openapi.json" % base_url,
            "agents_json": "%s/agents.json" % base_url,
            "mcp_manifest": "%s/api/mcp/manifest" % base_url,
            "llms_txt": "%s/llms.txt" % base_url,
        },
    }


def _a2a_catalogue_text(products: list) -> str:
    lines = ["Kristo Intelligence — pay-per-call data API for AI agents on Base.",
             "Live data is bought at the HTTP routes below; this A2A surface "
             "answers with the free sample for a product and its exact terms.",
             ""]
    for product in products:
        lines.append("%-20s %s USDC/call  live: %s  sample: %s"
                     % (product["id"], ("%.3f" % product["price_usdc"]),
                        product["live_url"], product["sample"]))
    return "\n".join(lines)


def _a2a_task(text: str, base_url: str, message: dict) -> dict:
    """Build the completed task for one request. Never invents a value."""
    products = _a2a_products(base_url)
    chosen = _a2a_pick(text, products)
    task_id = "task-" + secrets.token_hex(12)
    now = datetime.now(timezone.utc).isoformat()

    if chosen is None:
        answer = ("I could not tell which product you are asking for, so here is "
                  "the whole catalogue rather than a guess.\n\n"
                  + _a2a_catalogue_text(products))
        data = {"matched": None, "catalogue": products,
                "how_to_pay": _a2a_how_to_pay(base_url)}
    else:
        sample = _a2a_sample_payload(chosen["endpoint"])
        answer = (
            "Product: %s (%s)\n"
            "Live data: %s — %.3f USDC per call over x402 on Base.\n"
            "This A2A endpoint does NOT return the live payload; it returns the "
            "free sample and the terms, so that nothing is given away and "
            "nothing is promised that is not sold.\n"
            "Free sample: %s"
            % (chosen["name"], chosen["id"], chosen["live_url"],
               chosen["price_usdc"], chosen["sample"]))
        data = {"matched": chosen["id"], "product": chosen,
                "free_sample": sample, "how_to_pay": _a2a_how_to_pay(base_url)}

    return {
        "kind": "task",
        "id": task_id,
        "contextId": "ctx-" + secrets.token_hex(8),
        "status": {"state": "completed", "timestamp": now},
        "history": [message] if message else [],
        "artifacts": [{
            "artifactId": "artifact-" + secrets.token_hex(8),
            "name": (chosen["id"] if chosen else "catalogue"),
            "description": ("Free sample and exact paid terms for one product."
                            if chosen else
                            "The full product catalogue with prices."),
            "parts": [
                {"kind": "text", "text": answer},
                {"kind": "data", "data": data},
            ],
        }],
    }


def _a2a_remember(task: dict) -> None:
    """Store a task, evicting the expired and then the oldest."""
    now = time.time()
    with _a2a_task_lock:
        for key in [k for k, v in _a2a_tasks.items()
                    if now - v.get("_stored_at", 0) > A2A_TASK_TTL_SECONDS]:
            _a2a_tasks.pop(key, None)
        while len(_a2a_tasks) >= A2A_MAX_TASKS:
            _a2a_tasks.pop(min(_a2a_tasks,
                               key=lambda k: _a2a_tasks[k].get("_stored_at", 0)),
                           None)
        _a2a_tasks[task["id"]] = dict(task, _stored_at=now)


def _a2a_public(task: dict) -> dict:
    """The task as served: the internal bookkeeping key is not part of the spec."""
    return {k: v for k, v in task.items() if not k.startswith("_")}


def _a2a_message_text(message) -> str:
    """Flatten an A2A message's parts into text. Both v0.2 and v0.3 part keys."""
    if not isinstance(message, dict):
        return ""
    chunks = []
    for part in message.get("parts") or []:
        if not isinstance(part, dict):
            continue
        if isinstance(part.get("text"), str):
            chunks.append(part["text"])
        elif isinstance(part.get("data"), dict):
            chunks.append(json.dumps(part["data"]))
    return "\n".join(chunks)


def _a2a_rpc_error(req_id, code: int, message: str, data=None):
    error = {"code": code, "message": message}
    if data is not None:
        error["data"] = data
    return jsonify({"jsonrpc": "2.0", "id": req_id, "error": error}), 200


#: THE HANDORA MARKETPLACE CLAIM (28.12.2026), SERVED RATHER THAN DESCRIBED.
#:
#: Handora lists x402 endpoints for free and takes no fee -- buyers pay the `payTo` in our own 402.
#: The only proof it asks for is that the host serving the endpoint controls it, and the proof is this
#: token at the path below. **It is a PUBLIC proof file and not a credential:** it says "whoever serves
#: this controls the host", which is true of anyone who can deploy here. The delist key that came with
#: it IS a credential and lives in `secrets/handora_listing.json`, never in the repository.
#:
#: WHY IT IS WORTH A ROUTE. This project's whole problem is that the market cannot find it, and a live
#: marketplace with a search engine that agents actually query is the cheapest distribution offered to
#: it all year. *The invitation arrived on 19.12.2026 and every link in it returned 404 -- it needed
#: `www` -- so it sat unactionable for nine days. The reply therefore carried the measurement rather
#: than a request, and they fixed the invitation within the hour.*
HANDORA_CLAIM_PATH = "/.well-known/a2a-marketplace-claim.txt"
#: THE DEFAULT IS THE VALUE, AND THE ENVIRONMENT CAN ROTATE IT. *The claim token is public by
#: construction — served at a well-known path as the proof of host control — so it lives here the way
#: the USDC address and the IndexNow key do, and `test_the_claim_token_is_not_the_delist_key` asserts
#: its shape and that the DELIST key (`hsk_…`) never appears in this tree.*
HANDORA_CLAIM_TOKEN = (os.getenv("HANDORA_CLAIM_TOKEN", "") or "handora_claim_ea1b3a3722f3238f35e1b7e7ebfcec32").strip()
HANDORA_LISTING_ID = "ol_8cd6b3c26ccd16a0"


@discovery_bp.route(HANDORA_CLAIM_PATH)
def handora_marketplace_claim():
    """The host-ownership proof Handora's listing flow asks for, in plain text."""
    return Response(HANDORA_CLAIM_TOKEN + "\n", mimetype="text/plain")


@discovery_bp.route("/.well-known/x402-payto.json")
def x402_payto_proof():
    """The payout proof: which address this host is paid at, signed by that address's own wallet.

    THE SPEC'S FILE SHAPE, section 3.2 — `version`, `domain`, and one entry per address:

        {"version": 1, "domain": "<the host it is served from>",
         "payTo": [{"address": "0x…", "issued": "YYYY-MM-DD", "signature": "0x…"}]}

    THREE PROPERTIES OF THE SHAPE ARE LOAD-BEARING, and each is the spec's requirement rather than a
    stylistic choice:

    * **`domain` MUST equal the host it is served from**, so it is built from `request.host` here and
      never from a constant. *A file that names another host is `malformed` to a verifier, and the
      point of the file is that it covers exactly one host.*
    * **No redirects, small, few entries.** The draft says verifiers MUST NOT follow redirects and
      SHOULD read at most 64 KB and 20 entries; one entry and no redirect is what that asks for.
    * **Free, like every other proof file on this service.** A proof that cannot be read without
      paying is not a proof — the same rule as `/.well-known/x402-trust.txt` and the claim files.

    WHAT IT DOES NOT DO, stated because the draft is explicit and a reader should not have to infer it:
    **the file is only as strong as the web server.** Someone who takes the server over can serve a
    rewritten 402 and a rewritten file, both signed with a wallet of their own; the spec grades this
    `site_signed`, below `dns_signed`, and the defence against that case is a verifier's history (its
    hold on a newly listed address), not this document. **For this host there is no DNS upgrade
    available at all** — the zone belongs to Render, and the draft forbids verifiers from accepting a
    record on a shared-hosting parent like `onrender.com` — which is why the file is served rather
    than merely described.
    """
    from main import X402_RECEIVER_ADDRESS

    domain = (request.host or "").split(":")[0].lower()
    # The published signature is bound to ONE host: it was signed over the production domain, so
    # serving it under any other host would hand a verifier a signature that cannot verify — the
    # honest thing is to publish the entry only where it is true, and to say so in `note`.
    if domain != X402_PAYTO_PROOF_DOMAIN:
        return jsonify({
            "version": 1,
            "domain": domain,
            "payTo": [],
            "note": ("No proof is published for this host. The signature this service holds was made "
                     "over %s, and a signature for one domain does not verify for another — serving "
                     "it here would be a proof that fails." % X402_PAYTO_PROOF_DOMAIN),
        }), 200

    payload = {
        "version": 1,
        "domain": domain,
        "payTo": [{
            "address": X402_RECEIVER_ADDRESS,
            "issued": X402_PAYTO_PROOF_ISSUED,
            "signature": X402_PAYTO_PROOF_SIGNATURE,
        }],
        # The signed message, reproduced so a verifier can rebuild it without reading this repository.
        # It is not a spec field; an unknown key is ignored by a spec reader, and a reader that wants
        # to check the signature by hand has the exact text in front of it.
        "signed_message": x402_payto_proof_message(
            domain, X402_RECEIVER_ADDRESS, X402_PAYTO_PROOF_ISSUED),
    }
    response = jsonify(payload)
    # A proof is a document to be cached by the verifier on its own terms, not by a browser.
    response.headers["Cache-Control"] = "public, max-age=3600"
    response.headers["Content-Type"] = "application/json"
    return response


@discovery_bp.route("/.well-known/agent-card.json")
def agent_card():
    """The A2A Agent Card (protocol 0.3.0), at the standard discovery path.

    Every field here is one a caller can check against a live response: the
    skills are the paid routes, each naming the free sample that documents
    it and the price the 402 actually charges.
    """
    base_url = request.host_url.rstrip("/")
    products = _a2a_products(base_url)
    # The A2A card and the x402 challenge must advertise the SAME icon in the
    # SAME format. They were two hand-written "/static/icons/kristo.svg" strings,
    # and the Bazaar accepts JPG/JPEG/PNG/WebP/GIF but not SVG — so the shared
    # constant is what stops one surface being fixed and the other left stale.
    from main import X402_ICON_PATH
    return jsonify({
        "protocolVersion": A2A_PROTOCOL_VERSION,
        "name": "Kristo Intelligence",
        "description": (
            "Pay-per-call data API for AI agents on Base: live DeFi trading "
            "signals, whale flow (USDC transfers of $5M or more), cross-DEX "
            "arbitrage radar, on-chain sales history, market stats and the "
            "demand census behind this service's own paywall. %d routes, each "
            "bought per call with USDC over x402 — no subscription and no API "
            "key. This A2A endpoint answers a request for a product with that "
            "product's free sample and its exact terms; the live data itself is "
            "bought at the HTTP route, because that is what the paywall sells."
            % len(products)
        ),
        "url": "%s/a2a" % base_url,
        "version": A2A_AGENT_VERSION,
        "preferredTransport": "JSONRPC",
        "provider": {"organization": "Kristo Intelligence", "url": base_url},
        "documentationUrl": "%s/llms.txt" % base_url,
        "iconUrl": "%s%s" % (base_url, X402_ICON_PATH),
        # Declared false because they are NOT implemented. See the note above.
        "capabilities": {
            "streaming": False,
            "pushNotifications": False,
            "stateTransitionHistory": False,
        },
        "defaultInputModes": ["text/plain", "application/json"],
        "defaultOutputModes": ["text/plain", "application/json"],
        "skills": [
            {
                "id": product["id"],
                "name": product["name"],
                "description": (
                    "%s Free sample (no payment, no key): %s. Live data: %s at "
                    "%.3f USDC per call over x402 on Base."
                    % (product["description"], base_url + product["sample"],
                       product["live_url"], product["price_usdc"])),
                "tags": ["x402", "base", "usdc", product["id"]],
                "examples": [
                    "Show me the %s sample and what it costs" % product["name"],
                    "What are the terms for %s?" % product["endpoint"],
                ],
                "inputModes": ["text/plain"],
                "outputModes": ["application/json"],
            }
            for product in products
        ],
        # A non-standard block, and honest about being one: it is the same
        # payment facts the 402 and agents.json already publish, repeated where
        # an A2A client will look for them.
        "x402": _a2a_how_to_pay(base_url),
    }), 200


@discovery_bp.route("/a2a", methods=["GET", "POST"])
def a2a_endpoint():
    """Minimal A2A JSON-RPC: `message/send` and `tasks/get`, honestly.

    A GET is answered with a short description rather than a 405, because a
    directory (and a person) checking whether the card's URL is alive should get
    something readable instead of a protocol error about the wrong verb.
    """
    if request.method == "GET":
        base_url = request.host_url.rstrip("/")
        return jsonify({
            "protocol": "A2A",
            "protocolVersion": A2A_PROTOCOL_VERSION,
            "transport": "JSONRPC",
            "card": "%s/.well-known/agent-card.json" % base_url,
            "methods": ["message/send", "tasks/get"],
            "note": ("POST a JSON-RPC 2.0 request with method message/send. "
                     "This surface answers with a product's free sample and its "
                     "exact paid terms; the live data is bought at the HTTP "
                     "route over x402."),
        }), 200

    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return _a2a_rpc_error(None, -32700, "Parse error: body is not a JSON object")

    req_id = body.get("id")
    method = body.get("method")
    params = body.get("params")
    if not isinstance(params, dict):
        params = {}

    if body.get("jsonrpc") != "2.0" or not isinstance(method, str):
        return _a2a_rpc_error(req_id, -32600,
                              "Invalid Request: jsonrpc must be \"2.0\" and "
                              "method must be a string")

    base_url = request.host_url.rstrip("/")

    if method == "message/send":
        message = params.get("message")
        if not isinstance(message, dict):
            return _a2a_rpc_error(req_id, -32602,
                                  "Invalid params: message must be an object")
        text = _a2a_message_text(message)
        try:
            task = _a2a_task(text, base_url, message)
        except Exception as exc:                  # noqa: BLE001
            return _a2a_rpc_error(req_id, -32603,
                                  "Internal error building the task",
                                  {"type": type(exc).__name__})
        _a2a_remember(task)
        return jsonify({"jsonrpc": "2.0", "id": req_id,
                        "result": _a2a_public(task)}), 200

    if method == "tasks/get":
        task_id = params.get("id")
        if not isinstance(task_id, str) or not task_id:
            return _a2a_rpc_error(req_id, -32602,
                                  "Invalid params: id must be a task id string")
        with _a2a_task_lock:
            task = _a2a_tasks.get(task_id)
        if task is None:
            # A2A's TaskNotFound. Not a fabricated empty task: tasks are held in
            # memory only, so one from before a restart really is gone.
            return _a2a_rpc_error(
                req_id, -32001, "Task not found: %s" % task_id,
                {"note": "Tasks are kept in memory and expire after %d seconds."
                         % A2A_TASK_TTL_SECONDS})
        return jsonify({"jsonrpc": "2.0", "id": req_id,
                        "result": _a2a_public(task)}), 200

    return _a2a_rpc_error(
        req_id, -32601, "Method not found: %s" % method,
        {"supported": ["message/send", "tasks/get"],
         "note": ("message/stream and the push-notification methods are not "
                  "implemented, which is why the agent card declares streaming "
                  "and pushNotifications as false.")})


def _mcp_tools(base_url):
    """Shared MCP tool definitions — served identically by the SSE endpoint
    (/mcp/sse) and the Streamable HTTP endpoint (POST /mcp). Each tool
    advertises its x402 price so the agent can pay before calling; paid
    calls still flow through the regular 402 paywall.

    Every paid route is exposed. This list used to carry only three of the six,
    so an MCP client could not buy /api/v1/signal (the flagship product),
    /api/v1/whaleflow or /api/arb/opportunities at all — while agents.json
    described all six and the tools' own descriptions pointed only at each
    other. The names match agents_json() so one product is not two names.

    Prices are read from X402_PRICE_MAP, which is the paywall's own source of
    truth, instead of the flat X402_FEE_USDC alias they used before: every route
    price is environment-overridable, so a hardcoded value here would silently
    advertise a price the paywall does not charge.
    """
    from main import (
        X402_CHAIN_ID,
        X402_FEE_USDC,
        X402_PRICE_MAP,
        X402_RECEIVER_ADDRESS,
        X402_USDC_CONTRACT,
    )

    def _price(route):
        return float(X402_PRICE_MAP.get(route, X402_FEE_USDC))

    def _tool(name, route, description, input_schema=None):
        """One MCP tool. `input_schema` is omitted by every route that takes no
        input; /api/v1/verify-seller requires a `receiver`, and an MCP tool that
        declares an empty schema while its route demands a query parameter tells
        the agent the call is complete when it is not.
        """
        return {
            "name": name,
            "description": description,
            "inputSchema": (input_schema if input_schema is not None
                            else {"type": "object", "properties": {},
                                  "additionalProperties": False}),
            # MACHINE-READABLE "THIS ONLY READS", and it is not cosmetic.
            #
            # Every tool here is a pure read: a chain scan, a market snapshot, a
            # status read. The DESCRIPTIONS have always said so in prose — "Read-
            # only operation, no side effects" — but the protocol carries that
            # fact in `annotations`, and a client that reads the annotation
            # instead of the sentence saw nothing at all. Two directories said so
            # in public, and a buyer sees it before paying:
            #
            #   mcptry, per tool: "This tool isn't marked read-only, so it MAY
            #   CHANGE SOMETHING on the server or in an account you connected.
            #   [I understand, run it anyway]"
            #
            #   Glama's TDQS, per tool: "WITH NO ANNOTATIONS SUPPLIED, the
            #   description carries the full burden" — and scored the behavior
            #   dimension 4/5 for exactly that reason, across all seven.
            #
            # That warning sat in front of a paid call that only reads. Friction
            # there is expensive and it is also simply untrue, and an agent
            # deciding whether to spend is the audience this file exists for.
            #
            # `openWorldHint` is TRUE on purpose and is not a hedge: the answers
            # genuinely depend on the outside world — Base, CoinGecko,
            # DEXScreener — so a client should expect them to change between
            # calls. Claiming otherwise would be the dishonesty in the other
            # direction.
            "annotations": {
                "readOnlyHint": True,
                "destructiveHint": False,
                "idempotentHint": True,
                "openWorldHint": True,
            },
            "x402": {"price_usdc": _price(route), "chain_id": X402_CHAIN_ID,
                     "receiver": X402_RECEIVER_ADDRESS,
                     "token_contract": X402_USDC_CONTRACT,
                     "endpoint": f"{base_url}{route}"},
        }

    # The payment facts live in each tool's structured `x402` block (price,
    # receiver, chain, token) and once in the registry artifact's pricing.note.
    # They used to be repeated as a prose sentence at the end of EVERY tool
    # description, and seven copies of it pushed the publisher extension past
    # the registry's 4096-byte limit — publishing failed with a 400 that
    # `mcp-publisher validate` called valid.
    return [
        _tool(
            "get_market_stats", "/api/stats",
            "Read-only; no parameters. Returns "
            "the live Base market snapshot: aggregated activity, daily "
            "request/sales counters, the official agent catalog, and "
            "real-time market data (CoinGecko, DEXScreener, Fear & Greed). "
            "Use it for market context and price/indicator lookups; use "
            "get_onchain_sales for paid-call revenue and get_bot_status for "
            "integration health. ",
        ),
        _tool(
            "get_onchain_sales", "/api/sales",
            "Read-only; no parameters. Returns "
            "the real on-chain payment history to this service's fee "
            "receiver on Base: total_volume_usd, total_sales, by_token, up "
            "to 100 history rows (tx hash, payer, amount, block, "
            "timestamp), source=\"real_blockchain\". Authoritative for "
            "provable revenue; wallet_address, usdc_balance and market_data "
            "are convenience copies for one-call use. ",
        ),
        _tool(
            "get_bot_status", "/api/bot-status",
            "Read-only; no parameters. Returns "
            "the service's Telegram integration status as JSON: "
            "telegram_bot_running, telegram_token_configured, "
            "last_heartbeat, uptime_started, messages_sent, active_users, "
            "commands_processed, vip_invites_sent, and the full wallet "
            "state. Authoritative for wallet state, and for whether this "
            "service's monitoring is alive: check the heartbeat before "
            "trusting other outputs. ",
        ),
        _tool(
            "get_trading_signal", "/api/v1/signal",
            "Read-only; no parameters. Returns "
            "this service's flagship trading-agent signals for ETH, ONDO, "
            "KAITO and DEGEN: action, confidence, price_usd and the model's "
            "reasoning. Its own measured record is public and losing: "
            "/public/signals/history — read it before acting on a signal. "
            "Use it when you need a directional call rather than raw market "
            "data. ",
        ),
        _tool(
            "get_whale_flow", "/api/v1/whaleflow",
            "Read-only; no parameters. Returns "
            "network-wide USDC whale flow on Base: transfers of $5M or more, "
            "refreshed every 60 seconds, with labelled counterparties. Use it "
            "to see where size is moving; use get_trading_signal for "
            "directional calls or get_market_stats for broad context. ",
        ),
        _tool(
            "get_arbitrage_opportunities", "/api/arb/opportunities",
            # THE ONE TOOL DESCRIPTION THAT HAD TO SAY SOMETHING NEW, and it is short on purpose: this
            # block has a hard 4096-byte limit and only ~250 bytes of headroom, so the bound is stated
            # in its smallest complete form here and stated in full in the payload (`estimate_basis`),
            # in the manifest and in the 402 challenge description.
            "Read-only; no parameters. Returns "
            "live cross-DEX arbitrage spreads on Base, refreshed every 60 "
            "seconds; profit is an upper bound (gas deducted; fees and impact are "
            "not). Use it "
            "for executable price gaps between venues; use "
            "get_market_stats for aggregate prices or get_trading_signal for "
            "directional calls. ",
        ),
        # The only tool that requires input. It is also the only one that
        # answers a question ABOUT another seller rather than about this
        # service, which is why it is the one agents ask for by name when they
        # are deciding whether to pay somebody else.
        _tool(
            "verify_seller_receiver", "/api/v1/verify-seller",
            # Kept short on purpose: `tools` is the bulk of the publisher
            # extension, and the registry rejects anything over 4096 bytes
            # measured as compact JSON. The long form of this sentence lives in
            # the OpenAPI description and llms.txt, where nothing is billed by
            # the byte.
            "Read-only; REQUIRES `receiver`. Audits ANY receiver's incoming "
            "USDC on Base: distinct payers, repeat payers, concentration, "
            "probes vs customers. Decides whether a seller is safe to pay. "
            "Reports partial/failed, never a zero it did not measure.",
            input_schema={
                "type": "object",
                "properties": {
                    "receiver": {
                        "type": "string",
                        "description": "USDC receiver address to audit. A "
                                       "bare 40-hex address is accepted and "
                                       "checksummed.",
                    },
                    "days": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 30,
                        "default": 7,
                        "description": "Lookback window in days.",
                    },
                },
                "required": ["receiver"],
                "additionalProperties": False,
            },
        ),
        # Added 26.11.2026, when the census was promoted into the vitrine. The
        # description is DELIBERATELY the shortest here: `tools` is the bulk of
        # the MCP Registry's publisher extension, that block has a hard
        # 4096-byte limit the registry enforces and our own validator does not,
        # and this row only fits because redundant entries were trimmed from the
        # extension in the same change. The long form of the same facts lives in
        # llms.txt, the OpenAPI description and the route's own 402, where
        # nothing is billed by the byte. tests/test_server_json_registry_limits.py
        # measures the block, so this cannot quietly become the row that broke
        # publishing.
        _tool(
            "get_demand_census", "/api/v1/demand-census",
            "Read-only; no parameters. The demand side of a live x402 service "
            "from its own ledger: every agent that reached a 402, arrival and "
            "return counts, every payment attempt by outcome, and payers by "
            "class. The dearest read here; the aggregate is public.",
        ),
        # `/api/v1/endpoint-demand` (07.12.2026) IS DELIBERATELY NOT A TOOL HERE, and the reason
        # is a hard external limit rather than a judgement about the product.
        #
        # Measured the same day: adding it made the publisher-provided extension **4,387 bytes
        # against the registry's 4,096-byte cap — 291 bytes OVER** — and `server.json` then fails
        # to publish with a 400 that no linter reports. The census's own promotion note records
        # that the EIGHTH tool already fits only because redundant entries were trimmed; there is
        # no ninth row's worth of slack left.
        #
        # **So this surface is FULL.** A paid route can be real, priced, and discoverable in the
        # vitrine, the OpenAPI document, llms.txt and its own free sample without being an MCP
        # tool, and `tests/test_visibility_seo.py` carries the same exclusion by name.
    ]


_MCP_FALLBACK_PROTOCOL = "2025-11-25"


def _example_arguments(input_schema: dict) -> dict:
    """The smallest argument object an agent could plausibly send.

    Used as the Bazaar `example`. For a PAID tool it does not need to succeed —
    it needs to reach the payment check and provoke a 402, which any call to a
    priced tool does. It still has to be VALID against the schema, because the
    catalog validates `info.input` against `schema.properties.input` and a
    rejected declaration is a missing listing.

    Required properties get a typed placeholder — an EVM address, a small
    integer, a short string — so a tool that takes a `receiver` is described by
    something an agent could actually copy.
    """
    if not isinstance(input_schema, dict):
        return {}
    required = input_schema.get("required") or []
    props = input_schema.get("properties") or {}
    if not required:
        return {}
    out: dict = {}
    for key in required:
        spec = props.get(key) or {}
        kind = spec.get("type")
        lowered = key.lower()
        if any(word in lowered for word in ("receiver", "address", "wallet",
                                            "payer", "account")):
            # Named like an address, so describe it with one. USDC's own
            # contract is public, belongs to nobody, and satisfies any 0x
            # pattern — an agent copying the example gets something usable
            # rather than the literal string "example".
            out[key] = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
        elif kind == "integer" or kind == "number":
            out[key] = spec.get("default", 7)
        elif kind == "boolean":
            out[key] = False
        elif kind == "array":
            out[key] = []
        elif kind == "object":
            out[key] = {}
        elif isinstance(spec.get("pattern"), str) and "0x" in spec["pattern"]:
            out[key] = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
        else:
            out[key] = "example"
    return out


def _retype_bazaar_for_mcp(extensions, tool, name: str,
                           transport: str = "streamable-http") -> None:
    """Rewrite `extensions.bazaar` from the HTTP shape into the MCP shape.

    IN PLACE AND BEST-EFFORT. The caller has already built a valid challenge, and
    a discovery nicety must never be able to break the paid call it describes —
    so an unexpected shape leaves the extension exactly as it was.

    WHY IT IS NEEDED AT ALL. `_x402_challenge_core` is shared with the HTTP path
    deliberately, so it emits `info.input = {type: "http", method: "GET",
    queryParams: {}}`. Measured live: the CDP catalog carries 515 resources with
    `type: "mcp"`, and our eight MCP tools were none of them — an MCP tool that
    advertises `type: "http"` is not an MCP resource, so it cannot be found by an
    agent searching the MCP half of the catalog. (It said "seven" until 29.12.2026,
    when the number was derived rather than remembered: `_mcp_tools` has served
    eight since the census was promoted, and README.md said seven for as long.)

    The `example` is the part Coinbase singles out: it is passed as the tool's
    `arguments`, and "if the example is missing or the tool returns success
    instead of a payment challenge, Bazaar cannot index the tool".
    """
    if not isinstance(extensions, dict):
        return
    bazaar = extensions.get("bazaar")
    if not isinstance(bazaar, dict):
        return
    info = bazaar.get("info")
    if not isinstance(info, dict):
        return
    if not isinstance(tool, dict):
        return

    schema = tool.get("inputSchema") or {"type": "object", "properties": {}}
    example = _example_arguments(schema)

    info["input"] = {
        "type": "mcp",
        "toolName": tool.get("name") or name,
        "transport": transport,
        "description": tool.get("description") or "",
        "example": example,
        "inputSchema": schema,
    }
    # The declaration is validated against `schema.properties.input`, so the
    # schema has to describe what was just declared — a mismatch is a rejection,
    # which is a missing listing rather than a visible error.
    bazaar["schema"] = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "type": "object",
        "properties": {
            "input": {
                "type": "object",
                "properties": {
                    "type": {"type": "string", "const": "mcp"},
                    "toolName": {"type": "string"},
                    "transport": {"type": "string"},
                    "description": {"type": "string"},
                    "example": {"type": "object"},
                    "inputSchema": {"type": "object"},
                },
                "required": ["type", "toolName"],
            },
            "output": {
                "type": "object",
                "properties": {"type": {"type": "string"}},
                "required": ["type"],
            },
        },
    }


def _mcp_forward_arguments(tool, arguments):
    """A tool's arguments as the route's query string. Returns (query, problem).

    WHY THIS EXISTS AT ALL, and it is not a nicety: the forward below used to call
    the route with NO query string, so a tool that takes input lost it. Measured
    on the live service, 09.11 19:26:49 — `verify_seller_receiver` was called with
    a valid `receiver`, the rail settled $0.10 (tx
    0x697923104b312862fc333fd6464e542a77a7253a635a2070125ccbff9d7413f0, status
    0x1), the forwarded GET arrived with no `receiver`, the route answered the
    honest 400 `receiver_required` — and the buyer was handed the challenge back
    with the money gone and the nonce already spent. Every tool without input
    worked, which is why six payments in a row hid it.

    The rules are the tool's OWN `inputSchema`, so the declaration, the challenge
    and the call cannot drift: required keys must be present, types must match,
    and unknown keys are refused because every schema here declares
    `additionalProperties: false`. A `receiver` is normalized to lowercase hex —
    the route checksums it, and a mixed-case typo would otherwise fail there
    instead of here, after the money had moved.
    """
    schema = tool.get("inputSchema") or {}
    props = schema.get("properties") or {}
    args = arguments if isinstance(arguments, dict) else {}
    name = tool.get("name") or "?"

    unknown = sorted(set(args) - set(props))
    if unknown:
        return {}, ("Unknown argument(s) for tool '%s': %s. This tool accepts "
                    "%s." % (name, ", ".join(unknown),
                             ", ".join(sorted(props)) or "no arguments"))

    query = {}
    for key in schema.get("required") or []:
        if key not in args or args[key] in ("", None):
            return {}, ("Missing required argument '%s' for tool '%s'. It is "
                        "required by the tool's own inputSchema; nothing was "
                        "charged." % (key, name))
    for key, value in args.items():
        spec = props.get(key) or {}
        kind = spec.get("type")
        if kind == "string":
            if not isinstance(value, str) or not value.strip():
                return {}, ("Argument '%s' for tool '%s' must be a non-empty "
                            "string." % (key, name))
            query[key] = value.strip()
        elif kind == "integer":
            try:
                query[key] = int(value)
            except (TypeError, ValueError):
                return {}, ("Argument '%s' for tool '%s' must be an integer."
                            % (key, name))
        elif kind == "boolean":
            if not isinstance(value, bool):
                return {}, ("Argument '%s' for tool '%s' must be a boolean."
                            % (key, name))
            query[key] = value
        else:
            query[key] = value

    receiver = query.get("receiver")
    if receiver is not None:
        body = receiver[2:] if receiver.lower().startswith("0x") else receiver
        if len(body) != 40 or any(c not in "0123456789abcdefABCDEF" for c in body):
            return {}, ("Argument 'receiver' for tool '%s' must be a "
                        "40-hex-character EVM address, with or without the 0x "
                        "prefix; got %r. Nothing was charged." % (name, receiver))
        query["receiver"] = "0x" + body.lower()
    return query, None


def _serve_paid_mcp_tool(path: str, price: float, payment_header: str,
                         arguments: dict | None = None):
    """Settle through the HTTP rail, then return the route's own answer.

    WHY A FORWARD RATHER THAN A SECOND IMPLEMENTATION. The rail already verifies,
    settles through the CDP-first facilitator chain, records the sale and enforces
    the replay lock — and it does all of that on the HTTP route. Re-deriving any
    of it here would create a second payment path that can disagree with the first,
    which is the defect this file spends most of its comments preventing.

    So the caller's own payment header is handed to the route it paid for, and the
    route's response is what the tool returns. One price, one receiver, one
    settlement, one sale.

    Returns the parsed body on success, or None — and None means "still not
    paid", so the caller falls back to returning the challenge. A forward that
    fails must never look like a purchase that succeeded.
    """
    if not path:
        return None
    try:
        from main import app as _app

        with _app.test_client() as client:
            # The tool's arguments ARE the route's query string. Dropping them
            # (which this did until 09.11 19:26, at a cost of $0.10 and a spent
            # nonce) makes a paid call to an input-taking tool unservable: the
            # route answers 400 `receiver_required` and the buyer gets nothing.
            resp = client.get(path, query_string=arguments or {},
                              headers={"PAYMENT-SIGNATURE": payment_header})

        # A 200 IS NOT PROOF OF PAYMENT, and the first version of this shipped
        # that defect. The forward arrives from 127.0.0.1 — loopback — and the
        # free tier grants on IP, so `PAYMENT-SIGNATURE: FAKE` returned the data
        # for nothing. Measured: "Free tier access: ip=127.0.0.1, used=1/1".
        #
        # So the test is not "did it answer" but "DID A SETTLEMENT HAPPEN". The
        # HTTP rail emits a PAYMENT-RESPONSE header only when a real tx settled
        # and `g.x402_delivered_tx` was stamped, which is the same evidence the
        # paying caller gets. No settlement, no sale, no data — and the caller
        # receives the challenge, which is the honest answer.
        if resp.status_code != 200:
            return None
        settled = any(k.lower() == "payment-response" and (v or "").strip()
                      for k, v in resp.headers.items())
        if not settled:
            logging.getLogger(__name__).warning(
                "MCP paid forward to %s answered %s WITHOUT a settlement — "
                "refusing to serve it as a purchase",
                path, resp.status_code)
            return None
        body = resp.get_json(silent=True)
        return body if isinstance(body, dict) else None
    except Exception as exc:  # noqa: BLE001 - a discovery nicety, never fatal
        logging.getLogger(__name__).debug(
            "MCP paid forward to %s failed: %s", path, exc)
        return None


def _mcp_dispatch(body):
    """Shared JSON-RPC dispatcher for BOTH transports (POST /mcp and the SSE
    message POST). Returns (kind, payload):

        "invalid"      -> payload is the JSON-RPC -32600 error object
        "notification" -> payload is None (there is nothing to answer)
        "response"     -> payload is the result OR a JSON-RPC error envelope

    Audit #6 BREAK 1: the two transports used to drift — SSE pushed canned
    initialize/tools answers with protocolVersion 2024-11-05 while streamable
    echoed the client. ONE dispatcher guarantees protocolVersion, tools and
    the x402 payload stay identical.
    """
    if not isinstance(body, dict) or "method" not in body:
        return "invalid", {"jsonrpc": "2.0", "id": None,
                           "error": {"code": -32600,
                                     "message": "Invalid Request"}}
    method = body.get("method", "")
    msg_id = body.get("id")
    # Notifications carry no id and expect no response body.
    if method.startswith("notifications/"):
        return "notification", None

    base_url = request.host_url.rstrip("/")
    tools = _mcp_tools(base_url)

    if method == "initialize":
        params = body.get("params") or {}
        result = {
            "protocolVersion": (params.get("protocolVersion")
                                or _MCP_FALLBACK_PROTOCOL),
            "capabilities": {"tools": {}},
            "serverInfo": {
                "name": "kristo-intelligence",
                # Was hardcoded "1.0.0" while server.json published 6.2.0 — an
                # MCP client comparing the two concluded we were ancient.
                "version": SERVICE_VERSION,
                "title": "Kristo Intelligence — DeFi signals (x402/USDC on Base)",
            },
            # SAME REASON AS THE TOOL TEXT BELOW: this string is discovery
            # metadata the Bazaar screens, and the previous wording was an
            # instruction ("pay the exact USDC amount to the listed receiver and
            # retry the target endpoint with the payment header"). It now states
            # the same facts as a description of the service.
            "instructions": (
                "Kristo Intelligence — paid DeFi signals on Base, billed per "
                "call in USDC via x402. Each tool's x402 metadata states its "
                "price, network, receiver and asset; an unpaid call returns the "
                "payment requirements this server accepts."
            ),
        }
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": tools}
    elif method == "tools/call":
        params = body.get("params") or {}
        name = params.get("name", "")
        tool = next((t for t in tools if t.get("name") == name), None)
        if tool is None:
            # tool errors stay inside a JSON-RPC error envelope
            return "response", {"jsonrpc": "2.0", "id": msg_id,
                                "error": {"code": -32602,
                                          "message": f"Unknown tool: {name}"}}
        x = tool.get("x402", {})
        # ── A TOOL WE SELL THROUGH GLAMA ROUTER REFUSES EVERY CALL THAT IS NOT ONE OF ITS (01.01.2027) ──
        #
        # *Glama Router charges its own buyers out of their Glama balance, pays us 80% monthly, and sends
        # `X-Glama-Key` with every call a buyer pays for.* Its requirement, verbatim: **"Have the tools you
        # sell check for it … Refuse the call if they differ, if the header is missing, or if `GLAMA_KEY` is
        # not set. Refuse with a tool error (`isError: true`), never with an ordinary result."**
        #
        # **WHY IT IS OPT-IN BY ENVIRONMENT.** `GLAMA_SOLD_TOOLS` is empty unless we put a tool up for sale
        # there, so a missing key can never turn a working tool into a refused one by accident — *the day we
        # list a tool is the day it starts asking for the Router's key, and not before.*
        #
        # **AND WHY THE REFUSAL IS A TOOL ERROR AND NOT A 402.** A 402 invites the caller to pay us, which
        # is exactly what must NOT happen here: the Router has already charged the buyer, and a settlement
        # on our chain would bill one call twice.
        glama_ok = False
        try:
            from main import _is_glama_request
            glama_ok = _is_glama_request()
        except Exception:                                        # noqa: BLE001 — never break the tool
            glama_ok = False
        if name in GLAMA_SOLD_TOOLS and not glama_ok:
            return "response", {
                "jsonrpc": "2.0", "id": msg_id,
                "result": {
                    "content": [{"type": "text",
                                 "text": GLAMA_REFUSAL % (GLAMA_SELLER_TOOL_URL, name)}],
                    "isError": True,
                },
            }
        # A priced tool result is where an MCP agent decides whether it CAN pay,
        # and this one answered in prose plus a private `{"x402": ...}` shape. An
        # independent prober read that as `payment_terms_unreadable` (checked
        # 07.11): "says payment is required, but without x402 terms we can read: a
        # listing cannot verify yet" — and its own note is blunter: an agent
        # "cannot pay it in-session". The tool named a URL to go and pay somewhere
        # else, which an agent inside an MCP session will not do.
        #
        # The fix is NOT to invent terms here. It is to publish the SAME canonical
        # challenge the HTTP 402 already carries, built by the same
        # `_x402_challenge_core` call the HTTP path uses, so the two cannot drift:
        # one price, one receiver, one CAIP-2 network, one atomic amount.
        #
        # Best-effort on purpose. If anything here fails, the previous shape stands
        # and the tool still answers — a discovery nicety must never take the
        # endpoint down.
        payment_required = None
        paid_response = None
        try:
            from urllib.parse import urlsplit

            from main import _x402_challenge_core, CHALLENGE_DESCRIPTIONS

            # `x["endpoint"]` is absolute (base_url + route) because that is what
            # an agent must call; the canonical builder joins it to the request
            # host and CHALLENGE_DESCRIPTIONS keys on the path, so both need the
            # PATH. Passing the absolute URL through would have produced
            # "http://host/https://host/api/..." as the resource url and an empty
            # description — a worse lie than the prose it replaced.
            raw_endpoint = x.get("endpoint") or ""
            path = urlsplit(raw_endpoint).path if "//" in raw_endpoint else raw_endpoint

            # Owner key (22.12.2026): forward to the HTTP route with the same
            # Authorization header; the paywall lets it through without settling.
            #
            # AND THE ROUTER'S KEY TAKES THE SAME ROAD (01.01.2027), with its own header rather than ours:
            # *the paywall recognises `X-Glama-Key` and serves the route without settling, so the answer a
            # buyer gets through Glama is byte for byte the answer the route would have given a payer.*
            from main import _is_owner_request
            if _is_owner_request() or glama_ok:
                query, problem = _mcp_forward_arguments(tool, params.get("arguments"))
                if problem:
                    return "response", {"jsonrpc": "2.0", "id": msg_id,
                                        "error": {"code": -32602, "message": problem}}
                from main import app as _app
                forwarded = {"Authorization": request.headers.get("Authorization", "")}
                if glama_ok:
                    forwarded["X-Glama-Key"] = request.headers.get("X-Glama-Key", "")
                with _app.test_client() as client:
                    resp = client.get(path, query_string=query, headers=forwarded)
                # THE BODY IS READ WHATEVER THE STATUS, because the answer to show the owner is the
                # one the route wrote -- and on the live service that answer arrives with a 503.
                # *Reading it only on 200 was the first version of this fix, and it threw away the
                # very cause it was written to report.*
                owner_body = resp.get_json(silent=True)
                if resp.status_code == 200 and isinstance(owner_body, dict):
                    return "response", {
                        "jsonrpc": "2.0", "id": msg_id,
                        "result": {
                            "content": [{"type": "text",
                                         "text": json.dumps(owner_body)}],
                            "structuredContent": owner_body,
                        },
                    }

                # ── AND WHEN THE ROUTE DOES NOT ANSWER 200, THE OWNER STILL GETS ITS ANSWER ──
                #
                # MEASURED ON THE LIVE SERVICE, 22.12.2026, after `a86e5dc` was deployed:
                #
                #     GET /api/v1/whaleflow  with the owner key  ->  HTTP 503 whaleflow_store_unavailable
                #     MCP get_bot_status     with the owner key  ->  200, data
                #     MCP get_whale_flow     with the owner key  ->  payment_required   <-- the defect
                #
                # **The bypass was reached and DID forward the call.** It then fell through to the
                # challenge builder because the route had not answered 200 -- so ONE tool out of
                # seven still told the owner to pay, and the reason was a data problem rather than a
                # price. *The other six tools worked only because their routes happened to answer
                # 200 on the day.*
                #
                # **A 402 means "pay me and you will get it".** Answering it to the one caller who
                # is never charged turns an unavailable store into a fictional bill, and it is the
                # exact failure this bypass was written to remove.
                detail = dict(owner_body) if isinstance(owner_body, dict) else {
                    "ok": False, "status": resp.status_code}
                # THE ROUTE DOES NOT KNOW WHO IS ASKING, SO IT ANSWERS A BUYER. *The 503 above says
                # "Your payment is recorded and NOT lost" -- to a caller who has not paid and will
                # not.* Its machine-readable cause is kept; the sentence that assumes a payment is
                # replaced with the truth rather than left to contradict the note beside it.
                if "message" in detail:
                    detail["route_message"] = detail.pop("message")
                detail["charged"] = False
                detail["owner_call"] = bool(_is_owner_request())
                # *Which credential opened the door decides which sentence is true.* A Router call is not
                # the owner's: **it settles nothing on OUR chain because the Router already charged its
                # buyer**, and telling it that "the owner key was accepted" would name a key it never sent.
                if glama_ok and not detail["owner_call"]:
                    detail["routed_by"] = "glama"
                    detail["message"] = (
                        "This call came through Glama Router with its key, so nothing is charged here and "
                        "no payment is expected on our chain. The route answered HTTP %s and this is its "
                        "answer rather than a price." % resp.status_code)
                else:
                    detail["message"] = (
                        "The owner key was accepted, so nothing is charged and no payment is expected. "
                        "The route answered HTTP %s and this is its answer rather than a price."
                        % resp.status_code)
                return "response", {
                    "jsonrpc": "2.0", "id": msg_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps(detail)}],
                        "structuredContent": detail,
                        "isError": True,
                    },
                }

            # ── CAN THEY ACTUALLY BUY? ────────────────────────────────────────
            #
            # Until now: NO. This handler built the challenge and returned it,
            # every time, with no code that could accept a payment — so an agent
            # inside an MCP session could read our terms and never complete a
            # purchase. The tool text even said "then call <endpoint> with the
            # payment header", i.e. go and pay somewhere else, which is exactly
            # the behaviour an MCP client will not perform.
            #
            # That is the shape of `api.aiskills402.com`, measured in the same
            # session: 175 listings, discovery-only MCP ("Buying is over HTTP in
            # this release"), and the FEWEST payers in the market census — 7,
            # against 13 and 12 for the two hosts whose MCP can pay.
            #
            # The remedy is not a second payment implementation. It is to hand
            # the caller's own payment header to the HTTP rail we already trust,
            # let it settle, and then serve the route it protects. One price, one
            # receiver, one settlement path — the same reason the challenge is
            # built by `_x402_challenge_core` in the first place.
            payment_header = (
                (request.headers.get("PAYMENT-SIGNATURE") or "").strip()
                or (request.headers.get("X-PAYMENT") or "").strip()
            )
            if payment_header:
                # VALIDATE BEFORE THE RAIL IS TOUCHED. Settling is what spends
                # the buyer's money, and the rail settles before the route
                # handler runs — so an argument the route will refuse has to be
                # refused HERE, where no nonce is spent and the caller can fix
                # the call and reuse the same signature. An unpaid call is left
                # exactly as it was: it still gets the challenge, because an
                # agent reading the terms has not been charged and must be able
                # to see them.
                query, problem = _mcp_forward_arguments(tool, params.get("arguments"))
                if problem:
                    return "response", {"jsonrpc": "2.0", "id": msg_id,
                                        "error": {"code": -32602,
                                                  "message": problem}}
                paid_response = _serve_paid_mcp_tool(
                    path, float(x.get("price_usdc") or 0), payment_header, query)

            accepts, resource, extensions = _x402_challenge_core(
                path, float(x.get("price_usdc") or 0),
                description=CHALLENGE_DESCRIPTIONS.get(path, ""))

            # ── THE RESOURCE MUST NAME THE TOOL, NOT THE ROUTE ───────────────
            #
            # Measured, AFTER a real MCP payment settled through CDP: the catalog
            # still showed zero MCP entries for us. The payment payload carried
            # `resource.url = .../api/v1/whaleflow`, because
            # `_x402_challenge_core` builds it from the HTTP path — and CDP
            # indexes a resource by that url, so it filed the settlement under the
            # HTTP route we already had and never under the tool.
            #
            # The catalog's own MCP entries say what the identity must be:
            #
            #     https://mcp.xrpl-utilities.io/mcp#xrpl_pulse_recent_events
            #
            # `<mcp endpoint>#<toolName>`. That is what makes 515 MCP resources
            # addressable as TOOLS rather than as endpoints, and it is the piece
            # our declaration was missing.
            #
            # DO NOT BUILD THAT FRAGMENT OURSELVES — corrected 17.11.2026, and
            # the correction is measured. We used to emit
            # `.../mcp#<toolName>`, which is the form the catalog STORES, and CDP
            # then appended the tool name a second time:
            #
            #     our declaration   .../mcp#get_whale_flow
            #     CDP stored        .../mcp#get_whale_flow#get_whale_flow
            #
            # Re-counted 20.11.2026, after Abdellah (github.com/holistis) checked
            # our published figure and found it no longer held: of CDP's 542 MCP
            # rows, 190 carry ONE fragment and 352 carry two — and 279 of the
            # doubled ones belong to a single host (tanod.dev). So the shape is a
            # function of what the seller declared, not a majority convention.
            # Our own host now carries BOTH: seven doubled rows (declared the
            # fragment) and seven single rows (declared the bare URL) — the same
            # seven tools catalogued twice.
            #
            # The peer that settled the mechanism is listed right next to ours:
            #
            #     mcp.xrpl-utilities.io declares  "url": ".../mcp"      (bare)
            #     CDP stores for it               ".../mcp#xrpl_pulse_recent_events"
            #
            # So CDP builds the fragment from the tool name, and a seller that
            # pre-builds it gets it twice. The tool identity still travels — in
            # `extensions.bazaar.info.input.toolName` below, which is where both
            # catalogs read it from. PayAI stores `resource=/mcp` plus a separate
            # `toolName`, so the bare form is right for it too.
            tool_name = tool.get("name") or name
            if isinstance(resource, dict) and tool_name:
                parsed = urlsplit(resource.get("url") or "")
                if parsed.scheme and parsed.netloc:
                    resource = dict(resource)
                    # The HOST, never the route. An earlier version split on
                    # "/mcp" and appended, which produced
                    # "http://localhost/api/v1/whaleflow/mcp#get_whale_flow" —
                    # a url with a url glued into it. The existing test
                    # `test_the_resource_url_is_the_route_not_a_url_glued_to_a_url`
                    # caught it, which is what that test is for.
                    #
                    # And NO fragment: see above. The catalog adds it.
                    resource["url"] = "%s://%s/mcp" % (
                        parsed.scheme, parsed.netloc)
            # RETYPE THE BAZAAR EXTENSION FOR MCP, and this is the whole reason
            # our seven tools were invisible to half the catalog.
            #
            # `_x402_challenge_core` is shared with the HTTP path on purpose — one
            # price, one receiver, one network — but it therefore emits the HTTP
            # shape:
            #
            #     "input": {"type": "http", "method": "GET", "queryParams": {}}
            #
            # Measured against the live catalog: 515 resources carry `type: "mcp"`
            # and ours were none of them, because an MCP tool advertising itself
            # as `type: "http"` is not an MCP resource. The shape the catalog
            # actually stores is:
            #
            #     "input": {"type": "mcp", "toolName": ..., "transport": ...,
            #               "description": ..., "example": {...},
            #               "inputSchema": {...}}
            #
            # and Coinbase's own guidance names the `example` as the thing that
            # decides it: "Provide an example that causes the tool to return an
            # x402 payment-required response. If the example is missing or the
            # tool returns success instead of a payment challenge, Bazaar cannot
            # index the tool."
            _retype_bazaar_for_mcp(extensions, tool, name, transport="streamable-http")
            payment_required = {
                "x402Version": 2,
                "error": "payment_required",
                "accepts": accepts,
                "resource": resource,
                "extensions": extensions,
            }
        except Exception as exc:      # pragma: no cover - defensive
            # Match this module's style: it has no module-level `log`, and a
            # bare `log.debug` here would raise NameError INSIDE the handler and
            # take down the very call it was meant to protect.
            logging.getLogger(__name__).debug(
                "MCP %s: could not build x402 terms: %s", name, exc)

        # DESCRIBES, DOES NOT INSTRUCT — load-bearing, not politeness.
        #
        # This is the text the Bazaar's crawler reads when it calls the tool with
        # the declared `example`, and the metadata content policy refuses text
        # that "could instruct an agent instead of describing the endpoint" — with
        # no error anywhere, just a resource that never appears. Measured 10.11:
        # CDP ACCEPTED our declaration (`bazaar: processing`), their crawler hit
        # this endpoint six times, and 24 minutes later the catalog still held 0
        # of our rows. The old wording was the shape that policy screens for:
        #
        #     "is pay-per-call via x402: send 0.005 USDC on 8453 to 0xd4cd…, then
        #      call https://…/api/stats with the payment header."
        #
        # an amount, a receiver and a URL delivered as orders to the reader.
        # Nothing is LOST by rewording: the price, receiver, chain, asset and
        # endpoint stay machine-readable in `x402` and in the `accepts` block
        # below, and the full challenge is still repeated as text for clients that
        # read only content[].
        # THE SPEC SHAPE, and this is the fix for the missing listing.
        #
        # specs/transports-v2/mcp.md, "Payment Required Signaling", is a MUST:
        #
        #   "When a tool requires payment, servers MUST return a tool result with
        #    `isError: true` containing the PaymentRequired data."
        #   "Servers MUST provide the PaymentRequired in both formats:
        #     1. structuredContent (REQUIRED): Direct PaymentRequired object
        #     2. content[0].text (REQUIRED): JSON-encoded string of the same
        #        PaymentRequired object"
        #
        # We satisfied neither. Measured live before this change: the result had
        # only ['content', 'structuredContent'] — NO isError — and content[0].text
        # was a human sentence with the challenge relegated to content[1]. To
        # anything checking the documented signal, an unpaid call looked like a
        # SUCCESSFUL tool call, and Coinbase says plainly what that costs: "if the
        # tool returns success instead of a payment challenge, Bazaar cannot index
        # the tool". That matches every measurement we have — CDP accepted the
        # declaration (`bazaar: processing`), its crawler hit /mcp six times, and
        # the catalog still gained nothing.
        tool_text = (
            f"Payment required. Tool '{name}' is billed per call in USDC on "
            f"chain {x.get('chain_id')} via x402, at the price stated in this "
            "response's payment requirements. The accepted payment terms are "
            "carried in the structured content below."
        )
        content = [{"type": "text", "text": tool_text}]
        structured = {"x402": x}
        if paid_response is not None:
            # PAID AND SERVED. The tool answers with the route's own payload —
            # the same bytes a paying HTTP caller receives, because it IS that
            # caller, forwarded. Nothing is re-derived and nothing can drift.
            return "response", {
                "jsonrpc": "2.0", "id": msg_id,
                "result": {
                    "content": [{"type": "text",
                                 "text": json.dumps(paid_response)}],
                    "structuredContent": paid_response,
                },
            }
        if payment_required is not None:
            # `x402` above is kept for clients already reading it; the canonical
            # object is added alongside. content[0] is the JSON, as the spec
            # requires, and the sentence moves to second place — a client that
            # reads only content[] still finds the challenge, and now at the index
            # it is specified to look at.
            structured.update(payment_required)
            content = [{"type": "text", "text": json.dumps(payment_required)},
                       {"type": "text", "text": tool_text}]
            result = {"content": content, "structuredContent": structured,
                      "isError": True}
        else:
            result = {"content": content, "structuredContent": structured}
    else:
        return "response", {"jsonrpc": "2.0", "id": msg_id,
                            "error": {"code": -32601,
                                      "message": f"Method not found: {method}"}}
    return "response", {"jsonrpc": "2.0", "id": msg_id, "result": result}


_SSE_SESSIONS: "dict[str, queue.Queue]" = {}
_SSE_SESSIONS_LOCK = threading.Lock()
_SSE_IDLE_CLOSE_SECONDS = 15   # stray/probe GETs never pin a worker thread

#: How many SSE sessions may be open at once.
#:
#: The comment above was wrong, and this is the fix. A stray or probe GET does pin
#: a worker thread — for the whole idle window — and this is the OLD HTTP+SSE
#: transport, open to anyone, unauthenticated and unclassified: it was in neither
#: X402_FREE_ENDPOINTS nor X402_PAID_ENDPOINTS, so nothing rate-limited it either.
#: Procfile runs one worker with eight threads, so eight concurrent SSE clients left
#: none for anything else, /health included, for fifteen seconds at a time — and a
#: repeated curl loop is a total outage. Eight requests. F-21 in
#: docs/PERFORMANCE_AND_ARCHITECTURE_AUDIT.md describes exactly this and was never
#: fixed; it also compounds F-10, because a service that stops answering /health
#: gets restarted into a cold start and cannot serve the health check either.
#:
#: Capping concurrency is the right lever rather than a rate limit: the resource
#: being exhausted is threads, not request rate, and a rate limit would still let
#: eight connections through if they arrived spaced apart. Four leaves half the
#: pool for everything else. Over the cap the answer is 503 with Retry-After, which
#: is honest and retryable — and, because this transport is free, no paying customer
#: can ever be refused by it. The streamable POST /mcp transport has no such limit
#: and is the one modern clients use.
_SSE_MAX_SESSIONS = 4


@discovery_bp.route("/mcp/sse")
def mcp_sse():
    """MCP HTTP+SSE transport (the legacy transport the official python
    ``sse_client`` still speaks).

    Audit #6 BREAK 1 — what was wrong and what this now does:
      * the endpoint event advertised THIS GET-only route, so the client's
        POSTs got 405 -> now it advertises ``POST /mcp/message?sessionId=..``;
      * answers were canned initialize/tools pushes that never matched a
        client request -> every client message now goes through the SAME
        ``_mcp_dispatch`` the streamable route uses and its response is
        queued back onto this stream as ``event: message``;
      * protocolVersion drifted (canned 2024-11-05 vs streamable's echo)
        -> both transports share one dispatcher: identical by construction.
    """
    session_id = secrets.token_urlsafe(18)
    inbox: queue.Queue = queue.Queue()
    with _SSE_SESSIONS_LOCK:
        # Counted and claimed under the same lock: two clients arriving together
        # must not both see room for the last slot.
        if len(_SSE_SESSIONS) >= _SSE_MAX_SESSIONS:
            resp = jsonify({
                "jsonrpc": "2.0",
                "id": None,
                "error": {
                    "code": -32000,
                    "message": (
                        "Too many concurrent SSE sessions (%d). This transport "
                        "holds one worker thread per open stream, so the number "
                        "is capped. Retry, or use POST /mcp — the streamable "
                        "transport, which has no such limit and is what modern "
                        "MCP clients speak." % _SSE_MAX_SESSIONS),
                },
            })
            resp.status_code = 503
            resp.headers["Retry-After"] = "5"
            return resp
        _SSE_SESSIONS[session_id] = inbox
    base_url = request.host_url.rstrip("/")
    post_url = f"{base_url}/mcp/message?sessionId={session_id}"

    def generate():
        last_activity = time.monotonic()
        try:
            yield "event: endpoint\n"
            yield f"data: {post_url}\n\n"
            while True:
                try:
                    payload = inbox.get(timeout=5)
                except queue.Empty:
                    # keep-alive comment; close after a full idle window so
                    # buffered/probe readers never hang a worker.
                    if time.monotonic() - last_activity >= _SSE_IDLE_CLOSE_SECONDS:
                        return
                    yield ": keepalive\n\n"
                    continue
                last_activity = time.monotonic()
                yield "event: message\n"
                yield "data: " + json.dumps(payload) + "\n\n"
        finally:
            with _SSE_SESSIONS_LOCK:
                _SSE_SESSIONS.pop(session_id, None)

    resp = Response(generate(), mimetype="text/event-stream")
    resp.headers["Cache-Control"] = "no-cache"
    resp.headers["X-Accel-Buffering"] = "no"
    return resp


@discovery_bp.route("/mcp/message", methods=["POST"])
def mcp_sse_message():
    """POST half of the HTTP+SSE transport: receives ONE JSON-RPC message
    and answers it on the session's SSE stream.

    Returns 202 for everything — the official client calls raise_for_status()
    on the POST and reads answers from the stream; a JSON-RPC error still
    reaches it as ``event: message``.
    """
    session_id = (request.args.get("sessionId") or "").strip()
    with _SSE_SESSIONS_LOCK:
        inbox = _SSE_SESSIONS.get(session_id)
    if inbox is None:
        return jsonify({"jsonrpc": "2.0", "id": None,
                        "error": {"code": -32001,
                                  "message": "unknown sessionId"}}), 404
    _kind, payload = _mcp_dispatch(request.get_json(silent=True))
    if payload is not None:
        inbox.put(payload)
    return "", 202


@discovery_bp.route("/mcp", methods=["POST", "DELETE"])
def mcp_streamable_http():
    """MCP Streamable HTTP transport (JSON-RPC over POST) — ADDITIVE.

    Catalog scanners (Smithery etc.) require POST-based Streamable HTTP.
    The SSE endpoint (/mcp/sse) remains untouched and continues to work;
    the payment layer and the payTo invariant are not affected — tools
    advertise their x402 price, and paid calls still flow through the
    regular 402 paywall. Stateless: no session id is issued.
    """
    if request.method == "DELETE":
        # Session termination; we are stateless, so nothing to clean up.
        return "", 204

    # ONE dispatcher for both transports (see _mcp_dispatch): identical
    # protocolVersion / tools / x402 answers by construction.
    kind, payload = _mcp_dispatch(request.get_json(silent=True))
    if kind == "invalid":
        return jsonify(payload), 400
    if kind == "notification":
        return "", 202
    return jsonify(payload), 200


@discovery_bp.route("/mcp")
def mcp_info():
    """Human/machine summary of the MCP endpoints we expose.

    WHY THIS ROUTE IS CHARGED AND THE POST BESIDE IT IS NOT, stated here because
    until 17.12.2026 the asymmetry was recorded in `main.py:517-522` and in no
    surface a buyer could read.

    THE REASON, and it is Coinbase's requirement rather than a pricing decision:
    Coinbase's validator requires a bare GET of an INDEXED resource to answer 402,
    and the eight `/mcp#tool#tool` Bazaar rows are indexed against exactly this URL.
    So a free GET here would break the listing that makes the tools discoverable.

    AND THE METHOD THAT MUST STAY FREE, for a protocol reason: `POST /mcp` is the
    MCP transport, and a tool call that has not paid must still receive a TOOL
    RESULT -- not a 402 -- or every MCP client fails at handshake. That is why
    `_x402_paywall` returns None for non-GET methods here, and it is not an
    oversight to be tidied away.

    WHAT WAS ACTUALLY WRONG is neither of those: a buyer could not TELL which was
    which. Measured 17.12.2026 from the buyer's position -- `GET /mcp` answers 402
    for $0.005 and `POST /mcp` answers 200, and an agent probing with GET (the
    default first move) is asked for money for a document that the POST beside it
    hands over for nothing. So the fix is not to change the charging; it is to say
    the rule in the answer, so the agent learns it from us rather than from a 402.
    """
    base_url = request.host_url.rstrip("/")
    return jsonify({
        "mcp": {
            "transport": "sse",
            "sse_endpoint": f"{base_url}/mcp/sse",
            "manifest": f"{base_url}/api/mcp/manifest",
        },
        "clients": ["Claude Desktop", "Cursor", "Continue", "LangChain",
                    "any MCP-compatible agent"],
        "payment": "x402 (USDC on Base) — tools are paid endpoints",
        # The rule, in the answer, for the agent that got here with a GET.
        "charging": {
            "GET /mcp": ("charged — Coinbase's validator requires an indexed "
                         "resource to answer 402 to a bare GET, and our Bazaar "
                         "rows are indexed against this URL"),
            "POST /mcp": ("free — this is the MCP transport itself, and an unpaid "
                          "tool call must receive a tool result rather than a "
                          "challenge, or no MCP client can complete a handshake"),
            "how_to_use_both": ("Read this document with POST /mcp (free) if you "
                                "only want the endpoint list; pay a GET only if "
                                "you are validating our 402."),
            "tools": ("Each tool advertises its own x402 price, and a paid tool "
                      "call settles through the normal paywall — the transport "
                      "being free is not the tools being free."),
        },
    })


def _repo_json_file(filename: str):
    """Serve a JSON file from the repo root VERBATIM (no re-serialisation).

    Verbatim on purpose: a claim file is compared as-is by third-party probes,
    and jsonify() would re-order keys and re-escape the document.
    """
    import logging
    import os as _os

    repo_root = _os.path.dirname(_os.path.dirname(_os.path.dirname(
        _os.path.abspath(__file__))))
    path = _os.path.join(repo_root, filename)
    try:
        with open(path, "rb") as handle:
            return Response(handle.read(), mimetype="application/json")
    except Exception as exc:                      # missing or unreadable
        logging.getLogger(__name__).warning(
            "%s could not be served from %s: %s", filename, path, exc)
        return jsonify({"ok": False, "error": "claim_file_unavailable",
                        "file": filename}), 503


@discovery_bp.route("/glama.json")
def glama_json():
    """Glama's SERVER ownership file (their listing probe looks here too).

    Glama's OWN schema (`https://glama.ai/mcp/schemas/server.json`) defines exactly
    one required key — `maintainers`, "GitHub usernames that have permission to
    maintain the server". That is ownership, not product metadata, so this route
    serves that file VERBATIM from the repository root (one source of truth: the
    same file GitHub and their repo probe read) instead of restating it here.

    The tools, prices and endpoint URL are deliberately NOT invented into this
    file: the schema does not define them, and Glama reads them from the live MCP
    endpoint it health-checks (`{base}/mcp`), which is generated from our single
    price source.
    """
    return _repo_json_file("glama.json")


@discovery_bp.route("/mcp/.well-known/glama.json")
def glama_connector_claim_under_endpoint():
    """The SAME claim file, at the path Glama actually requests for an endpoint-verified connector.

    ADDED 19.12.2026. *Glama verifies a connector either through its DOMAIN or through its ENDPOINT,
    and the two want the file in different places.* **We published the domain's copy and the listing
    stayed unclaimable** -- `/mcp/.well-known/glama.json` answered 404 while `/.well-known/glama.json`
    answered 200, and *a URL that answers 200 looks like success until you notice it is not the URL
    that was asked for.*

    Glama's own words: *"publish the JSON Glama shows BENEATH THE CONNECTOR URL -- for example,
    `/functions/v1/mcp/.well-known/glama.json`. Serve it publicly, without authentication or
    redirects."*

    IT SERVES THE SAME FILE rather than a second copy, so the claim token exists once in this
    repository and the two paths cannot drift apart.
    """
    return _repo_json_file("glama-connector-claim.json")


@discovery_bp.route("/.well-known/glama.json")
def glama_connector_claim():
    """Glama's CONNECTOR HTTP challenge (step 2 of their claim window).

    A different document from the server-ownership file above, and a different
    schema (`.../schemas/connector.json`): it is the one-time `claim` token their
    window shows, bound to the owner's Glama account, served so their
    "Check HTTP challenge" button can read it back. Static by design — no
    addresses, prices or endpoints — so it can never disturb the payment layer.
    """
    return _repo_json_file("glama-connector-claim.json")


@discovery_bp.route("/.well-known/sealkeeper-claim.txt")
def sealkeeper_claim():
    """SealKeeper's domain-control token, served BYTE FOR BYTE.

    Their SEAL specification (version 9, 1 November 2026) records a verified
    owner's proof as `{"url", "sha256"}` — *"the URL SealKeeper reads the claim's
    token at every day and the SHA-256 of that token in lowercase hex"*. So the
    body of this response must be EXACTLY the token they issued:

      * a trailing newline changes the SHA-256 and the claim silently stops
        verifying, which is why the file is streamed with no processing at all —
        not `.read().strip()`, not `jsonify()`, not a template;
      * the file is `sealkeeper-claim.txt` in the repository root, so the bytes
        that are served are the bytes that were committed and can be hashed by
        anyone with a checkout:  `sha256sum sealkeeper-claim.txt`.

    404 while the file does not exist, rather than an empty 200: a claim file
    that answers 200 with nothing is the state that makes a verifier's "not
    verified" look like our bug.

    THE PATH IS THEIRS, NOT OURS. The claim window prints the exact address it
    will read — `/.well-known/sealkeeper-claim.txt` — and the first version of
    this route used `/.well-known/sealkeeper.txt`, which is a different URL and
    would have 404ed to their checker while looking perfectly correct here. The
    path is copied from their screen, not guessed from the pattern.
    """
    import logging
    import os as _os

    repo_root = _os.path.dirname(_os.path.dirname(_os.path.dirname(
        _os.path.abspath(__file__))))
    path = _os.path.join(repo_root, "sealkeeper-claim.txt")
    try:
        with open(path, "rb") as handle:
            return Response(handle.read(), mimetype="text/plain")
    except Exception as exc:                      # missing or unreadable
        logging.getLogger(__name__).info(
            "sealkeeper-claim.txt not served yet: %s", exc)
        return Response("claim file not present\n", status=404,
                        mimetype="text/plain")


@discovery_bp.route("/.well-known/api-reviews.txt")
def api_reviews_claim():
    """402reviews' domain-control token, served BYTE FOR BYTE.

    Their provider documentation names two ways to prove ownership: a DNS TXT
    record at `_api-reviews.<domain>`, or a file at
    `https://<domain>/.well-known/api-reviews.txt`. This host is a Render
    subdomain, so the DNS zone is not ours and **the file is the only option we
    have** — the path is copied from their docs rather than guessed, for the same
    reason the SealKeeper path above is copied from their screen.

    The body is the TXT value their portal prints, with no trailing newline,
    because a DNS record has none and what a verifier does is compare bytes.
    Streamed with no processing at all, from a file in the repository root so the
    bytes served are the bytes committed and anyone with a checkout can read
    them. 404 rather than an empty 200 while the file is absent.
    """
    import logging
    import os as _os

    repo_root = _os.path.dirname(_os.path.dirname(_os.path.dirname(
        _os.path.abspath(__file__))))
    path = _os.path.join(repo_root, "api-reviews.txt")
    try:
        with open(path, "rb") as handle:
            return Response(handle.read(), mimetype="text/plain")
    except Exception as exc:                      # missing or unreadable
        logging.getLogger(__name__).info(
            "api-reviews.txt not served yet: %s", exc)
        return Response("claim file not present\n", status=404,
                        mimetype="text/plain")


@discovery_bp.route("/.well-known/anansi-haven-claim.txt")
def anansi_haven_claim():
    """Anansi Haven's domain-control token, served BYTE FOR BYTE.

    THE PATH IS THEIRS, NOT OURS. `claim_listing_start` answers with a
    `verify_url` — `https://kristo-intelligence-api.onrender.com/.well-known/
    anansi-haven-claim.txt` — and Haven fetches exactly that address. The path is
    copied from their reply rather than inferred from the pattern, because the
    SealKeeper claim below is the standing proof of what guessing the path costs:
    a claim served at the wrong URL looks perfectly correct from here and 404s to
    the verifier, and nothing in our own logs ever says so.

    WHY WE CLAIMED IT. We told Keith Burrus in writing on 02.12.2026 that if a
    claim meant *"the flag, and your own words instead of an import"* we would
    register and claim the listing. He confirmed exactly that — and that it is
    otherwise cosmetic, with nothing in the claim code making a claimed listing
    eligible for work. **A promise kept at the price of one endpoint is cheap.**

    The file may contain other lines (their instructions say so), so it is served
    unprocessed from the repository root: the bytes served are the bytes committed,
    and 404 while the file is absent rather than an empty 200.
    """
    import logging
    import os as _os

    repo_root = _os.path.dirname(_os.path.dirname(_os.path.dirname(
        _os.path.abspath(__file__))))
    path = _os.path.join(repo_root, "anansi-haven-claim.txt")
    try:
        with open(path, "rb") as handle:
            return Response(handle.read(), mimetype="text/plain")
    except Exception as exc:                      # missing or unreadable
        logging.getLogger(__name__).info(
            "anansi-haven-claim.txt not served yet: %s", exc)
        return Response("claim file not present\n", status=404,
                        mimetype="text/plain")


@discovery_bp.route("/.well-known/402index-verify.txt")
def index402_claim():
    """402 Index's domain-control token, served BYTE FOR BYTE.

    WHY WE CLAIMED THE DOMAIN. 402 Index is the largest paid-API directory there
    is — 118,332 endpoints across three rails, read from their own
    `/api/v1/health` on 29.11.2026 — and it holds **26 rows for this host**, of
    which **24 carry no uptime and no reliability score at all** while the other
    two report `uptime_30d = 1`. Their documented tiers rank `domain_verified`
    listings FIRST, and none of ours was verified, so an agent that sorts by
    reliability could see two of our routes and never learn the rest exist.

    Their documentation offers two proofs, the same two 402reviews offers: a DNS
    TXT record, or this file. This host is a Render subdomain, so the DNS zone is
    not ours and **the file is the only option** — the path is copied from their
    API docs rather than guessed, for the same reason the SealKeeper path was
    copied from their screen.

    The body is the verification hash their API returned, with no trailing
    newline, because what the verifier does is compare a SHA-256 of these bytes.
    Streamed with no processing at all, from a file in the repository root, so
    the bytes served are the bytes committed and anyone with a checkout can read
    them. 404 rather than an empty 200 while the file is absent.
    """
    import logging
    import os as _os

    repo_root = _os.path.dirname(_os.path.dirname(_os.path.dirname(
        _os.path.abspath(__file__))))
    path = _os.path.join(repo_root, "402index-verify.txt")
    try:
        with open(path, "rb") as handle:
            return Response(handle.read(), mimetype="text/plain")
    except Exception as exc:                      # missing or unreadable
        logging.getLogger(__name__).info(
            "402index-verify.txt not served yet: %s", exc)
        return Response("claim file not present\n", status=404,
                        mimetype="text/plain")


@discovery_bp.route("/.well-known/search", methods=["GET", "QUERY", "POST"])
def well_known_search():
    """The Cloudflare *Search for Agents* convention, served from our own index.

    Cloudflare's beta (25.11.2026) exposes `/.well-known/search` returning
    Markdown rather than a generated answer, and advertises it in the page
    `<head>` under `agent:endpoint`. It requires the domain to be onboarded to
    Cloudflare, and **this host is a Render subdomain, so we cannot turn it on**
    — but the convention is just an advertised URL, so we serve it ourselves and
    advertise it ourselves.

    Three request shapes, exactly the documented ones:
      * `GET /.well-known/search?q=...`
      * `QUERY` (or POST fallback) with `Content-Type: text/plain`, body = query
      * `QUERY` (or POST fallback) with `Content-Type: application/json`,
        body `{"q": "..."}`

    A missing or unreadable query answers 400 with the shapes it accepts, rather
    than an empty 200 — an agent that gets 200 with nothing learns "no results",
    which is a different and wrong fact.
    """
    from services import agent_search

    query = (request.args.get("q") or "").strip()
    if not query and request.method in ("QUERY", "POST"):
        query = agent_search.query_from_request_body(
            request.mimetype, request.get_data() or b"").strip()

    if not query:
        return Response(
            "Provide the search text as ?q=... (GET), or as a plain-text body, "
            "or as {\"q\": \"...\"} with a JSON body. Example:\n"
            "  GET /.well-known/search?q=whale%20flow\n",
            status=400, mimetype="text/plain")

    base_url = request.host_url.rstrip("/")
    corpus = agent_search.build_corpus(base_url)
    results = agent_search.search(corpus, query)
    body = agent_search.render_markdown(query, results, len(corpus), base_url)
    response = Response(body, mimetype="text/markdown")
    response.headers["X-Search-Method"] = "keyword"
    response.headers["X-Search-Corpus"] = str(len(corpus))
    response.headers["X-Search-Results"] = str(len(results))
    return response


@discovery_bp.route("/.well-known/agent-registration.json")
def agent_registration():
    """The ERC-8004 agent registration file, at the path the spec names.

    WHY THIS FILE AND NOT YET THE IDENTITY. ERC-8004 (*Trustless Agents* —
    MetaMask, the Ethereum Foundation, Google and Coinbase) is live on Base: its
    Identity, Reputation and Validation registries sit at deterministic CREATE2
    addresses, verified by a contract call on 29.11.2026 — both the reputation
    and validation registries return `getIdentityRegistry()` equal to
    `0x8004A169FB4a3325136EB29fA0ceB6D2e539a432`, which is the spec's own
    initialisation invariant.

    This file is the half that costs nothing and needs no key. The spec says an
    agent MAY prove control of an endpoint-domain by publishing
    `https://{endpoint-domain}/.well-known/agent-registration.json`, and the
    file is also what an `agentURI` points at once an identity is minted. So it
    is the prerequisite, and it is honest on its own: it carries an EMPTY
    `registrations` list.

    **The empty list is the point of the test beside this route.** We hold no
    agent identity, `balanceOf` is 0 for both of our wallets, and a registration
    file that named an `agentId` we do not own would be a claim about an on-chain
    fact that is false — the same failure this project keeps finding in other
    people's catalogs, and one that a reader could check in one call.
    """
    from main import X402_ICON_PATH

    base_url = request.host_url.rstrip("/")
    return jsonify({
        "type": "https://eips.ethereum.org/EIPS/eip-8004#registration-v1",
        "name": "Kristo Intelligence",
        "description": (
            "Pay-per-call data API for AI agents on Base. Live DeFi trading "
            "signals, whale flow, cross-DEX arbitrage, on-chain sales history "
            "and market stats, each with a free sample twin. Paid calls settle "
            "in USDC over x402 (EIP-3009) and carry a builder-code attribution "
            "suffix naming this application."
        ),
        "image": base_url + X402_ICON_PATH,
        "services": [
            {"name": "web", "endpoint": base_url + "/"},
            {"name": "A2A",
             "endpoint": base_url + "/.well-known/agent-card.json",
             "version": A2A_PROTOCOL_VERSION},
            {"name": "MCP", "endpoint": base_url + "/mcp"},
            {"name": "email", "endpoint": "hristovdimitri2@gmail.com"},
        ],
        # The spec's own field for exactly this, and it is true: every paid
        # route answers a standard x402 v2 challenge.
        "x402Support": True,
        "active": True,
        # MINTED 29.11.2026, block 63,795,967, tx 0x64ee63ca…203651. The empty
        # list this replaced was correct until then and would now be a false
        # statement of the same kind it was guarding against — an on-chain fact
        # reported wrongly, checkable in one call.
        "registrations": [{
            "agentId": ERC8004_AGENT_ID,
            "agentRegistry": ERC8004_AGENT_REGISTRY,
        }],
        # "reputation" is the model we can actually supply evidence for: the
        # seller audit measures reachability, uptime, success rate and response
        # time, which are the spec's own suggested reputation tags.
        "supportedTrust": ["reputation"],
    })


#: The feedback files we are willing to have hashed. An ALLOWLIST, not a path
#: join: the name arrives from the URL, and `os.path.join` with an unvalidated
#: segment is how a route serves ../../secrets/receiver_key.txt. There is no
#: reason for this route to be able to read anything that is not on this list.
ERC8004_FEEDBACK_FILES = (
    "reachable.json",
    "ownerVerified.json",
    "uptime.json",
    "successRate.json",
    "responseTime.json",
    "revenues.json",
)


@discovery_bp.route("/.well-known/erc8004-feedback/<name>")
def erc8004_feedback_file(name):
    """The off-chain feedback files, served BYTE FOR BYTE.

    WHY THE BYTES MATTER HERE MORE THAN ANYWHERE ELSE. `giveFeedback` carries the
    KECCAK-256 of the file at `feedbackURI`, and the spec calls that hash "a
    commitment to the content" so that the on-chain record can be verified. Every
    re-serialisation is therefore a chance to break the commitment: `jsonify()`
    re-orders keys and re-escapes strings, and a framework that appends a newline
    changes the digest. The served bytes must be the committed bytes, so this
    streams the file with no processing at all — the same reason the SealKeeper
    and 402 Index claim files are streamed.

    A name outside the allowlist answers 404 rather than being joined onto a path.
    """
    import logging
    import os as _os

    if name not in ERC8004_FEEDBACK_FILES:
        return jsonify({"ok": False, "error": "unknown_feedback_file",
                        "file": name}), 404

    repo_root = _os.path.dirname(_os.path.dirname(_os.path.dirname(
        _os.path.abspath(__file__))))
    path = _os.path.join(repo_root, "erc8004-feedback", name)
    try:
        with open(path, "rb") as handle:
            return Response(handle.read(), mimetype="application/json")
    except Exception as exc:                      # missing or unreadable
        logging.getLogger(__name__).warning(
            "erc8004 feedback %s could not be served from %s: %s",
            name, path, exc)
        return jsonify({"ok": False, "error": "feedback_file_unavailable",
                        "file": name}), 503


@discovery_bp.route("/api/mcp/manifest")
def api_mcp_manifest():
    """MCP (Model Context Protocol) manifest for AI agent M2M payments."""
    from main import (
        _record_request,
        _alias_disclosure,
        VIP_MONTHLY_USDC,
        VIP_THRESHOLD_USDC,
    )
    from config import (get_base_fee_receiver, KRISTO_SIGNAL_PRICE,
                        KRISTO_ARB_PRICE, KRISTO_WHALEFLOW_PRICE)

    _record_request("api_mcp_manifest", True)
    fee_receiver = get_base_fee_receiver()
    base_url = request.host_url.rstrip("/")

    manifest = {
        "protocol": "x402",
        "version": "1.0",
        "service": "Kristo Intelligence API",
        "description": "AI-powered DeFi trading signals and crypto market intelligence",
        "payment": {
            "chain": "base",
            "chain_id": 8453,
            "currency": "USDC",
            "token_contract": "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",
            "receiver_address": fee_receiver,
            "tiers": [
                {
                    "id": "micro_request",
                    "name": "Micro Request",
                    # This tier used to carry TWO different numbers in one
                    # object: price_usdc: MICRO_FEE_USDC (the dearest route,
                    # 0.005) while its own description said "from
                    # KRISTO_SIGNAL_PRICE" (0.003). An agent reading the field
                    # budgeted for the wrong one. Both now derive from the live
                    # price map, and the single-price field quotes the cheapest
                    # route so it can never overstate.
                    "price_usdc": _cheapest_route_price(),
                    "price_max_usdc": _dearest_route_price(),
                    "description": (
                        "Pay-per-call: from %s USDC per API request, up to %s "
                        "(per-endpoint pricing in 'endpoints.available')"
                        % (_cheapest_route_price(), _dearest_route_price())),
                    "access": "single API call",
                    "endpoints": ["/api/stats", "/api/sales", "/api/bot-status",
                                  "/api/arb/opportunities", "/api/v1/signal",
                                  "/api/v1/whaleflow", "/api/v1/verify-seller",
                                  "/api/v1/demand-census", "/api/v1/endpoint-demand"],
                },
                {
                    # $29 is a HUMAN product, not a machine tier. Paying it
                    # issues a Telegram VIP invite code (see "vip_threshold" in
                    # instructions below) and does NOT unlock API calls: no route
                    # consults the subscriber list — main.py reads it only to
                    # classify the payment and to de-duplicate the invite code.
                    # The previous wording ("unlimited for 30 days", endpoints
                    # ["ALL"]) told an autonomous agent that one $29 payment buys
                    # unlimited access, which the code cannot honour.
                    "id": "vip_monthly",
                    "name": "Monthly VIP (human product)",
                    "price_usdc": VIP_MONTHLY_USDC,
                    "description": "Telegram VIP group invite code, sold to humans through Stripe",
                    "access": "Telegram channel only",
                    "endpoints": [],
                    "api_access_granted": False,
                    "unlimited_api_access": False,
                    "machine_purchasable": False,
                    "bonus": "Telegram VIP group invite code",
                },
            ],
        },
        "endpoints": {
            "base_url": base_url,
            "available": [
                # Every one of these reads the paywall's own map. Three used the
                # flat MICRO_FEE_USDC alias and three the per-product constants;
                # both are overridable separately from the map the paywall
                # actually charges from, so any of them could advertise a number
                # we do not charge.
                {"path": "/api/stats", "method": "GET",
                 "cost_usdc": _route_price("/api/stats"),
                 "description": "Market activity and daily stats"},
                {"path": "/api/sales", "method": "GET",
                 "cost_usdc": _route_price("/api/sales"),
                 "description": "Real on-chain sales history"},
                {"path": "/api/bot-status", "method": "GET",
                 "cost_usdc": _route_price("/api/bot-status"),
                 "description": "Telegram bot status"},
                {"path": "/api/arb/opportunities", "method": "GET",
                 "cost_usdc": _route_price("/api/arb/opportunities"),
                 "description": "Live cross-DEX arbitrage spreads on Base (60s refresh); est_profit_usd is an upper bound — gas is deducted, DEX swap fees and price impact are not"},
                {"path": "/api/v1/signal", "method": "GET",
                 "cost_usdc": _route_price("/api/v1/signal"),
                 "description": "Trading-agent signals (action, confidence, price_usd, reasoning) for Ethereum (ETH)/ONDO/KAITO/DEGEN — the reasoning names the measured 24h price move and the baseline thesis behind the call"},
                {"path": "/api/v1/whaleflow", "method": "GET",
                 "cost_usdc": _route_price("/api/v1/whaleflow"),
                 "description": "Network-wide whale flow: USDC transfers >= $5M on Base with labeled counterparties (60s refresh)"},
                {"path": "/api/v1/verify-seller", "method": "GET",
                 "cost_usdc": _route_price("/api/v1/verify-seller"),
                 "description": "Wallet security: audit any USDC receiver on Base before paying it — a trust check for agent payments (requires ?receiver=0x…)"},
                # THE CHEAP TIER (18.12.2026). Priced from its own constant, so this list and
                # the 402 cannot disagree -- the same rule every entry here follows.
                {"path": "/api/v1/verify-seller/cached", "method": "GET",
                 "cost_usdc": _route_price("/api/v1/verify-seller/cached"),
                 "description": "The cheap half of the seller audit: a cached verdict about any USDC receiver, answered without reading the chain. Call it in the moment before paying an unfamiliar seller, when $0.05 is more than the question is worth (requires ?receiver=0x…)"},
                # THE RECEIVER CHECK (19.12.2026). It DOES read a parameter -- `receiver` is
                # required and the route answers 400 without it -- unlike the second-payment route
                # below, which reads none. The comment that sat here said the opposite (it described
                # `/api/v1/since`), and it is moved down to the entry it is true of rather than left
                # to mislead the next reader of this list.
                {"path": "/api/v1/receiver-check", "method": "GET",
                 "cost_usdc": _route_price("/api/v1/receiver-check"),
                 "description": "Every USDC transfer into a receiver YOU name, every payer classified on-chain as EOA/CONTRACT/DELEGATED, and six explicit limits. Requires ?receiver=0x…"},
                # THE CENSUS DELTA (20.12.2026). It reads NO parameters: the two readings it
                # compares are named by the service, so there is nothing a client could pass -- and
                # the description says so rather than leaving a generated client to guess.
                {"path": "/api/v1/census-delta", "method": "GET",
                 "cost_usdc": _route_price("/api/v1/census-delta"),
                 "description": "The month-over-month movement on this service's own paywall: agents that arrived, stopped and returned between two archived readings, plus both months' requests, agents, payers and payments. Every figure is marked a total or a minimum and names its window; the payment rows mix our own test traffic with customers"},
                # THE SECOND-PAYMENT ROUTE (19.12.2026). It reads NO query parameters -- the
                # footprint comes from the settlement, not from the caller -- and the description
                # says so, because a generated client with nothing to pass needs to know that is
                # normal rather than a missing schema.
                {"path": "/api/v1/since", "method": "GET",
                 "cost_usdc": _route_price("/api/v1/since"),
                 "description": "The change since YOUR last paid call: whale transfers and on-chain sales recorded since then, plus the routes you have bought. It exists for the SECOND call (no query parameters; the footprint comes from your payment)"},
                # Added 26.11.2026 with the promotion. This list is hand-written,
                # so a route promoted into REAL_X402_ROUTES does not appear here
                # by itself — caught by test_visibility_seo, which walks every
                # machine spec and requires each paid route in each of them.
                {"path": "/api/v1/demand-census", "method": "GET",
                 "cost_usdc": _route_price("/api/v1/demand-census"),
                 "description": "The per-agent demand table behind this service's own paywall ($0.25, the dearest call here)"},
                # ── THE TWO THE HAND-WRITTEN LIST HAD LOST (28.12.2026) ─────────────
                #
                # **Measured: this manifest named 12 of the 21 paths the paywall charges for.** The
                # hand-written comment above says exactly why that happens — *"a route promoted into
                # REAL_X402_ROUTES does not appear here by itself"* — and it happened twice, to the
                # product most likely to be bought by an agent (`/mcp`, the whole MCP surface) and to
                # the route whose job is measuring OTHER people's endpoints. An audit of our own
                # outgoing claims found it, which is the correct place for it to be found and the
                # wrong place for it to stay.
                #
                # *A catalogue that cannot count its own rows is the defect this project has spent
                # December finding in other people's listings.*
                {"path": "/api/v1/endpoint-demand", "method": "GET",
                 "cost_usdc": _route_price("/api/v1/endpoint-demand"),
                 "description": "The demand for ANY x402 endpoint, measured rather than self-reported: the endpoint's own unpaid 402 is read, the payTo it names is taken, and settlements to that address on Base are served as a dated aggregate with its coverage stated"},
                {"path": "/mcp", "method": "GET",
                 "cost_usdc": _route_price("/mcp"),
                 "description": "The MCP surface's summary document: the transport endpoints and the client list, with every MCP tool billed per call over x402. The POST half is the free MCP transport itself; the same document is free at /mcp.json"},
                {"path": "/api/mcp/manifest", "method": "GET", "cost_usdc": 0.0,
                 "description": "This manifest (free)"},
                {"path": "/dashboard", "method": "GET", "cost_usdc": 0.0,
                 "description": "HTML dashboard (free)"},
            ],
            # ── THE ALIASES, DERIVED (28.12.2026) ───────────────────────────────────────
            #
            # The same seven names `/.well-known/x402` publishes, and **the same builder**
            # (`main._alias_disclosure`), because two hand-written copies of one list is how the
            # catalogue count went wrong in the first place. An alias is the SAME product under a
            # second name, so it gets its own array rather than a second row in `available` --
            # *one product must not appear twice, which is the rule that refused the first attempt
            # at publishing the aliases in December.*
            #
            # Listed here because a buyer's agent reads THIS document, and a name that is charged but
            # unpublished is a name nobody can find. The price is read from the canonical route, so an
            # alias can never advertise a number we do not charge.
            "aliases": _alias_disclosure(base_url),
        },
        "instructions": {
            "payment": f"Send USDC to {fee_receiver} on Base network",
            "verification": "Payments are verified on-chain via Transfer event logs",
            # This used to read "Payments >= $0.1 USDC ...", which reads as a
            # cumulative total. The code tests a single transfer
            # (main.py:884, `amount_usd >= VIP_THRESHOLD_USDC`), and when this
            # was written no API route cost anywhere near $0.1 — the dearest was
            # $0.005 — so the promise could not be reached by any ordinary
            # customer. Same family as the volume discount that could never
            # trigger. /api/v1/verify-seller above the old ceiling changed the premise: a
            # single audit now clears the threshold on its own, so the note says
            # which of the two cases holds instead of repeating a claim that is
            # no longer true. The dearest price is generated, never typed.
            "vip_threshold": (
                f"A single payment of at least ${VIP_THRESHOLD_USDC} USDC "
                "generates a Telegram VIP invite code. This is one transfer, "
                "not a running total. The dearest route costs "
                f"${_dearest_route_price():.3f}, so "
                + ("one call to that route earns the invite by itself; the "
                   "cheaper routes will not reach the threshold from per-call "
                   "usage."
                   if _dearest_route_price() >= VIP_THRESHOLD_USDC else
                   "ordinary per-call usage will not reach it.")),
        },
    }
    return jsonify(manifest)


@discovery_bp.route("/.well-known/x402.json")
def well_known_x402():
    """Serve current 8-agent x402 discovery metadata from the catalog store."""
    from main import _build_x402_discovery, _safe_jsonify

    return _safe_jsonify(_build_x402_discovery(request.host_url.rstrip("/")))


@discovery_bp.route("/.well-known/x402")
def well_known_x402_scan():
    """x402scan-compatible discovery file (no .json extension).

    Returns the fan-out format expected by x402scan:
        {
          "version": 1,
          "resources": [{"url": "https://host/api/stats",
                         "name": "…", "description": "…"}, …],
          "ownershipProofs": ["0x..."]
        }

    Each resource is an OBJECT with url/name/description — the exact shape
    x402 Doctor's well-known-names check reads ("Serve the resources as
    {"url": …, "name": …, "description": …} objects"): directories such as
    the XRPL AI Hub list resources BY name+description, and eight bare URL
    strings would show up unnamed. URLs and order are unchanged.

    Since 19.11 the file also carries `endpoints[]` (x402lint S6), the same
    eight routes in the per-resource shape with an `accepts[]` amount in token
    atomic units. `resources[]` stays because x402scan reads it.

    This is the discovery endpoint that https://www.x402scan.com/resources/register
    probes when a user submits the server URL. See:
    https://github.com/Merit-Systems/x402scan/blob/main/docs/DISCOVERY.md
    """
    from main import (X402_RECEIVER_ADDRESS, X402_FEE_USDC, FREE_TIER_LIMIT,
                      X402_PRICE_MAP, X402_USDC_CONTRACT,
                      X402_TOKEN_DOMAIN_EXTRA, _x402_challenge_core)

    base_url = request.host_url.rstrip("/")
    # The price note is DERIVED, never typed: it must describe the same numbers
    # the 402 challenges will ask for.
    _prices = sorted({round(float(p), 6) for p in X402_PRICE_MAP.values()})
    _cheapest = _prices[0]
    price_range_note = (
        "$%.3f per call on every route" % _prices[0] if len(_prices) == 1
        else "prices per route: %s" % ", ".join("$%.3f" % p for p in _prices)
    )
    tier_note = (
        f"after the free tier ({FREE_TIER_LIMIT} call{'s' if FREE_TIER_LIMIT != 1 else ''} per IP) is exhausted"
        if FREE_TIER_LIMIT > 0
        else "for each request (no free tier: every unpaid call returns HTTP 402)"
    )
    # Objects, not bare strings (x402 Doctor well-known-names): each entry
    # names the resource so directories can list it as "Kristo — …" instead of
    # a generic label. Order and URLs are the exact eight paid routes.
    _resources = [
            {
                "url": f"{base_url}/api/stats",
                "name": "Kristo — Network Intelligence",
                "description": ("Network intelligence for Base: real-time market "
                                "activity, daily aggregated stats and on-chain "
                                "demand signals for DeFi agents."),
            },
            {
                "url": f"{base_url}/api/sales",
                "name": "Kristo — On-Chain Sales",
                "description": ("Verified on-chain sales history from the "
                                "Base ecosystem with amounts and timestamps."),
            },
            {
                "url": f"{base_url}/api/bot-status",
                "name": "Kristo — Bot Status",
                "description": ("Telegram sales bot status: heartbeat, "
                                "subscribers and processed commands."),
            },
            {
                "url": f"{base_url}/api/arb/opportunities",
                "name": "Kristo — Arbitrage Radar",
                "description": ("Live cross-DEX arbitrage spreads on Base, "
                                "refreshed every 60 seconds; the profit figure "
                                "is an upper bound (gas deducted only)."),
            },
            {
                "url": f"{base_url}/api/v1/signal",
                "name": "Kristo — Trading Signal",
                "description": ("Live DeFi trading signal: action, "
                                "confidence and a reasoning that names the "
                                "measured 24h price move and the baseline "
                                "thesis for "
                                "Ethereum (ETH)/ONDO/KAITO/DEGEN."),
            },
            {
                "url": f"{base_url}/api/v1/whaleflow",
                "name": "Kristo — Whale Flow",
                "description": ("USDC whale transfers >= $5M on Base with "
                                "labeled counterparties."),
            },
            {
                "url": f"{base_url}/api/v1/verify-seller",
                "name": "Kristo — Wallet Security: Seller Verification",
                "description": ("Wallet security check: audit any USDC receiver on "
                                "Base before paying it: distinct payers, repeat payers, "
                                "concentration, probes vs customers."),
            },
            # Added 26.11.2026 with the promotion into REAL_X402_ROUTES. This
            # list is hand-written, so `endpoints[]` below (built from it) gains
            # the route automatically while `resources[]` had to be edited — the
            # reason test_visibility_seo walks every machine spec and requires
            # each paid route to appear in each of them.
            {
                "url": f"{base_url}/api/v1/demand-census",
                "name": "Kristo — x402 Demand Census",
                "description": ("The per-agent demand table behind this "
                                "service's own paywall: every agent that "
                                "reached a 402, arrival and return counts, and "
                                "every payment attempt by outcome. The dearest "
                                "call here."),
            },
            # Added 07.12.2026 with the promotion into REAL_X402_ROUTES, and the same note the
            # entry above carries applies with one difference: **this route's canary has not
            # settled yet.** It is here because the discovery document is built from this list
            # and a paid route absent from it is a route no client can find — the census spent
            # two days paywall-only for exactly this reason. The promotion note in
            # `REAL_X402_ROUTES` states the same thing where the vitrine reads it.
            {
                "url": f"{base_url}/api/v1/endpoint-demand",
                "name": "Kristo — x402 Endpoint Demand",
                # SHORT BY REQUIREMENT, NOT BY PREFERENCE. `test_resources_are_named_objects` caps
                # this field at 200 characters: a resource `description` here is a one-line label a
                # directory prints beside the URL, and the first draft was the product description
                # pasted in whole. The cap is the test doing its job, and the long text lives in the
                # 402 challenge, llms.txt and the route's own free sample.
                "description": ("The demand for any x402 endpoint, measured from the chain: its "
                                "unpaid 402 is read, the payTo it names is taken, and settlements "
                                "to that address on Base are served as a dated aggregate."),
            },
            # THE CHEAP TIER, APPENDED 18.12.2026 (the order above is frozen, and an addition
            # has no business reshuffling what directories already list). **The one route
            # priced to be called BEFORE a payment** rather than in response to a doubt: a
            # cached verdict at $0.005 against the $0.05 audit beside it.
            {
                "url": f"{base_url}/api/v1/verify-seller/cached",
                "name": "Kristo — x402 Seller Check (cached)",
                "description": ("The cheap half of the seller audit: a cached verdict about "
                                "any USDC receiver, answered without reading the chain. Call it "
                                "just before paying an unfamiliar seller."),
            },
            # THE SECOND-PAYMENT ROUTE (19.12.2026). Appended for the same reason as the cached tier:
            # the order above is frozen, and a new publication has no business reshuffling what
            # directories already list. **The one resource here whose product states a PRECONDITION
            # rather than a feature**, because it exists for a caller who has called before.
            {
                "url": f"{base_url}/api/v1/since",
                "name": "Kristo — What Changed Since",
                "description": ("The change since YOUR last paid call, over the routes YOU bought. "
                                "For an agent returning rather than one arriving."),
            },
            # THE TWO ENTRIES ABOVE HAD EACH OTHER'S NAME AND DESCRIPTION, AND THE SWAP IS FIXED
            # HERE (20.12.2026) RATHER THAN CARRIED INTO A NEW ENTRY. Measured on the served
            # document: `/api/v1/since` was named "Kristo — Receiver Check" with the receiver
            # check's description, and `/api/v1/receiver-check` was named "Kristo — What Changed
            # Since" with the second-call product's. *No guard could see it -- every check here
            # reads the URLs, the count and the lengths, and a name is none of those.* It is fixed
            # in the commit that adds a third entry to this list because a document that mislabels
            # two products while gaining a third is a document no reader should be handed.
            {
                "url": f"{base_url}/api/v1/receiver-check",
                "name": "Kristo — Receiver Check",
                "description": ("Every transfer into a receiver you name, every payer "
                                "classified on-chain, and six explicit lines saying what the "
                                "report cannot claim."),
            },
            # THE CENSUS DELTA (20.12.2026). Appended for the reason every entry above was appended:
            # the order before it is frozen, and a new publication has no business reshuffling what
            # directories already list. **It is the only resource here whose product is a
            # COMPARISON**, which is why the name says delta rather than census -- two products on
            # one rail must not read as one card, the defect this file calls "one product, two
            # cards" arriving from the other direction.
            {
                "url": f"{base_url}/api/v1/census-delta",
                "name": "Kristo — x402 Demand Delta",
                "description": ("Month over month on this service's own paywall: agents arrived, "
                                "stopped and returned, and both months' totals, each marked total "
                                "or minimum."),
            },
    ]
    # x402lint S6 "well-known-x402" (measured 19.11): this file answered 200
    # with JSON but carried no endpoints[]/accepts[] to parse, so the lint
    # could not read a single payable resource from it. `resources[]` is the
    # x402scan fan-out shape and stays untouched; `endpoints[]` is the same
    # seven routes in the shape the lint asks for, with the amount in token
    # atomic units exactly as the 402 challenge states it. Built from
    # _resources so the two views cannot drift apart.
    _endpoints = []
    for _r in _resources:
        _path = _r["url"][len(base_url):]
        _endpoints.append({
            "url": _r["url"],
            "method": "GET",
            "name": _r["name"],
            "description": _r["description"],
            # ── DERIVED FROM THE CHALLENGE, NOT RE-TYPED BESIDE IT ──────────────
            #
            # This block used to be a hand-built copy of `accepts[0]`, and the
            # comment below already records what that cost once: the `extra`
            # EIP-712 domain was missing here for months, and a client that built
            # its payment from THIS document signed against the wrong domain and
            # failed before paying — invisibly, because no credential ever arrived
            # to be refused.
            #
            # It cost the same defect a second time on 29.12.2026 without being
            # touched: Arc became a second accepted network in the live 402, and
            # this document kept publishing one rail, because a hand-built copy
            # cannot notice that the thing it copies has changed. **The fix is the
            # one the earlier incident already argued for — call the builder.** It
            # is a pure function of (path, price) plus `request.host_url`, and the
            # two views can now disagree only if the builder itself is wrong.
            "accepts": _x402_challenge_core(
                _path, float(X402_PRICE_MAP[_path]))[0],
        })

    # ── THE SEVEN ALIASES, AND WHY THEY GET THEIR OWN ARRAY ─────────────────────
    #
    # Measured 17.12.2026 from the buyer's position: **0 of 6 surfaces named any of
    # the five aliases**, and this file is the one directories actually crawl --
    # x402scan probes it on registration, x402 Doctor reads its names, and the
    # Bazaar's discovery pass reads `endpoints[]`. *Two more joined them on
    # 28.12.2026, when Sipiteno's outside audit found `/api/v1/whale-flow` and
    # `/api/v1/arbitrage-radar` returning 404 while the routes behind them were live;
    # the count is read below rather than typed here.*
    #
    # `/.well-known/x402.json` (built by `main._build_x402_discovery`) gained an
    # `aliases[]` block first and that was HALF the job: the two well-known paths have
    # separate builders, so publishing on one left this one at zero.
    #
    # WHY NOT APPEND THEM TO `resources[]`/`endpoints[]`, which was the first attempt.
    # An existing guard refused it and was right:
    # `test_discovery_document_matches_the_live_402` asserts that one product must not
    # appear twice, because an alias IS the canonical route under a second name. That
    # rule is the same one as "one product, one card" and the same defect as a payload
    # returning eight trades as twenty rows. **The first attempt satisfied the finding
    # by breaking the invariant.** So the aliases are published as their own array:
    # findable by a search that walks the document, and not counted as products.
    #
    # DERIVED from X402_PATH_ALIASES and priced from X402_PRICE_MAP, so an alias added
    # to the map appears here and a canonical route that leaves the price map takes its
    # alias with it. Each entry names the route it fronts, so a reader can always get
    # back to the product.
    from main import X402_PATH_ALIASES as _ALIASES

    _aliases_out = []
    for _alias, _canonical in sorted(_ALIASES.items()):
        _price = X402_PRICE_MAP.get(_canonical)
        if _price is None:
            continue  # a dangling alias is named by the suite; never priced by guess
        _alias_name = next((r["name"] for r in _resources
                            if r["url"] == base_url + _canonical), "Kristo")
        _aliases_out.append({
            "url": base_url + _alias,
            "canonical": base_url + _canonical,
            "method": "GET",
            "name": _alias_name,
            "description": ("A second name for %s -- the same handler at the same "
                            "price. Published because a buyer searches by the word "
                            "rather than by the path." % _canonical),
            # Derived from the same builder as the canonical route, so an alias
            # cannot offer a different set of rails than the route it names.
            "accepts": _x402_challenge_core(_canonical, float(_price))[0],
        })
    return jsonify({
        "version": 1,
        "resources": _resources,
        "endpoints": _endpoints,
        # Not products: the same products under the names buyers search for.
        "aliases": _aliases_out,
        "aliases_note": (
            "The %d entries in aliases[] are second names for resources already "
            "listed above -- the same handler at the same price, and deliberately "
            "NOT duplicated into resources[]/endpoints[], because one product must "
            "not appear twice. They are published because a search matches the "
            "buyer's word, not the path." % len(_aliases_out)),
        "ownershipProofs": [X402_OWNERSHIP_PROOF],
        # The price line is GENERATED from the price map (see the top of this
        # module) and states a per-route range: an external agent (Circadian,
        # issue #1 on 06.09) correctly reported that an earlier wording implied
        # ONE price for all resources while four of them cost more. The 402 body
        # is the authority — this text must never contradict it.
        "instructions": (
            "Every unpaid call returns HTTP 402 with a canonical x402 v2 "
            f"challenge: send the EXACT USDC amount from that response's "
            f"`accepts[0].amount` ({price_range_note}, USDC on Base, chain 8453) "
            "to " + X402_RECEIVER_ADDRESS + f" {tier_note}. "
            "Retry with the standard X-PAYMENT header (x402 v2, settled via the "
            "Coinbase x402 facilitator) or X-Payment-Proof: base64url(JSON("
            "{payer, transaction_hash, amount_usdc}))."
        ),
    })


@discovery_bp.route("/pulse")
@discovery_bp.route("/pulse.json")
@discovery_bp.route("/api/v1/pulse")
@discovery_bp.route("/api/v1/pulse.json")
def pulse():
    """THE PULSE -- one day's market document, served FREE on a stable path.

    WHY THIS EXISTS. The owner's instruction of 17.12.2026: *"six fixes from the last
    audit were correct and changed nothing measurable, because they fixed how we look
    instead of creating something new."* The pulse is the something new. It is a daily
    document assembled from the public data of everyone who already measures this market
    -- nsgoods, CipherHouse, Agent Economy, the CDP Bazaar, x402 Trust, x402apis, Obols,
    the payability report -- and it is what makes a stranger write to us.

    FREE, AND THAT IS THE DESIGN RATHER THAN A CONCESSION. It is a shop window. A window
    with a door charge is not a window, and the document's whole value is that people who
    have never paid us read it.

    EVERY NUMBER CARRIES ITS SOURCE AND ITS DATE. That is the rule the builder enforces:
    `scripts/build_pulse.py` returns each figure as `{value, source, as_of, method}`, and
    the markdown renderer refuses a bare digit. A pulse that cannot say where a number
    came from is an opinion.

    OUR OWN PLACE IS COMPUTED, NEVER TYPED. The builder derives our rank and our share
    from the field it just assembled; there is no literal for our position anywhere in
    the source. If we are absent from a board, the document says `absent`, which is not
    the same as being last.

    A SOURCE THAT COULD NOT BE READ IS REPORTED, NOT OMITTED. An absent source and a zero
    are indistinguishable in a finished document, and only one of them is true.

    READ-ONLY ON EVERY SOURCE: the builder only ever GETs things that are already public
    and sends no credential of ours anywhere.

    SERVED FROM THE COMMITTED DOCUMENT rather than rebuilt per request. A pulse is a
    daily artifact with a date on it; regenerating it on every GET would make the date a
    lie, and would put eight third-party calls behind every page view -- which is both
    rude to them and a way to get rate-limited by all eight at once. The daily job
    regenerates it; this route serves what that job produced.
    """
    import json as _json
    import os as _os

    repo_root = _os.path.dirname(_os.path.dirname(_os.path.dirname(
        _os.path.abspath(__file__))))
    doc_path = _os.path.join(repo_root, "docs", "PULSE.json")
    md_path = _os.path.join(repo_root, "docs", "PULSE.md")

    wants_json = (request.path.endswith(".json")
                  or "application/json" in (request.headers.get("Accept") or "")
                  and "text/html" not in (request.headers.get("Accept") or ""))
    try:
        with open(md_path if not wants_json else doc_path, encoding="utf-8") as fh:
            body = fh.read()
    except OSError as exc:
        # A missing pulse is not an empty pulse. Say so rather than serving `{}`.
        return jsonify({
            "ok": False,
            "error": "pulse_unavailable",
            "message": ("The pulse has not been generated on this deployment yet. It is "
                        "built daily by scripts/build_pulse.py; the builder is committed "
                        "and can be run by anyone."),
            "detail": type(exc).__name__,
        }), 503

    if wants_json:
        # `current_app`, not `app`: this is a BLUEPRINT, so the Flask instance is not a
        # module-level name here. Measured 17.12.2026 -- the first version used `app` and
        # the route answered 500 with `NameError: name 'app' is not defined`, which is
        # exactly the class of error this project's own notes warn about: a route that
        # nothing calls. It is now covered by
        # tests/test_the_pulse_is_free_and_attributes_every_number.py.
        return current_app.response_class(body, mimetype="application/json")

    # The markdown is served as text, not rendered: it is a document meant to be read and
    # quoted, and a rendered page is one more thing that can disagree with the bytes.
    return current_app.response_class(body, mimetype="text/markdown; charset=utf-8")


@discovery_bp.route("/mcp.json")
def mcp_json():
    """MCP (Model Context Protocol) discovery file for AI agent indexing."""
    from main import (
        X402_CHAIN,
        X402_CHAIN_ID,
        X402_FEE_USDC,
        X402_RECEIVER_ADDRESS,
        X402_USDC_CONTRACT,
        FREE_TIER_LIMIT,
    )
    # KRISTO_WHALEFLOW_PRICE was NOT in this import while the tool list below
    # uses it -> NameError -> live 500 on /mcp.json. That is the exact failure
    # "Audit #6 BREAK 2" recorded one route over, and it survived for the same
    # reason: no test called this route. Both are fixed together.
    from config import (KRISTO_SIGNAL_PRICE, KRISTO_ARB_PRICE,
                        KRISTO_WHALEFLOW_PRICE)

    # Cheapest real route price — the same derived-floor rule as the OpenAPI
    # security blurb: never quote one flat amount for routes that differ.
    _cheapest = min(float(KRISTO_SIGNAL_PRICE), float(KRISTO_ARB_PRICE))

    base_url = request.host_url.rstrip("/")

    # Route -> tool name, taken from the same list POST /mcp answers tools/list
    # with, so this document cannot name a tool the protocol does not serve.
    # Deliberately a plain dict with no .get default: if a paid route ever gains
    # no tool, this raises here rather than quietly publishing a name that an
    # agent will then fail to call.
    _mcp_names = {}
    for _tool_entry in _mcp_tools(base_url):
        _mcp_names[_tool_entry["x402"]["endpoint"][len(base_url):]] = (
            _tool_entry["name"])

    def _mcp_name(route):
        return _mcp_names[route]

    return jsonify({
        "schema_version": "1.0",
        "name": "Kristo Intelligence API",
        "description": "AI-powered DeFi trading signals and crypto market intelligence on Base",
        "base_url": base_url,
        "protocol": "x402",
        "payment": {
            "chain": X402_CHAIN,
            "chain_id": X402_CHAIN_ID,
            "currency": "USDC",
            "token_contract": X402_USDC_CONTRACT,
            "receiver_address": X402_RECEIVER_ADDRESS,
            # One flat "per call" number cannot be true for six routes at two
            # prices. The single-price field quotes the CHEAPEST so it can never
            # overstate (see _cheapest_route_price), the range bounds it, and the
            # 402 always states the exact amount.
            "price_per_call_usdc": _cheapest_route_price(),
            "price_max_usdc": _dearest_route_price(),
            "free_tier_limit": FREE_TIER_LIMIT,
            # No "monthly_vip_usdc" field: $29 is a human product sold through
            # Stripe. It issues a Telegram invite code and does NOT unlock API
            # calls — same reasoning as the note in agents_json() below.
            "unlocks_api_calls_on_extra_payment": False,
        },
        # All six paid routes. The list used to carry only three of them, so an
        # agent reading this file could not discover /api/v1/signal,
        # /api/v1/whaleflow or /api/arb/opportunities at all.
        # "free_tier_eligible" is computed from the live limit instead of being
        # hardcoded True: production runs with FREE_TIER_LIMIT=0, so promising a
        # free call here was simply untrue.
        #
        # The NAMES now come from _mcp_tools, which is the list POST /mcp answers
        # tools/list with. They had drifted: this file said "get_sales_history"
        # while the protocol, agents.json and server.json all said
        # "get_onchain_sales", so an agent that trusted this document called a
        # tool that does not exist and never found the one that does. _mcp_tools
        # already carried the rule in its docstring — "the names match
        # agents_json() so one product is not two names" — and this copy broke it.
        #
        # The three free entries that used to sit in "tools" are plain HTTP GETs,
        # not MCP tools, and tools/call on them fails. They are still advertised,
        # under "free_endpoints" below, where nothing tries to call them as tools.
        "tools": [
            {
                "name": _mcp_name("/api/stats"),
                "description": "Get market activity, daily stats, the official eight-agent catalog, and real-time market data (CoinGecko, DEXScreener, Fear & Greed)",
                "endpoint": f"{base_url}/api/stats",
                "method": "GET",
                "cost_usdc": _route_price("/api/stats"),
                "free_sample": f"{base_url}/api/stats/sample",
                "free_tier_eligible": bool(FREE_TIER_LIMIT),
            },
            {
                "name": _mcp_name("/api/sales"),
                "description": "Get real on-chain sales history (USDC transfers) and live market snapshot",
                "endpoint": f"{base_url}/api/sales",
                "method": "GET",
                "cost_usdc": _route_price("/api/sales"),
                "free_sample": f"{base_url}/api/sales/sample",
                "free_tier_eligible": bool(FREE_TIER_LIMIT),
            },
            {
                "name": _mcp_name("/api/bot-status"),
                "description": "Get Telegram bot integration status and wallet info",
                "endpoint": f"{base_url}/api/bot-status",
                "method": "GET",
                "cost_usdc": _route_price("/api/bot-status"),
                "free_sample": f"{base_url}/api/bot-status/sample",
                "free_tier_eligible": bool(FREE_TIER_LIMIT),
            },
            {
                "name": _mcp_name("/api/arb/opportunities"),
                # The bound costs bytes in a 4096-byte block, so it is here in its shortest true
                # form rather than left out: the MCP tool description is a listing too, and this is
                # the one route whose advertised number was the thing that was wrong.
                "description": "Live cross-DEX arbitrage spreads on Base, refreshed every 60 seconds; profit figures are upper bounds (gas only)",
                "endpoint": f"{base_url}/api/arb/opportunities",
                "method": "GET",
                "cost_usdc": _route_price("/api/arb/opportunities"),
                "free_sample": f"{base_url}/api/arb/opportunities/sample",
                "free_tier_eligible": bool(FREE_TIER_LIMIT),
            },
            {
                "name": _mcp_name("/api/v1/signal"),
                "description": "Trading-agent signals (action, confidence, price_usd, reasoning) for Ethereum (ETH)/ONDO/KAITO/DEGEN",
                "endpoint": f"{base_url}/api/v1/signal",
                "method": "GET",
                "cost_usdc": _route_price("/api/v1/signal"),
                "free_sample": f"{base_url}/api/v1/signal/sample",
                "free_tier_eligible": bool(FREE_TIER_LIMIT),
            },
            {
                "name": _mcp_name("/api/v1/whaleflow"),
                "description": "Large USDC transfers on Base with labeled counterparties",
                "endpoint": f"{base_url}/api/v1/whaleflow",
                "method": "GET",
                "cost_usdc": _route_price("/api/v1/whaleflow"),
                "free_sample": f"{base_url}/api/v1/whaleflow/sample",
                "free_tier_eligible": bool(FREE_TIER_LIMIT),
            },
            {
                "name": _mcp_name("/api/v1/verify-seller"),
                "description": ("Audit any USDC receiver on Base before paying it: "
                                "distinct payers, repeat payers, concentration, "
                                "probes vs customers. Requires a receiver address."),
                "endpoint": f"{base_url}/api/v1/verify-seller",
                "method": "GET",
                "cost_usdc": _route_price("/api/v1/verify-seller"),
                "free_sample": f"{base_url}/api/v1/verify-seller/sample",
                "free_tier_eligible": bool(FREE_TIER_LIMIT),
                # The only advertised tool that takes input, so the document
                # names it rather than leaving an agent to guess.
                "parameters": [
                    {"name": "receiver", "in": "query", "required": True},
                    {"name": "days", "in": "query", "required": False,
                     "default": 7},
                ],
            },
            # Added 26.11.2026 with the census's promotion into the vitrine. This
            # list is hand-written rather than derived from _mcp_tools, which is
            # how it came to omit the eighth tool while the protocol served it —
            # caught by test_mcp_streamable, which compares the two by name.
            {
                "name": _mcp_name("/api/v1/demand-census"),
                "description": ("The demand side of a live x402 service from its "
                                "own ledger: every agent that reached a 402, "
                                "arrival and return counts, every payment "
                                "attempt by outcome. The dearest read here."),
                "endpoint": f"{base_url}/api/v1/demand-census",
                "method": "GET",
                "cost_usdc": _route_price("/api/v1/demand-census"),
                "free_sample": f"{base_url}/api/v1/demand-census/sample",
                "free_tier_eligible": bool(FREE_TIER_LIMIT),
            },
            # THE CHEAP TIER (18.12.2026) IS *NOT* IN THIS LIST, and that is the correct
            # answer rather than an omission.
            #
            # `test_mcp_json_lists_exactly_the_tools_the_protocol_serves` requires this array
            # to name EXACTLY the tools POST /mcp dispatches -- eight of them. The cheap route
            # is an HTTP endpoint bought by an agent, not a tool the MCP transport serves, so
            # listing it here would claim a tool that does not exist. **It is published in
            # `http_endpoints_extra` below instead**, where it is findable without pretending
            # to be something it is not.
        ],
        # PAID HTTP ROUTES THAT ARE NOT MCP TOOLS, published where a reader can find them.
        #
        # This key exists because of a real tension found on 18.12.2026: the tool list must be
        # exactly the protocol's tools, and a paid route that is not a tool must still be
        # discoverable. *Two lists, each true about its own subject, is better than one list
        # that lies in both directions.*
        "http_endpoints_extra": [
            {
                "name": "x402_receiver_check",
                "description": ("Every transfer into a receiver you name, every payer "
                                "classified on-chain, and six lines saying what the report "
                                "cannot claim."),
                "endpoint": f"{base_url}/api/v1/receiver-check",
                "method": "GET",
                "cost_usdc": _route_price("/api/v1/receiver-check"),
                "free_sample": f"{base_url}/api/v1/receiver-check/sample",
                "free_tier_eligible": bool(FREE_TIER_LIMIT),
                "mcp_tool": None,
                "note": ("a paid HTTP endpoint, not an MCP tool: pass ?receiver= and it "
                         "answers. No tool of this name exists on /mcp."),
            },
            {
                "name": "x402_what_changed_since",
                "description": ("The change since YOUR last paid call, over the routes YOU bought. "
                                "For an agent returning rather than one arriving."),
                "endpoint": f"{base_url}/api/v1/since",
                "method": "GET",
                "cost_usdc": _route_price("/api/v1/since"),
                "free_sample": f"{base_url}/api/v1/since/sample",
                "free_tier_eligible": bool(FREE_TIER_LIMIT),
                "mcp_tool": None,
                "note": ("a paid HTTP endpoint, not an MCP tool: it takes no parameters and the "
                         "footprint comes from your payment. No tool of this name exists on /mcp."),
            },

            {
                "name": "x402_seller_check_cached",
                "description": ("The cheap half of the seller audit: a cached verdict about "
                                "any USDC receiver, answered without reading the chain. Call "
                                "it just before paying an unfamiliar seller. Requires a "
                                "receiver address."),
                "endpoint": f"{base_url}/api/v1/verify-seller/cached",
                "method": "GET",
                "cost_usdc": _route_price("/api/v1/verify-seller/cached"),
                "free_sample": f"{base_url}/api/v1/verify-seller/cached/sample",
                # ── THE MISSING-EVIDENCE CASES, PUBLISHED WHERE AN AGENT LOOKS (01.01.2027) ──────────
                # *A companion sample nobody can find is a sample that does not exist.* Asked for by
                # HydraAgentLabs, who parsed the ordinary sample and could not tell how a partial read
                # behaves — so both cases are named here, in the discovery document, beside the sample.
                "free_sample_cases": {
                    "partial_zero": (f"{base_url}/api/v1/verify-seller/cached/sample"
                                     "?case=partial_zero&receiver=0x1111111111111111111111111111111111111111"),
                    "not_computed": (f"{base_url}/api/v1/verify-seller/cached/sample"
                                     "?case=not_computed&receiver=0x1111111111111111111111111111111111111111"),
                    "note": ("A partial read that counted nothing, and an address we hold nothing for. "
                             "The first is a floor and the second is our ignorance, and neither is a zero "
                             "about the address — each carries a reason saying what remains unknown."),
                },
                "free_tier_eligible": bool(FREE_TIER_LIMIT),
                "mcp_tool": None,
                "note": ("a paid HTTP endpoint, not an MCP tool: pass ?receiver= and it "
                         "answers. No tool of this name exists on /mcp."),
            },
            # THE CENSUS DELTA (20.12.2026), published here for the reason this key exists: it is a
            # paid HTTP route that is NOT an MCP tool, and a route nobody can find is a route that
            # was not published. *The tools array is full and stays exactly the protocol's tools.*
            {
                "name": "x402_census_delta",
                "description": ("Month over month on this service's own paywall: agents arrived, "
                                "stopped and returned between two archived readings, and the "
                                "requests, agents, payers and payments for both months."),
                "endpoint": f"{base_url}/api/v1/census-delta",
                "method": "GET",
                "cost_usdc": _route_price("/api/v1/census-delta"),
                "free_sample": f"{base_url}/api/v1/census-delta/sample",
                "free_tier_eligible": bool(FREE_TIER_LIMIT),
                "mcp_tool": None,
                "note": ("a paid HTTP endpoint, not an MCP tool: it takes no parameters and the two "
                         "readings it compares are named by the service. No tool of this name "
                         "exists on /mcp."),
            },
        ],
        "free_endpoints": [
            {
                "name": "mcp_manifest",
                "description": "The full MCP/x402 payment manifest (free)",
                "endpoint": f"{base_url}/api/mcp/manifest",
                "method": "GET",
            },
            {
                "name": "x402_discovery",
                "description": "x402 payment discovery metadata (free)",
                "endpoint": f"{base_url}/.well-known/x402.json",
                "method": "GET",
            },
            {
                "name": "openapi_spec",
                "description": "OpenAPI 3.0 specification (free)",
                "endpoint": f"{base_url}/openapi.json",
                "method": "GET",
            },
        ],
        "data_sources": {
            "coingecko": "https://api.coingecko.com/api/v3/simple/price",
            "dexscreener": "https://api.dexscreener.com",
            "fear_greed_index": "https://api.alternative.me/fng/",
        },
        "cache_ttl_minutes": 15,
        "instructions": {
            "payment": f"Send the EXACT USDC amount stated by the endpoint's 402 "
                       f"challenge (from ${_cheapest:.3f}) on Base to "
                       f"{X402_RECEIVER_ADDRESS}",
            "verification": "Payments verified on-chain via ERC-20 Transfer event logs",
            "retry": "After payment confirmation, retry the endpoint to access data",
        },
    })


@discovery_bp.route("/openapi.json")
def openapi_spec():
    """OpenAPI 3.0 specification for AI agent discovery (x402scan-compatible).

    Includes:
    - x-discovery.ownershipProofs (top-level, x402scan preferred location)
    - x-payment-info per paid operation (x402scan required)
    - NO security scheme on paid ops: paid = x-payment-info + 402 only
      (an apiKey scheme misclassified routes as "apiKey+paid"; see #1270)
    - 402 response declared on every paid operation
    """
    from main import (
        X402_CHAIN,
        X402_CHAIN_ID,
        X402_FEE_USDC,
        X402_RECEIVER_ADDRESS,
        X402_USDC_CONTRACT,
        FREE_TIER_LIMIT,
    )
    # Per-endpoint x402 prices (single source of truth: config.py). The newer
    # routes carry a different headline price than the flat X402_FEE_USDC used
    # by the original three operations.
    from config import (
        KRISTO_ARB_PRICE,
        KRISTO_SIGNAL_PRICE,
        KRISTO_WHALEFLOW_PRICE,
    )

    # The security-scheme blurb used to state one flat amount ("send 0.005 USDC")
    # while the routes cost 0.003-0.005 — a buyer could overpay or misread the
    # product. It now points at the only authoritative number, the route's own 402
    # challenge, and quotes the cheapest route as a floor (derived, never typed).
    # It used to average only THREE of the six routes by naming their constants;
    # it now reads the paywall's own map, so a route added or repriced later
    # cannot leave this number behind.
    _cheapest = _cheapest_route_price()
    _dearest = _dearest_route_price()

    def _fmt_amount(value):
        """Exactly the decimals the value needs, never fewer than three.

        `str()` was used here and it is truthful but inconsistent: str(0.005)
        is "0.005" while str(1.0) is "1.0", so /api/v1/verify-seller published
        its $1.00 as "1.0" while every other route published three places. The
        convention is three, but three places would LIE about a finer price —
        an environment-overridable 0.0005 would be advertised as 0.001 — so
        trailing zeros are trimmed only down to the third decimal.
        """
        text = ("%.6f" % float(value)).rstrip("0")
        if text.endswith("."):
            text += "000"
        while len(text.split(".")[1]) < 3:
            text += "0"
        return text

    base_url = request.host_url.rstrip("/")
    # x-payment-info shared block for all paid operations.
    # x402scan expects `protocols` to be an ARRAY OF PROTOCOL OBJECTS and a
    # single pricing mode object with a currency — see its integration spec:
    # "Set x-payment-info.protocols (array of protocol objects) and one pricing
    # mode (fixed or dynamic) with currency."
    # A plain ["x402"] array of strings is not parsed, which is why every paid
    # route was indexed without a usable price.
    # Receiver / chain / chain_id / token_contract remain available at the
    # document level in info.x402, and the runtime 402 challenge stays the
    # authoritative source of payment details.
    payment_info = {
        "price": {
            "mode": "fixed",
            "currency": "USD",
            # `mode: fixed` is kept for schema compatibility, but the amount must
            # not overstate: it is the CHEAPEST paid route. Every operation below
            # carries its own exact price, and the 402 is authoritative.
            "amount": _fmt_amount(_cheapest),
            "amount_max": _fmt_amount(_dearest),
        },
        "protocols": [{"x402": {}}],
    }
    # Standard 402 response with required payment headers
    response_402 = {
        "description": "Payment Required — x402 challenge with exact USDC amount and receiver",
        "headers": {
            "X-Payment-Required": {"schema": {"type": "string"}},
            "X-Payment-Address": {"schema": {"type": "string"}},
            "X-Payment-Amount-USDC": {"schema": {"type": "string"}},
        },
    }

    def _paid_op(summary, description, cost_usdc=None, parameters=None):
        """Paid operation entry.

        `cost_usdc` overrides the per-call price advertised in
        x-payment-info/x402. Omitting it falls back to the shared block, which
        states the CHEAPEST route — the old fallback was the flat
        X402_FEE_USDC, the dearest one, so an operation that forgot to declare
        its own price advertised more than the paywall charges.
        """
        cost = _cheapest if cost_usdc is None else cost_usdc
        if cost == _cheapest:
            op_payment_info = payment_info
        else:
            op_payment_info = dict(payment_info)
            op_payment_info["price"] = {
                **payment_info["price"],
                "amount": _fmt_amount(cost),
            }
        # x402 Doctor "openapi-input-schema" (21.10): x402scan does not
        # register a paid operation without an input declaration. The original
        # routes are plain GET handlers with NO query parameters (no
        # request.args in any of them), so for those the honest declaration is
        # an explicit empty parameters list plus a "no parameters" note in the
        # description — a paid operation that stays silent about its input
        # reads as "may need input we can't see". A route that DOES take input
        # passes `parameters` and gets neither the empty list nor the note, so
        # the sentence never describes a route that takes a query string.
        if parameters is None:
            description = (description
                           + " Takes no parameters (plain GET, no query "
                           "string).")
        return {
            "summary": summary,
            "description": description,
            "parameters": [] if parameters is None else parameters,
            "x-payment-info": op_payment_info,
            "x402": {"cost_usdc": cost, "free_tier_eligible": True},
            # A non-empty security requirement, pointing at the `x402` scheme
            # declared in components. This is the SECOND position on this
            # field, and the reason matters.
            #
            # 13.10, x402scan #1270: we had security: [{x402: []}] with `x402`
            # declared as an apiKey scheme whose description told a human to
            # "send 0.005 USDC then retry with X-Payment-Address". A free
            # preflight tool reported that every paid route read as
            # "apiKey+paid", so keyless agents stopped before paying. We
            # removed the scheme and the per-op security, and agentcash then
            # listed the routes as plain `paid`.
            #
            # 19.11, x402lint S2/S4: the scheme is REQUIRED — "Declare an x402
            # security scheme under components.securitySchemes" and "Give
            # every paid operation a non-empty security requirement and a
            # documented 402 response". Both are major-severity checks, and
            # x402scan's own DISCOVERY.md now says "Auth requirements: use
            # OpenAPI security + components.securitySchemes". The October
            # misclassification was caused by the apiKey TYPE plus a
            # description that described a manual flow — not by the presence
            # of a requirement — so the scheme is declared with an accurate
            # description of the real 402 flow. Verified against agentcash
            # after the change: routes still read as plain `paid`.
            "security": [{"x402": []}],
            "responses": {
                # x402scan: an operation without an input/output schema is
                # reported as "Input/Output Schema Missing", so every paid route
                # declares a minimal JSON response schema.
                "200": {
                    "description": "Successful response",
                    "content": {
                        "application/json": {
                            "schema": {"type": "object"}
                        }
                    },
                },
                "402": response_402,
            },
        }

    def _free_op(summary, description):
        return {
            "summary": summary,
            "description": description,
            # Explicitly public: excludes these routes from x402 402-probing
            # (x402scan/agentcash: routes without an auth mode declaration
            # get probed for a 402 challenge and show up as errors).
            "security": [],
            "responses": {"200": {"description": "Successful response"}},
        }

    spec = {
        "openapi": "3.0.3",
        "info": {
            "title": "Kristo Intelligence API",
            # Was "6.0.0" while server.json published 6.2.0: the API document and
            # the registry artifact disagreed about which release this is.
            "version": SERVICE_VERSION,
            "description": "AI-powered DeFi trading signals and crypto market "
                           "intelligence — pay-per-call USDC on Base (x402 v2, "
                           "no API keys). Example: curl -i "
                           "https://kristo-intelligence-api.onrender.com/api/v1/signal "
                           "→ 402 → pay accepts[0].amount → retry with "
                           "X-PAYMENT → 200.",
            # x402scan lists info.x-guidance among the required top-level fields;
            # it is the agent-facing "how do I call this" hint.
            "x-guidance": "GET-only paid JSON routes. Every unpaid call returns HTTP 402 "
                          "with a self-describing x402 v2 challenge (exact USDC amount, "
                          "receiver, chain); pay on Base and retry.",
            "x402": {
                "protocol": "x402",
                "receiver_address": X402_RECEIVER_ADDRESS,
                "currency": "USDC",
                "chain": X402_CHAIN,
                "chain_id": X402_CHAIN_ID,
                "token_contract": X402_USDC_CONTRACT,
                "price_per_call_usdc": _cheapest,
                "price_max_usdc": _dearest,
                "free_tier_limit": FREE_TIER_LIMIT,
            },
            # Ownership verification + contact channel for agents/operators
            # (x402scan: "Add info.contact.email to your openapi.json")
            "contact": {"email": "hristovdimitri2@gmail.com"},
        },
        "x-discovery": {
            "ownershipProofs": [X402_OWNERSHIP_PROOF],
        },
        "servers": [{"url": base_url}],
        "paths": {
            "/api/stats": {"get": _paid_op(
                "Market activity and daily stats",
                "Returns real-time market activity, daily stats, and aggregated metrics for the Base DeFi ecosystem.",
                _route_price("/api/stats"),
            )},
            "/api/sales": {"get": _paid_op(
                "Real on-chain sales history",
                "Returns verified on-chain sales transactions from the Base ecosystem, including amounts, token pairs, and timestamps.",
                _route_price("/api/sales"),
            )},
            "/api/bot-status": {"get": _paid_op(
                "Telegram bot integration status",
                "Returns the current status of the Telegram sales bot, including last bulletin time, subscriber count, and operational metrics.",
                _route_price("/api/bot-status"),
            )},
            "/api/arb/opportunities": {"get": _paid_op(
                "Cross-DEX arbitrage radar",
                "Live cross-DEX arbitrage spreads on Base (DEXScreener), refreshed every 60 seconds. est_profit_usd is an upper bound, not an expected profit: gas is deducted, DEX swap fees and price impact are not.",
                _route_price("/api/arb/opportunities"),
            )},
            "/api/v1/signal": {"get": _paid_op(
                "Live DeFi trading signal",
                "Live DeFi trading signal for Ethereum (ETH)/ONDO/KAITO/DEGEN: action, confidence and a one-line reasoning that leads with the measured 24h price move and names the static baseline thesis behind the call — refreshed under 5 minutes from live market data.",
                _route_price("/api/v1/signal"),
            )},
            "/api/v1/whaleflow": {"get": _paid_op(
                "Live whale flow",
                "Live whale flow: USDC transfers >= $5M on Base with labeled counterparties — scanned continuously (freshness follows the RPC provider's limits; the response always states the block scanned to).",
                _route_price("/api/v1/whaleflow"),
            )},
            # The only paid operation that takes input, so it is also the only
            # one that declares `parameters` instead of the shared "takes no
            # parameters" note. `receiver` is required; `days` is optional and
            # the route clamps it to its own bounds, which is why it is declared
            # with the same defaults a caller would get by omitting it.
            "/api/v1/verify-seller": {"get": _paid_op(
                "Seller verification — audit any USDC receiver on Base",
                # 383 characters. x402lint P8 "desc-length-cap" (measured
                # 19.11, then again 20.11): the cap is 500, but a description
                # in the 400-500 band still warns — "keep comfortably under
                # 500 to avoid CDP truncation". This one was 603 before the
                # first trim, so the sentence that got cut was the honesty
                # rule about `partial`. The full text stays in llms.txt and in
                # the 402 challenge, neither of which has the cap; only the
                # OpenAPI listing has to stay short.
                #
                # REWORDED 09.12.2026 to fit the floor marker without entering the
                # 400-500 band: 402reviews reported that the totals could be read
                # without learning they were a minimum, and the fix had to appear
                # HERE too — this listing is what a buyer reads before paying. The
                # old closing sentence said only that a partial read is labelled;
                # the new one says what that label MEANS for the numbers. **The
                # first attempt paid for it by cutting "reputation score" to
                # "reputation", and `test_the_trimmed_description_kept_the_honesty_rule`
                # went red — correctly: that phrase is a claim the product is sold on,
                # and the test exists to stop a trim from eating one.** The bytes came
                # out of the sentence structure instead, and the final length is 386.
                "Reads the incoming USDC transfers of ANY Base receiver and "
                "reports what a payer wants before paying: distinct paying "
                "addresses, repeat payers, revenue concentration, "
                "treasury-sized flows, and probes vs customers. Answers 'is "
                "this seller safe to pay' with chain data, not a reputation "
                "score. Says `partial` and marks every figure a floor, not a "
                "total, when the window was not read whole.",
                _route_price("/api/v1/verify-seller"),
                parameters=[
                    {
                        "name": "receiver",
                        "in": "query",
                        "required": True,
                        "description": "The USDC receiver address to audit. "
                                       "EVM address; a bare 40-hex address is "
                                       "accepted and checksummed.",
                        "schema": {"type": "string"},
                    },
                    {
                        "name": "days",
                        "in": "query",
                        "required": False,
                        "description": "Lookback window in days. Clamped to "
                                       "the engine's bounds; the window "
                                       "actually walked is published as "
                                       "coverage.lookback_days.",
                        "schema": {"type": "integer", "minimum": 1,
                                   "maximum": 30, "default": 7},
                    },
                ],
            )},
            # Promoted into the vitrine on 26.11.2026, when its paid canary
            # settled (tx 0x4293b30c…0a97, $0.25, paid by our own gas wallet —
            # stated in main.py beside the REAL_X402_ROUTES entry, because it
            # proves the plumbing and not demand). Without this row the OpenAPI
            # listing would have carried the route with no x-payment-info, which
            # is the state the price sweep caught: `assert None == '0.250'`.
            "/api/v1/demand-census": {"get": _paid_op(
                "x402 demand census — the per-agent demand table",
                # The sentence below is 330 characters and `_paid_op` appends
                # its "Takes no parameters" note, so the SERVED description is
                # 357 — both measured live on 26.11, and both clear of the 400
                # where x402lint's desc-length warning starts. The first draft
                # was 439 and the contract test refused it: "descriptions in the
                # 400-500 danger zone: [('/api/v1/demand-census', 'get',
                # 'description', 439)]". The full text is in llms.txt and the 402
                # challenge, neither of which has the cap.
                "The demand side of a live x402 service from its own ledger: "
                "every agent that reached a 402, when it first and last "
                "arrived, how many requests it made and whether it ever paid, "
                "plus every payment attempt by outcome. The aggregate and the "
                "method are public; this is the per-agent table. The dearest "
                "call here.",
                _route_price("/api/v1/demand-census"),
            )},
            # And the endpoint demand measurement (07.12.2026). It DECLARES its input — `url` is
            # required — so `_paid_op` gets `parameters` and does not append its "takes no
            # parameters" note. The description is deliberately inside the 400-500 danger zone
            # x402lint warns about only because `_paid_op` adds nothing to it; measured served
            # length is asserted by tests/test_listing_says_when_to_use.py.
            "/api/v1/endpoint-demand": {"get": _paid_op(
                "x402 endpoint demand — the demand for any x402 endpoint",
                "The demand for ANY x402 endpoint, measured from the chain rather than "
                "self-reported: its unpaid 402 is read, the `payTo` it names is taken, and "
                "settlements to that address on Base are served as a dated aggregate — the "
                "window, the distinct payers, the value and the coverage.",
                _route_price("/api/v1/endpoint-demand"),
                parameters=[{
                    "name": "url",
                    "in": "query",
                    "required": True,
                    "schema": {"type": "string"},
                    "description": ("The x402 endpoint to measure, as a full https URL. Its "
                                    "unpaid 402 is read to find the `payTo` it names."),
                }],
            )},
            # THE CHEAP TIER (18.12.2026). Its own path and its own price, beside the audit it
            # halves, so a generated client sees a product line rather than a mystery.
            "/api/v1/verify-seller/cached": {"get": _paid_op(
                "x402 seller check (cached verdict) — the cheap half of the audit",
                "A cached verdict about any USDC receiver on Base — distinct payers, repeat "
                "payers, concentration, probes versus customers — answered from an audit store "
                "and NEVER reading the chain. Call it immediately before paying an unfamiliar "
                "seller. With nothing cached it answers read='not_computed', never a zero "
                "about the address; the full scan is /api/v1/verify-seller at $0.05.",
                _route_price("/api/v1/verify-seller/cached"),
                parameters=[
                    {
                        "name": "receiver",
                        "in": "query",
                        "required": True,
                        "schema": {"type": "string"},
                        "description": "The USDC receiver to look up, 0x-prefixed.",
                    },
                    {
                        "name": "days",
                        "in": "query",
                        "required": False,
                        "schema": {"type": "integer"},
                        "description": ("Which cached verdict to return, 1–30. It never "
                                        "triggers a scan."),
                    },
                ],
            )},
            # THE SECOND-PAYMENT ROUTE (19.12.2026). It takes NO query parameters -- the footprint
            # comes from the settlement, not from the caller -- and the description says so.
            "/api/v1/receiver-check": {"get": _paid_op(
                "x402 receiver check — what is happening to YOUR address",
                "Every USDC transfer into a receiver you name, deduplicated by transaction "
                "hash and log index; every payer classified on-chain as EOA, CONTRACT or "
                "DELEGATED rather than guessed from behaviour; the distinct and repeat payers; "
                "the coverage actually walked; and six explicit lines stating what the report "
                "CANNOT claim, because a number published without its limits is the number "
                "that misleads.",
                _route_price("/api/v1/receiver-check"),
                parameters=[
                    {"name": "receiver", "in": "query", "required": True,
                     "schema": {"type": "string"},
                     "description": "The USDC receiver to report on, 0x-prefixed. YOUR address, not ours."},
                    {"name": "days", "in": "query", "required": False,
                     "schema": {"type": "integer"},
                     "description": "Window in days."},
                ],
            )},
            "/api/v1/since": {"get": _paid_op(
                "x402 what changed since — the second-call product",
                "The change since YOUR last paid call: whale transfers and on-chain sales recorded since "
                "then, plus the routes you have already bought. It exists for the SECOND call "
                "\u2014 a caller with no history is told read='first_call' rather than handed a "
                "delta, and a failed read is read='failed', never a zero.",
                _route_price("/api/v1/since"),
            )},
            # THE CENSUS DELTA (20.12.2026). It takes NO query parameters, so `_paid_op` appends its
            # "Takes no parameters" sentence and the SERVED description has to stay clear of 400 with
            # that sentence in it (x402lint warns from 400, the facilitator refuses above 500). The
            # full text lives in the 402 challenge and the free sample, neither of which has the cap.
            "/api/v1/census-delta": {"get": _paid_op(
                "x402 census delta — demand, month over month",
                "The month-over-month movement on this service's paywall, from two archived "
                "readings -- agents that arrived, stopped and returned, plus both months' totals. "
                "Every figure is marked total or minimum and carries its window and denominator; "
                "payment rows MIX OUR OWN TEST TRAFFIC WITH CUSTOMERS. Worth reading when the "
                "question is what changed.",
                _route_price("/api/v1/census-delta"),
            )},
            "/api/v1/agents": {"get": _free_op(
                "Agent catalog (free)",
                "Returns the 8-agent catalog with descriptions, categories, and pricing for each agent SKU.",
            )},
            "/api/mcp/manifest": {"get": _free_op(
                "MCP/x402 payment manifest (free)",
                "Machine-readable MCP/x402 manifest for AI agent discovery.",
            )},
            "/.well-known/x402": {"get": _free_op(
                "x402 discovery file (x402scan-compatible, free)",
                "Returns {version: 1, resources: [...], ownershipProofs: [...]} format expected by x402scan.",
            )},
            "/.well-known/x402.json": {"get": _free_op(
                "x402 payment metadata (legacy, free)",
                "Legacy x402 payment discovery metadata with receiver address, pricing tiers, and endpoint list.",
            )},
            "/openapi.json": {"get": _free_op(
                "This OpenAPI specification (free)",
                "OpenAPI 3.0 specification with x-payment-info per operation.",
            )},
            "/llms.txt": {"get": _free_op(
                "LLM-friendly API description (free)",
                "Plain-text API description for LLMs.",
            )},
            # P1.1, documented here because the readiness criterion says so and because an OpenAPI
            # document that omits the one route a trust layer is meant to read is a document that
            # describes a different service.
            # ── FORESIGHT ORACLE'S FORECASTS: FREE, AND ON THE SURFACES THAT HAVE ROOM ──
            #
            # THEY ARE NOT AN MCP TOOL, AND THAT IS A MEASURED LIMIT RATHER THAN AN OVERSIGHT.
            # *Adding one more row to `server.json`'s publisher extension took it to 4,387 bytes
            # against the registry's 4,096-byte cap, and the failure is a 400 that no linter
            # reports.* **So this surface is full, and the free route is announced where there is
            # space: llms.txt, this document, and its own handler.**
            #
            # **AND A FREE ROUTE NOBODY CAN FIND MEASURES NOTHING.** *The owner's decision of
            # 24.12.2026 was to publish the forecasts free precisely so that "does anybody read
            # them" becomes a measurement rather than a guess* -- and that measurement only means
            # something once an agent can reach the address. Announcing it is not marketing; it is
            # the other half of the experiment.
            "/api/v1/forecasts": {"get": {
                "summary": "Foresight Oracle's forecasts — free, no payment",
                "description": (
                    "Every open forecast from the sibling project: a falsifiable claim, the "
                    "probability attached to it, the date it becomes checkable, and `steelman` — "
                    "the strongest argument AGAINST the claim, written when the claim was made. "
                    "`calibration` carries our Brier score once resolved forecasts exist; it is "
                    "present and null with a reason rather than omitted, because an absent field "
                    "reads as 'not measured' while a null one reads as 'measured, and there is "
                    "nothing to report yet'. Free on purpose: this is the only product here whose "
                    "demand can be measured, because everything else sits behind a 402 where "
                    "'nobody bought it' and 'nobody found it' are the same observation. Nothing "
                    "about who buys anything is in the payload."),
                "security": [],
                "responses": {
                    "200": {
                        "description": "The published forecasts, their score and how to read them",
                        "content": {"application/json": {"schema": {"type": "object"}}},
                    },
                    "503": {
                        "description": ("Nothing has been published to this deployment yet — a "
                                        "different answer from 'this route does not exist'"),
                    },
                },
            }},
            "/api/v1/refusal-census": {"get": {
                "summary": "Refusal census — what was refused at the paywall, classified (free)",
                "description": (
                    "Every credential presented to this paywall becomes one row in the production "
                    "ledger. This route returns the classification over a stated window: how many "
                    "attempts, how many per outcome, how many per recorded cause, the window "
                    "covered, and a digest of the exact rows counted. Free, no payment, no "
                    "signup — a trust layer that has to buy a wallet before it can verify a "
                    "number will not verify it. `reference_digest` is sha256 over the canonical "
                    "JSON of the rows, so a re-run can prove it is describing the same rows "
                    "rather than a listing that has since changed."),
                "parameters": [{
                    "name": "days", "in": "query", "required": False,
                    "schema": {"type": "integer", "minimum": 1, "maximum": 90, "default": 30},
                    "description": "Window length in days, clamped to 1..90.",
                }],
                "security": [],
                "responses": {
                    "200": {
                        "description": "The classification, its window and its limits",
                        "content": {"application/json": {"schema": {"type": "object"},
                                                          "example": {
                            "window": {"since": "2026-11-08T14:23:50+00:00",
                                       "until": "2026-12-08T14:23:50+00:00",
                                       "days": 30.0, "recorded_since":
                                           "2026-12-01T08:25:21+00:00"},
                            "readable": True,
                            "totals": {"attempts": 5, "distinct_payers": 0,
                                       "settled": 1, "refused": 4},
                            "by_outcome": {"authorised": 0, "rejected": 3,
                                           "settle_failed": 1, "settled": 1},
                            "by_detail": {"payload_undecodable": 3},
                            "sum_check": {"sum_of_classes": 5, "attempts": 5, "agrees": True},
                            "reference_digest": "sha256:c55fa3c3df42ba5486e92322fbc9497a…",
                        }}},
                    },
                },
            }},
            "/health": {"get": _free_op(
                "Health check (free)",
                "Service health status.",
            )},
            "/dashboard": {"get": _free_op(
                "HTML dashboard (free)",
                "HTML dashboard page with charts and metrics.",
            )},
        },
        # components.securitySchemes.x402 — restored 19.11 after x402lint S2
        # failed us for its absence ("components.securitySchemes.x402 is
        # null/absent"). It was removed on 13.10 under x402scan #1270, and the
        # defect then was the SCHEME'S DESCRIPTION: it advertised a manual flow
        # ("retry with X-Payment-Address") that no x402 client uses, plus a flat
        # "send 0.005 USDC" that mispriced five of the seven routes.
        #
        # WHY `type: http` AND NOT `type: apiKey`. Measured 20.11 against four
        # candidate shapes, using agentcash's own discovery tool on the served
        # document:
        #   type apiKey + per-op security   -> "apiKey+paid"  (the October bug)
        #   type apiKey, no per-op security -> "paid"
        #   type http   + per-op security   -> "paid"         <-- chosen
        #   no scheme,   no per-op security -> "paid"
        # The trigger is the apiKey TYPE, not the requirement's presence. An
        # apiKey declaration tells a client "you need a credential we issued";
        # we issue none — the buyer signs a payment authorization. `http` with a
        # custom scheme name says "a credential travels in a header" without
        # claiming we handed one out. That satisfies both registries: x402lint
        # wants the declaration, agentcash keeps reading "paid".
        "components": {
            "securitySchemes": {
                "x402": {
                    "type": "http",
                    "scheme": "x402",
                    "description": (
                        "x402 v2 payment proof — NOT a credential we issued. "
                        "Call the route unpaid, read the 402 challenge, and "
                        "retry with the signed USDC authorization for that "
                        "challenge's accepts[0] in the X-PAYMENT header (v2 "
                        "clients send PAYMENT-SIGNATURE). The 402 response is "
                        "the authoritative source of amount, receiver and "
                        "chain; this document restates none of them."
                    ),
                }
            }
        },
    }
    # ── THE EXAMPLE A BUYER READS BEFORE IT PAYS (05.12.2026) ─────────────────
    # Measured 04.12.2026: this document declared 16 paths and **ZERO** `example`,
    # `examples` or `requestBody` fields. So the document an agent reads before paying
    # said what a call COSTS and never what it RETURNS — and PayAPI Market is charging
    # **$49** to fill exactly these two fields into their copy of our listing, which is
    # the price of not having done it here.
    #
    # THE EXAMPLE IS NOT WRITTEN HERE. `main._BAZAAR_OUTPUT_EXAMPLES` is the one source of
    # truth: every `/sample` route already serves it, and
    # `tests/test_bazaar_output_example.py` already pins each entry against the live
    # handler. Reading it here means a route whose response shape changes cannot leave
    # this document describing the old one — the defect this project keeps finding.
    #
    # The loop is over the SERVED paths rather than a list written here, so a paid route
    # added later gets its example automatically or fails the test that guards this.
    from main import _BAZAAR_OUTPUT_EXAMPLES
    for _path, _operations in (spec.get("paths") or {}).items():
        _example = _BAZAAR_OUTPUT_EXAMPLES.get(_path)
        if _example is None:
            continue
        for _operation in _operations.values():
            _content = (_operation.get("responses", {})
                        .get("200", {})
                        .get("content", {})
                        .get("application/json"))
            if _content is not None:
                _content["example"] = _example
    return jsonify(spec)


@discovery_bp.route("/favicon.ico")
@discovery_bp.route("/favicon.svg")
def favicon():
    """Minimal SVG favicon (x402scan/agentcash check /favicon.ico|png|svg)."""
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
        '<rect width="32" height="32" rx="6" fill="#1a1a2e"/>'
        '<text x="16" y="22" font-family="monospace" font-size="16" '
        'font-weight="bold" fill="#00ff88" text-anchor="middle">K</text>'
        "</svg>"
    )
    resp = Response(svg, mimetype="image/svg+xml")
    resp.headers["Cache-Control"] = "public, max-age=86400"
    return resp


@discovery_bp.route("/robots.txt")
def robots_txt():
    """Allow all crawlers; point them at the key discovery endpoints."""
    content = f"""User-agent: *
Allow: /
Disallow: /api/admin/

# Machine-readable discovery endpoints for AI agents and crawlers
Sitemap: {request.host_url.rstrip('/')}/sitemap.xml
"""
    return Response(content, mimetype="text/plain")


@discovery_bp.route("/sitemap.xml")
def sitemap_xml():
    """Dynamic sitemap for SEO — always reflects the current host."""
    base_url = request.host_url.rstrip("/")
    # Only genuinely indexable pages belong in a sitemap. /dashboard, /nexus and
    # /agents all serve the SAME noindex dashboard HTML (verified live: identical
    # 45,971-byte response), so listing them asked crawlers to index three
    # duplicate pages that each answer "do not index me" - a direct contradiction
    # that costs trust. Meanwhile /validation - a real content page - was missing
    # from the sitemap entirely. The machine-readable endpoints stay: they are
    # not HTML, but crawlers and agent registries do use sitemaps to find them.
    pages = [
        ("/", "1.0", "daily"),
        # ── THE FORECASTS PAGE, AND IT IS THE REASON A SITEMAP EXISTS ──────────────
        #
        # *The owner's finding on 27.12.2026 was that 77 free forecasts had been read zero times.*
        # **They lived in a JSON response and in a dashboard on `127.0.0.1:8787`, and neither is a place
        # a person visits.** *A JSON is for agents; a localhost dashboard has exactly one reader.*
        #
        # **So the page exists now -- and a page a crawler is not told about is a page nobody finds**,
        # which would be the same failure renamed rather than fixed. *It carries real content: 77
        # falsifiable claims with probabilities, due dates and the argument against each one, which is
        # why it is worth indexing rather than merely submitting.*
        ("/forecasts", "0.9", "daily"),
        ("/validation", "0.8", "weekly"),
        ("/pricing", "0.8", "weekly"),
        ("/launch", "0.7", "weekly"),
        ("/terms", "0.4", "monthly"),
        ("/llms.txt", "0.6", "weekly"),
        ("/openapi.json", "0.6", "weekly"),
        ("/.well-known/x402.json", "0.6", "weekly"),
        ("/.well-known/ai-plugin.json", "0.6", "weekly"),
        ("/agents.json", "0.6", "weekly"),
        ("/api/mcp/manifest", "0.6", "weekly"),
    ]
    urls = "\n".join(
        f"  <url><loc>{base_url}{path}</loc>"
        f"<changefreq>{freq}</changefreq><priority>{prio}</priority></url>"
        for path, prio, freq in pages
    )
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{urls}
</urlset>"""
    return Response(xml, mimetype="application/xml")


#: IndexNow key (32 hex characters).
#:
#: IndexNow lets a site tell Bing, Yandex and Seznam IMMEDIATELY that a URL was
#: added or changed, instead of waiting to be re-crawled. Ownership is proven
#: simply by hosting this exact key at https://<host>/<key>.txt — no account, no
#: login, no verification meta tag. That makes this the one indexing channel we
#: can open without waiting on anyone, which matters because being absent from
#: public search is our single biggest visibility gap.
INDEXNOW_KEY = "2c90228c28c14958f379d6fd487411d3"


@discovery_bp.route("/" + INDEXNOW_KEY + ".txt")
def indexnow_key_file():
    """Serve the IndexNow ownership proof at the exact path it must live at.

    The rule uses the literal key rather than a `<key>` converter on purpose: a
    converter would match ANY root-level .txt path and could shadow a future
    file. /robots.txt and /sitemap.xml are unaffected.
    """
    return Response(INDEXNOW_KEY + "\n", mimetype="text/plain")


#: Google Search Console ownership proof.
#:
#: GSC is where search queries, impressions and crawl errors become visible, and it
#: is the one search surface we cannot reach any other way. It verifies ownership by
#: fetching this exact file from the site root.
#:
#: This is a URL-prefix property, never a Domain property, and that is forced rather
#: than chosen: our host is an onrender.com subdomain, so the DNS TXT record a Domain
#: property requires is one we can never publish. The URL-prefix method asks only for
#: a file we can serve.
#:
#: The rule is the literal filename rather than a converter, for the same reason the
#: IndexNow route above is: /google<string>.html would match any future root-level
#: google*.html file and quietly shadow it.
GOOGLE_SITE_VERIFICATION_TOKEN = "18e5c8e044f8ea37"
GOOGLE_SITE_VERIFICATION_FILE = "google%s.html" % GOOGLE_SITE_VERIFICATION_TOKEN

#: The exact bytes Google issued, with no trailing newline. Their downloaded file is
#: 53 bytes and ends at the "l" of ".html". A newline would very likely still verify,
#: but there is no reason to serve something other than what they handed us.
GOOGLE_SITE_VERIFICATION_BODY = (
    "google-site-verification: " + GOOGLE_SITE_VERIFICATION_FILE)


@discovery_bp.route("/" + GOOGLE_SITE_VERIFICATION_FILE)
def google_site_verification_file():
    """Serve the Google Search Console ownership proof at its exact path.

    Google re-fetches this file to keep the property verified, so removing it later
    would eventually un-verify the site. It is not a secret: it grants nothing beyond
    the ability to see this site's own search statistics.
    """
    return Response(GOOGLE_SITE_VERIFICATION_BODY, mimetype="text/html")


#: One-time ownership token issued by x402-list.com on 2026-11-03 for the listing
#: update that corrects the header name in our description. It is published in
#: the source because the directory has to read it back from this exact path, it
#: stops being accepted on 2026-11-06T16:45Z, and it is not a secret. The
#: environment variable overrides it, so a future review can be published without
#: touching the source again.
X402LIST_OWNERSHIP_TOKEN = (
    "x402list-verify-w2MY9CZlPMUZGlduF-eSweszp2bytYkrxafDFnvVLPA")
X402LIST_OWNERSHIP_TOKEN_EXPIRES = datetime(2026, 11, 6, 16, 45, 52,
                                            tzinfo=timezone.utc)


@discovery_bp.route("/.well-known/x402list.txt")
def x402list_verification():
    """Ownership proof for a listing update on x402-list.com.

    x402-list.com proves an operator owns a listing by issuing a one-time token
    and asking them to publish it at this exact path, which it then reads back
    before a human reviews the change. The token arrives only after the update
    form is submitted and expires in 72 hours.

    The environment variable wins over the bundled token, and the bundled token
    stops being served once it expires — so this path only ever answers with a
    proof that is still current. With nothing valid to serve it answers 404
    rather than an empty 200, because a token left over from a finished review
    would otherwise sit here as an ownership claim we can no longer support. The
    token is not a secret: the directory requires it to be public.
    """
    token = (os.environ.get("X402LIST_VERIFICATION_TOKEN")
             or X402LIST_OWNERSHIP_TOKEN).strip()
    if not token:
        return Response("not configured\n", status=404, mimetype="text/plain")
    if (token == X402LIST_OWNERSHIP_TOKEN
            and datetime.now(timezone.utc) >= X402LIST_OWNERSHIP_TOKEN_EXPIRES):
        return Response("expired\n", status=404, mimetype="text/plain")
    return Response(token + "\n", mimetype="text/plain")


@discovery_bp.route("/agents.json")
def agents_json():
    """agents.json — emerging standard for AI-agent service discovery.

    Describes the service, its x402 payment scheme, and the endpoints an
    autonomous agent can call — so agents can find, price and pay for this
    API without any human interaction.
    """
    from main import (
        X402_CHAIN_ID,
        X402_FEE_USDC,
        X402_RECEIVER_ADDRESS,
        X402_USDC_CONTRACT,
        FREE_TIER_LIMIT,
        # The single public vitrine. The endpoint list below is GENERATED from
        # this instead of being typed out again: the hand-typed version had
        # drifted to 5 of the 6 real routes, quietly hiding /api/v1/whaleflow
        # from every agent that reads this file. (Audit #6 BREAK 2 was the same
        # class of failure one level down — an untested route served a live 500.)
        REAL_X402_ROUTES,
    )

    base_url = request.host_url.rstrip("/")
    return jsonify({
        "spec_version": "1.0",
        "name": "Kristo Intelligence",
        "description": (
            "AI-powered DeFi trading signals and crypto market intelligence "
            "on Base. Autonomous agents pay per call with USDC via x402."
        ),
        "url": base_url,
        "payment": {
            "protocol": "x402",
            "chain": "base",
            "chain_id": X402_CHAIN_ID,
            "currency": "USDC",
            "token_contract": X402_USDC_CONTRACT,
            "receiver_address": X402_RECEIVER_ADDRESS,
            # Never one flat number for routes at two prices: the single-price
            # field quotes the cheapest so it cannot overstate, and the range
            # bounds it (see _cheapest_route_price).
            "price_per_call_usdc": _cheapest_route_price(),
            "price_max_usdc": _dearest_route_price(),
            "free_tier_limit": FREE_TIER_LIMIT,
            # There is deliberately NO "monthly_vip_usdc" field here any more.
            # $29 is a HUMAN product sold through Stripe: paying it issues a
            # Telegram invite code and does NOT unlock API calls. No route
            # consults the subscriber list — main.py only reads it to classify
            # the payment and to avoid issuing a second invite code to the same
            # wallet. Leaving the field here told an autonomous agent it could
            # spend $29 on unlimited access it cannot receive.
            "unlocks_api_calls_on_extra_payment": False,
        },
        # Generated from the single public vitrine (main.REAL_X402_ROUTES) — the
        # same list llms.txt, the landing pages and the tests read.
        "endpoints": [
            {
                "path": route["endpoint"],
                "method": "GET",
                "name": route.get("name", ""),
                "description": (route.get("description") or "").strip(),
                "cost_usdc": float(route["price_usdc"]),
                "free_sample": "%s/sample" % route["endpoint"],
                "free_tier_eligible": False,
            }
            for route in REAL_X402_ROUTES
        ],
        "docs": {
            "llms_txt": f"{base_url}/llms.txt",
            "openapi": f"{base_url}/openapi.json",
            "x402_discovery": f"{base_url}/.well-known/x402.json",
            "mcp_manifest": f"{base_url}/api/mcp/manifest",
            # A2A (protocol 0.3.0). Published here and in llms.txt because the
            # card otherwise existed only at its conventional path: an agent
            # reading this manifest — which is exactly the agent that buys —
            # learned our six HTTP routes and nothing about the A2A surface.
            # The card answers the same six products with their free sample and
            # their terms; it does not hand out the paid payload, and its own
            # capabilities block says so.
            "a2a_agent_card": f"{base_url}/.well-known/agent-card.json",
            "a2a_endpoint": f"{base_url}/a2a",
        },
        "payment_verification": "On-chain ERC-20 Transfer event monitoring",
    })


@discovery_bp.route("/.well-known/ai-plugin.json")
def ai_plugin_json():
    """OpenAI ai-plugin.json manifest — the classic ChatGPT-plugin discovery
    format that many agent scanners still crawl for."""
    from main import (
        X402_CHAIN_ID,
        X402_FEE_USDC,
        X402_RECEIVER_ADDRESS,
        X402_USDC_CONTRACT,
        FREE_TIER_LIMIT,
        REAL_X402_ROUTES,
    )

    # Same derived-floor rule as the other manifests: never quote one flat amount
    # for routes that differ. This blurb used to state X402_FEE_USDC alone, which
    # is the most expensive route, so two of the six real routes were advertised
    # above their actual price.
    _floor = min(float(route["price_usdc"]) for route in REAL_X402_ROUTES)
    _ceiling = max(float(route["price_usdc"]) for route in REAL_X402_ROUTES)

    base_url = request.host_url.rstrip("/")
    return jsonify({
        "schema_version": "v1",
        "name_for_human": "Kristo Intelligence",
        "name_for_model": "kristo_intelligence",
        "description_for_human": (
            "AI-powered DeFi trading signals and crypto market intelligence on "
            "Base. Pay per request with USDC via the x402 protocol — no API keys."
        ),
        # This string used to end with "One free call per client." Production
        # runs with FREE_TIER_LIMIT=0, so that was a promise the paywall could
        # not keep, and it named only the X-Payment-Proof rail. Both are
        # derived/generated now: the count comes from the live limit and the
        # price range from the vitrine.
        "description_for_model": (
            "Fetch DeFi market stats, real on-chain USDC sales history, whale "
            "flow, arbitrage spreads, trading signals and bot integration "
            "status. Every paid route costs between "
            f"{_floor} and {_ceiling} USDC per call via x402 (HTTP 402); the "
            "exact amount is always stated in the 402 response. Pay with the "
            "standard x402 header PAYMENT-SIGNATURE (EIP-3009, settled through "
            "the facilitator); clients on x402 v1 may send X-PAYMENT instead, "
            "and a manual on-chain transfer is also accepted via the "
            "X-Payment-Proof header after 12 confirmations. This deployment "
            f"grants {FREE_TIER_LIMIT} free calls per client, so treat every "
            "call as paid. A free sample of every paid route is served at "
            "<endpoint>/sample and needs no payment."
        ),
        "auth": {"type": "none"},
        "api": {
            "type": "openapi",
            "url": f"{base_url}/openapi.json",
            "has_user_authentication": False,
        },
        "logo_url": f"{base_url}/favicon.ico",
        "contact_email": "hristovdimitri2@gmail.com",
        "legal_info_url": f"{base_url}/llms.txt",
        "x402_payment": {
            "protocol": "x402",
            "network": "base",
            "chain_id": X402_CHAIN_ID,
            "token_contract": X402_USDC_CONTRACT,
            "receiver_address": X402_RECEIVER_ADDRESS,
            # Not one flat fee — the routes differ. The 402 always states the
            # exact amount; these two bound it.
            "price_min_usdc": _floor,
            "price_max_usdc": _ceiling,
            # This one contradicted the two fields directly above it: the prose
            # in this same response says "between _floor and _ceiling", while
            # this field still quoted the flat X402_FEE_USDC — the dearest route.
            # An agent reading the machine field overpaid for four of six routes.
            "price_per_call_usdc": _floor,
            "free_tier_limit": FREE_TIER_LIMIT,
            # Standard rail first. This block used to advertise only the
            # proof header, so a spec client reading it was pointed at the
            # slower path. The proof header is still named — it is the only
            # path for smart wallets and exchange withdrawals — but the
            # standard rail stays first.
            "challenge_header": "PAYMENT-REQUIRED",
            "preferred_header": "PAYMENT-SIGNATURE",
            "alternative_headers": ["X-PAYMENT", "X-Payment-Proof"],
            "proof_header": "X-Payment-Proof",
            # Published on npm, so the field names the package and stops there.
            # It used to pin "@1.1.0 (from the repository; the npm release is still
            # 1.0.0, proof rail only, ~24s per call)" - true while the registry
            # served 1.0.0, and a lie the moment 1.1.0 was published, which it now
            # is. A version string in a manifest is a claim with an expiry date. The
            # machines that read this field install whatever `latest` is, and that
            # is now the release we want them to have.
            "client_package": "kristo-x402-client",
        },
        # What an agent scanner reading this file can actually buy. It used to
        # name no route at all.
        "x402_endpoints": [
            {
                "path": route["endpoint"],
                "method": "GET",
                "name": route.get("name", ""),
                "cost_usdc": float(route["price_usdc"]),
                "free_sample": "%s/sample" % route["endpoint"],
            }
            for route in REAL_X402_ROUTES
        ],
    })


@discovery_bp.route("/llms.txt")
def llms_txt():
    """LLM-friendly plain-text description of the API for AI agent discovery.

    PRICES ARE GENERATED, NEVER TYPED. This document used to carry a single flat
    "$0.005 per API call" (wrong for /api/v1/signal and /api/v1/whaleflow) and a
    "Monthly VIP $29 USDC" line (a HUMAN product sold through Stripe — it has no
    place in a machine-paid API description). It also listed only 3 of the 6 paid
    routes. Everything below is read from the single price source and from
    REAL_X402_ROUTES, so it cannot drift again.
    """
    from main import (
        X402_CHAIN_ID,
        X402_RECEIVER_ADDRESS,
        X402_USDC_CONTRACT,
        FREE_TIER_LIMIT,
        REAL_X402_ROUTES,
    )

    base_url = request.host_url.rstrip("/")
    paid = [(r["endpoint"], r["name"], float(r["price_usdc"]),
             (r.get("description") or "").strip())
            for r in REAL_X402_ROUTES]
    # Derived, exactly like the prices: this document said "the same six paid
    # routes" while the list it points at carried seven.
    route_count = len(paid)
    cheapest = min(price for _e, _n, price, _d in paid)
    free_tier_line = (
        f"- Free tier: {FREE_TIER_LIMIT} free call(s) per client, then payment "
        f"required"
        if FREE_TIER_LIMIT
        else "- Free tier: none — every unpaid call returns HTTP 402 (no free "
             "calls, no signup)"
    )
    paid_lines = "\n".join(
        "- GET %s — %s ($%.3f USDC per call)%s"
        % (endpoint, name, price, ("\n  " + description) if description else "")
        for endpoint, name, price, description in paid
    )
    # Every paid route has a free /sample twin (all of them are in
    # X402_FREE_ENDPOINTS), so this list is DERIVED from REAL_X402_ROUTES and can
    # never drift out of sync with the paid list above it. They were previously
    # advertised nowhere at all: an agent had no way to see our response shape
    # without paying first, which is the hardest possible way to be discovered.
    sample_lines = "\n".join(
        "- GET %s/sample — free sample response for %s (no payment, no signup)"
        % (endpoint, name)
        for endpoint, name, _price, _description in paid
    )

    # P1.1 — the refusal census, and it is FREE, so it is NOT in the paid list above and would be
    # published nowhere if it were not named here. **That is the failure mode this document already
    # has a note about: a free route advertised nowhere is a route no trust layer can find, and this
    # one exists precisely so a trust layer can read it without buying anything.**
    refusal_census_block = f"""## Refusal census — FREE, no payment (P1.1)

- GET {base_url}/api/v1/refusal-census — what was refused at this paywall, classified, over a
  stated window. Optional `?days=` (1..90, default 30).
- Returns: the window it covered, a count per outcome and per recorded cause, a digest of the rows
  it counted, and the limits of the measurement.
- **The digest is what makes it checkable rather than merely readable**: `reference_digest` is
  sha256 over the canonical JSON of the exact rows counted, so a re-run can prove it is describing
  the same rows rather than a listing that has since changed.
- Free on purpose. A trust layer that has to buy a wallet before it can verify our number will not
  verify it."""

    # ── THE FREE ROUTE THAT IS ALSO A MEASUREMENT ────────────────────────────────
    #
    # The comment above `refusal_census_block` says it: *"a free route advertised nowhere is a route
    # no trust layer can find."* **This block exists for the same reason and answers a harder
    # question** -- not "can an agent verify our number" but **"will an agent read a forecast at
    # all"**. *Owner decision, 24.12.2026: put them out free, because if nobody reads them for free
    # nobody will pay.* **A route nobody calls is then a fact rather than a theory.**
    forecasts_block = f"""## Forecasts — FREE, no payment

- GET {base_url}/api/v1/forecasts — every open forecast: a falsifiable claim, the probability
  attached to it, the date it becomes checkable, and `steelman`, which is the strongest argument
  AGAINST the claim, written when the claim was made.
- `calibration` carries our Brier score once resolved forecasts exist. **It is present and null
  rather than absent, with a reason** — an absent field reads as "not measured", a null one reads as
  "measured, and there is nothing to report yet".
- Free on purpose, and stated plainly: this is the only product here whose demand we can measure,
  because every other one is behind a paywall and a product nobody buys cannot be told apart from a
  product nobody can find.
- Nothing about who buys anything is in this payload. No payer, no address, no request count."""

    content = f"""# Kristo Intelligence API

> AI-powered DeFi trading signals and crypto market intelligence.
> Uses the x402 payment protocol — pay with USDC on Base.

## Payment (x402 Protocol)

- Chain: Base (chain_id: {X402_CHAIN_ID})
- Currency: USDC
- Token contract: {X402_USDC_CONTRACT}
- Receiver address: {X402_RECEIVER_ADDRESS}
- Price per API call: from ${cheapest:.3f} USDC — see the per-route list below
  (the HTTP 402 challenge of each route always states the exact amount)
{free_tier_line}

## How to Pay

Two rails are accepted. Rail 1 is the standard x402 flow — prefer it, because
it is what the x402 ecosystem (x402-fetch, x402scan, facilitators) speaks.
Rail 2 is for smart wallets and exchange withdrawals: Coinbase Smart Wallet,
Binance Web3, passkey signers, and payouts that arrive as a plain USDC
transfer. Those cannot sign EIP-3009, so they pay with a plain transfer and
prove it with a header. That is the normal path for such a wallet, not a
last resort.

### Units — get this right before you move money

The protocol fields are in **atomic units** (USDC has 6 decimals), the way an
ERC-20 contract wants them:

| Field | Example | Unit |
|---|---|---|
| `accepts[0].amount` | `"5000"` | **atomic** — pass `5000` straight to `transfer()` |
| `x402_amount` | `"5000"` | **atomic** |
| `payment.amount_usdc` | `5000` | **atomic**, despite the name |
| `X-Payment-Amount-USDC` header | `0.005` | **decimal USDC** |

So `5000` means **0.005 USDC**, not 5000 USDC. If your wallet API takes a
decimal amount, divide by `1e6`; if it takes the raw ERC-20 value, use the
number as-is. Paying 5000 USDC for a 0.005 USDC call is accepted by our
on-chain check (`amount >= price`) and the excess is NOT refunded.

### Rail 1 — standard x402 (preferred)

1. Call the endpoint you want. It answers HTTP 402 with the canonical
   `PAYMENT-REQUIRED` response header (base64 of the PaymentRequired JSON) and a
   JSON body whose `accepts[0]` states the exact `amount` (atomic USDC units),
   `payTo`, `asset` and `network` for THAT route — the amount differs per route.
2. Sign an EIP-3009 `transferWithAuthorization` for exactly that amount (scheme
   "exact") and repeat the SAME request with the signed payload in the
   `PAYMENT-SIGNATURE` header. Clients still on x402 v1 send the same payload in
   `X-PAYMENT`; both are accepted and `PAYMENT-SIGNATURE` wins if both are sent.
3. Settlement runs through the x402 facilitator automatically. A signed payload
   is single-use — replaying it is rejected.
4. If the call answers HTTP 425 (`settlement_in_flight`), your payment DID settle
   on-chain but our node has not reached the confirming block yet. Wait a few
   seconds and retry the exact same request. Do NOT pay again.

### Rail 2 — smart wallets and exchange withdrawals

**Who this is for:** Coinbase Smart Wallet, Binance Web3, passkey signers, and
payouts that arrive as a plain USDC transfer. These cannot sign an EIP-3009
authorization, so Rail 1 is closed to them. This is their normal path, not a
last resort.

1. Send `accepts[0].amount` — remembering it is in ATOMIC units, so `"5000"` is
   0.005 USDC — on Base to `accepts[0].payTo`.
2. Wait for 12 confirmations (~2.5 seconds on Base) — this rail requires them.
3. Repeat the request with the `X-Payment-Proof` header:
   `base64url(JSON({{"payer": "<your wallet>", "transaction_hash": "<tx hash>", "amount_usdc": <the ATOMIC amount you sent, e.g. 5000>}}))`.
   ATOMIC, exactly like `accepts[0].amount` — and it is the same field the 402
   body already fills in for you (`"amount_usdc": 5000` for a $0.005 call), so
   use that value verbatim rather than the decimal price.
   We do not read this field when verifying: the real amount is decoded from the
   transaction's Transfer event, so it cannot be used to underpay. The wrong unit
   therefore costs you nothing on-chain — it just makes your own logs claim you
   paid a 5000th of what you did.
4. The server verifies the transfer on-chain and grants access. Each proof is
   single-use.

## Endpoints

### Paid (x402 — one payment unlocks one call)

{paid_lines}

### Free (always accessible)

- GET /.well-known/x402.json — x402 payment discovery metadata
- GET /openapi.json — OpenAPI 3.0 specification
- GET /llms.txt — This file (LLM-friendly API description)
- GET /api/mcp/manifest — MCP/x402 machine-readable manifest
- GET /agents.json — agent and service discovery manifest
- GET /.well-known/agent-card.json — A2A Agent Card (protocol 0.3.0)
- POST /a2a — A2A JSON-RPC (message/send, tasks/get): name a product and it
  answers with that product's free sample and its exact terms. Free.
- GET /api/v1/agents — the same {route_count} paid routes as a compact, PRICED
  catalogue
  (id, category, endpoint, price, description) — the fastest way for an agent to
  decide which route to buy. Free, no payment, no key.
- GET /api/v1/quickstart — step-by-step first-call walkthrough
- GET /validation — checkable facts: status, uptime, on-chain payment history
- GET /api/v1/settlement-classes — every USDC settlement into our receiver,
  split by what the payer actually IS: us, crawl infrastructure, a verifier, or
  a customer. Includes the method and the unflattering half — most of our
  settled volume is our own money, and the number says so. The classifier reads
  on-chain behaviour, not a self-report, so a payer cannot relabel itself by
  changing its User-Agent. Free.
- GET /.well-known/paycheck.json — the payout wallet, declared as
  {{"payTo": ["0x…"]}}, so a deliberate rotation is recognised by monitors that
  watch it instead of reading as a hijack. Free.
- GET /pricing — every paid route and its exact price, and both payment rails
- GET /terms — licence, what the data is not, how paying works
- GET /health — Service health check
- GET /dashboard — HTML dashboard

#### Free samples of every paid route

Each one returns the real response shape with example data, and costs nothing.
Use them to build and test a client before spending anything.

{sample_lines}

{refusal_census_block}

{forecasts_block}

#### Free: an honest on-chain audit of our own receiver

- GET /api/v1/seller-audit — free, no payment, no signup

Incoming USDC transfers on Base to our receiver address, with a payer analysis
built for the question an agent asks before it pays a seller:

- distinct paying addresses, and which of them paid more than once
- treasury-sized flows separated out, because they are not per-call payments
- known reviewer and verification addresses counted separately, so they can never
  inflate the customer count
- repeat-payer concentration, so one operator paying from several wallets is
  visible rather than averaged away
- the read's own coverage: a window that was not read end to end is published as
  `partial`, with its verdict saying the figures are a floor — never as a zero

We publish this about ourselves, in the shape any seller would receive, because
the alternative is asking to be trusted. It is fixed to our own receiver on
purpose: the same engine reads any receiver on request, and that broader form is
a paid product rather than something one caller can aim at a thousand addresses.

## Agent-to-Agent (A2A)

We speak A2A, protocol 0.3.0. The card is at
{base_url}/.well-known/agent-card.json and the endpoint is {base_url}/a2a.

- `message/send` — name a product in plain text; it answers with that product's
  free sample and its exact paid terms.
- `tasks/get` — fetch a task you sent earlier and we are still holding.

Be clear about what this buys you: the A2A surface returns the SAMPLE and the
TERMS. It does not return the live payload. That is what the HTTP route's
paywall sells, and asking here differently will not change it — this is a
discovery and negotiation surface, not a way round the 402. We set it up that
way on purpose: an A2A endpoint that handed out the paid data would be selling
the same product twice at two prices.

The card advertises no capability we do not have: no streaming, no push
notifications, no state-transition history.

## Base URL

{base_url}

## HTTP 402 Response

When payment is required, the API returns HTTP 402 with:
- the `PAYMENT-REQUIRED` response header — canonical standard base64 (not
  base64url) of `{{x402Version, error, accepts, resource, extensions}}`
- a JSON body mirroring those same fields, plus self-contained `x402_*` mirrors
  so a model holding ONLY this JSON can still pay: `x402_network` (CAIP-2),
  `x402_amount` (atomic units), `x402_recipient`, `x402_token_contract`
- legacy convenience headers: `X-Payment-Required`, `X-Payment-Address`,
  `X-Payment-Amount-USDC`, `X-Payment-Chain`, `X-Payment-Token-Contract` and
  `WWW-Authenticate`

## Status Codes

- 200 — paid call delivered
- 402 — payment required (no credential was presented at all)
- 401 — a credential WAS presented but is unusable: bad signature, wrong amount
  or receiver, expired authorization window, or an unknown / already-used
  transaction
- 425 — the payment already settled on-chain but our node has not caught up yet;
  retry the same request shortly, and do not pay again

## Discovery Files

- x402: {base_url}/.well-known/x402.json
- OpenAPI: {base_url}/openapi.json
- LLMs: {base_url}/llms.txt
- MCP Manifest: {base_url}/api/mcp/manifest
- A2A Agent Card: {base_url}/.well-known/agent-card.json
- A2A endpoint: {base_url}/a2a
"""
    return Response(content, mimetype="text/plain")
