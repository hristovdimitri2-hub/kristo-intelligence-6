"""The tokenised-equity registry: which contracts on Base are tokenised stocks, and since when.

PHASE 0 OF `docs/PLAN_TOKENIZED_EQUITY.md`, and the reason it comes first: **the reads we already run are not
asset-class specific.** `whaleflow` reads USDC transfers above a threshold; a tokenised-equity trade settles
in the same USDC, on the same chain, in the same logs. **So the product's first step is not a new read — it is
a name for what the old read already sees.**

**THE DESIGN RULE THAT MATTERS MOST IS THE DATE.** Every entry carries `listed_on`, and the registry exposes
`universe_as_of()` — *because a flow labelled "equity" is a claim about a universe of contracts, and a
universe with no date is a claim that cannot be checked.* The project's rule everywhere else: **a number
travels with its window.** This is the same rule applied to a set.

**THE REGISTRY IS EMPTY UNTIL IT IS FILLED FROM A SOURCE WE CAN CITE.** That is deliberate. *A registry
guessed from symbol names would label the wrong contracts, and a wrong label is worse than no label: it would
make the flow product look like it worked.* Entries are added with their issuer and the announcement they came
from, and `classify()` answers `None` for everything else — a miss, not a guess.
"""
from __future__ import annotations

import io
import json
import os
from datetime import date, datetime, timezone
from typing import Dict, Optional

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTRY_PATH = os.path.join(REPO, "data", "tokenized_equities.json")


def _normalise(address: str) -> str:
    return (address or "").strip().lower()


def load_registry(path: str = "") -> Dict[str, dict]:
    """The published registry, or an empty one. Never raises: an empty registry is a valid state.

    *An empty registry means "we know of no tokenised equities", which is honest on the day before the first
    one is confirmed — and `classify()` then labels nothing rather than guessing.*
    """
    target = path or REGISTRY_PATH
    try:
        with io.open(target, encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        return {}
    entries = data.get("contracts") if isinstance(data, dict) else None
    if not isinstance(entries, list):
        return {}
    out: Dict[str, dict] = {}
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        address = _normalise(entry.get("address", ""))
        if not address.startswith("0x") or len(address) != 42:
            continue
        out[address] = entry
    return out


def universe_as_of(registry: Dict[str, dict]) -> Optional[str]:
    """The date of the newest listing the registry knows.

    **This is what a labelled flow must quote**, because "this was a tokenised-equity flow" is only true
    relative to the universe that existed when it was read.
    """
    dates = [entry.get("listed_on") for entry in registry.values() if entry.get("listed_on")]
    if not dates:
        return None
    try:
        return max(dates)
    except TypeError:
        return None


def classify(address: str, registry: Dict[str, dict]) -> Optional[dict]:
    """The registry entry for an address, or None. **None is a miss, never a guess.**"""
    return registry.get(_normalise(address))


def describe(registry: Dict[str, dict]) -> dict:
    """A summary a route can serve without reading anything else."""
    sectors: Dict[str, int] = {}
    for entry in registry.values():
        sector = (entry.get("sector") or "unspecified").strip()
        sectors[sector] = sectors.get(sector, 0) + 1
    return {
        "contracts": len(registry),
        "sectors": dict(sorted(sectors.items(), key=lambda kv: -kv[1])),
        "universe_as_of": universe_as_of(registry),
    }
