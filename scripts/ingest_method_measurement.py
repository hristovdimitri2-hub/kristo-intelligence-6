# -*- coding: utf-8 -*-
"""The ingest-side method measurement: what a POST-defaulting screen does to GET-only rows.

WHY THIS EXISTS. minia2auk argued on `x402-foundation/wg-domain-discovery#19` (28.12.2026) that
an absent row-level `method` field fails in two opposite directions at once: a buyer is taxed
with a method that was never declared, and a *GET-only seller* is filtered out by a screen that
synthesizes `POST` as its default. He then asked the measurement be split into three buckets
rather than one, because a POST that also answers `402` is not dropped -- it is admitted, with
a method that does not work:

    dropped              POST answers 404 or 405: the screen records "not sellable"
    false-admitted       POST answers 402 with a DIFFERENT requirement from GET's
    admitted-and-matching POST answers 402 identical to GET's

And he asked for per-row outcomes, "so the run is reproducible without re-measuring everyone's
rows". This is that run, on our own catalogue, and it is one seller rather than the catalogue.

WHAT IT MEASURES, and the limit is in the design rather than in a footnote:

  * every charged path this service publishes (products and buyer-worded aliases alike);
  * for each: the unpaid GET, and then the synthesized POST default with no body;
  * the requirement is compared FIELD BY FIELD, so "the same 402" is not an eyeball judgement;
  * a GET that is not a 402 challenge is recorded as such rather than folded into a bucket.

It signs nothing, pays nothing and writes nothing to any service. Read-only by construction.

    python scripts/ingest_method_measurement.py                    # print the table
    python scripts/ingest_method_measurement.py --write            # also write the JSON record
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://kristo-intelligence-api.onrender.com"
OUT = ROOT / "docs" / "INGEST_METHOD_MEASUREMENT.json"
TIMEOUT = 45

#: The fields that decide whether two challenges are the same requirement. `extra` is in the
#: list because it carries the EIP-712 domain: two 402s differing only there are not the same
#: requirement, they are two challenges a client cannot both sign.
REQUIREMENT_FIELDS = ("scheme", "network", "amount", "payTo", "asset", "maxTimeoutSeconds", "extra")


def request(url: str, method: str) -> tuple[int | None, str, str | None]:
    """One unpaid request. Returns (status, body, error). Follows nothing, sends no body."""
    req = urllib.request.Request(url, method=method, headers={"Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return r.status, r.read().decode("utf-8", "replace"), None
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace"), None
    except Exception as exc:
        return None, "", f"{type(exc).__name__}: {exc}"


def requirement(body: str) -> dict | None:
    """The accepts[0] of a 402 body, reduced to the fields that make it a requirement."""
    try:
        payload = json.loads(body)
    except Exception:
        return None
    if not isinstance(payload, dict):
        return None
    accepts = payload.get("accepts")
    if not isinstance(accepts, list) or not accepts or not isinstance(accepts[0], dict):
        return None
    first = accepts[0]
    return {field: first.get(field) for field in REQUIREMENT_FIELDS}


def classify(get_status, get_req, post_status, post_req) -> str:
    """minia2auk's three buckets, and an honest fourth for what fits none of them."""
    if post_status in (404, 405):
        return "dropped"
    if post_status == 402 and post_req is not None:
        if get_req is not None and post_req == get_req:
            return "admitted_and_matching"
        return "false_admitted"
    if post_status is None:
        return "unreachable"
    return f"other_{post_status}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="write the JSON record beside the docs")
    parser.add_argument("--routes", nargs="*", default=None,
                        help="override the route list (default: every charged path)")
    args = parser.parse_args()

    if args.routes:
        routes = args.routes
    else:
        sys.path.insert(0, str(ROOT))
        import main  # noqa: E402  (imported lazily: the script must not need the app to --help)
        routes = sorted(main.X402_PAID_ENDPOINTS)

    rows = []
    for route in routes:
        url = BASE + route
        get_status, get_body, get_error = request(url, "GET")
        get_req = requirement(get_body) if get_status == 402 else None
        post_status, post_body, post_error = request(url, "POST")
        post_req = requirement(post_body) if post_status == 402 else None
        verdict = classify(get_status, get_req, post_status, post_req)
        rows.append({
            "route": route,
            "get_status": get_status,
            "get_is_a_402_challenge": get_status == 402,
            "get_requirement_digest": (hashlib.sha256(
                json.dumps(get_req, sort_keys=True).encode()).hexdigest()[:16]
                if get_req else None),
            "post_status": post_status,
            "post_requirement_digest": (hashlib.sha256(
                json.dumps(post_req, sort_keys=True).encode()).hexdigest()[:16]
                if post_req else None),
            "verdict": verdict,
            "get_error": get_error,
            "post_error": post_error,
        })
        print(f"  GET {str(get_status):>4}  POST {str(post_status):>4}  {verdict:<22} {route}")

    counts: dict[str, int] = {}
    for row in rows:
        counts[row["verdict"]] = counts.get(row["verdict"], 0) + 1
    total = len(rows)
    dropped = counts.get("dropped", 0)
    false_admitted = counts.get("false_admitted", 0)

    print(f"\nrows measured            : {total}")
    print(f"  dropped                : {dropped}")
    print(f"  false-admitted         : {false_admitted}")
    print(f"  admitted-and-matching  : {counts.get('admitted_and_matching', 0)}")
    for key in sorted(counts):
        if key not in ("dropped", "false_admitted", "admitted_and_matching"):
            print(f"  {key:<22} : {counts[key]}")
    if total:
        print(f"\ndropped by a POST default: {dropped}/{total} = {100.0 * dropped / total:.1f}%")
    print("\nTHE LIMIT: this is one seller's own catalogue. It is not the listing, and the "
          "listing's\nrows are not ours to declare a method for.")

    if args.write:
        record = {
            "measured_at": __import__("time").strftime("%Y-%m-%dT%H:%M:%SZ", __import__("time").gmtime()),
            "base": BASE,
            "what_this_is": (
                "The unpaid GET and the synthesized POST default, per charged path, classified "
                "into minia2auk's three buckets plus an honest fourth for what fits none."
            ),
            "what_this_is_not": (
                "Not a measurement of the listing, and not a measurement of any other seller. "
                "It is one catalogue, measured the same way anyone can re-run it."
            ),
            "requirement_fields": list(REQUIREMENT_FIELDS),
            "counts": counts,
            "total": total,
            "rows": rows,
        }
        OUT.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"\nwrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    main()
