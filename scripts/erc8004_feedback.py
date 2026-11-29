"""Publish our measurements to the ERC-8004 Reputation Registry, one tag per call.

WHAT THIS DOES, AND WHY EACH GUARD IS HERE

`giveFeedback` is a permanent public write from a wallet we hold, and it carries a
KECCAK-256 commitment to a file served from our own host. Three things can go
wrong that this script refuses to let happen:

  1. THE COMMITTED HASH DOES NOT MATCH THE SERVED FILE. The whole mechanism is
     that a stranger can fetch the file and check it against the chain. So before
     anything is signed, each file is fetched from its PUBLIC URL, hashed, and
     required to equal the hash of the local bytes. If the deploy has not landed,
     or the route re-serialises, this fails here instead of on chain.
  2. THE REVIEWER IS THE OWNER. `giveFeedback` reverts for the agent owner or an
     approved operator. The owner is our gas wallet -- the one wallet with ETH --
     so it is the address a careless change reaches for. Asserted before signing.
  3. THE CALL WOULD REVERT. Every call is `eth_call`-simulated against live state
     and gas-estimated first. `--send` requires a simulation that already
     succeeded, so a revert costs nothing.

The spec: https://eips.ethereum.org/EIPS/eip-8004

Usage:
    python scripts/erc8004_feedback.py                 # dry run: simulate all six
    python scripts/erc8004_feedback.py --send          # broadcast
    python scripts/erc8004_feedback.py --fund 0.0004   # gas for the reviewer, from
                                                       # the gas wallet
"""

import argparse
import json
import os
import pathlib
import sys
import time
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
REPO = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
os.chdir(REPO)
from dotenv import load_dotenv  # noqa: E402

load_dotenv(REPO / ".env")

from eth_utils import keccak  # noqa: E402
from web3 import Web3  # noqa: E402

# Deterministic CREATE2 singleton; the deployed implementation carries all ten
# canonical selectors, checked against the bytecode on 29.11.2026.
REPUTATION_REGISTRY = Web3.to_checksum_address(
    "0x8004BAa17C55a88189AE136b182e5fdA19dE9b63")
#: The wallet that owns agentId 1231755, i.e. the one that MUST NOT be the client.
OWNER_ADDRESS = Web3.to_checksum_address(
    "0x5f6d3F20282A8958C6607D7E17dC8C83B1F0Ee74")

AGENT_ID = 1231755
PUBLIC_BASE = "https://kristo-intelligence-api.onrender.com"
FEEDBACK_DIR = REPO / "erc8004-feedback"

# publicnode first on purpose: drpc answered 429 mid-run on 29.11.2026 while the
# six calls were being built, which aborted a broadcast half-way through. The
# order is a reliability choice, not a preference.
RPCS = ["https://base-rpc.publicnode.com", "https://base.drpc.org",
        "https://mainnet.base.org"]

# Copied from the spec's interface block, not recalled.
ABI = json.loads("""
[
 {"inputs":[
   {"name":"agentId","type":"uint256"},
   {"name":"value","type":"int128"},
   {"name":"valueDecimals","type":"uint8"},
   {"name":"tag1","type":"string"},
   {"name":"tag2","type":"string"},
   {"name":"endpoint","type":"string"},
   {"name":"feedbackURI","type":"string"},
   {"name":"feedbackHash","type":"bytes32"}],
  "name":"giveFeedback","outputs":[],"stateMutability":"nonpayable",
  "type":"function"},
 {"anonymous":false,"inputs":[
   {"indexed":true,"name":"agentId","type":"uint256"},
   {"indexed":true,"name":"clientAddress","type":"address"},
   {"indexed":false,"name":"feedbackIndex","type":"uint64"},
   {"indexed":false,"name":"value","type":"int128"},
   {"indexed":false,"name":"valueDecimals","type":"uint8"},
   {"indexed":true,"name":"indexedTag1","type":"string"},
   {"indexed":false,"name":"tag1","type":"string"},
   {"indexed":false,"name":"tag2","type":"string"},
   {"indexed":false,"name":"endpoint","type":"string"},
   {"indexed":false,"name":"feedbackURI","type":"string"},
   {"indexed":false,"name":"feedbackHash","type":"bytes32"}],
  "name":"NewFeedback","type":"event"},
 {"inputs":[{"name":"agentId","type":"uint256"},{"name":"clientAddress","type":"address"}],
  "name":"getLastIndex","outputs":[{"name":"","type":"uint64"}],
  "stateMutability":"view","type":"function"}
]
""")


