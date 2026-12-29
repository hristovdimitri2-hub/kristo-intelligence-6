"""Offline guards for `scripts/circle_discovery.py`.

WHY THESE ARE OFFLINE. The tool's whole job is to read somebody else's live catalogue, so a
test that hit that catalogue would be red whenever Circle is slow, changed or down — and a
test that measures two things at once measures neither. What is guarded here is the part
that is ours: that the endpoint is the documented one, that a listing is parsed where the
provider name actually lives, that the configured receiver is never typed into the source,
and that every run states what the catalogue cannot say.

THE LIMIT TEST IS THE IMPORTANT ONE, for the same reason as in
`tests/test_unpaid_probe_host.py`: **a directory listing looks like a quality signal and is
not one.** Circle's catalogue says what a service declares; no field in it says whether a
paid call delivered anything, and this project's arrival in a directory must never be read
as evidence about its own delivery record — which is published separately, as a number.
"""
from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import circle_discovery as cd  # noqa: E402

SOURCE = (ROOT / "scripts" / "circle_discovery.py").read_text(encoding="utf-8")


def test_the_endpoint_is_the_one_their_documentation_publishes():
    """If this drifts, every measurement the tool makes is about a different catalogue."""
    assert cd.ENDPOINT == "https://api.circle.com/v2/x402/discovery/resources"


def test_the_provider_name_is_read_from_where_it_lives():
    """`fields=resource,metadata.provider.name` returns no provider name at all — measured
    on 29.12.2026, and the reason this tool reads whole items rather than asking for a
    field subset it would then silently report as empty."""
    item = {"resource": "https://example.test/x",
            "metadata": {"provider": {"name": "Example", "category": "INFRASTRUCTURE"}}}
    assert cd.provider_of(item)["name"] == "Example"
    assert cd.provider_of({}) == {}


def test_the_receiver_is_read_from_config_and_never_typed():
    """The project's rule: the receiver comes from `config.get_base_fee_receiver()`. A
    wallet address pasted into a script is a second source of truth for where money goes."""
    assert "config.get_base_fee_receiver()" in SOURCE
    assert "0xB4Fc" not in SOURCE
    assert "0xb4fc" not in SOURCE.lower()


def test_every_run_states_what_a_listing_cannot_say():
    text = cd.LIMIT.lower()
    assert "declares" in text
    assert "delivered" in text
    assert "never a quality score" in text


def test_the_limit_is_printed_by_every_reporting_path():
    """A limit that lives in a constant nobody prints is a comment."""
    assert SOURCE.count("print(LIMIT)") >= 3
