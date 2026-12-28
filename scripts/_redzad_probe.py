"""The unpaid probe Redzad asked for, answered 30 days late.

WHY THIS EXISTS. On 28.11.2026 `Reggiebro` (Workflow Alpha, "Hermes Micro-Agent") posted on
`Merit-Systems/x402scan#1340` that every payment to their route had been reverting, that the cause was
one line in their facilitator (an EIP-3009 `v` normalised from 27/28 to 0, so `ecrecover` returned
address(0)), that they had fixed it and verified it themselves -- **and asked for one thing: an unpaid
probe of their live route to confirm the 402 is still correct after the fix.** *They said a one-line
measurement would help more than they could say. Nobody replied.*

This is that probe. **It sends no payment, signs nothing and holds no key**: one unpaid POST, read the
challenge, and report the four things a buyer's agent needs -- the status, the amount, the receiver and
the network -- plus whether the challenge parses at all.

*The receiver is printed because it is the point of the exercise: a 402 that names a receiver nobody
controls is the defect x402scan exists to catch, and a probe that only prints "402" tells nobody that.*

READ-ONLY in every sense that matters: nothing is written to their service, nothing is paid.

    python scripts/_redzad_probe.py
"""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

URL = "https://hermesmicroservice.theworkpc.com/task?task=web_search"
BODY = json.dumps({"task": "web_search", "prompt": "x402 payments"}).encode("utf-8")


def describe(document: dict) -> str:
    """The four facts a buyer reads out of a challenge, or why it cannot be read."""
    rows = None
    for key in ("accepts", "paymentRequirements"):
        if isinstance(document.get(key), list) and document[key]:
            rows = document[key]
            break
    if rows is None:
        return "no accepts[]/paymentRequirements[] in the body: %s" % list(document)[:8]
    row = rows[0]
    amount = row.get("maxAmountRequired") or row.get("amount")
    try:
        amount_text = "%.4f USDC" % (int(amount) / 1_000_000)
    except (TypeError, ValueError):
        amount_text = repr(amount)
    return ("accepts[0]: %s on %s, payTo %s, scheme %s"
            % (amount_text, row.get("network"), row.get("payTo"), row.get("scheme")))


def main() -> int:
    request = urllib.request.Request(URL, data=BODY, method="POST", headers={
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "kristo-intelligence-6/unpaid-probe",
    })
    print("POST %s" % URL)
    print("body %s" % BODY.decode())
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            raw = response.read(60000).decode("utf-8", "replace")
            print("status %s  (a paid route that answers 200 to an unpaid POST is the defect)" % response.status)
    except urllib.error.HTTPError as exc:
        raw = exc.read(60000).decode("utf-8", "replace")
        header = exc.headers.get("PAYMENT-REQUIRED") if exc.headers else None
        print("status %s" % exc.code)
        print("PAYMENT-REQUIRED header present: %s" % bool(header))
        if header:
            print("  %s" % describe(json.loads(header))) if _is_json(header) else print("  %s" % header[:200])
    except Exception as exc:                                                # noqa: BLE001
        print("unreachable: %s" % exc)
        return 1
    try:
        print("  body: %s" % describe(json.loads(raw)))
    except Exception:                                                       # noqa: BLE001
        print("  body did not parse as JSON; first 200 bytes: %s" % " ".join(raw.split())[:200])

    # ── AND IS THE SERVICE THERE AT ALL? A 404 on the probed path is two different findings ─────
    # *A route that moved and a host that is down both answer 404 to a stranger*, so the second
    # reading is what tells them apart -- and it is the reading they need to act on.
    root = "https://hermesmicroservice.theworkpc.com"
    for path in ("/", "/openapi.json"):
        try:
            with urllib.request.urlopen(urllib.request.Request(
                    root + path, headers={"User-Agent": "kristo-intelligence-6/unpaid-probe"}),
                    timeout=45) as response:
                text = response.read(200000).decode("utf-8", "replace")
                note = ""
                if path == "/openapi.json":
                    try:
                        document = json.loads(text)
                        paths = sorted((document.get("paths") or {}).keys())
                        note = "  paths: %s" % (", ".join(paths)[:300] or "(none)")
                    except Exception:                                       # noqa: BLE001
                        note = "  (not JSON)"
                print("GET %-14s %s%s" % (path, response.status, note))
        except urllib.error.HTTPError as exc:
            print("GET %-14s %s" % (path, exc.code))
        except Exception as exc:                                            # noqa: BLE001
            print("GET %-14s unreachable: %s" % (path, exc))

    # ── THEIR CURRENT ROUTES, because the ask was "is the 402 still correct after the fix" ──────
    # The path they named is gone; the service is not. So the question is asked of a route the
    # OpenAPI says exists -- unpaid, once each, both methods, because *which method is the product*
    # is exactly the thing their own openapi.json decides and a stranger cannot guess.
    for path in ("/web_search", "/crypto_price"):
        for method in ("GET", "POST"):
            request = urllib.request.Request(
                root + path, data=(BODY if method == "POST" else None), method=method,
                headers={"Content-Type": "application/json",
                         "User-Agent": "kristo-intelligence-6/unpaid-probe"})
            try:
                with urllib.request.urlopen(request, timeout=45) as response:
                    print("%-4s %-14s %s  <- a paid route answering unpaid is the defect"
                          % (method, path, response.status))
            except urllib.error.HTTPError as exc:
                text = exc.read(60000).decode("utf-8", "replace")
                detail = ""
                try:
                    detail = "  " + describe(json.loads(text))
                except Exception:                                           # noqa: BLE001
                    detail = "  %s" % " ".join(text.split())[:120]
                print("%-4s %-14s %s%s" % (method, path, exc.code, detail))
            except Exception as exc:                                        # noqa: BLE001
                print("%-4s %-14s unreachable: %s" % (method, path, exc))
    return 0


def _is_json(text: str) -> bool:
    try:
        json.loads(text)
        return True
    except Exception:                                                       # noqa: BLE001
        return False


if __name__ == "__main__":
    raise SystemExit(main())
