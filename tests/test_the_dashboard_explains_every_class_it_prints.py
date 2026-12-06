# -*- coding: utf-8 -*-
"""The page must not explain a different number of classes from the one it prints.

WHY THIS FILE EXISTS. On 06.12.2026 the dashboard printed **four** payer badges — our
test, our demo key, a market check, a real client — and the prose directly beneath them
said *"Плащанията се делят на три"*, naming three. The class it omitted was `own_key`,
which is **144 of 208 payments and $2.51 of $2.94** — the largest class by money, and the
one a reader most needs to be told about, because 85% of the dollars on that page are our
own.

It was found by reading the live page rather than the screenshot that prompted the look:
the phrase does not appear in any Python file, and the four badge labels are a dict in
`main.py`. *A rendered page and its source are two different readings*, and only one of
them was being pinned.

**Nothing caught it because nothing connected the two.** The badge labels were pinned
(`tests/test_competitor_recon.py` checks that every label has a class) and the prose was
not checked against them, so a count in a `<dd>` could drift from a dict in `main.py`
forever. That is the defect this file closes.
"""
from __future__ import annotations

import os
import re
import sys

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

TEMPLATE = os.path.join(REPO, "templates", "dashboard.html")

#: Bulgarian numerals as the page writes them. Only the count matters, and only up to the
#: number of classes that can exist — so this is a lookup, not a parser.
NUMERALS_BG = {"две": 2, "три": 3, "четири": 4, "пет": 5, "шест": 6}


@pytest.fixture(scope="module")
def template():
    with open(TEMPLATE, encoding="utf-8") as handle:
        return handle.read()


@pytest.fixture(scope="module")
def class_labels():
    import main
    return main.PAYER_CLASS_LABELS_BG


def test_every_payer_class_has_a_label(class_labels):
    """Guard: an empty or renamed map would make the test below vacuous."""
    assert class_labels, "PAYER_CLASS_LABELS_BG is empty — the checks below prove nothing"
    assert len(class_labels) >= 4, (
        "the ledger has four classes (canary, own_key, sampler, external); a map with "
        "fewer means one is unlabelled and therefore invisible on the page")


def test_the_prose_does_not_state_a_different_number_of_classes(template, class_labels):
    """THE RULE. A sentence saying "три" over four badges is a false statement."""
    match = re.search(r"етикет от\s*<b>([а-я]+)</b>", template)
    if match is None:
        pytest.skip("the count sentence was reworded; re-derive the assertion rather "
                    "than deleting this test")
    stated = NUMERALS_BG.get(match.group(1))
    assert stated is not None, "unparsed numeral: %r" % match.group(1)
    assert stated == len(class_labels), (
        "the page says the payments carry %d labels and the code defines %d (%s) — the "
        "count in the prose must come from the classes, not from memory"
        % (stated, len(class_labels), ", ".join(sorted(class_labels))))


def test_the_old_three_class_sentence_is_gone(template):
    """The exact wording that was wrong, so a revert is caught even if the count changes."""
    assert "делят на три" not in template, (
        "the sentence that omitted the largest class by money is back")


def test_every_class_label_is_named_in_the_prose(template, class_labels):
    """Each class's own words must appear, so no class can be silently folded into another.

    `own_key` is the reason: it was folded into "наш тест" and is 85% of the dollars.
    """
    prose_start = template.find("Кой е „истински клиент")
    assert prose_start != -1, "the explanation section is gone"
    prose = template[prose_start:prose_start + 1400]
    for key, label in class_labels.items():
        # The badge label is "<words> — не е клиент", and one of them continues past a
        # comma ("пазарна проверка, робот — не е клиент"). The prose names the leading
        # phrase, so the comparison is on the first comma-or-dash-delimited fragment.
        # An earlier version split on the dash only and failed on `sampler` — the test was
        # wrong, not the page.
        head = re.split(r"[,—]", label)[0].strip()
        assert head, "%s has no leading phrase to look for" % key
        # **AS A NAME, NOT AS A PHRASE THAT HAPPENS TO APPEAR.** The first version of this
        # assertion looked for the bare phrase anywhere in the passage, and the proof
        # showed it passing while `own_key`'s badge was renamed — because the words also
        # occur in the sentence beside it. A class is named in this prose in bold, so that
        # is what is required; a class mentioned in passing is not a class explained.
        assert "<b>%s</b>" % head in prose, (
            "class %r is not NAMED in the explanation (looked for <b>%s</b>), so a reader "
            "is told about fewer classes than the page prints" % (key, head))
