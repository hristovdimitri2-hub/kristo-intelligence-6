"""The buyer's wallet: what is in it, and can it pay?

No payment is made by this script. It only reads balances.
"""
import json
import pathlib
import sys
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from eth_account import Account

ROOT = pathlib.Path(__file__).resolve().parents[1]
key = (ROOT / "secrets" / "demo_private_key.txt").read_text().strip()
acct = Account.from_key(key)
print("buyer wallet :", acct.address)

BASES = ["https://mainnet.base.org", "https://base.llamarpc.com",
         "https://base-rpc.publicnode.com"]
USDC = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"


def rpc(url, method, params):
    req = urllib.request.Request(
        url, data=json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "kristo-buyer-check"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r).get("result")


for url in BASES:
    try:
        eth = rpc(url, "eth_getBalance", [acct.address, "latest"])
        data = "0x70a08231" + acct.address[2:].rjust(64, "0")
        usdc = rpc(url, "eth_call", [{"to": USDC, "data": data}, "latest"])
        blk = rpc(url, "eth_blockNumber", [])
        print(f"{url}")
        print(f"   ETH  : {int(eth,16)/1e18:.8f}")
        print(f"   USDC : {int(usdc,16)/1e6:.6f}")
        print(f"   block: {int(blk,16)}")
        break
    except Exception as e:
        print(f"{url} ERR {type(e).__name__}: {e}")
