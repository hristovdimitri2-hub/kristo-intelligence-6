"""Point the scanner at a PAYER instead of a payee: is our "external customer" a customer?

WHY THIS EXISTS, AND IT WAS FOUND BY MEASURING A COMPETITOR. Sipiteno published their own
numbers honestly — "outside paying customers so far = 0" — so the scanner was pointed at their
`payTo` to give them an independent count. It returned **41 settlements from 5 payers**, and
**one of those five is a wallet our own ledger counts as a genuine external customer of ours**:

    0x171d8021b98c53dcbb3c9c30cbbbeb1b01850fca   16 settlements   0.258 USDC   -> Sipiteno
    0x171d8021b98c53dcbb3c9c30cbbbeb1b01850fca    6 settlements   0.125 USDC   -> us

**It pays Sipiteno more than twice as often as it pays us.** So `external` — the class our
dashboard gives everything that is not us, not a crawler and not a canary — **does not mean
"customer". It means "a wallet we could not explain".** A wallet that pays many sellers is a
sampler, a verifier or an agent exploring the market; a wallet that comes back to one seller is
a customer. **The difference is only visible from the payer's side.**

So this scans a SENDER: every USDC transfer the wallet sent in the window, to how many distinct
receivers, over what span. The `endpoint-demand` scanner filters on the recipient (topics[2]);
this filters on the sender (topics[1]) and reads the receiver out of topics[2].

WHAT IT CANNOT SAY, exactly as with the other direction: whether the wallet is a person, an
agent, a firm or a script. A transfer carries an address, not an identity.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "scripts"))

from build_endpoint_demand import (  # noqa: E402
    CHUNK_BLOCKS, MIN_CHUNK_BLOCKS, RETRYABLE_STATUS, TRANSFER_TOPIC,
    MAX_RETRIES_PER_CHUNK, MAX_CONSECUTIVE_FAILURES, BASE_BLOCK_SECONDS,
)

#: USDC has six decimals, and the divisor is written here rather than imported because
#: `build_endpoint_demand` keeps it inline in the amount conversion. **The earlier version of
#: this import named `USDC_DECIMALS`, which does not exist** — an ImportError that says the
#: name is missing and not that the divisor was guessed.
USDC_DECIMALS = 6


def scan_sent(sender, from_block, to_block, rpc_url, usdc_address):
    """Every USDC transfer FROM `sender`. Returns (rows, failures, unreadable)."""
    from web3 import Web3

    w3 = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={"timeout": 30}))
    padded = "0x" + sender.lower().replace("0x", "").rjust(64, "0")
    rows, failures, consecutive, unreadable = [], 0, 0, 0
    width = CHUNK_BLOCKS
    block = from_block
    while block <= to_block:
        logs = None
        pause = 2.0
        retries = 0
        while True:
            end = min(block + width - 1, to_block)
            try:
                # topics[1] is `from`; topics[2] is `to` and is left wild.
                logs = w3.eth.get_logs({
                    "fromBlock": block, "toBlock": end,
                    "address": w3.to_checksum_address(usdc_address),
                    "topics": [TRANSFER_TOPIC, padded, None],
                })
                consecutive = 0
                break
            except Exception as exc:                               # noqa: BLE001
                status = getattr(getattr(exc, "response", None), "status_code", None)
                if status in RETRYABLE_STATUS and retries < MAX_RETRIES_PER_CHUNK:
                    retries += 1
                    import time
                    time.sleep(pause)
                    pause *= 2
                    continue
                if width > MIN_CHUNK_BLOCKS:
                    width = max(MIN_CHUNK_BLOCKS, width // 2)
                    continue
                failures += 1
                consecutive += 1
                break
        if logs is None:
            if consecutive >= MAX_CONSECUTIVE_FAILURES:
                break
            block = end + 1
            continue
        for entry in logs:
            try:
                rows.append({
                    "tx": entry["transactionHash"].hex(),
                    "block": int(entry["blockNumber"]),
                    "receiver": "0x" + entry["topics"][2].hex()[-40:],
                    "amount": int.from_bytes(bytes(entry["data"]), "big")
                    / float(10 ** USDC_DECIMALS),
                })
            except Exception:                                      # noqa: BLE001
                unreadable += 1
        block = end + 1
    return rows, failures, unreadable


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sender", required=True)
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--rpc", default=os.getenv("BASE_RPC_URL", ""))
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if not args.rpc:
        print("no RPC: pass --rpc or set BASE_RPC_URL")
        return 2

    from web3 import Web3
    w3 = Web3(Web3.HTTPProvider(args.rpc, request_kwargs={"timeout": 30}))
    tip = int(w3.eth.block_number)
    span = int(args.days * 86400 / BASE_BLOCK_SECONDS)
    frm = max(0, tip - span)
    print("scanning %d..%d (%d chunks) for what %s PAID OUT"
          % (frm, tip, (tip - frm) // CHUNK_BLOCKS + 1, args.sender))

    rows, failures, unreadable = scan_sent(args.sender, frm, tip, args.rpc,
                                           "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913")
    receivers = Counter(r["receiver"].lower() for r in rows)
    total = sum(r["amount"] for r in rows)
    print()
    print("  transfers sent   %d" % len(rows))
    print("  DISTINCT PAYEES  %d" % len(receivers))
    print("  total            %.6f USDC" % total)
    print("  failures %d  unreadable %d" % (failures, unreadable))
    print()
    print("  the payees, most paid first:")
    for receiver, count in receivers.most_common(15):
        paid = sum(r["amount"] for r in rows if r["receiver"].lower() == receiver)
        print("    %s  %3d transfer(s)  %10.6f USDC" % (receiver, count, paid))

    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
            json.dump({
                "sender": args.sender, "days": args.days,
                "window": {"block_from": frm, "block_to": tip,
                           "requested_days": args.days},
                "totals": {"transfers": len(rows), "distinct_payees": len(receivers),
                           "usdc": round(total, 6)},
                "payees": [{"payee": k, "transfers": v,
                            "usdc": round(sum(r["amount"] for r in rows
                                              if r["receiver"].lower() == k), 6)}
                           for k, v in receivers.most_common()],
                "transfers": rows,
                "coverage": {"chunk_blocks": CHUNK_BLOCKS, "failed_chunks": failures,
                             "unreadable_rows": unreadable,
                             "complete": failures == 0 and unreadable == 0},
                "cannot_say": [
                    "whether the payer is a person, an agent, a firm or a script — a transfer "
                    "carries an address, not an identity",
                    "which of those payees are the wallet's own addresses, so a self-transfer "
                    "cannot be told from a purchase",
                ],
                "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            }, handle, indent=2)
            handle.write("\n")
        print("\nwrote %s" % args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
