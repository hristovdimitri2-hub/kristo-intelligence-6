"""The card door opens onto products that exist — measured 10.12.2026, after it did not.

THE DEFECT THIS FILE WOULD HAVE CAUGHT, stated as it was measured before the fix:

  * `GET /api/v1/agents` published nine rows — `endpoint-demand, signal, stats,
    arb-opportunities, bot-status, sales, whale-flow, verify-seller, demand-census` — and **not one
    of them carried a checkout link**. The row keys were exactly `category, description, endpoint,
    id, method, name, price_usdc`.
  * `integrations/catalog_store.CATALOG_SEED` held **eight products that exist nowhere**:
    `whaleflow-radar`, `cross-venue-signal-divergence`, `token-launch-rug-risk-scanner`,
    `defi-yield-risk-optimizer`, `gas-route-optimizer`, `ai-sentiment-narrative-pulse`,
    `smart-contract-security-triage`, `signal-to-channel-publisher`.
  * `POST /api/v1/agents/<id>/checkout` resolved only those eight, so every id a buyer could SEE
    answered `agent_not_found` 404.

So a human with a card could buy nothing: the catalogue sold nine real routes with no card door,
and the card door opened onto products that do not exist. Each test below fails on one half of
that split, and none of them can be satisfied by editing an assertion — they compare the published
surface against the store, and the store against the route price map.
"""

import pytest

from config import KRISTO_DEMAND_CENSUS_PRICE
from integrations.catalog_store import CATALOG_SEED, CatalogStore

#: The one card product, named here so this guard fails for the RIGHT reason on a tree that does
#: not have it yet: the assertions below are about the store's contents, not about a constant
#: existing. (It is the same id as the route `GET /api/v1/demand-census`.)
CENSUS_PRODUCT_ID = "demand-census"
CENSUS_PRODUCT_ENDPOINT = "/api/v1/demand-census"

#: The eight fictional ids, quoted here ONCE so the guard can say what it forbids by name. They
#: were the whole of `CATALOG_SEED` until 10.12.2026 and none of them ever named a route.
FICTIONAL_PRODUCT_IDS = (
    "whaleflow-radar",
    "cross-venue-signal-divergence",
    "token-launch-rug-risk-scanner",
    "defi-yield-risk-optimizer",
    "gas-route-optimizer",
    "ai-sentiment-narrative-pulse",
    "smart-contract-security-triage",
    "signal-to-channel-publisher",
)