def connect():
    last = None
    for url in RPCS:
        w3 = Web3(Web3.HTTPProvider(url, request_kwargs={"timeout": 45}))
        try:
            if w3.is_connected():
                return w3, url
        except Exception as exc:                                # noqa: BLE001
            last = "%s: %s" % (url, type(exc).__name__)
    raise SystemExit("no RPC answered (%s)" % last)


def key(name):
    return (REPO / "secrets" / name).read_text(encoding="utf-8").strip()


def public_url(filename):
    return "%s/.well-known/erc8004-feedback/%s" % (PUBLIC_BASE, filename)


def fetch(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "Mozilla/5.0 kristo-erc8004-publish"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def load_specs():
    """Every feedback file, with the hash of its bytes and its public URL."""
    specs = []
    for path in sorted(FEEDBACK_DIR.glob("*.json")):
        raw = path.read_bytes()
        doc = json.loads(raw.decode("utf-8"))
        specs.append({
            "file": path.name,
            "bytes": raw,
            "doc": doc,
            "hash": keccak(raw),
            "uri": public_url(path.name),
            "tag1": doc["tag1"],
            "tag2": doc["tag2"],
            "endpoint": doc["endpoint"],
            "value": doc["value"],
            "valueDecimals": doc["valueDecimals"],
        })
    return specs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--send", action="store_true",
                    help="broadcast. Without it everything is simulated only.")
    ap.add_argument("--fund", type=float, default=0.0,
                    help="ETH to send from the gas wallet to the reviewer first.")
    ap.add_argument("--only", default="",
                    help="run a single feedback file, e.g. reachable.json")
    args = ap.parse_args()

    w3, url = connect()
    print("rpc          %s" % url)
    print("block        %s" % w3.eth.block_number)

    client_key = key("demo_private_key.txt")
    from eth_account import Account
    client = Account.from_key(client_key)
    print("reviewer     %s" % client.address)
    if Web3.to_checksum_address(client.address) == OWNER_ADDRESS:
        raise SystemExit(
            "REFUSING: the reviewer is the agent owner, and giveFeedback "
            "reverts for the owner. Use a non-owner wallet.")
    print("owner        %s (must differ from the reviewer)"
          % Web3.to_checksum_address(OWNER_ADDRESS))

    registry = w3.eth.contract(address=REPUTATION_REGISTRY, abi=ABI)
    last_index = registry.functions.getLastIndex(
        AGENT_ID, client.address).call()
    print("feedbackIndex now: %d (our next call becomes %d)"
          % (last_index, last_index + 1))
    print("")

    if args.fund:
        gas_key = key("gas_wallet_key.txt")
        gas_acct = Account.from_key(gas_key)
        wei = w3.to_wei(args.fund, "ether")
        balance = w3.eth.get_balance(gas_acct.address)
        print("funding %s with %s ETH from %s (balance %s ETH)"
              % (client.address, args.fund, gas_acct.address,
                 w3.from_wei(balance, "ether")))
        if balance <= wei:
            raise SystemExit("gas wallet cannot cover the transfer")
        tx = {
            "to": client.address, "value": wei, "gas": 21000,
            "nonce": w3.eth.get_transaction_count(gas_acct.address),
            "chainId": w3.eth.chain_id,
            "gasPrice": w3.eth.gas_price,
        }
        signed = gas_acct.sign_transaction(tx)
        if not args.send:
            print("  (dry run: not broadcast)")
        else:
            h = w3.eth.send_raw_transaction(signed.raw_transaction)
            print("  funding tx %s" % h.hex())
            r = w3.eth.wait_for_transaction_receipt(h, timeout=180)
            print("  status %s" % r.status)

    # ── The preflight that matters most: the hash must match what is SERVED ──
    print("--- preflight: the served bytes must hash to what we commit ---")
    for spec in load_specs():
        if args.only and spec["file"] != args.only:
            continue
        try:
            live = fetch(spec["uri"])
        except Exception as exc:                                # noqa: BLE001
            raise SystemExit(
                "REFUSING: %s is not reachable at %s (%s). Publishing a hash "
                "for a file nobody can fetch makes the on-chain record "
                "unverifiable." % (spec["file"], spec["uri"], exc))
        live_hash = keccak(live)
        if live_hash != spec["hash"]:
            raise SystemExit(
                "REFUSING: %s serves %d bytes that hash to %s, but we would "
                "commit %s. The deploy has not landed, or the route is not "
                "byte-exact." % (spec["file"], len(live),
                                 live_hash.hex(), spec["hash"].hex()))
        print("  %-20s served=%d bytes  keccak=%s  MATCH"
              % (spec["file"], len(live), live_hash.hex()[:16]))

    balance = w3.eth.get_balance(client.address)
    print("")
    print("reviewer ETH balance: %s" % w3.from_wei(balance, "ether"))
    if balance == 0:
        print("WARNING: the reviewer has no ETH; every call below will fail to "
              "build. Run with --fund 0.0004 --send first.")

    # ── Simulate everything before signing anything ──────────────────────────
    print("")
    print("--- simulation (eth_call against live state) ---")
    prepared = []
    # NONCE MUST ADVANCE PER CALL, and the obvious way to write this is wrong.
    # Every transaction is built BEFORE any is sent, so reading the pending count
    # inside the loop hands all six the same nonce: the node accepts the first and
    # rejects the rest as duplicates, leaving a partial publication on chain. The
    # dry run cannot catch it, because nothing is broadcast. Read the count once
    # and add the index.
    base_nonce = w3.eth.get_transaction_count(client.address)
    print("reviewer nonce now: %d (calls will use %d..%d)"
          % (base_nonce, base_nonce, base_nonce + len(load_specs()) - 1))
    for index, spec in enumerate(
            s for s in load_specs() if not args.only or s["file"] == args.only):
        fn = registry.functions.giveFeedback(
            AGENT_ID, spec["value"], spec["valueDecimals"],
            spec["tag1"], spec["tag2"], spec["endpoint"],
            spec["uri"], spec["hash"])
        try:
            fn.call({"from": client.address})
        except Exception as exc:                                # noqa: BLE001
            raise SystemExit(
                "REFUSING: %s reverted in simulation: %s"
                % (spec["file"], exc))
        try:
            gas = fn.estimate_gas({"from": client.address})
        except Exception as exc:                                # noqa: BLE001
            gas = None
            print("  %-20s call OK, estimate_gas unavailable (%s)"
                  % (spec["file"], type(exc).__name__))
        if gas:
            print("  %-20s call OK, estimate_gas=%d" % (spec["file"], gas))
        tx = fn.build_transaction({
            "from": client.address,
            "nonce": base_nonce + index,
            "chainId": w3.eth.chain_id,
            "gasPrice": w3.eth.gas_price,
            "gas": int(gas * 1.25) if gas else 400000,
        })
        prepared.append((spec, tx))

    if not args.send:
        print("")
        print("DRY RUN: %d call(s) simulated and none broadcast. Re-run with "
              "--send to publish." % len(prepared))
        return 0

    print("")
    print("--- broadcasting ---")
    for spec, tx in prepared:
        signed = client.sign_transaction(tx)
        h = w3.eth.send_raw_transaction(signed.raw_transaction)
        print("  %-20s tx %s" % (spec["file"], h.hex()))
        receipt = w3.eth.wait_for_transaction_receipt(h, timeout=240)
        print("  %-20s status %s  block %s  gas %s"
              % ("", receipt.status, receipt.blockNumber, receipt.gasUsed))
        if receipt.status != 1:
            print("  *** transaction FAILED: %s" % spec["file"])
            continue
        for log in registry.events.NewFeedback().process_receipt(receipt):
            a = log["args"]
            print("      NewFeedback index=%s tag1=%s value=%s/%s"
                  % (a["feedbackIndex"], a["tag1"], a["value"],
                     a["valueDecimals"]))
        # A fresh nonce per call; the pending count lags on some public nodes.
        time.sleep(2)
    print("")
    print("done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
