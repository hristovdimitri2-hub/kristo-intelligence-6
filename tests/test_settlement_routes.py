# -*- coding: utf-8 -*-
"""The route-level table — the columns must sum, and the null row must be named.

WHY THESE TESTS EXIST. This table is the third dimension of a claim we already
publish twice, and its whole value is that a reader can add the columns up and
reach the finding without trusting us: one route is the largest by dollars and
almost all of it is self-paid. That works only if two properties hold, and both
are tested here rather than assumed:

  * **the columns sum.** Rows, USDC, and each payer class must total to the
    published totals, or the table is a claim dressed as arithmetic; and
  * **a row with no matching attempt is LABELLED.** The second party asked for
    this in as many words on 30.11.2026: an empty cell reads as zero to one
    reader and as a defect to the next, and the pre-cutover proof rail is
    neither.

The arithmetic lives in `build_route_table`, a pure function, precisely so it can
be tested without a database. The endpoint tests then check the wiring — and one
of them deliberately touches the REAL store, because a stub cannot fail an
attribute it was written to satisfy, which is how `payment_guard_export_rows`
reached production as a 500 on 29.11.2026.
"""

import pytest

from integrations import dashboard_store as ds

PATH = "/api/v1/settlement-routes"


def group(route, cls, calls, usdc):
    return {"route": route, "cls": cls, "calls": calls, "usdc": usdc}