@pytest.fixture()
def card_door(monkeypatch, tmp_path):
    """A live app whose catalog store is a FRESH seed and whose card rail answers in mock mode."""
    monkeypatch.setenv("ADMIN_API_TOKEN", "card-door-admin-token")
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.setenv("KRISTO_ALLOW_MOCK_PAYMENTS", "true")
    monkeypatch.delenv("KRISTO_DEMO_SURFACES", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    import main
    from integrations.crm_store import CRMStore

    store = CatalogStore(tmp_path / "catalog.db")
    monkeypatch.setattr(main, "catalog_store", store)
    monkeypatch.setattr(main, "crm_store", CRMStore(tmp_path / "crm.db"))
    return main, main.app.test_client(), store


def test_every_published_checkout_link_resolves_to_a_stored_product(card_door):
    """The advertised card door and the store must name the same ids — no advertised id may 404.

    This is the defect's first half. `POST /api/v1/agents/<id>/checkout` resolves
    `catalog_store.get_product(id)`, so an advertised link is a promise the store can keep; the
    assertion compares the promise against the store rather than against a second hand-written
    list.
    """
    _, client, store = card_door
    agents = client.get("/api/v1/agents").get_json()["agents"]
    assert agents, "the catalogue published nothing at all"

    advertised = [
        route["stripe_checkout"] for route in agents if route.get("stripe_checkout")
    ]
    assert advertised, (
        "no published row carries a checkout link — a human buyer with a card has no door again"
    )

    stored_ids = {product["id"] for product in store.get_catalog()}
    for link in advertised:
        product_id = link.split("/")[4]
        assert product_id in stored_ids, (
            f"the catalogue advertises {link} but the store does not hold {product_id!r} — "
            "every checkout for it answers agent_not_found 404"
        )
        assert store.get_product(product_id), (
            f"get_product({product_id!r}) does not resolve the id the catalogue advertises"
        )

    # And the door actually opens: a store-resolvable id must not answer 404. The empty body is
    # refused for a missing email BEFORE any card session is created, so this measures resolution
    # and nothing else.
    for link in advertised:
        refused = client.post(link, json={})
        assert refused.status_code != 404, f"{link} 404s for a buyer"
        assert refused.get_json()["error"] == "email is required"

    # …and a buyer with an email gets a real card session for the $19 the catalogue published.
    # This is the exit criterion measured rather than read: the card rail is driven end to end.
    product_id = advertised[0].split("/")[4]
    opened = client.post(advertised[0], json={"email": "card-buyer@example.com"})
    if opened.status_code == 429:  # the per-IP checkout limiter, not a defect
        pytest.skip("agent_checkout rate limit already spent in this session")
    assert opened.status_code == 200, opened.get_data(as_text=True)
    session = opened.get_json()["payment_session"]
    assert opened.get_json()["agent"]["id"] == product_id
    assert session["amount_usd"] == 19.0
    assert store.get_product(product_id)["price_stripe"] == 19.0


def test_a_route_with_no_stored_product_publishes_no_checkout_link(card_door):
    """The other half of the same rule: no dead card door where nothing is sold.

    A route the store does not hold must be published WITHOUT a checkout link, and a route with no
    published link must really be unresolvable — the two directions must agree.
    """
    _, client, store = card_door
    agents = client.get("/api/v1/agents").get_json()["agents"]
    stored_ids = {product["id"] for product in store.get_catalog()}

    for route in agents:
        if route["id"] in stored_ids:
            assert route.get("stripe_checkout") == (
                f"/api/v1/agents/{route['id']}/checkout"
            ), f"{route['id']} is stored but publishes no checkout link"
        else:
            assert "stripe_checkout" not in route, (
                f"{route['id']} publishes a card door the store cannot open"
            )
            answered = client.post(f"/api/v1/agents/{route['id']}/checkout", json={})
            assert answered.status_code == 404, (
                f"{route['id']} publishes no link YET resolves a checkout — the published rows "
                "and the store must agree in both directions"
            )


def test_the_store_no_longer_holds_any_of_the_eight_fictional_ids(card_door):
    """The store sells products that exist, and the eight named fictions are gone."""
    _, _, store = card_door
    stored_ids = {product["id"] for product in store.get_catalog()}

    for fictional in FICTIONAL_PRODUCT_IDS:
        assert fictional not in stored_ids, (
            f"{fictional!r} is one of the eight products that exist nowhere and is still sold"
        )
        assert store.get_product(fictional) is None
    assert not (set(FICTIONAL_PRODUCT_IDS) & {p["id"] for p in CATALOG_SEED})

    # And what is left is the real card product, resolvable under the route's own id.
    assert stored_ids == {CENSUS_PRODUCT_ID}


def test_the_census_card_price_is_19_and_its_x402_price_is_the_routes(card_door):
    """$19.00 for the card, and the x402 price READ FROM THE MAP — never typed a second time."""
    main, _, store = card_door
    product = store.get_product(CENSUS_PRODUCT_ID)
    assert product is not None, "the census is not in the store"
    assert product["price_stripe"] == 19.0

    route_price = main.X402_PRICE_MAP[CENSUS_PRODUCT_ENDPOINT]
    assert product["price_x402"] == route_price, (
        "the store advertises one x402 price and the route charges another"
    )
    # Read from config, so the seed cannot carry a hand-typed copy that happens to look right.
    assert product["price_x402"] == KRISTO_DEMAND_CENSUS_PRICE
    assert product["price_x402"] == next(
        route["price_usdc"]
        for route in main._real_routes_payload()
        if route["id"] == CENSUS_PRODUCT_ID
    )


def test_no_29_api_plan_is_sold_because_no_quota_is_enforced(card_door):
    """The decided $29/30-day plan is deliberately unsold until quota enforcement exists.

    Selling a call quota that nothing enforces is the same defect class as the fictional products:
    the buyer pays for a promise the code does not keep. This guard is the reminder, so that
    adding the plan is a decision someone makes on purpose rather than a price that quietly
    appears.
    """
    _, _, store = card_door
    products = store.get_catalog()
    assert {product["price_stripe"] for product in products} == {19.0}, (
        "a second card price appeared; the 30-day API plan at $29 must not be sold until a call "
        "quota is wired to route access"
    )
    assert {product["id"] for product in products} == {CENSUS_PRODUCT_ID}

# ── the THIRD surface, found by review on 10.12.2026 ────────────────────────

def test_the_public_agent_manifest_publishes_no_product_without_a_route(card_door, monkeypatch):
    """`/.well-known/kristo-agent.json` must not publish a product that names no route.

    WHY THIS EXISTS, and it is the half the first version of the fix missed. `seed_catalog()` is
    **insert-only** — it upserts and never deletes — so a deployment that ran the OLD seed still
    holds the eight fictional SKUs, and deleting them would take their historical events and
    entitlements with them. Keeping the rows is right; **publishing them is not.** The catalogue
    could not leak them (it is built from `REAL_X402_ROUTES`), but this manifest reads the store
    directly, so without a filter it serves a discovery document listing products that do not
    exist — *the same defect as a checkout link that 404s, on the surface an agent reads before
    deciding to pay.*
    """
    from integrations import catalog_store as cs

    main, client, store = card_door

    # An old deployment's store, reproduced faithfully: a row with no route behind it, inserted by
    # the seed it ran and never removed since.
    monkeypatch.setattr(cs, "CATALOG_SEED", list(cs.CATALOG_SEED) + [{
        "id": "gas-route-optimizer",
        "name": "Gas & Route Optimizer",
        "description": "A product that names no route this service serves.",
        "category": "transaction_intelligence",
        "price_x402": 0.01,
        "price_stripe": 12.0,
    }])
    store.seed_catalog()
    assert store.get_product("gas-route-optimizer"), (
        "the fixture did not reproduce the old store, so this test proves nothing")

    manifest = client.get("/.well-known/kristo-agent.json").get_json()
    ids = [row["id"] for row in manifest["agent_catalog"]]

    assert "gas-route-optimizer" not in ids, (
        "a discovery document is publishing a product that names no route: %s" % ids)
    assert ids == [CENSUS_PRODUCT_ID], (
        "the published catalog must be exactly the products with a route behind them: %s" % ids)
