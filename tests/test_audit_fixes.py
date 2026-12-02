# -*- coding: utf-8 -*-
"""
Одит фиксове (07.10.2026), всеки с тест:

  а5 → А+ (10.10.2026): платил+settled получава доставка — poll 4×2с,
       после fail-open override (без 401); неплатил си остава 402;
  г1 — EXTENSION-RESPONSES санитизация (CR/LF strip + таван 8KB + try/around);
  б2 — precheck: valid_before <= now + 60s (горна граница на прозореца).
"""
import base64
import json
import sys
import threading
import time
import types

import pytest

from config import get_base_fee_receiver

USDC = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
#: The receiver is configuration, not a literal. The authorization below has to
#: name the address the app actually expects, or the rail correctly refuses it —
#: which is exactly what happened when the receiver was rotated on 16.11.2026
#: and this constant still pointed at the old wallet.
PAYTO = get_base_fee_receiver()
TX = "0x" + "cd" * 32
PAYER = "0x" + "aa" * 20


def _payment_header(nonce="0x" + "11" * 32) -> str:
    now = int(time.time())
    auth = {"from": PAYER, "to": PAYTO, "value": 5000,
            "validAfter": 0, "validBefore": now + 55, "nonce": nonce}
    payload = {"payload": {"authorization": auth},
               "signature": "0x" + "ab" * 65}
    return base64.urlsafe_b64encode(
        json.dumps(payload).encode()).decode().rstrip("=")


def _install_web3(monkeypatch, receipt=None, raise_missing=False, head=10 ** 9):
    """Fake web3 module за стандартния rail (nonce-търсене + receipt + C2)."""
    fake = types.ModuleType("web3")

    class _Eth:
        block_number = head

        def get_transaction_receipt(self, tx):
            if raise_missing:
                raise ValueError(f"receipt not found: {tx}")
            return receipt

        def get_logs(self, spec):
            return []

    class _W3:
        HTTPProvider = staticmethod(
            lambda url, request_kwargs=None: ("fake", url))

        def __init__(self, provider=None, *args, **kwargs):
            self.eth = _Eth()

        @staticmethod
        def to_checksum_address(addr):
            return addr

    fake.Web3 = _W3
    monkeypatch.setitem(sys.modules, "web3", fake)


_TRANSFER_TOPIC = ("0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef")


def _transfer_receipt(status=1, block=100, amount_atomic=5000,
                      payer=PAYER, to=PAYTO):
    """A receipt shaped like a real USDC transferWithAuthorization.

    The standard rail now reads the Transfer event to confirm the settlement
    moved OUR USDC to OUR receiver — status=1 alone only proves the transaction
    ran. A fake receipt with no logs is therefore not a valid fixture any more.
    """
    return {
        "status": status,
        "blockNumber": block,
        "blockHash": "0x" + "cd" * 32,
        "logs": [{
            "address": USDC,
            "topics": [
                _TRANSFER_TOPIC,
                "0x" + "0" * 24 + payer[2:].lower(),
                "0x" + "0" * 24 + to[2:].lower(),
            ],
            "data": hex(amount_atomic),
        }],
    }


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("ADMIN_API_TOKEN", "t")
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    import main
    from services import connectors
    monkeypatch.setattr(main, "FREE_TIER_LIMIT", 0)
    main._free_tier_usage.clear()
    monkeypatch.setattr(connectors, "verify_standard_payment",
                        lambda h, req: (True, PAYER, "verified"))
    monkeypatch.setattr(connectors, "settle_standard_payment",
                        lambda h, req: (TX, "settled", None))
    # изолация на durable store-а: тестовете не пишат редове в реалната база
    monkeypatch.setattr(main.dashboard_db, "claim_payment_tx",
                        lambda *a, **kw: True)
    monkeypatch.setattr(main.dashboard_db, "mark_payment_delivered",
                        lambda *a, **kw: True)
    monkeypatch.setattr(main.dashboard_db, "release_payment_retry_slot",
                        lambda *a, **kw: True)
    monkeypatch.setattr(main.dashboard_db, "record_sale", lambda *a, **kw: None)
    # ... нито в RAM sales/daily stats (иначе тестове за „нулева база"
    # след този модул виждат фалшива продажба)
    monkeypatch.setattr(main, "_record_real_sale", lambda **kw: None)
    return main.app.test_client()


