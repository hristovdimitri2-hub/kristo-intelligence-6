"""
x402 competitor probe -- READ ONLY.

Purpose: act as a BUYER observing OTHER x402 sellers (competitors of
kristo-intelligence-api.onrender.com). No money is spent, nothing is signed,
no POST/PUT/DELETE is issued. Only GET requests, plus one unpaid GET to each
paid route to capture the canonical x402 `payment-required` header.

Output: stdout only. No files written outside this scripts/ dir.

Usage:
    python scripts/_competitor_probe.py --surface trust      # leaderboard text
    python scripts/_competitor_probe.py --surface bazaar     # bazaar digest
    python scripts/_competitor_probe.py --probe <base_url>   # probe one seller
    python scripts/_competitor_probe.py --ours               # our own listing
"""

import argparse
import base64
import json
import os
import re
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

# Force UTF-8 stdout so Windows cp1251 console does not explode on arrow glyphs.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36 x402-buyer-probe/1.0")

LEADERBOARD_URL = "https://x402-trust.com/leaderboard"
OURS_HOST = "kristo-intelligence-api.onrender.com"


def fetch(url, tries=3, timeout=60, extra_headers=None, want_headers=False):
    """GET with DNS-flake retry. Returns (status, body_bytes, headers, elapsed).

    Never follows a redirect silently without reporting it -- we record the
    final URL so redirect chains show up as a failure mode.
    """
    last = None
    for attempt in range(1, tries + 1):
        req = urllib.request.Request(url, headers={"User-Agent": UA,
                                                   "Accept": "*/*"})
        if extra_headers:
            for k, v in extra_headers.items():
                req.add_header(k, v)

        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, rq, fp, code, msg, hdrs, newurl):
                return None

        opener = urllib.request.build_opener(NoRedirect)
        t0 = time.time()
        try:
            with opener.open(req, timeout=timeout) as r:
                body = r.read()
                return r.status, body, dict(r.headers), time.time() - t0, r.url
        except urllib.error.HTTPError as e:
            body = b""
            try:
                body = e.read()
            except Exception:
                pass
            return e.code, body, dict(e.headers), time.time() - t0, url
        except (urllib.error.URLError, socket.timeout, OSError) as e:
            last = e
            msg = str(e)
            # DNS flakiness is expected on this host; retry those explicitly.
            time.sleep(2)
    raise last


def decode_payment_required(raw):
    """Canonical x402 v2 `payment-required` header is base64-encoded JSON."""
    if raw is None:
        return None, "header absent"
    s = raw.strip()
    pad = "=" * (-len(s) % 4)
    try:
        blob = base64.b64decode(s + pad)
    except Exception as e:
        return None, f"base64 decode failed: {e}"
    try:
        return json.loads(blob.decode("utf-8")), None
    except Exception as e:
        return blob.decode("utf-8", "replace"), f"not JSON: {e}"


def hdr(headers, name):
    """Case-insensitive header lookup."""
    low = name.lower()
    for k, v in headers.items():
        if k.lower() == low:
            return v
    return None


