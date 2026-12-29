"""Probe ANOTHER host's declared paid resources, unpaid. READ-ONLY, costs nothing.

Usage:  python _tools/unpaid_probe_host.py https://some-service.example [--json out.json]

Written 29.12.2026, after _tools/unpaid_probe_all.py was written for our own card and
then turned out to be the wrong shape for the job it kept being used for. That tool
hardcodes OUR card; every time a directory, a competitor or a correspondent was
measured, the card was read and the calls were made by hand in a one-off snippet, so
the measurement was reproducible only by the person who had just typed it.

WHAT THIS MEASURES, AND WHAT IT DELIBERATELY DOES NOT.

  * The card a host publishes (`.well-known/x402` first, then the `x-payment-info`
    extensions in `/openapi.json` as a fallback) and every resource it declares.
  * What each of those resources answers an UNPAID request with -- status, the amount
    the challenge itself asks for, and whether that amount matches what the card
    published before the call.
  * Nothing else. No signature is produced, no authorization is sent, no claim is
    made, no money moves. An unpaid GET that returns 402 has cost both sides a
    request and nothing more.

WHAT IT CANNOT SAY, STATED RATHER THAN LEFT TO THE READER: a 402 that matches the
card is evidence that the route is DECLARED and ENFORCED, not that it is DELIVERED.
The paid path is the one this cannot reach -- which is the whole reason the delivery
question has to be asked separately, and the reason a probe like this must never be
quoted as a quality score. A host with thirteen perfect 402s and one working handler
looks identical to a host with thirteen working handlers, from here.

Two buckets matter and they are counted apart: a resource the card does NOT declare
(a price nobody published) and a declared resource that answers something other than
402 (a price the card published and the route does not enforce).
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request

AGENT = {"User-Agent": "kristo-intelligence-read-only-probe"}

#: Printed by every run, and asserted by a test, because this tool's whole risk is that
#: a clean-looking result gets quoted as a quality score. **A matching 402 proves the
#: route is DECLARED and ENFORCED and says nothing about whether a paid call DELIVERS.**
LIMIT = (
    "LIMIT: this reaches the unpaid path only. A matching 402 proves the route is\n"
    "declared and enforced, and says nothing about whether a PAID call delivers."
)


def get(url: str, timeout: int = 60):
    req = urllib.request.Request(url, headers=AGENT)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", "replace"), dict(resp.headers)
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace"), dict(exc.headers)
    except Exception as exc:  # noqa: BLE001 -- a transport failure is a result here
        return None, repr(exc), {}


def amount_from_headers(headers) -> tuple[str | None, str | None]:
    """(amount, price_string) from a `PAYMENT-REQUIRED` header, if it carries one.

    ADDED THE SAME DAY THE TOOL WAS WRITTEN, because the first run against another
    host reported **54 of 54 routes with no amount parsed** and that was this reader's
    defect rather than the host's. Their 402 puts the standard x402 document -- with
    `accepts[].amount` in atomic units -- in a base64 `PAYMENT-REQUIRED` header, and
    puts only a human-readable `price_usdc` in the body. *A reader that looked at the
    body alone therefore recorded every route as unpriced and said nothing about
    having narrowed itself, which is the §FD failure wearing a result.* The header is
    parsed first now, and the body's own price field is kept as a separate, labelled
    value rather than being silently preferred or dropped.
    """
    for key, value in (headers or {}).items():
        if key.lower() != "payment-required":
            continue
        import base64
        raw = value.strip()
        pad = "=" * (-len(raw) % 4)
        try:
            doc = json.loads(base64.b64decode(raw + pad).decode("utf-8", "replace"))
        except Exception:  # noqa: BLE001 -- an unparsable header is a finding, not a crash
            return None, None
        return amount_of(doc), None
    return None, None


def amount_of(doc) -> str | None:
    """The amount a 402 document asks for, from the shapes that carry one."""
    if not isinstance(doc, dict):
        return None
    for acc in (doc.get("accepts") or []):
        if isinstance(acc, dict):
            got = acc.get("amount") or acc.get("maxAmountRequired")
            if got:
                return str(got)
    return None


def price_string_of(doc) -> str | None:
    """A non-standard dollar price in the body, e.g. `price_usdc: "0.001"`.

    Kept apart from the atomic-unit amount on purpose: `0.001` and `1000` are the same
    price in different units, and a comparison that does not know which unit it is
    holding is how an overcharge gets reported as a match.
    """
    if not isinstance(doc, dict):
        return None
    for key in ("price_usdc", "price", "price_usd", "amount_usdc"):
        got = doc.get(key)
        if isinstance(got, (str, int, float)) and str(got) not in ("", "None"):
            return str(got)
    return None


def declared_from_card(base: str):
    """(source, [(url, published_amount)]) from the host's own published card."""
    status, body, _ = get(base.rstrip("/") + "/.well-known/x402")
    if status == 200:
        try:
            card = json.loads(body)
        except json.JSONDecodeError:
            return "/.well-known/x402 (unparsable)", []
        rows = []
        for entry in (card.get("resources") or card.get("endpoints") or []):
            if isinstance(entry, str):
                rows.append((entry, None))
            elif isinstance(entry, dict):
                url = entry.get("resource") or entry.get("url")
                acc = (entry.get("accepts") or [{}])
                want = None
                if acc and isinstance(acc[0], dict):
                    want = acc[0].get("amount") or acc[0].get("maxAmountRequired")
                if url:
                    rows.append((url, str(want) if want else None))
        if rows:
            return "/.well-known/x402", rows

    status, body, _ = get(base.rstrip("/") + "/openapi.json")
    if status == 200:
        try:
            spec = json.loads(body)
        except json.JSONDecodeError:
            return "/openapi.json (unparsable)", []
        rows = []
        for path, item in (spec.get("paths") or {}).items():
            for method, op in (item or {}).items():
                if not isinstance(op, dict):
                    continue
                info = op.get("x-payment-info")
                if info:
                    want = info.get("amount") or info.get("maxAmountRequired")
                    rows.append((base.rstrip("/") + path, str(want) if want else None))
        return "/openapi.json (x-payment-info)", rows
    return "no card found", []


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("base", help="e.g. https://some-service.example")
    parser.add_argument("--json", help="write the row-level result here")
    args = parser.parse_args()

    base = args.base.rstrip("/")
    source, rows = declared_from_card(base)
    print("host   : %s" % base)
    print("card   : %s -- %d declared paid resource(s)" % (source, len(rows)))
    print("")

    results = []
    as_published = mismatch = not_402 = unparsed = from_header = 0
    for url, want in rows:
        status, body, headers = get(url if url.startswith("http") else base + url)
        asked = None
        priced = None
        if status == 402:
            asked, _ = amount_from_headers(headers)
            if asked:
                from_header += 1
            doc = None
            try:
                doc = json.loads(body)
            except json.JSONDecodeError:
                doc = None
            if asked is None:
                asked = amount_of(doc)
            priced = price_string_of(doc)
        if status != 402:
            verdict = "NOT 402 -- HTTP %s" % status
            not_402 += 1
        elif not asked and priced:
            # The host publishes a price in a non-standard field. Named rather than
            # counted as unpriced, because "we could not read it" and "they did not
            # publish it" are different findings and only one is theirs.
            verdict = "402, price in body as %s (not atomic accepts[])" % priced
            unparsed += 1
        elif not asked:
            verdict = "402, no amount found in header or body"
            unparsed += 1
        elif want is None:
            verdict = "402, card published no amount"
            as_published += 1
        elif str(asked) == str(want):
            verdict = "402, as published"
            as_published += 1
        else:
            verdict = "402, MISMATCH card=%s" % want
            mismatch += 1
        short = url.replace(base, "") or "/"
        print("  %-52s asked=%-12s %s" % (short, asked, verdict))
        results.append({"resource": url, "status": status, "asked": asked,
                        "published": want, "price_string": priced, "verdict": verdict})

    print("")
    print("as published            : %d" % as_published)
    print("amount mismatch         : %d" % mismatch)
    print("declared but not 402    : %d" % not_402)
    print("402 with no amount read : %d" % unparsed)
    print("amounts read from the PAYMENT-REQUIRED header: %d of %d" % (from_header, len(rows)))
    print("")
    print(LIMIT)

    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump({"host": base, "card": source, "rows": results}, fh, indent=2)
        print("wrote %s" % args.json)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