# ── а5: receipt.status == 1 или нищо не се доставя ─────────────────────────

def test_a5_reverted_receipt_polls_then_overrides_to_delivery(
        client, monkeypatch, caplog):
    """А+ (10.10): платил+settled с receipt.status=0 → poll 4×2с → 200."""
    import main
    events = []
    monkeypatch.setattr(main.dashboard_db, "record_guard_event",
                        lambda kind, **kw: events.append(kind))
    sleeps = []
    request_thread = threading.get_ident()

    def _record_sleep(seconds):
        # `main.time` IS the shared `time` module, so patching its `sleep`
        # catches EVERY thread in the process — including background loops that
        # another test left running. That is what made this test flaky: an
        # unrelated thread's sleep landed in `sleeps` and the assertion then
        # compared it against [2, 2, 2, 2]. The route runs in THIS thread, and
        # the route is what the test is about, so record only this thread.
        if threading.get_ident() == request_thread:
            sleeps.append(seconds)

    monkeypatch.setattr(main.time, "sleep", _record_sleep)
    _install_web3(monkeypatch, receipt={"status": 0, "blockNumber": 100,
                                        "blockHash": "0x" + "cd" * 32})
    with caplog.at_level("WARNING"):
        r = client.get("/api/stats",
                       headers={"PAYMENT-SIGNATURE": _payment_header()})
    assert r.status_code == 200
    assert "PAYMENT-RESPONSE" in r.headers
    # The subject is the RECEIPT poll: four 2-second waits, then fail-open
    # delivery. A request path can legitimately sleep for other reasons — a
    # market-data retry backoff, for instance — and those are not this test's
    # claim. Counting only the 2-second waits keeps the assertion about the
    # poll without turning an unrelated upstream hiccup into a red build.
    # (Observed 20.11.2026 in CI: a 0.2615 s CoinGecko backoff landed in the
    # same list and failed the build; conftest now zeroes that backoff too.)
    assert [s for s in sleeps if s == 2] == [2, 2, 2, 2]   # ~4 × 2с poll, НЕ отказ
    assert "c2_receipt_status_override_delivered" in caplog.text
    assert "c2_receipt_status_refused" in events  # guard-събитието както досега


def test_a5_successful_receipt_still_delivers(client, monkeypatch):
    _install_web3(monkeypatch, receipt=_transfer_receipt(1, 100))
    r = client.get("/api/stats", headers={"PAYMENT-SIGNATURE": _payment_header()})
    assert r.status_code == 200
    assert "PAYMENT-RESPONSE" in r.headers


def test_a_settlement_that_moved_no_usdc_to_us_is_refused(client, monkeypatch):
    """status=1 is not proof of payment.

    The facilitator's `success` is a CLAIM. A receipt with status=1 but no USDC
    Transfer to OUR receiver for at least the quoted price must not unlock the
    data — otherwise a facilitator settling a token the client chose, or a
    transaction that moved nothing to us, is delivered for free.
    """
    _install_web3(monkeypatch, receipt=_transfer_receipt(
        1, 100, payer="0x" + "bb" * 20))          # paid by somebody else
    r = client.get("/api/stats", headers={"PAYMENT-SIGNATURE": _payment_header()})
    assert r.status_code == 401, r.status_code


def test_a_settlement_under_the_quoted_price_is_refused(client, monkeypatch):
    """`amount >= price` is the rule the proof rail already enforces."""
    _install_web3(monkeypatch, receipt=_transfer_receipt(1, 100, amount_atomic=1))
    r = client.get("/api/stats", headers={"PAYMENT-SIGNATURE": _payment_header()})
    assert r.status_code == 401, r.status_code


