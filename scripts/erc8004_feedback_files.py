"""Generate the ERC-8004 off-chain feedback files, deterministically.

WHY THESE ARE GENERATED AND NOT HAND-WRITTEN
The on-chain `giveFeedback` call carries the KECCAK-256 of the file it points at.
That hash is a commitment: if the served bytes ever differ by one character from
the bytes that were hashed, the feedback becomes unverifiable and the on-chain
record silently stops meaning anything. A hand-edited file is one trailing
newline away from that. So the files are produced by this script, the script is
deterministic (no clock, no network, no randomness), and a test asserts that the
files in the repository are exactly what it produces.

WHAT IS IN THEM
The spec's REQUIRED fields, plus two of our own that the spec permits:

  * `reviewerDisclosure` -- states plainly that the `clientAddress` is a wallet
    the OPERATOR controls. The ERC's own security section warns that Sybil
    feedback is possible and that the mitigation is filtering by reviewer. A
    self-assessment is only legitimate if it says that it is one. This is the
    field that makes it legitimate rather than merely legal.
  * `howToRerun` -- the commands that reproduce the number, so a reader is not
    asked to believe anything.

Usage:
    python scripts/erc8004_feedback_files.py            # report only
    python scripts/erc8004_feedback_files.py --write    # write the files
"""

import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "erc8004-feedback")

# --- the fixed facts of this publication ------------------------------------
# These are constants rather than reads so the output is byte-stable. Every one
# of them is stated again inside each file, so a reader can check them.
AGENT_REGISTRY = "eip155:8453:0x8004A169FB4a3325136EB29fA0ceB6D2e539a432"
AGENT_ID = 1231755
#: A throwaway wallet the operator controls and uses as a test client. NOT the
#: agent owner: `giveFeedback` reverts for the owner or an approved operator, and
#: the owner wallet here is the gas wallet that minted the identity.
CLIENT_ADDRESS = "eip155:8453:0xE50c5212e8211639C49276dA190E248B83935763"
OWNER_ADDRESS = "0x5f6d3F20282A8958C6607D7E17dC8C83B1F0Ee74"
CREATED_AT = "2026-11-29T11:40:00Z"

DISCLOSURE = {
    "relationship": "operator",
    "statement": (
        "The clientAddress above is a wallet controlled by the OPERATOR of this "
        "agent -- the same entity that owns agentId 1231755. This is a "
        "SELF-ASSESSMENT, not independent third-party feedback, and it should be "
        "read and filtered as one. The ERC-8004 security section warns that Sybil "
        "feedback is possible and that the mitigation is filtering by reviewer; "
        "this field exists so that filter has something to act on."
    ),
    "ownerAddress": OWNER_ADDRESS,
    "whyPublishAnyway": (
        "Because every value here can be re-run by a third party from the "
        "commands in howToRerun. A self-assessment that a stranger can reproduce "
        "is a different object from one they cannot."
    ),
    "readTheTagsWith": (
        "tag1 names the measurement; tag2 disambiguates where a measurement has "
        "more than one honest definition (see the revenues file)."
    ),
}

