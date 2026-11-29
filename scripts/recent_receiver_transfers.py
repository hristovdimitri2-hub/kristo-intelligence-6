# -*- coding: utf-8 -*-
"""Recent USDC transfers into our receiver, from the chain, by block range.

Proves whether a paid call settled even when the client never saw a response.

A NOTE ON WHAT THIS SCRIPT GOT WRONG, because its output has been quoted. A
JSON-RPC **error** arrives as a perfectly good HTTP 200 carrying `{"error": …}`
and no `result`, which is not an exception — so the first version of this file
read it as `.get("result") or []` and printed "0 transfers". On 29.11 that is
exactly what happened: a public node refused a 3,000,000-block range, and the
script reported an empty seven days as a measured fact. An RPC refusal and an
absence of transfers are different findings, and a scanner whose whole job is to
prove a negative must never confuse them, so `rpc()` now skips an endpoint that
answers with an error and calls it a failure when none of them answers at all.
"""
import json
import sys
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ENDPOINTS = ["https://mainnet.base.org", "https://base-rpc.publicnode.com",
             "https://base.drpc.org", "https://1rpc.io/base"]
UA = "Mozilla/5.0 (compatible; kristo-measurement/1.0)"
USDC = "0x833589fcd6edb6e08f4c7c32d4f71b54bda02913"
TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
PAYTO = "0x000000000000000000000000" + "b4fcf8ef52b5dc275924aed2bae94fe6cb7fc844"
# Every public endpoint caps eth_getLogs, and the caps differ (one refuses more
# than 50,000 blocks, another more than 50). Scanning in small chunks is the only
# shape that works against all of them.
CHUNK = 49_000


def rpc(method, params):
    """Return `result`, or raise. An error payload is a refusal, not an answer."""
    refusals = []
    for endpoint in ENDPOINTS:
        body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method,
                           "params": params}).encode()
        request = urllib.request.Request(
            endpoint, data=body,
            headers={"Content-Type": "application/json", "User-Agent": UA})
        try:
            with urllib.request.urlopen(request, timeout=40) as response:
                payload = json.load(response)
        except Exception as exc:                              # noqa: BLE001
            refusals.append("%s: %s" % (endpoint, exc))
            continue
        if "result" in payload:
            return payload["result"]
        refusals.append("%s: %s" % (endpoint, payload.get("error")))
    raise SystemExit("no Base RPC answered a result — refusing to report an "
                     "empty scan from a refused one:\n  " + "\n  ".join(refusals))


def transfers_between(lo, hi):
    logs = rpc("eth_getLogs", [{
        "fromBlock": hex(lo), "toBlock": hex(hi),
        "address": USDC, "topics": [TRANSFER, None, PAYTO]}])
    return [{"block": int(log["blockNumber"], 16),
             "amount": int(log["data"], 16) / 1e6,
             "from": "0x" + log["topics"][1][-40:],
             "tx": log["transactionHash"]} for log in logs]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    head = int(rpc("eth_blockNumber", []), 16)
    span = int(argv[0]) if argv else CHUNK
    floor = head - span
    found = []
    start = head
    while start > floor:
        lo = max(floor, start - CHUNK)
        found.extend(transfers_between(lo, start))
        start = lo

    print(f"blocks {head - span}..{head}  ({span} blocks, "
          f"{span / 432000:.2f} days)")
    print(f"USDC transfers into {PAYTO[-40:]}: {len(found)}")
    import datetime
    for entry in sorted(found, key=lambda item: -item["block"]):
        when = rpc("eth_getBlockByNumber", [hex(entry["block"]), False]) or {}
        ts = int(when.get("timestamp") or "0x0", 16)
        stamp = datetime.datetime.utcfromtimestamp(ts).strftime(
            "%Y-%m-%d %H:%M:%SZ")
        print(f"  {stamp}  block {entry['block']}  "
              f"${entry['amount']:.6f}  from {entry['from']}  tx {entry['tx']}")
    return found


if __name__ == "__main__":
    main()

