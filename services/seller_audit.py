"""Honest on-chain audit of an x402 seller's receiver.

WHY THIS EXISTS
---------------
The single most-asked question in the x402 ecosystem is whether a seller's money
is real. Measured demand from a directory that logs what agents search for
(07.11) puts three queries at the top, each from ~50 independent client
addresses over eight consecutive days: `seller conformance`, `settlement ledger`
and `funded sellers` — plus about ten more of the same kind ("is this x402 seller
safe to pay", "x402 seller reputation unique payers", "x402 endpoint reliability
uptime data"). The directory's own words: a search with no good answer is a
service nobody is selling yet.

We already had the machinery. `scripts/competitor_recon.py` reads incoming USDC
transfers to ANY receiver with adaptive chunking, reports its own coverage, and
classifies payers so operator/treasury flows and reviewer canaries never inflate
the customer count. What it was missing was being reachable from the product.
This module is that bridge — and it deliberately IMPORTS that logic instead of
reimplementing it, so the two cannot drift.

THE RULE THIS MODULE ENFORCES
-----------------------------
"Could not look" must never be published as "found nothing". A window that was
not fully read is reported as `read: "partial"`, never as zero payers, and a
failed read is `read: "failed"` with its reason. That is the same rule the rest
of this service applies to every surface, and it matters most here: this report
is meant to be used by somebody deciding whether to send money.
"""
from __future__ import annotations

import hashlib
import json
import logging
import threading
import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

log = logging.getLogger(__name__)

#: Default window. Seven days matches the weekly cadence the community already
#: publishes with, and keeps one audit inside a bounded number of eth_getLogs
#: calls on a public RPC.
DEFAULT_AUDIT_DAYS = 7

#: Bounds accepted from a caller. A 90-day window on a public RPC is thousands of
#: chunked calls; refusing is kinder than timing out, and the refusal says so.
MIN_AUDIT_DAYS = 1
MAX_AUDIT_DAYS = 30

#: Wall-clock budget for one scan. The window bounds alone were not enough: with
#: recipient-filtered ranges capped near 1000 blocks, the 30-day maximum is about
#: 13,000 chunks, and a buyer's client gives up long before that finishes.
#: Measured 27.11.2026: a paid call to `/api/v1/verify-seller?days=30` SETTLED ON
#: CHAIN and returned nothing to a client that timed out at 120s
#: (`0xe3ffa8f9…`, 18:10:47Z) — money moved, no report, and the failure is
#: invisible in both parties' logs.
#:
#: FIRST SET TO 45s AND THEN CUT, on the same day's measurement. With a 45s
#: budget the request answered in **54.6s** end to end (the budget covers the
#: scan; signing, the 402 round trip and the response add ~10s on top). A client
#: that allows 30s would still have timed out and still have paid, so the budget
#: is now 20s and the whole call lands near 30s. A wide window is therefore
#: answered as `partial` with the unread ranges named, which is the truthful
#: shape for it — and `AUDIT_CACHE_SECONDS` makes the repeat call free.
AUDIT_TIME_BUDGET_SECONDS = 20.0

#: How long a finished audit may be reused. An audit costs real RPC calls, so the
#: same receiver must not pay for them twice in a minute — and a result this fresh
#: cannot mislead anybody about the chain.
AUDIT_CACHE_SECONDS = 900

_CACHE: Dict[str, tuple] = {}
_CACHE_LOCK = threading.Lock()


def _cache_key(receiver: str, days: int) -> str:
    return f"{receiver.lower()}:{days}"


def cached_audit(receiver: str, days: int) -> Optional[dict]:
    """Return a still-fresh audit, or None. Never raises.

    **TWO PLACES, IN THIS ORDER.** Memory first, because it is free and a burst of calls for one address is
    the common shape. Then the store, because memory is per-process and a fifteen-minute life inside one
    worker means the cheap tier answers "not computed" almost every time in production — *a mechanism that
    only works in the process that warmed it is a mechanism without a product.*
    """
    try:
        with _CACHE_LOCK:
            hit = _CACHE.get(_cache_key(receiver, days))
        if hit:
            stamped, payload = hit
            if time.time() - stamped <= AUDIT_CACHE_SECONDS:
                # A copy, so a caller cannot mutate what the next caller will read.
                return dict(payload)
    except Exception:
        pass

    try:
        from services import audit_store

        stored = audit_store.load(receiver, days)
        if stored:
            # Warm memory from the store: the next call in this worker is free.
            store_audit(receiver, days, stored)
            return dict(stored)
    except Exception:
        pass
    return None