#: (tag1, tag2, value, valueDecimals, endpoint, human value, measurement block)
SPECS = [
    {
        "file": "reachable.json",
        "tag1": "reachable",
        "tag2": "",
        "value": 1,
        "valueDecimals": 0,
        "endpoint": "https://kristo-intelligence-api.onrender.com/health",
        "measurement": {
            "humanValue": "true",
            "definition": "The declared endpoint answered HTTP 200 on every "
                          "attempt in the measurement window.",
            "observed": {"attempts": 7, "http_200": 7, "window": CREATED_AT},
        },
        "howToRerun": [
            "curl -s -o /dev/null -w '%{http_code}\\n' "
            "https://kristo-intelligence-api.onrender.com/health",
        ],
    },
    {
        "file": "ownerVerified.json",
        "tag1": "ownerVerified",
        "tag2": "",
        "value": 1,
        "valueDecimals": 0,
        "endpoint": "https://kristo-intelligence-api.onrender.com/"
                    ".well-known/agent-registration.json",
        "measurement": {
            "humanValue": "true",
            "definition": (
                "The spec's optional endpoint-domain verification: the endpoint "
                "domain serves a registration file whose `registrations` entry "
                "names this agentId and this registry. Checked, not asserted."
            ),
            "observed": {"agentId": AGENT_ID, "agentRegistry": AGENT_REGISTRY},
        },
        "howToRerun": [
            "curl -s https://kristo-intelligence-api.onrender.com/"
            ".well-known/agent-registration.json",
            "# the registrations[0] entry must name agentId 1231755 and the "
            "registry above",
        ],
    },
    {
        "file": "uptime.json",
        "tag1": "uptime",
        "tag2": "",
        "value": 10000,
        "valueDecimals": 2,
        "endpoint": "https://kristo-intelligence-api.onrender.com/validation",
        "measurement": {
            "humanValue": "100.00%",
            "definition": "Days the service answered its own health check, over a "
                          "DATED window. This is not a live counter.",
            "observed": {"days_green": 23, "days_total": 23,
                         "window_from": "2026-09-27", "window_to": "2026-10-19"},
            "limitation": (
                "The window ends 2026-10-19, which is six weeks before this "
                "feedback was published. It is the most recent dated window this "
                "service has published, and it is stated here rather than "
                "refreshed with a number nobody measured. A reader who wants a "
                "current uptime should treat this tag as a historical floor."
            ),
        },
        "howToRerun": [
            "curl -s -H 'Accept: application/json' "
            "https://kristo-intelligence-api.onrender.com/validation",
            "# read .uptime.days_green / .days_total / .measured_to",
        ],
    },
    {
        "file": "successRate.json",
        "tag1": "successRate",
        "tag2": "",
        "value": 9461,
        "valueDecimals": 2,
        "endpoint": "https://kristo-intelligence-api.onrender.com/"
                    "api/v1/settlements/export",
        "measurement": {
            "humanValue": "94.61%",
            "definition": "Settlements that produced a delivered response, over "
                          "all settlements, from this service's own pinned "
                          "settlement export.",
            "observed": {"settled": 167, "delivered": 158, "gap": 9},
            "limitation": (
                "The denominator is OUR ledger, and the export carries a digest "
                "so the same rows can be recomputed. A settlement that never "
                "reached the delivered state is counted against us here, which "
                "is why this number is below 100."
            ),
        },
        "howToRerun": [
            "curl -s https://kristo-intelligence-api.onrender.com/"
            "api/v1/settlements/export",
            "# counts.settled, counts.delivered, and digest.rows_sha256 to "
            "verify the rows were not edited",
        ],
    },
    {
        "file": "responseTime.json",
        "tag1": "responseTime",
        "tag2": "",
        "value": 720,
        "valueDecimals": 0,
        "endpoint": "https://kristo-intelligence-api.onrender.com/health",
        "measurement": {
            "humanValue": "720 ms",
            "definition": "Median wall-clock time to answer the health endpoint, "
                          "measured from one client.",
            "observed": {"samples": 7, "median_ms": 720,
                         "min_ms": 334, "max_ms": 877, "window": CREATED_AT},
            "limitation": (
                "Measured from a single client on a consumer connection, against "
                "the free health endpoint. It is not a p50 over production paid "
                "traffic, and it includes network distance to the host."
            ),
        },
        "howToRerun": [
            "for i in 1 2 3 4 5 6 7; do curl -s -o /dev/null "
            "-w '%{time_total}\\n' "
            "https://kristo-intelligence-api.onrender.com/health; done",
        ],
    },
    {
        "file": "revenues.json",
        "tag1": "revenues",
        "tag2": "external",
        "value": 51000,
        "valueDecimals": 6,
        "endpoint": "https://kristo-intelligence-api.onrender.com/"
                    "api/v1/settlement-classes",
        "measurement": {
            "humanValue": "0.051 USDC",
            "definition": (
                "Cumulative USDC from payers this service holds NO evidence "
                "against -- the class it calls `external`. Deliberately the "
                "smallest of the three honest totals."
            ),
            "observed": {
                "external_usdc": 0.051,
                "external_settlements": 11,
                "external_distinct_payers": 9,
                "own_key_usdc": 2.25,
                "canary_usdc": 0.08,
                "sampler_usdc": 0.077,
                "third_party_usdc": 0.208,
                "all_usdc": 2.458,
            },
            "limitation": (
                "tag2=`external` is load-bearing. The larger figures above are "
                "payments this service made to itself, a verifier's probe, and "
                "crawl infrastructure -- all real settlements on chain, none of "
                "them demand. Publishing only the all-in total would be the "
                "flattering number and the wrong one. The classifier reads "
                "on-chain behaviour rather than a self-report, and the whole "
                "method is published."
            ),
        },
        "howToRerun": [
            "curl -s https://kristo-intelligence-api.onrender.com/"
            "api/v1/settlement-classes",
            "# read classes[].class == 'external' -> usdc and settlements",
        ],
    },
]


def build(spec):
    """The exact document for one feedback, as bytes."""
    doc = {
        "agentRegistry": AGENT_REGISTRY,
        "agentId": AGENT_ID,
        "clientAddress": CLIENT_ADDRESS,
        "createdAt": CREATED_AT,
        "value": spec["value"],
        "valueDecimals": spec["valueDecimals"],
        # The three optional fields the spec names.
        "tag1": spec["tag1"],
        "tag2": spec["tag2"],
        "endpoint": spec["endpoint"],
        # Our own, permitted by "Other fields ... MAY".
        "reviewerDisclosure": DISCLOSURE,
        "measurement": spec["measurement"],
        "howToRerun": spec["howToRerun"],
    }
    text = json.dumps(doc, indent=2, ensure_ascii=False, sort_keys=False) + "\n"
    return text.encode("utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()

    if args.write:
        os.makedirs(OUT_DIR, exist_ok=True)

    for spec in SPECS:
        data = build(spec)
        path = os.path.join(OUT_DIR, spec["file"])
        existing = None
        if os.path.isfile(path):
            with open(path, "rb") as fh:
                existing = fh.read()
        state = ("unchanged" if existing == data else
                 "NEW" if existing is None else "CHANGED")
        print("%-22s %6d bytes  %s" % (spec["file"], len(data), state))
        if args.write and existing != data:
            with open(path, "wb") as fh:
                fh.write(data)
    if args.write:
        print("\nwritten to %s" % OUT_DIR)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
