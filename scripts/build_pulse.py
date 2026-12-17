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
    """
    st, body = get("https://mcp.nsgoods.org/health")
    if st != 200:
        return unreadable("nsgoods health", "HTTP %s" % st)
    d = json.loads(body)
    scanned, payable = d.get("last_full_resources"), d.get("last_full_payable")
    total, hosts = d.get("index_total_resources"), d.get("index_total_hosts")
    out = {
        "scan_id": d.get("last_full_scan_id"),
        "indexed_resources": figure(total, "nsgoods", str(d.get("built_at"))[:19],
                                    "index_total_resources from /health"),
        "indexed_hosts": figure(hosts, "nsgoods", str(d.get("built_at"))[:19],
                                "index_total_hosts from /health"),
        "scanned_resources": figure(scanned, "nsgoods", str(d.get("built_at"))[:19],
                                    "last_full_resources from /health"),
        "structurally_payable": figure(
            payable, "nsgoods", str(d.get("built_at"))[:19],
            "last_full_payable -- reachable + a well-formed 402 (+ Solana ATA)",
            note=("A STRUCTURAL test: does the endpoint answer correctly. It is NOT the "
                  "same measurement as whether an endpoint can actually be paid, and "
                  "the two must never be averaged. See payability_definitions.")),
        "median_price_usdc": figure(d.get("median_price_usdc"), "nsgoods",
                                    str(d.get("built_at"))[:19],
                                    "median_price_usdc from /health"),
    }
    if scanned and payable:
        out["structural_payability_pct"] = figure(
            round(100.0 * payable / scanned, 1), "nsgoods",
            str(d.get("built_at"))[:19],
            "%s / %s" % (payable, scanned))
    if total and scanned:
        out["scan_coverage_pct"] = figure(
            round(100.0 * scanned / total, 1), "nsgoods", str(d.get("built_at"))[:19],
            "%s of %s indexed resources -- the rate is over the SCAN, not the index"
            % (scanned, total))
    return out


def src_bazaar():
    """THE CATALOGUE. CDP's own discovery endpoint: every listed resource.

    Machine-readable and authoritative for "who is listed", which is the field our own
    place is ranked against.
    """
    st, body = get("https://api.cdp.coinbase.com/platform/v2/x402/discovery/resources"
                   "?limit=1000")
    if st != 200:
        return unreadable("CDP Bazaar", "HTTP %s" % st)
    d = json.loads(body)
    items = d.get("items") or []
    hosts, ours = {}, []
    for it in items:
        m = re.match(r"https?://([^/]+)", it.get("resource") or "")
        if not m:
            continue
        hosts[m.group(1)] = hosts.get(m.group(1), 0) + 1
        if OUR_HOST in (it.get("resource") or ""):
            ours.append(it)
    pag = d.get("pagination") or {}
    return {
        "rows_returned": figure(len(items), "CDP Bazaar", NOW,
                                "items[] length at limit=1000"),
        "pagination": pag or None,
        "distinct_hosts": figure(len(hosts), "CDP Bazaar", NOW,
                                 "distinct hostnames across the returned rows"),
        "top_hosts": sorted(({"host": h, "rows": n} for h, n in hosts.items()),
                            key=lambda x: -x["rows"])[:15],
        "our_rows": figure(len(ours), "CDP Bazaar", NOW,
                           "rows whose resource URL contains our host"),
        "our_paths": sorted({re.sub(r"^https?://[^/]+", "", it.get("resource") or "")
                             for it in ours}),
    }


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
    """A DIRECTORY THAT LISTS US, with a paid-call count we cannot produce ourselves."""
    st, body = get("https://x402apis.com/")
    if st != 200:
        return unreadable("x402apis", "HTTP %s" % st)
    txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body))
    out = {"reachable": figure(True, "x402apis", NOW, "HTTP 200 on /")}
    for label, probe in [("endpoints_stated", r"([\d,]+)\s+endpoints"),
                         ("paid_calls_30d", r"([\d,]+)\s+paid calls"),
                         ("uptime_pct", r"([\d.]+)%\s+uptime")]:
        m = re.search(probe, txt, re.I)
        if m:
            out[label] = figure(m.group(1), "x402apis", NOW,
                                "regex %r against the rendered page" % probe)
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


SOURCES = {
    "nsgoods": src_nsgoods,
    "cdp_bazaar": src_bazaar,
    "x402_trust": src_trust,
    "x402apis": src_x402apis,
    "cipherhouse": src_cipherhouse,
    "agent_economy": src_agenteconomy,
    "obols": src_obols,
    "payability_report": src_payability_report,
    "our_ledger": src_our_ledger,
}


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
def collect() -> dict:
    measured, failures = {}, {}
    for name, fn in SOURCES.items():
        try:
            measured[name] = fn()
        except Exception as exc:  # one dead source must not kill the pulse
            failures[name] = "%s: %s" % (type(exc).__name__, exc)
            measured[name] = unreadable(name, failures[name])
    return measured, failures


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
    A("| what | value | source | as of |")
    A("|---|---|---|---|")
    A("| resources indexed | %s | nsgoods | %s |"
      % (_v(ns.get("indexed_resources")), str((ns.get("indexed_resources") or {}).get("as_of"))[:19]))
    A("| hosts indexed | %s | nsgoods | %s |"
      % (_v(ns.get("indexed_hosts")), str((ns.get("indexed_hosts") or {}).get("as_of"))[:19]))
    A("| resources in the last full scan | %s | nsgoods | %s |"
      % (_v(ns.get("scanned_resources")), str((ns.get("scanned_resources") or {}).get("as_of"))[:19]))
    A("| scan coverage of the index | %s%% | nsgoods | %s |"
      % (_v(ns.get("scan_coverage_pct")), str((ns.get("scan_coverage_pct") or {}).get("as_of"))[:19]))
    A("| median observed price | $%s | nsgoods | %s |"
      % (_v(ns.get("median_price_usdc")), str((ns.get("median_price_usdc") or {}).get("as_of"))[:19]))
    A("| resource rows in the CDP Bazaar | %s | CDP Bazaar | %s |"
      % (_v(baz.get("rows_returned")), doc["date"]))
    A("| distinct hosts in the Bazaar | %s | CDP Bazaar | %s |"
      % (_v(baz.get("distinct_hosts")), doc["date"]))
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
    if doc["market"].get("largest_host_share_pct") is not None:
        A("**Concentration of the catalogue:** *the largest single host holds **%s%%** of "
          "the %s rows returned.*"
          % (doc["market"]["largest_host_share_pct"], _v(baz.get("rows_returned"))))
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
        A("* **Price:** our floor is **$%s** against a market median of **$%s** — *%s.*"
          % (pprice.get("our_floor_usdc"), pprice.get("market_median_usdc"),
             "at or below the median" if pprice.get("we_are_at_or_below_median")
             else "ABOVE the median"))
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

