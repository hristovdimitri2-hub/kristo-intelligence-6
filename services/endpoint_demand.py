# -*- coding: utf-8 -*-
"""The demand measurement for any x402 endpoint: resolve a payTo, serve a dated snapshot.

WHAT THIS IS. Given an endpoint URL, read its unpaid 402, take the `payTo` it names, and serve
the aggregate of USDC settlements to that address on Base — with the window, the coverage, and
the things the measurement cannot say. The scanning itself is `scripts/build_endpoint_demand.py`,
which runs as a job; **this serves what that job measured**, because `eth_getLogs` is chunk-capped
and a 30-day window is ~13 million blocks.

WHY IT IS NOT A LIVE SCAN, IN ONE LINE: a route that scanned on request would hold a worker for
minutes and would report a different window every time it was asked, which is the defect this
project spent a week removing from its own documents.

THE THREE STATES, AND ONLY ONE OF THEM COSTS MONEY:

  * the endpoint answers 402 and we hold a snapshot for its `payTo`  -> the snapshot, dated
  * the endpoint answers 402 and we hold NOTHING for its `payTo`     -> refuse, `payment_taken:
    false`, and name what would be measured. **An unmeasured endpoint is not an empty aggregate**;
    selling one would be taking money for a non-answer, which is the failure the x402 community
    treats as the worst, because the buyer's agent only ever sees that the money is gone.
  * the endpoint does not answer, or answers without a `payTo`       -> refuse for the same
    reason, and say which of the two happened.

WHAT IT CANNOT SAY, carried in the document itself rather than in a footnote: which ROUTE was
called (a transfer carries the payer and the amount, not the path); whether the payer was
satisfied (a settlement is money moved, not a delivery); and whether a payer is the seller's own
testing (a transfer carries an address, not an identity — so every total is an upper bound).
"""
from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.request

#: Where the job writes. Committed snapshots ride in the image; nothing is written at run time,
#: because the deploy's disk is ephemeral and a snapshot that vanished on a deploy would turn a
#: paid call into a non-answer.
SNAPSHOT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "snapshots", "endpoint_demand")

#: A target's 402 is small and we are a guest on their service: bounded, and cached briefly so a
#: buyer retrying does not hammer a third party on our behalf.
FETCH_TIMEOUT_SECONDS = 8
CACHE_SECONDS = 300

_PAY_TO_RE = re.compile(r"0x[0-9a-fA-F]{40}")
_ADDRESS_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")
_cache: dict = {}


def snapshot_path(pay_to: str) -> str:
    """The file a snapshot for this receiver would live in. Case-insensitive, as addresses are."""
    return os.path.join(SNAPSHOT_DIR, "%s.json" % (pay_to or "").lower())


def load_snapshot(pay_to: str):
    """The dated document for this receiver, or None when nobody has measured it."""
    if not _ADDRESS_RE.match(pay_to or ""):
        return None
    path = snapshot_path(pay_to)
    try:
        with open(path, encoding="utf-8") as handle:
            document = json.load(handle)
    except (OSError, ValueError):
        return None
    return document if isinstance(document, dict) else None


def _remember(url: str, value):
    _cache[url] = (time.time(), value)
    return value


def _recall(url: str):
    hit = _cache.get(url)
    if not hit:
        return None
    stamp, value = hit
    if time.time() - stamp > CACHE_SECONDS:
        del _cache[url]
        return None
    return value