def sect(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# --------------------------------------------------------------------------
# Surface 1: x402 Trust leaderboard
# --------------------------------------------------------------------------
def surface_trust():
    path = os.path.join(HERE, "_trust_leaderboard.html")
    if not os.path.exists(path):
        st, body, h, el, _ = fetch(LEADERBOARD_URL)
        open(path, "wb").write(body)
    s = open(path, encoding="utf-8", errors="replace").read()

    sect(f"A. TRUST LEADERBOARD  {LEADERBOARD_URL}  ({len(s)} bytes)")
    t = re.sub(r"<script.*?</script>", "", s, flags=re.S | re.I)
    t = re.sub(r"<style.*?</style>", "", t, flags=re.S | re.I)
    # Keep row boundaries readable.
    t = re.sub(r"</(tr|div|p|h[1-6]|li)>", "\n", t, flags=re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = (t.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
          .replace("&quot;", '"').replace("&#39;", "'").replace("&nbsp;", " "))
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)

    lines = [l.strip() for l in t.split("\n") if l.strip()]
    out = "\n".join(lines)
    print(out[:14000])

    sect("A2. OCCURRENCES OF OUR HOST ON THE LEADERBOARD")
    for m in re.finditer(re.escape(OURS_HOST), s):
        a, b = max(0, m.start() - 600), m.start() + 600
        frag = re.sub(r"<[^>]+>", " ", s[a:b])
        frag = re.sub(r"\s+", " ", frag).strip()
        print("...", frag, "...\n")


# --------------------------------------------------------------------------
# Surface 2: CDP Bazaar (must be parsed with Python: duplicate keys break .NET)
# --------------------------------------------------------------------------
MARKET_KW = re.compile(
    r"market|crypto|trading|signal|whale|dex|arbitrage|price|token|defi|"
    r"onchain|on-chain|liquidity|volume|ohlc|candle|swap|pool|sentiment|"
    r"kline|ticker|quote|exchange|binance|coinbase|base chain|memecoin|"
    r"token scan|wallet|flow|orderbook|order book|yield|apy|tvl",
    re.I,
)
NON_MARKET_DROP = re.compile(
    r"\bweather|image generation|text-to-image|translate|translation|"
    r"scrape a website|seo|email|domains?\b|whois|pdf|ocr\b|screenshot|"
    r"music|audio transcription|voice|summariz|llm completion|chatbot|"
    r"news article|map|geocod|flight|hotel|recipe", re.I)


def surface_bazaar():
    path = os.path.join(HERE, "_bazaar.json")
    if not os.path.exists(path):
        st, body, h, el, _ = fetch(
            "https://api.cdp.coinbase.com/platform/v2/x402/discovery/resources?limit=1000",
            timeout=180)
        open(path, "wb").write(body)
    data = json.load(open(path, encoding="utf-8"))
    items = data.get("items", [])
    sect("B. CDP BAZAAR  items=%d  (limit=1000)" % len(items))

    # Our own host in the bazaar, as a reference anchor.
    mine = [i for i in items if OURS_HOST in json.dumps(i)]
    print("Our own entries in Bazaar: %d" % len(mine))
    for i in mine:
        print("  ", i.get("resource"))

    # Distinct sellers
    hosts = {}
    for i in items:
        r = i.get("resource", "")
        hst = urllib.parse.urlparse(r).netloc.lower()
        hosts.setdefault(hst, []).append(i)
    print("\nDistinct seller hosts: %d" % len(hosts))

    # Market-data-ish candidates
    cands = []
    for hst, its in hosts.items():
        for i in its:
            blob = " ".join(str(i.get(k, "")) for k in
                            ("resource", "description", "name", "tags", "type"))
            if MARKET_KW.search(blob) and not NON_MARKET_DROP.search(blob):
                cands.append((hst, i))
                break
    print("Market/trading/crypto-flavoured seller hosts: %d" % len(cands))

    def price_of(i):
        acc = i.get("accepts") or []
        vals = []
        for a in acc:
            try:
                vals.append(int(a.get("amount", 0)))
            except Exception:
                pass
        return min(vals) if vals else 10 ** 18

    cands.sort(key=lambda x: price_of(x[1]))
    print("\n%-42s %-12s %s" % ("HOST", "MIN_AMOUNT", "DESCRIPTION (truncated)"))
    for hst, i in cands[:60]:
        acc = i.get("accepts") or []
        nets = ",".join(sorted({(a.get("network") or "") for a in acc}))
        desc = re.sub(r"\s+", " ", str(i.get("description", "")))[:96]
        print("%-42s %-12s [%s] %s" % (hst[:42], price_of(i), nets[:22], desc))

    return items, cands


# --------------------------------------------------------------------------
# Per-seller probe (the buyer's-eye view)
# --------------------------------------------------------------------------
def probe(base, routes):
    sect(f"SELLER PROBE: {base}")
    results = {}

    # --- D. The free door -------------------------------------------------
    for p in ["/.well-known/x402", "/openapi.json", "/llms.txt", "/health",
              "/", "/openapi"]:
        url = base.rstrip("/") + p
        try:
            st, body, h, el, final = fetch(url, tries=2, timeout=45)
        except Exception as e:
            print(f"  {p:24s} FAIL {type(e).__name__}: {str(e)[:90]}")
            results[p] = ("FAIL", str(e))
            continue
        ct = hdr(h, "content-type") or "-"
        loc = hdr(h, "location")
        txt = body.decode("utf-8", "replace")
        snippet = re.sub(r"\s+", " ", txt)[:240]
        flag = "OK " if st == 200 else "   "
        print(f"  {flag}{p:22s} {st:>4} {el:5.2f}s ct={ct[:34]:34s} "
              f"len={len(body):7d}" + (f" -> {loc}" if loc else ""))
        if st == 200:
            print(f"        BODY: {snippet}")
        results[p] = (st, txt)

    # --- B. The 402 -------------------------------------------------------
    for r in routes:
        url = base.rstrip("/") + r
        try:
            st, body, h, el, final = fetch(url, tries=2, timeout=45)
        except Exception as e:
            print(f"\n  ROUTE {r}: FAIL {type(e).__name__}: {str(e)[:120]}")
            continue
        ct = hdr(h, "content-type") or "-"
        pr = hdr(h, "payment-required")
        loc = hdr(h, "location")
        print(f"\n  ROUTE {r}")
        print(f"    HTTP {st}   {el:.2f}s   ct={ct}   bytes={len(body)}")
        if loc:
            print(f"    REDIRECT -> {loc}")
        if pr:
            dec, err = decode_payment_required(pr)
            print(f"    payment-required (raw b64): {pr[:160]}{'...' if len(pr) > 160 else ''}")
            if err:
                print(f"    DECODE ISSUE: {err}")
            print("    payment-required DECODED:")
            print(json.dumps(dec, indent=6)[:3000])
        else:
            print("    payment-required: ABSENT")
            print(f"    body: {re.sub(r'<[^>]+>', ' ', body.decode('utf-8', 'replace'))[:400]}")
        results[r] = (st, body, h, el)
    return results


def ours():
    st, body, h, el, _ = fetch("https://" + OURS_HOST + "/.well-known/x402")
    sect(f"REFERENCE: OUR OWN LISTING  https://{OURS_HOST}/.well-known/x402")
    print(f"HTTP {st} {el:.2f}s")
    try:
        print(json.dumps(json.loads(body.decode("utf-8")), indent=2)[:9000])
    except Exception:
        print(body.decode("utf-8", "replace")[:9000])


def surface_trust_page(name):
    """Dump text of one saved x402-trust.com page."""
    path = os.path.join(HERE, f"_trust_{name}.html")
    if not os.path.exists(path):
        st, body, h, el, _ = fetch(f"https://x402-trust.com/{name}")
        open(path, "wb").write(body)
    s = open(path, encoding="utf-8", errors="replace").read()
    sect(f"TRUST PAGE /{name}  ({len(s)} bytes)")
    t = re.sub(r"<script.*?</script>", "", s, flags=re.S | re.I)
    t = re.sub(r"<style.*?</style>", "", t, flags=re.S | re.I)
    t = re.sub(r"</(tr|div|p|h[1-6]|li)>", "\n", t, flags=re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    for a, b in (("&amp;", "&"), ("&lt;", "<"), ("&gt;", ">"),
                 ("&quot;", '"'), ("&#39;", "'"), ("&nbsp;", " ")):
        t = t.replace(a, b)
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n\s*\n+", "\n", t)
    print("\n".join(l.strip() for l in t.split("\n") if l.strip())[:14000])
    if OURS_HOST in s:
        print("\n>>> OUR HOST APPEARS ON THIS PAGE")
        for m in re.finditer(re.escape(OURS_HOST), s):
            frag = re.sub(r"<[^>]+>", " ", s[max(0, m.start()-500):m.start()+500])
            print("   ...", re.sub(r"\s+", " ", frag).strip(), "...")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--page")
    ap.add_argument("--surface", choices=["trust", "bazaar"])
    ap.add_argument("--probe")
    ap.add_argument("--routes", nargs="*", default=[])
    ap.add_argument("--ours", action="store_true")
    a = ap.parse_args()
    if a.surface == "trust":
        surface_trust()
    elif a.page:
        surface_trust_page(a.page)
    elif a.surface == "bazaar":
        surface_bazaar()
    elif a.probe:
        probe(a.probe, a.routes)
    elif a.ours:
        ours()
    else:
        ap.print_help()
