# -*- coding: utf-8 -*-
"""GET /api/v1/settlement-classes — the clean number, including the bad half.

PayAI posted the ask on 05.11.2026: *"x402 data mixes real agent spend with
cron jobs, bots and wash activity. Nobody can say how much of it is genuinely
agentic. Build the open classifier: label every settlement as agent, script or
noise, then publish the clean number."*

These tests exist mostly to hold the route to the two things that make such a
number worth publishing at all: it must be FREE (a statement nobody can read
without paying is not a statement), and it must not flatter us — a seller that
publishes only the good half is what makes the ecosystem number untrustworthy.
"""
import pytest


@pytest.fixture()
def client(monkeypatch, tmp_path):
    monkeypatch.setenv("ADMIN_API_TOKEN", "test-admin-token")
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    import main
    from integrations.catalog_store import create_catalog_store
    from integrations.dashboard_store import DashboardStore

    monkeypatch.setattr(main, "catalog_store",
                        create_catalog_store(tmp_path / "catalog.db"))
    dash = DashboardStore(tmp_path / "dashboard_state.db")
    monkeypatch.setattr(main, "dashboard_db", dash)
    main._free_tier_usage.clear()
    yield main.app.test_client(), main, dash
    main._free_tier_usage.clear()


def _sell(dash, tx, sender, amount, payer_class):
    dash.history._run(
        """INSERT INTO onchain_sales
               (tx_hash, block_number, ts, sender, amount_usdc,
                payer_class, payer_label, source, recorded_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (tx, 1, "2026-11-11T00:00:00+00:00", sender, amount,
         payer_class, payer_class, "test", "2026-11-11T00:00:00+00:00"))


# ── the shape and the honesty ───────────────────────────────────────────────

def test_the_route_is_public_and_free_with_the_tier_exhausted(client):
    """A statement about our own ledger must not be behind a paywall."""
    c, main, _dash = client
    main._free_tier_usage["127.0.0.1"] = 999
    try:
        r = c.get("/api/v1/settlement-classes")
        assert r.status_code == 200, r.status_code
    finally:
        main._free_tier_usage.pop("127.0.0.1", None)


def test_it_publishes_the_method_and_its_own_limits(client):
    c, _main, _dash = client
    body = c.get("/api/v1/settlement-classes").get_json()
    assert body["ok"] is True
    assert body["source"] == "real_blockchain"
    # The method must name the evidence, not the intent.
    assert "on-chain" in body["method"].lower()
    assert "fingerprint" in body["method"].lower()
    assert "self-report" in body["method"].lower()
    # And it must say what it is NOT, because the temptation is to imply more.
    assert "OUR ledger, not the ecosystem" in body["caveat"]


def test_every_class_carries_a_meaning(client):
    c, _main, dash = client
    _sell(dash, "0x1", "0xaaa", 0.003, "own_key")
    _sell(dash, "0x2", "0xbbb", 0.003, "external")
    _sell(dash, "0x3", "0xccc", 0.003, "sampler")
    _sell(dash, "0x4", "0xddd", 0.003, "canary")
    body = c.get("/api/v1/settlement-classes").get_json()
    assert len(body["classes"]) == 4
    for entry in body["classes"]:
        assert entry["meaning"], entry
        assert entry["meaning"] != "Unclassified payer.", (
            "%s has no meaning written beside it in PAYER_CLASSES" % entry["class"])


# ── the number itself ───────────────────────────────────────────────────────

def test_our_own_settlements_are_excluded_from_the_clean_number(client):
    """The whole point: self-payments are not demand and must not count."""
    c, _main, dash = client
    _sell(dash, "0x1", "0xaaa", 0.500, "own_key")
    _sell(dash, "0x2", "0xbbb", 0.010, "external")
    body = c.get("/api/v1/settlement-classes").get_json()
    clean = body["clean_number"]
    assert clean["settlements"] == 2
    assert clean["usdc"] == pytest.approx(0.510, abs=1e-9)
    assert clean["third_party_settlements"] == 1
    assert clean["third_party_usdc"] == pytest.approx(0.010, abs=1e-9)
    assert clean["third_party_share_of_usdc"] == pytest.approx(0.010 / 0.510,
                                                              abs=1e-6)


def test_a_crawler_heartbeat_is_not_counted_as_a_customer(client):
    """`sampler` is third-party, but the route must not let it read as demand."""
    c, _main, dash = client
    _sell(dash, "0x1", "0xaaa", 0.003, "sampler")
    body = c.get("/api/v1/settlement-classes").get_json()
    entry = [e for e in body["classes"] if e["class"] == "sampler"][0]
    assert "heartbeat" in entry["meaning"]
    assert "not a buyer" in body["reading_it"] or "heartbeat" in body["reading_it"]
    # It IS third-party money (we did receive it), so it stays in that total.
    assert body["clean_number"]["third_party_settlements"] == 1


def test_an_empty_ledger_does_not_divide_by_zero(client):
    c, _main, _dash = client
    body = c.get("/api/v1/settlement-classes").get_json()
    assert body["ok"] is True
    assert body["clean_number"]["usdc"] == 0
    assert body["clean_number"]["third_party_share_of_usdc"] is None


def test_classes_are_ordered_by_money_not_by_name(client):
    c, _main, dash = client
    _sell(dash, "0x1", "0xaaa", 0.001, "own_key")
    _sell(dash, "0x2", "0xbbb", 0.900, "external")
    _sell(dash, "0x3", "0xccc", 0.050, "sampler")
    body = c.get("/api/v1/settlement-classes").get_json()
    assert [e["class"] for e in body["classes"]] == [
        "external", "sampler", "own_key"]


def test_the_store_summary_survives_an_unknown_class(client):
    """A new class must not break the route before its meaning is written."""
    c, _main, dash = client
    _sell(dash, "0x1", "0xaaa", 0.003, "brand_new_class")
    r = c.get("/api/v1/settlement-classes")
    assert r.status_code == 200
    entry = [e for e in r.get_json()["classes"]
             if e["class"] == "brand_new_class"][0]
    assert entry["meaning"] == "Unclassified payer."


# ── the measurement services must not read as customers ─────────────────────

def test_the_third_party_verifiers_are_canaries_not_customers(client):
    """Both pay us ON PURPOSE to find out whether we deliver.

    Their payments are real settlements on chain — the money moved — but the
    payment is the instrument, not demand. Counting them under `external`
    ("истински клиент") inflates the customer count on the board and in this
    public number, which is the dishonesty the classifier exists to prevent.

    Both addresses are published by their own owners, so this pins the taxonomy
    against evidence rather than against a guess:

      settled.tools/llms.txt — the scout "paying from 0xA1d1C0cf…01978"
      lumierepaycheck.org/v1/seller-test — names 0xec2aBD3E…6d034 as its payTo
    """
    c, _main, dash = client
    from integrations.dashboard_store import classify_payer

    for addr, label in (
        ("0xA1d1C0cf717402ff3651aA4873CcF96410B01978", "settled_scout"),
        ("0xec2aBD3EDA89BeD90124736e317e847D5fb6d034",
         "lumiere_paycheck_tester"),
    ):
        cls, got = classify_payer(addr)
        assert got == label, "%s -> %s" % (addr, got)
        assert cls == "canary", (
            "%s must be canary, not %s — a verifier is not a customer"
            % (addr, cls))

    # And it shows up that way in the published number.
    _sell(dash, "0xv1", "0xec2abd3eda89bed90124736e317e847d5fb6d034",
          0.010, "canary")
    body = c.get("/api/v1/settlement-classes").get_json()
    entry = [e for e in body["classes"] if e["class"] == "canary"][0]
    assert "verifying us" in entry["meaning"]
    assert body["clean_number"]["third_party_usdc"] == pytest.approx(0.010,
                                                                    abs=1e-9)


# ── the backend-shape trap ──────────────────────────────────────────────────
def test_the_summary_reads_rows_by_column_name(client, monkeypatch):
    """Postgres hands back `dict_row`; SQLite hands back `sqlite3.Row`.

    ONLY the second supports integer indexing, so a reader written as `row[0]`
    passes the whole suite on SQLite and raises `KeyError: 0` on production —
    which is exactly what shipped, and what the log reported as the unhelpful
    "settlement classes unavailable: 0". This pins the contract: the reader must
    work on dicts, because that is what the live backend returns.
    """
    c, _main, dash = client
    rows = [
        {"cls": "own_key", "n": 74, "usdc": 0.868, "payers": 1},
        {"cls": "external", "n": 16, "usdc": 0.052, "payers": 9},
    ]
    monkeypatch.setattr(dash.history, "_run", lambda *a, **kw: (rows, 0))

    r = c.get("/api/v1/settlement-classes")
    assert r.status_code == 200, (
        "the reader must accept the row shape the live backend returns; got %s "
        "%s" % (r.status_code, r.get_json()))
    clean = r.get_json()["clean_number"]
    assert clean["settlements"] == 90
    assert clean["third_party_settlements"] == 16
    assert clean["third_party_usdc"] == pytest.approx(0.052, abs=1e-9)


# ── the age of the labels, published beside the number ──────────────────────

def test_the_route_publishes_when_each_label_was_measured(client):
    """A label that cannot say how old it is, is an assertion.

    The route already published WHICH wallet is a crawler; it did not publish
    WHEN that was measured, so a fingerprint from September was still being
    quoted in November as if a 30-day window stood behind it. The block has to
    be on the free route and it has to agree with the script that computes it.
    """
    c, _main, _dash = client
    body = c.get("/api/v1/settlement-classes").get_json()
    evidence = body["label_evidence"]
    assert evidence["available"] is True
    assert evidence["labelled_payers"] > 0

    from scripts.competitor_recon import PAYER_EVIDENCE, stale_labels
    assert evidence["labelled_payers"] == len(PAYER_EVIDENCE)
    assert evidence["identity_claims"] + evidence["behaviour_claims"] == \
        len(PAYER_EVIDENCE)
    assert evidence["expired_count"] == len(stale_labels())
    # Every expired entry has to name the label and when it ran out, because a
    # count with no names is not actionable.
    for entry in evidence["expired"]:
        assert entry["label"] and entry["expired_on"], entry


def test_an_identity_claim_is_never_reported_as_expired(client):
    """Our own key does not become less ours with age.

    The whole point of splitting the two kinds is that only a measurement can
    expire. If `own_key` or a named verifier ever shows up in `expired`, the
    block has started claiming that a fact has a shelf life.
    """
    c, _main, _dash = client
    body = c.get("/api/v1/settlement-classes").get_json()
    expired = {entry["label"] for entry in body["label_evidence"]["expired"]}

    from scripts.competitor_recon import PAYER_EVIDENCE
    identity = {v["label"] for v in PAYER_EVIDENCE.values()
                if v.get("basis") == "identity"}
    assert identity, "there must be at least one identity claim to test with"
    assert not (identity & expired), sorted(identity & expired)

