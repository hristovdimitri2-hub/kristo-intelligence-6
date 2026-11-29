"""Tests for the published-suite-size bumper.

The bumper exists because the published number is maintained by hand in three
places and that has failed twice: once by mangling the encoding of both files, and
once by simply not being updated, which put CI red on main. These tests cover the
parts that can be covered cheaply — that the three sites are still where the tool
thinks they are, and that the safety comparison used before writing is sensitive to
anything other than digits.

The end-to-end property (wrong count -> write -> byte-identical files) was proved by
running it: set all three sites to a wrong value, and the files came back with an
identical sha256, no BOM, no line-ending change and all 34 em-dashes intact.
"""
import importlib
import re
from pathlib import Path

bump = importlib.import_module("scripts.bump_suite_count")
REPO = Path(__file__).resolve().parents[1]


def test_every_published_site_is_still_where_the_tool_expects_it():
    """A fourth place to update, or a renamed constant, must fail loudly.

    The tool requires exactly one match per site precisely so that adding a new
    surface for the count cannot be silently missed — which is the same failure as
    forgetting to update one of the existing three.
    """
    assert bump.SITES, "there must be sites to check"
    for relpath, pattern, name in bump.SITES:
        text = (REPO / relpath).read_text(encoding="utf-8")
        found = re.findall(pattern, text)
        assert len(found) == 1, (
            "%s: expected exactly 1 match of %r in %s, found %d"
            % (name, pattern, relpath, len(found)))


def test_the_safety_check_ignores_digits_and_notices_anything_else():
    """This is the property that stands between the tool and the incident it exists
    to prevent. Before writing, the old and new text are compared with every digit
    run replaced by '#'; if anything except a count moved, the write does not
    happen.

    It has to be insensitive to the number, or it would refuse every legitimate
    bump, and sensitive to a changed character, or it would wave through exactly
    the em-dash damage that corrupted README.md.
    """
    assert bump.digits_stripped("1663 tests") == bump.digits_stripped("1666 tests")
    assert bump.digits_stripped("1663") == bump.digits_stripped("999999")

    # The original accident, in miniature: one em-dash became three other
    # characters. Digits are untouched, so only a character-sensitive comparison
    # can see it.
    good = "a label \u2014 measured"
    damaged = "a label \u0432\u0402\u201d measured"
    assert bump.digits_stripped(good) != bump.digits_stripped(damaged)


def test_the_three_published_sites_agree_with_each_other():
    """Cheap, and it needs no pytest run: the two README numbers and the constant
    /validation serves describe one suite, so they cannot disagree. The suite-level
    test compares them against the collected count; this one catches a partial
    update even when the suite is not being collected.
    """
    numbers = []
    for relpath, pattern, _name in bump.SITES:
        text = (REPO / relpath).read_text(encoding="utf-8")
        numbers.append(int(re.findall(pattern, text)[0]))
    assert len(set(numbers)) == 1, "published counts disagree: %s" % numbers
