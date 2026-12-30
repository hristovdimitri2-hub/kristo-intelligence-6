"""Verify the LIVE payout proof: fetch it, rebuild the signed text, recover the signer.

    python scripts/verify_payto_proof.py [host]

WHY A SCRIPT AND NOT ONLY A TEST. The test verifies what the app serves in-process. This verifies what
a stranger gets over the network, from the bytes the endpoint actually returns, with no key and no
access to this repository — which is exactly what a verifier in the draft does. *A proof that verifies
locally and not from outside is a proof nobody else can use.*
"""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request

if len(sys.argv) > 1:
    HOST = sys.argv[1]
else:
    HOST = "kristo-intelligence-api.onrender.com"
URL = "https://%s/.well-known/x402-payto.json" % HOST


def payout_message(domain: str, address: str, issued: str) -> str:
    return ("x402 payout verification\n"
            "\n"
            "Domain: %s\n"
            "Pay-to: %s\n"
            "Issued: %s" % (domain.lower(),
                            address.lower() if address.startswith("0x") else address,
                            issued))


def main() -> int:
    req = urllib.request.Request(URL, headers={"User-Agent": "kristo-read-only-verifier"})
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            status, raw = resp.status, resp.read()
    except urllib.error.HTTPError as exc:
        print("HTTP %s from %s" % (exc.code, URL))
        if exc.code == 402:
            print("FATAL: the proof file is behind the paywall. A verifier reads 402 as "
                  "'no proof published', which is the outcome that makes a rewritten payTo "
                  "look honest.")
        return 1

    print("GET %s -> %s, %d bytes" % (URL, status, len(raw)))
    doc = json.loads(raw.decode("utf-8", "replace"))
    print("version: %s   domain: %s" % (doc.get("version"), doc.get("domain")))
    if doc.get("domain") != HOST:
        print("FAIL: domain %r does not equal the host it was served from (%r) — the draft "
              "calls that malformed" % (doc.get("domain"), HOST))
        return 1
    entries = doc.get("payTo") or []
    print("entries: %d" % len(entries))
    from eth_account import Account
    from eth_account.messages import encode_defunct
    rc = 0
    for entry in entries:
        if isinstance(entry, str):
            print("  %s (unsigned)" % entry)
            continue
        message = payout_message(doc["domain"], entry["address"], entry["issued"])
        recovered = Account.recover_message(encode_defunct(text=message),
                                            signature=entry["signature"])
        ok = recovered.lower() == entry["address"].lower()
        print("  address %s  issued %s" % (entry["address"], entry.get("issued")))
        print("    signature recovers to %s -> %s" % (recovered, "MATCH" if ok else "MISMATCH"))
        rc = 0 if ok else 1
    print("")
    print("LIMIT: this proves the address is the one the host signs for. It does not prove the "
          "host is honest, and the file is only as strong as the web server that serves it — the "
          "draft grades it site_signed, below dns_signed.")
    return rc


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
