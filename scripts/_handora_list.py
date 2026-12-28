"""List one of our x402 endpoints on Handora — free, and the claim step is what proves the host.

WHY THIS EXISTS. On 19.12.2026 a stranger opened issue #15 on our repository inviting us to list on
`gethandora.com`, and every link in that invitation returned 404 -- *because it needed `www`* -- so the
invitation could not be acted on and we said so. They answered within the hour with the working
addresses, the shape of the claim file, and confirmation that listing costs nothing and needs no
signature.

That makes this the cheapest distribution this project has ever been offered: **a live x402
marketplace with a search engine, no fee, no custody, and buyers paying our own `payTo`.** So the
listing is made rather than described.

WHAT IT DOES, in two requests and no credentials:
  1. `POST /sell/x402` with the endpoint, its name, its description and one example input;
  2. prints the `listing_id` and the `claim_token` the host must serve at
     `/.well-known/a2a-marketplace-claim.txt`, and -- with `--verify` -- calls
     `POST /sell/x402/<listing_id>/verify` once that file is served.

READ-ONLY IN THE WAY THAT MATTERS: it spends nothing, signs nothing, and sends no wallet. The only
thing it changes is a public listing of a public endpoint.

    python scripts/_handora_list.py --show
    python scripts/_handora_list.py --endpoint /api/v1/verify-seller --name "..." --description "..."
    python scripts/_handora_list.py --verify <listing_id>
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

#: THE RECEIVER IS READ FROM CONFIG, NEVER TYPED. *The canonical EIP-55 checksum differs from the
#: obvious spelling in three characters, and the guard that catches it
#: (`tests/test_every_published_address_is_checksummed.py`) caught this file on its first full run --
#: which is the second time this month that typing an address by hand was the defect rather than the
#: logic around it.*
try:
    from config import get_base_fee_receiver
    DEFAULT_RECEIVER = get_base_fee_receiver()
except Exception:                                                           # noqa: BLE001
    DEFAULT_RECEIVER = ""

BASE = "https://www.gethandora.com"
HOST = "https://kristo-intelligence-api.onrender.com"


def call(path: str, body: dict | None = None, method: str = "GET"):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    request = urllib.request.Request(BASE + path, data=data, method=method, headers={
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "kristo-intelligence-6/handora-listing",
    })
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            raw = response.read(200000).decode("utf-8", "replace")
            return response.status, (json.loads(raw) if raw.strip().startswith(("{", "[")) else raw)
    except urllib.error.HTTPError as exc:
        raw = exc.read(200000).decode("utf-8", "replace")
        try:
            return exc.code, json.loads(raw)
        except Exception:                                                   # noqa: BLE001
            return exc.code, raw[:400]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--endpoint", default="/api/v1/verify-seller")
    ap.add_argument("--name", default="Kristo x402 seller audit")
    ap.add_argument("--description", default=(
        "Verify an x402 seller before you pay it: incoming USDC transfers for any Base address you "
        "name, with distinct paying addresses, repeat-payer concentration, treasury-sized flows "
        "separated out, and the read's own coverage stated. Every figure is marked as a total or a "
        "floor, so a partly-read window cannot look like a complete count."))
    ap.add_argument("--example-receiver", default=DEFAULT_RECEIVER,
                    help="an address the example input names; defaults to our own receiver, read "
                         "from config rather than typed")
    ap.add_argument("--verify", metavar="LISTING_ID", help="call verify for a listing id")
    args = ap.parse_args()

    if args.verify:
        status, answer = call("/sell/x402/%s/verify" % args.verify, {}, "POST")
        print("POST /sell/x402/%s/verify -> %s" % (args.verify, status))
        print(json.dumps(answer, indent=1)[:2000] if not isinstance(answer, str) else answer)
        return 0

    body = {
        "endpoint_url": HOST + args.endpoint,
        "name": args.name,
        "description": args.description,
    }
    if args.example_receiver:
        body["example_input"] = {"receiver": args.example_receiver}
    print("POST /sell/x402")
    print(json.dumps(body, indent=1))
    status, answer = call("/sell/x402", body, "POST")
    print("-> %s" % status)
    print(json.dumps(answer, indent=1)[:3000] if not isinstance(answer, str) else answer)
    if isinstance(answer, dict):
        listing = answer.get("listing_id") or answer.get("id")
        token = answer.get("claim_token") or answer.get("token")
        if listing:
            print()
            print("listing_id:  %s" % listing)
        if token:
            print("claim_token: %s" % token)
            print("serve it at: %s/.well-known/a2a-marketplace-claim.txt" % HOST)
            print("then:        python scripts/_handora_list.py --verify %s" % listing)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