def store_audit(receiver: str, days: int, payload: dict) -> None:
    """Remember a finished audit. Never raises: caching is an optimisation.

    **AND IT STAMPS WHEN.** The cache keeps the time beside the payload, but the payload is what a buyer
    would receive, and **a cached verdict that cannot say its own age is worse than no verdict: it looks
    fresh.** `computed_at` travels inside the report, so a cheap tier that serves this later can say when it
    was computed and over which window — *the same rule the floor and the digest follow: a number travels
    with what makes it readable.*
    """
    try:
        stamped = dict(payload)
        stamped.setdefault("computed_at", datetime.now(timezone.utc).isoformat(timespec="seconds"))
        with _CACHE_LOCK:
            _CACHE[_cache_key(receiver, days)] = (time.time(), stamped)
        # AND TO THE STORE, which is the only copy another worker can see.
        try:
            from services import audit_store

            audit_store.save(receiver, days, stamped)
        except Exception:
            pass
            if len(_CACHE) > 512:
                # Bounded on purpose: this is an in-process convenience, not a
                # store, and an unbounded dict keyed by caller input is a leak.
                oldest = sorted(_CACHE.items(), key=lambda kv: kv[1][0])[:128]
                for key, _ in oldest:
                    _CACHE.pop(key, None)
    except Exception:
        pass


def _verdict(read: str, classified: dict, coverage: dict) -> str:
    """One plain sentence a buyer can act on, that never overstates the read.

    Written here rather than in the route so it cannot be softened separately
    from the numbers it is describing.
    """
    if read == "failed":
        return ("Could not read this receiver on-chain, so this report says "
                "nothing about whether it gets paid. Treat it as unknown, not "
                "as empty.")
    if read == "partial":
        return ("The window was not read end to end, so these figures are a "
                "floor, not a total. Silence in the unread part is not evidence "
                "that nobody paid.")
    external = classified.get("external_unique_payers", 0)
    if external == 0:
        return ("Read cleanly, and no distinct paying address was found in this "
                "window. That is a real zero for this window, not a failed read.")
    repeats = len(classified.get("repeat_payers") or [])
    return (f"Read cleanly: {external} distinct paying address(es), "
            f"{repeats} of them paid more than once.")


def figure_status(read: str) -> tuple:
    """Whether the headline numbers are TOTALS or FLOORS, and why. One source.

    WHY THIS EXISTS (09.12.2026). 402reviews paid for this route and reported the
    remaining defect in its own words: *"the same route's own verdict says its 7-day
    window was not read end to end, so its totals are a MINIMUM and not a value"*.
    The verdict sentence was already right — it says *"these figures are a floor, not a
    total"* — and that was the whole problem: **a buyer reading a count had to reach a
    prose sentence, or parse `coverage`, to learn that the number in front of them was
    a floor.** A caveat that lives one field away from the figure it qualifies is a
    caveat the figure can be read without.

    So the status is a VALUE, published twice from this one function: once at the top
    of the report and once INSIDE `payer_analysis`, which is the object a buyer reads
    the numbers from. Two placements, one derivation — and a test asserts they agree,
    because two hand-written copies of one fact is how they drift.
    """
    if read == "failed":
        return ("unknown",
                "The chain was not read, so there are no figures here to qualify.")
    if read == "partial":
        return ("floors",
                "The window was not read end to end, so EVERY count and total in this "
                "report is a FLOOR: the true figure is at or above it, and silence in "
                "the unread part is not evidence that nobody paid.")
    return ("complete",
            "The whole window was read, so these figures are totals for this window.")


def stamp_figure_status(report: dict) -> dict:
    """Guarantee the floor marker is ON a report, fresh or replayed.

    Called by `build_audit` AND by the route's cache branch. The second call site is
    the point: a report built before this field existed is served from the cache
    as-is, so without stamping at serve time **the caveat would be missing from
    exactly the answers that were produced before we learned to write it** — the same
    replay defect the arbitrage rows had, in a different route.
    """
    label, note = figure_status_for(report)
    report["figures_are"] = label
    report["figures_are_note"] = note
    analysis = report.get("payer_analysis")
    if isinstance(analysis, dict):
        analysis["counts_are_floors"] = label == "floors"
        analysis["counts_are_floors_note"] = note
    return report


