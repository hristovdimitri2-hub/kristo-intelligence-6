"""The free sample must show what MISSING evidence looks like, not only what a complete read looks like.

**Asked for by a consumer, by name.** *HydraAgentLabs tested this sample with their own parser on
26.12.2026 and reported the ambiguity in their own words: "our main ambiguity was how
coverage.complete=true coexists with figures_are=floors", and asked for two companion cases — a partial
read that observed **zero** payers, and `not_computed` — "each with a reason explaining what remains
unknown … that would let agents test missing evidence without a paid request."*

**WHY THIS IS A GUARD AND NOT A NICETY.** *A sample that only ever shows a complete read teaches a parser
that a partial read is a zero, and a zero about somebody's address is a claim, not an absence.* The two
cases below are the two ways this product says "I do not know", and each has to keep saying it:

* `partial_zero` — counted nothing, but **the window was not fully read**, so the zero is a lower bound;
* `not_computed` — nothing is held, which is a statement about US and never about the address.

*And the caveat must come from the same derivation the real report uses (`figure_status`), because two
hand-written copies of one caveat is exactly how a sample starts teaching a shape the product stopped
producing.*
"""

import pytest

CASE_URL = "/api/v1/verify-seller/cached/sample"
OTHER_SAMPLE_URL = "/api/v1/verify-seller/sample"
RECEIVER = "0x1111111111111111111111111111111111111111"


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    import main
    yield main.app.test_client()


def _case(client, case, url=CASE_URL):
    response = client.get("%s?case=%s&receiver=%s" % (url, case, RECEIVER))
    assert response.status_code == 200, response.status_code
    return response.get_json() or {}


# ── the ordinary sample is untouched ─────────────────────────────────────────

def test_the_ordinary_sample_is_what_it_was(client):
    """No `case` means no change — a fix for a parser must not move the document it already parses."""
    body = (client.get(CASE_URL).get_json() or {})
    example = body.get("output_example") or {}

    assert body.get("case") is None, body.get("case")
    assert example.get("read") == "cached", example.get("read")
    assert "output_example" in body and "paid_route" in body and "input" in body


def test_an_unknown_case_falls_back_instead_of_failing(client):
    """*A free sample that 400s on a typo teaches a parser nothing and costs a buyer a round trip.*"""
    body = (client.get(CASE_URL + "?case=partial_zer&receiver=" + RECEIVER).get_json() or {})
    assert (body.get("output_example") or {}).get("read") == "cached", body


# ── partial_zero: a zero that is not a fact ──────────────────────────────────

def test_partial_zero_is_a_floor_and_says_so_where_the_numbers_are(client):
    """THE CASE A COMPLETE READ CAN NEVER SHOW, and the one a parser is likeliest to read as a clean zero."""
    from services.seller_audit import figure_status

    body = _case(client, "partial_zero")
    example = body["output_example"]
    label, note = figure_status("partial")

    assert example["read"] == "partial", example["read"]
    assert example["coverage"]["complete"] is False, example["coverage"]
    assert example["coverage"]["failed_ranges"] > 0, example["coverage"]

    assert example["payer_analysis"]["unique_payers"] == 0, "this case exists to show a zero"
    assert example["figures_are"] == label, (
        "the sample's caveat does not come from the derivation the real report uses: %r vs %r"
        % (example["figures_are"], label))
    assert example["figures_are_note"] == note, "the sample and the report disagree about the same read"
    assert example["payer_analysis"]["counts_are_floors"] is True, example["payer_analysis"]
    assert example["payer_analysis"]["counts_are_floors_note"] == note, example["payer_analysis"]


def test_partial_zero_explains_what_remains_unknown(client):
    """The reason is the deliverable: without it the two cases are two more documents to guess at."""
    body = _case(client, "partial_zero")

    reason = body.get("case_reason") or ""
    assert len(reason) > 200, "a one-line reason is a decoration, not an explanation: %r" % reason
    assert "lower bound" in reason, reason
    assert "zero" in reason, reason


def test_partial_zero_is_not_a_claim_about_the_address(client):
    """A zero observed on an unfinished read must not be publishable as evidence of absence."""
    example = _case(client, "partial_zero")["output_example"]

    verdict = str(example.get("verdict", "")).lower()
    assert "partial" in verdict and "not" in verdict, example.get("verdict")
    assert example.get("payer_analysis", {}).get("counts_are_floors") is True, (
        "a zero on a partial read was published as a total")


# ── not_computed: our ignorance, never their reputation ──────────────────────

def test_not_computed_carries_no_number_to_misread(client):
    """*A buyer must not receive our ignorance dressed as their reputation.*

    So the document has to be missing the fields a parser reads a count from — **a `distinct_payers: 0`
    here would be the single most damaging number this service could publish**, and no amount of prose
    beside it would undo a parser that read it.
    """
    example = _case(client, "not_computed")["output_example"]

    assert example["read"] == "not_computed", example["read"]
    assert example["served_from_cache"] is False, example
    assert example["computed_at"] is None, example
    for field in ("distinct_payers", "payer_analysis", "repeat_payers", "figures_are", "verdict"):
        assert field not in example, (
            "%s is present on a not_computed answer, so a parser can read a count out of a non-answer"
            % field)


def test_not_computed_says_whose_ignorance_it_is(client):
    body = _case(client, "not_computed")

    reason = (body.get("case_reason") or "").lower()
    assert "ours" in reason or "about us" in reason, reason
    assert "unknown" in reason, reason
    assert "never" in reason, reason


def test_both_companion_cases_are_served_from_both_sample_paths(client):
    """The two paths are two prices for one shape, so a companion case belongs on both."""
    for url in (CASE_URL, OTHER_SAMPLE_URL):
        for case in ("partial_zero", "not_computed"):
            body = _case(client, case, url)
            assert body.get("case") == case, (url, case, body.get("case"))
            assert body.get("paid_route"), (url, case)
