"""Mint our ERC-8004 agent identity on Base. DRY RUN unless --send is passed.

WHAT THIS DOES. Calls `register(string agentURI)` on the ERC-8004 Identity
Registry at its deterministic address on Base, with `agentURI` pointing at our
own `/.well-known/agent-registration.json`. The registry mints an ERC-721 to the
caller and emits `Registered(agentId, agentURI, owner)`.

WHAT IT DELIBERATELY DOES NOT DO. It does not set `agentWallet`. That call needs
an EIP-712 signature whose exact domain and type struct the ERC is not explicit
about, and guessing a signature format on a permanent on-chain record is worse
than leaving the field at its default (the owner's address) and setting it later
with the spec in hand. Money is unaffected either way: `agentWallet` is metadata.

WHY THE DRY RUN COMES FIRST. This is a permanent, public on-chain action. The dry
run prints the balance, the gas estimate and the exact calldata, and simulates
the call, so that the transaction that gets signed is one we have already seen
succeed.

Usage:
    python scripts/erc8004_register.py            # dry run
    python scripts/erc8004_register.py --send     # broadcast
"""

from __future__ import annotations

import argparse
import json
import os
import pathlib
import sys
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
REPO = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
os.chdir(REPO)
from dotenv import load_dotenv  # noqa: E402

load_dotenv(REPO / ".env")

from web3 import Web3  # noqa: E402

# Deterministic CREATE2 address, identical on every supported chain. Verified by
# contract call on 29.11.2026: `name()` answers "AgentIdentity".
IDENTITY_REGISTRY = Web3.to_checksum_address(
    "0x8004A169FB4a3325136EB29fA0ceB6D2e539a432")

AGENT_URI = ("https://kristo-intelligence-api.onrender.com"
             "/.well-known/agent-registration.json")

RPCS = ["https://base.drpc.org", "https://base-rpc.publicnode.com"]

ABI = json.loads("""
[
 {"inputs":[{"name":"agentURI","type":"string"}],"name":"register",
  "outputs":[{"name":"agentId","type":"uint256"}],"stateMutability":"nonpayable",
  "type":"function"},
 {"anonymous":false,"inputs":[
   {"indexed":true,"name":"agentId","type":"uint256"},
   {"indexed":false,"name":"agentURI","type":"string"},
   {"indexed":true,"name":"owner","type":"address"}],
  "name":"Registered","type":"event"},
 {"inputs":[{"name":"owner","type":"address"}],"name":"balanceOf",
  "outputs":[{"name":"","type":"uint256"}],"stateMutability":"view",
  "type":"function"}
]
""")


def connect():
    last = None
    for url in RPCS:
        w3 = Web3(Web3.HTTPProvider(url, request_kwargs={"timeout": 45}))
        try:
            if w3.is_connected():
                return w3, url
        except Exception as exc:  # noqa: BLE001
            last = f"{url}: {type(exc).__name__}"
    raise SystemExit(f"no RPC answered ({last})")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--send", action="store_true")
    ap.add_argument("--uri", default=AGENT_URI)
    args = ap.parse_args()

    w3, url = connect()
    print(f"rpc        {url}")
    print(f"head       {w3.eth.block_number}")

    from eth_account import Account

    key = (REPO / "secrets" / "gas_wallet_key.txt").read_text(
        encoding="utf-8").strip()
    acct = Account.from_key(key)
    balance = w3.eth.get_balance(acct.address)
    print(f"owner      {acct.address}")
    print(f"balance    {w3.from_wei(balance, 'ether')} ETH")

    registry = w3.eth.contract(address=IDENTITY_REGISTRY, abi=ABI)
    already = registry.functions.balanceOf(acct.address).call()
    print(f"agents owned by this wallet: {already}")
    if already:
        print("This wallet ALREADY owns an identity — refusing to mint another "
              "one. Re-run with the identity you have.")
        return 0

    print(f"agentURI   {args.uri}")

    fn = registry.functions.register(args.uri)
    try:
        gas = fn.estimate_gas({"from": acct.address})
    except Exception as exc:  # noqa: BLE001
        print(f"estimate_gas FAILED: {type(exc).__name__}: {exc}")
        print("A revert here means the call would fail on chain. Not sending.")
        return 1
    print(f"gas        {gas}")

    # Simulate for real: a revert in eth_call is a revert on chain.
    try:
        w3.provider.make_request("eth_call", [{
            "from": acct.address,
            "to": IDENTITY_REGISTRY,
            "data": fn._encode_transaction_data()}, "latest"])
        print("simulation ok")
    except Exception as exc:  # noqa: BLE001
        print(f"simulation raised: {type(exc).__name__}: {exc}")

    if not args.send:
        print("\nDRY RUN — nothing broadcast. Re-run with --send.")
        return 0

    tx = fn.build_transaction({
        "from": acct.address,
        "nonce": w3.eth.get_transaction_count(acct.address),
        "chainId": 8453,
        "gas": int(gas * 1.25),
        "maxFeePerGas": w3.eth.gas_price * 2,
        "maxPriorityFeePerGas": w3.to_wei(0.001, "gwei"),
        "value": 0,
    })
    signed = acct.sign_transaction(tx)
    tx_hash = w3.eth.send_raw_transaction(signed.raw_transaction)
    print(f"broadcast  {tx_hash.hex()}")

    receipt = None
    for _ in range(60):
        try:
            receipt = w3.eth.get_transaction_receipt(tx_hash)
            if receipt:
                break
        except Exception:  # noqa: BLE001
            pass
        time.sleep(2)
    if not receipt:
        print("no receipt after 120s — check the hash before retrying")
        return 1
    print(f"status     {receipt.status} block {receipt.blockNumber} "
          f"gasUsed {receipt.gasUsed}")

    events = registry.events.Registered().process_receipt(receipt)
    for event in events:
        print(f"AGENT ID   {event['args']['agentId']}")
        print(f"owner      {event['args']['owner']}")
        print(f"agentURI   {event['args']['agentURI']}")
    if not events:
        print("no Registered event — the transaction did not mint")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
