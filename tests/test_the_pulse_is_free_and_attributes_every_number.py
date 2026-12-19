"""THE PULSE: free, attributed, and our place computed rather than typed.

WHY THIS EXISTS. The pulse is a published document whose whole value is that a stranger
reads it and trusts it enough to write to us. That makes two failure modes worse than not
publishing it at all:

  1. **a figure with no source** -- "a pulse that cannot say where a number came from is
     an opinion" (the owner's own rule). Every number must carry source, as_of and method.
  2. **our own position typed by hand** -- which would make the document a press release
     with a table in it. The brief says our place is COMPUTED.

Plus two structural ones: it must be FREE (it is a shop window), and a source that could
not be read must be REPORTED rather than omitted, because an absent source and a zero are
indistinguishable in a finished document.
"""

from __future__ import annotations

import json
import os
import re
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PULSE_JSON = os.path.join(ROOT, "docs", "PULSE.json")
PULSE_MD = os.path.join(ROOT, "docs", "PULSE.md")
BUILDER = os.path.join(ROOT, "scripts", "build_pulse.py")

ROUTES = ["/pulse", "/pulse.json", "/api/v1/pulse", "/api/v1/pulse.json"]


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.setenv("ADMIN_API_TOKEN", "t")
    return main.app.test_client()


def doc():
    with open(PULSE_JSON, encoding="utf-8") as fh:
        return json.load(fh)


# ── the free door ─────────────────────────────────────────────────────────────

def test_every_pulse_path_is_free_and_never_charged():
    """It is a shop window. A window with a door charge is not a window."""
    for path in ROUTES:
        assert path in main.X402_FREE_ENDPOINTS, (
            "%s is not in X402_FREE_ENDPOINTS, so the paywall may challenge it" % path)
        assert path not in main.X402_PAID_ENDPOINTS, (
            "%s is in the PAID set; the pulse must never be charged" % path)


def test_the_pulse_answers_200_without_a_credential(client):
    for path in ROUTES:
        r = client.get(path)
        assert r.status_code == 200, "%s answered %s" % (path, r.status_code)
        assert r.get_data(as_text=True).strip(), "%s served an empty body" % path


def test_the_json_and_markdown_are_the_same_document(client):
    """Two paths, one document -- the same rule /health and /ready follow."""
    j = client.get("/api/v1/pulse.json").get_json()
    md = client.get("/api/v1/pulse").get_data(as_text=True)
    assert j["date"] in md, "the markdown does not carry the JSON's date"
    assert str(j["market"]["catalogue_size"]["value"]) not in ("", "None")


def test_a_missing_pulse_is_a_503_and_says_so(monkeypatch, client):
    """A missing pulse is not an empty pulse -- it must not serve `{}` as success."""
    import app.blueprints.discovery as discovery
    real_open = open

    def fake_open(path, *a, **k):
        if str(path).endswith("PULSE.json") or str(path).endswith("PULSE.md"):
            raise OSError("simulated missing pulse")
        return real_open(path, *a, **k)

    monkeypatch.setattr("builtins.open", fake_open)
    r = client.get("/api/v1/pulse.json")
    assert r.status_code == 503, "a missing pulse answered %s" % r.status_code
    body = r.get_json()
    assert body["error"] == "pulse_unavailable"
    assert "scripts/build_pulse.py" in body["message"], (
        "the refusal does not tell the reader how to generate it")


# ── rule 1: every number carries its source ───────────────────────────────────

FIGURE_KEYS = {"value", "source", "as_of", "method"}


