"""Catalog cleanup (07.09): the demo SKUs are unlisted from public surfaces.

Guards:
  * discovery (/.well-known/x402.json) = exactly the REAL routes
  * /api/v1/agents = the same list, zero demo-SKU names
  * /agents page redirects to /dashboard (no demo storefront)
  * /api/dashboard-stats products = real routes, no SKU name leaks
  * /api/mcp/manifest never contained SKUs — stays clean
  * the playground door still WORKS in code (unadvertised, by design)

Updated 13.09: the Whale Flow route was PROMOTED to the public vitrine after
its paid on-chain canary passed (tx 0xc30268e3…4cce03, block 51200083,
$0.003 — the whale-flow price, to the bound receiver). The demo SKU
`whaleflow-radar` stays unlisted, which is why the bare fragment
"whaleflow"/"WhaleFlow" was replaced by the precise SKU identity — the REAL
route path /api/v1/whaleflow must not trip the demo-SKU ban.

Updated 10.12.2026: THE EIGHT FICTIONAL SKUs CEASED TO EXIST. The seed now holds
the demand census — a real route, under the route's own id — so the fragments
below name products that no longer exist anywhere in the code, and this list is
what keeps them from coming back. A new fictional name is not caught by a list
written in advance; what catches the CLASS is
`tests/test_card_door_matches_store.py`, which refuses any store product without
a real route behind it.
"""

import pytest

SKU_FRAGMENTS = (
    "whaleflow-radar", "WhaleFlow Radar", "gas-route", "sentiment-narrative",
    "rug-risk-scanner", "security-triage", "channel-publisher",
    "Divergence", "yield-risk",
)

REAL_ENDPOINTS = {
    "/api/v1/signal", "/api/stats", "/api/arb/opportunities",
    "/api/bot-status", "/api/sales", "/api/v1/whaleflow",
    # Seller verification (07.11): the route that audits any receiver, $0.05.
    "/api/v1/verify-seller",
    # Demand census (24.11): the per-agent demand table, $0.25 — the dearest
    # single call here. It joined the vitrine on 26.11.2026, when its paid
    # canary settled and the owner approved the promotion.
    "/api/v1/demand-census",
    # Endpoint demand (07.12.2026): the same kind of dated snapshot one level down, for a receiver
    # the CALLER names. Promoted with its canary still to run — the promotion note in
    # REAL_X402_ROUTES says so — because the discovery document is built from that list and a paid
    # route absent from it is a route no client can find.
    "/api/v1/endpoint-demand",
    # THE SECOND-PAYMENT ROUTE (19.12.2026): built on a measured baseline, not a hope --
    # 20 external payers, 6 of whom make a genuine return, one of them weekly for 90 days.
    "/api/v1/since",
    "/api/v1/receiver-check",
    # THE CENSUS DELTA (20.12.2026): the month-over-month comparison, $25 a month -- the second
    # report-priced product and the only one that needs two archived readings to answer at all.
    "/api/v1/census-delta",
    # THE CHEAP TIER (18.12.2026): the cached verdict at $0.005, promoted with its canary
    # still to run — the same precedent as endpoint-demand above, and for the same reason: a
    # paid route absent from the vitrine is a route no catalogue can list. The promotion note
    # in REAL_X402_ROUTES says out loud that no canary has settled.
    "/api/v1/verify-seller/cached",
}


@pytest.fixture()
def client(monkeypatch, tmp_path):
    monkeypatch.setenv("ADMIN_API_TOKEN", "test-admin-token")
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    import main
    from integrations.catalog_store import create_catalog_store
    from integrations.dashboard_store import DashboardStore

    monkeypatch.setattr(main, "catalog_store", create_catalog_store(tmp_path / "catalog.db"))
    monkeypatch.setattr(main, "dashboard_db", DashboardStore(tmp_path / "dash.db"))
    return main.app.test_client()


