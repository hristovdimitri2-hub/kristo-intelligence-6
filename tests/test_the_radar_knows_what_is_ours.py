"""The radar's classifier decides what is ours, and it must not silently drop the rest.

Two rules worth pinning: a title that names our subject is flagged, and **an item the classifier cannot
decide is printed rather than dropped** — *a radar that quietly discards what it does not recognise is a
radar that reports the ecosystem as quieter than it is.*
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts import ecosystem_radar as radar  # noqa: E402


def test_a_title_about_our_subject_is_flagged():
    for title in ("docs(bazaar): a catalog entry is a snapshot",
                  "fix(x402): settle the payment twice",
                  "feat: add a facilitator for USDC",
                  "counterparty risk in agent payments"):
        assert radar.ours(title) == "yes", title


def test_a_title_the_classifier_cannot_place_is_undecided_rather_than_dropped():
    """`?` is the honest answer, and the radar prints those items when asked for `--all`."""
    assert radar.ours("chore: bump the linter to 4.2") == "?"
    assert radar.ours("") == "?"
    assert radar.ours(None) == "?"


def test_every_watched_repository_says_why_it_is_watched():
    """A watch list without reasons becomes a list nobody dares prune."""
    assert radar.WATCH, "the watch list is empty"
    for full, why in radar.WATCH:
        assert "/" in full, full
        assert len(why) > 15, "no reason given for watching %s" % full


def test_the_radar_does_not_claim_to_read_what_it_cannot():
    """The module docstring has to say what is unreachable, or the next reader assumes full coverage."""
    doc = radar.__doc__ or ""
    for limit in ("Reddit", "X has no credential", "readable half"):
        assert limit in doc, "the radar does not state the limit: %r" % limit
