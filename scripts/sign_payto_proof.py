"""Sign the x402 payout-proof message with the receiving wallet. OFFLINE, RUN DELIBERATELY.

Usage:
    python scripts/sign_payto_proof.py --domain kristo-intelligence-api.onrender.com --issued 2026-12-30
    python scripts/sign_payto_proof.py --domain ... --issued ... --check

WHAT THIS IS FOR. The `x402payto1` draft (x402 Payout Proofs) lets a seller state which payout
addresses are its own, in a place an attacker who only controls the HTTP response cannot change.
For a seller on shared hosting — and our host, `onrender.com`, is literally the example the spec
names for that case — the available form is the well-known file:

    https://<host>/.well-known/x402-payto.json

with the address signed by EIP-191 `personal_sign` over a FIXED five-part message (section 4 of the
draft, no trailing newline):

    x402 payout verification
    <blank>
    Domain: <domain, lowercase>
    Pay-to: <address, lowercase for 0x>
    Issued: <YYYY-MM-DD>

THE KEY STAYS OFF THE REQUEST PATH, which is the spec's own security requirement: *"the signature
comes from the payout wallet itself, not from a key on the API server… it belongs off the request
path entirely: cold storage, a hardware wallet or a multisig. Signing a proof is a one-time, offline
step, repeated only when rotating."* **So this script exists to be run here, by hand, and what ships
to production is the signature alone** — a signature is not a secret, and `--check` re-verifies it
with no key at all, which is how the test beside it works too.

WHAT IT NEVER DOES: print the key, write it anywhere, or talk to the network.
"""
from __future__ import annotations

import argparse
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

KEY_FILE = ROOT / "secrets" / "receiver_key.txt"


def payout_message(domain: str, address: str, issued: str) -> str:
    """Section 4's message, exactly. Unscoped, so there is no `Network:` line."""
    return ("x402 payout verification\n"
            "\n"
            "Domain: %s\n"
            "Pay-to: %s\n"
            "Issued: %s" % (domain.lower(), address.lower() if address.startswith("0x")
                            else address, issued))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--domain", required=True)
    parser.add_argument("--issued", required=True, help="YYYY-MM-DD (UTC)")
    parser.add_argument("--address", default=None,
                        help="defaults to the configured receiver, never typed by hand")
    parser.add_argument("--check", action="store_true",
                        help="recover the signer from an existing signature instead of signing")
    parser.add_argument("--signature", default=None,
                        help="with --check: the signature to verify")
    args = parser.parse_args()

    import config
    address = args.address or config.get_base_fee_receiver()
    message = payout_message(args.domain, address, args.issued)
    print("message (%d chars, no trailing newline):" % len(message))
    print("----8<----")
    print(message)
    print("---->8----")

    from eth_account import Account
    from eth_account.messages import encode_defunct

    if args.check:
        if not args.signature:
            print("FAIL: --check needs --signature")
            return 2
        recovered = Account.recover_message(encode_defunct(text=message),
                                            signature=args.signature)
        ok = recovered.lower() == address.lower()
        print("recovers to: %s" % recovered)
        print("expected   : %s" % address)
        print("VERDICT    : %s" % ("MATCH" if ok else "MISMATCH"))
        return 0 if ok else 1

    if not KEY_FILE.is_file():
        print("FAIL: %s is missing; refusing to sign with nothing" % KEY_FILE)
        return 2
    raw = KEY_FILE.read_text(encoding="utf-8").strip().splitlines()[0].strip()
    if not raw.startswith("0x"):
        raw = "0x" + raw
    account = Account.from_key(raw)
    if account.address.lower() != address.lower():
        print("FAIL: the key in %s controls %s, not the configured receiver %s — "
              "refusing to sign a proof for an address this key does not own"
              % (KEY_FILE.name, account.address, address))
        return 1
    signed = Account.sign_message(encode_defunct(text=message), private_key=raw)
    signature = signed.signature.hex()
    if not signature.startswith("0x"):
        signature = "0x" + signature
    print("signer (the receiving wallet): %s" % account.address)
    print("signature: %s" % signature)
    print("length   : %d hex digits after 0x (130 expected)" % (len(signature) - 2))

    # Prove it immediately, with no key: the same check a verifier runs.
    recovered = Account.recover_message(encode_defunct(text=message), signature=signature)
    print("self-check: recovers to %s -> %s"
          % (recovered, "MATCH" if recovered.lower() == address.lower() else "MISMATCH"))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
