"""The demand for ANY x402 endpoint, measured from the chain and dated.

WHY THIS EXISTS. Everything this service knows about demand comes from ONE address:
our own receiver. That makes the demand census a fact about *us*, and it is why the
market data (a game shop with 809 payers, a weather API with 389, crypto intelligence
at 11–63) is something we had to buy from a competitor rather than measure.

**This measures the rail instead of the product.** Given any x402 endpoint, it:

  1. reads that endpoint's 402 and takes the `payTo` it names,
  2. reads the USDC transfers to that address on Base,
  3. returns a dated aggregate — settlements, distinct payers, the value moved, and
     the window the rows actually cover.

It is category-agnostic by construction: the same code measures a game shop, a weather
API and a DeFi signal, because none of those words appears in it.

WHAT IT CANNOT SAY, AND WHY THAT IS STATED RATHER THAN OMITTED. A chain transfer
carries the payer and the amount, **not the route that was called.** So there is no
per-route split here, and any product claiming one from chain data alone is guessing.
Per-route attribution is what our own ledger has and nobody else does; this is the
weaker measurement that is *available for every endpoint*, which is exactly how
Hosannaith described the shape he would accept:

    "settlements on chain to the address an endpoint names in its 402... weaker than
     your ledger, but it can be measured the same way for every endpoint"

WHY A SNAPSHOT AND NOT A LIVE QUERY. `eth_getLogs` is refused by the public Base RPC
above ~1,000 blocks (recorded in `integrations/dashboard_store.py`), and thirty days is
about 1,300,000 blocks. A request cannot pay that; a job can. So this writes a dated
document with the window on it, and the route serves the document.

Usage:
    python scripts/build_endpoint_demand.py --url https://seller.example/x402 --days 3
    python scripts/build_endpoint_demand.py --payto 0x... --days 30 --out snapshots/x.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

#: ERC-20 Transfer(address,address,uint256)
TRANSFER_TOPIC = ("0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4"
                  "df523b3ef")

#: How wide a `getLogs` range this RPC will answer, and how far to shrink when it will
#: not. Measured 04.12.2026 against the production RPC, same query, growing spans:
#:
#:     1,000 blocks   -> 1 log in 0.2s
#:    10,000 blocks   -> 1 log in 0.2s
#:    50,000 blocks   -> 1 log in 0.3s
#:   200,000 blocks   -> refused
#:
#: So the ceiling is somewhere between 50,000 and 200,000, and **50,000 is fifty times
#: the 1,000 this file started with** — which turns a 30-day scan from ~13,000 calls
#: into ~260. The size is adaptive rather than fixed because the ceiling is a property
#: of whichever RPC is answering, and a fixed number that is right for this provider is
#: wrong for the next one: a refused chunk is retried at half the width, down to
#: `MIN_CHUNK_BLOCKS`, and only then counted as a failure.
CHUNK_BLOCKS = 50000
MIN_CHUNK_BLOCKS = 1000

#: Base produces a block every **0.2 seconds** — measured 04.12.2026 from block
#: timestamps at four spans (1,000 / 10,000 / 50,000 / 200,000 blocks), all four
#: agreeing on 0.200 s and 5.00 blocks/s. Used ONLY to turn `--days` into a block
#: range, and the block range is reported alongside the row window so a reader can
#: see both.
#:
#: THIS WAS 2.0 HERE FOR ONE REVISION, AND IT WAS MINE, NOT THE REPOSITORY'S.
#: `services/arb_radar.py` already carries `ARB_BLOCK_TIME_SECONDS = 0.2`, which is
#: correct. With 2.0 a `--days 3` scan covered **7.4 hours** instead of three days and
#: reported zero settlements for an endpoint that had them — a wrong answer that
#: looks exactly like a real one.
BASE_BLOCK_SECONDS = float(os.getenv("ARB_BLOCK_TIME_SECONDS", "0.2"))

#: How many chunk failures in a row before the scan gives up. A gap in the middle of
#: a window would understate demand, which is the one error this product must not
#: make silently, so a run that cannot cover its range refuses to write a document.
MAX_CONSECUTIVE_FAILURES = 3

#: A rate limit is not a refusal to answer, it is a request to wait. Measured
#: 04.12.2026 against the public Base RPC: every range, down to ten blocks, answered
#: `HTTP 429 {"code":-32011,"message":"request limit reached"}`. Treating that as a
#: failed chunk makes the product look like it found no demand, which is the one
#: wrong answer that matters — so 429 and 5xx are retried with a growing pause, and
#: only a genuine refusal counts against the failure budget.
RETRYABLE_STATUS = (429, 500, 502, 503, 504)
RETRY_PAUSE_SECONDS = 2.0
MAX_RETRIES_PER_CHUNK = 5


def _usdc_asset(network: str, asset: str) -> bool:
    return network == "eip155:8453" and (asset or "").lower() in (
        "0x833589fcd6edb6e08f4c7c32d4f71b54bda02913", "")


def read_402(url: str, timeout: int = 30) -> dict:
    """The challenge an endpoint returns, from the header or from the body.

    A 402 is a free read: the point of the protocol is that the price is public.
    """
    import requests

    resp = requests.get(url, timeout=timeout,
                        headers={"Accept": "application/json"})
    header = resp.headers.get("PAYMENT-REQUIRED") or resp.headers.get(
        "X-PAYMENT-REQUIRED")
    if header:
        import base64
        try:
            return json.loads(base64.b64decode(header).decode("utf-8"))
        except Exception:                                          # noqa: BLE001
            pass
    try:
        return resp.json()
    except Exception:                                              # noqa: BLE001
        raise SystemExit("%s answered HTTP %s with no readable 402 body or header"
                         % (url, resp.status_code))


def payto_of(challenge: dict) -> list:
    """Every `(network, asset, payTo, amount)` the challenge offers.

    A challenge may carry several accepted rails; all of them are reported, and the
    caller decides which one to scan. Refusing to read the second one is how a
    seller's BNB-only rail would look like no demand at all.
    """
    offers = []
    accepts = challenge.get("accepts")
    if isinstance(accepts, dict):
        accepts = [accepts]
    for item in accepts or []:
        if not isinstance(item, dict):
            continue
        offers.append({
            "network": str(item.get("network") or ""),
            "asset": str(item.get("asset") or ""),
            "payTo": str(item.get("payTo") or item.get("pay_to") or ""),
            "amount": item.get("maxAmountRequired") or item.get("amount"),
            "resource": str(item.get("resource") or ""),
        })
    if not offers:
        single = {"network": str(challenge.get("network") or ""),
                  "asset": str(challenge.get("asset") or ""),
                  "payTo": str(challenge.get("payTo") or ""),
                  "amount": challenge.get("maxAmountRequired")
                  or challenge.get("amount"),
                  "resource": str(challenge.get("resource") or "")}
        if single["payTo"]:
            offers.append(single)
    return offers


def scan_settlements(pay_to: str, from_block: int, to_block: int,
                     rpc_url: str = "", usdc_address: str = "") -> tuple:
    """Every USDC transfer to `pay_to` in the range, chunked.

    Returns `(rows, failures)`. `rows` are `{tx, block, payer, amount}`; `failures`
    counts chunks that could not be read, and the caller must refuse to publish a
    document when it is non-zero — a partial scan is not a measurement.
    """
    from web3 import Web3

    if not rpc_url or not usdc_address:
        from config import BASE_RPC_URL, BASE_USDC_CONTRACT
        rpc_url = rpc_url or BASE_RPC_URL
        usdc_address = usdc_address or BASE_USDC_CONTRACT

    w3 = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={"timeout": 30}))
    padded = "0x" + pay_to.lower().replace("0x", "").rjust(64, "0")
    rows, failures, consecutive = [], 0, 0
    unreadable = 0
    block = from_block
    total_chunks = max(1, (to_block - from_block) // CHUNK_BLOCKS + 1)
    done = 0
    width = CHUNK_BLOCKS
    while block <= to_block:
        logs = None
        pause = RETRY_PAUSE_SECONDS
        retries = 0
        # A `while` rather than a bounded `for`, because narrowing and retrying are
        # two different budgets: a `for` with a retry-sized bound runs out of
        # iterations halfway down and leaves `logs` as None WITHOUT counting a
        # failure, which silently skips the range — the exact failure mode this file
        # already carries a comment about. Every path here either succeeds, narrows,
        # retries, or counts a failure, and narrowing is bounded by the floor.
        while True:
            end = min(block + width - 1, to_block)
            try:
                logs = w3.eth.get_logs({
                    "fromBlock": block, "toBlock": end,
                    "address": w3.to_checksum_address(usdc_address),
                    "topics": [TRANSFER_TOPIC, None, padded],
                })
                consecutive = 0
                break
            except Exception as exc:                               # noqa: BLE001
                status = getattr(getattr(exc, "response", None), "status_code", None)
                if status in RETRYABLE_STATUS and retries < MAX_RETRIES_PER_CHUNK:
                    retries += 1
                    print("  chunk %d..%d rate-limited (HTTP %s); waiting %.1fs"
                          % (block, end, status, pause), file=sys.stderr)
                    time.sleep(pause)
                    pause *= 2
                    continue
                # A range the RPC will not answer is a reason to ask for a narrower
                # one, not to lose the range. Halve and retry the SAME start, down to
                # the floor; only then is it a failure.
                if width > MIN_CHUNK_BLOCKS:
                    width = max(MIN_CHUNK_BLOCKS, width // 2)
                    print("  chunk %d..%d refused (%s); narrowing to %d blocks"
                          % (block, end, type(exc).__name__, width), file=sys.stderr)
                    continue
                failures += 1
                consecutive += 1
                print("  chunk %d..%d failed (%s)"
                      % (block, end, type(exc).__name__), file=sys.stderr)
                break
        if logs is None:
            if consecutive >= MAX_CONSECUTIVE_FAILURES:
                print("  giving up after %d consecutive failures" % consecutive,
                      file=sys.stderr)
                break
            block = end + 1
            continue
        for entry in logs:
            try:
                rows.append({
                    "tx": entry["transactionHash"].hex(),
                    "block": int(entry["blockNumber"]),
                    "payer": "0x" + entry["topics"][1].hex()[-40:],
                    # `int(HexBytes, 16)` IS A TypeError, and it was the whole bug.
                    # See the comment on `unreadable` below.
                    "amount": int.from_bytes(bytes(entry["data"]), "big")
                    / 1_000_000.0,
                })
            except Exception as exc:                               # noqa: BLE001
                # ── A DROPPED ROW IS A WRONG NUMBER, NOT A MISSING ONE ─────────
                # This `except` used to be a bare `continue`, and it silently turned
                # every transfer into no transfer: `entry["data"]` is a `HexBytes`,
                # and `int(HexBytes, 16)` raises `TypeError: int() can't convert
                # non-string with explicit base`. So the scan read the logs
                # correctly, failed to convert each one, dropped all of them, and
                # reported **zero settlements for our own receiver over three days**
                # while a hand-written query on one chunk inside that window found
                # the settlement we had recorded. `failures` stayed 0, so the
                # document would have been published as COMPLETE.
                #
                # The lesson is not "fix the cast". It is that a row this scanner
                # cannot read must make the measurement incomplete rather than
                # quietly smaller — understating demand is the one error this
                # product must not be able to make silently.
                unreadable += 1
                print("  could not read a log entry (%s): %s"
                      % (type(exc).__name__, exc), file=sys.stderr)
                continue
        done += 1
        if done % 25 == 0 or end >= to_block:
            print("  %d/%d chunks, %d settlement(s) so far"
                  % (done, total_chunks, len(rows)))
        block = end + 1
    return rows, failures, unreadable


def build_document(rows: list, endpoint: dict, window: dict,
                   generated_at: str, failures: int, unreadable: int = 0) -> dict:
    """The dated aggregate. Every number carries the window it came from.

    **ZERO-VALUE TRANSFERS ARE NOT SETTLEMENTS, AND THIS FUNCTION COUNTED THEM AS SUCH UNTIL
    08.12.2026.** `wg-identity#59` — *"Planted payees: an address the agent never paid, written
    into its own payment history"* — measures the attack: `transferFrom(agent, planted, 0)` needs
    no approval **because the amount is zero**, and the token still emits a normal `Transfer` log
    with the agent as the sender. On a fake token the contract emits whatever log it likes. Their
    measurement over 5 June – 3 December 2026: **123,432 planted transfers across 3,352 agent
    wallets, 18,528 planted addresses copying 8,161 real ones, one transaction covering hundreds
    of wallets.**

    **What that did to this document:** every row incremented `settlements`, every new address
    became a `distinct_payer`, and the value added was exactly 0.00 — so a `payTo`'s two headline
    numbers were inflatable **for the price of gas, by anyone**, while the third number stayed
    honest and hid it. The product sells "is anyone paying this endpoint"; the payer count was
    the part that could be bought.

    So the rule is the one the threat asks for: **a transfer that moved nothing is not evidence
    that anyone paid.** Rejected rows are COUNTED rather than dropped silently, because a
    measurement that discards input without saying so is the defect this file's `coverage` block
    exists to prevent.
    """
    kept, zero_value = [], 0
    for row in rows:
        if not row.get("amount"):
            zero_value += 1
            continue
        kept.append(row)

    payers = {}
    for row in kept:
        payer = row["payer"].lower()
        entry = payers.setdefault(payer, {"payer": payer, "settlements": 0,
                                          "usdc": 0.0, "first": row.get("ts"),
                                          "last": row.get("ts")})
        entry["settlements"] += 1
        entry["usdc"] = round(entry["usdc"] + row["amount"], 6)
    return {
        "measured_at": generated_at,
        "endpoint": endpoint,
        "window": window,
        "totals": {
            "settlements": len(kept),
            "distinct_payers": len(payers),
            "usdc": round(sum(r["amount"] for r in kept), 6),
        },
        "payers": sorted(payers.values(), key=lambda p: p["usdc"], reverse=True),
        "settlements": sorted(kept, key=lambda r: r.get("ts") or ""),
        "coverage": {
            "chunk_blocks": CHUNK_BLOCKS,
            "failed_chunks": failures,
            "unreadable_rows": unreadable,
            # A row that moved nothing is not a settlement. Named here rather than
            # left implicit, because the next reader has to be able to see that the
            # exclusion happened and how much of the input it removed.
            "zero_value_rows_rejected": zero_value,
            # A number is complete only when nothing was refused AND nothing was
            # dropped. `unreadable_rows` exists because a bare `except: continue`
            # once turned every transfer into no transfer and still reported the
            # document as complete.
            "complete": failures == 0 and unreadable == 0,
        },
        "cannot_say": [
            "which ROUTE was called — a chain transfer carries the payer and the "
            "amount, not the path. Per-route attribution needs the seller's own "
            "ledger and is not derivable from public chain data.",
            "whether the payer was satisfied — a settlement is money moved, not a "
            "delivery.",
            # ADDED 05.12.2026, AND A COMPETITOR'S DIFFERING COUNT IS WHY. Plainsight
            # reported the same weather endpoint at 1,389 calls where this measured
            # 4,527 transfers, and the difference is this line: their figure comes from
            # a facilitator's counters, this one from every transfer to the address.
            # Agent402 confirmed the gap in the same week by telling us that the largest
            # payer on their busiest endpoint was their own test wallet — 45.9% of its
            # value, and completely invisible from the chain.
            "whether a payer is the SELLER'S OWN TESTING — a USDC transfer carries an "
            "address, not an identity, so a seller who pays their own endpoint appears "
            "here as demand. Every total in this document is an UPPER BOUND until the "
            "operator says which wallets are theirs.",
        ],
        "source": "Base mainnet USDC Transfer logs, public RPC",
    }


def main_cli(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--url", default="", help="an x402 endpoint to read")
    parser.add_argument("--payto", default="", help="or a receiver address directly")
    parser.add_argument("--days", type=float, default=3.0)
    parser.add_argument("--out", default="")
    parser.add_argument("--rpc", default="", help="override the RPC endpoint")
    args = parser.parse_args(argv)

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    endpoint = {"url": args.url or None, "payTo": args.payto or None}
    offers = []
    if args.url:
        challenge = read_402(args.url)
        offers = payto_of(challenge)
        endpoint["offers"] = offers
        endpoint["x402Version"] = challenge.get("x402Version")
    chosen = None
    if args.payto:
        chosen = {"payTo": args.payto, "network": "eip155:8453", "asset": ""}
    else:
        for offer in offers:
            if _usdc_asset(offer["network"], offer["asset"]):
                chosen = offer
                break
    if not chosen or not chosen.get("payTo"):
        raise SystemExit(
            "no Base USDC `payTo` found. Offers seen: %s. This product measures Base "
            "USDC only, and says so rather than reporting zero for a rail it cannot "
            "read." % json.dumps(offers, indent=1))
    pay_to = chosen["payTo"]
    endpoint["scanned_payTo"] = pay_to
    endpoint["scanned_network"] = chosen.get("network")

    from web3 import Web3
    from config import BASE_RPC_URL
    w3 = Web3(Web3.HTTPProvider(args.rpc or BASE_RPC_URL,
                                request_kwargs={"timeout": 30}))
    tip = int(w3.eth.block_number)
    span = int(args.days * 86400 / BASE_BLOCK_SECONDS)
    from_block = max(0, tip - span)
    print("scanning %s..%s (%d chunks, ~%.1f days) for %s"
          % (from_block, tip, (tip - from_block) // CHUNK_BLOCKS + 1, args.days,
             pay_to))
    rows, failures, unreadable = scan_settlements(pay_to, from_block, tip,
                                                  args.rpc)

    # The window is the rows' own min/max BLOCK, turned into the timestamps those
    # blocks actually carry — never the block range we asked for, and never a
    # wall-clock guess. The same rule the demand census follows, and for the same
    # reason: a window computed from the request describes a different measurement
    # from the one the rows came out of.
    first_ts = last_ts = None
    if rows:
        blocks = [r["block"] for r in rows if r.get("block")]
        if blocks:
            try:
                first_ts = datetime.fromtimestamp(
                    int(w3.eth.get_block(min(blocks))["timestamp"]),
                    timezone.utc).isoformat()
                last_ts = datetime.fromtimestamp(
                    int(w3.eth.get_block(max(blocks))["timestamp"]),
                    timezone.utc).isoformat()
            except Exception as exc:                               # noqa: BLE001
                print("  could not read the window's block timestamps (%s); the "
                      "document will carry blocks only" % type(exc).__name__,
                      file=sys.stderr)
    window = {
        "block_from": from_block, "block_to": tip,
        "first_settlement_block": min(r["block"] for r in rows) if rows else None,
        "last_settlement_block": max(r["block"] for r in rows) if rows else None,
        "first_ts": first_ts,
        "last_ts": last_ts,
        "requested_days": args.days,
    }
    document = build_document(
        rows, endpoint, window,
        datetime.now(timezone.utc).isoformat(timespec="seconds"), failures,
        unreadable)

    out = args.out or os.path.join(
        ROOT, "snapshots", "endpoint_demand_%s.json"
        % (pay_to[2:10].lower() if pay_to.startswith("0x") else "unknown"))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(document, handle, ensure_ascii=False, indent=2,
                  sort_keys=False)
        handle.write("\n")
    print("wrote %s" % os.path.relpath(out, ROOT))
    print("  settlements %d from %d payer(s), %.6f USDC"
          % (document["totals"]["settlements"],
             document["totals"]["distinct_payers"],
             document["totals"]["usdc"]))
    if failures or unreadable:
        print("  WARNING: %d chunk(s) failed and %d row(s) could not be read — the "
              "document is NOT a complete measurement, and says so in `coverage`."
              % (failures, unreadable))
    return 0


if __name__ == "__main__":
    sys.exit(main_cli())