def figure_status_for(report: dict) -> tuple:
    """(`figures_are`, note) for a WHOLE report, which is not the same as for its `read` alone.

    **A CACHED VERDICT IS NOT A READ.** *Its numbers are the totals of the audit that produced it, so
    what qualifies them is **that audit's coverage** — not the fact that we served it from a cache, and
    not the word "cached", which fell through `figure_status`'s default branch and was therefore stamped
    `complete` whatever the stored audit had actually managed to read.*

    **Reported by a consumer, 01.01.2027.** *HydraAgentLabs parsed the free sample and asked "how
    `coverage.complete=true` coexists with `figures_are=floors`" — and the honest answer is that the
    sample and the product disagreed about the same field: the sample showed that pair, and a cached
    answer would have been stamped `complete` by accident.* **A caveat that rides on a default branch is
    a caveat nobody decided.** So a cached report is qualified by its own coverage, and a cached report
    that does not say whether its window was read end to end is qualified `unknown` — *"we cannot say"*
    is the truth there, and *"totals"* would be a guess.
    """
    read = str(report.get("read") or "failed")
    if read != "cached":
        return figure_status(read)
    coverage = report.get("coverage")
    if isinstance(coverage, dict) and "complete" in coverage:
        return figure_status("complete" if coverage.get("complete") else "partial")
    return ("unknown",
            "This verdict came from a cache and does not say whether the window it covers was read end "
            "to end, so its figures cannot be called totals and must be read as a floor at best.")


#: WHAT THE DIGEST IS OVER, WRITTEN DOWN BESIDE THE DIGEST RATHER THAN LEFT TO BE INFERRED.
#:
#: Romans Sereda, AI Lounge, 26.12.2026: *"I'd want a digest in every answer and the transactions only
#: on request. The digest is one short line, so the response stays small. An agent that doubts the
#: number asks for the rows, hashes them and compares. **The order and format of the rows would have
#: to be written down first. Otherwise two honest sides get two different hashes.**"*
#:
#: **He is right, and this project already learned it the expensive way.** *A conformance run of ours
#: published a digest over an evaluated set, and a third party could not reproduce it until the
#: formula was published -- path, a NUL, the lowercase sha256 of the exact bytes, an LF, ASCII-sorted.*
#: **Two honest sides with two unstated orderings get two different hashes, and the disagreement looks
#: like dishonesty.** So the sentence below is part of the product rather than a comment about it.
DIGEST_ALGORITHM = (
    "sha256 over the UTF-8 bytes of a compact JSON array (separators ',' and ':', keys sorted) of one "
    "object per transfer, each carrying exactly the string fields payer, amount_usdc, block_number "
    "and tx_hash, with missing values as empty strings; the array is sorted by (block_number as an "
    "integer, tx_hash, payer) before hashing. The rows are NOT in the response: the digest covers "
    "what was counted, so a caller that wants to check us reads the same block range from the chain "
    "and recomputes it."
)


