"""THE CHAIN DECIDES: did 0x1468387f… really pay OUR receiver?

The reconciliation found 24 of 25 rows matching exactly, and one they hold that our ledger does
not. Their row says block 69,228,407, log index 29, $0.005 to our receiver from a payer who paid
us eight other times.

EVERY OTHER ROW OF THEIRS MATCHES OURS TO THE SECOND, so this is not a sloppy list. Three
explanations remain and the receipt settles them:
  (a) it paid our receiver and we never delivered -> the worst case;
  (b) it paid a DIFFERENT address and their query caught it -> their filter is wider than
      ours, and nothing is wrong on our side;
  (c) the transfer exists but is not a settlement to us at all.

MEASUREMENT: fetch the transaction RECEIPT at that block, decode its logs, and read the
actual `from`, `to` and `value`. A receipt is not an opinion.
"""
import base64
import json
import os
import re
import sys
import time

import requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVICE = os.environ.get("RENDER_SERVICE_ID", "srv-d9maroe7bikc73adkaug")

TX = "0x1468387f6a688f2e94f6e41b4ca37ca720f22e59b7c9ada2c37c385610de2d12"
BLOCK = 69228407
LOG_INDEX = 29
OUR_RECEIVER = "0xb4fcf8ef52b5dc275924aed2bae94fe6cb7fc844"
OUR_RETIRED = "0xd4cda900839c0fed4374ee37ea0dbe8e4c6fd08f"

JOB = r'''
import json, os, urllib.request
TX = "__TX__"
BLOCK = __BLOCK__
USDC = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
TRANSFER = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
AUTH_USED = "0x98de503528ee59b575ef0c0a2576a82497bfc029a5685b209e9ec333479b10a5"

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
                    url, data=json.dumps({"jsonrpc":"2.0","id":1,"method":method,
                                          "params":params}).encode(),
                    headers={"Content-Type":"application/json","User-Agent":"kristo-recon"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    resp = json.load(r)
                if resp.get("result") is not None:
                    return resp["result"]
                last = resp.get("error")
            except Exception as exc:
                last = exc
                time.sleep(1.0)
    raise RuntimeError("no RPC: %s" % last)

out = {}
tx = rpc("eth_getTransactionByHash", [TX])
out["tx_found"] = bool(tx)
if tx:
    out["from"] = tx.get("from")
    out["to"] = tx.get("to")
    out["blockNumber"] = int(tx.get("blockNumber", "0x0"), 16)
    out["value_wei"] = tx.get("value")

rcpt = rpc("eth_getTransactionReceipt", [TX])
out["receipt_found"] = bool(rcpt)
if rcpt:
    out["receipt_block"] = int(rcpt.get("blockNumber", "0x0"), 16)
    out["status"] = rcpt.get("status")
    logs = []
    for i, lg in enumerate(rcpt.get("logs") or []):
        topics = lg.get("topics") or []
        entry = {"index": i, "address": lg.get("address"),
                 "topic0": topics[0] if topics else None}
        if topics and topics[0] == TRANSFER and len(topics) >= 3:
            entry["kind"] = "USDC Transfer"
            entry["from"] = "0x" + topics[1][-40:]
            entry["to"] = "0x" + topics[2][-40:]
            entry["value_usdc"] = int(lg.get("data", "0x0"), 16) / 1e6
        elif topics and topics[0] == AUTH_USED:
            entry["kind"] = "AuthorizationUsed"
            entry["authorizer"] = "0x" + topics[1][-40:] if len(topics) > 1 else None
        else:
            entry["kind"] = "other"
        logs.append(entry)
    out["logs"] = logs

print("CHAIN " + json.dumps(out, default=str, separators=(",", ":")))
'''
JOB = JOB.replace("__TX__", TX).replace("__BLOCK__", str(BLOCK))

with open(os.path.join(ROOT, "secrets", "render_api_key.txt"), encoding="utf-8") as fh:
    k = fh.read().strip()
payload = base64.b64encode(JOB.encode()).decode()
r = requests.post("https://api.render.com/v1/services/%s/jobs" % SERVICE,
                  headers={"Authorization": "Bearer " + k, "Accept": "application/json",
                           "Content-Type": "application/json"},
                  json={"startCommand": "echo %s | base64 -d | python -X utf8 -" % payload},
                  timeout=90)
jid = ((r.json().get("job") or r.json())).get("id")
print("job:", jid, flush=True)


def _get(url, tries=5):
    last = None
    for _ in range(tries):
        try:
            return requests.get(url, headers={"Authorization": "Bearer " + k},
                                timeout=60).json()
        except Exception as exc:
            last = exc
            time.sleep(3)
    raise last


terminal, out = 0, None
for _ in range(60):
    time.sleep(5)
    j2 = _get("https://api.render.com/v1/services/%s/jobs/%s" % (SERVICE, jid))
    j2 = j2.get("job") or j2
    state = str(j2.get("status") or j2.get("state") or "").lower()
    ll = _get("https://api.render.com/v1/logs?ownerId=%s&resource=%s" % (SERVICE, jid))
    entries = ll.get("logs") or ll.get("entries") or [] if isinstance(ll, dict) else ll
    for e in entries:
        line = (e.get("message") or e.get("line") or "") if isinstance(e, dict) else str(e)
        m = re.search(r"CHAIN (\{.*\})", line, re.S)
        if m:
            out = json.loads(m.group(1))
    if out:
        break
    if state in {"succeeded", "failed", "canceled"}:
        terminal += 1
        if terminal >= 4:
            break

if not out:
    raise SystemExit("no payload")

print("\n=== THE TRANSACTION")
print("   found        :", out.get("tx_found"))
print("   from         :", out.get("from"))
print("   to           :", out.get("to"))
print("   block        :", out.get("blockNumber"), "(they said %d)" % BLOCK)
print("   status       :", out.get("status"), "(1 = success)")

print("\n=== ITS LOGS")
for lg in out.get("logs") or []:
    if lg.get("kind") == "USDC Transfer":
        to = str(lg.get("to", "")).lower()
        tag = ""
        if to == OUR_RECEIVER:
            tag = "  <-- OUR CURRENT RECEIVER"
        elif to == OUR_RETIRED:
            tag = "  <-- OUR RETIRED RECEIVER"
        print("   log %-3s USDC Transfer  from %s  to %s  $%.6f%s"
              % (lg["index"], str(lg.get("from"))[:14] + "…", to[:14] + "…",
                 lg.get("value_usdc", 0), tag))
    elif lg.get("kind") == "AuthorizationUsed":
        print("   log %-3s AuthorizationUsed  authorizer %s"
              % (lg["index"], str(lg.get("authorizer"))[:20]))
    else:
        print("   log %-3s %s  %s" % (lg["index"], lg.get("kind"),
                                      str(lg.get("address"))[:20]))

print("\n=== THE VERDICT")
transfers = [lg for lg in (out.get("logs") or []) if lg.get("kind") == "USDC Transfer"]
paid_to_us = [lg for lg in transfers
              if str(lg.get("to", "")).lower() in (OUR_RECEIVER, OUR_RETIRED)]
if paid_to_us:
    print("   The transfer DID reach a receiver of ours: %s" % [
        lg["to"] for lg in paid_to_us])
    print("   -> our ledger holds no row for it. That is a DELIVERY GAP and it is ours.")
else:
    print("   The transfer did NOT reach either of our receivers.")
    print("   -> their filter is wider than the settlement relation, and nothing is wrong")
    print("      on our side. Their row is a transfer, not a payment to us.")
