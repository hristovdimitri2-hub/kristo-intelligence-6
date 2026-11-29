"""The pinned settle/deliver export — the digest must survive a recompute.

WHY THESE TESTS EXIST. The whole value of a pin is that a third party can
recompute it and either match or raise a finding. That property is not "the
endpoint returns 200": it is that hashing the bytes we serve reproduces the hash
we published, over exactly the scope we said. Two ways to lose it, and both are
tested here:

  * the scope drifts (the digest covers the whole document in one release and
    the rows in another, and a reader's mismatch stops meaning anything), and
  * the data drifts non-canonically (a dict reordering or a float creeps in and
    two readers canonicalise to different bytes).

The row shape was agreed publicly in `x402-foundation/x402#4127`, including the
deliberate absence of payer addresses. That absence is a test, not a comment.
"""

import hashlib
import json

import pytest

from services import settlement_export as se

PATH = "/api/v1/settlements/export"

CLAIMS = [
    {"tx_hash": "0x" + "aa" * 32, "endpoint": "/api/v1/signal",
     "amount_usdc": 0.01, "consumed_at": "2026-11-01T10:00:00Z",
     "delivered_at": "2026-11-01T10:00:01Z"},
    {"tx_hash": "0x" + "bb" * 32, "endpoint": "/api/v1/whaleflow",
     "amount_usdc": 0.01, "consumed_at": "2026-11-02T10:00:00Z",
     "delivered_at": None},
]


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("ADMIN_API_TOKEN", "test-admin-token")
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    import main
    main._free_tier_usage.clear()
    main._free_tier_usage["127.0.0.1"] = 999
    yield main.app.test_client()
    main._free_tier_usage.clear()


# ── the property that makes it a pin ───────────────────────────────────────


def test_the_published_digest_recomputes_from_the_rows_as_served():
    """The end-to-end claim: canonicalise what you got, hash it, match."""
    document = se.build_document(CLAIMS, "2026-11-29T00:00:00Z")
    recomputed = hashlib.sha256(
        se.canonical_bytes(document["rows"])).hexdigest()
    assert recomputed == document["digest"]["rows_sha256"]


def test_the_document_says_which_bytes_the_digest_covers():
    """§157, applied: a digest that does not state its scope is uninterpretable.

    The AER-1 record cited `corpus.json (sha256:4ea44dc0…)` and that hash was of
    a larger evaluated set, so a reader who verified it correctly got a mismatch
    and could not tell a broken corpus from a shorthand citation.
    """
    digest = se.build_document(CLAIMS, "2026-11-29T00:00:00Z")["digest"]
    assert digest["covers"] == "rows"
    assert digest["algorithm"] == "sha256"
    assert "RFC 8785" in digest["canonical_form"]
    assert "rows" in digest["how_to_check"]
    assert "nothing else" in digest["how_to_check"]


def test_canonicalisation_is_independent_of_key_order():
    """Two readers must canonicalise one document to one byte string."""
    a = {"b": 1, "a": 2}
    c = {"a": 2, "b": 1}
    assert se.canonical_bytes(a) == se.canonical_bytes(c)
    assert se.canonical_bytes(a) == b'{"a":2,"b":1}'


def test_a_float_is_refused_rather_than_serialised_approximately():
    """JCS has a hard float rule; we do not implement it, so we refuse."""
    with pytest.raises(TypeError):
        se.canonical_bytes({"amount": 0.01})


def test_a_non_string_key_is_refused():
    with pytest.raises(TypeError):
        se.canonical_bytes({1: "one"})


def test_an_amount_becomes_an_integer_in_atomic_units():
    """`amount_atomic` must never be a float, or the digest cannot be canonical."""
    row = se.build_row(CLAIMS[0])
    assert row["amount_atomic"] == 10_000
    assert isinstance(row["amount_atomic"], int)


# ── the row shape agreed in the thread ─────────────────────────────────────


def test_the_row_carries_exactly_the_agreed_fields():
    assert set(se.build_row(CLAIMS[0])) == set(se.ROW_FIELDS)


def test_settled_and_delivered_stay_separate_facts():
    """Collapsing them would destroy the finding the export exists to publish."""
    delivered = se.build_row(CLAIMS[0])
    undelivered = se.build_row(CLAIMS[1])
    assert (delivered["settled"], delivered["delivered"]) == (True, True)
    assert (undelivered["settled"], undelivered["delivered"]) == (True, False)


def test_the_document_counts_the_gap_for_the_reader(delivered_count=1):
    document = se.build_document(CLAIMS, "2026-11-29T00:00:00Z")
    assert document["count"] == 2
    assert document["settled_count"] == 2
    assert document["delivered_count"] == 1
    assert document["settled_not_delivered_count"] == 1


