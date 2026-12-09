# -*- coding: utf-8 -*-
"""`reasoning` must be a reason, and it must move when the data moves.

WHY THIS FILE EXISTS. The listing for `/api/v1/signal` promised *"action,
confidence and one-line reasoning"*. A paying reviewer, 402reviews, read the
field and reported: *"the reasons are generic token descriptions"*. He was right,
and the defect was not the wording — the field carried the token's static
narrative and nothing else, so `reasoning` was byte-identical on every request
regardless of what the market did. **A field that never changes cannot be a
reason for a call made now.**

WHAT THE FIX HAD TO BE. The engine has exactly one live input: the price, read in
one CoinGecko batch. The cheapest honest driver is therefore the **24-hour price
change from that same batch** — one query parameter, no extra request — and the
reasoning now leads with it, says whether it supports or runs against the bias,
and names the baseline thesis after it.

THE RULES THESE TESTS PIN, and each is a way the fix could have been wrong:

  * the measured driver comes FIRST (a thesis first is the old defect);
  * a change that runs against the call says so — it is not softened into a
    description of the token;
  * **an absent change is not a zero.** `0.00%` would be read as "the price was
    flat", which is a measurement; the truth is that CoinGecko did not send one,
    and those are different statements;
  * the client actually ASKS for the field, because a reasoning built from a
    value nobody requests is a reasoning that is never live;
  * the value survives the cache, so the second call inside the TTL reasons from
    the same measurement rather than silently falling back to the thesis.
"""
from __future__ import annotations

import pytest


@pytest.fixture(autouse=True)
def _clean_price_cache():
    """`CoinGeckoClient`'s price cache is CLASS-level, so it leaks between tests.

    Without this the second test in the file would take the cached path and
    assert against a request it never made.
    """
    from services.coingecko import CoinGeckoClient
    with CoinGeckoClient._cache_lock:
        CoinGeckoClient._price_cache.clear()
    yield
    with CoinGeckoClient._cache_lock:
        CoinGeckoClient._price_cache.clear()


def _signals():
    return {"eth": {"symbol": "ETH", "bias": "BULLISH", "confidence": 0.78,
                    "narrative": "Core L1 / gas asset on Base",
                    "action": "monitor"}}


class _Client:
    """A price client with a live 24-hour change, like the real one."""

    def __init__(self, price=2387.78, change=2.4, status=None):
        self.last_price_status = status or {"state": "live", "age_seconds": 0}
        self.last_price_changes = {} if change is None else {"eth": change}
        self._price = price

    def get_prices(self, tokens):
        return {t: self._price for t in tokens}


def test_the_reason_leads_with_the_measured_change_not_the_thesis():
    """The defect itself: the thesis used to BE the reasoning."""
    from services.trading_agent import TradingAgent

    d = TradingAgent(coingecko_client=_Client(change=2.4),
                     signals=_signals()).evaluate()["eth"]

    assert d["reasoning"].startswith("24h +2.40%"), d["reasoning"]
    # ...and the thesis is still there, named as the thesis. The fix is an
    # addition, not a way of hiding what the call was already resting on.
    assert "thesis: Core L1 / gas asset on Base" in d["reasoning"], d["reasoning"]


def test_a_change_against_the_call_is_said_and_not_softened():
    from services.trading_agent import TradingAgent

    d = TradingAgent(coingecko_client=_Client(change=-3.15),
                     signals=_signals()).evaluate()["eth"]

    assert "runs against the bullish baseline" in d["reasoning"], d["reasoning"]
    assert d["reasoning"].startswith("24h -3.15%"), d["reasoning"]


def test_a_missing_change_is_not_reported_as_a_flat_price():
    """No measurement is not a zero — the rule the whole census work rests on."""
    from services.trading_agent import TradingAgent

    d = TradingAgent(coingecko_client=_Client(change=None),
                     signals=_signals()).evaluate()["eth"]

    assert "no live 24-hour change available" in d["reasoning"], d["reasoning"]
    assert "0.00%" not in d["reasoning"], (
        "an absent change was rendered as a flat one: %r" % d["reasoning"])


def test_a_genuinely_flat_price_is_reported_as_flat():
    """The other half: a real 0.0 must NOT borrow the "no measurement" wording."""
    from services.trading_agent import TradingAgent

    d = TradingAgent(coingecko_client=_Client(change=0.0),
                     signals=_signals()).evaluate()["eth"]

    assert "24h 0.00% is flat" in d["reasoning"], d["reasoning"]
    assert "no live 24-hour change available" not in d["reasoning"], d["reasoning"]


def test_the_reasoning_stays_on_one_line():
    """The listing says one line, so a newline in the field breaks its own promise."""
    from services.trading_agent import TradingAgent

    d = TradingAgent(coingecko_client=_Client(change=1.1),
                     signals=_signals()).evaluate()["eth"]

    assert "\n" not in d["reasoning"]
    assert d["reasoning"].strip() == d["reasoning"]


def test_a_running_market_is_asked_for_and_not_assumed():
    """The client must REQUEST the change — otherwise the fix is dead code.

    Asserted on the request the client builds, because a field that is parsed but
    never asked for is exactly the class of defect this repository keeps finding:
    code that reads a value nothing supplies, then reports its own default.
    """
    from services.coingecko import CoinGeckoClient

    client = CoinGeckoClient()
    seen = {}

    def fake_get(path, params=None):
        seen["path"] = path
        seen["params"] = dict(params or {})
        return {"ethereum": {"usd": 2387.78, "usd_24h_change": 2.4}}

    client._get = fake_get
    prices = client.get_prices(["eth"])

    assert prices["eth"] == pytest.approx(2387.78)
    assert seen["params"].get("include_24hr_change"), (
        "the client never asked CoinGecko for the 24h change: %r" % (seen["params"],))
    assert client.last_price_changes == {"eth": pytest.approx(2.4)}


def test_an_omitted_change_is_absent_rather_than_zero():
    """CoinGecko omits the field when it has no history. `0.0` would be a claim."""
    from services.coingecko import CoinGeckoClient

    client = CoinGeckoClient()
    client._get = lambda path, params=None: {"ethereum": {"usd": 2387.78}}
    client.get_prices(["eth"])

    assert "eth" not in client.last_price_changes, (
        "an omitted 24h change was stored as %r, which reads as a flat price"
        % (client.last_price_changes,))


def test_the_measurement_survives_the_cache():
    """The second call inside the TTL must reason from the SAME measurement.

    Measured failure mode if it did not: `get_prices` short-circuits on the cache,
    so the changes would be `{}` on every call after the first and the reasoning
    would fall back to the static thesis for the remaining 15 minutes of the TTL —
    the original defect, returning on a timer.
    """
    from services.coingecko import CoinGeckoClient

    client = CoinGeckoClient()
    calls = {"n": 0}

    def fake_get(path, params=None):
        calls["n"] += 1
        return {"ethereum": {"usd": 2387.78, "usd_24h_change": -1.25}}

    client._get = fake_get
    client.get_prices(["eth"])
    first = dict(client.last_price_changes)

    client.last_price_changes = {}
    client.get_prices(["eth"])

    assert calls["n"] == 1, "the cache did not short-circuit; this test proves nothing"
    assert client.last_price_changes == first == {"eth": pytest.approx(-1.25)}