#: A miniature of our real ledger's shape: the biggest route by dollars is almost
#: entirely self-paid, and a large block of rows has no matching attempt. It is
#: the shape that makes the published finding checkable.
GROUPS = [
    group("/api/v1/verify-seller", "own_key", 18, 1.06),
    group("/api/v1/verify-seller", "canary", 2, 0.02),
    group("/api/v1/verify-seller", "external", 2, 0.02),
    group(None, "own_key", 82, 0.584),
    group("/api/v1/signal", "external", 46, 0.227),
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


# ── the arithmetic: the columns must sum ───────────────────────────────────


def test_every_column_adds_up_to_the_published_totals():
    table = ds.build_route_table(GROUPS)
    assert table["totals"]["calls"] == 150
    assert table["totals"]["usdc"] == pytest.approx(1.911, abs=1e-9)
    for name in ds.ROUTE_TABLE_CLASSES:
        calls = sum(e["classes"][name]["calls"] for e in table["routes"])
        usdc = sum(e["classes"][name]["usdc"] for e in table["routes"])
        assert calls == table["totals"]["classes"][name]["calls"], name
        assert usdc == pytest.approx(
            table["totals"]["classes"][name]["usdc"], abs=1e-9), name


def test_the_route_rows_also_add_up_to_the_same_totals():
    table = ds.build_route_table(GROUPS)
    assert sum(e["calls"] for e in table["routes"]) == table["totals"]["calls"]
    assert sum(e["usdc"] for e in table["routes"]) == pytest.approx(
        table["totals"]["usdc"], abs=1e-9)


def test_one_route_can_be_the_largest_and_almost_entirely_self_paid():
    """The finding the table exists to publish, reachable from the columns."""
    table = ds.build_route_table(GROUPS)
    top = table["routes"][0]
    assert top["route"] == "/api/v1/verify-seller"
    assert top["usdc"] == pytest.approx(1.10, abs=1e-9)
    non_self = (top["classes"]["canary"]["usdc"]
                + top["classes"]["external"]["usdc"])
    assert non_self == pytest.approx(0.04, abs=1e-9)
    assert non_self / top["usdc"] < 0.05


def test_routes_are_ordered_by_dollars_descending():
    table = ds.build_route_table(GROUPS)
    usdcs = [e["usdc"] for e in table["routes"]]
    assert usdcs == sorted(usdcs, reverse=True)


# ── the null row: labelled, never dropped, never zeroed ────────────────────


def test_a_row_with_no_matching_attempt_is_labelled_and_kept():
    table = ds.build_route_table(GROUPS)
    nulls = [e for e in table["routes"] if e["route"] is None]
    assert len(nulls) == 1, "the null group must survive as one labelled row"
    entry = nulls[0]
    assert entry["route_label"] == ds.ROUTE_NULL_LABEL
    assert entry["calls"] == 82
    assert entry["usdc"] == pytest.approx(0.584, abs=1e-9)


def test_an_empty_route_string_is_the_null_row_rather_than_its_own_route():
    """`''` and `None` are the same fact and must not become two rows."""
    table = ds.build_route_table([group("", "own_key", 3, 0.01),
                                 group(None, "own_key", 2, 0.01)])
    assert table["null_routes"] == 1
    assert len(table["routes"]) == 1
    assert table["routes"][0]["calls"] == 5


def test_the_null_label_says_what_it_means_and_not_merely_null():
    assert ds.ROUTE_NULL_LABEL.startswith("route=null")
    assert "no matching attempt" in ds.ROUTE_NULL_LABEL


def test_an_empty_ledger_is_an_empty_table_not_an_error():
    table = ds.build_route_table([])
    assert table["routes"] == []
    assert table["totals"]["calls"] == 0
    assert table["totals"]["usdc"] == 0.0
    assert table["null_routes"] == 0


def test_an_unknown_class_is_published_rather_than_discarded():
    """Discarding it would make the columns fail to sum without saying why."""
    table = ds.build_route_table(
        [group("/x", "own_key", 1, 0.01), group("/x", "outlaw", 1, 0.02)])
    row = table["routes"][0]
    assert row["classes"]["outlaw"]["usdc"] == pytest.approx(0.02, abs=1e-9)
    assert table["totals"]["classes"]["outlaw"]["calls"] == 1


def test_a_null_payer_class_is_counted_as_external():
    """The same default `settlement_class_summary` applies, applied once."""
    table = ds.build_route_table([group("/x", None, 1, 0.01)])
    assert table["routes"][0]["classes"]["external"]["calls"] == 1


def test_rows_are_read_by_name_so_a_mapping_row_works():
    """Postgres hands back `dict_row`; the fold must not index by position."""
    table = ds.build_route_table([{"route": "/y", "cls": "canary",
                                   "calls": 1, "usdc": 0.02}])
    assert table["routes"][0]["classes"]["canary"]["usdc"] == \
        pytest.approx(0.02, abs=1e-9)


# ── the endpoint ───────────────────────────────────────────────────────────


def test_the_endpoint_is_free(client):
    """A statement nobody can read without paying is not a statement."""
    response = client.get(PATH)
    assert response.status_code != 402
    assert "PAYMENT-REQUIRED" not in response.headers


def test_the_endpoint_publishes_the_table_with_its_caveats(client, monkeypatch):
    import main

    class Stub:
        def settlement_route_summary(self):
            return ds.build_route_table(GROUPS)

    monkeypatch.setattr(main, "dashboard_db", Stub())
    response = client.get(PATH)
    assert response.status_code == 200
    body = response.get_json()
    assert body["ok"] is True
    assert body["null_label"] == ds.ROUTE_NULL_LABEL
    assert len(body["routes"]) == 3
    assert body["totals"]["calls"] == 150
    # The share is computed from the totals, so a reader can check it.
    top = body["routes"][0]
    assert top["share_of_usdc"] == pytest.approx(1.10 / 1.911, abs=1e-6)
    # The limits are stated in the document, not left to a footnote.
    assert "testimony" in body["method"]
    assert "evidence" in body["method"]
    assert "eth_getLogs" in body["method"]


def test_an_unreadable_ledger_refuses_rather_than_publishing_an_empty_table(
        client, monkeypatch):
    """'We settled nothing' and 'we cannot read our ledger' are different facts."""
    import main

    class Unreadable:
        def settlement_route_summary(self):
            raise RuntimeError("ledger down")

    monkeypatch.setattr(main, "dashboard_db", Unreadable())
    response = client.get(PATH)
    assert response.status_code == 503
    body = response.get_json()
    assert body["error"] == "ledger_unreadable"
    assert "NOT an empty table" in body["message"]


def test_the_real_store_can_actually_answer_the_route():
    """THE test that was missing last time, and it cost a 500 in production.

    Every other endpoint test here stubs the store, and a stub cannot fail an
    attribute it was written to satisfy. The deployed `/api/v1/settlements/export`
    answered 500 with `AttributeError: 'DashboardStore' object has no attribute
    'payment_guard_export_rows'` because the implementation was added to
    `HistoryStore` and never delegated to `DashboardStore` — while the unit tests
    were green. So this touches the real object `main` holds.
    """
    import main
    store = main.dashboard_db
    assert hasattr(store, "settlement_route_summary"), (
        "the store `main` holds does not expose the method the route calls; "
        "adding it to HistoryStore is not enough, DashboardStore must delegate")
    summary = store.settlement_route_summary()
    assert isinstance(summary, dict)
    for key in ("routes", "totals", "class_columns", "null_label",
                "null_routes"):
        assert key in summary, key
    assert summary["totals"]["calls"] == sum(
        e["calls"] for e in summary["routes"])


def test_the_join_sql_runs_on_a_real_store_and_separates_route_from_nothing(
        tmp_path):
    """The joined query, exercised for real — because the local ledger has no
    `payment_attempts`, so the fallback masked it.

    Run against a temporary SQLite store built by the real class: the money rows
    go into `onchain_sales`, the paths into `payment_attempts`, and the join is
    keyed on the transaction hash. One row deliberately has no matching attempt,
    which is the case the whole labelled-null rule exists for.
    """
    from integrations.dashboard_store import DashboardStore

    store = DashboardStore(file_path=tmp_path / "routes.db")
    sales = [
        ("0x" + "a1" * 32, 0.05, "own_key"),
        ("0x" + "a2" * 32, 0.05, "own_key"),
        ("0x" + "a3" * 32, 0.05, "external"),
        ("0x" + "a4" * 32, 0.01, "canary"),
        ("0x" + "a5" * 32, 0.30, "sampler"),   # no matching attempt
    ]
    attempts = [
        ("0x" + "a1" * 32, "/api/v1/signal"),
        ("0x" + "a2" * 32, "/api/v1/signal"),
        ("0x" + "a3" * 32, "/api/v1/signal"),
        ("0x" + "a4" * 32, "/api/sales"),
    ]
    for tx, amount, cls in sales:
        store.history._run(
            "INSERT INTO onchain_sales (tx_hash, block_number, ts, sender, "
            "amount_usdc, payer_class, payer_label, source) "
            "VALUES (?, 1, '2026-11-01T00:00:00Z', '0xsender', ?, ?, ?, 'x')",
            (tx, amount, cls, cls))
    for tx, path in attempts:
        store.history._run(
            "INSERT INTO payment_attempts (ts, path, outcome, payer, "
            "amount_usdc, detail, tx_hash) "
            "VALUES ('2026-11-01T00:00:00Z', ?, 'ok', '0xsender', 0.01, '', ?)",
            (path, tx))

    summary = store.settlement_route_summary()
    by_label = {e["route_label"]: e for e in summary["routes"]}
    assert "/api/v1/signal" in by_label, (
        "the join did not run: every row landed on the null label")
    signal = by_label["/api/v1/signal"]
    assert signal["calls"] == 3
    assert signal["usdc"] == pytest.approx(0.15, abs=1e-9)
    assert signal["classes"]["own_key"]["usdc"] == pytest.approx(0.10, abs=1e-9)
    assert signal["classes"]["external"]["calls"] == 1
    assert by_label["/api/sales"]["calls"] == 1
    # The row with no matching attempt is its own labelled row, not dropped and
    # not folded into a route.
    assert by_label[ds.ROUTE_NULL_LABEL]["calls"] == 1
    assert by_label[ds.ROUTE_NULL_LABEL]["usdc"] == pytest.approx(
        0.30, abs=1e-9)
    assert summary["null_routes"] == 1
    assert sum(e["calls"] for e in summary["routes"]) == 5