def test_no_payer_address_ever_reaches_the_published_document():
    """The agreed shape omits payers; a tx hash already identifies the transfer.

    Note what this does NOT assert: the word "payer" appears on purpose, in the
    note that explains the omission. What must never appear is a payer KEY on a
    row or an address VALUE anywhere — so the test looks for the address and for
    row-level keys, not for the word.
    """
    import re
    payer = "0x" + "cc" * 20
    claims = [dict(CLAIMS[0], payer=payer)]
    document = se.build_document(claims, "2026-11-29T00:00:00Z")
    blob = json.dumps(document)
    assert payer.lower() not in blob.lower(), "a payer address was published"
    assert not any("payer" in row for row in document["rows"])
    # No 20-byte hex address of any kind should survive into a row.
    for row in document["rows"]:
        for value in row.values():
            assert not (isinstance(value, str)
                        and re.fullmatch(r"0x[0-9a-fA-F]{40}", value)), value
    # ...and the omission is stated rather than silent.
    assert "deliberately absent" in document["payer_addresses"]


def test_a_claim_without_a_tx_hash_is_dropped_not_published_blank():
    """A row nobody can check on chain is not evidence."""
    document = se.build_document(
        [{"tx_hash": "", "endpoint": "/x", "amount_usdc": 0.01,
          "consumed_at": "2026-11-01T00:00:00Z", "delivered_at": None}],
        "2026-11-29T00:00:00Z")
    assert document["rows"] == []


def test_an_empty_ledger_is_a_valid_empty_pin():
    """Not an error: zero rows, and a digest over the empty array."""
    document = se.build_document([], "2026-11-29T00:00:00Z")
    assert document["count"] == 0
    assert document["digest"]["rows_sha256"] == hashlib.sha256(
        b"[]").hexdigest()


# ── the endpoint ───────────────────────────────────────────────────────────


def test_the_endpoint_is_free(client):
    """A pin behind a paywall is a pin nobody recomputes."""
    response = client.get(PATH)
    assert response.status_code != 402
    assert "PAYMENT-REQUIRED" not in response.headers


def test_an_unreadable_ledger_refuses_instead_of_publishing_an_empty_export(
        client, monkeypatch):
    """'We settled nothing' and 'we could not read the ledger' are not the
    same fact, and only one of them is ours to publish."""
    import main

    class Unreadable:
        def payment_guard_export_rows(self, limit=20000):
            return None

    monkeypatch.setattr(main, "dashboard_db", Unreadable())
    response = client.get(PATH)
    assert response.status_code == 503
    body = response.get_json()
    assert body["error"] == "ledger_unreadable"
    assert "NOT an empty export" in body["message"]


def test_the_real_store_can_actually_answer_the_route():
    """THE test that was missing, and it cost a 500 in production.

    Every other test in this file stubs the store, and a stub cannot fail an
    attribute it was written to satisfy. The deployed route answered 500 with
    `AttributeError: 'DashboardStore' object has no attribute
    'payment_guard_export_rows'` because the implementation was added to
    `HistoryStore` and not delegated — while the unit tests were green.

    So this one touches the real object `main` holds and calls the real method.
    """
    import main
    store = main.dashboard_db
    assert hasattr(store, "payment_guard_export_rows"), (
        "the store `main` holds does not expose the method the route calls; "
        "adding it to HistoryStore is not enough, DashboardStore must delegate")
    rows = store.payment_guard_export_rows()
    assert rows is None or isinstance(rows, list), (
        "the real store must return a list or None (unreadable), never raise")


def test_the_real_store_returns_rows_of_the_shape_the_export_publishes():
    """A list, and every row carries the keys the export reads from it."""
    import main
    rows = main.dashboard_db.payment_guard_export_rows()
    if not rows:
        pytest.skip("the local ledger has no claims to shape-check")
    for row in rows[:5]:
        for key in ("tx_hash", "endpoint", "amount_usdc", "consumed_at",
                    "delivered_at"):
            assert key in row, key
        assert "payer" not in row, (
            "the export query must not select the payer address at all")


def test_the_live_endpoint_publishes_a_recomputable_pin(client, monkeypatch):
    """Through the real route, with a stub ledger that returns two claims."""
    import main

    class Stub:
        def payment_guard_export_rows(self, limit=20000):
            return list(CLAIMS)

    monkeypatch.setattr(main, "dashboard_db", Stub())
    response = client.get(PATH)
    assert response.status_code == 200
    body = response.get_json()
    assert body["count"] == 2
    assert hashlib.sha256(
        se.canonical_bytes(body["rows"])).hexdigest() == \
        body["digest"]["rows_sha256"]
    assert response.headers["X-Rows-SHA256"] == body["digest"]["rows_sha256"]
    assert response.headers["X-Digest-Covers"] == "rows"
