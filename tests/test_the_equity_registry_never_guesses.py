"""The registry must say what it knows and when — and must never guess a contract it does not hold.

Phase 0 of `docs/PLAN_TOKENIZED_EQUITY.md`. The product's first step is a **name** for a flow the existing
read already sees, and a name is only worth having if it is checkable: **every labelled flow must be able to
quote the universe it was labelled against.**

**The failure this file guards against is the opposite of a miss.** *A registry guessed from symbol names
would label the wrong contract, and a wrong label is worse than no label — it makes the product look like it
worked.* So `classify()` returns `None` for everything it was not told about, and these tests pin that.
"""

import io
import json

import pytest

from services import tokenized_equities as registry

TOKEN = "0x1111111111111111111111111111111111111111"
OTHER = "0x2222222222222222222222222222222222222222"


def _write(tmp_path, payload):
    path = tmp_path / "registry.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    return str(path)


def test_an_empty_registry_is_a_valid_state_and_labels_nothing(tmp_path):
    """Before the first listing is confirmed, the honest answer is that we know of none."""
    empty = registry.load_registry(str(tmp_path / "absent.json"))
    assert empty == {}
    assert registry.classify(TOKEN, empty) is None
    assert registry.universe_as_of(empty) is None


def test_a_listed_contract_is_classified_and_carries_its_date(tmp_path):
    path = _write(tmp_path, {"contracts": [
        {"address": TOKEN, "symbol": "GOOGLC", "sector": "Information Technology",
         "issuer": "Backed", "listed_on": "2026-11-25"},
        {"address": OTHER, "symbol": "NVDAC", "sector": "Information Technology",
         "issuer": "Backed", "listed_on": "2026-12-14"},
    ]})
    loaded = registry.load_registry(path)
    assert len(loaded) == 2
    assert registry.classify(TOKEN, loaded)["symbol"] == "GOOGLC"
    # the case-insensitivity is not cosmetic: eth_getLogs returns lowercase topics
    assert registry.classify(TOKEN.upper().replace("0X", "0x"), loaded)["symbol"] == "GOOGLC"


def test_the_universe_quotes_the_newest_listing_not_the_oldest(tmp_path):
    """A flow read today was read against the biggest universe we knew of, so that is the date it quotes."""
    path = _write(tmp_path, {"contracts": [
        {"address": TOKEN, "symbol": "A", "listed_on": "2026-11-25"},
        {"address": OTHER, "symbol": "B", "listed_on": "2026-12-14"},
    ]})
    assert registry.universe_as_of(registry.load_registry(path)) == "2026-12-14"


def test_an_unknown_address_is_a_miss_and_never_a_guess(tmp_path):
    path = _write(tmp_path, {"contracts": [
        {"address": TOKEN, "symbol": "GOOGLC", "listed_on": "2026-11-25"},
    ]})
    loaded = registry.load_registry(path)
    assert registry.classify("0x" + "3" * 40, loaded) is None
    assert registry.classify("", loaded) is None
    assert registry.classify("not-an-address", loaded) is None


def test_a_malformed_entry_is_dropped_rather_than_loadable(tmp_path):
    """A bad address in the file must not become a label: it is skipped, not trusted."""
    path = _write(tmp_path, {"contracts": [
        {"address": "0xshort", "symbol": "BROKEN", "listed_on": "2026-12-01"},
        {"address": TOKEN, "symbol": "GOOD", "listed_on": "2026-12-01"},
    ]})
    loaded = registry.load_registry(path)
    assert list(loaded) == [TOKEN]


def test_the_summary_counts_sectors_and_names_the_date(tmp_path):
    path = _write(tmp_path, {"contracts": [
        {"address": TOKEN, "sector": "Information Technology", "listed_on": "2026-11-25"},
        {"address": OTHER, "sector": "Information Technology", "listed_on": "2026-12-14"},
    ]})
    summary = registry.describe(registry.load_registry(path))
    assert summary["contracts"] == 2
    assert summary["sectors"]["Information Technology"] == 2
    assert summary["universe_as_of"] == "2026-12-14"