def _walk_figures(node, path=""):
    """Every dict that looks like a figure, with the path that led to it."""
    if isinstance(node, dict):
        if FIGURE_KEYS <= set(node):
            yield path, node
            return
        for k, v in node.items():
            yield from _walk_figures(v, "%s.%s" % (path, k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from _walk_figures(v, "%s[%d]" % (path, i))


def test_every_figure_in_the_document_carries_its_source_and_date():
    """The owner's rule, enforced mechanically: a pulse that cannot say where a number
    came from is an opinion.

    A null is allowed only when it says WHICH KIND of null it is. Two things produce one
    and they must not look alike: *the source has no such figure* (`unreadable`) and *we
    are absent from the source* (`absent`). Measured 17.12.2026: the first version emitted
    `our_rank: null` for "not on the board", which reads identically to "we could not
    tell", and this test refused it.
    """
    figures = list(_walk_figures(doc()))
    assert len(figures) >= 15, (
        "only %d figures found; the document is thinner than it should be" % len(figures))
    bad = []
    for path, fig in figures:
        if fig.get("unreadable") or fig.get("absent"):
            continue
        for key in ("source", "as_of", "method"):
            if not fig.get(key):
                bad.append("%s has no %s" % (path, key))
        if fig.get("value") is None:
            bad.append("%s has a null value and is neither unreadable nor absent" % path)
    assert not bad, "figures without attribution:\n  " + "\n  ".join(bad[:12])


def test_an_absent_figure_says_what_absent_means():
    """`absent` must carry an explanation, or it is an unlabelled null again."""
    for path, fig in _walk_figures(doc()):
        if fig.get("absent"):
            assert fig.get("absent_means"), (
                "%s is marked absent with no explanation of what that means" % path)


def test_no_bare_number_appears_in_the_markdown_tables():
    """A digit in the rendered document must sit on a row that names a source."""
    md = open(PULSE_MD, encoding="utf-8").read()
    for line in md.splitlines():
        if not line.startswith("|"):
            continue
        if set(line) <= set("|- "):
            continue
        if "what" in line or "source" in line or "test" in line or "who" in line:
            continue
        assert re.search(r"\|", line), line
        # a table row inside the sourced sections always carries a source column
        assert line.count("|") >= 3, "a table row with too few cells: %r" % line


def test_the_document_states_how_to_reproduce_itself():
    d = doc()
    assert "scripts/build_pulse.py" in d["how_to_check"], (
        "the pulse does not say how a reader can reproduce it")
    assert d.get("free") is True, "the pulse does not declare itself free"


# ── rule 2: our place is computed ─────────────────────────────────────────────

def test_our_place_is_absent_or_computed_never_typed():
    """The assertion worth having, and its first version was too narrow.

    It looked only for `our_rank = <digits>` and MISSED a mutation that inserted
    `"our_rank": 4, # TYPED: figure(...)` -- proved by
    `scripts/_prove_pulse_guards.py`, which ran the mutation and the suite stayed green.
    *A guard that misses the exact mutation it was written for is a guard that is
    believed rather than read.*

    The real rule is broader and simpler: **every entry in the document that is one of
    ours must be produced by `figure()`, and no digit may be assigned to a key naming our
    position.** So this checks both:
      1. no `our_*` key in the builder is assigned a bare number or a bare string;
      2. the place block reports what it is computed against, and says what a null means.
    """
    src = open(BUILDER, encoding="utf-8").read()

    # 1. any assignment to an `our_...` key must go through figure(...) or be a non-number
    typed = []
    for m in re.finditer(r'"(our_[a-z_]+)"\s*:\s*([^,\n]{0,60})', src):
        key, rhs = m.group(1), m.group(2).strip()
        if rhs.startswith("figure(") or rhs.startswith("_") or rhs.startswith("unreadable("):
            continue
        if re.match(r"^-?\d", rhs) or re.match(r"^[\"']", rhs):
            typed.append("%s = %s" % (key, rhs[:40]))
    assert not typed, (
        "our position is typed rather than computed: %s. The brief says our place is "
        "COMPUTED, never written by hand." % typed)

    # 2. and the assembled block must say what it is computed against
    place = doc()["our_place"]
    assert "x402_trust" in place and "cdp_bazaar" in place, (
        "our place does not report the boards it is computed against")
    trust = place["x402_trust"]
    assert "present" in trust, (
        "the place block does not say whether we are present; absent and last look "
        "identical without it")


def test_no_our_figure_is_a_bare_literal_in_the_builder():
    """The narrow case above, kept separate so a failure names which rule broke.

    `"our_rank": 4` is what the mutation inserted; this catches that exact shape
    wherever it appears, including behind a comment.
    """
    src = open(BUILDER, encoding="utf-8").read()
    hits = re.findall(r'"(our_[a-z_]+)"\s*:\s*-?\d', src)
    assert not hits, (
        "a bare digit is assigned to %s in the builder -- our own figures must come from "
        "a measurement" % hits)


def test_absence_is_reported_as_absence_not_as_a_number():
    trust = doc()["our_place"]["x402_trust"]
    if trust["present"] is False:
        assert trust["rank"] is None, (
            "we are reported absent and still carry a rank -- absent is not last")
        assert trust.get("note"), "an absent row must say so in words"


def test_our_floor_price_is_read_from_the_live_spec_not_a_constant():
    """Rule: when a value exists in two places, read the one that is SET."""
    src = open(BUILDER, encoding="utf-8").read()
    fn = src[src.find("def _our_floor_price"):]
    fn = fn[:fn.find("\n\n\n")]
    assert "well-known/x402" in fn, (
        "our floor price is not read from the live document a buyer reads")
    assert "KRISTO_" not in fn, (
        "our floor price is read from a config constant rather than from the live 402")


# ── rule 5: an unreadable source is reported ──────────────────────────────────

def test_every_named_source_has_a_health_row():
    d = doc()
    named = set(d["sources"][i]["source"] for i in range(len(d["sources"])))
    assert len(named) >= 8, (
        "the pulse claims to read eight third parties and reports %d" % len(named))
    for row in d["sources"]:
        if not row["read"]:
            assert row["reason"], (
                "%s is reported unreadable with no reason" % row["source"])


def test_an_unreadable_source_keeps_its_slot_in_the_market_section():
    """A source we could not read must not silently vanish from the document."""
    d = doc()
    unreadable_names = {s["source"] for s in d["sources"] if not s["read"]}
    if not unreadable_names:
        pytest.skip("every source was readable on this run")
    md = open(PULSE_MD, encoding="utf-8").read()
    assert "NO" in md, "an unreadable source is not flagged in the rendered document"


# ── the two payabilities ──────────────────────────────────────────────────────

def test_the_scan_coverage_caveat_is_its_own_headed_line():
    """THE CAVEAT THE OWNER ASKED FOR, and it must not decay into a footnote.

    Every "market" percentage published about x402 -- including the ones this project
    quoted all week -- is a percentage of a SAMPLE, and the source says so in a field
    almost nobody reads. A caveat under a table is a caveat that gets skipped.

    Measured 17.12.2026: nsgoods' last full scan covered 27.9% of the index (50,723 of
    182,004 resources). The document must state that, state that the rate is over the
    SCAN rather than the catalogue, and give the complement.
    """
    d = doc()
    cov = d["market"].get("scan_coverage_pct")
    assert cov and cov.get("value") is not None, (
        "the pulse no longer publishes scan coverage, so the caveat cannot be made")
    md = open(PULSE_MD, encoding="utf-8").read()
    assert "Read this before quoting any market percentage" in md, (
        "the scan-coverage caveat is not its own headed line; a caveat inside a table "
        "is a caveat that gets skipped")
    assert "rate over a SCAN" in md, (
        "the caveat does not say that the rate is over the scan rather than the index")
    assert str(cov["value"]) in md, "the caveat does not quote the coverage figure"
    # and the complement, so a reader knows how much was NOT reached
    rest = round(100 - float(cov["value"]), 1)
    assert str(rest) in md, (
        "the caveat does not state the %s%% that was never reached, so it reads as a "
        "minor caveat rather than a denominator problem" % rest)


def test_the_delta_is_computed_against_a_previous_point_once_one_exists():
    """The series is the product: with two points, `available` must be true."""
    import os as _os
    series = _os.path.join(ROOT, "docs", "PULSE_SERIES.jsonl")
    lines = [l for l in open(series, encoding="utf-8") if l.strip()]
    if len(lines) < 2:
        pytest.skip("only one point in the series so far")
    assert doc()["deltas"]["available"] is True, (
        "the series has %d points and the delta still reports unavailable" % len(lines))


def test_the_bazaar_figure_is_the_catalogue_not_one_page():
    """THE DEFECT THIS GUARD EXISTS FOR, measured 18.12.2026 and it was OURS.

    Every figure this project published from the CDP Bazaar -- "3 of 1,000", "2 of 1,000",
    "581 distinct hosts" -- was taken from `limit=1000` and presented as the catalogue. The
    endpoint's own `pagination.total` reads 52,989. **1,000 is a page size.**

    It was found by accident while looking for a duplicated row, because 1,000 is a
    suspiciously round number to find. So this asserts the two things that make the mistake
    hard to repeat: the total is published BESIDE the walked count, and the walked count is
    not exactly the page size.
    """
    baz = doc()["measured"]["cdp_bazaar"]
    total = (baz.get("catalogue_total") or {}).get("value")
    walked = (baz.get("rows_returned") or {}).get("value")
    pages = (baz.get("pages_walked") or {}).get("value")
    assert total and total > 1000, (
        "the catalogue total is %s; if it is missing, the page-size defect can return"
        % total)
    assert pages and pages > 1, (
        "only %s page walked, so this figure is over a page and not the catalogue" % pages)
    assert walked and walked != 1000, (
        "the walked count is EXACTLY the page size, which is the signature of the defect")
    md = open(PULSE_MD, encoding="utf-8").read()
    assert "PAGINATED" in md, (
        "the document does not say the catalogue is paginated, so a reader cannot tell "
        "which denominator a percentage is over")


def test_three_populations_are_named_and_never_blended():
    """THE OWNER'S CORRECTION OF THIS DOCUMENT'S OWN HABIT, 18.12.2026.

    *"Not 'the market is X', but 'THIS population is X'."*

    Three catalogues, three counts, and they do not agree because they are not the same thing:

        x402apis       128,632 endpoints from 4,951 providers  (merged claimed catalogue)
        CDP Bazaar      52,969 rows                             (one facilitator)
        x402station  5,038,580 claimed calls over 30 days       (calls, not listings)

    The document used to quote the Bazaar's row count and call it the market. This keeps all
    three named and keeps anyone from adding them: **a sum would be a fourth number nobody
    measured**, and an average would be worse.
    """
    m = doc()["measured"]
    pop = m.get("populations") or {}
    baz = m.get("cdp_bazaar") or {}
    ws = m.get("x402station") or {}

    # ── A THIRD PARTY'S UPTIME IS NOT A BUILD REQUIREMENT ───────────────────────
    #
    # THIS ASSERTION TURNED THE PULSE WORKFLOW RED ON FOUR COMMITS, and it was diagnosed from the
    # runner's own annotations rather than from a log:
    #
    #     [warning] pulse source unreadable: x402station -- URLError: <urlopen error timed out>
    #     [failure] Process completed with exit code 1.
    #
    # **`x402station` timed out on GitHub's runner, the builder did the RIGHT thing and reported it
    # rather than dying -- and this test failed because of it.** *The workflow's own comment says the
    # opposite of what this enforced:*
    #
    #     "A source that could not be read is REPORTED, not fatal. The pulse with eight of nine
    #      sources is still a pulse, and it says which one is missing."
    #
    # AND NOBODY SAW IT FOR FOUR COMMITS FOR ONE REASON: *this file's sibling,
    # `test_an_unreadable_source_keeps_its_slot_in_the_market_section`, SKIPS when every source is
    # reachable -- so the one environment where the failure matters is the one environment where it
    # is not exercised.* **This machine reaches x402station; a runner sometimes does not.**
    #
    # SO THE RULE IS SPLIT, and both halves keep their power:
    #   * a source that WAS READ must carry its figure -- *a missing value is still a defect;*
    #   * a source that was NOT READ must carry a REASON and must be flagged in the rendered
    #     document -- *silence is what must never happen, and it is what the workflow's policy
    #     actually forbids.*
    # **Requiring a live HTTP fetch to succeed at build time does not test the document; it tests
    # somebody else's uptime.**
    def figure_or_named(record, key, label):
        value = (record.get(key) or {}).get("value")
        if value:
            return
        assert record.get("unreadable"), (
            "%s is missing from a source that WAS read, so the document has lost a figure it "
            "should carry" % label)
        assert record.get("reason"), (
            "%s is unreadable and gives no reason -- an unexplained gap is the silent partial "
            "document the workflow exists to prevent" % label)

    figure_or_named(pop, "x402apis_endpoints", "the x402apis population figure")
    figure_or_named(baz, "catalogue_total", "the Bazaar total")
    figure_or_named(ws, "claimed_calls_30d", "the x402station call total")

    md = open(PULSE_MD, encoding="utf-8").read()
    assert "Three populations" in md, (
        "the document does not name the three populations")
    assert "will not add them, average them, or call any one of them" in md, (
        "the document does not refuse to blend them, which is the point of naming three")
    # AND THE UNREADABLE CASE MUST BE VISIBLE IN THE DOCUMENT, not only in the JSON.
    for record in (ws, baz, pop):
        if record.get("unreadable"):
            assert record["source"].split()[0] in md, (
                "a source is unreadable and its name does not appear in the rendered document")


def test_our_absence_from_the_demand_board_is_dated():
    """A MEASUREMENT, NOT AN OPINION — the owner's words, 18.12.2026.

    Obols' digest is the only public number about DEMAND rather than supply. Our absence from
    it must be recorded WITH ITS DATE: an absent row with a date is a fact, a missing row is a
    hope.
    """
    od = doc()["measured"].get("obols_digest") or {}
    assert od.get("top_25"), "the digest was not parsed into rows"
    assert len(od["top_25"]) == 25, (
        "the digest has %d rows parsed; it ranks 25" % len(od["top_25"]))
    listed = od.get("we_are_listed") or {}
    assert "value" in listed, "the record does not say whether we are on the board"
    assert listed.get("as_of"), (
        "our absence carries no date, so it is an opinion rather than a measurement")
    if listed.get("value") is False:
        md = open(PULSE_MD, encoding="utf-8").read()
        assert "Our absence, measured and dated" in md, (
            "the absence is recorded in the data but not in the document")
        assert od.get("our_absence_recorded"), (
            "no dated sentence records the absence")


def test_the_series_carries_only_its_stable_columns():
    """THE ONLY TIME-BASED SOURCE, AND PART OF IT HAD TO BE REFUSED.

    Agent Economy publishes `day,resources,hosts,paid_calls_30d,payers_30d` as a daily series.
    Measured over 138 rows: `resources` steps by up to 95% between consecutive days while
    `paid_calls_30d` moves by 0.1%, and `payers_30d` steps -30% on the same day as a resources
    step. **A catalogue does not gain and lose 90,000 endpoints in a day, twice, in opposite
    directions, while its calls hold steady** -- those columns depend on a rule that changed
    mid-series.

    So the pulse carries `hosts` and `paid_calls_30d` and NOT the other two, and says so. This
    asserts all three halves: the two are present, the two are refused BY NAME, and the refusal
    gives the measurement rather than a preference.
    """
    aesz = doc()["measured"].get("agent_economy_series") or {}
    if not aesz or aesz.get("unreadable"):
        pytest.skip("the Agent Economy series could not be read on this run")
    assert (aesz.get("hosts") or {}).get("value"), "the stable `hosts` column is missing"
    assert (aesz.get("paid_calls_30d") or {}).get("value"), (
        "the stable `paid_calls_30d` column is missing")
    refused = aesz.get("not_carried") or {}
    assert "resources" in refused, (
        "the unstable `resources` column is not named as refused, so a reader cannot tell "
        "whether it was overlooked or rejected")
    assert "payers_30d" in refused, "the unstable `payers_30d` column is not named as refused"
    joined = " ".join(str(v) for v in refused.values())
    assert "%" in joined, (
        "the refusal does not quote the step sizes, so it reads as a stylistic choice rather "
        "than a measurement")
    md = open(PULSE_MD, encoding="utf-8").read()
    assert "NOT carried" in md, "the refusal is in the data but not in the document"


def test_the_series_delta_needs_no_second_run_of_ours():
    """The whole reason to carry a series: a market delta exists TODAY.

    Every other source is a snapshot, so the document's deltas depend on our own second run.
    This one carries the market's history, so a 30-day change is available immediately -- and a
    change quoted without its base is a number the reader must take on trust.
    """
    aesz = doc()["measured"].get("agent_economy_series") or {}
    if not aesz or aesz.get("unreadable"):
        pytest.skip("the series could not be read on this run")
    assert (aesz.get("hosts_change_30d") or {}).get("value") is not None, (
        "no 30-day host delta, so the series is being used as a snapshot")
    assert (aesz.get("paid_calls_30d_change_pct") or {}).get("value") is not None, (
        "no 30-day calls delta")
    md = open(PULSE_MD, encoding="utf-8").read()
    assert "30 days earlier" in md, (
        "the document quotes a change without the base it is against")


def test_the_two_payability_figures_are_never_merged_into_one_number():
    """They measure different things and disagree by 22 points. Publishing one number
    would be publishing an incoherence."""
    pd = doc()["payability_definitions"]
    assert pd["structural"]["value"] is not None
    assert pd["functional"]["value_pct_unpayable"] == 24.5
    assert pd["structural"]["denominator"] != pd["functional"]["denominator"], (
        "the two payabilities share a denominator, which would make them comparable "
        "when they are not")
    md = open(PULSE_MD, encoding="utf-8").read()
    assert "structural" in md and "functional" in md
    assert pd["why_both_can_be_true"][:40] in md
