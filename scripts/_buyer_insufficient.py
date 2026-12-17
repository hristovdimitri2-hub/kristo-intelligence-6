"""CONTROLLED: what does a buyer with insufficient USDC actually see?

The buyer wallet holds less than the $0.005 asking price. Those purchases
returned a 401 whose `message` names signature, amount, receiver, expiry and
balance -- in that order -- and only the machine-readable `reason` field says
which one it was. An agent reading the human field retries the WRONG thing.

Thesis: the paywall tells an agent to check its signature when the real cause
is its wallet, and it does so with a status that means "you are not authenticated"
rather than "you cannot afford this".
Antithesis: the `reason` field is unambiguous and every x402 library reads it,
so the human message is cosmetic and costs nothing.
Measurement: (a) show the exact status and both fields; (b) test the same
signed payload against a route whose price the wallet CAN cover, to prove the
status is about funds and not about the signature.
"""
import base64
import json
import pathlib
import secrets as py_secrets
import sys
import time
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from eth_account import Account

ROOT = pathlib.Path(__file__).resolve().parents[1]
key = (ROOT / "secrets" / "demo_private_key.txt").read_text().strip()
if not key.startswith("0x"):
    key = "0x" + key
payer = Account.from_key(key).address
BASE = "https://kristo-intelligence-api.onrender.com"
USDC = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"


RPC_URLS = ["https://mainnet.base.org", "https://base.llamarpc.com",
            "https://base-rpc.publicnode.com", "https://base.drpc.org"]


def rpc(method, params):
    last = None
    for url in RPC_URLS:
        for _ in range(2):
            try:
                req = urllib.request.Request(url,
                    data=json.dumps({"jsonrpc": "2.0", "id": 1, "method": method,
                                     "params": params}).encode(),
                    headers={"Content-Type": "application/json",
                             "User-Agent": "kristo-buyer-check"})
                with urllib.request.urlopen(req, timeout=40) as r:
                    out = json.load(r)
                if out.get("result") is not None:
                    return out["result"]
                last = out.get("error")
            except Exception as e:
                last = e
                time.sleep(1.5)
    raise RuntimeError(f"no RPC answered: {last}")


def get(url, timeout=120, tries=3, headers=None):
    h = {"Accept": "application/json"}
    if headers:
        h.update(headers)
    last = None
    for _ in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout) as r:
                return r.status, r.read().decode("utf8", "replace"), dict(r.headers)
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf8", "replace"), dict(e.headers)
        except Exception as e:
            last = e
            time.sleep(2)
    return None, f"{type(last).__name__}: {last}", {}


data = "0x70a08231" + payer[2:].rjust(64, "0")
bal = int(rpc("eth_call", [{"to": USDC, "data": data}, "latest"]), 16)
print(f"buyer {payer}")
print(f"USDC balance = {bal} atomic = ${bal/1e6:.6f}\n")


def attempt(path, label):
    st, body, _ = get(BASE + path)
    if st != 402:
        print(f"[{label}] challenge HTTP {st} -- unexpected")
        return
    ch = json.loads(body)
    acc = (ch.get("accepts") or [{}])[0]
    amount = int(acc["amount"])
    nonce = py_secrets.token_bytes(32)
    msg = {"from": payer, "to": acc["payTo"], "value": amount, "validAfter": 0,
           "validBefore": int(time.time()) + 55, "nonce": nonce}
    sig = Account.sign_typed_data(key,
        domain_data={"name": acc["extra"]["name"], "version": acc["extra"]["version"],
                     "chainId": 8453, "verifyingContract": acc["asset"]},
        message_types={"TransferWithAuthorization": [
            {"name": "from", "type": "address"}, {"name": "to", "type": "address"},
            {"name": "value", "type": "uint256"}, {"name": "validAfter", "type": "uint256"},
            {"name": "validBefore", "type": "uint256"}, {"name": "nonce", "type": "bytes32"}]},
        message_data=msg).signature.hex()
    sig = sig if sig.startswith("0x") else "0x" + sig
    payload = {"x402Version": 2, "accepted": dict(acc),
               "payload": {"signature": sig,
                           "authorization": {"from": payer, "to": acc["payTo"],
                                             "value": str(amount), "validAfter": "0",
                                             "validBefore": str(msg["validBefore"]),
                                             "nonce": "0x" + nonce.hex()}}}
    hdr = base64.b64encode(json.dumps(payload, separators=(",", ":")).encode()).decode()
    t0 = time.time()
    st2, txt, h2 = get(BASE + path, headers={"PAYMENT-SIGNATURE": hdr})
    dt = time.time() - t0
    print(f"[{label}] {path}")
    print(f"    price     : {amount} atomic (${amount/1e6:.4f})")
    print(f"    balance   : {bal} atomic (${bal/1e6:.6f})"
          f"   {'CAN afford' if bal >= amount else 'CANNOT afford'}")
    print(f"    response  : HTTP {st2} in {dt:.2f}s")
    if txt.strip().startswith("{"):
        j = json.loads(txt)
        if st2 == 200:
            print(f"    DELIVERED : {len(txt)} bytes, keys={list(j.keys())[:6]}")
        else:
            print(f"    error     : {j.get('error')}")
            print(f"    reason    : {j.get('reason')}")
            print(f"    message   : {j.get('message')}")
    else:
        print(f"    body      : {txt[:300]}")
    print()


attempt("/api/stats", "cannot afford")
attempt("/api/v1/onchain-sales", "cannot afford")