def test_a5_receipt_becomes_1_during_poll_delivers(client, monkeypatch):
    """А+: status=0 при първото четене, status=1 след втория poll → 200."""
    import main
    seq = [_transfer_receipt(0, 100),
           _transfer_receipt(0, 100),
           _transfer_receipt(1, 100)]
    state = {"i": 0}
    fake = types.ModuleType("web3")

    class _Eth:
        block_number = 10 ** 9

        def get_transaction_receipt(self, tx):
            r = seq[min(state["i"], len(seq) - 1)]
            state["i"] += 1
            return r

        def get_logs(self, spec):
            return []

    class _W3:
        HTTPProvider = staticmethod(
            lambda url, request_kwargs=None: ("fake", url))

        def __init__(self, provider=None, *args, **kwargs):
            self.eth = _Eth()

        @staticmethod
        def to_checksum_address(addr):
            return addr

    fake.Web3 = _W3
    monkeypatch.setitem(sys.modules, "web3", fake)
    monkeypatch.setattr(main.time, "sleep", lambda s: None)
    r = client.get("/api/stats", headers={"PAYMENT-SIGNATURE": _payment_header()})
    assert r.status_code == 200
    assert "PAYMENT-RESPONSE" in r.headers


def test_unpaid_client_still_gets_402(client):
    """А+ не пипа правилото: неплатил → 402 „плати, за да получиш“."""
    r = client.get("/api/stats")
    assert r.status_code == 402


def test_the_settlement_path_is_bounded_but_a_plain_challenge_is_free(
        client, monkeypatch):
    """Only the EXPENSIVE path is rate-limited.

    A credential-present request costs local EIP-712 recovery and can reach a
    facilitator and a gas-paying broadcast; nothing bounded that, so a caller
    could present signed-but-unusable payloads as fast as it could open sockets.
    A plain 402 costs one JSON body — and the whole point of the 402 is that it
    is free to ask, so discovery crawls must not be limited.
    """
    import main
    from services import connectors
    main._rate_limit_hits.clear()
    monkeypatch.setattr(main, "_RATE_LIMIT_DEFAULTS",
                        {**main._RATE_LIMIT_DEFAULTS, "x402_settlement": (1, 300)})
    # The shared fixture makes every signature verify; this test is about the
    # BUDGET, so make the credential unusable and watch the refusal.
    monkeypatch.setattr(connectors, "verify_standard_payment",
                        lambda h, req: (False, None, "invalid_signature"))
    try:
        # A plain challenge never touches the scope.
        for _ in range(3):
            assert client.get("/api/stats").status_code == 402
        assert not [k for k in main._rate_limit_hits if k[0] == "x402_settlement"], (
            "a plain 402 challenge consumed the settlement budget")

        # A presented credential does, and the second one is refused.
        header = {"PAYMENT-SIGNATURE": base64.urlsafe_b64encode(b"x").decode()}
        assert client.get("/api/stats", headers=header).status_code == 401
        assert client.get("/api/stats", headers=header).status_code == 429
    finally:
        main._rate_limit_hits.clear()



# ── г1: EXTENSION-RESPONSES санитизация ─────────────────────────────────────

@pytest.fixture()
def main_mod(monkeypatch):
    monkeypatch.setenv("ADMIN_API_TOKEN", "test-admin-token")
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    import main
    return main


def _emit(main_mod, receipt):
    from flask import Response, g
    with main_mod.app.test_request_context():
        g.x402_settlement = json.dumps(
            {"success": True, "transaction": TX, "network": "eip155:8453",
             "payer": PAYER})
        g.x402_extension_receipt = receipt
        resp = Response(status=200)
        return main_mod._emit_payment_response(resp)


def test_g1_strips_crlf_from_passthrough_receipt(main_mod):
    """Фасилитатор може да вмъкне CR/LF дори във валиден base64(JSON) поток —
    b64decode ги игнорира, но raw стойността ги съдържа → header injection."""
    clean = base64.b64encode(json.dumps({"a": 1}).encode()).decode()
    dirty = clean[:4] + "\r\n" + clean[4:]
    resp = _emit(main_mod, dirty)
    value = resp.headers["EXTENSION-RESPONSES"]
    assert "\r" not in value and "\n" not in value
    decoded = json.loads(base64.b64decode(value + "=" * (-len(value) % 4)))
    assert decoded == {"a": 1}                          # съдържанието е цяло


