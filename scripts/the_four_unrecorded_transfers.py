"""The four transfers an outside reviewer found that are in no row of our export.

WHY THIS EXISTS. `0xelligator` verified our pinned export's digest independently and then read the OTHER
direction: from our first row's block to now, our two receivers took 248 USDC transfers while the export
carries 224. Twenty of the difference are the gaps already recorded in `docs/LEDGER_COMPLETENESS.json`
(whose scan stopped at block 71973214); **four arrived after that block and are in no file here.**

This reads those four from the chain — who paid, to which receiver, how much — and checks each hash against
the live export, so that what is said about them afterwards is measured rather than accepted.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = r"C:\Users\AlienWare\Desktop\проекти\kristo-intelligence-6"
sys.path.insert(0, ROOT)
import config  # noqa: E402

HASHES = [
    "0x610079f50c7b371c2faac98ffc0e1b3304c6707aa391f4cb976370a5ac314b95",
    "0x80d4540f28ca1561719523f3d35aed3227d3728cba8db30ca96407d9bec4be50",
    "0xacfc83c8a1f48130e90f446b3c71f8350bc784b2d1a293525a4de19058b4de0b",
    "0xedbb3c603d14fe21b01e1b8a7bcadcf85a9adeffb77e18120f0e9d81305a1d93",
]
USDC = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
RECEIVERS = {"0xb4fcf8ef52b5dc275924aed2bae94fe6cb7fc844": "current",
             "0xd4cda900839c0f ed4374ee37ea0dbe8e4c6fd08f".replace(" ", ""): "retired"}


def rpc(method, params):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    req = urllib.request.Request(config.BASE_RPC_URL, data=body,
                                 headers={"Content-Type": "application/json",
                                          "User-Agent": "kristo-read-only"})
    with urllib.request.urlopen(req, timeout=60) as response:
        return json.loads(response.read().decode("utf-8", "replace"))


print("== the four transfers, read from Base")
for tx in HASHES:
    try:
        receipt = rpc("eth_getTransactionReceipt", [tx]).get("result") or {}
        block = int(receipt.get("blockNumber", "0x0"), 16) if receipt.get("blockNumber") else 0
        status = receipt.get("status")
        lines = []
        for log in receipt.get("logs") or []:
            if (log.get("address") or "").lower() != USDC.lower():
                continue
            topics = log.get("topics") or []
            if not topics or topics[0].lower() != TRANSFER:
                continue
            frm = "0x" + topics[1][-40:]
            to = "0x" + topics[2][-40:]
            value = int(log.get("data", "0x0"), 16) / 1e6
            lines.append((frm, to, value))
        print("  %s" % tx[:18])
        print("     block %-9s status %s  %d USDC transfer(s)" % (block, status, len(lines)))
        for frm, to, value in lines:
            print("       from %s (%s)" % (frm, "ours" if frm.lower() in RECEIVERS else "external"))
            print("         to %s (%s)   %.6f USDC" % (to, RECEIVERS.get(to.lower(), "?"), value))
    except Exception as exc:  # noqa: BLE001
        print("  %s  READ FAILED: %s" % (tx[:18], type(exc).__name__))

print("\n== are they in the live export at all?")
try:
    with urllib.request.urlopen(urllib.request.Request(
            "https://kristo-intelligence-api.onrender.com/api/v1/settlements/export",
            headers={"User-Agent": "kristo-read-only"}), timeout=60) as r:
        rows = json.loads(r.read().decode())["rows"]
except urllib.error.HTTPError as exc:
    rows = json.loads(exc.read().decode()).get("rows", [])
have = {row["tx_hash"].lower() for row in rows}
print("   export rows: %d" % len(rows))
for tx in HASHES:
    print("   %s  in export: %s" % (tx[:18], tx.lower() in have))
print("\n== and in the tracked completeness record?")
record = json.load(open(os.path.join(ROOT, "docs", "LEDGER_COMPLETENESS.json"), encoding="utf-8"))
gap_hashes = {g["tx_hash"].lower() for g in record.get("gaps") or []}
print("   gaps recorded there: %d" % len(gap_hashes))
for tx in HASHES:
    print("   %s  in the completeness gaps: %s" % (tx[:18], tx.lower() in gap_hashes))
print("   that scan's range: blocks %s (stopped at 71973214)"
      % (record.get("method", {}).get("chain", "?")[-40:]))