def resolve_pay_to(url: str):
    """(pay_to, problem) for an x402 endpoint. Exactly one of the two is None.

    `problem` is a short machine-readable word, because the caller has to tell a buyer WHICH of
    the three states it is in — "not measured", "does not answer", "answers without a payTo" —
    and a single "unavailable" would collapse three different truths into one.
    """
    if not url or not re.match(r"^https?://", url or "", re.I):
        return None, "not_a_url"
    cached = _recall(url)
    if cached is not None:
        return cached

    request = urllib.request.Request(url, method="GET")
    request.add_header("Accept", "application/json")
    request.add_header("User-Agent",
                       "kristo-intelligence/1.0 (+https://kristo-intelligence-api.onrender.com)")
    status, body, headers = None, "", {}

    # ── 402 IS AN ERROR STATUS, SO `urlopen` RAISES AND `response` IS NEVER BOUND ──────────────
    #
    # This function read `response.headers` AFTER the try block, which works for a 200 and raises
    # `NameError: name 'response' is not defined` for **every 402** — and a 402 is the only status
    # this function has any use for. **Measured in production on 08.12.2026, on the canary that was
    # supposed to prove the route works: HTTP 500 with `paid=False`, so no money moved, and the
    # route could not serve a single caller.**
    #
    # It survived every test because the route tests replace `resolve_pay_to` with a stub — **the
    # resolver was mocked by the tests written to exercise the thing that calls it**, so the one
    # path that only exists against a live endpoint was never executed. `test_endpoint_demand_route`
    # now drives the REAL resolver against a fake opener that returns 402.
    try:
        with urllib.request.urlopen(request, timeout=FETCH_TIMEOUT_SECONDS) as response:
            status, body = response.status, response.read(65536).decode("utf-8", "replace")
            headers = dict(getattr(response, "headers", {}) or {})
    except urllib.error.HTTPError as exc:
        status = exc.code
        body = exc.read(65536).decode("utf-8", "replace")
        headers = dict(getattr(exc, "headers", {}) or {})
    except Exception:                                              # noqa: BLE001
        return _remember(url, (None, "unreachable"))

    if status != 402:
        # A 200 means there is nothing to pay for, so there is no payTo and none is needed.
        return _remember(url, (None, "not_a_paid_endpoint"))

    # The challenge may ride in the header, in the body, or both. The header is canonical.
    raw = ""
    for name, value in headers.items():
        if str(name).lower() == "payment-required":
            raw = value
            break
    import base64
    for candidate in (raw, body):
        if not candidate:
            continue
        try:
            decoded = base64.b64decode(candidate) if candidate is raw else candidate.encode()
            parsed = json.loads(decoded.decode("utf-8", "replace"))
        except Exception:                                          # noqa: BLE001
            try:
                parsed = json.loads(candidate)
            except Exception:                                      # noqa: BLE001
                continue
        accepts = (parsed or {}).get("accepts") or []
        if accepts:
            pay_to = str(accepts[0].get("payTo") or "")
            if _ADDRESS_RE.match(pay_to):
                return _remember(url, (pay_to, None))
    return _remember(url, (None, "no_pay_to_in_the_challenge"))


def unmeasured_body(url: str, pay_to, problem: str, price_usdc: float) -> dict:
    """The refusal. Money does not move, and the sentence says so in the first line."""
    what = {
        "not_a_url": "The `url` parameter is not an absolute http(s) URL.",
        "unreachable": "That endpoint did not answer.",
        "not_a_paid_endpoint": ("That endpoint answered without asking for payment, so there is "
                                "no `payTo` to measure."),
        "no_pay_to_in_the_challenge": ("That endpoint returned a 402 challenge with no readable "
                                        "`payTo` in it."),
        "not_measured": ("No measurement of that receiver exists yet."),
    }.get(problem, "That endpoint's demand has not been measured.")

    body = {
        "ok": False,
        "error": "not_measured",
        "message": ("No payment was taken and none will be: %s The measurement is a dated "
                    "snapshot from a job, not a live scan, because `eth_getLogs` is capped and "
                    "a 30-day window is about 13 million blocks. Your authorization was never "
                    "presented to a facilitator, so nothing was settled and your balance is "
                    "unchanged." % what),
        "url": url,
        "pay_to": pay_to,
        "reason": problem,
        "payment_taken": False,
        "what_would_be_measured": {
            "endpoint": "https://kristo-intelligence-api.onrender.com/api/v1/endpoint-demand",
            "about": "settlements to that `payTo` on Base, over a stated window",
            "carries": ["the window the rows were read over", "settlement count",
                        "distinct payers", "value in USDC", "coverage, including chunks refused",
                        "cannot_say"],
            "price_usdc": price_usdc,
        },
    }
    if pay_to:
        body["what_would_be_measured"]["pay_to"] = pay_to
    return body