def _transfers_digest(transfers: List[dict]) -> str:
    """`sha256:...` over the transfers this report counted, canonically.

    *Sorted by a stable key and serialised with `sort_keys`, so two runs over the same rows agree byte
    for byte* -- the same discipline `services/refusal_census.py` uses for its own digest, and for the
    same reason: **a timestamp says when the read happened, not what it read.**

    **An empty list still produces a digest**, deliberately: *"nothing was counted" is a claim like any
    other, and it should be as checkable as a count of two hundred.*
    """
    canonical = json.dumps(
        sorted(({"payer": str(t.get("payer") or ""),
                 "amount_usdc": str(t.get("amount_usdc") or ""),
                 "block_number": str(t.get("block_number") or ""),
                 "tx_hash": str(t.get("tx_hash") or "")}
                for t in (transfers or [])),
               key=lambda r: (int(r["block_number"] or 0), r["tx_hash"], r["payer"])),
        sort_keys=True, separators=(",", ":"))
    return "sha256:" + hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def build_audit(transfers: List[dict], coverage: Optional[dict], *,
                receiver: str, days: int, now: Optional[datetime] = None,
                failed_reason: str = "") -> dict:
    """Turn raw transfers + coverage into the published report. Pure.

    Kept free of RPC and of Flask so every honesty rule here is testable without
    a network, which is how the `failed` / `partial` / `clean` split gets proven
    rather than asserted.
    """
    from scripts.competitor_recon import classify_transfers

    cov = dict(coverage or {})
    if failed_reason:
        read = "failed"
    elif cov.get("complete") is False:
        read = "partial"
    else:
        read = "clean"

    classified = classify_transfers(transfers or [])
    stamped = (now or datetime.now(timezone.utc)).isoformat()

    return stamp_figure_status({
        "ok": read != "failed",
        "receiver": receiver,
        "window_days": days,
        "read": read,
        "read_reason": failed_reason or None,
        "checked_at": stamped,
        "coverage": {
            "complete": bool(cov.get("complete")),
            "reason": cov.get("reason"),
            "from_block": cov.get("from_block"),
            "to_block": cov.get("to_block"),
            "requested_blocks": cov.get("requested_blocks"),
            "scanned_blocks": cov.get("scanned_blocks"),
            "failed_ranges": cov.get("failed_ranges"),
            "split_retries": cov.get("split_retries"),
            # WHICH ENDPOINTS WERE DIALED (02.12.2026). A partial report is a
            # claim about the chain, and this is what lets a reader check it
            # against the endpoints behind it: "scanned 0 blocks" means
            # something different when four endpoints were tried than when one
            # was, and before this field existed the difference was invisible
            # from outside — which is why a paying probe found the defect and
            # this service did not.
            "endpoint_attempts": cov.get("endpoint_attempts"),
            "endpoints_tried": cov.get("endpoints_tried"),
        },
        "verdict": _verdict(read, classified, cov),
        # ── THE DIGEST, AND THE SENTENCE THAT MAKES IT CHECKABLE ──────────────────
        #
        # Romans Sereda asked for exactly this: *"a digest in every answer and the transactions only on
        # request. The digest is one short line, so the response stays small. An agent that doubts the
        # number asks for the rows, hashes them and compares."*
        #
        # **AND HE ADDED THE HALF THAT MAKES IT WORK: "the order and format of the rows would have to
        # be written down first, otherwise two honest sides get two different hashes."** *So
        # `digest_algorithm` travels in the same payload as the digest rather than in a footnote
        # somewhere else.* **A digest without its canonicalisation is a number two honest people will
        # disagree about, and the disagreement reads as dishonesty.**
        #
        # *This is the gap I admitted in the thread two days ago: we were auditable but not
        # self-auditing, because checking us required an RPC and there was no digest of the rows.*
        # **The digest does not remove the RPC -- it removes the need to TRUST us while using one.**
        "reference_digest": _transfers_digest(transfers),
        "digest_algorithm": DIGEST_ALGORITHM,
        "transfers_counted": len(transfers or []),
        # `classified` is published as-is: it already separates large
        # treasury/exchange flows and reviewer canaries from operator payments,
        # so the headline cannot be inflated by either.
        "payer_analysis": classified,
        "notes": [
            "Only incoming USDC transfers on Base to this exact address are read.",
            "Transfers at or above the large-transfer threshold are counted as "
            "treasury/exchange flows, not as per-call payments.",
            "Known reviewer/verification addresses are counted separately so they "
            "cannot inflate the customer count.",
            "A distinct paying address is not a distinct customer: one operator "
            "can pay from several wallets, and several agents can share one.",
        ],
    })


