"""What our data inventory actually holds today, read from the service's own free surfaces.

WHY THIS EXISTS. `docs/DATA_INVENTORY_AND_EXPANSION.md` was written on 31.12.2026 because the owner
said the thing we sell is data — *"the most important thing we will sell is data"* — and no page
named the sources. **That page names the sources; this script measures the stock.** Its recommendation
is "stop deleting, start accumulating", and a recommendation without a number is a preference.

So it reads only FREE surfaces (`/health`, `/api/v1/settlements/export`, `/api/v1/forecasts`,
`/api/v1/refusal-census`, `/api/v1/settlement-classes`), never a paid one, and prints per stream:
rows held, the window they cover, rows per day, and what happens to the stream.

**It also checks the export against itself**, because the first version of this script printed
`delivered 0` for all 227 rows by looking for a field the document does not have — *a confident zero
invented by the reader, which is this project's most repeated defect.* It now reads the counts the
document publishes (`delivered_count`, `settled_count`, `settled_not_delivered_count`,
`digest.rows_count`) and **recomputes each from the rows, exiting non-zero if they disagree.**

**The finding it is written to make visible:** the two largest streams — the request log and the
whale events — are deleted on a 30-day timer and **neither publishes how many rows it holds.** The
only number `/health` carries about them is a deletion count. *A stream whose size is visible only
through its deletions is a stream we cannot say we are accumulating.*

Read-only. Nothing is written anywhere. Run:

    python scripts/data_inventory_today.py
    python scripts/data_inventory_today.py --base http://127.0.0.1:5000
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from datetime import datetime, timezone

DEFAULT_BASE = "https://kristo-intelligence-api.onrender.com"
TIMEOUT = 120
ATTEMPTS = 3


def get(base: str, path: str):
    """Fetch one free surface. Returns (status, payload_or_error_text).

    Retried on transport failure, because the first run of this script reported the settlements
    export as "unreadable" after a single 60-second timeout while the same route answered the next
    minute — *one timeout is a measurement of one attempt, not of the surface.*
    """
    url = base.rstrip("/") + path
    last = ""
    for attempt in range(1, ATTEMPTS + 1):
        request = urllib.request.Request(url, headers={"User-Agent": "kristo-inventory/1.0"})
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                raw = response.read().decode("utf-8", "replace")
                status = response.status
        except Exception as exc:  # noqa: BLE001 - the failure is the report
            last = "%s (attempt %d/%d)" % (exc, attempt, ATTEMPTS)
            continue
        try:
            return status, json.loads(raw)
        except ValueError:
            return status, raw
    return None, last


def rows_of(payload, *keys) -> list:
    """The first of `keys` that holds a list. Never guesses a shape."""
    if not isinstance(payload, dict):
        return []
    for key in keys:
        value = payload.get(key)
        if isinstance(value, list):
            return value
    return []


def day_counts(rows: list, *keys) -> dict:
    """Rows per UTC day, from the first of `keys` present in each row."""
    counts: dict = {}
    for row in rows:
        if not isinstance(row, dict):
            continue
        stamp = None
        for key in keys:
            if row.get(key):
                stamp = str(row[key])
                break
        if not stamp:
            continue
        counts[stamp[:10]] = counts.get(stamp[:10], 0) + 1
    return counts


def span(counts: dict) -> str:
    if not counts:
        return "no dated rows"
    days = sorted(counts)
    return "%s .. %s (%d day(s) with rows)" % (days[0], days[-1], len(days))


def per_day(counts: dict) -> str:
    if not counts:
        return "—"
    days = sorted(counts)
    try:
        first = datetime.fromisoformat(days[0]).replace(tzinfo=timezone.utc)
        last = datetime.fromisoformat(days[-1]).replace(tzinfo=timezone.utc)
    except ValueError:
        return "—"
    covered = max(1, (last - first).days + 1)
    return "%.1f" % (sum(counts.values()) / covered)


def line(stream: str, held: str, covers: str, rate: str, fate: str) -> str:
    return "%-32s %-11s %-38s %-9s %s" % (stream, held, covers, rate, fate)


def _export_section(base: str, problems: list) -> None:
    status, export = get(base, "/api/v1/settlements/export")
    if not isinstance(export, dict):
        print(line("payment_guards (settlements)", "unreadable", str(export)[:60], "—", "KEPT"))
        problems.append("/api/v1/settlements/export unreadable: %s" % str(export)[:120])
        return
    rows = rows_of(export, "rows")
    counts = day_counts(rows, "settled_at")
    digest = export.get("digest") or {}
    print(line("payment_guards (settlements)", str(len(rows)), span(counts), per_day(counts),
               "KEPT — ours, published with a digest"))

    # The document publishes its own counts. Recompute each from the rows and refuse to agree blindly.
    recomputed = {
        "count": len(rows),
        "settled_count": sum(1 for r in rows if isinstance(r, dict) and r.get("settled")),
        "delivered_count": sum(1 for r in rows if isinstance(r, dict) and r.get("delivered")),
        "settled_not_delivered_count": sum(
            1 for r in rows if isinstance(r, dict)
            and r.get("settled") and not r.get("delivered")),
    }
    for key, value in sorted(recomputed.items()):
        published = export.get(key)
        flag = "ok" if published == value else "MISMATCH published=%s recomputed=%s" % (published, value)
        if published != value:
            problems.append("settlements export %s: %s" % (key, flag))
        print("    %-28s %s" % (key, flag))
    published_rows_count = digest.get("rows_count")
    if published_rows_count != len(rows):
        problems.append("digest.rows_count=%s but %d rows" % (published_rows_count, len(rows)))
    print("    as_of %s · digest.rows_count %s · rows_sha256 %s…"
          % (export.get("as_of"), published_rows_count,
             str(digest.get("rows_sha256"))[:16]))
    print("    row fields: %s" % ", ".join(export.get("row_fields") or []))
    coverage = export.get("coverage") or {}
    print("    coverage names: %s" % ", ".join(sorted(coverage)))
    print("    the payer's address is absent from the rows by rule: payer_addresses=%s"
          % (json.dumps(export.get("payer_addresses"))[:60]))


def _forecast_section(base: str, problems: list) -> None:
    status, payload = get(base, "/api/v1/forecasts")
    if not isinstance(payload, dict):
        print(line("forecasts (our own history)", "unreadable", str(payload)[:60], "—", "KEPT"))
        problems.append("/api/v1/forecasts unreadable: %s" % str(payload)[:120])
        return
    rows = rows_of(payload, "forecasts")
    statuses: dict = {}
    for row in rows:
        if isinstance(row, dict):
            key = str(row.get("status") or "?")
            statuses[key] = statuses.get(key, 0) + 1
    made = day_counts(rows, "made_on")
    print(line("forecasts (our own history)", str(payload.get("count") or len(rows)),
               "made %s" % span(made) if made else "made_on not published",
               per_day(made) if made else "—", "KEPT — ours, resolved by theirs"))
    print("    status: %s · generated_at %s" % (json.dumps(statuses, sort_keys=True),
                                                payload.get("generated_at")))
    if payload.get("count") not in (None, len(rows)):
        problems.append("forecasts: count=%s but %d rows" % (payload.get("count"), len(rows)))


def _refusal_section(base: str, problems: list) -> None:
    status, payload = get(base, "/api/v1/refusal-census")
    if not isinstance(payload, dict):
        print(line("payment_attempts (refusals)", "unreadable", str(payload)[:60], "—", "KEPT"))
        problems.append("/api/v1/refusal-census unreadable: %s" % str(payload)[:120])
        return
    totals = payload.get("totals") or {}
    window = payload.get("window") or {}
    print(line("payment_attempts (refusals)",
               str(totals.get("rows") or totals.get("attempts") or "totals below"),
               "%s day(s), since %s" % (window.get("days"),
                                        str(window.get("since"))[:19]),
               "—", "KEPT — ours"))
    print("    totals: %s" % json.dumps(totals, sort_keys=True))
    print("    by outcome: %s" % json.dumps(payload.get("by_outcome") or {}, sort_keys=True))
    print("    recorded_since %s — the window cannot reach before it, and the payload says so: %d thing(s)"
          % (window.get("recorded_since"), len(payload.get("cannot_say") or [])))


def _class_section(base: str, problems: list) -> None:
    status, payload = get(base, "/api/v1/settlement-classes")
    if not isinstance(payload, dict):
        problems.append("/api/v1/settlement-classes unreadable: %s" % str(payload)[:120])
        return
    for row in rows_of(payload, "classes"):
        print(line("  class: %s" % row.get("class"), str(row.get("settlements")),
                   "%s distinct payer(s)" % row.get("distinct_payers"), "—",
                   "%s USDC" % row.get("usdc")))


def _deletion_section(base: str, problems: list) -> None:
    status, health = get(base, "/health")
    print()
    print("WHAT WE DELETE, and the only number we have about it")
    if not isinstance(health, dict):
        print("  /health unreadable: %s" % str(health)[:120])
        problems.append("/health unreadable: %s" % str(health)[:120])
        return
    retention = health.get("retention") or {}
    rollup = health.get("rollup") or {}
    print("  request_log + whaleflow_events   DELETED at 30 days "
          "(WHALE_RETENTION_DAYS_DEFAULT / REQUEST_LOG_RETENTION_DAYS_DEFAULT)")
    print("  /health retention: removed %s row(s), last run %s, age %.2f h, overdue %s"
          % (retention.get("removed"), str(retention.get("last_run_at"))[:19],
             float(retention.get("age_hours") or 0), retention.get("overdue")))
    # ── the half that does NOT get deleted (added 31.12.2026) ─────────────────
    # `request_log_daily`: one permanent row per day, path, source, status and traffic-class, written
    # BEFORE the deletion. **Without this block the line above reads as "we delete who asked us what";
    # with it, the honest reading is "we delete the rows and keep the count".**
    print("  WHAT SURVIVES: request_log_daily — never deleted")
    print("  /health rollup: ok=%s, %s %s in %s bucket(s), last run %s, age %.2f h%s"
          % (rollup.get("ok"), rollup.get("counted"), rollup.get("unit"),
             rollup.get("buckets"), str(rollup.get("last_run_at"))[:19],
             float(rollup.get("age_hours") or 0),
             "" if rollup.get("ok") else "  <-- FAILED, so NOTHING is being deleted"))
    if rollup.get("reason"):
        print("  rollup reason: %s" % rollup.get("reason"))
    # ── the whale half (added 31.12.2026, the same day and for the same reason as the traffic half) ──
    # `whaleflow_daily`: one permanent row per day AND per threshold, because "whale" is a property of a
    # bar rather than of a transfer. **The threshold is printed with the count**: *53 movements is a
    # quiet day at $5M and a broken scanner at $50k, and a number without its bar cannot tell them
    # apart.*
    whale = health.get("whale_rollup") or {}
    print("  WHAT SURVIVES: whaleflow_daily — never deleted, one row per day PER THRESHOLD")
    print("  /health whale_rollup: ok=%s, %s %s in %s bucket(s), last run %s, age %.2f h%s"
          % (whale.get("ok"), whale.get("counted"), whale.get("unit"),
             whale.get("buckets"), str(whale.get("last_run_at"))[:19],
             float(whale.get("age_hours") or 0),
             "" if whale.get("ok") else "  <-- FAILED, so the whale rows are NOT being deleted"))
    if whale.get("reason"):
        print("  whale rollup reason: %s" % whale.get("reason"))
    if retention.get("reason"):
        print("  retention reason: %s" % retention.get("reason"))
    database = health.get("database") or {}
    chain = health.get("blockchain") or {}
    print("  database: %s ready=%s · chain: %s ready=%s · status: %s"
          % (database.get("backend"), database.get("ready"),
             chain.get("network"), chain.get("ready"), health.get("status")))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default=DEFAULT_BASE)
    args = parser.parse_args()
    base = args.base
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    problems: list = []

    print("The data inventory as of %s" % now)
    print("read from the service's own FREE surfaces at %s" % base)
    print()
    print(line("stream", "rows held", "window it covers", "rows/day", "what happens to it"))
    print("-" * 130)

    _export_section(base, problems)
    print()
    _forecast_section(base, problems)
    print()
    _refusal_section(base, problems)
    print()
    _class_section(base, problems)
    _deletion_section(base, problems)

    print()
    print("Rows that live only on Base can be re-read from Base. What cannot be re-created is what we")
    print("took from someone else's \"now\", and our own judgements about it — and that is the half that")
    print("is deleted on a timer. See docs/DATA_INVENTORY_AND_EXPANSION.md.")

    if problems:
        print()
        print("PROBLEMS (%d) — a published number did not match its own rows, or a surface was unreadable:"
              % len(problems))
        for problem in problems:
            print("  * %s" % problem)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
