"""Validate our own published output schema against our own published sample, route by route.

WHY THIS EXISTS. On 30.12.2026 Sarmad Siddiqui reported in `x402-foundation/x402#4367` that a
required-fields-only check missed **nine responses that failed the seller's own published
schema** — *"an optional field was present as `null` where the schema specified an array"* —
and that all nine came from one route. Every seller in that thread, including this one, therefore
has a question to answer about its own listing:

    does the sample WE publish obey the rule WE publish?

That is the promise the bazaar extension makes, and nothing here had ever checked it on our own
routes. The rule is `extensions.bazaar.schema.properties.output`; the seller's own sample is
`extensions.bazaar.info.output.example`. Both ride on every unpaid 402, so this costs nothing and
pays nobody.

WHAT IT DOES NOT DO: it does not pay for a call, and it does not claim the example equals the live
response. A pass here is the **shape** claim only. *Delivery is a different claim and is measured
elsewhere* (`/api/v1/settlements/export`).

    python scripts/selfcheck_output_schema.py
    python scripts/selfcheck_output_schema.py --json
    python scripts/selfcheck_output_schema.py --body "/api/v1/verify-seller=docs/FIELD_SAMPLE_VERIFY_SELLER.json"
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = "https://kristo-intelligence-api.onrender.com"
UA = {"User-Agent": "kristo-schema-selfcheck/1.0"}

#: The two container kinds, because *this* is the defect Sarmad named: a `null` where the
#: published rule promises a container. A shape validator reports it as a failure; naming the
#: substitution is what tells a seller whether to correct the answer or the rule.
CONTAINER_TYPES = ("array", "object")


def fetch(url: str) -> tuple:
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()
    except Exception as exc:  # noqa: BLE001
        return None, str(exc).encode()


def paid_routes() -> list:
    """The deployment's own OpenAPI, so the list is the service's and not a copy kept here."""
    status, body = fetch(BASE + "/openapi.json")
    if status != 200:
        raise SystemExit("openapi.json answered %s, so the route list cannot be trusted" % status)
    document = json.loads(body)
    return sorted(path for path, item in (document.get("paths") or {}).items()
                  if "get" in {method.lower() for method in item})


def rule_and_example(challenge: dict) -> tuple:
    """The bazaar convention, read the way the maintainer read it rather than the way it looks.

    *`schema.properties.output` is a DESCRIPTOR, not the rule: it carries `type`, `required` and an
    `example` field, and on this service it requires a `type` key — which is why the first version of
    this script reported all thirteen paid routes failing with `(root): 'type' is a required
    property`.* **The rule is the `example` INSIDE that descriptor** — exactly as `Ansinger` stated
    it in the thread on 28.12 — *and the seller's sample is `info.output.example`. A checker that
    validates a response against the descriptor is validating it against the wrong object, and it
    fails everything, which is a failure of the checker rather than of the service.*
    """
    extension = (challenge.get("extensions") or {}).get("bazaar") or {}
    output = ((extension.get("schema") or {}).get("properties") or {}).get("output")
    rule = ((output or {}).get("properties") or {}).get("example") if isinstance(output, dict) else None
    example = ((extension.get("info") or {}).get("output") or {}).get("example")
    return rule, example


def validate(rule, example) -> tuple:
    """(verdict, detail) — `unclear` rather than a pass when there is nothing to check."""
    try:
        import jsonschema
    except ImportError:
        return "unclear", "jsonschema is not installed, so nothing was checked"
    if not isinstance(rule, dict) or not rule:
        return "unclear", "the listing publishes no output rule"
    if example is None:
        return "unclear", "the listing publishes no output example"
    validator = jsonschema.Draft202012Validator(rule)
    errors = sorted(validator.iter_errors(example), key=lambda error: list(error.path))
    if not errors:
        return "pass", ""
    first = errors[0]
    where = "/".join(str(part) for part in first.path) or "(root)"
    return "fail", "%s: %s" % (where, first.message)


def nulls_where_a_container_is_promised(rule, example, path: str = "") -> list:
    """The exact substitution Sarmad found, named rather than only counted."""
    found: list = []
    if not isinstance(rule, dict):
        return found
    if example is None and rule.get("type") in CONTAINER_TYPES:
        found.append("%s (null, rule says %s)" % (path or "(root)", rule.get("type")))
        return found
    if isinstance(example, dict):
        for key, child in (rule.get("properties") or {}).items():
            if key in example:
                found += nulls_where_a_container_is_promised(child, example[key], "%s/%s" % (path, key))
    elif isinstance(example, list):
        items = rule.get("items") if isinstance(rule.get("items"), dict) else {}
        for index, item in enumerate(example):
            found += nulls_where_a_container_is_promised(items, item, "%s/%d" % (path, index))
    return found


def check(rule, example) -> dict:
    """The verdict for one (rule, example) pair, with Sarmad's substitution named when it is present.

    *The null detector runs only when an example exists.* **`info.output.example` missing means the
    listing published no sample — that is `unclear`, not a null inside a sample**, and the first
    version of this function reported it as a failure, which is the same defect as a bound that
    answers because it stopped measuring the thing.
    """
    verdict, detail = validate(rule, example)
    if example is not None:
        nulls = nulls_where_a_container_is_promised(rule, example)
        if nulls:
            return {"verdict": "fail",
                    "detail": "null where the rule promises a container: %s" % ", ".join(nulls)}
    return {"verdict": verdict, "detail": detail}


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--body", action="append", default=[],
                        help='route=file.json — also check a locally pinned served body')
    args = parser.parse_args()

    local = {}
    for pair in args.body:
        route, _, filename = pair.partition("=")
        local[route] = json.loads((ROOT / filename).read_text(encoding="utf-8"))

    results = []
    for path in paid_routes():
        status, body = fetch(BASE + path)
        if status != 402:
            results.append({"route": path, "status": status, "verdict": "unclear",
                            "detail": "not a paid route on this deployment (HTTP %s)" % status})
            continue
        rule, example = rule_and_example(json.loads(body))
        record = {"route": path, "status": status}
        record.update(check(rule, example))
        if path in local:
            served = check(rule, local[path])
            record["served_body"] = served
        results.append(record)

    if args.json:
        print(json.dumps(results, indent=1, ensure_ascii=False))
    else:
        counted = {"pass": 0, "fail": 0, "unclear": 0}
        for record in results:
            counted[record["verdict"]] = counted.get(record["verdict"], 0) + 1
            print("%-9s %-44s %s" % (record["verdict"], record["route"], record["detail"][:84]))
            served = record.get("served_body")
            if served:
                print("%-9s %-44s served body: %s %s"
                      % ("", "", served["verdict"], served["detail"][:70]))
        print("\n%d routes checked: %d pass, %d fail, %d unclear"
              % (len(results), counted["pass"], counted["fail"], counted["unclear"]))
        print("The route count is printed because a rate without its denominator is two numbers "
              "wearing one sentence.")
    return 1 if any(record["verdict"] == "fail" for record in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
