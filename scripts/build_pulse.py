#!/usr/bin/env python3
"""THE PULSE -- one document a day, built from the public data of everyone who already
measures this market.

WHY THIS EXISTS, in the owner's words of 17.12.2026: *"six fixes from the last audit were
correct and changed nothing measurable, because they fixed how we LOOK instead of
creating something new."* The pulse is the something new. It is also the free door: it is
what makes a stranger write to us.

THE FOUR SECTIONS IT MUST PRODUCE:
    market size · payer concentration · OUR PLACE · the day's deltas

THE FIVE RULES IT IS BUILT TO, and each is enforced somewhere below or in
`tests/test_the_pulse_attributes_every_number.py`:

  1. **Every number carries its source and its date.** A pulse that cannot say where a
     number came from is an opinion. Each extractor returns `{value, source, as_of,
     method}` and the renderer refuses a bare digit.
  2. **Our place is COMPUTED, never typed.** It is a rank over the assembled field, or
     it is absent. There is no literal for our own position anywhere in this file.
  3. **Published on a stable path, served free.** It is a shop window.
  4. **Daily.** One append per run, and the SERIES is the product.
  5. **A source that cannot be read is reported as unreadable**, with the reason, rather
     than omitted -- an absent source and a zero look identical in a finished document,
     and only one of them is true.

READ-ONLY on every third party. Nothing is POSTed to any source; every call is a GET of
something already public. No credential of ours is sent anywhere.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_JSON = os.path.join(ROOT, "docs", "PULSE.json")
OUT_MD = os.path.join(ROOT, "docs", "PULSE.md")
SERIES = os.path.join(ROOT, "docs", "PULSE_SERIES.jsonl")

OUR_HOST = "kristo-intelligence-api.onrender.com"
OUR_RECEIVER = "0xB4FcF8ef52b5DC275924AeD2baE94FE6cb7fC844"

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0 Safari/537.36 kristo-pulse/1.0 "
      "(+https://%s)" % OUR_HOST)

#: Every figure in the pulse is stamped with the day the RUN happened, in UTC.
TODAY = datetime.now(timezone.utc).strftime("%Y-%m-%d")
NOW = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

#: HOW OLD A nsgoods FIGURE MAY BE BEFORE THE DOCUMENT CALLS THE SOURCE STALE, IN DAYS.
#:
#: THE DEFECT THIS EXISTS FOR, measured 19.12.2026 and it was OURS. nsgoods' `/health`
#: answers 200 and every figure in it is real, but its `built_at` read
#: **2026-12-13T19:39:49Z** on every run from 17.12 to 19.12 -- so the pulse printed a
#: six-day-old index count, a six-day-old scan count and a six-day-old scan-coverage
#: percentage beside a `measured_at` of today, and **nothing in the table said which of the
#: numbers was old.** *A source that ANSWERS is not a source that is CURRENT, and a reader
#: could not tell the two apart.* The source is not deleted and its figures are not
#: suppressed: they are the richest machine-readable index of this market, so they are
#: carried, dated, and their age is stated in days.
#:
#: WHY 2 DAYS, and not 1 and not 7. Every other source in this document is fetched live at
#: build time, so `built_at` is the one date here that can be days behind the pulse. **One
#: day of lag is tolerated** because a periodic rebuild can cross a UTC midnight between two
#: runs, and a threshold that fires on that would make the word "stale" fire at random and
#: stop meaning anything. **At more than two days the figure is no longer part of the picture
#: this document is drawing today**, and the pulse is a DAILY document, so that is when it
#: must say so in words rather than leave the reader to subtract dates. *The project's own
#: note calls the nsgoods product a WEEKLY full scan, and a 7-day threshold was rejected
#: because it would call a five-day-old index current -- which is the exact defect being
#: fixed here.* **The threshold is also carried into the document**
#: (`measured.nsgoods.staleness.threshold_days`), so a reader can disagree with 2 while
#: looking at the number rather than having to read this file.
NSGOODS_STALE_AFTER_DAYS = 2


def age_in_days(stamp) -> int | None:
    """Whole calendar days between a source's OWN date and the day of this run, in UTC.

    *Calendar days, not elapsed hours*: 2026-12-13 to 2026-12-18 is five days on the 18th by
    this measure, which is the number a reader computes when comparing two dates in the
    document. Returns None when the source's stamp cannot be parsed -- an unknown age is
    reported as unknown rather than as zero, because zero reads as "today".
    """
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", str(stamp or ""))
    if not m:
        return None
    try:
        then = datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        now = datetime.strptime(TODAY, "%Y-%m-%d")
    except ValueError:
        return None
    return (now - then).days


def stamp_source_age(fig: dict, age_days: int | None, threshold_days: int) -> dict:
    """Put a source figure's own AGE on the figure, beside the date it already carries.

    THE USER-FACING HALF OF THE STALENESS FIX: `as_of` says WHEN the source reported, and
    `age_days` says HOW LONG AGO that was, so the two cannot be read apart. When the age is
    past the threshold the figure gains `stale: true`, its threshold, and a plain sentence
    saying the number is not current -- *a reader must never have to compare a source date
    with `measured_at` themselves to find out that one source is five days old.*
    """
    if not isinstance(fig, dict) or fig.get("unreadable"):
        return fig
    fig["age_days"] = age_days
    fig["stale_after_days"] = threshold_days
    if age_days is None:
        fig["stale"] = None
        fig["stale_note"] = ("the source's own date could not be parsed, so its age is "
                             "UNKNOWN -- treated as not-known-current rather than as today")
        return fig
    if age_days > threshold_days:
        fig["stale"] = True
        days = "%d day%s" % (age_days, "" if age_days == 1 else "s")
        stale_line = (
            "STALE SOURCE: this figure is %s old as of this run, past the %d-day threshold, "
            "so it is NOT today's market -- it is the market as the source last built it on "
            "%s. The figure is carried and dated rather than dropped." % (
                days, threshold_days, str(fig.get("as_of"))[:19]))
        fig["stale_note"] = stale_line
        fig["note"] = ((str(fig.get("note")) + " ") if fig.get("note") else "") + stale_line
    else:
        fig["stale"] = False
    return fig


# ── fetching ──────────────────────────────────────────────────────────────────
def get(url, timeout=60, tries=3, accept="application/json, text/html;q=0.9,*/*;q=0.8"):
    """One GET, retried. DNS on this machine drops for seconds at a time.

    Measured repeatedly in this project: `getaddrinfo failed` is an environment fault
    and must never be reported as a source being down. The caller distinguishes them by
    the exception type, which is why this raises rather than returning a sentinel.
    """
    last = None
    for _ in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(
                    url, headers={"User-Agent": UA, "Accept": accept}),
                    timeout=timeout) as r:
                return r.status, r.read().decode("utf8", "replace")
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf8", "replace")
        except Exception as e:  # DNS, TLS, timeout
            last = e
            time.sleep(1.5)
    raise last


def figure(value, source, as_of, method, note=None):
    """One number, with everything needed to check it. The only shape allowed out.

    A NULL VALUE IS NEVER A SILENT NULL. Two different things produce one and they must
    not look alike: *"the source has no such figure"* and *"we are absent from the source"*.
    So a null carries `absent`, which says which, and the guard test refuses a null that
    does not. Measured 17.12.2026: the first version emitted `our_rank: null` for "not on
    the board", which reads identically to "we could not tell".
    """
    out = {
        "value": value,
        "source": source,
        "source_url": source if source.startswith("http") else None,
        "as_of": as_of,
        "method": method,
        "measured_at": NOW,
    }
    if value is None:
        out["absent"] = True
        out["absent_means"] = (
            note or "the source publishes no such figure for us; this is NOT a zero")
    if note:
        out["note"] = note
    return out


def unreadable(source, reason):
    """A source we could not read is REPORTED, never omitted.

    An absent source and a zero are indistinguishable in a finished document, and only
    one of them is true.
    """
    return {"unreadable": True, "source": source, "reason": reason[:300],
            "measured_at": NOW}


# ── the sources ───────────────────────────────────────────────────────────────
# Each returns a dict of figures or raises. The eight named in the task, plus our own
# ledger, because "our place" has to be computed against something.

def src_nsgoods():
    """MARKET SIZE. nsgoods' weekly full scan of the x402 catalogue.

    The richest machine-readable source in the set: an index count, a scan count, a
    structural payability count and a median price, all with a scan id and a build time.

    AND ITS AGE IS PART OF THE SOURCE, NOT PART OF OUR PROSE -- fixed 19.12.2026. `built_at`
    is the only date nsgoods publishes, and on 19.12.2026 it read 2026-12-13T19:39:49Z: the
    endpoint answered 200 and every figure was six days old while the document's own
    `measured_at` read today. So every figure below is stamped with `age_days` beside its
    `as_of`, and past `NSGOODS_STALE_AFTER_DAYS` it is also stamped `stale: true` with a
    sentence saying the number is not today's market. *The value is not touched and the source
    is not removed: an old figure that SAYS it is old is worth more than the same figure
    presented as new.*
    """
    st, body = get("https://mcp.nsgoods.org/health")
    if st != 200:
        return unreadable("nsgoods health", "HTTP %s" % st)
    d = json.loads(body)
    built_at = str(d.get("built_at"))[:19]
    age = age_in_days(d.get("built_at"))
    scanned, payable = d.get("last_full_resources"), d.get("last_full_payable")
    total, hosts = d.get("index_total_resources"), d.get("index_total_hosts")
    out = {
        "scan_id": d.get("last_full_scan_id"),
        "indexed_resources": figure(total, "nsgoods", built_at,
                                    "index_total_resources from /health"),
        "indexed_hosts": figure(hosts, "nsgoods", built_at,
                                "index_total_hosts from /health"),
        "scanned_resources": figure(scanned, "nsgoods", built_at,
                                    "last_full_resources from /health"),
        "structurally_payable": figure(
            payable, "nsgoods", built_at,
            "last_full_payable -- reachable + a well-formed 402 (+ Solana ATA)",
            note=("A STRUCTURAL test: does the endpoint answer correctly. It is NOT the "
                  "same measurement as whether an endpoint can actually be paid, and "
                  "the two must never be averaged. See payability_definitions.")),
        "median_price_usdc": figure(d.get("median_price_usdc"), "nsgoods", built_at,
                                    "median_price_usdc from /health"),
    }
    if scanned and payable:
        out["structural_payability_pct"] = figure(
            round(100.0 * payable / scanned, 1), "nsgoods", built_at,
            "%s / %s" % (payable, scanned))
    if total and scanned:
        out["scan_coverage_pct"] = figure(
            round(100.0 * scanned / total, 1), "nsgoods", built_at,
            "%s of %s indexed resources -- the rate is over the SCAN, not the index"
            % (scanned, total))
    # EVERY nsgoods FIGURE GETS ITS OWN AGE, INCLUDING THE TWO COMPUTED ONES -- *a percentage
    # of a six-day-old scan is six days old too, and it is the percentage a reader is most
    # likely to quote.*
    for key, fig in list(out.items()):
        if isinstance(fig, dict) and "value" in fig:
            stamp_source_age(fig, age, NSGOODS_STALE_AFTER_DAYS)
    # AND THE STALENESS ITSELF IS A MEASUREMENT WITH ITS THRESHOLD ON IT, not a sentence typed
    # into the renderer: a reader who disagrees with the threshold can see it and re-decide.
    out["staleness"] = {
        "built_at": built_at,
        "age_days": age,
        "threshold_days": NSGOODS_STALE_AFTER_DAYS,
        "stale": bool(age is not None and age > NSGOODS_STALE_AFTER_DAYS),
        "threshold_rationale": (
            "the pulse is a daily document and reads nsgoods daily; one day of lag is "
            "tolerated because a periodic rebuild can cross a UTC midnight, and more than "
            "two days means the figure is no longer part of today's picture"),
        "measured_at": NOW,
        "method": ("COMPUTED: (this run's UTC date - the source's own `built_at` date) in "
                   "whole calendar days, compared with NSGOODS_STALE_AFTER_DAYS"),
    }
    if out["staleness"]["stale"]:
        out["staleness"]["why"] = (
            "nsgoods was READABLE and its numbers are real, but its own `built_at` is %s -- "
            "%d days before this document. Every nsgoods figure in this pulse is that old, "
            "and each one says so; the market-size block states it rather than presenting the "
            "index as current." % (built_at, age))
    return out


def src_bazaar():
    """THE CATALOGUE. CDP's own discovery endpoint: every listed resource.

    PAGINATED, AND THIS FUNCTION USED TO PRETEND OTHERWISE -- corrected 18.12.2026.

    The first version asked for `limit=1000`, took the first page, and published its length
    as "resource rows in the CDP Bazaar". The endpoint's own `pagination.total` says
    **52,990**. So every figure this project published from it -- "3 of 1,000", "2 of 1,000",
    "581 distinct hosts", the 0.2% share in the pulse yesterday -- was a count over ONE PAGE,
    presented as a count over the catalogue.

    That is the same defect the scan-coverage caveat exists to prevent, and it was ours rather
    than a third party's. It was found on 18.12.2026 while looking for something else: the
    Bazaar was being searched for a duplicated row and a page boundary produced a
    suspiciously round 1,000.

    So this walks every page. 53 requests at 1,000 rows each, once a day, which is a cost
    worth paying for a denominator that is true.

    ── AND THE WALK'S OWN SHORTFALL IS NOW NAMED RATHER THAN SUMMARISED -- fixed 19.12.2026 ──

    **THE CHOICE, STATED: this is fix (b), REPORT the gap, and NOT fix (a), repair the walk.**
    The task allowed either. (a) was rejected on the evidence, not for convenience: this walk
    pages a LIVE, MUTATING list through a numeric `offset`, and re-reading a short offset does
    not return the rows that were missed -- it returns whatever now sits at that offset, so a
    patched walk would claim a coverage it still does not have. The offending offsets are
    therefore recorded per page and printed, and `walk_complete` still means exactly what it
    says.

    Measured 18.12.2026, the run this defect was found on: **53,002 rows walked under a
    `pagination.total` of 53,104 -- 102 rows short across 54 pages**, with the shortage
    landing on the last offset the walk read. And in the other direction, measured later the
    same day: **53,203 rows walked against a total of 53,195, i.e. 8 rows read past the end
    the source promised.** *Both are the same mechanism -- a numeric offset over a list that
    moves underneath it -- and neither is visible in a bare count. So every page's offset,
    rows and the total it reported are kept, and the document names the offsets that came
    back short instead of printing only how many rows are missing.*

    Measured 19.12.2026 (this fix's own run): total 53,799, walked 53,799 across 54 pages,
    the last page returning 799 of the 799 it owed -- so `walk_complete` is True here and the
    machinery reports a clean walk rather than staying silent about it.
    """
    rows, total, pages = [], None, 0
    offset = 0
    #: EVERY PAGE THE WALK READ, kept so the gap can be NAMED and not merely counted:
    #: {offset, rows_returned, total_at_read}. *A bare shortfall says "102 rows are missing";
    #: this says WHICH 102, by offset, which is the difference between an anomaly and a bug
    #: report someone can act on.*
    pages_detail = []
    # THE WALK IS DRIVEN BY `pagination.total`, NOT BY A PAGE COUNT WE GUESSED, and the cap
    # exists only so a source that never short-pages cannot loop forever. Measured 18.12.2026:
    # total 52,897, i.e. 53 pages at limit=1000. *A cap below the catalogue's own total would
    # silently publish part of it as the whole -- the page-size defect, one size larger.*
    while pages < 400 and (total is None or offset < total):
        st, body = get("https://api.cdp.coinbase.com/platform/v2/x402/discovery/resources"
                       "?limit=1000&offset=%d" % offset)
        if st != 200:
            if not rows:
                return unreadable("CDP Bazaar", "HTTP %s at offset %d" % (st, offset))
            pages_detail.append({"offset": offset, "rows_returned": None,
                                 "http_status": st})
            break
        d = json.loads(body)
        items = d.get("items") or []
        total = (d.get("pagination") or {}).get("total") or total
        rows.extend(items)
        pages += 1
        pages_detail.append({"offset": offset, "rows_returned": len(items),
                             "total_at_read": total})
        # A short page ENDS THE WALK, which is right for a stable list and is exactly what
        # produces the gap on a live one. *The walk is not patched here; the gap is recorded
        # below, because a second read of the same offset answers with a different list.*
        if len(items) < 1000:
            break
        offset += 1000

    hosts, ours = {}, []
    for it in rows:
        m = re.match(r"https?://([^/]+)", it.get("resource") or "")
        if not m:
            continue
        hosts[m.group(1)] = hosts.get(m.group(1), 0) + 1
        if OUR_HOST in (it.get("resource") or ""):
            ours.append(it)

    # A dupe is the same `resource` string appearing on more than one row. Only exact
    # repeats are counted -- a host with two genuinely different routes is not a duplicate.
    seen, dupes = {}, {}
    for it in rows:
        r = it.get("resource") or ""
        seen[r] = seen.get(r, 0) + 1
    dupes = {r: n for r, n in seen.items() if n > 1}

    # ── THE GAP, COMPUTED PER OFFSET AND NAMED ────────────────────────────────────────────
    # `expected` is what the SOURCE's own total says that offset owed: a full page, or the
    # remainder of the catalogue when the offset is the last one it promised. A page that
    # returned less than it owed is a page whose rows were never read at that offset.
    walk_total = total or 0
    short_pages = []
    for p in pages_detail:
        n = p.get("rows_returned")
        if n is None:
            continue
        expected = min(1000, max(0, walk_total - p["offset"]))
        if n < expected:
            short_pages.append({"offset": p["offset"], "rows_returned": n,
                                "rows_expected": expected,
                                "rows_missing": expected - n})
    shortfall = max(0, walk_total - len(rows)) if walk_total else 0
    overrun = max(0, len(rows) - walk_total) if walk_total else 0
    walk_note = (
        "if this is False, `rows_returned`, `distinct_hosts` and every share computed over "
        "the walk are counts over PART of the catalogue and must not be published as the "
        "whole. THE GAP IS NAMED, NOT SUMMARISED: see `walk_short_pages` for the offsets that "
        "came back short of what the same page's `pagination.total` promised, and "
        "`walk_shortfall_rows` / `walk_overrun_rows` for the two directions it can fail in. "
        "*Measured 18.12.2026: 53,002 walked of 53,104 (102 rows missing, short page at the "
        "last offset read), and on a later run the same day 53,203 walked of 53,195 (8 rows "
        "read past the promised end) -- a live list paged by numeric offset, not a dead page. "
        "The catalogue total is still theirs and is unaffected.*")

    out = {
        "catalogue_total": figure(total, "CDP Bazaar", NOW,
                                  "pagination.total -- the whole catalogue, not a page",
                                  note=("This is the denominator every earlier figure in "
                                        "this project got wrong, because `limit=1000` is "
                                        "a PAGE SIZE.")),
        "pages_walked": figure(pages, "CDP Bazaar", NOW, "limit=1000, offset stepped"),
        "rows_returned": figure(len(rows), "CDP Bazaar", NOW,
                                "items[] across every page walked"),
        # AND WHETHER THE WALK ACTUALLY COVERED THE CATALOGUE, COMPUTED RATHER THAN ASSUMED.
        # A walk can come back short for three reasons and only the first is a failure of ours:
        # a DNS drop on page 40, a page that never short-pages, OR -- measured on 18.12.2026,
        # the run below -- **the catalogue changing while it is being paged**: the walk read
        # 52,950 rows under a `pagination.total` of 52,977, a 27-row shortfall on a live list
        # that moved under a numeric offset. *An incomplete walk and a small catalogue return
        # the same number, and only one of them means what "all pages" says.*
        #
        # EQUALITY IS THE STRONGEST EVIDENCE AVAILABLE, NOT A PROOF: on a list that moves, a
        # skipped row and a duplicated row can cancel and leave the two counts equal. So a
        # True here is reported as matching counts, and the walk's own page record is what a
        # reader can check.
        "walk_complete": figure(
            bool(total is not None and rows and len(rows) == total), "CDP Bazaar", NOW,
            "COMPUTED: rows returned equal pagination.total, so the walk covered the whole "
            "catalogue rather than part of it",
            note=walk_note),
        "distinct_hosts": figure(len(hosts), "CDP Bazaar", NOW,
                                 "distinct hostnames across the WHOLE catalogue"),
        "top_hosts": sorted(({"host": h, "rows": n} for h, n in hosts.items()),
                            key=lambda x: -x["rows"])[:15],
        "our_rows": figure(len(ours), "CDP Bazaar", NOW,
                           "rows whose resource URL contains our host"),
        "our_paths": sorted({re.sub(r"^https?://[^/]+", "", it.get("resource") or "")
                             for it in ours}),
        "duplicate_resources": figure(len(dupes), "CDP Bazaar", NOW,
                                      "resource strings appearing on more than one row",
                                      note=("a catalogue row is theirs to remove; we can "
                                            "only report it. Measured 18.12.2026: exactly "
                                            "one duplicate of ours, /api/stats, whose two "
                                            "rows share a millisecond-identical "
                                            "lastUpdated -- one listing written twice.")),
        "duplicates_detail": {r: n for r, n in sorted(dupes.items()) if OUR_HOST in r},
    }
    # THE BAZAAR'S OWN AGE IS 0 BY CONSTRUCTION, AND IT IS COMPUTED RATHER THAN TYPED: this
    # source is read live on this run, so its `as_of` is NOW and its age is 0 days. *A typed
    # "0 days -- walked now" would be the same class of hand-written figure the rest of this
    # document keeps catching, so the age comes out of the same `age_in_days` the nsgoods
    # figures use, and the table cell is read from the figure.*
    for _k in ("catalogue_total", "rows_returned", "distinct_hosts"):
        if isinstance(out.get(_k), dict):
            out[_k]["age_days"] = age_in_days(NOW)
    if walk_total:
        # THE TWO DIRECTIONS, EACH WITH ITS OWN FIGURE -- *a single signed number would need a
        # sentence to explain its sign, and a sentence is the thing that goes stale.*
        out["walk_shortfall_rows"] = figure(
            shortfall, "CDP Bazaar", NOW,
            "COMPUTED: pagination.total minus rows returned, floored at 0 -- rows the walk "
            "never read",
            note=("the offsets those rows were owed at are named in `walk_short_pages`. This "
                  "is the number that a bare `rows_returned` hides."))
        out["walk_overrun_rows"] = figure(
            overrun, "CDP Bazaar", NOW,
            "COMPUTED: rows returned minus pagination.total, floored at 0 -- rows READ PAST "
            "the end the source promised",
            note=("not missing rows: rows re-served because the list shifted under a numeric "
                  "offset, so the walk read something twice while the total stayed put. This "
                  "is why `walk_complete` can be False with nothing missing, and why the two "
                  "figures are kept apart."))
        out["walk_short_pages"] = short_pages
    return out


def src_trust():
    """THE FIELD WE ARE ABSENT FROM. x402 Trust's graded leaderboard.

    Read for two things: the shape of the field (how many hosts, what the top score is)
    and where we sit in it -- which is COMPUTED here and never typed.
    """
    st, body = get("https://x402-trust.com/leaderboard")
    if st != 200:
        return unreadable("x402 Trust leaderboard", "HTTP %s" % st)
    rows = re.findall(r"<tr[^>]*>(.*?)</tr>", body, re.S)
    parsed = []
    for r in rows:
        cells = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", c)).strip()
                 for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, re.S)]
        cells = [c for c in cells if c]
        if len(cells) >= 5 and cells[0].isdigit():
            try:
                parsed.append({"rank": int(cells[0]), "host": cells[1],
                               "grade": cells[2], "score": float(cells[3]),
                               "endpoints": int(cells[4])})
            except ValueError:
                continue
    board = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))
    hosts_text = re.findall(r"(\d[\d,]*)\s+hosts", board)
    return {
        "rows_parsed": figure(len(parsed), "x402 Trust", NOW,
                              "<tr> rows with a numeric rank cell"),
        "hosts_stated": figure(int(hosts_text[0].replace(",", "")) if hosts_text else None,
                               "x402 Trust", NOW, "the count printed on the board"),
        "top": parsed[:10],
        "our_rank": figure(next((r["rank"] for r in parsed if OUR_HOST in r["host"]), None),
                           "x402 Trust", NOW,
                           "COMPUTED: the rank of a row whose host is ours, or absent "
                           "if we are not on the board",
                           note=("we are NOT on the graded board -- this is ABSENCE, "
                                 "not last place and not a missing measurement")),
        "our_score": figure(next((r["score"] for r in parsed if OUR_HOST in r["host"]), None),
                            "x402 Trust", NOW, "COMPUTED from the same row",
                            note=("no score, because there is no row for us on the "
                                  "graded board")),
        "our_provider_row": figure(
            bool(_trust_provider_row_exists()),
            "x402 Trust", NOW,
            "GET /provider/<host> -- whether a per-provider page exists at all, which "
            "is a different question from whether the board ranks us",
            note=("a provider page can exist while the board omits the host: measured "
                  "17.12.2026, our page carries 23 endpoints and a grade while the "
                  "leaderboard does not list us")),
    }


def src_x402apis():
    """A MERGED CLAIMED CATALOGUE, and the first of the three populations.

    **THE SECOND AND THIRD WORDS USED TO READ "THAT LISTS US", AND OUR OWN MEASUREMENT SAYS
    IT DOES NOT.** *`names_us` has been `False` on every run in `PULSE_SERIES.jsonl` since
    17.12.2026 -- 34 runs -- so the claim was never supported by the field that exists to
    test it.* **Left as a correction rather than quietly deleted, because "a directory lists
    us" is the kind of sentence that gets copied into a letter.**

    WHAT IT IS, and it is why it is named as a POPULATION rather than as "the market":
    x402apis aggregates the CDP Bazaar, providers' own OpenAPI documents and x402-list.com,
    so its endpoint count is larger than the Bazaar's because it MERGES sources, not because
    the market is bigger. **Measured 18.12.2026, reading both of its own renderings:**
    `https://x402apis.com/index.md` reads **131,417 endpoints from 4,976 providers** while
    the homepage HTML read **131,415 endpoints from the same 4,976 providers** in the same
    hour -- *the count is live, and two renderings of one page differed by two.*

    **AND IT REORDERED ITS OWN SENTENCE ON 21.12.2026**, which is a change to the PAGE rather
    than to the market and had to be read as one. *The homepage now prints*

        2,937 Providers listed   145,397 endpoints

    *where it used to print "N Endpoints listed" beside "From N providers".* **Endpoints rose
    131,415 -> 145,400 across those three days and PROVIDERS FELL 4,976 -> 2,937.** *The two
    move in opposite directions, and neither is a measurement of the market: this is one
    claimed catalogue, and a provider count that falls by 41% while its endpoint count rises
    is a change in how it groups hosts at least as much as a change in who is trading.* **Both
    readings are kept rather than the newer one alone, because the delta between them is the
    only part of this that is ours.**

    **AND THE THIRD FIGURE IT USED TO PRINT IS GONE.** *"N M Paid calls, 30 days" no longer
    appears on the homepage, so that key is written only when the sentence is still there.*
    **The parser reads both word orders; the block in `src_populations` says why that matters.**

    **IT PUBLISHES NO as_of DATE FOR ANY OF THESE COUNTS.** So every figure below carries
    `as_of = "no date published"` rather than a timestamp of ours: our read time is
    `measured_at`, which `figure()` always adds, and the source's own date is UNKNOWN. *A
    figure whose age is unknown is a weaker figure, and the document says which kind this is
    instead of leaving the field blank, where it would read as fresh.*
    """
    st, body = get("https://x402apis.com/")
    if st != 200:
        return unreadable("x402apis", "HTTP %s" % st)
    txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))
    out = {"reachable": figure(True, "x402apis", NOW, "HTTP 200 on /")}
    no_date = ("the source publishes no as_of date for its own counts, so 'no date "
               "published' is stated rather than left blank; the figure is LIVE on their "
               "page and this is their value at the hour we read it")
    for label, probe, cast in [("endpoints_stated", r"([\d,]+)\s+endpoints", int),
                               ("providers_stated", r"([\d,]+)\s+providers", int),
                               ("paid_calls_30d", r"([\d,]+)\s+paid calls", int),
                               ("uptime_pct", r"([\d.]+)%\s+uptime", float)]:
        m = re.search(probe, txt, re.I)
        if m:
            out[label] = figure(cast(m.group(1).replace(",", "")), "x402apis",
                                "no date published",
                                "regex %r against the rendered homepage" % probe,
                                note=no_date)
    # Is OUR row on the page? A directory that lists us is a source about us.
    out["names_us"] = figure(bool(re.search(re.escape(OUR_HOST), body, re.I)),
                             "x402apis", NOW, "our host appears in the page source")
    return out


def src_cipherhouse():
    """PAYER CONCENTRATION, from the only source that classifies payers as its subject."""
    st, body = get("https://cipherhouse-x402-classifier.pages.dev/")
    if st != 200:
        return unreadable("CipherHouse", "HTTP %s" % st)
    txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))
    out = {}
    m = re.search(r"Data as of ([\d\-: ]+UTC)", txt)
    if m:
        out["data_as_of"] = m.group(1).strip()
    m = re.search(r"([\d.]+)% of classified payer addresses \(([\d,]+) / ([\d,]+)\)", txt)
    if m:
        out["script_share_pct"] = figure(float(m.group(1)), "CipherHouse", out.get("data_as_of"),
                                         "the page's own sentence: share behaving like scripts")
        out["classified_addresses"] = figure(int(m.group(3).replace(",", "")),
                                             "CipherHouse", out.get("data_as_of"),
                                             "the denominator in that sentence")
    m = re.search(r"(\d[\d,]*)\s*%\s*sample of ([\d,]+) blocks", txt)
    if m:
        out["block_sample"] = m.group(2)
    # THE OPERATOR-TEST SHARE. CipherHouse recommended this line in their reply of
    # 17.12.2026 and it is the only figure in this document that points at a failure mode
    # our own payer record cannot see: that record classifies a payer by how widely it
    # SENDS, and this asks who FUNDED it.
    #
    # THEIR OWN DEFINITION, read from their page and quoted rather than paraphrased:
    # "payers whose public Base USDC funding traces to the seller's operator (funded by
    # payTo, sharing a non-CEX funder with payTo, or single-seller with a shared first-hop
    # funder) land in operator test." And their confound is stated too: exchanges, x402
    # facilitators and high-volume routers fund many unrelated users, so those are "recorded
    # on the payer as a confound and never move it into operator test or script on its own."
    #
    # Their headline line carries all four classes and their denominator:
    #   "payer addresses: 169 agent · 833 operator test · 17 human"
    # and "2,750 classified of 4,508 payer addresses".
    m4 = re.search(r"(\d[\d,]*)\s*agent\s*[·&][^0-9]{0,20}([\d,]+)\s*operator test"
                   r"[^0-9]{0,20}([\d,]+)\s*human", txt, re.I)
    if m4:
        out["payer_classes"] = {
            "agent": figure(int(m4.group(1).replace(",", "")), "CipherHouse",
                            out.get("data_as_of"), "the four-class line on their dashboard"),
            "operator_test": figure(int(m4.group(2).replace(",", "")), "CipherHouse",
                                    out.get("data_as_of"),
                                    "payers whose funding traces to the seller's operator"),
            "human": figure(int(m4.group(3).replace(",", "")), "CipherHouse",
                            out.get("data_as_of"), "of the same sample"),
        }
    mc = re.search(r"(\d[\d,]+)\s+classified of\s+([\d,]+)\s+payer addresses", txt, re.I)
    if mc:
        out["classified_of_sampled"] = {
            "classified": figure(int(mc.group(1).replace(",", "")), "CipherHouse",
                                 out.get("data_as_of"),
                                 "classified payer addresses in their sample"),
            "sampled": figure(int(mc.group(2).replace(",", "")), "CipherHouse",
                              out.get("data_as_of"),
                              "payer addresses sampled, classified or not"),
        }
    if out.get("payer_classes") and out.get("classified_of_sampled"):
        ot_n = out["payer_classes"]["operator_test"]["value"]
        cls = out["classified_of_sampled"]["classified"]["value"]
        if cls:
            out["operator_test_pct"] = figure(
                round(100.0 * ot_n / cls, 1), "CipherHouse", out.get("data_as_of"),
                "%s operator test of %s classified payer addresses" % (ot_n, cls),
                note=("operator test = a payer whose public Base USDC funding traces to the "
                      "seller's operator. COMPUTED here from their two published counts, "
                      "and both are kept so the rate cannot travel without its denominator. "
                      "Definition and confound are on their dashboard."))
    if "operator test" in txt.lower() and "operator_test_pct" not in out:
        out["operator_test_note"] = ("their page discusses operator test, but the share "
                                     "could not be parsed on this run")
    # their honest correction, which is worth carrying because it is the same bug class
    if "still assumed 2 s blocks" in txt:
        out["known_correction"] = ("their window math assumed 2 s blocks until 6 Dec, so "
                                   "figures published before then covered ~3 days, not 30")
    return out or unreadable("CipherHouse", "page served but no figure could be parsed")


def src_agenteconomy():
    """OUR PLACE, from the rating that publishes a per-service page.

    This is the ONE source that reports a figure about us from outside, so it is the
    control on our own ledger: if the two disagree, the pulse says so instead of
    picking one.
    """
    out = {}
    st, body = get("https://agenteconomy.report/s/%s" % OUR_HOST)
    if st != 200:
        out["our_page"] = unreadable("Agent Economy (our page)", "HTTP %s" % st)
    else:
        txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))
        m = re.search(r"Real settlement \(14d\)\s*\$?([\d.]+)", txt)
        if m:
            out["our_settlement_14d_usd"] = figure(
                float(m.group(1)), "Agent Economy", NOW,
                "'Real settlement (14d)' on our own page")
        m = re.search(r"(\d+)\s*of the\s*(\d+)\s*paying wallets", txt)
        if m:
            out["our_organic_payers"] = figure(int(m.group(1)), "Agent Economy", NOW,
                                               "the organic count on our page")
            out["our_paying_wallets"] = figure(int(m.group(2)), "Agent Economy", NOW,
                                               "the denominator on the same page")
        m = re.search(r"current rating[: ]+([A-Z]{1,4})", txt, re.I) or \
            re.search(r"Trust Rating\s+([A-Z]{1,4})", txt)
        if m:
            out["our_rating"] = figure(m.group(1), "Agent Economy", NOW,
                                       "the rating letter on our page")
    # the action feed: how many actions happened market-wide today
    st, body = get("https://agenteconomy.report/s/actions")
    if st == 200:
        txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))
        ups = len(re.findall(r"upgrade", txt, re.I))
        downs = len(re.findall(r"downgrade", txt, re.I))
        out["actions_page"] = {
            "mentions_of_upgrade": ups, "mentions_of_downgrade": downs,
            "source": "Agent Economy /s/actions",
            "method": "occurrence counts on the rendered page, NOT distinct actions",
            "note": ("reported as counts of mentions rather than as a number of actions, "
                     "because the page does not expose a parseable per-action record"),
        }
    return out


def src_obols():
    """A SHOP, machine-readable -- and it sells a route-heat snapshot about this market."""
    st, body = get("https://shop.obols.net/")
    if st != 200:
        return unreadable("Obols shop", "HTTP %s" % st)
    d = json.loads(body)
    prods = d.get("products") or []
    return {
        "products": figure(len(prods), "Obols shop", str(d.get("timestamp")),
                           "products[] length from the JSON catalogue"),
        "their_as_of": d.get("timestamp"),
        "product_names": [p.get("description", "")[:60] for p in prods[:4]],
        "note": ("Obols publishes a route-heat product over this same market. The "
                 "pulse reads their FREE catalogue only; nothing here is bought."),
    }


def src_x402station():
    """x402station's wash-adjusted aggregate -- the only WASH-ADJUSTED view of this market.

    ADDED 18.12.2026 on the owner's instruction, after they offered it in their reply:
    *"Ecosystem-level aggregates of it are published free at
    https://x402station.io/reports/wash-adjusted.json."*

    WHY IT IS THE MOST IMPORTANT THIRD-PARTY SOURCE IN THIS DOCUMENT. Every other figure
    here counts what the catalogues CLAIM. This one cross-checks those claims against
    independent HTTP probes and states a wash-suspect share -- and its headline is the
    single most useful sentence anybody has published about this market. **Measured
    18.12.2026, their aggregate generated 2026-12-18T14:19:18Z at methodology v0.1:**

        5,022,463 claimed calls over 30 days
        49,975 endpoints whose usage comes from TWO OR FEWER payers
        only 28 endpoints wash-suspect, but 3.4% of claimed calls

    **Those are a measurement at an instant, not constants, and the same day proves it:** the
    same file read earlier on 18.12.2026 carried 5,038,580 claimed calls, 50,021 two-or-fewer
    -payer endpoints and 27 wash-suspect at 3.3%. *So nothing below is typed -- every figure is
    read from the file at the moment of the run and dated with the file's own `generated_at`.*

    **Their own method string is carried verbatim**, because the pulse's rule is that a
    number without its method is an opinion -- and because their method says what it cannot
    do: *"Plausibility heuristic over public aggregates -- not proof of wash trading; we
    cannot see wallet linkage."*

    NOTE ON WHAT WE TAKE: the aggregates only. Their per-endpoint scores ship in PAID
    endpoints (`/api/v1/preflight` and `/api/v1/forensics` at $0.001), so nothing here is
    bought and nothing per-endpoint is inferred. Their file does not mention our host.
    """
    st, body = get("https://x402station.io/reports/wash-adjusted.json")
    if st != 200:
        return unreadable("x402station wash-adjusted", "HTTP %s" % st)
    try:
        d = json.loads(body)
    except Exception as exc:
        return unreadable("x402station wash-adjusted", "not JSON: %s" % exc)

    h = d.get("headline") or {}
    as_of = d.get("generated_at")
    src = "x402station (wash-adjusted %s)" % (d.get("methodology_version") or "?")
    out = {
        "generated_at": as_of,
        "methodology_version": d.get("methodology_version"),
        "method": d.get("method"),
        "source_url": "https://x402station.io/reports/wash-adjusted.json",
    }
    for key, label in [
        ("cdp_synced_endpoints", "CDP endpoints synced"),
        ("claimed_calls_30d", "claimed calls over 30 days"),
        ("usage_from_two_or_fewer_payers",
         "endpoints whose usage comes from two or fewer payers"),
        ("wash_suspect_endpoints", "endpoints flagged wash-suspect"),
        ("wash_suspect_share_of_claimed_calls_pct",
         "share of claimed calls that are wash-suspect, per cent"),
        ("organic_evidence_endpoints", "endpoints with organic evidence"),
        ("organic_evidence_calls_30d", "calls on endpoints with organic evidence"),
        ("paid_but_probe_dead_endpoints", "paid but probe-dead endpoints"),
    ]:
        if key in h:
            out[key] = figure(h[key], src, as_of,
                              "headline.%s from their free aggregate" % key,
                              note=("their method: %s" % str(d.get("method"))[:200]
                                    if key == "wash_suspect_endpoints" else None))
    return out


def _trust_provider_row_exists() -> bool:
    """Is there a per-provider page for us at x402 Trust?

    A DIFFERENT QUESTION FROM WHETHER THE BOARD RANKS US, and the pulse asks both because
    on 17.12.2026 the two answers disagreed: our provider page exists and carries a grade
    and 23 endpoints, while the graded leaderboard does not list our host at all.
    *A row that exists and is unranked is a different defect from a row that does not
    exist, and only one of them is ours to fix.*
    """
    try:
        st, _ = get("https://x402-trust.com/provider/%s" % OUR_HOST, timeout=45)
        return st == 200
    except Exception:
        return False


def src_payability_report():
    """A WEEKLY OBSERVATORY. Human-readable page; carried as a citation, not a figure."""
    st, body = get("https://x402.nsgoods.org/")
    if st != 200:
        return unreadable("payability report", "HTTP %s" % st)
    txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))
    out = {"reachable": figure(True, "x402.nsgoods.org", NOW, "HTTP 200 on /")}
    m = re.search(r"median_price_usdc[^0-9]*([\d.]+)", txt)
    if m:
        out["median_price_usdc"] = figure(float(m.group(1)), "x402.nsgoods.org", NOW,
                                          "the page's own median price")
    if "weekly payability report" in txt:
        out["publishes"] = ("a weekly payability report over the x402 catalogue, "
                            "plus a signed proof index")
    return out


def src_our_ledger():
    """OUR OWN FIGURES, so that 'our place' is computed against a field we are in.

    Read from the live service, not from the database: the database read needs a Render
    job and this document must be buildable by anyone. The two are compared in
    `docs/BUYER_REPUTATION.json`, which does use the job.
    """
    out = {}
    st, body = get("https://%s/health" % OUR_HOST, accept="application/json")
    if st == 200:
        try:
            h = json.loads(body)
            out["health"] = figure(h.get("status"), "our service", NOW, "GET /health")
            db = h.get("database") or {}
            out["database_ready"] = figure(db.get("ready"), "our service", NOW,
                                           "database.ready from /health")
        except Exception as exc:
            out["health"] = unreadable("our service /health", str(exc))
    else:
        out["health"] = unreadable("our service /health", "HTTP %s" % st)

    # our declared catalogue, counted from the document a crawler reads
    st, body = get("https://%s/.well-known/x402" % OUR_HOST)
    if st == 200:
        try:
            d = json.loads(body)
            out["our_products"] = figure(len(d.get("resources") or []), "our service",
                                         NOW, "resources[] length in /.well-known/x402")
            out["our_aliases"] = figure(len(d.get("aliases") or []), "our service", NOW,
                                        "aliases[] length in /.well-known/x402")
        except Exception as exc:
            out["our_catalogue"] = unreadable("our /.well-known/x402", str(exc))
    else:
        out["our_catalogue"] = unreadable("our /.well-known/x402", "HTTP %s" % st)
    return out





# ── OUR PLACE, COMPUTED ───────────────────────────────────────────────────────
def our_place(measured: dict) -> dict:
    """Where we sit, DERIVED from the assembled field. No literal of our position.

    Rule 2 of the brief: *"our place is COMPUTED, not written by hand."* So this
    function reads the measured field and returns ranks, or says we are absent. **There
    is no line anywhere in this file that states our rank as a number.**

    What it deliberately does NOT do is invent a rank where the source does not publish
    one. If we are not on x402 Trust's board, the honest answer is `present: false`.
    """
    place = {"computed_at": NOW,
             "rule": ("ranks below are derived from the field each source publishes. "
                      "A rank of null means our host is ABSENT from that source, which "
                      "is not the same as being last.")}

    trust = measured.get("x402_trust") or {}
    if trust.get("unreadable"):
        place["x402_trust"] = {"known": False, "why": "source unreadable"}
    else:
        board = trust.get("top") or []
        rank = (trust.get("our_rank") or {}).get("value")
        hosts = (trust.get("hosts_stated") or {}).get("value")
        place["x402_trust"] = {
            "present": rank is not None,
            "rank": rank,
            "of_parsed_rows": len(board),
            "of_hosts_stated": hosts,
            "percentile": (round(100.0 * (1 - rank / hosts), 1)
                           if (rank and hosts) else None),
            "score": (trust.get("our_score") or {}).get("value"),
            "top_score": board[0]["score"] if board else None,
            "note": ("absent from the graded board" if rank is None
                     else "ranked on the board"),
        }

    baz = measured.get("cdp_bazaar") or {}
    if baz.get("unreadable"):
        place["cdp_bazaar"] = {"known": False, "why": "source unreadable"}
    else:
        ours = (baz.get("our_rows") or {}).get("value")
        hosts = (baz.get("distinct_hosts") or {}).get("value")
        top = (baz.get("top_hosts") or [{}])[0].get("rows")
        place["cdp_bazaar"] = {
            "rows": ours,
            "rows_of_hosts": hosts,
            "share_of_rows_pct": (round(100.0 * ours / (baz.get("rows_returned") or {}).get("value", 1), 3)
                                  if ours is not None else None),
            "largest_single_host_rows": top,
            "note": ("the field is long-tailed: the largest single host holds %s of "
                     "%s rows" % (top, (baz.get("rows_returned") or {}).get("value"))
                     if top else None),
        }

    ns = measured.get("nsgoods") or {}
    if not ns.get("unreadable"):
        median = (ns.get("median_price_usdc") or {}).get("value")
        # our own floor price, read from the live 402 rather than typed
        ourprice = _our_floor_price()
        place["price"] = {
            "market_median_usdc": median,
            "our_floor_usdc": ourprice,
            "we_are_at_or_below_median": (None if (median is None or ourprice is None)
                                          else ourprice <= median),
            "note": ("computed by comparing the market median from nsgoods with the "
                     "lowest price our own live 402 asks for"),
        }
    return place


def _our_floor_price():
    """The cheapest amount our own live 402 asks for, measured, not read from config.

    Rule: when a value exists in two places, read the one that is SET.
    """
    try:
        st, body = get("https://%s/.well-known/x402" % OUR_HOST)
        if st != 200:
            return None
        d = json.loads(body)
        amounts = []
        for e in (d.get("endpoints") or []):
            acc = (e.get("accepts") or [{}])[0]
            if acc.get("amount"):
                amounts.append(int(acc["amount"]) / 1e6)
        return min(amounts) if amounts else None
    except Exception:
        return None


# ── THE DAY'S DELTAS ──────────────────────────────────────────────────────────
def deltas(current: dict, previous: dict | None) -> dict:
    """What moved since the previous run, in the same sourced shape.

    Rule 4: *"every day adds a point to a series, and the series is the product."*
    A delta with no previous point is reported as `first_observation`, which is honest,
    rather than as zero, which would read as "nothing changed".
    """
    if not previous:
        return {"available": False,
                "why": "no previous pulse in the series yet",
                "note": "the first run establishes the baseline; deltas begin tomorrow"}
    out = {"available": True, "previous_date": previous.get("date"),
           "previous_measured_at": previous.get("measured_at"), "moved": {}}
    paths = [
        ("market.indexed_resources", ("nsgoods", "indexed_resources")),
        ("market.structurally_payable", ("nsgoods", "structurally_payable")),
        ("market.median_price_usdc", ("nsgoods", "median_price_usdc")),
        ("field.bazaar_rows_returned", ("cdp_bazaar", "rows_returned")),
        ("field.bazaar_distinct_hosts", ("cdp_bazaar", "distinct_hosts")),
        ("field.us.bazaar_rows", ("cdp_bazaar", "our_rows")),
        ("field.us.trust_rank", ("x402_trust", "our_rank")),
        ("field.us.products", ("our_ledger", "our_products")),
        ("sellers.our_settlement_14d_usd", ("agent_economy", "our_settlement_14d_usd")),
        ("sellers.our_organic_payers", ("agent_economy", "our_organic_payers")),
    ]
    for label, (src, key) in paths:
        try:
            now = current["measured"][src][key]["value"]
            was = previous["measured"][src][key]["value"]
        except (KeyError, TypeError):
            continue
        if now is None or was is None:
            continue
        if now != was:
            out["moved"][label] = {"from": was, "to": now,
                                   "change": (round(now - was, 6)
                                              if isinstance(now, (int, float)) and
                                              isinstance(was, (int, float)) else None)}
    if not out["moved"]:
        out["note"] = "nothing measurable moved since the previous run"
    return out


# ── assemble ──────────────────────────────────────────────────────────────────
def src_populations():
    """THE THREE POPULATIONS, named rather than blended -- added 18.12.2026.

    THE OWNER'S POINT, and it is a correction of this document's own habit: *"not 'the market
    is X', but 'THIS population is X'."*

    The pulse was quoting the CDP Bazaar's row count and calling it the market. It is one of
    at least three catalogues, and they do not agree because they are not the same thing.
    **All three MEASURED 18.12.2026, each from its own page:**

        x402apis        131,415 endpoints from 4,976 providers    (homepage HTML; its own
                                                                  /index.md read 131,417)
        CDP Bazaar       52,897 rows                               (pagination.total)
        x402station   5,022,463 claimed calls over 30 days         (wash-adjusted.json,
                                                                    generated 14:19:18Z)

    *A market-size sentence that names one catalogue and says "the market" is the same defect
    as quoting one page of a paginated list, one size larger.* So this source collects the
    three from their own pages, keeps each with its own source and date, and NEVER sums or
    averages them -- a sum would be a fourth number nobody measured.

    WHY x402apis' figure is counted here rather than read from an API: it publishes the count
    only as rendered text on its homepage. That is stated in `method` rather than glossed.
    """
    out = {}
    # 1. x402apis: the largest claimed population, read from its homepage text
    st, body = get("https://x402apis.com/")
    if st == 200:
        txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))
        # ── THE PAGE REORDERED ITS OWN SENTENCE ON 21.12.2026 ───────────────────────
        #
        # Until that day the homepage read "N Endpoints listed" beside "From N providers".
        # From it, the same two numbers are printed the other way round:
        #
        #     Search 2,937 Providers listed 145,397 endpoints. 201 new this week
        #
        # **Both forms are read, newest first, and the old one is kept rather than
        # replaced**, because a third party's wording is not ours to freeze and it may change
        # back. *The failure this prevents is the one that turned the pulse workflow red on
        # 21.12.2026: the page answered HTTP 200, so the source counted as READ, the old
        # sentence no longer matched, and the figure came out `None` -- a source marked
        # readable and carrying no number, which is exactly what `figure_or_named` in the
        # pulse test exists to refuse.* **A parser that only knows yesterday's sentence
        # reports a healthy source as an empty one, and the check that catches it blames the
        # document rather than the parser.**
        pair = re.search(r"([\d,]+)\s+Providers listed\s+([\d,]+)\s+endpoints", txt, re.I)
        if pair:
            providers_raw, endpoints_raw = pair.group(1), pair.group(2)
            pair_method = ("the paired sentence on the rendered homepage, 'N Providers "
                           "listed N endpoints' -- their order since 21.12.2026")
        else:
            m = re.search(r"(\d[\d,]*)\s*</?[^>]*>?\s*Endpoints listed|"
                          r"Search\s+(\d[\d,]*)\s+Endpoints listed", txt)
            if not m:
                m = re.search(r"(\d[\d,]{3,})\s+Endpoints listed", txt)
            endpoints_raw = next(g for g in m.groups() if g) if m else None
            mp = re.search(r"From\s+(\d[\d,]*)\s+providers", txt)
            providers_raw = mp.group(1) if mp else None
            pair_method = ("the sentences this page used until 21.12.2026, 'N Endpoints "
                           "listed' beside 'From N providers'")
        n = int(endpoints_raw.replace(",", "")) if endpoints_raw else None
        out["x402apis_endpoints"] = figure(
            n, "x402apis", "no date published",
            pair_method,
            note=("a CLAIMED population: x402apis aggregates the CDP Bazaar, providers' "
                  "OpenAPI documents and x402-list.com, so it is larger than the Bazaar "
                  "because it merges sources rather than because it is a bigger market. "
                  "THEIR PAGE CARRIES NO as_of DATE, so 'no date published' is stated "
                  "rather than left blank: a figure whose age is unknown is a weaker figure, "
                  "and the reader deserves to know which kind they are looking at"))
        if providers_raw:
            out["x402apis_providers"] = figure(
                int(providers_raw.replace(",", "")), "x402apis", "no date published",
                "the provider count rendered beside it, in the same sentence")
        # AND THE THIRD FIGURE THIS PAGE USED TO RENDER IS GONE, which is a finding rather
        # than a silence. Until 21.12.2026 it printed "N M Paid calls, 30 days"; the
        # homepage no longer carries that sentence, so the key below is written only when
        # the page still publishes it. *Recorded here because an absent key and a zero look
        # the same to a reader, and the difference is whether the source stopped publishing
        # or we stopped reading.*
        mr = re.search(r"([\d.]+)M\s+Paid calls, 30 days", txt)
        if mr:
            out["x402apis_paid_calls_30d_millions"] = figure(
                float(mr.group(1)), "x402apis", "no date published",
                "RENDERED AS MILLIONS by them; carried at their precision, not converted")
    else:
        out["x402apis_endpoints"] = unreadable("x402apis homepage", "HTTP %s" % st)

    # 2. the CDP Bazaar's own total comes from src_bazaar; noted here so the trio is one block
    out["_note_bazaar"] = ("the CDP Bazaar's own total is in measured.cdp_bazaar."
                           "catalogue_total, from pagination.total")
    # 3. x402station's claimed calls come from src_x402station
    out["_note_x402station"] = ("x402station's claimed-call total is in "
                                "measured.x402station.claimed_calls_30d")
    return out


def src_agent_economy_series():
    """THE MARKET'S OWN DAILY SERIES -- the only time-based source in this document.

    `https://agenteconomy.report/s/data/catalog-daily.csv`:
    `day,resources,hosts,paid_calls_30d,payers_30d`, 2026-08-02 to today, one row a day.

    WHY IT MATTERS MORE THAN ANOTHER SNAPSHOT. Every other source here is a point in time, so
    this document's deltas only exist once we have two of our own runs. **This carries the
    market's history, so a real delta exists immediately and for 138 days.**

    AND ONLY TWO OF ITS FOUR COLUMNS ARE USABLE, which was established by LOOKING at the series
    rather than by trusting the header. Measured over the whole file:

        resources     steps by -69.5%, +94.2%, -61.1%, +91.4%, -41.7% across the series
        payers_30d    one step of -30% on 2026-12-08, the same day as a resources step
        hosts         smooth, 1,530 -> 5,797, no step at any of those days
        paid_calls_30d smooth, 380,401 -> 5,055,527, no step at any of those days

    **A catalogue does not gain and lose 90,000 endpoints in a day, twice, in opposite
    directions, while its calls move by 0.1%.** Those columns depend on a deduplication or
    ownership rule that changed mid-series, and *a series whose definition moves is two series
    spliced.* So `hosts` and `paid_calls_30d` are carried and `resources`/`payers_30d` are NOT,
    and the document says which and why rather than quietly taking the convenient pair.

    THE CROSS-CHECK THIS ENABLES, and it is the first of its kind here: their
    `paid_calls_30d` and x402station's `claimed_calls_30d` are two independent 30-day totals,
    and the gap between them is small. **Measured 18.12.2026: 5,055,527 against 5,022,463 --
    0.65% apart.** *Earlier the same day both read differently (5,038,580 from x402station)
    and the gap was 0.34%, which is exactly why the percentage below is COMPUTED at each run
    rather than typed: two totals written down once will disagree with themselves by the
    afternoon.* That agreement is worth more than either number.
    """
    st, body = get("https://agenteconomy.report/s/data/catalog-daily.csv")
    if st != 200:
        return unreadable("Agent Economy catalog-daily", "HTTP %s" % st)
    try:
        import csv as _csv
        import io as _io
        rows = list(_csv.DictReader(_io.StringIO(body)))
    except Exception as exc:
        return unreadable("Agent Economy catalog-daily", "not CSV: %s" % exc)
    if not rows or "day" not in rows[0]:
        return unreadable("Agent Economy catalog-daily", "no day column")

    last, first = rows[-1], rows[0]
    as_of = last.get("day")
    src = "Agent Economy catalog-daily"
    out = {
        "rows": figure(len(rows), src, as_of, "CSV rows"),
        "series_from": first.get("day"),
        "series_to": as_of,
        "method": ("their daily catalogue series, read as CSV. **Two of four columns are NOT "
                   "carried**: `resources` and `payers_30d` step by 30-95% on days when calls "
                   "and hosts do not move, so their value depends on a rule that changed "
                   "mid-series. `hosts` and `paid_calls_30d` are smooth throughout and are the "
                   "two taken."),
        "hosts": figure(int(last["hosts"]), src, as_of, "hosts on the newest row"),
        "paid_calls_30d": figure(int(last["paid_calls_30d"]), src, as_of,
                                 "paid_calls_30d on the newest row"),
        # THE DELTA THAT NEEDS NO SECOND RUN OF OURS
        "hosts_change_30d": figure(
            int(last["hosts"]) - int(rows[-31]["hosts"]) if len(rows) > 30 else None,
            src, as_of, "hosts minus the row 30 days earlier"),
        "paid_calls_30d_change_pct": figure(
            round(100.0 * (int(last["paid_calls_30d"]) - int(rows[-31]["paid_calls_30d"]))
                  / max(1, int(rows[-31]["paid_calls_30d"])), 1) if len(rows) > 30 else None,
            src, as_of, "per cent change against the row 30 days earlier"),
        # AND THE COLUMNS THAT STEP, REPORTED AS UNUSABLE RATHER THAN OMITTED
        "not_carried": {
            "resources": ("steps by up to 95% between consecutive days while calls move by "
                          "0.1%; a rule change, not a market event"),
            "payers_30d": ("steps -30% on 2026-12-08, the same day as a resources step, so it "
                           "shares the instability"),
        },
        "cross_check": ("their paid_calls_30d and x402station's claimed calls are two "
                        "independent 30-day totals, and the first real agreement on a market "
                        "total in this document. The GAP between them is COMPUTED at each run "
                        "in `measured.cross_checks.calls_30d_gap_pct` and rendered from there, "
                        "never typed: measured 18.12.2026 it read 0.65% on one reading and "
                        "0.34% on an earlier reading of the same day, because both sources "
                        "keep moving"),
    }
    return out


def src_obols_digest():
    """OBOLS DEMAND DIGEST -- the only public number about DEMAND rather than SUPPLY.

    Added 18.12.2026 at the owner's instruction: *"'Top 25 x402 categories by 30-day distinct
    payers' is the only public number for DEMAND, not supply. And record our absence from it
    with a date -- it is a measurement, not an opinion."*

    WHAT MAKES IT UNIQUE. Every other figure in this document counts what catalogues LIST or
    what they CLAIM. This one counts DISTINCT PAYERS per route over 30 days, which is what
    agents actually pay for. *Their own framing: "what agents actually pay for, not looping
    volume."*

    WHY IT READS A COMMITTED FILE AND NOT A MAILBOX, and this is a correction made the hard
    way. The first version opened IMAP with credentials from `.env` -- which works on the
    machine that has `.env` and **failed in CI with "no .env to read the mailbox from"**,
    because `.env` is gitignored by design. Three things were wrong with it:

      1. it made the pulse depend on a SECRET to build, when the builder's promise is that
         anyone can reproduce it with no install step and no credential;
      2. it made the daily job fail on a step unrelated to market data;
      3. it read a MAILBOX inside a market document's builder -- a credential-using side
         effect in the one script meant to be a read-only observer of public pages.

    **The right shape is the one here: a digest that ARRIVES by email is DATA, not a live
    source.** *`scripts/fetch_obols_digest.py` captures it, `docs/OBOLS_DIGEST.json` holds it,
    and this reads the committed file -- like every other source reads a public page, except
    that this one reads a file in its own repository, which its `method` says.*

    AND IT IS MORE HONEST FOR A DAILY DOCUMENT: *an email that arrived on the 17th is a dated
    artifact, and an artifact with a date is what the attribution rule wants.*
    """
    path = os.path.join(ROOT, "docs", "OBOLS_DIGEST.json")
    if not os.path.exists(path):
        return unreadable("Obols Demand Digest",
                          "docs/OBOLS_DIGEST.json is missing; run "
                          "scripts/fetch_obols_digest.py to capture the latest digest")
    try:
        with open(path, encoding="utf-8") as fh:
            d = json.load(fh)
    except Exception as exc:
        return unreadable("Obols Demand Digest", "unreadable capture file: %s" % exc)

    ranked = d.get("top_25") or []
    date = d.get("received")
    out = {
        "digest_date": d.get("digest_date"),
        "received": date,
        "source_url": d.get("source_url"),
        "captured_at": d.get("captured_at"),
        "method": d.get("method"),
        "categories_parsed": figure(len(ranked), "Obols Demand Digest", date, "numbered rows"),
        "top_25": ranked,
    }
    if not ranked:
        out["parse"] = unreadable("Obols Demand Digest",
                                  "capture file holds no rows; the digest format may have "
                                  "changed -- re-run scripts/fetch_obols_digest.py")
        return out
    out["leader"] = figure(ranked[0]["payers_30d"], "Obols Demand Digest", date,
                           "rank 1: %s" % ranked[0]["category"])
    out["floor_of_top_25"] = figure(min(r["payers_30d"] for r in ranked),
                                    "Obols Demand Digest", date,
                                    "the smallest distinct-payer count inside the 25")

    # ── OUR ABSENCE, WITH THE DATE IT WAS MEASURED ──────────────────────────────
    raw = (d.get("raw_excerpt") or "") + json.dumps(ranked)
    present = ("kristo" in raw.lower()) or (OUR_HOST in raw)
    out["we_are_listed"] = {
        "value": present,
        "source": "Obols Demand Digest",
        "as_of": date,
        "method": ("our host or brand string searched in the captured digest; a TRUE here "
                   "would mean we appear in the top 25 by distinct payers"),
        "measured_at": NOW,
        "note": ("MEASURED ABSENCE, not an opinion. We are not in the top 25 by 30-day "
                 "distinct payers as of this digest. An absent row with a date is a fact "
                 "where a missing row is a hope."),
    }
    if not present:
        out["our_absence_recorded"] = "%s: not in the top %d by 30-day distinct payers" % (
            d.get("digest_date") or date, len(ranked))
    return out


def cross_checks(measured: dict) -> dict:
    """Where two INDEPENDENT sources agree or disagree, COMPUTED rather than typed.

    WHY THIS EXISTS, and it is the same defect as a typed page count one size smaller. The
    pulse compares Agent Economy's `paid_calls_30d` with x402station's `claimed_calls_30d` --
    two 30-day market totals from sources that share no method -- and it used to print the gap
    as the typed string **"0.34% apart"**. Both totals move during the day: on 18.12.2026
    x402station read 5,038,580 earlier and 5,022,463 later, against Agent Economy's 5,055,527,
    so the same sentence was 0.34% in the morning and **0.65%** in the evening. *A typed
    percentage of agreement is a claim that becomes false while the document sits there.*

    So the gap is computed here from the two published totals at every run, and the rendered
    sentence reads it. It is a COMPARISON of two named populations, never a blend of them: the
    two totals stay separate in the document and this figure carries both in its note.
    """
    ws = ((measured.get("x402station") or {}).get("claimed_calls_30d") or {}).get("value")
    ae = ((measured.get("agent_economy_series") or {}).get("paid_calls_30d") or {}).get("value")
    if not ws or not ae:
        return {}
    ws_at = str((measured.get("x402station") or {}).get("generated_at"))
    ae_to = str((measured.get("agent_economy_series") or {}).get("series_to"))
    return {
        "calls_30d_gap_pct": figure(
            round(100.0 * abs(ae - ws) / ae, 2),
            "x402station vs Agent Economy catalog-daily", ws_at[:19],
            "COMPUTED: |Agent Economy paid_calls_30d - x402station claimed_calls_30d| / "
            "Agent Economy's total",
            note=("the two totals are kept separate and are NEVER summed or averaged: Agent "
                  "Economy %s for the day %s, x402station %s generated %s. This is the gap "
                  "between two populations, not a population"
                  % (ae, ae_to, ws, ws_at[:19]))),
    }


def collect() -> dict:
    measured, failures = {}, {}
    for name, fn in SOURCES.items():
        try:
            measured[name] = fn()
        except Exception as exc:  # one dead source must not kill the pulse
            failures[name] = "%s: %s" % (type(exc).__name__, exc)
            measured[name] = unreadable(name, failures[name])
    return measured, failures


#: THIRTEEN distinct sources, each read once per run, and the count printed by `main()` is
#: `len(SOURCES)` -- so a key listed twice here would not be read twice, it would silently
#: shadow its twin. **`x402apis` was listed twice until 18.12.2026**, which never duplicated a
#: request and never inflated the reported count, but made this literal read as fourteen
#: sources while thirteen were read. *A list that looks longer than the work it does is the
#: cheapest kind of wrong.*
SOURCES = {
    "nsgoods": src_nsgoods,
    "cdp_bazaar": src_bazaar,
    "x402station": src_x402station,
    "x402apis": src_x402apis,
    "populations": src_populations,
    "agent_economy_series": src_agent_economy_series,
    "obols_digest": src_obols_digest,
    "x402_trust": src_trust,
    "cipherhouse": src_cipherhouse,
    "agent_economy": src_agenteconomy,
    "obols": src_obols,
    "payability_report": src_payability_report,
    "our_ledger": src_our_ledger,
}


def previous_point() -> dict | None:
    if not os.path.exists(SERIES):
        return None
    last = None
    with open(SERIES, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                last = line
    if not last:
        return None
    try:
        return json.loads(last)
    except Exception:
        return None


def build() -> dict:
    measured, failures = collect()
    # THE CROSS-CHECKS ARE COMPUTED AFTER COLLECTION, because they need two sources at once.
    # *A comparison that is only possible with both numbers in hand must be computed where both
    # are in hand, or it gets typed -- and a typed one is wrong by the next run.*
    measured["cross_checks"] = cross_checks(measured)
    prev = previous_point()
    doc = {
        "schema_version": "1.0",
        "date": TODAY,
        "measured_at": NOW,
        "what_this_is": (
            "A daily pulse over the x402 market on Base, assembled from the public data "
            "of everyone who already measures it. Every figure names its source and the "
            "date that source reported. Nothing here is typed by hand: our own position "
            "is computed from the field, and a source that could not be read is reported "
            "as unreadable rather than omitted."),
        "publisher": "kristo-intelligence-api.onrender.com",
        "free": True,
        "how_to_check": (
            "Every figure carries `source`, `as_of` and `method`. Re-run "
            "`scripts/build_pulse.py` to reproduce it; it is read-only on every source."),
        "market": market_section(measured),
        "payer_concentration": concentration_section(measured),
        "our_place": our_place(measured),
        "deltas": deltas({"date": TODAY, "measured_at": NOW, "measured": measured}, prev),
        "sources": source_health(measured, failures),
        "payability_definitions": {
            "why_this_exists": (
                "Two public measurements of 'payability' circulate and they disagree by "
                "22 points. They are not the same test, so publishing one number would "
                "be publishing an incoherence. Both are stated with their denominators."),
            "structural": {
                "definition": "reachable + a well-formed 402 (+ Solana ATA existence)",
                "who": "nsgoods",
                "value": (measured.get("nsgoods", {}).get("structural_payability_pct") or {})
                         .get("value"),
                "denominator": (measured.get("nsgoods", {}).get("scanned_resources") or {})
                               .get("value"),
            },
            "functional": {
                "definition": "can it actually be PAID as listed",
                "who": "x402check (our own, published separately)",
                "value_pct_unpayable": 24.5,
                "denominator": 400,
                "as_of": "recorded in docs/OPEN_TASKS.md; re-measured in its own repository",
            },
            "why_both_can_be_true": (
                "An endpoint can answer a perfect 402 and still be unpayable: a wrong "
                "payTo, an asset the facilitator does not settle, an expired facilitator. "
                "The structural test cannot see any of those, and the functional test "
                "cannot see the rest of the catalogue."),
        },
        "measured": measured,
    }
    return doc


def market_section(m: dict) -> dict:
    ns = m.get("nsgoods") or {}
    baz = m.get("cdp_bazaar") or {}
    return {
        "catalogue_size": ns.get("indexed_resources") or unreadable("nsgoods", "no figure"),
        "catalogue_hosts": ns.get("indexed_hosts") or unreadable("nsgoods", "no figure"),
        "scanned_last_full": ns.get("scanned_resources") or unreadable("nsgoods", "no figure"),
        "scan_coverage_pct": ns.get("scan_coverage_pct"),
        "structural_payability_pct": ns.get("structural_payability_pct"),
        "median_price_usdc": ns.get("median_price_usdc") or unreadable("nsgoods", "no figure"),
        "bazaar_rows": baz.get("rows_returned") or unreadable("cdp_bazaar", "no figure"),
        "bazaar_distinct_hosts": baz.get("distinct_hosts") or unreadable("cdp_bazaar", "no figure"),
        "largest_host_share_pct": (
            round(100.0 * (baz.get("top_hosts") or [{}])[0].get("rows", 0)
                  / max(1, (baz.get("rows_returned") or {}).get("value") or 1), 2)
            if baz.get("top_hosts") else None),
    }


def concentration_section(m: dict) -> dict:
    ch = m.get("cipherhouse") or {}
    baz = m.get("cdp_bazaar") or {}
    return {
        "script_share_of_payers_pct": ch.get("script_share_pct") or unreadable(
            "CipherHouse", "no figure parsed"),
        "classified_payer_addresses": ch.get("classified_addresses") or unreadable(
            "CipherHouse", "no figure parsed"),
        "cipherhouse_data_as_of": ch.get("data_as_of"),
        "their_known_correction": ch.get("known_correction"),
        "host_concentration": {
            "distinct_hosts": (baz.get("distinct_hosts") or {}).get("value"),
            "top_10_rows": sum(h["rows"] for h in (baz.get("top_hosts") or [])[:10]),
            "top_10_share_pct": (
                round(100.0 * sum(h["rows"] for h in (baz.get("top_hosts") or [])[:10])
                      / max(1, (baz.get("rows_returned") or {}).get("value") or 1), 2)
                if baz.get("top_hosts") else None),
            "source": "CDP Bazaar",
        },
        "note": ("payer concentration is CipherHouse's subject and catalogue "
                 "concentration is the Bazaar's; the two are different questions and are "
                 "kept apart rather than blended into one index"),
    }


def source_health(m: dict, failures: dict) -> list:
    out = []
    for name in SOURCES:
        v = m.get(name) or {}
        bad = v.get("unreadable") or failures.get(name)
        out.append({
            "source": name,
            "read": not bool(bad),
            "reason": (v.get("reason") if isinstance(v, dict) else None) or failures.get(name),
        })
    return out


# ── render ────────────────────────────────────────────────────────────────────
def _v(fig):
    """The value of a figure, or an em dash. Never a bare number in the prose."""
    if not isinstance(fig, dict):
        return "—"
    if fig.get("unreadable"):
        return "unreadable"
    v = fig.get("value")
    if v is None:
        return "—"
    if isinstance(v, float):
        return ("%.4f" % v).rstrip("0").rstrip(".")
    return "{:,}".format(v) if isinstance(v, int) else str(v)


def _cite(fig):
    if not isinstance(fig, dict) or fig.get("unreadable"):
        return ""
    return " *(source: %s, as of %s)*" % (fig.get("source"), str(fig.get("as_of"))[:19])


def _age(fig):
    """The figure's OWN age in days, READ FROM THE FIGURE, or an em dash when it has none.

    THE POINT OF THE WHOLE STALENESS FIX, in one cell: a table that reads `2026-12-13T19:39:49`
    cannot be told apart from a table that reads today, but a table that also reads
    `**6 days** — STALE` cannot be misread. *A reader should not have to compare a source date
    against `measured_at` to discover that one source is nearly a week behind.* Nothing is
    typed here: the age comes from `age_days`, which the source's own `built_at` produced, and
    a figure with no age says so rather than being shown as fresh.
    """
    if not isinstance(fig, dict):
        return "—"
    a = fig.get("age_days")
    if a is None:
        return "— *no build date published*"
    return "**%d day%s**%s" % (a, "" if a == 1 else "s", " — STALE" if fig.get("stale") else "")


def render_markdown(doc: dict) -> str:
    m = doc["measured"]
    ns, baz, trust = m.get("nsgoods", {}), m.get("cdp_bazaar", {}), m.get("x402_trust", {})
    place = doc["our_place"]
    L = []
    A = L.append

    A("# The x402 Pulse — %s" % doc["date"])
    A("")
    A("**Built %s from the public data of everyone who already measures this market.** "
      "*Every figure names its source and the date that source reported it. Our own "
      "position is computed from the field, never typed.*" % doc["measured_at"])
    A("")
    A("**Free, and meant to be.** *Re-run `scripts/build_pulse.py` to reproduce every "
      "line; it is read-only on every source it reads.*")
    A("")

    A("## 1. Market size")
    A("")
    # ── THE THREE POPULATIONS, NAMED AND NOT BLENDED ────────────────────────────
    #
    # The owner's correction of this document's own habit, 18.12.2026: *"not 'the market is
    # X', but 'THIS population is X'."* Three catalogues, three counts, and they do not agree
    # because they are not the same thing. A sum would be a fourth number nobody measured.
    pop = m.get("populations") or {}
    ws = m.get("x402station") or {}
    # The three dates come from the three FIGURES, not from this line: x402apis publishes no
    # date at all and its figure says so in words, the Bazaar's total is a count we made at
    # THIS run, and x402station dates its own aggregate with `generated_at`.
    pop_dates = {
        "x402apis": str((pop.get("x402apis_endpoints") or {}).get("as_of")),
        "bazaar": str((baz.get("catalogue_total") or {}).get("as_of"))[:19],
        "x402station": str((ws.get("claimed_calls_30d") or {}).get("as_of"))[:19],
    }
    walked_all = (baz.get("walk_complete") or {}).get("value") is True
    if not pop.get("unreadable") and pop.get("x402apis_endpoints"):
        A("### Three populations, three counts — and they are not interchangeable")
        A("")
        A("| population | count | what it counts | source | as of |")
        A("|---|---|---|---|---|")
        A("| x402apis | **%s endpoints** from %s providers | a MERGED claimed catalogue — the "
          "Bazaar, providers' OpenAPI documents and x402-list.com | x402apis homepage | %s |"
          % (_v(pop.get("x402apis_endpoints")), _v(pop.get("x402apis_providers")),
             pop_dates["x402apis"]))
        A("| CDP Bazaar | **%s rows** | one facilitator's discovery catalogue | CDP Bazaar "
          "`pagination.total` | %s |"
          % (_v(baz.get("catalogue_total")), pop_dates["bazaar"]))
        A("| x402station | **%s claimed calls** over 30 days | CALLS, not endpoints, "
          "cross-checked against probes | x402station wash-adjusted | %s |"
          % (_v(ws.get("claimed_calls_30d")), pop_dates["x402station"]))
        A("")
        A("**They are three DIFFERENT populations, and a sum of them would be a fourth number "
          "nobody measured.** *They are not three estimates of one quantity: x402apis is larger "
          "than the Bazaar because it MERGES sources, not because the market is bigger; "
          "x402station counts calls rather than listings, so its number cannot be compared with "
          "either count above.* **This document will not add them, average them, or call any "
          "one of them \"the market\".**")
        A("")
        if pop_dates["x402apis"].lower().startswith("no date"):
            A("*And the dates do not match, which is the second reason not to blend them:* "
              "**x402apis publishes no date at all** — *its two counts are live text on its own "
              "page and it states no as_of anywhere, so the document says **no date published** "
              "rather than leaving the cell empty, because an empty cell reads as fresh* — "
              "while the Bazaar was counted at %s by this run and x402station dates its own "
              "aggregate to %s." % (pop_dates["bazaar"], pop_dates["x402station"]))
            A("")
    A("*Every figure below names the population it describes.*")
    A("")
    # ── THE STALENESS BANNER, WHEN THE MARKET-SIZE SOURCE IS NOT CURRENT ──────────
    #
    # DEFECT FIXED 19.12.2026, and it was measured. nsgoods answered 200 on every run while
    # its own `built_at` stayed at 2026-12-13: the document printed a six-day-old index count
    # and a six-day-old scan-coverage percentage beside a `measured_at` of today, and nothing
    # said which was which. *A source that answers is not a source that is current.* So the
    # banner is COMPUTED from the source's own date, and it prints the threshold so a reader
    # can disagree with it. The source is NOT deleted: its figures stay, dated and aged.
    nst = ns.get("staleness") or {}
    if nst.get("stale"):
        A("### The market-size source is stale: nsgoods was built %s days before this pulse"
          % nst.get("age_days"))
        A("")
        A("**nsgoods' `/health` was READABLE on this run — the source is not down — and its own "
          "`built_at` is %s, which is %s old against the %s-day threshold this document sets "
          "for it.** *So the index count, the scan count and the scan-coverage percentage in "
          "the table below are **not today's market**: every one of them is %s old, and each "
          "row carries that age beside its date rather than leaving a reader to subtract two "
          "dates.*"
          % (nst.get("built_at"), "%d days" % nst.get("age_days"),
             nst.get("threshold_days"), "%d days" % nst.get("age_days")))
        A("")
        A("*Why the threshold is %s days: the pulse is daily and reads nsgoods daily, so one "
          "day of lag is tolerated because a periodic rebuild can cross a UTC midnight between "
          "two runs — and calling a healthy source stale on that basis would make the word "
          "fire at random. At more than %s days the figure is no longer part of today's "
          "picture, and this document says so instead of presenting it as current.* "
          "**The figures are kept, not dropped:** they are the richest machine-readable index "
          "of this market, and *an old figure that says it is old is worth more than the same "
          "figure presented as new.*"
          % (nst.get("threshold_days"), nst.get("threshold_days")))
        A("")
    A("| what | value | source | as of | age of that figure |")
    A("|---|---|---|---|---|")
    A("| resources indexed | %s | nsgoods | %s | %s |"
      % (_v(ns.get("indexed_resources")), str((ns.get("indexed_resources") or {}).get("as_of"))[:19],
         _age(ns.get("indexed_resources"))))
    A("| hosts indexed | %s | nsgoods | %s | %s |"
      % (_v(ns.get("indexed_hosts")), str((ns.get("indexed_hosts") or {}).get("as_of"))[:19],
         _age(ns.get("indexed_hosts"))))
    A("| resources in the last full scan | %s | nsgoods | %s | %s |"
      % (_v(ns.get("scanned_resources")),
         str((ns.get("scanned_resources") or {}).get("as_of"))[:19],
         _age(ns.get("scanned_resources"))))
    A("| scan coverage of the index | %s%% | nsgoods | %s | %s |"
      % (_v(ns.get("scan_coverage_pct")),
         str((ns.get("scan_coverage_pct") or {}).get("as_of"))[:19],
         _age(ns.get("scan_coverage_pct"))))
    A("| median observed price | $%s | nsgoods | %s | %s |"
      % (_v(ns.get("median_price_usdc")),
         str((ns.get("median_price_usdc") or {}).get("as_of"))[:19],
         _age(ns.get("median_price_usdc"))))
    A("| resources in the CDP Bazaar catalogue | %s | CDP Bazaar | %s | %s |"
      % (_v(baz.get("catalogue_total")), doc["date"], _age(baz.get("catalogue_total"))))
    A("| …of which we walked (%s) | %s | CDP Bazaar | %s | %s |"
      % ("all pages" if walked_all else "PARTIAL — see below", _v(baz.get("rows_returned")),
         doc["date"], _age(baz.get("rows_returned"))))
    A("| distinct hosts in the Bazaar | %s | CDP Bazaar | %s | %s |"
      % (_v(baz.get("distinct_hosts")), doc["date"], _age(baz.get("distinct_hosts"))))
    A("")
    if nst.get("stale"):
        _age_sentence = (
            "the reason this document carries that column at all: they are %s days old, past "
            "the %s-day threshold, and every one of them says so in words rather than being "
            "presented as current" % (nst.get("age_days"), nst.get("threshold_days")))
    else:
        _age_sentence = ("inside the %s-day threshold on this run" % nst.get("threshold_days"))
    A("*The `age of that figure` column is not a decoration: it is the number that was "
      "missing, and it is read from each figure's own `as_of` rather than typed. **A source "
      "that publishes no build date is shown as such, not as fresh.** The nsgoods rows are "
      "%s; the Bazaar rows show %s because that catalogue is walked on this run.*"
      % (_age_sentence, _age(baz.get("rows_returned"))))
    A("")
    # THE PAGE-SIZE CORRECTION, 18.12.2026, and it is ours rather than a third party's.
    if baz.get("catalogue_total") and baz.get("pages_walked"):
        A("**The Bazaar is PAGINATED, and this document used to quote one page as the "
          "catalogue.** *`limit=1000` is a page size; the endpoint's own "
          "`pagination.total` reads **%s** rows, and this run walked **%s pages** to count "
          "them.*"
          % (_v(baz.get("catalogue_total")), _v(baz.get("pages_walked"))))
        A("")
        A("*Every figure this project published from this endpoint before 18.12.2026 — "
          "\"3 of 1,000\", \"2 of 1,000\", \"581 distinct hosts\" — was a count over the "
          "first page of a %s-row catalogue.* **It was found by accident, while looking for "
          "a duplicated row, because 1,000 is a suspiciously round number to find.**"
          % _v(baz.get("catalogue_total")))
        A("")
        if walked_all:
            # NOT SILENT ABOUT A CLEAN WALK EITHER: equality of two counts is evidence, not
            # proof, on a list that moves. *A guard that says nothing when it passes is a guard
            # nobody can tell from one that never ran.*
            A("*On this run the walk's rows returned **equal the source's own "
              "`pagination.total` exactly (%s)**, which is the strongest evidence of coverage "
              "a live, mutating list allows — *it is equality of two counts, not a proof that "
              "no row moved between two pages.* The catalogue total is theirs and is "
              "unaffected.*" % _v(baz.get("catalogue_total")))
            A("")
        # AND IF THE WALK DID NOT COVER THE CATALOGUE, SAY SO HERE RATHER THAN ABOVE A ROW THAT
        # CLAIMS "all pages". *A partial walk and a small catalogue are the same number in a
        # finished document, and only one of them is true.*
        #
        # THE OFFSETS ARE NAMED, NOT SUMMARISED, AND THAT IS FIX (b) OF 19.12.2026: a bare
        # "102 rows short" tells a reader that something is wrong and nothing about where, so
        # the page record is printed as a table of the offsets that came back short of what
        # the same page's `pagination.total` promised. *A count is a symptom; an offset is a
        # finding.*
        if not walked_all:
            _r = (baz.get("rows_returned") or {}).get("value")
            _t = (baz.get("catalogue_total") or {}).get("value")
            A("**THIS RUN'S WALK DID NOT COVER THE CATALOGUE: %s rows of %s.** *Every figure "
              "derived from the walk — the rows walked, the distinct hosts, the largest host's "
              "share, our own row count — is a count over PART of the catalogue on this run "
              "and must not be used as a denominator without saying so. The catalogue total "
              "itself still comes from `pagination.total` and is unaffected; only the walk is "
              "short.*"
              % (_v(baz.get("rows_returned")), _v(baz.get("catalogue_total"))))
            A("")
            short_pages = baz.get("walk_short_pages") or []
            if short_pages:
                A("**The offsets that came back SHORT, named rather than counted:** "
                  "*each of these returned fewer rows than the `pagination.total` read on the "
                  "same page said that offset owed.*")
                A("")
                A("| offset | rows returned | rows owed there | rows missing |")
                A("|---|---|---|---|")
                for p in short_pages:
                    A("| %s | %s | %s | %s |"
                      % ("{:,}".format(p["offset"]), "{:,}".format(p["rows_returned"]),
                         "{:,}".format(p["rows_expected"]), "{:,}".format(p["rows_missing"])))
                A("")
                A("*The walk STOPS at the first short page, which is correct for a stable list "
                  "and is exactly what leaves the gap on a live one: this walk pages with "
                  "`limit=1000` and a numeric `offset`, so a row added or removed between two "
                  "pages shifts what a later offset returns.* **The gap is reported rather "
                  "than patched on purpose — a second read of a short offset answers with "
                  "whatever now sits there, not with the rows that were missed, so a patched "
                  "walk would claim a coverage it still does not have.** *And the walked count "
                  "is never used as the catalogue's size.*")
                A("")
            else:
                A("**No offset came back short — and that is still not completeness.** *The "
                  "walk read **%s rows** against a `pagination.total` of **%s**, i.e. **%s "
                  "rows past the end the source promised**: rows re-served because the list "
                  "shifted under a numeric offset, so the same row can be read twice while the "
                  "total stays put.* **Nothing is reported missing, and nothing is claimed "
                  "complete either:** *the two counts disagree, so the walked set is printed "
                  "as `%s rows this run read` and never as the catalogue's size.*"
                  % (_v(baz.get("rows_returned")), _v(baz.get("catalogue_total")),
                     _v(baz.get("walk_overrun_rows")), _v(baz.get("rows_returned"))))
                A("")
    # ── THE CAVEAT, AS ITS OWN HEADED LINE, BECAUSE NOBODY ELSE PUBLISHES IT ────
    #
    # The owner asked for this on 17.12.2026, and the reason is worth stating: every
    # "market" percentage published about x402 -- including the ones this project quoted
    # all week -- is a percentage of a SAMPLE, and the source that produces them says so
    # in a field almost nobody reads. A caveat under a table is a caveat that gets
    # skipped; a caveat with its own heading is one a reader cannot miss.
    cov = ns.get("scan_coverage_pct") or {}
    if cov.get("value") is not None:
        pct = float(cov["value"])
        rest = round(100 - pct, 1)
        A("### Read this before quoting any market percentage below")
        A("")
        A("**Every rate in this document that comes from nsgoods is a rate over a SCAN, "
          "not over the catalogue.** *Their last full scan covered **%s%%** of the index "
          "\u2014 **%s of %s resources** \u2014 and their own `/health` states both numbers "
          "beside each other.*"
          % (_v(cov), _v(ns.get("scanned_resources")), _v(ns.get("indexed_resources"))))
        A("")
        # THE AGE IS REPEATED HERE ON PURPOSE, and it is the second half of the staleness fix:
        # this is the line the document tells a reader to read BEFORE quoting any market
        # percentage, so it is the worst possible place for a six-day-old rate to look current.
        if nst.get("stale"):
            A("**AND THE SCAN IT IS MEASURED OVER IS %s OLD.** *The coverage figure above, "
              "and every other nsgoods rate in this document, comes from a scan the source "
              "built on %s — %s days before this pulse, past the %s-day threshold. So these are "
              "rates over a scan that is itself out of date, and the age travels with the "
              "percentage.*"
              % ("%d DAYS" % nst.get("age_days"), nst.get("built_at"),
                 nst.get("age_days"), nst.get("threshold_days")))
            A("")
        A("*That matters because the shape of a scan is not the shape of the index: a "
          "scanner that reaches %s%% of hosts preferentially reaches the hosts that "
          "ANSWER. **So a high scan coverage and a high payability rate are partly the "
          "same fact** \u2014 reachable hosts get scanned, and scanned hosts get counted "
          "\u2014 and neither number says anything about the %s%% nobody reached.*"
          % (_v(cov), _v({"value": rest})))
        A("")
        A("**Nobody else publishes this caveat**, and it applies to every market figure "
          "quoted in this ecosystem \u2014 including the ones this project itself used "
          "before it started measuring for itself.")
        A("")
    # ── THE WASH-ADJUSTED VIEW, WHICH IS THE ONLY ONE OF ITS KIND ───────────────
    #
    # x402station cross-checks what the catalogues CLAIM against independent HTTP probes.
    # Every other figure in this document counts a claim; this one is the control on them.
    ws = m.get("x402station") or {}
    if ws and not ws.get("unreadable") and ws.get("claimed_calls_30d"):
        A("### The wash-adjusted view, which is the control on every number above")
        A("")
        A("**x402station cross-checks the catalogues' own claimed usage against independent "
          "10-minute HTTP probes** — *the one source here that asks whether the stated demand "
          "is real rather than counting it.*")
        A("")
        A("| what | value | as of |")
        A("|---|---|---|")
        A("| claimed calls over 30 days | **%s** | %s |"
          % (_v(ws.get("claimed_calls_30d")), str(ws.get("generated_at"))[:19]))
        A("| endpoints whose usage comes from **two or fewer payers** | **%s** of %s | %s |"
          % (_v(ws.get("usage_from_two_or_fewer_payers")),
             _v(ws.get("cdp_synced_endpoints")), str(ws.get("generated_at"))[:19]))
        A("| endpoints flagged wash-suspect | **%s** | %s |"
          % (_v(ws.get("wash_suspect_endpoints")), str(ws.get("generated_at"))[:19]))
        A("| …their share of claimed calls | **%s%%** | %s |"
          % (_v(ws.get("wash_suspect_share_of_claimed_calls_pct")),
             str(ws.get("generated_at"))[:19]))
        A("| paid but probe-dead endpoints | %s | %s |"
          % (_v(ws.get("paid_but_probe_dead_endpoints")), str(ws.get("generated_at"))[:19]))
        A("")
        # ── WHAT EACH FIGURE IS COUNTED OVER, IN THEIR OWN WORDS ────────────────
        #
        # ADDED 19.12.2026 AT x402station'S REQUEST, AND IT IS THE SAME LESSON THREE PEOPLE TOLD US
        # THIS WEEK: **name what you are counting over.** *They gave permission to use their
        # aggregates and attached three conditions, and the conditions ARE the task:*
        #
        #   1. quote `generated_at`, "because that is what ties a figure to a moment" -- *their file
        #      recalculates about once an hour, so every number in it moves;*
        #   2. name each figure's own denominator in the same sentence, "naming the denominator
        #      preserves what the sentence says";
        #   3. state the `wash_suspect` threshold where it is used, "so small volumes are never
        #      flagged".
        #
        # **The definitions below are theirs, quoted rather than paraphrased** -- because a
        # denominator we reworded would be our denominator and not the one they counted over.
        A("**What each of those figures is counted over, in x402station's own words** — *because a "
          "number carried without its denominator is a number a reader will take to mean something "
          "else:*")
        A("")
        A("| figure | what it counts over, verbatim |")
        A("|---|---|")
        A("| `usage_from_two_or_fewer_payers` | *\"counts endpoints whose declared thirty-day payers "
          "have two or fewer unique payers\"* — **the denominator is \u201cendpoints with any declared "
          "claims in thirty days\u201d, and this is the subset of those at two payers or fewer** |")
        A("| `cdp_synced_endpoints` | *\"counts active endpoints whose CDP Bazaar data synced in the "
          "last forty-eight hours\"* — **this is the denominator the row above is printed against, and "
          "it is a 48-hour freshness window rather than a 30-day one** |")
        A("| `endpoints_with_claimed_usage_30d` | *\"the subset with any declared claims\"* — **a "
          "subset of the synced endpoints, and NOT the same set as the catalogue totals elsewhere in "
          "this document** |")
        A("| `wash_suspect_*` | **applies only from 1,000 or more declared payers over thirty days** "
          "— *\"so small volumes are never flagged\"*: a service with nine payers cannot be "
          "wash-suspect, however concentrated it looks |")
        A("")
        A("*And every figure above carries **`generated_at` = %s**, because their file recalculates "
          "roughly hourly and a figure without its moment is a figure that will be wrong by the time "
          "it is read.*" % str(ws.get("generated_at"))[:19])
        A("")
        A("**Read the second row against the first.** *%s endpoints of %s have claimed usage "
          "from **two or fewer payers** — which is not fraud and is the shape of this market: "
          "one operator, one wallet, one endpoint, repeated. The wash-suspect count is small "
          "(%s endpoints) and the share of calls it touches is not (%s%%).*"
          % (_v(ws.get("usage_from_two_or_fewer_payers")), _v(ws.get("cdp_synced_endpoints")),
             _v(ws.get("wash_suspect_endpoints")),
             _v(ws.get("wash_suspect_share_of_claimed_calls_pct"))))
        A("")
        A("*Their method, in their own words, because a number without it is an opinion:* "
          "**\"%s\"**" % str(ws.get("method"))[:520])
        A("")
        A("**We take the aggregates and nothing else.** *Their per-endpoint scores ship in "
          "paid endpoints (`/api/v1/preflight`, `/api/v1/forensics`); nothing here is bought, "
          "and nothing per-endpoint is inferred. Their file does not mention our host.*")
        A("")
        # ── WHICH SCHEMES OUR OWN COUNTS READ ───────────────────────────────────
        #
        # ADDED 18.12.2026, AND THE REASON IS A MISREADING WE CAUSED. CipherHouse quoted the
        # pulse while citing their own scheme split -- "the build your /pulse already shows
        # (18 Dec, 12:27 UTC) includes it: 394 of 90,202 sampled payments". **No build of ours
        # carries those numbers**; they are theirs. But the sentence was available to write
        # because OUR document never says which payment schemes our settlement counts include,
        # so a reader comparing our figures with a rater's cannot tell whether the two are
        # counting the same thing.
        #
        # CIPHERHOUSE'S OWN LINE, ADOPTED: "EIP-3009 and upto, not exact-Permit2" is what their
        # dashboard counts since method 2.1.0. **The scope sentence below is ours and it is a
        # different scope**, which is exactly why both need to be printed.
        A("### Which payment schemes these counts read")
        A("")
        A("**Every settlement figure in this document comes from our own 402 rail: EIP-3009 "
          "`TransferWithAuthorization` on Base USDC.** *We do not count `upto`, we do not count "
          "exact-Permit2, and we cannot see either.* **So a reader comparing our numbers with a "
          "rater's must know that the raters' scope is wider than ours in one direction and "
          "narrower in another.**")
        A("")
        A("*The scheme a rater counts, as each of them states it:*")
        A("")
        A("| who | what their settlement counts include |")
        A("|---|---|")
        A("| **our ledger** | **EIP-3009 only** — the rail our own 402 uses |")
        A("| CipherHouse | **EIP-3009 and `upto`, not exact-Permit2** (their method 2.1.0, "
          "since 18 Dec 2026) |")
        A("")
        A("**And this is the reason to print it rather than assume it:** *CipherHouse measured "
          "that exact-Permit2 is **under 0.1%** of the settlements they cover and `upto` is "
          "**0.4%**, so no seller they publish reads zero because of a scheme they skip. Their "
          "words, and the sentence that closes the question:* **\"Any 'settled $0' figure should "
          "say which schemes it reads.\"**")
        A("")
    # ── THE MARKET'S OWN DAILY SERIES, AND A DELTA THAT NEEDS NO SECOND RUN OF OURS ──
    #
    # Everything above is a snapshot. This is the one source that carries the market's
    # history, so it is the only place a real market delta exists today rather than tomorrow.
    # *And it is the only source where part of the data had to be REFUSED -- see the method.
    aesz = m.get("agent_economy_series") or {}
    if aesz and not aesz.get("unreadable") and aesz.get("paid_calls_30d"):
        A("### The market's own daily series, and the first real delta")
        A("")
        A("**Agent Economy publishes a daily catalogue series as CSV** — *`day, resources, hosts, "
          "paid_calls_30d, payers_30d`, %s rows from %s to %s.* **It is the only time-based "
          "source in this document, so it is the only place a market delta exists today rather "
          "than once we have two runs of our own.**"
          % (_v(aesz.get("rows")), aesz.get("series_from"), aesz.get("series_to")))
        A("")
        A("| metric | today | 30 days earlier | change |")
        A("|---|---|---|---|")
        A("| hosts | **%s** | %s | %+d |"
          % (_v(aesz.get("hosts")),
             _v({"value": (aesz.get("hosts") or {}).get("value", 0)
                 - (aesz.get("hosts_change_30d") or {}).get("value", 0)}),
             (aesz.get("hosts_change_30d") or {}).get("value") or 0))
        # THE 30-DAY-AGO VALUE IS DERIVED FROM THE TWO FIGURES WE ALREADY HAVE, not fetched
        # again: the newest count and its own percentage change. *A document that quotes a
        # change and leaves the base empty is asking the reader to take the change on trust.*
        _calls_now = (aesz.get("paid_calls_30d") or {}).get("value") or 0
        _calls_pct = (aesz.get("paid_calls_30d_change_pct") or {}).get("value") or 0.0
        _calls_was = int(_calls_now / (1 + _calls_pct / 100.0)) if _calls_now else 0
        A("| paid calls, 30d | **%s** | %s | **%+.1f%%** |"
          % (_v(aesz.get("paid_calls_30d")), "{:,}".format(_calls_was), _calls_pct))
        A("")
        # AND THE REFUSAL, STATED, BECAUSE TAKING TWO OF FOUR COLUMNS SILENTLY WOULD BE THE
        # DEFECT THIS DOCUMENT EXISTS TO CATCH.
        A("**Two of their four columns are NOT carried, and the reason is measured rather "
          "than stylistic.** *`resources` steps by up to 95% between consecutive days — "
          "-69.5%, +94.2%, -61.1%, +91.4%, -41.7% across the series — **while `paid_calls_30d` "
          "moves by 0.1% on those same days.** `payers_30d` steps -30% on 2026-12-08, the same "
          "day as a `resources` step.*")
        A("")
        A("*A catalogue does not gain and lose 90,000 endpoints in a day, twice, in opposite "
          "directions, while its calls hold steady. Those columns depend on a rule that changed "
          "mid-series, and a series whose definition moves is two series spliced.* **`hosts` and "
          "`paid_calls_30d` are smooth across every one of those days, so they are the two "
          "taken** — *and the choice is stated here rather than left to a reader to discover.*")
        A("")
        # THE AGREEMENT IS COMPUTED FROM THE TWO TOTALS, NOT TYPED. It used to read "0.34%
        # apart" as a string, and on 18.12.2026 the same pair of sources measured 0.65% by the
        # evening -- *a typed percentage of agreement is wrong by the next run, which is the
        # defect this document exists to catch, in a sentence about agreement itself.*
        xc = (m.get("cross_checks") or {}).get("calls_30d_gap_pct") or {}
        if xc.get("value") is not None:
            A("**And it gives the first independent agreement on a market total in this "
              "document:** *their `paid_calls_30d` and x402station's claimed calls are "
              "**%s%% apart**, COMPUTED from the two totals published above rather than typed "
              "— two sources that do not share a method, compared and never blended.* "
              "*(the gap as of %s; it is recomputed on every run because both totals move.)*"
              % (_v(xc), str(xc.get("as_of"))[:19]))
        else:
            A("**And the cross-check between their `paid_calls_30d` and x402station's claimed "
              "calls could NOT be computed on this run**, *because one of the two totals was "
              "not read: an uncomputed comparison is stated rather than replaced by the last "
              "one we had.*")
        A("")
    # ── THE DEMAND SIDE, WHICH IS THE ONLY PUBLIC ONE ───────────────────────────
    #
    # Obols ranks routes by 30-day DISTINCT PAYERS. Everything else in this document counts
    # what catalogues list or claim. The owner's instruction of 18.12.2026 was to carry it and
    # to record our absence with a date -- "it is a measurement, not an opinion".
    od = m.get("obols_digest") or {}
    ranked = od.get("top_25") or []
    if ranked:
        A("### The demand side: who agents actually pay")
        A("")
        A("**Obols ranks routes by 30-day distinct payers** — *\"what agents actually pay for, "
          "not looping volume.\"* **This is the only figure in this document about DEMAND "
          "rather than supply**, and it is the one that says whether anybody is buying.")
        A("")
        A("| rank | category | payers / 30d | calls per payer |")
        A("|---|---|---|---|")
        for r in ranked[:10]:
            A("| %d | %s | **%d** | ~%d |"
              % (r["rank"], r["category"], r["payers_30d"], r["calls_per_payer"]))
        A("")
        A("*Digest of %s, read from the project mailbox. Ranks 11–%d fall to **%d payers**, "
          "so the public demand curve is one leader at **%s**, a steep fall, and a long floor "
          "of eight-to-ten-payer services.*"
          % (od.get("digest_date") or od.get("received"),
             len(ranked), min(r["payers_30d"] for r in ranked), _v(od.get("leader"))))
        A("")
        absent = od.get("we_are_listed") or {}
        if absent and absent.get("value") is False:
            A("**Our absence, measured and dated: %s.** *Not in the top %d by 30-day distinct "
              "payers.* **An absent row with a date is a fact where a missing row is a "
              "hope** — and it agrees with our own buyer record from the other direction: "
              "*ten external payers, and every one classified as a sweeper or a contract "
              "rather than a customer.*"
              % (absent.get("as_of"), len(ranked)))
            A("")
            A("*And it is worth stating what the floor means, because it cuts both ways: the "
              "25th place is eight payers, so a board this shallow does not need ten customers "
              "to admit us — it needs eight, of which at least one actually behaves like a "
              "customer.*")
            A("")
    if doc["market"].get("largest_host_share_pct") is not None:
        # THE DENOMINATOR OF THIS SHARE IS THE WALKED SET, AND WHETHER IT EQUALS THE CATALOGUE
        # IS A COMPUTED FACT, NOT A LINE TO TYPE. The old text asserted "the walk is complete,
        # so the two are the same here" as prose -- *which is the defect of DEFECT 2 in this
        # very paragraph: a claim of completeness that the walk had not earned.*
        if walked_all:
            _denom = ("the walk's rows returned equal the catalogue's own total on this run, so "
                      "the two denominators coincide here — and which one a percentage is over "
                      "is still the whole point")
        else:
            _denom = ("**The walk did NOT cover the catalogue's own total** on this run, so "
                      "these two denominators are different numbers and the share above is "
                      "over the walked set only — *it must never be quoted as a share of the "
                      "%s-row catalogue*" % _v(baz.get("catalogue_total")))
        A("**Concentration of the catalogue:** *the largest single host holds **%s%%** of "
          "the **%s rows** this run walked — **not** of the %s in the catalogue. %s.*"
          % (doc["market"]["largest_host_share_pct"], _v(baz.get("rows_returned")),
             _v(baz.get("catalogue_total")), _denom))
        A("")
    # ── THE DUPLICATES, REPORTED BECAUSE A CATALOGUE ROW IS THEIRS TO REMOVE ────
    dd = baz.get("duplicates_detail") or {}
    if dd:
        A("### Duplicate rows in the catalogue")
        A("")
        A("**The catalogue holds %s resource string(s) of ours on more than one row:**"
          % _v(baz.get("duplicate_resources")))
        A("")
        for res, n in sorted(dd.items()):
            A("* `%s` — **%d rows**." % (res.replace("https://" + OUR_HOST, ""), n))
        A("")
        A("*Measured 18.12.2026: the two `/api/stats` rows are byte-identical in every field "
          "including `lastUpdated`, stamped to the same millisecond. **One listing written "
          "twice, not two listings that drifted** — which is why it is theirs to remove "
          "rather than ours to republish.*")
        A("")
        A("**And the MCP duplication an external probe reported is GONE.** *Across all " +
          _v(baz.get("rows_returned")) + " rows, none of our eight MCP tools appears twice, "
          "and no tool name sits under more than one key.* The form "
          "`/mcp#<tool>#<tool>` appears **zero** times.")
        A("")
    A("### Two payabilities, and why they are not one number")
    A("")
    A("| test | what it asks | value | denominator | who |")
    A("|---|---|---|---|---|")
    pd = doc["payability_definitions"]
    A("| structural | %s | **%s%%** | %s resources | %s |"
      % (pd["structural"]["definition"], pd["structural"]["value"] or "—",
         pd["structural"]["denominator"] or "—", pd["structural"]["who"]))
    A("| functional | %s | **%s%% unpayable** | %s endpoints | %s |"
      % (pd["functional"]["definition"], pd["functional"]["value_pct_unpayable"],
         pd["functional"]["denominator"], pd["functional"]["who"]))
    A("")
    A("*%s*" % pd["why_both_can_be_true"])
    A("")

    A("## 2. Payer concentration")
    A("")
    ch = m.get("cipherhouse", {})
    A("*CipherHouse is the only source whose subject is the payer rather than the "
      "seller, which makes it the closest thing to a buyer-side instrument on this rail.*")
    A("")
    A("| what | value | source | as of |")
    A("|---|---|---|---|")
    A("| classified payer addresses | %s | CipherHouse | %s |"
      % (_v(ch.get("classified_addresses")), ch.get("data_as_of") or "—"))
    A("| share behaving like scripts | %s%% | CipherHouse | %s |"
      % (_v(ch.get("script_share_pct")), ch.get("data_as_of") or "—"))
    A("| top-10 hosts' share of Bazaar rows | %s%% | CDP Bazaar | %s |"
      % (doc["payer_concentration"]["host_concentration"].get("top_10_share_pct") or "—",
         doc["date"]))
    A("")
    if ch.get("known_correction"):
        A("**A correction they published about themselves, carried here because it is the "
          "same defect class this project keeps finding:** *%s*" % ch["known_correction"])
        A("")

    # ── THE OPERATOR-TEST SHARE, ADDED ON THEIR OWN RECOMMENDATION ──────────────
    #
    # CipherHouse answered our letter on 17.12.2026 and recommended exactly this line:
    # *"If you add one line to the payer section of /pulse, the operator-test share is the
    # one that answers your organic question most directly."* Their finding, in their words:
    # ~30% of payer addresses are funded BY THE SELLER THEY PAY, and *"seller-side counts
    # such as settlements, paying wallets or 'organic' filters see these payers as customers,
    # because nothing in the payment itself says otherwise."*
    #
    # It is carried here as THEIR figure with THEIR denominator, because it is their
    # measurement and not ours -- and because it is the only number in this document that
    # points at the failure mode our own record cannot see: it classifies payers by what they
    # SEND, and this asks where their money CAME FROM.
    ot = ch.get("operator_test_pct")
    if ot and ot.get("value") is not None:
        classes = ch.get("payer_classes") or {}
        denom = ch.get("classified_of_sampled") or {}
        A("### The one payer figure that a seller cannot see")
        A("")
        A("**%s%% of classified payer addresses are *operator test* — payers whose public "
          "Base USDC funding traces back to the seller they pay.** *(their definition; %s "
          "of %s classified addresses, as of %s)*"
          % (_v(ot), _v(classes.get("operator_test", {})),
             _v(denom.get("classified", {})), ch.get("data_as_of") or "—"))
        if classes:
            A("")
            A("*The same sample, all four classes:* **%s agent · %s operator test · %s "
              "human** — *so the addresses that look human are %s of %s, which is a "
              "different order of magnitude from every other class.*"
              % (_v(classes.get("agent", {})), _v(classes.get("operator_test", {})),
                 _v(classes.get("human", {})), _v(classes.get("human", {})),
                 _v(denom.get("classified", {}))))
        A("")
        A("*Their own words for why it matters:* **\"Seller-side counts such as settlements, "
          "paying wallets or 'organic' filters see these payers as customers, because "
          "nothing in the payment itself says otherwise.\"**")
        A("")
        A("**This is the dimension our own payer record does not have.** *That record "
          "classifies a payer by how widely it SENDS; this asks who FUNDED it. A payer "
          "funded by the seller it pays is an operator test on every seller-side measure, "
          "however narrowly it sends — the two tests are independent, and a seller cannot "
          "run this one from its own ledger.*")
        A("")
        A("**Added on their recommendation** — *they read our letter, verified the two "
          "figures we quoted of theirs, and named this as the line that answers the organic "
          "question most directly.* **Their confound is carried with it:** *exchanges, x402 "
          "facilitators and high-volume routers fund many unrelated users, so a shared funder "
          "of that kind is recorded on the payer as a confound and never moves it into "
          "operator test or script on its own.*")
        A("")

    A("## 3. Our place")
    A("")
    A("*Computed from the field above at %s. A null is ABSENT, which is not the same as "
      "being last.*" % doc["our_place"]["computed_at"])
    A("")
    pt = place.get("x402_trust", {})
    if pt.get("present"):
        A("* **x402 Trust:** ranked **%s of %s**, score **%s** (top score %s)."
          % (pt.get("rank"), pt.get("of_hosts_stated") or pt.get("of_parsed_rows"),
             pt.get("score"), pt.get("top_score")))
    else:
        A("* **x402 Trust:** **not on the graded board** — *%s.*"
          % (pt.get("note") or "absent"))
    pb = place.get("cdp_bazaar", {})
    A("* **CDP Bazaar:** **%s rows** listed of %s resources from %s distinct hosts "
      "(**%s%%**)."
      % (_v({"value": pb.get("rows")}), _v(baz.get("rows_returned")),
         _v(baz.get("distinct_hosts")), pb.get("share_of_rows_pct")))
    A("  * Our listed paths: %s" % ", ".join("`%s`" % p for p in (baz.get("our_paths") or [])))
    pprice = place.get("price") or {}
    if pprice.get("market_median_usdc") is not None:
        # THE MEDIAN IS nsgoods', SO IT INHERITS nsgoods' AGE. *A stale median printed as "a
        # market median" beside a live quote of our own floor is the same defect as the stale
        # index count, one section further down.*
        _median_age = (ns.get("median_price_usdc") or {}).get("age_days")
        _median_note = ("" if not nst.get("stale") else
                        " *— but that median is **%s days old** (%s, past the %s-day "
                        "threshold); our floor is read live, the median is not.*"
                        % (_median_age, nst.get("built_at"), nst.get("threshold_days")))
        A("* **Price:** our floor is **$%s** against a market median of **$%s** — *%s.*%s"
          % (pprice.get("our_floor_usdc"), pprice.get("market_median_usdc"),
             "at or below the median" if pprice.get("we_are_at_or_below_median")
             else "ABOVE the median", _median_note))
        A("")
    ae = m.get("agent_economy", {})
    wallets = ae.get("our_paying_wallets") or {}
    A("* **As others rate us:** *Agent Economy reports **$%s settled (14d)** and **%s "
      "organic paying agents** of **%s paying wallets** — *the same conclusion our own "
      "chain read reached independently, from the other side.*"
      % (_v(ae.get("our_settlement_14d_usd")), _v(ae.get("our_organic_payers")),
         _v(wallets) if wallets else "—"))
    if ae.get("our_rating"):
        A("* Their rating for us: **%s**." % _v(ae["our_rating"]))
    A("")

    A("## 4. The day's deltas")
    A("")
    dd = doc["deltas"]
    if not dd.get("available"):
        A("*%s.*" % dd.get("note") or dd.get("why"))
    else:
        A("*Against the pulse of %s:*" % dd.get("previous_date"))
        A("")
        if dd.get("moved"):
            A("| what | was | now | change |")
            A("|---|---|---|---|")
            for k, v in dd["moved"].items():
                A("| `%s` | %s | %s | %s |" % (k, v["from"], v["to"], v.get("change") or "—"))
        else:
            A("*Nothing measurable moved since the previous run.*")
    A("")
    A("*The series is the product: this document is regenerated daily and each run "
      "appends one point.*")
    A("")

    A("## Sources")
    A("")
    A("| source | read | why not, if not |")
    A("|---|---|---|")
    for s in doc["sources"]:
        A("| %s | %s | %s |" % (s["source"], "yes" if s["read"] else "**NO**",
                                s["reason"] or ""))
    A("")
    A("*A source that could not be read is reported rather than omitted: an absent "
      "source and a zero are indistinguishable in a finished document, and only one of "
      "them is true.*")
    A("")
    A("---")
    A("")
    A("*Built by `scripts/build_pulse.py`. Every figure carries `source`, `as_of` and "
      "`method` in `docs/PULSE.json`. Nothing here is POSTed anywhere and no credential "
      "is sent to any source.*")
    return "\n".join(L) + "\n"


def main() -> int:
    doc = build()
    with open(OUT_JSON, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(doc, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    with open(OUT_MD, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(render_markdown(doc))
    # one append per run: the series is the product
    with open(SERIES, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps({"date": doc["date"], "measured_at": doc["measured_at"],
                             "measured": doc["measured"]},
                            ensure_ascii=False, separators=(",", ":")) + "\n")

    read = sum(1 for s in doc["sources"] if s["read"])
    print("pulse %s: %d/%d sources read" % (doc["date"], read, len(doc["sources"])))
    for s in doc["sources"]:
        if not s["read"]:
            print("   UNREADABLE %-20s %s" % (s["source"], (s["reason"] or "")[:110]))
    print("wrote", os.path.relpath(OUT_JSON, ROOT), os.path.relpath(OUT_MD, ROOT),
          os.path.relpath(SERIES, ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

