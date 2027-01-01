"""A cached verdict is qualified by the coverage of the audit that produced it.

**REPORTED BY A CONSUMER, 01.01.2027.** *HydraAgentLabs parsed the free seller-audit sample with their own
parser and asked the question in their own words: "our main ambiguity was how `coverage.complete=true`
coexists with `figures_are=floors`".*

**They cannot coexist, and the sample and the product disagreed about the same field:**

* the sample advertised `coverage.complete: true` **beside** `figures_are: "floors"`;
* a real cached answer went through `figure_status`, whose branches are `failed` / `partial` / **everything
  else** — so the word `"cached"` fell into the default and was stamped **"complete"** no matter what the
  stored audit had actually managed to read.

*That is the defect class this project keeps meeting: a caveat that rides on a default branch is a caveat
nobody decided, and a number whose qualifier was chosen by accident is a number that can be read wrong.*

The rule now, and the guards below hold it: **a cached report's figures are qualified by its own
`coverage`** — `complete`, `partial`, or `unknown` when the report does not say.
"""

from services.seller_audit import figure_status, figure_status_for, stamp_figure_status


def test_a_complete_cached_report_is_qualified_complete():
    report = {"read": "cached", "coverage": {"lookback_days": 7, "complete": True}}

    label, note = figure_status_for(report)

    assert label == "complete", label
    assert note == figure_status("complete")[1], "two derivations of one caveat"


def test_a_partial_cached_report_is_qualified_as_a_floor():
    report = {"read": "cached", "coverage": {"lookback_days": 7, "complete": False}}

    label, note = figure_status_for(report)

    assert label == "floors", label
    assert note == figure_status("partial")[1], note


def test_a_cached_report_that_does_not_say_is_unknown_rather_than_complete():
    """THE DEFECT ITSELF: "cached" used to land on the default branch and become "complete".

    *A verdict whose window nobody can vouch for must not be published as totals* — and "unknown" is the
    honest word, with a note that says what is missing rather than borrowing the one written for a failed
    chain read.
    """
    for report in ({"read": "cached"},
                   {"read": "cached", "coverage": {}},
                   {"read": "cached", "coverage": None}):
        label, note = figure_status_for(report)
        assert label == "unknown", (report, label)
        assert "cache" in note.lower(), note
        assert "was not read" not in note, (
            "the note written for a failed chain read was borrowed by a cached one: %r" % note)


def test_the_stamp_writes_the_qualifier_into_the_report_and_into_the_numbers():
    """*Two placements, one derivation* — the field beside the headline and the one inside the figures."""
    report = {"read": "cached", "coverage": {"complete": False},
              "payer_analysis": {"unique_payers": 3}}

    stamp_figure_status(report)

    assert report["figures_are"] == "floors", report
    assert report["payer_analysis"]["counts_are_floors"] is True, report
    assert report["payer_analysis"]["counts_are_floors_note"] == report["figures_are_note"]


def test_the_published_sample_agrees_with_its_own_coverage():
    """The sample a buyer reads must not contradict itself — the pair HydraAgentLabs found."""
    from main import _BAZAAR_OUTPUT_EXAMPLES

    example = _BAZAAR_OUTPUT_EXAMPLES["/api/v1/verify-seller/cached"]
    expected, _note = figure_status_for({"read": "cached", "coverage": example["coverage"]})

    assert example["figures_are"] == expected, (
        "the cached sample says %r beside coverage.complete=%r"
        % (example["figures_are"], example["coverage"].get("complete")))


def test_every_published_example_agrees_with_its_own_coverage():
    """The guard is over ALL examples, because one hand-written pair is how this started."""
    from main import _BAZAAR_OUTPUT_EXAMPLES

    offenders = []
    for path, example in _BAZAAR_OUTPUT_EXAMPLES.items():
        if not isinstance(example, dict) or "figures_are" not in example:
            continue
        coverage = example.get("coverage")
        read = str(example.get("read") or "")
        if not isinstance(coverage, dict) or "complete" not in coverage:
            continue
        expected, _note = figure_status_for({"read": read, "coverage": coverage})
        if example["figures_are"] != expected:
            offenders.append((path, example["figures_are"], expected))
    assert not offenders, (
        "examples whose qualifier contradicts their own coverage: %s" % offenders)