def _assert_no_sku_leak(blob: str, where: str) -> None:
    for fragment in SKU_FRAGMENTS:
        assert fragment not in blob, f"demo SKU '{fragment}' leaked in {where}"


def test_discovery_lists_exactly_the_real_routes(client):
    resp = client.get("/.well-known/x402.json")
    assert resp.status_code == 200
    payload = resp.get_json()
    agents = payload["agents"]
    # THE COUNT IS DERIVED, NOT TYPED. It read a literal 9 and had to be edited on 18.12.2026
    # when the cheap tier made it 10 -- *a test that has to be edited every time the catalogue
    # grows is a test measuring its own arithmetic rather than the code's.* REAL_ENDPOINTS above
    # is still the hand-written list, and that is deliberate: a route appearing without anybody
    # writing it down is what this test exists to catch.
    assert len(agents) == len(REAL_ENDPOINTS), (
        "the discovery document lists %d routes and the expected set holds %d"
        % (len(agents), len(REAL_ENDPOINTS)))
    assert {a["endpoint"] for a in agents} == REAL_ENDPOINTS
    assert all(a["method"] == "GET" for a in agents)
    _assert_no_sku_leak(resp.get_data(as_text=True), "x402.json")


def test_agents_catalog_json_lists_real_routes_only(client):
    resp = client.get("/api/v1/agents")
    assert resp.status_code == 200
    agents = resp.get_json()["agents"]
    assert {a["endpoint"] for a in agents} == REAL_ENDPOINTS
    _assert_no_sku_leak(resp.get_data(as_text=True), "/api/v1/agents")


def test_agents_page_redirects_to_dashboard(client):
    resp = client.get("/agents")
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/dashboard")
    _assert_no_sku_leak(resp.get_data(as_text=True), "/agents")


def test_dashboard_stats_have_no_sku_leak(client):
    resp = client.get("/api/dashboard-stats")
    assert resp.status_code == 200
    payload = resp.get_json()
    assert {p["endpoint"] for p in payload["products"]} == REAL_ENDPOINTS
    _assert_no_sku_leak(resp.get_data(as_text=True), "/api/dashboard-stats")


def test_mcp_manifest_stays_sku_free(client):
    resp = client.get("/api/mcp/manifest")
    assert resp.status_code == 200
    _assert_no_sku_leak(resp.get_data(as_text=True), "/api/mcp/manifest")


def test_dashboard_page_shows_real_routes_section(client):
    resp = client.get("/dashboard")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "Реални маршрути" in html
    # Табло 2.0: the table is rendered from /api/dashboard/data instead of
    # being hardcoded — the static copy had drifted (/api/sales $0.05 vs the
    # $0.005 the 402 actually demands), which is exactly the class of phantom
    # number this section must never show again.
    assert 'id="routes-body"' in html
    assert "renderRoutes(" in html
    payload = client.get("/api/dashboard/data").get_json()
    endpoints = [r["endpoint"] for r in payload["sections"]["routes"]["routes"]]
    for endpoint in REAL_ENDPOINTS:
        assert endpoint in endpoints, f"missing real route {endpoint} in payload"
    assert len(endpoints) == len(REAL_ENDPOINTS)
    _assert_no_sku_leak(html, "/dashboard")


def test_demo_door_still_functional_but_unadvertised(client):
    """The demo adapter stays in code (item 4 of the cleanup) — it must still
    run, but must not be reachable from any listing surface.

    It serves the ONE real card product now (`demand-census`), because the eight
    fictional ids the door used to serve were removed from the store on 10.12.2026:
    a playground exercising an id no store holds would be measuring a 404.
    """
    demo = client.post(
        "/api/v1/agents/demand-census/playground",
        json={"input": "ETH"},
        environ_base={"REMOTE_ADDR": "198.51.100.77"},
    )
    assert demo.status_code == 200
    assert demo.get_json()["result"]["mode"] == "playground_demo"
