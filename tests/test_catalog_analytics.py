from datetime import datetime, timedelta, timezone

import pytest

from config import KRISTO_DEMAND_CENSUS_PRICE
from integrations.catalog_store import CatalogStore


def test_catalog_store_seeds_the_real_card_product_and_calculates_24h_metrics(tmp_path):
    store = CatalogStore(tmp_path / "catalog.db")
    products = store.get_catalog()

    # ONE, AND IT IS REAL. This is the CATALOG STORE's seed — what a card can buy — and until
    # 10.12.2026 it held eight fictional products (`whaleflow-radar`, `gas-route-optimizer`, …) none
    # of which named a route this service serves, while `/api/v1/agents` published nine real routes
    # with no card door at all. The seed now holds the demand census under the ROUTE's own id, so a
    # published checkout link resolves. `tests/test_card_door_matches_store.py` is the guard that
    # this count may never again be satisfied by inventing a product.
    assert len(products) == 1
    assert {product["id"] for product in products} == {"demand-census"}
    assert all(0.001 <= product["price_x402"] <= 0.25 for product in products)
    assert all(
        {
            "id",
            "name",
            "description",
            "category",
            "price_x402",
            "price_stripe",
            "click_count",
            "call_count",
            "total_revenue",
            "is_active",
            "last_updated",
        }.issubset(product)
        for product in products
    )

    assert store.record_click("demand-census", event_id="click-1") is True
    assert store.record_click("demand-census", event_id="click-1") is False
    assert store.record_call("demand-census", event_id="call-1") is True
    assert store.record_payment("demand-census", 19.0, event_id="payment-1") is True
    assert store.record_payment("demand-census", 19.0, event_id="payment-1") is False

    payload = store.get_metrics_24h()
    census = next(product for product in payload["products"] if product["id"] == "demand-census")

    assert census["clicks_24h"] == 1
    assert census["calls_24h"] == 1
    assert census["hits_24h"] == 2
    assert census["payments_24h"] == 1
    assert census["sales_24h"] == 1
    assert census["revenue_24h"] == 19.0
    assert census["conversion_rate_24h"] == 100.0
    assert census["popularity_rank"] == 1
    assert payload["top_selling_agent"]["id"] == "demand-census"

    reference = datetime(2026, 8, 20, tzinfo=timezone.utc)
    entitlement = store.grant_entitlement(
        "cs_entitlement_1",
        "demand-census",
        "buyer@example.com",
        now=reference,
    )
    assert entitlement["status"] == "active"
    # The SAME instant it was granted at: without `now` this compares against the
    # wall clock, so the test silently turned red the day the entitlement expired
    # (a time bomb — found 18.09 while adding the public track record).
    assert store.get_active_entitlement("demand-census", "buyer@example.com",
                                        now=reference)
    assert (
        store.get_active_entitlement(
            "demand-census",
            "buyer@example.com",
            now=reference + timedelta(days=31),
        )
        is None
    )

    # The card price and the x402 price, both read from where they live rather than typed.
    assert store.get_product("demand-census")["price_stripe"] == 19.0
    assert store.get_product("demand-census")["price_x402"] == KRISTO_DEMAND_CENSUS_PRICE


@pytest.fixture()
def catalog_client(monkeypatch, tmp_path):
    monkeypatch.setenv("ADMIN_API_TOKEN", "catalog-admin-token")
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    import main
    from integrations.crm_store import CRMStore

    monkeypatch.setattr(main, "catalog_store", CatalogStore(tmp_path / "catalog.db"))
    monkeypatch.setattr(main, "crm_store", CRMStore(tmp_path / "crm.db"))
    return main, main.app.test_client()


def test_click_endpoint_and_admin_catalog_metrics(catalog_client):
    _, client = catalog_client

    click = client.post(
        "/api/v1/agents/demand-census/click",
        headers={"X-Event-Id": "catalog-click-1"},
    )
    assert click.status_code == 202
    assert click.get_json()["status"] == "click_recorded"

    duplicate = client.post("/api/v1/agents/demand-census/click")
    assert duplicate.status_code == 429
    assert duplicate.get_json()["error"] == "click_rate_limited"

    assert client.post("/api/v1/agents/not-real/click").status_code == 404
    # 07.09: public catalog = only the REAL routes (demo SKUs unlisted) — nine of them, no
    # playground row. Since 10.12.2026 a row carries a card door ONLY when the store holds the id,
    # which replaces the old weaker check that named three fictional ids by hand: this one compares
    # the published link against `catalog_store.get_product`, the same lookup the checkout route
    # itself performs, so a row whose product is missing fails here instead of 404ing at a buyer.
    import main as _main  # the catalog_client fixture wires the app's isolated store

    catalog = client.get("/api/v1/agents")
    assert catalog.status_code == 200
    agents = catalog.get_json()["agents"]
    # DERIVED FROM THE VITRINE, not typed. It read a literal 9 and moved to 10 on 18.12.2026
    # when the cheap tier joined -- *a count that must be edited whenever the catalogue grows
    # measures the test rather than the code.* The vitrine is the source; this compares to it.
    assert len(agents) == len(_main.REAL_X402_ROUTES), (
        "the agents catalogue lists %d and the vitrine holds %d"
        % (len(agents), len(_main.REAL_X402_ROUTES)))
    assert all("/playground" not in str(a["endpoint"]) for a in agents)
    for route in agents:
        link = route.get("stripe_checkout")
        if link is None:
            continue
        assert _main.catalog_store.get_product(link.split("/")[4]), (
            f"the catalogue advertises {link}, which the store cannot resolve"
        )

    metrics = client.get(
        "/api/admin/catalog-metrics",
        headers={"X-Admin-Token": "catalog-admin-token"},
    )
    assert metrics.status_code == 200
    payload = metrics.get_json()
    # The ADMIN metrics view is the catalog store, not the vitrine. It held the eight fictional
    # seed ids until 10.12.2026 and now holds the ONE real card product, under the route's own id.
    assert len(payload["products"]) == 1
    census = next(product for product in payload["products"] if product["id"] == "demand-census")
    assert census["clicks_24h"] == 1


