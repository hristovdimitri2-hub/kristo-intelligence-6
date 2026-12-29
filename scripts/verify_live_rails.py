"""Wait for the deployed service to publish the Arc rail, then prove Base is unchanged."""
import base64
import json
import sys
import time
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = "https://kristo-intelligence-api.onrender.com"
UA = {"User-Agent": "kristo-intelligence-read-only"}
#: The Base entry as it was published BEFORE Arc existed — the same literal the
#: test suite refuses any edit to.
BASE_ENTRY = {
    "scheme": "exact",
    "network": "eip155:8453",
    "amount": "10000",
    "payTo": "0xB4FcF8ef52b5DC275924AeD2baE94FE6cb7fC844",
    "asset": "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913",
    "maxTimeoutSeconds": 60,
    "extra": {"name": "USD Coin", "version": "2"},
}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.status, resp.read().decode("utf-8", "replace"), dict(resp.headers)
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace"), dict(exc.headers)


for attempt in range(1, 21):
    status, body, headers = get(BASE + "/api/v1/signal")
    if status != 402:
        print("attempt %-2d HTTP %s (deploy in flight?)" % (attempt, status))
        time.sleep(30)
        continue
    doc = json.loads(body)
    accepts = doc.get("accepts") or []
    nets = [a.get("network") for a in accepts]
    print("attempt %-2d live accepts -> %s" % (attempt, nets))
    if "eip155:5042" not in nets:
        print("        Arc not deployed yet; waiting")
        time.sleep(30)
        continue

    print("\nARC IS LIVE on the deployed service.")
    for entry in accepts:
        print("   %-14s amount=%-8s asset=%s extra=%s"
              % (entry.get("network"), entry.get("amount"), entry.get("asset"),
                 entry.get("extra")))

    # 1. Base is byte-identical to the pre-Arc literal.
    print("\nBase entry identical to the pre-Arc literal: %s"
          % (accepts[0] == BASE_ENTRY))

    # 2. Both rails survive the header, which is the authoritative form.
    raw = headers.get("PAYMENT-REQUIRED") or headers.get("payment-required")
    if raw:
        pad = "=" * (-len(raw) % 4)
        hdr = json.loads(base64.b64decode(raw + pad).decode("utf-8", "replace"))
        hdr_nets = [a.get("network") for a in (hdr.get("accepts") or [])]
        print("PAYMENT-REQUIRED header carries : %s" % hdr_nets)
        print("header agrees with the body     : %s" % (hdr_nets == nets))

    # 3. The discovery card publishes the same rails.
    status, card_body, _ = get(BASE + "/.well-known/x402")
    card = json.loads(card_body)
    ends = card.get("endpoints") or []
    rails = {tuple(a.get("network") for a in (e.get("accepts") or [])) for e in ends}
    print("card endpoints                  : %d, rails seen: %s"
          % (len(ends), sorted(rails)))
    aliases = card.get("aliases") or []
    alias_rails = {tuple(a.get("network") for a in (e.get("accepts") or []))
                   for e in aliases}
    print("card aliases                    : %d, rails seen: %s"
          % (len(aliases), sorted(alias_rails)))
    break
else:
    print("gave up waiting for the deploy")
