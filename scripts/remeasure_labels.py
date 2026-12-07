"""Re-measure the behavioural payer labels whose own evidence window has expired.

WHY THIS EXISTS. `PAYER_EVIDENCE` in `scripts/competitor_recon.py` stores, beside
each behavioural label, the date it was measured and the window it was measured
over. `stale_labels()` retires a label when `measured_on + window` has passed, and
the public `/api/v1/settlement-classes` prints each expired label with its date and
how many days overdue it is. Five crawler labels are currently overdue — two of
them since September — because their windows were computed with the old 2.0 s block
divisor and therefore covered a tenth of the chain range they named. The labels are
not wrong; they simply cannot be defended by the measurement that produced them any
more, and this is the scan that produces new ones.

WHAT IT REFUSES TO DO. It will not emit evidence from a window it did not read.
`_get_logs_adaptive` reports `complete=False` with the exact ranges it failed to
read, and any label in that state is reported as UNMEASURED rather than given a
fresh date. A partial read written up as a measurement is the failure this whole
field exists to prevent.

THE RPC IS NEVER PRINTED. Production's `BASE_RPC_URL` is a Coinbase CDP endpoint
whose path carries the credential. The URL is redacted to scheme+host everywhere.

Usage:
    python scripts/remeasure_labels.py --dry-run
    python scripts/remeasure_labels.py --json-out /tmp/labels.json
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import time
import urllib.request
from datetime import datetime, timezone
from urllib.parse import urlparse

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

# ── Our own output is UTF-8, wherever this runs ─────────────────────────────
# The lines below carry em-dashes, and a Windows PIPE (which is what
# `capture_output=True` is) encodes stdout with the LOCALE code page — cp1252
# here — so each one went out as a single 0x97 byte. The reader decodes UTF-8,
# which is what CI's runner is, and got `UnicodeDecodeError: 'utf-8' codec can't
# decode byte 0x97` instead of the exit code it was checking. The alarm was fine
# and the alarm's OUTPUT was unreadable, which for a script whose contract is an
# exit code plus one line of English is the same as being broken at the three
# places that read it: `tests/test_label_window_alarm.py`, the daily workflow
# log, and an operator piping it to a file. A console is unaffected — Python
# already talks to a real console in UTF-8.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from scripts.competitor_recon import (  # noqa: E402
    DEFAULT_RPC,
    PAYER_EVIDENCE,
    fingerprint_payer,
    incomplete_evidence,
    stale_labels,
)

REPO = pathlib.Path(__file__).resolve().parents[1]
RENDER_SERVICE = "srv-d9maroe7bikc73adkaug"

# The CDP node refuses a range above 100,000 blocks and above 20,000 results. A
# SENDER filter matches a handful of logs, so the range is the binding limit and
# 50,000-block chunks turn a 30-day window into ~260 requests instead of 13,000.
CHUNK_BLOCKS = 50_000


def redact(url: str) -> str:
    parts = urlparse(url)
    return "%s://%s/...(%d chars)" % (parts.scheme, parts.netloc, len(url))


def rpc_from_render() -> str:
    """Read BASE_RPC_URL out of the production service's environment."""
    key_file = REPO / "secrets" / "render_api_key.txt"
    if not key_file.exists():
        return ""
    key = key_file.read_text(encoding="utf-8").strip()
    req = urllib.request.Request(
        "https://api.render.com/v1/services/%s/env-vars?limit=100" % RENDER_SERVICE,
        headers={"Authorization": "Bearer %s" % key, "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:  # noqa: BLE001
        print("[warn] could not read the Render env: %s" % exc)
        return ""
    for item in data:
        ev = item.get("envVar", item)
        if ev.get("key") == "BASE_RPC_URL":
            return ev.get("value") or ""
    return ""


def resolve_rpc(explicit: str) -> str:
    import os
    if explicit:
        return explicit
    if os.getenv("BASE_RPC_URL"):
        return os.environ["BASE_RPC_URL"]
    from_render = rpc_from_render()
    if from_render:
        return from_render
    return DEFAULT_RPC


def main() -> int:
    ap = argparse.ArgumentParser(description="Re-measure expired payer labels")
    ap.add_argument("--rpc", default="", help="explicit RPC (never printed)")
    ap.add_argument("--today", default="", help="YYYY-MM-DD, for a fixed clock")
    ap.add_argument("--json-out", default="", help="write the report here")
    ap.add_argument("--dry-run", action="store_true",
                    help="list what would be re-measured and stop")
    ap.add_argument("--check", action="store_true",
                    help="exit 1 if any behavioural label is outside its window; "
                         "offline, so a scheduled job can run it")
    args = ap.parse_args()

    today = args.today or datetime.now(timezone.utc).date().isoformat()
    stale = stale_labels(today)

    # AND THE CLAIMS THAT CAN NEVER EXPIRE, ADDED 07.12.2026.
    #
    # `incomplete_evidence()` was written before this — its docstring names the exact label and
    # explains that a claim with a date but no window "cannot expire at all, which is worse than
    # stale, because the rule can never retire it". It was **published on `/api/dashboard/data`
    # and pinned by a test that asserted the gap was PRESENT** — `assert gaps ==
    # {"market_crawler_6777": ["window"]}` — and **this alarm never called it.** So the hole was
    # named in a docstring, displayed on a dashboard and guarded by a test, and the one thing
    # that could have closed it was silence.
    #
    # **A test that fixes a defect as the expected state prevents the defect from being fixed.**
    # The alarm now fails on an incomplete claim exactly as it fails on an expired one, and the
    # test requires none.
    incomplete = incomplete_evidence()

    if not stale and not incomplete:
        print("no expired behavioural labels on %s — nothing to re-measure" % today)
        return 0

    if incomplete:
        print("behavioural labels that CANNOT expire, because they never had a window: %d"
              % len(incomplete))
        for entry in incomplete:
            print("  %-22s %s  missing: %s"
                  % (entry["label"], entry["address"], ", ".join(entry["missing"])))
        print()

    if not stale:
        if args.check:
            print("FAIL: %d behavioural label(s) have no window, so no rule can retire them."
                  % len(incomplete))
            print("Write the window the measurement was taken over into PAYER_EVIDENCE in")
            print("  scripts/competitor_recon.py — the note beside the label usually states it.")
            return 1
        return 0

    print("expired behavioural labels on %s: %d" % (today, len(stale)))
    for entry in stale:
        print("  %-22s %s  window %sd  expired %s (%d days overdue)"
              % (entry["label"], entry["address"], entry["window_days"],
                 entry["expired_on"], entry["days_overdue"]))
    print()
    # A label is a published claim about behaviour, and its window is the whole of
    # what makes it true. Past the window the claim is not weakened, it is FALSE —
    # and the failure mode is silence, because nothing on the site changes when a
    # window lapses. This is the exit code that makes the silence audible: a
    # scheduled run that goes red sends mail to the inbox the session reads first.
    if args.check:
        print("FAIL: %d behavioural label(s) are running on evidence that expired."
              % len(stale))
        # THE REMEDY IS TWO STEPS AND THE MESSAGE USED TO NAME ONE.
        # It said "Re-measure with: python scripts/remeasure_labels.py" — and that
        # script MEASURES AND PRINTS. The date and the counts have to be written back
        # into `PAYER_EVIDENCE` in `scripts/competitor_recon.py` by hand, because a
        # label is a dated claim in the source and a script that rewrote its own
        # evidence could silently keep a false claim alive. On 06.12.2026 this message
        # was followed, the measurement was taken, the check still failed, and the
        # reason was this missing second step. **A gate whose printed remedy does not
        # clear it teaches the reader to ignore the gate.**
        print("Re-measure with: python scripts/remeasure_labels.py")
        print("THEN write the new date and counts into PAYER_EVIDENCE in")
        print("  scripts/competitor_recon.py — the script measures, it does not")
        print("  rewrite its own evidence, and this check will stay red until the")
        print("  label itself carries the new measurement.")
        return 1
    if args.dry_run:
        print("dry run: nothing measured")
        return 0

    rpc = resolve_rpc(args.rpc)
    print("rpc  %s" % redact(rpc))
    print("chunk %s blocks, sender-filtered" % f"{CHUNK_BLOCKS:,}")
    print()

    measured = []
    unmeasured = []
    for entry in stale:
        address = entry["address"]
        days = int(entry["window_days"])
        print("--- %s  %s  window %sd ---" % (entry["label"], address, days))
        started = time.monotonic()
        fp = fingerprint_payer(rpc, address, days=days, chunk_size=CHUNK_BLOCKS)
        elapsed = time.monotonic() - started
        print("    receivers=%s  transfers=%s  usdc=%s  %s  in %.0fs"
              % (fp["distinct_receivers"], fp["total_txs"], fp["total_usdc"],
                 fp["classification"], elapsed))
        print("    blocks %s  complete=%s" % (fp["scan_blocks"], fp["scan_complete"]))
        if not fp["scan_complete"]:
            # Refuse the label. An unread window is not a measurement, and this is
            # the exact thing the label field was built to stop being published.
            print("    REFUSED: the scan did not read the whole window; "
                  "%d range(s) failed" % len(fp["scan_failed_ranges"]))
            unmeasured.append({"label": entry["label"], "address": address,
                               "reason": "incomplete_scan",
                               "failed_ranges": fp["scan_failed_ranges"],
                               "scan_blocks": fp["scan_blocks"]})
            continue
        measured.append({
            "label": entry["label"],
            "address": address,
            "measured_on": today,
            "window_days": days,
            "receivers": fp["distinct_receivers"],
            "transfers": fp["total_txs"],
            "usdc": fp["total_usdc"],
            "classification": fp["classification"],
            "scan_blocks": fp["scan_blocks"],
            "seconds": round(elapsed, 1),
            "was": {"measured_on": entry["measured_on"],
                    "window_days": entry["window_days"],
                    "window_effective_days": entry["window_effective_days"],
                    "receivers": PAYER_EVIDENCE[address].get("receivers"),
                    "transfers": PAYER_EVIDENCE[address].get("transfers")},
        })
        print()

    print()
    print("=" * 78)
    print("MEASURED: %d   REFUSED: %d" % (len(measured), len(unmeasured)))
    for record in measured:
        was = record["was"]
        print("  %-22s %4d receivers (was %s over an effective %s d), "
              "%5d transfers (was %s)"
              % (record["label"], record["receivers"], was["receivers"],
                 was["window_effective_days"] or was["window_days"],
                 record["transfers"], was["transfers"]))
    for record in unmeasured:
        print("  %-22s REFUSED (%s)" % (record["label"], record["reason"]))

    report = {"measured_on": today, "rpc": redact(rpc),
              "measured": measured, "unmeasured": unmeasured}
    if args.json_out:
        pathlib.Path(args.json_out).write_text(
            json.dumps(report, indent=2) + "\n", encoding="utf-8")
        print("\nwrote %s" % args.json_out)
    return 0 if measured else 3


if __name__ == "__main__":
    sys.exit(main())