def test_verified_stripe_webhook_attributes_catalog_revenue(catalog_client, monkeypatch):
    main, client = catalog_client
    main.crm_store.add_lead(
        main.LeadRecord(
            email="buyer@example.com",
            source="catalog",
            campaign="agent_vip",
            plan="agent:demand-census",
        )
    )
    assert main.catalog_store.register_checkout(
        checkout_id="cs_catalog_payment_1",
        product_id="demand-census",
        customer_email="buyer@example.com",
        expected_amount=19.0,
    )
    monkeypatch.setattr(
        main.stripe_checkout,
        "verify_webhook",
        lambda _payload, _signature: {
            "type": "checkout.session.completed",
            "data": {
                "object": {
                    "id": "cs_catalog_payment_1",
                    "customer_email": "buyer@example.com",
                    "amount_total": 1900,
                    "currency": "usd",
                    "payment_status": "paid",
                    "metadata": {
                        "plan": "agent:demand-census",
                        "agent_sku": "demand-census",
                    },
                }
            },
        },
    )
    monkeypatch.setattr(
        main,
        "_activate_stripe_vip_access",
        lambda *_args: pytest.fail("Agent purchases must not grant generic VIP access"),
    )

    response = client.post(
        "/api/webhooks/stripe",
        data=b"verified-payload",
        headers={"Stripe-Signature": "verified-signature"},
    )

    assert response.status_code == 200
    assert response.get_json()["vip_access"] == "agent_entitlement_active"
    metrics = main.catalog_store.get_metrics_24h()
    census = next(product for product in metrics["products"] if product["id"] == "demand-census")
    assert census["payments_24h"] == 1
    assert census["revenue_24h"] == 19.0
    access = client.post(
        "/api/v1/agents/demand-census/access",
        json={
            "email": "buyer@example.com",
            "checkout_id": "cs_catalog_payment_1",
        },
    )
    assert access.status_code == 200
    assert access.get_json()["access"] == "active"
    assert access.get_json()["access_token"].startswith("ki1.")

    duplicate = client.post(
        "/api/webhooks/stripe",
        data=b"verified-payload",
        headers={"Stripe-Signature": "verified-signature"},
    )
    assert duplicate.status_code == 200
    assert main.catalog_store.get_metrics_24h()["totals"]["payments"] == 1


def test_catalog_webhook_rejects_unregistered_or_unsettled_checkout(
    catalog_client, monkeypatch
):
    main, client = catalog_client
    main.crm_store.add_lead(
        main.LeadRecord(
            email="buyer@example.com",
            source="catalog",
            campaign="agent_vip",
            plan="agent:demand-census",
        )
    )
    monkeypatch.setattr(
        main.stripe_checkout,
        "verify_webhook",
        lambda _payload, _signature: {
            "type": "checkout.session.completed",
            "data": {
                "object": {
                    "id": "cs_unregistered_catalog_payment",
                    "customer_email": "buyer@example.com",
                    "amount_total": 1900,
                    "currency": "usd",
                    "payment_status": "paid",
                    "metadata": {
                        "plan": "agent:demand-census",
                        "agent_sku": "demand-census",
                    },
                }
            },
        },
    )

    response = client.post(
        "/api/webhooks/stripe",
        data=b"verified-payload",
        headers={"Stripe-Signature": "verified-signature"},
    )

    assert response.status_code == 200
    assert response.get_json()["status"] == "ignored_unmatched_catalog_checkout"
    assert main.crm_store.find_by_email("buyer@example.com")["payment_status"] == "pending"
    metrics = main.catalog_store.get_metrics_24h()
    census = next(product for product in metrics["products"] if product["id"] == "demand-census")
    assert census["payments_24h"] == 0