def test_g1_garbage_injection_cannot_survive_sanitizer(main_mod):
    clean = base64.b64encode(json.dumps({"a": 1}).encode()).decode()
    dirty = clean[:4] + "\r\nInjected: evil" + clean[4:]
    resp = _emit(main_mod, dirty)
    value = resp.headers.get("EXTENSION-RESPONSES", "")
    assert "\r" not in value and "\n" not in value
    assert "Injected" not in value                      # никакъв header injection
    assert resp.status_code == 200                      # отговорът е жив


def test_g1_caps_oversized_receipt_at_8kb(main_mod):
    huge = base64.b64encode(
        json.dumps({"pad": "x" * 20000}).encode()).decode()
    resp = _emit(main_mod, huge)
    value = resp.headers["EXTENSION-RESPONSES"]
    assert len(value) == 8192                           # таванът държи


def test_g1_broken_receipt_never_breaks_the_response(main_mod):
    resp = _emit(main_mod, {"bad": object()})           # json.dumps ще хвърли
    assert resp.status_code == 200                      # отговорът е жив
    assert "EXTENSION-RESPONSES" not in resp.headers    # и без счупен header
    assert "PAYMENT-RESPONSE" in resp.headers           # основната разписка си е там


# ── б2: горна граница на авторизационния прозорец ──────────────────────────

def _precheck_payload(valid_before: int) -> dict:
    now = int(time.time())
    auth = {"from": PAYER, "to": PAYTO, "value": "5000",
            "validAfter": str(now - 10), "validBefore": str(valid_before),
            "nonce": "0x" + "33" * 32}
    return {
        "accepted": {"scheme": "exact", "network": "eip155:8453",
                     "amount": "5000", "asset": USDC, "payTo": PAYTO,
                     "extra": {"name": "USD Coin", "version": "2"}},
        "payload": {"signature": "0x" + "44" * 65, "authorization": auth},
    }


def _reqs() -> dict:
    return {"amount": "5000", "asset": USDC, "payTo": PAYTO}


def test_b2_rejects_window_longer_than_60s():
    from services.connectors import precheck_payment_payload
    now = int(time.time())
    problems = precheck_payment_payload(_precheck_payload(now + 600), _reqs())
    assert any("window too long" in p for p in problems)


def test_b2_accepts_window_up_to_60s():
    from services.connectors import precheck_payment_payload
    now = int(time.time())
    for valid_before in (now + 55, now + 60):
        problems = precheck_payment_payload(
            _precheck_payload(valid_before), _reqs())
        assert not any("window too long" in p for p in problems), \
            f"validBefore=now+{valid_before - now}s трябваше да мине"
    # и чист прозорец — никакви проблеми изобщо
    assert precheck_payment_payload(_precheck_payload(now + 55), _reqs()) == []


def test_b2_window_fix_matches_demo_client():
    """Клиентът подписва с прозорец ≤60s — иначе сам себе си отхвърля."""
    import re
    src = open("scripts/demo_sponsored_pay.py", encoding="utf-8").read()
    assert re.search(r"time\.time\(\)\)\s*\+\s*(5[0-9]|60)\b", src), \
        "demo клиентът трябва да подписва с validBefore ≤ now+60"

def test_a5_missing_receipt_polls_then_overrides_to_delivery(client, monkeypatch):
    """А+: receipt недостъпен след ~8с → fail-open доставка (без 401)."""
    import main
    monkeypatch.setattr(main.dashboard_db, "record_guard_event",
                        lambda kind, **kw: None)
    monkeypatch.setattr(main.time, "sleep", lambda s: None)
    _install_web3(monkeypatch, raise_missing=True)
    r = client.get("/api/stats", headers={"PAYMENT-SIGNATURE": _payment_header()})
    assert r.status_code == 200
    assert "PAYMENT-RESPONSE" in r.headers


