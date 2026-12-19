"""TIER 3.8 -- the BUYER reputation record, first public version.

THE IDEA (HANDOVER 57f): every instrument on this rail grades the SELLER -- x402 Trust,
SealKeeper, 402reviews, Lumiere, CipherHouse, dfmarketintel, the payability report --
and none grades the BUYER. We are the only party that sees the payer from the inside.

THE FIRST STEP IS NOT A NEW PRODUCT; it is publishing what we already know, in a shape
another seller can add to. So this produces a record from the two things we hold:

  (a) our own measured payer classes, over a stated window;
  (b) an INDEPENDENT on-chain read of the same addresses, so a third party can check
      the classification without trusting us.

The second half is what makes it a reputation rather than our opinion. `payer_class`
says what WE saw; the chain says how many distinct receivers that address has ever paid,
which is the fact that separates a customer from a sweeper -- and it is readable by
anyone, with no key and no permission from us.

WHY THE ON-CHAIN HALF MATTERS AND WHERE THE IDEA CAME FROM. `Agent Economy Report`
answered our correction on 16.12 with numbers better than ours (HANDOVER 57b):
"0xeda6...d776 and 0xa19f...accc paid 235 and 266 different wallets in one day".
**That is a BUYER-side measurement, published by a third party, about our own payer.**
Their rule -- organic = paid 2+ services in the index, never paid 30+ wallets in a day,
not a one-day swarm -- is the closest thing to a buyer reputation that exists, and it is
computed from chain data we can also see. This record states ours in the same terms so
the two can be compared line by line.

READ-ONLY. No writes, no deploy, no key printed.
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVICE = os.environ.get("RENDER_SERVICE_ID", "srv-d9maroe7bikc73adkaug")

#: The window. Stated because a payer figure without one is not a measurement --
#: the same rule every other number in this project follows.
WINDOW_DAYS = 30

#: Addresses that are US, and therefore cannot be evidence about anybody else.
#: Kept in one place and published in the record, because a reputation record that
#: counts its own author as a buyer is the flattery this idea exists to avoid.
OURS = {
    "0xB4FcF8ef52b5DC275924AeD2baE94FE6cb7fC844": "our receiver (current payTo)",
    "0xd4cda900839c0fed4374ee37ea0dbe8e4c6fd08f": "our receiver (retired payTo)",
    "0x5f6d3f20282a8958c6607d7e17dc8c83b1f0ee74": "our gas wallet",
    "0xe50c5212e8211639c49276da190e248b83935763": "our buyer-test wallet",
}

SQL = {
    # every settled payment to us in the window, with what we know about the payer.
    #
    # COLUMN NAMES READ FROM information_schema, NOT GUESSED -- the first version of
    # this query named `ts` and `route`, both of which do not exist, and returned NULL
    # for every figure. A wrong column name in a record published as a MEASUREMENT is
    # the precise defect this repository refuses; the schema is: tx_hash, endpoint,
    # payer, amount_usdc, consumed_at (TEXT), block_number, block_hash, delivered_at,
    # retry_claimed_at.
    "paid_payers": (
        "SELECT payer, COUNT(*) AS payments, "
        "COALESCE(SUM(amount_usdc), 0) AS usdc, "
        "MIN(consumed_at) AS first_paid, MAX(consumed_at) AS last_paid, "
        "COUNT(DISTINCT endpoint) AS distinct_routes "
        "FROM payment_guards WHERE consumed_at >= "
        "to_char(now() - interval '%d days', 'YYYY-MM-DD') "
        "AND delivered_at IS NOT NULL AND payer IS NOT NULL AND payer <> '' "
        "GROUP BY payer ORDER BY usdc DESC" % WINDOW_DAYS),

    # the window's own edges, so the record can state them
    "window": (
        "SELECT MIN(consumed_at) AS first_ts, MAX(consumed_at) AS last_ts, "
        "COUNT(*) AS settlements, COUNT(DISTINCT payer) AS payers FROM payment_guards "
        "WHERE consumed_at >= to_char(now() - interval '%d days', 'YYYY-MM-DD') "
        "AND delivered_at IS NOT NULL" % WINDOW_DAYS),

    # all time, because a 30-day window on a service this young is empty by
    # construction and an empty record would read as "nobody pays us"
    "all_time": (
        "SELECT COUNT(*) AS settlements, COUNT(DISTINCT payer) AS payers, "
        "COALESCE(SUM(amount_usdc), 0) AS usdc, COUNT(DISTINCT endpoint) AS routes "
        "FROM payment_guards WHERE delivered_at IS NOT NULL"),

    # the refusal side: who reached a 402 and did NOT pay. A buyer's record is
    # incomplete without it -- an address that probes 400 endpoints and pays none
    # is a different actor from one that pays.
    "challenged_not_paid": (
        "SELECT user_agent, COUNT(DISTINCT path) AS routes_tried, COUNT(*) AS challenges "
        "FROM request_log WHERE status_code = 402 "
        "AND ts >= to_char(now() - interval '%d days', 'YYYY-MM-DD') "
        "GROUP BY user_agent ORDER BY challenges DESC LIMIT 25" % WINDOW_DAYS),
}

def render_key() -> str:
    with open(os.path.join(ROOT, "secrets", "render_api_key.txt"), encoding="utf-8") as fh:
        return fh.read().strip()


#: The script executed INSIDE the Render job. It runs the ledger query and the chain
#: read together, because that is the only place both `DATABASE_URL` and a working
#: Base RPC endpoint are configured.
CHAIN_JOB = r'''
import json, os, sys, time
import urllib.request

SQL = __SQL__
USDC = __USDC__
TOPIC = __TOPIC__
DAYS = __DAYS__
OURS = __OURS__

out = {}

# ── the ledger half ────────────────────────────────────────────────────────────
import psycopg
from psycopg.rows import dict_row
with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row,
                     connect_timeout=20) as conn, conn.cursor() as cur:
    for name, q in SQL.items():
        try:
            cur.execute(q)
            out[name] = [dict(r) for r in cur.fetchall()]
        except Exception as exc:
            conn.rollback()
            out[name] = [{"error": str(exc)[:300]}]

# ── the chain half ─────────────────────────────────────────────────────────────
def candidates():
    try:
        import config
        return list(config.base_rpc_candidates())
    except Exception:
        return ["https://mainnet.base.org", "https://base.drpc.org",
                "https://base-rpc.publicnode.com", "https://1rpc.io/base"]

def rpc(method, params):
    last = None
    for url in candidates():
        for _ in range(2):
            try:
                req = urllib.request.Request(
                    url, data=json.dumps({"jsonrpc": "2.0", "id": 1,
                                          "method": method, "params": params}).encode(),
                    headers={"Content-Type": "application/json",
                             "User-Agent": "kristo-buyer-reputation/1.0"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    resp = json.load(r)
                if resp.get("result") is not None:
                    return resp["result"]
                last = resp.get("error")
            except Exception as exc:
                last = exc
                time.sleep(1.0)
    raise RuntimeError("no RPC answered: %s" % last)

out["chain"] = {}
try:
    latest = int(rpc("eth_blockNumber", []), 16)
    span = int(DAYS * 24 * 3600 / 0.2)
    lo = max(0, latest - span)
    CHUNK = 100000
    out["chain"]["endpoint_note"] = (
        "eth_getLogs on USDC for the `from` topic, chunked at %d blocks, against the "
        "endpoints the service is configured with. Repeatable by anyone with a Base "
        "endpoint: the filter is a public Transfer topic, not our data." % CHUNK)
    out["chain"]["blocks"] = {"from": lo, "to": latest, "chunk": CHUNK}
    for addr in [p for p in out.get("paid_payers", [])
                 if isinstance(p, dict) and p.get("payer")
                 and p["payer"].lower() not in OURS]:
        a = addr["payer"].lower()
        try:
            # IS IT A CONTRACT? A router or relayer sends on behalf of others, and
            # then the receiver count describes infrastructure, not a customer.
            # Added after this check caught a wrong classification -- see classify().
            try:
                code = rpc("eth_getCode", [a, "latest"])
                is_contract = code not in ("0x", "0x0", "")
            except Exception:
                is_contract = None
            topic_from = "0x" + a.replace("0x", "").rjust(64, "0")
            raw = []
            cursor = lo
            while cursor <= latest:
                top = min(cursor + CHUNK - 1, latest)
                raw.extend(rpc("eth_getLogs", [{
                    "address": USDC, "fromBlock": hex(cursor), "toBlock": hex(top),
                    "topics": [TOPIC, topic_from]}]))
                cursor = top + 1
            # DEDUPE by (tx_hash, log_index) before counting. The chunk boundaries are
            # disjoint, but a count that has not been deduped cannot tell an artefact
            # of the chunking from a real number -- and 17.12.2026 measured 0
            # duplicates on the busiest payer, which is what makes the figure usable.
            seen, recv, dups = set(), {}, 0
            for lg in raw:
                key = (lg.get("transactionHash"), lg.get("logIndex"))
                if key in seen:
                    dups += 1
                    continue
                seen.add(key)
                t = lg.get("topics") or []
                if len(t) < 3:
                    continue
                to = ("0x" + t[2][-40:]).lower()
                slot = recv.setdefault(to, {"count": 0, "usdc": 0.0})
                slot["count"] += 1
                slot["usdc"] += int(lg.get("data", "0x0"), 16) / 1e6
            out["chain"][a] = {
                "usdc_transfers_sent": len(seen),
                "duplicate_logs_seen": dups,
                "distinct_receivers": len(recv),
                "is_contract": is_contract,
                "top_receivers": sorted(
                    ({"address": k, "count": v["count"], "usdc": round(v["usdc"], 6)}
                     for k, v in recv.items()),
                    key=lambda x: -x["count"])[:10],
            }
        except Exception as exc:
            out["chain"][a] = {"error": "%s: %s" % (type(exc).__name__, exc)}
except Exception as exc:
    out["chain"]["error"] = "%s: %s" % (type(exc).__name__, exc)

print("BUYERREP " + json.dumps(out, default=str, separators=(",", ":")))
'''


def run_sql(sql: dict) -> dict:
    """Run the ledger query AND the chain read inside one Render job.

    The chain half is here rather than locally because the public Base endpoints 429 on
    `eth_getLogs`; inside the job `config.base_rpc_candidates()` gives the CDP-backed
    endpoint the service already uses. The SQL and the chain read are the same
    operations either way -- only the network location differs, and the record states
    both so a reproducer knows what to expect.
    """
    import base64
    import requests

    inner = CHAIN_JOB.replace("__SQL__", json.dumps(sql)) \
                     .replace("__USDC__", json.dumps(USDC)) \
                     .replace("__TOPIC__", json.dumps(TRANSFER_TOPIC)) \
                     .replace("__DAYS__", json.dumps(WINDOW_DAYS)) \
                     .replace("__OURS__", json.dumps(sorted(OURS)))
    payload = base64.b64encode(inner.encode()).decode()
    k = render_key()
    r = requests.post("https://api.render.com/v1/services/%s/jobs" % SERVICE,
                      headers={"Authorization": "Bearer " + k, "Accept": "application/json",
                               "Content-Type": "application/json"},
                      json={"startCommand": "echo %s | base64 -d | python -X utf8 -" % payload},
                      timeout=90)
    job = r.json()
    jid = (job.get("job") or job).get("id")
    if not jid:
        raise SystemExit("job create failed: " + json.dumps(job)[:300])
    print("job:", jid, flush=True)

    import re
    terminal, out = 0, None

    def _get(url, tries=4):
        """One GET with retries: DNS on this machine drops for seconds at a time.

        Measured 17.12.2026 -- `getaddrinfo failed` on api.render.com killed a job
        poll mid-run and the payload was already waiting. It is not a service defect
        and it must not be read as one.
        """
        last = None
        for _ in range(tries):
            try:
                return requests.get(url, headers={"Authorization": "Bearer " + k},
                                    timeout=60).json()
            except Exception as exc:
                last = exc
                time.sleep(3)
        raise last

    for _ in range(60):
        time.sleep(5)
        j2 = _get("https://api.render.com/v1/services/%s/jobs/%s" % (SERVICE, jid))
        j2 = j2.get("job") or j2
        state = str(j2.get("status") or j2.get("state") or "").lower()
        ll = _get("https://api.render.com/v1/logs?ownerId=%s&resource=%s" % (SERVICE, jid))
        entries = ll.get("logs") or ll.get("entries") or [] if isinstance(ll, dict) else ll
        for e in entries:
            line = (e.get("message") or e.get("line") or "") if isinstance(e, dict) else str(e)
            m = re.search(r"BUYERREP (\{.*\})", line, re.S)
            if m:
                out = json.loads(m.group(1))
        if out:
            break
        if state in {"succeeded", "failed", "canceled"}:
            terminal += 1
            if terminal >= 4:
                break
    if not out:
        raise SystemExit("no payload from job " + jid)
    return out


# ── the independent half: an on-chain read any third party can repeat ----------
#
# WHERE THIS RUNS AND WHY IT MATTERS. The public Base RPC endpoints answer
# `eth_blockNumber` and then refuse `eth_getLogs` with **429 Too Many Requests** --
# measured 17.12.2026, on mainnet.base.org and on the fallbacks. So the chain half is
# executed INSIDE a Render job, where `BASE_RPC_URL` (a CDP endpoint with our key) is
# set. That is a difference in WHERE it runs and not in WHAT it does: the queries are
# plain `eth_getLogs` against the public Base chain, and a third party with any
# archive/RPC endpoint can repeat them unchanged.
#
# The alternative -- omitting the chain half and publishing only our own ledger --
# would make the record our opinion about our own payers, which is the opposite of
# what a reputation is for.
USDC = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
TRANSFER_TOPIC = ("0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef")

CHAIN_SQL = {
    "our_payto_transfers": (
        "SELECT tx_hash, block_number, consumed_at, payer, amount_usdc "
        "FROM payment_guards WHERE delivered_at IS NOT NULL "
        "AND payer IS NOT NULL AND payer <> '' "
        "ORDER BY consumed_at DESC LIMIT 400"),
}


def rpc(method, params):
    """A Base JSON-RPC call, through the endpoint the SERVICE is configured with.

    Runs inside the Render job, so `config.base_rpc_candidates()` is available and the
    CDP-backed endpoint answers `eth_getLogs` where the public ones answer 429.
    """
    import config  # noqa: PLC0415 - only importable inside the service environment

    last = None
    for url in config.base_rpc_candidates():
        for _ in range(2):
            try:
                req = urllib.request.Request(
                    url, data=json.dumps({"jsonrpc": "2.0", "id": 1, "method": method,
                                          "params": params}).encode(),
                    headers={"Content-Type": "application/json",
                             "User-Agent": "kristo-buyer-reputation/1.0"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    out = json.load(r)
                if out.get("result") is not None:
                    return out["result"]
                last = out.get("error")
            except Exception as e:
                last = e
                time.sleep(1.2)
    raise RuntimeError("no RPC answered: %s" % last)


def transfers_sent_by(address: str, days: int = WINDOW_DAYS) -> dict:
    """Every USDC Transfer this address SENT, over the window, from the chain.

    No API key of ours, no indexer, no permission from the seller -- which is the
    point: a third party can run this exact query against any Base endpoint and get
    the same counts, because the filter is a public USDC Transfer topic, not our data.
    """
    latest = int(rpc("eth_blockNumber", []), 16)
    # Base produces a block in ~0.2 s (measured; HANDOVER 53 corrected the 2 s figure).
    span = int(days * 24 * 3600 / 0.2)
    lo = max(0, latest - span)
    topic_from = "0x" + address.lower().replace("0x", "").rjust(64, "0")

    # Chunked, because a single 30-day range is refused by most endpoints. The chunk
    # size is a request-shape detail and is stated so a reproducer uses the same one.
    CHUNK = 100_000
    logs = []
    cursor = lo
    while cursor <= latest:
        top = min(cursor + CHUNK - 1, latest)
        logs.extend(rpc("eth_getLogs", [{
            "address": USDC, "fromBlock": hex(cursor), "toBlock": hex(top),
            "topics": [TRANSFER_TOPIC, topic_from]}]))
        cursor = top + 1

    receivers = {}
    for lg in logs:
        topics = lg.get("topics") or []
        if len(topics) < 3:
            continue
        to = "0x" + topics[2][-40:]
        value = int(lg.get("data", "0x0"), 16)
        slot = receivers.setdefault(to.lower(), {"count": 0, "usdc": 0.0})
        slot["count"] += 1
        slot["usdc"] += value / 1e6
    return {"transfers": len(logs), "distinct_receivers": len(receivers),
            "blocks_scanned": {"from": lo, "to": latest, "chunk": CHUNK},
            "receivers": receivers}


def classify(distinct_receivers: int, is_contract: bool = False) -> str:
    """Our published rule, stated in the same terms Agent Economy uses.

    Their definition (quoted in HANDOVER 57b): organic = paid two or more services in
    the index, never paid 30+ different wallets in a day ("sweeper"), and is not a
    one-day swarm. We can see one clause from the chain alone, so that is what this
    states, and the record says which clauses it cannot see.

    THE CONTRACT CASE WAS ADDED 17.12.2026 AFTER IT CAUGHT A WRONG CLASSIFICATION.
    The first version classified on receiver count only, and called
    `0x26eb3ad5...ebcea` a "narrow_sender" on 24 receivers. `eth_getCode` says it is a
    CONTRACT with 10 transactions: a router or relayer sends on behalf of others, so
    "how many receivers did it pay" describes the infrastructure and not the address as
    a customer. Counting it as an organic narrow payer would have been a finding that
    flattered us, which is the direction this record must never fail in.
    """
    if is_contract:
        return "contract_or_relayer"
    if distinct_receivers >= 30:
        return "sweeper_or_fanout"
    if distinct_receivers == 0:
        return "no_outbound_usdc_in_window"
    return "narrow_sender"


def main() -> int:
    out = run_sql(SQL)
    window = (out.get("window") or [{}])[0]
    payers = out.get("paid_payers") or []

    record = {
        "schema_version": "1.0",
        "what_this_is": (
            "A buyer-side record: what the payers of ONE x402 seller look like, from "
            "the seller's own ledger and from an independent on-chain read any third "
            "party can repeat. Every other public instrument on this rail grades the "
            "seller; this is the first that grades the buyer, and it is published "
            "because a seller is the only party that sees a payer from the inside."),
        "seller": "kristo-intelligence-api.onrender.com",
        "window_days": WINDOW_DAYS,
        "window": {"first": str(window.get("first_ts")), "last": str(window.get("last_ts")),
                   "settlements": window.get("settlements"),
                   "distinct_payers": window.get("payers")},
        # A 30-day window on a service this young is empty by construction, and an
        # empty record reads as "nobody pays us" -- which is false and is the kind of
        # false negative this project treats as worse than no figure. So both windows
        # are published and each says what it covers.
        "all_time": out.get("all_time") or [],
        "authors_excluded": OURS,
        "authors_excluded_note": (
            "These addresses are the seller's own and are published so a reader can "
            "subtract them. A reputation record that counts its own author as a buyer "
            "is the flattery this exists to avoid."),
        "method": {
            "ledger_half": (
                "payment_guards rows with delivered_at set, grouped by payer, over the "
                "window. A delivery is a paid 200 on a route the paywall charges for."),
            "chain_half": (
                "eth_getLogs on USDC for Transfer logs whose `from` topic is the payer, "
                "over the same window, chunked at 100,000 blocks. Repeatable by anyone "
                "with a Base RPC endpoint: the filter is a public Transfer topic, not "
                "our data. NOTE ON WHERE IT RUNS -- the PUBLIC endpoints refuse "
                "eth_getLogs with 429, so this half executes through the endpoint the "
                "service is configured with. Nothing about the query differs."),
            "classification": (
                "OUR rule, and it is narrower than Agent Economy's: we can see how many "
                "distinct receivers an address paid in the window, and we CANNOT see "
                "whether it paid services in another index, nor how many it paid in a "
                "single day. So our class states only what the chain shows."),
            "cannot_say": [
                "whether a payer is a customer of anybody else",
                "how many wallets it paid inside one day (window total only)",
                "whether a payment was for a product or a probe",
            ],
        },
        "payers": [],
    }

    chain = out.get("chain") or {}
    record["chain_method"] = chain.get("endpoint_note")
    record["chain_blocks"] = chain.get("blocks")
    if chain.get("error"):
        record["chain_error"] = chain["error"]

    for row in payers:
        payer = (row.get("payer") or "").lower()
        entry = {
            "payer": payer,
            "is_the_seller": payer in OURS,
            "seller_role": OURS.get(payer),
            "payments": row.get("payments"),
            "usdc": round(float(row.get("usdc") or 0), 6),
            "distinct_routes": row.get("distinct_routes"),
            "first_paid": str(row.get("first_paid")),
            "last_paid": str(row.get("last_paid")),
        }
        onchain = chain.get(payer)
        if entry["is_the_seller"]:
            entry["onchain"] = {"skipped": "this address is the seller's own"}
        elif isinstance(onchain, dict) and "error" not in onchain:
            entry["onchain"] = {
                "usdc_transfers_sent": onchain["usdc_transfers_sent"],
                "duplicate_logs_seen": onchain.get("duplicate_logs_seen"),
                "distinct_receivers": onchain["distinct_receivers"],
                "is_contract": onchain.get("is_contract"),
                "class": classify(onchain["distinct_receivers"],
                                  bool(onchain.get("is_contract"))),
                "top_receivers": onchain.get("top_receivers", [])[:5],
            }
        elif isinstance(onchain, dict):
            entry["onchain"] = {"error": onchain["error"]}
        else:
            entry["onchain"] = {"error": "not measured in this run"}
        record["payers"].append(entry)

    measured = [p for p in record["payers"]
                if isinstance(p.get("onchain"), dict) and "distinct_receivers" in p["onchain"]]
    record["summary"] = {
        "payers_listed": len(record["payers"]),
        "payments_total": sum(int(p["payments"] or 0) for p in record["payers"]),
        "usdc_total": round(sum(float(p["usdc"] or 0) for p in record["payers"]), 6),
        "excluding_the_seller": {
            "payers": sum(1 for p in record["payers"] if not p["is_the_seller"]),
            "usdc": round(sum(float(p["usdc"] or 0) for p in record["payers"]
                              if not p["is_the_seller"]), 6),
        },
        "onchain_measured": len(measured),
        "by_class": {
            cls: sum(1 for p in measured if p["onchain"]["class"] == cls)
            for cls in sorted({p["onchain"]["class"] for p in measured})
        } if measured else {},
        # The sentence the whole record exists to be able to say honestly.
        "organic_estimate": (
            "Of the %d external payers measured on chain, %d paid fewer than 30 "
            "distinct receivers in the window. That is the only clause of the organic "
            "test this record can see; see method.cannot_say."
            % (len(measured),
               sum(1 for p in measured if p["onchain"]["class"] == "narrow_sender"))
            if measured else
            "The chain half did not run, so no payer is classified. See chain_error."),
    }
    record["challenged_not_paid"] = out.get("challenged_not_paid") or []

    dest = os.path.join(ROOT, "docs", "BUYER_REPUTATION.json")
    with open(dest, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(record, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    print("wrote", dest)
    print(json.dumps(record["summary"], indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
