"""The rule we publish and the sample we publish must agree — and the checker must be able to say no.

WHY THIS EXISTS. `Sarmad Siddiqui` reported in `x402-foundation/x402#4367` on 30.12.2026 that a
required-fields-only check **missed nine responses that failed the seller's own published schema** — *"an
optional field was present as `null` where the schema specified an array"* — and that all nine came from one
route. The question that leaves every seller in that thread, this one included, is narrow and checkable:

    does the sample WE publish obey the rule WE publish?

`scripts/selfcheck_output_schema.py` answers it against the live listings (13 paid routes, 13 pass, 0 fail on
30.12.2026). These tests hold the two things that make that answer trustworthy:

1. **The convention, read the way the maintainer read it.** `extensions.bazaar.schema.properties.output` is a
   DESCRIPTOR carrying `type`, `required` and an `example` field; **the rule is the `example` inside it**, and
   the seller's sample is `extensions.bazaar.info.output.example`. The first version of the script validated
   the sample against the descriptor and reported all thirteen routes failing on
   `(root): 'type' is a required property` — *a checker failing everything is a checker to doubt before a
   service to accuse.* This test pins the reading so a future edit cannot quietly revert it.

2. **A detector that has been seen to refuse.** The null-where-a-container-is-promised case is the exact
   substitution Sarmad found, and a validator alone only says "failed": the value of naming it is that a
   seller learns whether to correct the answer or the rule. *A guard never seen to refuse is not a guard, so
   the refusal is in here rather than asserted in a comment.*
"""
from __future__ import annotations

import importlib
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts import selfcheck_output_schema as check  # noqa: E402


def test_the_validator_is_actually_installed_here():
    """The checker's ability to answer at all is checked, because `unclear` is not a pass.

    *This test exists because the first push of this file went red on CI: every assertion below needs a
    JSON Schema validator, CI installs `requirements-dev.txt`, and `jsonschema` was not in it — so the
    tests did not fail on a wrong answer, they failed on no answer at all, which reads as a broken test
    rather than as a missing dependency.* **A guard whose answer is `unclear` on CI is a guard that never
    refuses there**, so the dependency is declared and this names it when it is absent.
    """
    try:
        importlib.import_module("jsonschema")
    except ImportError:  # pragma: no cover - the point is that this must not happen on CI
        raise AssertionError(
            "jsonschema is not installed, so the output-schema self-check cannot pass or fail here. "
            "It is declared in requirements-dev.txt, which is the file CI installs — a missing "
            "dependency is not an unclear result, it is a check that did not run.")

#: A listing shaped like ours: the rule lives INSIDE the output descriptor, and the seller's sample sits
#: beside it in `info.output.example`.
CHALLENGE = {
    "extensions": {
        "bazaar": {
            "info": {"output": {"example": {"ok": True, "notes": [], "coverage": {"complete": True}}}},
            "schema": {
                "type": "object",
                "properties": {
                    "input": {"type": "object"},
                    "output": {
                        "type": "object",
                        "required": ["type"],
                        "properties": {
                            "type": {"type": "string"},
                            "example": {
                                "type": "object",
                                "required": ["ok", "notes"],
                                "properties": {
                                    "ok": {"type": "boolean"},
                                    "notes": {"type": "array"},
                                    "coverage": {"type": "object"},
                                },
                            },
                        },
                    },
                },
            },
        }
    }
}


def test_the_rule_is_the_example_inside_the_output_descriptor():
    rule, example = check.rule_and_example(CHALLENGE)
    assert rule is not None, "the rule was not found where the convention puts it"
    assert rule.get("required") == ["ok", "notes"], (
        "the rule read here is the descriptor, not the schema inside it — validating a response against "
        "the descriptor fails every route, which is what happened on 30.12.2026")
    assert example == {"ok": True, "notes": [], "coverage": {"complete": True}}
    assert "type" not in rule.get("required", []), (
        "the descriptor's own `required: ['type']` leaked into the rule")


def test_the_sample_that_obeys_the_rule_passes():
    rule, example = check.rule_and_example(CHALLENGE)
    assert check.check(rule, example)["verdict"] == "pass"


def test_a_null_where_the_rule_promises_an_array_is_named_and_refused():
    """Sarmad's exact substitution, on purpose, so the detector is seen to refuse."""
    rule, example = check.rule_and_example(CHALLENGE)
    broken = dict(example, notes=None)
    result = check.check(rule, broken)
    assert result["verdict"] == "fail"
    assert "notes" in result["detail"] and "container" in result["detail"], (
        "the failure must name the field and the substitution, not only the verdict — a seller reads it "
        "to decide whether to fix the answer or the rule")


def test_a_null_where_an_object_is_promised_is_also_named():
    rule, example = check.rule_and_example(CHALLENGE)
    result = check.check(rule, dict(example, coverage=None))
    assert result["verdict"] == "fail"
    assert "coverage" in result["detail"]


def test_a_missing_example_or_a_missing_rule_is_unclear_and_never_a_pass():
    """Silence is not agreement: with nothing to check, the answer is `unclear`."""
    rule, _ = check.rule_and_example(CHALLENGE)
    assert check.check(rule, None)["verdict"] == "unclear"
    assert check.check(None, {"ok": True})["verdict"] == "unclear"
    assert check.check({}, {"ok": True})["verdict"] == "unclear"
