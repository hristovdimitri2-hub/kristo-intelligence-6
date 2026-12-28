"""Market bulletin — the sentence about three numbers, built by this program.

WHY THERE IS NO MODEL CALL HERE. *Owner's instruction, 28.12.2026: "Искам
всичката работа, която я върши GLM, вече да я вършим тук или да се върши
самостоятелно, да не зависим от други програми, дали са платени, дали не са
платени."*

This file was `services/ai_engine.py`. It took three live values, sent them to
an OpenAI-compatible endpoint, and printed the reply under the label
"🧠 AI анализ (GLM)". Two things were wrong with it and neither was the model's
fault:

1. **The label was false.** The endpoint was OpenRouter with
   `openai/gpt-4o-mini`; the variables were named `GLM_*`. A name that no longer
   matches the thing is the same class of defect as a guard that never refuses —
   a reader cannot tell what is running, and neither could the owner.
2. **The dependency was bought for nothing.** The input is three numbers and the
   output is two sentences about them; the offline branch of the old file
   already produced them with no key at all. So a second provider, a second key,
   a second price list and a second failure mode (*no balance*, HTTP 429) were
   being paid for wording this file can write itself.

WHAT THIS IS, AND WHAT IT IS NOT. It reads live values and states them in plain
Bulgarian: price, 24-hour direction, the fear-and-greed reading, and the busiest
Base pair. **It does not predict, does not advise, and does not read a chart.** A
sentence that says "ETH is down 4.8% and the index reads Fear" is a fact about
two numbers. A model asked the same question adds wording — and the risk of
adding a claim nobody measured, inside a product that sells measurement.
"""
from __future__ import annotations

import logging

log = logging.getLogger("kristo.v6.market_bulletin")


def format_price(value, suffix: str = "") -> str:
    """A price printed with enough SIGNIFICANT digits to still be that price.

    THE DEFECT THIS FIXES, seen on a bulletin the owner actually received:

        CoinGecko     DEGEN  $0.00079304
        our bulletin  DEGEN  $0.0008

    `f"{val:,.4f}"` prints four DECIMAL places. That is right for ETH at
    $2,090.77 and destroys a sub-cent token: rounding 0.00079304 to 0.0008 is a
    0.9% error, and this is a number we SELL as a trading signal. Anyone checking
    our DEGEN figure against anywhere else would find we disagree by nearly a
    percent, on the output of the product.

    Four decimals was a formatting choice made for one token and applied to every
    token. The magnitude now decides, sub-dollar prices keep eight places with
    trailing zeros stripped, and the ceiling is fixed, because an unbounded
    format would print machine noise as though it were precision.

    THE RULE LIVES HERE AND IS NOT REPEATED. *The same formatter used to be a
    closure inside `telegram_sales._format_bulletin_text`. A second copy written
    for this module on 28.12.2026 printed DEGEN as `$0.00` on its first run --
    which is the same defect, one magnitude further down, reintroduced in an
    afternoon by writing the rule twice.* `telegram_sales` now imports this one.
    """
    if value is None:
        return "N/A"
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return f"{value}{suffix}"
    value = float(value)
    magnitude = abs(value)
    if magnitude >= 1000:
        text = f"{value:,.2f}"                            # 2,090.77
    elif magnitude >= 1:
        text = f"{value:,.4f}"                            # 1.2345
    else:
        text = f"{value:.8f}".rstrip("0").rstrip(".")     # 0.00079304
    return f"{text}{suffix}"


def format_change(value) -> str:
    """A 24-hour change with its own arrow, so the sign needs no reading."""
    if value is None:
        return "N/A"
    arrow = "🟢" if value >= 0 else "🔴"
    return f"{arrow} {value:+.2f}%"


def _price(value) -> str:
    """The price with its currency mark, for a sentence that reads as language."""
    text = format_price(value)
    return "N/A" if text == "N/A" else f"${text}"


def _change(value) -> str:
    try:
        return f"{float(value):+.2f}%"
    except (TypeError, ValueError):
        return "N/A"


def _direction(change) -> str:
    """The word for the sign, so the sentence does not need a reader to do it."""
    try:
        value = float(change)
    except (TypeError, ValueError):
        return "без данни за посоката"
    if value > 0:
        return "нагоре"
    if value < 0:
        return "надолу"
    return "без промяна"


def build_market_bulletin(market_data: dict) -> str:
    """Build the bulletin from live market data. Pure, offline, always returns text.

    Parameters
    ----------
    market_data : dict
        As returned by `services.market_data.get_market_snapshot()`.

    Returns
    -------
    str
        Two to four sentences in Bulgarian, carrying only the values it was given.
    """
    tokens = (market_data or {}).get("tokens", {}) or {}
    eth = tokens.get("eth", {}) or {}
    eth_price = eth.get("price_usd")
    eth_change = eth.get("change_24h")

    fng = (market_data or {}).get("fear_greed_index", {}) or {}
    fng_value = fng.get("value")
    fng_class = fng.get("classification")

    dex_pairs = (market_data or {}).get("dex_pairs_base", []) or []
    top_pair = dex_pairs[0] if dex_pairs else {}

    sentences = []
    if eth_price is None:
        # An empty snapshot must not become "ETH trades at N/A, N/A for 24 hours".
        # A customer reading that learns nothing and trusts the rest less.
        sentences.append("Няма live данни за ETH в момента.")
    else:
        sentences.append(
            f"ETH се търгува на {_price(eth_price)}, {_direction(eth_change)} "
            f"с {_change(eth_change)} за последните 24 часа."
        )

    if fng_value is not None:
        sentences.append(
            f"Индексът на страха и алчността е {fng_value}"
            + (f" — {fng_class}." if fng_class else ".")
        )

    if top_pair:
        sentences.append(
            f"Най-активната двойка в Base в момента е "
            f"{top_pair.get('base_token', 'N/A')} на {top_pair.get('dex', 'N/A')} "
            f"на {_price(top_pair.get('price_usd'))} с 24-часов обем "
            f"{_price(top_pair.get('volume_24h'))}."
        )

    log.info("Market bulletin built from live values (%d chars)", len(" ".join(sentences)))
    return " ".join(sentences)