# ── A LOCK THAT COULD NOT BE READ IS NOT A REPLAY (02.12.2026) ─────────────
#
# WHY THIS SECTION EXISTS. `claim_payment_tx` returns False for one thing — the
# `payment_guards` row was already there — and BOTH rails turned that False into
# `401 replay_detected` / `invalid_payment_proof`, i.e. an accusation about the
# buyer's own payment. But the fail-closed path returned the SAME False when the
# durable lock could not be read at all. Measured 01.12.2026, reported by
# 402reviews: three calls sent in PARALLEL settled on Base, every one came back
# `401 replay_detected` with no data, and **no `payment_guards` row existed for
# any of the three hashes** — which is the fact that proves the claim was never
# attempted. Calls sent one at a time were served. The shared Postgres link was
# busy past KRISTO_PG_LOCK_WAIT_SECONDS (2 s in production).
#
# A buyer told "replay" does not retry, so this class of hiccup silently eats
# paid calls. The fix is not to stop refusing — refusing is still correct — but to
# stop lying about why: the store now RAISES `ReplayLockUnavailable` and the rails
# answer 425 "settled, NOT consumed, resend this exact request".


def test_the_lock_failure_raises_and_a_real_replay_still_returns_false(
        tmp_path, monkeypatch):
    """THE ROOT, with the positive control that makes it mean something.

    Without the control this would only prove that everything raises.
    """
    from integrations.dashboard_store import (DashboardStore, HistoryStore,
                                              ReplayLockUnavailable)

    store = DashboardStore(tmp_path / "lock.db")
    consumed = "0x" + "77" * 32

    # A HEALTHY lock: first consumer True, second False. THAT False is the only
    # thing the word "replay" may ever be attached to.
    assert store.claim_payment_tx(consumed, endpoint="/api/stats") is True
    assert store.claim_payment_tx(consumed, endpoint="/api/stats") is False

    def _boom(self, *args, **kwargs):
        raise RuntimeError("database is down")
    monkeypatch.setattr(HistoryStore, "_run", _boom)

    with pytest.raises(ReplayLockUnavailable):
        store.claim_payment_tx("0x" + "88" * 32, endpoint="/api/stats")


def test_a_lock_failure_is_answered_425_and_never_as_a_replay(
        client, monkeypatch):
    """THE WIRING, driven through the real paywall rather than reasoned about.

    `tests/test_audit_fixes.py::test_a5_successful_receipt_still_delivers` is the
    positive control: the same request with a working lock answers 200.
    """
    import json as _json

    import main
    from integrations.dashboard_store import ReplayLockUnavailable

    _install_web3(monkeypatch, receipt=_transfer_receipt(1, 100))

    def _unavailable(*args, **kwargs):
        raise ReplayLockUnavailable(
            "the replay lock could not be read (postgresql): link busy for 2s")
    monkeypatch.setattr(main.dashboard_db, "claim_payment_tx", _unavailable)

    r = client.get("/api/stats", headers={"PAYMENT-SIGNATURE": _payment_header()})

    # 425, not 401: the payment exists and the payer is not at fault. This is the
    # same non-terminal shape the in-flight case uses, and never a 402 — a 402
    # would ask for money that has already moved.
    assert r.status_code == 425, (
        "a lock that could not be read must not be reported as a replay; got %s"
        % r.status_code)
    payload = r.get_json()
    assert payload["error"] == "settlement_claim_unavailable"
    assert payload["settlement_pending"] is True
    assert r.headers.get("Retry-After") == "4", (
        "a client that respects the header had nothing to act on before")
    assert "NOT been consumed" in payload["message"]
    assert "resend this exact request" in payload["message"]
    # The words the old answer used, and the reason they must not appear: they
    # state that the buyer spent a payment twice.
    blob = _json.dumps(payload)
    assert "replay_detected" not in blob, blob
    assert "invalid_payment_proof" not in blob, blob
    assert "replay" not in payload["message"].lower(), payload["message"]
    assert "already used" not in payload["message"].lower(), payload["message"]
    # And the refusal still stands — fail-closed is unchanged.
    assert r.status_code != 200