def audit_receiver(receiver: str, days: int = DEFAULT_AUDIT_DAYS,
                   rpc_url: str = "", usdc_contract: str = "") -> dict:
    """Read the chain and publish an honest audit of `receiver`.

    Never raises for a chain problem: an unreachable RPC is reported as
    `read: "failed"`, because the alternative — an exception, or an empty report
    — would both be read as "this seller has no customers".
    """
    from scripts import competitor_recon as recon

    days = max(MIN_AUDIT_DAYS, min(MAX_AUDIT_DAYS, int(days or DEFAULT_AUDIT_DAYS)))

    if rpc_url:
        # An explicit endpoint is a deliberate instruction and is used alone.
        candidates = (rpc_url,)
    else:
        try:
            from config import base_rpc_candidates
            candidates = base_rpc_candidates()
        except Exception:
            candidates = ()
    if not candidates:
        return build_audit([], None, receiver=receiver, days=days,
                           failed_reason="no_rpc_configured")

    # `days` is passed THROUGH to the scanner. It used to stop here: the scanner
    # hardcoded a 7-day window while this function reported whatever it had been
    # asked for, so a report headed "last 30 days" had read 7. The window in the
    # report and the window walked are now the same value, and the coverage block
    # carries lookback_days so the two can be compared rather than trusted.
    # EVERY CANDIDATE IS TRIED, NOT JUST THE FIRST (02.12.2026). This used to take
    # `candidates[0]` with the reasoning that "the audit is a read we can retry, and
    # a buyer waiting on a report is better served by an honest failure than by a
    # long hunt through endpoints". The reasoning was wrong, and the measurement
    # that shows it is Chet Parker's paid probe on 2 December: a $0.05 call to
    # /api/v1/verify-seller returned `read: partial`, `scanned_blocks: 0`, sixteen
    # failed ranges and a 21-second wait.
    #
    # The cause is that `mainnet.base.org` — the first candidate — refuses
    # `eth_getLogs` with a topic filter at EVERY range tested:
    #
    #     endpoint                     50000  10000   5000   2000   1000    500    100
    #     mainnet.base.org               ERR    ERR    ERR    ERR    ERR    ERR    ERR
    #     base.drpc.org                  ERR    ERR    ERR    ERR    ERR    ERR     0L
    #     base-rpc.publicnode.com         3L     0L     0L     0L     0L     0L     0L
    #     base.llamarpc.com              ERR    ERR    ERR    ERR    ERR    ERR    ERR
    #
    # So the adaptive halving spent its whole budget descending from 50,000 blocks
    # toward a size the endpoint would accept, and the endpoint would not accept any
    # size. `scanned_blocks: 0` is the honest report of that, and it is not what a
    # buyer paid for.
    #
    # A failure that costs one call is not a reason to stop; it is a reason to try
    # the next endpoint. The budget is shared across the attempts rather than
    # restarted, so a chain of dead endpoints cannot stretch the route's wall clock.
    stats: dict = {}
    kwargs = {"stats": stats, "days": days,
              "max_seconds": AUDIT_TIME_BUDGET_SECONDS}
    if usdc_contract:
        kwargs["usdc_contract"] = usdc_contract

    started = time.monotonic()
    fallback = None          # (transfers, stats) from the best attempt so far
    last_failure = ""
    tried = []
    for index, url in enumerate(candidates):
        remaining = AUDIT_TIME_BUDGET_SECONDS - (time.monotonic() - started)
        if remaining <= 1.0:
            last_failure = last_failure or "time_budget_exhausted_before_reading"
            break
        # EACH CANDIDATE GETS ITS OWN SHARE, and this is the part that makes the
        # loop work. A shared budget is consumed by the FIRST endpoint: a broken one
        # spends every remaining second halving ranges toward a size it will never
        # accept, and the endpoint that can actually answer is never reached. Sharing
        # it out means a dead candidate costs one slice instead of the whole route.
        left = len(candidates) - index
        slice_seconds = max(2.0, min(remaining, remaining / left))
        attempt_stats: dict = {}
        attempt_kwargs = dict(kwargs, stats=attempt_stats,
                              max_seconds=slice_seconds)
        tried.append(url)
        try:
            transfers = recon.fetch_incoming_transfers(url, receiver, **attempt_kwargs)
        except Exception as exc:                                   # noqa: BLE001
            last_failure = "rpc_read_failed: %s" % type(exc).__name__
            log.warning("seller audit: %s failed for %s (%s)",
                        url.split("://", 1)[-1].split("/")[0], receiver,
                        type(exc).__name__)
            continue
        # An endpoint that answered without reading a single block has not served
        # the request, whatever it returned. The next candidate may.
        scanned = int(attempt_stats.get("scanned_blocks") or 0)
        if scanned > 0:
            attempt_stats["endpoint_attempts"] = len(tried)
            return build_audit(transfers, attempt_stats, receiver=receiver, days=days)
        last_failure = last_failure or str(attempt_stats.get("reason")
                                           or "no_blocks_scanned")
        if fallback is None or scanned > int(fallback[1].get("scanned_blocks") or 0):
            fallback = (transfers, attempt_stats)
        log.warning("seller audit: %s scanned 0 blocks for %s, trying the next endpoint",
                    url.split("://", 1)[-1].split("/")[0], receiver)

    if fallback is not None:
        transfers, fallback_stats = fallback
        fallback_stats["endpoint_attempts"] = len(tried)
        fallback_stats["endpoints_tried"] = [
            u.split("://", 1)[-1].split("/")[0] for u in tried]
        return build_audit(transfers, fallback_stats, receiver=receiver, days=days,
                           failed_reason=last_failure)
    return build_audit([], stats, receiver=receiver, days=days,
                       failed_reason=last_failure or "no_rpc_answered")

