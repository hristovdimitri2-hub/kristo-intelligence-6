"""The owner's instruction of 28.12.2026, kept as a mechanical guard.

    *"Искам всичката работа, която я върши GLM, вече да я вършим тук или да се
    върши самостоятелно, да не зависим от други програми, дали са платени, дали
    не са платени."*

WHY A TEST AND NOT A NOTE. The dependency did not arrive in one commit and it
will not leave in one either: `services/ai_engine.py` named GLM, called OpenRouter,
ran `openai/gpt-4o-mini`, and printed its reply to a paying customer under the
label "AI анализ (GLM)". Four names, one sentence, and nobody could tell which was
true by reading the code. **A rule that lives in a document is followed until the
next person does not read the document; a rule that lives in a test is followed
until somebody deletes the test, which is a visible act.** So:

1. no module may READ an AI provider key or DEFINE one as configuration;
2. no module may name a provider endpoint;
3. the bulletin must be buildable with the network dead and no key present;
4. the text a customer receives must not claim a model wrote it.

THE SCAN LOOKS FOR CODE, NOT FOR THE WORDS. `config.py` explains the removal and
therefore contains the retired names in a comment; that comment is the record of
why there is no provider and deleting it to satisfy a grep would be the tail
wagging the dog. **The first version of this test failed on that comment, which is
how the rule was found to be too broad** -- what matters is a read, a definition
or an endpoint, so those are what is matched.
"""
from __future__ import annotations

import pathlib
import re

import pytest

REPO = pathlib.Path(__file__).resolve().parent.parent

#: Settings that would mean a provider is back in the loop.
PROVIDER_SETTINGS = ("GLM_API_KEY", "GLM_API_BASE", "GLM_MODEL", "GLM_MAX_TOKENS",
                     "OPENROUTER_API_KEY", "OPENAI_API_KEY")

#: Reading one of them is the dependency, whatever the surrounding prose says.
READ = r"os\.(?:getenv|environ(?:\.get)?)\s*[\(\[]\s*['\"]%s['\"]"
#: A definition, e.g. `GLM_MODEL = os.getenv(...)`.
DEFINE = r"^\s*%s\s*="

#: Endpoints. A provider host in product code is the same dependency by another route.
PROVIDER_HOSTS = ("openrouter.ai", "bigmodel.cn", "api.openai.com", "zhipu")

#: Where the retired module lived, so its return is a test failure and not a surprise.
RETIRED_MODULES = ("ai_engine",)

#: Directories that contain product code. `docs/` and `scripts/` keep the history
#: of the removal on purpose and are not scanned.
CODE_DIRS = ("services", "integrations", "blockchain", "app", "src", "templates")
CODE_FILES = ("main.py", "config.py", "worker.py")
SKIP = {"tests", "__pycache__", ".venv", "venv", "node_modules", "docs", "scripts"}


def _product_code() -> list[pathlib.Path]:
    files: list[pathlib.Path] = []
    for name in CODE_FILES:
        path = REPO / name
        if path.is_file():
            files.append(path)
    for folder in CODE_DIRS:
        for path in (REPO / folder).rglob("*"):
            if path.is_file() and path.suffix in {".py", ".html"}:
                if not SKIP.intersection(path.parts):
                    files.append(path)
    return files


def test_no_module_reads_or_defines_an_ai_provider_setting():
    """A provider key read anywhere in product code is the dependency coming back."""
    offenders: list[str] = []
    for path in _product_code():
        text = path.read_text(encoding="utf-8", errors="replace")
        for setting in PROVIDER_SETTINGS:
            if re.search(READ % setting, text):
                offenders.append(f"{path.relative_to(REPO)} reads {setting}")
            if re.search(DEFINE % setting, text, re.MULTILINE):
                offenders.append(f"{path.relative_to(REPO)} defines {setting}")
    assert not offenders, (
        "an AI provider setting is read or defined by product code again:\n  "
        + "\n  ".join(sorted(set(offenders)))
        + "\n\nThe bulletin is built by services/market_bulletin.py from the live "
          "numbers. If a provider is genuinely wanted back, that is the owner's "
          "decision, and this test is where it gets written down.")


def test_no_module_names_a_provider_endpoint():
    offenders: list[str] = []
    for path in _product_code():
        text = path.read_text(encoding="utf-8", errors="replace")
        for host in PROVIDER_HOSTS:
            if host in text:
                offenders.append(f"{path.relative_to(REPO)} names {host}")
    assert not offenders, (
        "product code points at an AI provider again:\n  " + "\n  ".join(offenders))


def test_the_retired_provider_module_stays_retired():
    assert not (REPO / "services" / "ai_engine.py").exists(), (
        "services/ai_engine.py is back; it was the module that named one provider, "
        "called a second and wrote a third model's words under a fourth label.")


def test_the_bulletin_is_built_with_the_network_dead(monkeypatch):
    """No key, no socket, and the sentence still arrives carrying the numbers."""
    import requests

    def _no_network(*args, **kwargs):
        raise AssertionError("the bulletin tried to reach the network")

    monkeypatch.setattr(requests, "post", _no_network)
    monkeypatch.setattr(requests, "get", _no_network)
    for setting in PROVIDER_SETTINGS:
        monkeypatch.delenv(setting, raising=False)

    from services.market_bulletin import build_market_bulletin

    bulletin = build_market_bulletin({
        "tokens": {"eth": {"price_usd": 3021.5, "change_24h": -4.83}},
        "fear_greed_index": {"value": 22, "classification": "Fear"},
        "dex_pairs_base": [{"base_token": "DEGEN", "dex": "uniswap",
                            "price_usd": 0.00079304, "volume_24h": 412000}],
    })
    assert "$3,021.50" in bulletin
    assert "22" in bulletin
    # The sub-cent rule, which a first version of this module broke on its first
    # run by printing `$0.00` for DEGEN.
    assert "$0.00079304" in bulletin, bulletin


@pytest.mark.parametrize("empty", [{}, {"tokens": {}}, {"tokens": {"eth": {}}}])
def test_an_empty_snapshot_says_so_instead_of_printing_placeholder_noise(empty):
    from services.market_bulletin import build_market_bulletin

    bulletin = build_market_bulletin(empty)
    assert bulletin.strip()
    assert "N/A, " not in bulletin, bulletin
    assert "N/A за последните" not in bulletin, bulletin


def test_the_customer_facing_start_reply_does_not_name_a_model(monkeypatch):
    """The label was the defect the owner could see: what it said was not what ran."""
    from services import telegram_sales

    sent: list[str] = []
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "test-token")
    monkeypatch.setattr(telegram_sales, "_send_text",
                        lambda token, chat, text, **kw: sent.append(text) or {"ok": True})
    monkeypatch.setattr(telegram_sales, "_api_call", lambda *a, **k: {"ok": True})
    monkeypatch.setattr(telegram_sales, "get_market_snapshot",
                        lambda: {"tokens": {"eth": {"price_usd": 3021.5,
                                                    "change_24h": -4.83}},
                                 "fear_greed_index": {"value": 22,
                                                      "classification": "Fear"},
                                 "dex_pairs_base": []})

    telegram_sales.process_webhook_update(
        {"update_id": 1, "message": {"message_id": 1, "text": "/start",
                                     "chat": {"id": 4242, "type": "private"}}})

    assert sent, "/start sent nothing"
    joined = "\n".join(sent)
    assert "Пазарен бюлетин" in joined
    for claim in ("GLM", "AI анализ", "GPT", "OpenRouter"):
        assert claim not in joined, (
            f"the /start reply still says {claim!r}, which is not what runs")
