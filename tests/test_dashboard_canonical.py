"""Canonical dashboard (priority-0 invariants).

Covers:
  * SQLite persistence — a store "restart" (reopen) must NOT zero numbers
  * payer taxonomy: canary (Chet) / sampler (crawler) / external (real)
  * dedup by normalized tx hash (settle path + monitor see the same tx)
  * day-zero retro visibility of the first external payment
  * /api/dashboard/data sections; CRM/Stripe NEVER mixed into on-chain totals
  * /dashboard renders; /nexus redirects (simulated feed retired)
  * scan_window/scan_increment against a mocked Web3 (no live RPC in tests)
"""

import sys
import types
from datetime import datetime, timezone

import pytest


def _served(store):
    """`requests_summary()` once the all-time snapshot has been built.

    The unbounded panels — `total`, the source/channel/user-agent breakdowns —
    are read by a background pass and parked, so a store that has only just
    recorded its rows honestly reports them as unread. That is deliberate:
    reading them on the request path is what took the whole service to 502 on
    05.11. These assertions are about the numbers once they HAVE been read, so
    the snapshot is built first — through the store's own runner, because a
    test with a faked backend has no socket to open.
    """
    target = getattr(store, "history", store)
    target.refresh_requests_snapshot(runner=target._run)
    return store.requests_summary()


@pytest.fixture()
def client(monkeypatch, tmp_path):
    monkeypatch.setenv("ADMIN_API_TOKEN", "test-admin-token")
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    import main
    from integrations.crm_store import CRMStore
    from integrations.dashboard_store import DashboardStore

    monkeypatch.setattr(main, "crm_store", CRMStore(tmp_path / "crm.db"))
    dash = DashboardStore(tmp_path / "dashboard_state.db")
    monkeypatch.setattr(main, "dashboard_db", dash)
    return main.app.test_client(), main, dash


def test_store_persists_across_reopen(tmp_path):
    """Priority-0 invariant: deploy/restart must NOT reset dashboard numbers."""
    from integrations.dashboard_store import DashboardStore

    db_path = tmp_path / "dashboard_state.db"
    store = DashboardStore(db_path)
    assert store.record_sale(
        tx_hash="0xabc1", amount_usdc=0.003, sender="0x9999999999999999999999999999999999999999",
        block_number=100, source="scan",product="/api/v1/stats"
    )
    store = None

    # "restart": a brand-new instance over the same file (what a deploy does)
    reopened = DashboardStore(db_path)
    summary = reopened.sales_summary()
    assert summary["total_count"] == 1
    assert summary["total_usdc"] == 0.003


def test_reclassify_known_payers_updates_stored_rows(tmp_path, monkeypatch):
    """A sale recorded BEFORE its payer is fingerprinted stays honest: the
    reclassify pass flips it to the heartbeat bucket once taxonomy evolves."""
    from integrations import dashboard_store as ds
    from scripts import competitor_recon as recon

    store = ds.DashboardStore(tmp_path / "d.db")
    # Production sequence: sale lands while the wallet is still unknown.
    monkeypatch.setattr(recon, "KNOWN_PAYERS", {})
    store.record_sale(
        tx_hash="0xrr1", amount_usdc=0.003,
        sender="0x54E163e9B8eDDa194D83F46AdD921bfA5fc5f4E0", block_number=1,product="/api/v1/stats"
    )
    assert store.sales_summary()["external_payers"] == 1

    # Taxonomy evolves (08.09: crawler fingerprinted) → reclassify.
    monkeypatch.setattr(
        recon, "KNOWN_PAYERS",
        {"0x54e163e9b8edda194d83f46add921bfa5fc5f4e0": "market_crawler_54e1"},
    )
    assert store.reclassify_known_payers() == 1
    s = store.sales_summary()
    assert s["external_payers"] == 0
    assert s["by_class"]["sampler"]["count"] == 1
    assert s["history"][0]["payer_label"] == "market_crawler_54e1"


def test_payer_classification_canary_sampler_external():
    from integrations.dashboard_store import classify_payer

    chet = "0x7e6b6556322c4e26c567a867964ac793f5ee2b1c"
    sampler = "0xc59e74ed6386b2a12d892fff2509a6965a0498dc"
    assert classify_payer(chet)[0] == "canary"
    assert classify_payer(chet)[1] == "chet_payapi_verification"
    assert classify_payer(sampler)[0] == "sampler"
    assert classify_payer("0x4dB7" + "1" * 38)[0] == "external"
    assert classify_payer("")[0] == "external"


def test_record_sale_dedups_by_normalized_tx_hash(tmp_path):
    from integrations.dashboard_store import DashboardStore

    store = DashboardStore(tmp_path / "d.db")
    first = store.record_sale(tx_hash="0xABC1", amount_usdc=0.005, sender="0x01" * 20, product="/api/v1/stats")
    second = store.record_sale(tx_hash="0xabc1", amount_usdc=0.005, sender="0x01" * 20, product="/api/v1/stats")
    assert first is True and second is False
    assert store.sales_summary()["total_count"] == 1


def test_first_external_payment_visible_from_day_zero(tmp_path):
    """The very first external payment (0x4dB7…, $0.003, 06.09 06:41 UTC)
    must appear in the history with the EXTERNAL label."""
    from integrations.dashboard_store import DashboardStore

    store = DashboardStore(tmp_path / "d.db")
    when = datetime(2026, 9, 6, 6, 41, 0, tzinfo=timezone.utc)
    store.record_sale(
        tx_hash="0xext0001",
        amount_usdc=0.003,
        sender="0x4db7" + "1" * 38,
        block_number=42,
        ts=when,
        source="retro",product="/api/v1/stats"
    )
    summary = store.sales_summary()
    assert summary["external_payers"] == 1
    top = summary["history"][0]
    assert top["payer_class"] == "external"
    assert top["amount_usdc"] == 0.003
    assert top["ts"].startswith("2026-09-06T06:41")


def test_request_log_persists_and_breaks_down_channels(tmp_path):
    from integrations.dashboard_store import DashboardStore

    store = DashboardStore(tmp_path / "d.db")
    store.record_request("GET", "/", "web", 200, user_agent="TestBot/1.0", funnel="x")
    store.record_request("GET", "/api/stats", "api", 200, user_agent="agent", funnel="x")
    store.record_request("GET", "/api/stats", "api", 402, user_agent="agent")
    summary = _served(store)
    assert summary["total"] == 3
    assert summary["by_channel"] == [{"channel": "x", "n": 2}]
    assert {"source": "api", "n": 2} in summary["by_source"]
    assert summary["top_paths"][0] == {"path": "/api/stats", "n": 2}


def test_internal_health_noise_counted_separately(tmp_path):
    """The keep-alive UA (Render/1.0) must NOT pollute the clean numbers —
    it is our own /health ping + Render health checks, not customer traffic."""
    from integrations.dashboard_store import DashboardStore

    store = DashboardStore(tmp_path / "d.db")
    store.record_request("GET", "/health", "web", 200,
                         user_agent="Render/1.0")
    store.record_request("GET", "/health", "web", 200,
                         user_agent="Render/1.0")
    store.record_request("GET", "/api/v1/signal", "api", 200,
                         user_agent="x402-agent/1.0")
    summary = _served(store)
    assert summary["total"] == 3
    assert summary["internal_noise"]["total"] == 2
    assert summary["total_clean"] == 1
    assert summary["by_source_clean"] == [{"source": "api", "n": 1}]


def test_payment_funnel_challenges_vs_paid(tmp_path):
    """Funnel per paid route: 402 challenges -> paid (200) follow-ups,
    today + total — the 'caught by the hand' metric."""
    from integrations.dashboard_store import DashboardStore

    store = DashboardStore(tmp_path / "d.db")
    # signal: 3 challenges, 1 paid (today)
    store.record_request("GET", "/api/v1/signal", "api", 402, user_agent="node")
    store.record_request("GET", "/api/v1/signal", "api", 402, user_agent="node")
    store.record_request("GET", "/api/v1/signal", "api", 402, user_agent="node")
    store.record_request("GET", "/api/v1/signal", "api", 200, user_agent="node")
    # stats: 1 challenge, no paid
    store.record_request("GET", "/api/stats", "api", 402, user_agent="node")
    f = _served(store)["funnel"]
    assert f["/api/v1/signal"]["challenges_today"] == 3
    assert f["/api/v1/signal"]["paid_today"] == 1
    assert f["/api/v1/signal"]["challenges_total"] == 3
    assert f["/api/stats"]["challenges_today"] == 1
    assert f["/api/stats"]["paid_today"] == 0
    # conversion formula used by monitor/dashboard: 1/3 -> 33.3%
    rate = round(100.0 * f["/api/v1/signal"]["paid_today"]
                 / f["/api/v1/signal"]["challenges_today"], 1)
    assert rate == 33.3


def test_top_user_agents_and_hourly_peaks(tmp_path):
    """Full-day UA top-10 (clean) + hourly aggregation for peak analysis."""
    from integrations.dashboard_store import DashboardStore

    store = DashboardStore(tmp_path / "d.db")
    for _ in range(3):
        store.record_request("GET", "/api/v1/signal", "api", 402,
                             user_agent="CarbonMonitor/0.1 healthcheck")
    for _ in range(2):
        store.record_request("GET", "/openapi.json", "web", 200,
                             user_agent="Mozilla/5.0 (compatible; Agent402/1.0)")
    store.record_request("GET", "/health", "web", 200, user_agent="Render/1.0")
    s = _served(store)
    uas = {u["user_agent"]: u["n"] for u in s["top_user_agents"]}
    assert uas["CarbonMonitor/0.1 healthcheck"] == 3
    assert uas["Mozilla/5.0 (compatible; Agent402/1.0)"] == 2
    assert "Render/1.0" not in uas                     # noise excluded
    assert isinstance(s["hourly"], list)
    total_hourly = sum(h["n"] for h in s["hourly"])
    assert total_hourly >= 6                            # today's rows
    assert all("noise" in h for h in s["hourly"])


def test_payapi_state_roundtrip_and_baseline(tmp_path):
    from integrations.dashboard_store import DashboardStore

    store = DashboardStore(tmp_path / "d.db")
    baseline = store.get_payapi_state()
    assert baseline["available"] is False
    assert "baseline" in baseline["reason"]

    store.save_payapi_state({
        "reliability": {"band": None, "score": None, "computed_at": None},
        "ranks": {"eth": {"position": None, "total": 12}},
    })
    state = store.get_payapi_state()
    assert state["available"] is True
    assert state["reliability"]["band"] is None  # unscored baseline
    assert state["ranks"]["eth"]["position"] is None


def test_dashboard_data_sections_and_crm_never_in_onchain(client):
    """The (г) CRM/Stripe section must stay OUT of on-chain totals.

    10.10: it must ALSO stay out of the PUBLIC response entirely — the
    `crm_stripe` key is ABSENT (never null) for an anonymous caller, and the
    full section lives only behind admin auth (coverage kept below).
    """
    test_client, main, dash = client
    # Seed: one real on-chain sale + one off-chain CRM paid lead ($79.02).
    dash.record_sale(
        tx_hash="0xonsale1", amount_usdc=0.003,
        sender="0x4db7" + "1" * 38, block_number=7,
        ts=datetime(2026, 9, 6, 6, 41, 0, tzinfo=timezone.utc),product="/api/v1/stats"
    )
    from integrations.crm_store import LeadRecord
    lead = LeadRecord(email="investor@crypto.io", source="test", campaign="vip",
                      amount_usd=79.02, payment_status="paid")
    main.crm_store.add_lead(lead)

    # Warmup request — its after_request hook persists it into the log store.
    test_client.get("/health")

    resp = test_client.get("/api/dashboard/data")
    assert resp.status_code == 200
    payload = resp.get_json()
    sections = payload["sections"]

    onchain = sections["onchain"]
    assert onchain["total_usdc"] == 0.003      # ONLY the chain transfer
    assert onchain["total_count"] == 1
    assert onchain["external_payers"] == 1
    assert onchain["by_class"]["external"]["total_usdc"] == 0.003

    # PUBLIC: the off-chain section is not served at all — absent key, and
    # neither the masked nor the full email may leak into the response.
    assert "crm_stripe" not in sections, "public payload must not carry crm_stripe"
    assert sections.get("crm_stripe") is None   # absent, NOT a null placeholder
    assert "investor@crypto.io" not in resp.get_data(as_text=True)

    # ADMIN: the same numbers stay reachable and covered (not lost to the fix).
    admin_resp = test_client.get(
        "/api/dashboard/data", headers={"X-Admin-Token": "test-admin-token"})
    crm = admin_resp.get_json()["sections"]["crm_stripe"]
    assert crm["excluded_from_onchain"] is True
    assert crm["total_usd"] == 79.02           # visible only in its own section
    assert crm["items"][0]["customer"].startswith("in")  # masked, not the full email
    assert "investor@crypto.io" not in admin_resp.get_data(as_text=True)

    # `today` is read live — it is bounded by the indexed day window. The
    # all-time `total` is a full scan parked by a background pass, which does
    # not run under pytest, so it is honestly unread rather than zero here.
    assert sections["requests"]["today"] >= 1  # the /health warmup is logged
    assert "invariant" in payload


# The seven all-time panels the 05.11 objective named by hand. They are listed
# here because NOTHING asserted that they arrive. A panel that drops out of the
# parked set does not fail — it goes EMPTY, and an empty list is pixel-identical
# to "we have no traffic". That is the defect this tuple exists to catch.
OBJECTIVE_ALL_TIME_PANELS = (
    "total", "total_clean", "by_source", "by_channel",
    "top_user_agents", "internal_noise", "funnel",
)


def test_every_all_time_panel_the_objective_named_carries_a_real_value(tmp_path):
    """All seven named panels, from one seeded board, none of them a placeholder.

    `by_channel` is the interesting one: it was empty on the live board, and the
    honest reading — nobody has ever used an /f/<channel> link — is also exactly
    what a broken panel would look like. This pins the panel to real data, and
    the live probe pinned the /f/<channel> route to the panel.
    """
    from integrations.dashboard_store import DashboardStore

    store = DashboardStore(tmp_path / "d.db")
    # One attribution hop: /f/<channel> is what labels a request with a channel.
    store.record_request("GET", "/f/partner", "web", 302,
                         user_agent="Mozilla/5.0", funnel="partner")
    # Ordinary traffic: two sources, a real client, and a paid follow-up.
    store.record_request("GET", "/api/v1/signal", "api", 402,
                         user_agent="x402-agent/1.0")
    store.record_request("GET", "/api/v1/signal", "api", 200,
                         user_agent="x402-agent/1.0")
    store.record_request("GET", "/", "web", 200, user_agent="Mozilla/5.0")
    # Our own keep-alive, so `internal_noise` has something real to count.
    store.record_request("GET", "/health", "web", 200, user_agent="Render/1.0")

    summary = _served(store)

    for panel in OBJECTIVE_ALL_TIME_PANELS:
        assert panel in summary, "%r vanished from the served payload" % panel

    assert summary["total"] == 5
    assert summary["total_clean"] == 4                  # the keep-alive is noise
    assert summary["by_source"], "by_source came back empty"
    assert summary["by_channel"] == [{"channel": "partner", "n": 1}]
    assert summary["top_user_agents"], "top_user_agents came back empty"
    assert summary["internal_noise"]["total"] == 1
    assert summary["funnel"], "the funnel named no route at all"
    assert summary["funnel"]["/api/v1/signal"]["challenges_total"] == 1
    assert summary["funnel"]["/api/v1/signal"]["paid_total"] == 1

    # `degraded` must not name any of the seven. Checking the names rather than
    # the whole list keeps the failure aimed at the objective, and catches the
    # case where a panel answers nothing while a neighbour fails too.
    offenders = [entry for entry in (summary.get("degraded") or [])
                 if any(panel in str(entry)
                        for panel in OBJECTIVE_ALL_TIME_PANELS)]
    assert offenders == [], "named panels did not answer: %s" % offenders

    # `served_from_snapshot` is deliberately NOT asserted. The served payload
    # carries it only when a panel was actually BORROWED from the parked read,
    # and nothing needed borrowing with this seed. Asserting its presence would
    # pin a property the code does not have — the same defect class as a
    # docstring that promises a behaviour the function never had. Live, where
    # the funnel does fall back, it reads `['funnel']`.


def test_dashboard_page_renders_and_nexus_redirects(client):
    test_client, main, _ = client
    resp = test_client.get("/dashboard")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "On-Chain Sales" in html
    assert "/api/dashboard/data" in html
    assert "OFF-CHAIN" in html  # CRM section labelled and toggle-hidden

    redir = test_client.get("/nexus")
    assert redir.status_code == 302
    assert redir.headers["Location"].endswith("/dashboard")


def test_signal_challenge_description_sells_and_v2_untouched(client, monkeypatch):
    """The 402 challenge description for /api/v1/signal now sells the product
    (what the agent gets, freshness) — while the canonical x402 v2 shape
    (scheme, network, atomic amount, payTo, asset) stays byte-identical."""
    test_client, main, _ = client
    monkeypatch.setattr(main, "FREE_TIER_LIMIT", 0)  # strict x402 for this test
    resp = test_client.get("/api/v1/signal")
    assert resp.status_code == 402
    payload = resp.get_json()

    desc = payload["resource"]["description"]
    # REWORDED 10.11.2026, on a measurement rather than a preference: CDP's own
    # search ranks rows whose text contains the buyer's words verbatim and does
    # NOT read the resource URL — "verify seller" misses /api/v1/verify-seller
    # while the same handler under a differently-worded alias ranks #2. So every
    # canonical description now opens with the words the job is asked for in.
    # The assertion keeps its original job: the string must still sell the
    # product, not merely name it.
    assert desc.startswith("Crypto trading signal and DeFi signals")
    assert "action, confidence and one-line reasoning" in desc
    assert "under 5 minutes" in desc

    # Canonical v2 shape untouched
    acc = payload["accepts"][0]
    assert acc["scheme"] == "exact"
    assert acc["network"] == "eip155:8453"
    assert acc["amount"] == str(
        int(round(main.KRISTO_SIGNAL_PRICE * 1_000_000)))   # atomic
    assert acc["payTo"] == main.X402_RECEIVER_ADDRESS
    assert acc["asset"] == main.X402_USDC_CONTRACT
    assert acc["extra"] == {"name": "USD Coin", "version": "2"}
    assert payload["x402Version"] == 2
    assert payload["error"] == "payment_required"


# ── scan_window / scan_increment with a mocked Web3 (no live RPC) ─────────
def _install_fake_web3(monkeypatch, transfers, blocks_ts, latest=10_000):
    """Fake web3 module: Web3(Web3.HTTPProvider(url)) with canned get_logs."""
    fake = types.ModuleType("web3")

    class FakeEth:
        def __init__(self):
            self.block_number = latest

        def is_connected(self):
            return True

        def get_logs(self, spec):
            lo, hi = spec["fromBlock"], spec["toBlock"]
            return [t["log"] for t in transfers if lo <= t["log"]["blockNumber"] <= hi]

        def get_block(self, n):
            return {"timestamp": blocks_ts.get(n, 0)}

    class FakeWeb3:
        HTTPProvider = staticmethod(lambda url, request_kwargs=None: ("provider", url))

        def __init__(self, provider):
            self.eth = FakeEth()

        def is_connected(self):
            return True

        @staticmethod
        def is_address(a):
            return isinstance(a, str) and len(a) == 42

        @staticmethod
        def to_checksum_address(a):
            return a

        @staticmethod
        def to_hex(h):
            return ("0x" + bytes(h).hex()) if isinstance(h, (bytes, bytearray)) else str(h)

    fake.Web3 = FakeWeb3
    monkeypatch.setitem(sys.modules, "web3", fake)
    return fake


def test_scan_window_persists_transfers_with_timestamps(tmp_path, monkeypatch):
    from integrations.dashboard_store import DashboardStore
    from datetime import datetime as _dt, timezone as _tz

    def fake_stamps(self, w3, blocks):
        return {b: _dt.fromtimestamp(blocks_ts.get(b, 0), tz=_tz.utc)
                for b in blocks}
    monkeypatch.setattr(DashboardStore, "_block_timestamps", fake_stamps)

    receiver = "0xd" + "0" * 39
    monkeypatch.setenv("BASE_FEE_RECEIVER", receiver)
    ts = 1757138460  # arbitrary block time
    blocks_ts = {9_999: ts, 10_000: ts + 2}
    def fake_stamps(self, w3, blocks):
        return {b: _dt.fromtimestamp(blocks_ts.get(b, 0), tz=_tz.utc)
                for b in blocks}
    monkeypatch.setattr(DashboardStore, "_block_timestamps", fake_stamps)
    log1 = {
        "topics": [b"\x01", bytes.fromhex("aa" * 32), bytes.fromhex("bb" * 32)],
        "data": (3_000).to_bytes(32, "big"),       # $0.003 external
        "blockNumber": 9_999,
        "transactionHash": bytes.fromhex("11" * 32),
    }
    log2 = {
        # Known canary (Chet) as sender → topics[1] = 32-byte padded address
        "topics": [b"\x01",
                   bytes.fromhex("00" * 12 + "7e6b6556322c4e26c567a867964ac793f5ee2b1c"),
                   bytes.fromhex("bb" * 32)],
        "data": (5_000).to_bytes(32, "big"),       # $0.005 canary
        "blockNumber": 10_000,
        "transactionHash": bytes.fromhex("22" * 32),
    }
    _install_fake_web3(
        monkeypatch,
        [{"log": log1}, {"log": log2}],
        {9_999: ts, 10_000: ts + 2},
    )
    store = DashboardStore(tmp_path / "d.db")
    added = store.scan_window(9_999, 10_000, rpc_url="http://fake")
    assert added == 2
    summary = store.sales_summary()
    assert summary["total_usdc"] == 0.008
    classes = {h["tx_hash"]: h["payer_class"] for h in summary["history"]}
    assert classes["0x" + "11" * 32] == "external"
    assert classes["0x" + "22" * 32] == "canary"


def test_scan_increment_uses_persisted_watermark(tmp_path, monkeypatch):
    from integrations.dashboard_store import DashboardStore
    from datetime import datetime as _dt, timezone as _tz

    def fake_stamps(self, w3, blocks):
        return {b: _dt.fromtimestamp(1757138460, tz=_tz.utc) for b in blocks}
    monkeypatch.setattr(DashboardStore, "_block_timestamps", fake_stamps)

    monkeypatch.setenv("BASE_FEE_RECEIVER", "0xd" + "0" * 39)
    log = {
        "topics": [b"\x01", bytes.fromhex("aa" * 32), bytes.fromhex("bb" * 32)],
        "data": (3_000).to_bytes(32, "big"),
        "blockNumber": 10_005,
        "transactionHash": bytes.fromhex("33" * 32),
    }
    _install_fake_web3(
        monkeypatch, [{"log": log}], {10_005: 1757138460}, latest=10_005
    )

    store = DashboardStore(tmp_path / "d.db")
    # No watermark → records nothing (retro_scan owns the backfill) and does
    # NOT mark latest as scanned — the watermark stays unset so the next
    # scan_increment retries (never silently skipping the history gap).
    assert store.scan_increment() == 0
    assert store.get_meta("last_scanned_block") is None

    store.set_meta("last_scanned_block", "10004")
    assert store.scan_increment() == 1
    assert store.get_meta("last_scanned_block") == "10005"
    assert store.sales_summary()["total_count"] == 1

def test_the_whale_scan_can_be_paused_truthfully(tmp_path):
    """17.09: the network-wide whale scan was burning a PAID RPC (95.3M compute
    units in 4 days at 10-block chunks). Pausing it must be a visible, honest
    state — never an empty feed that looks like a quiet market.
    """
    from integrations.dashboard_store import DashboardStore

    store = DashboardStore(tmp_path / "paused.db")
    store.set_meta("whaleflow_state", "scan_paused_by_owner")
    store.set_meta("whaleflow_state_at", "2026-09-17T13:40:00+00:00")
    summary = store.whaleflow_summary()
    assert summary["state"] == "scan_paused_by_owner"
    assert summary["paused_at"] == "2026-09-17T13:40:00+00:00"
    assert summary["count"] == 0

    # The deliberate stop outranks a fault — it is the actual reason why the
    # feed is empty, so it must not be masked by a stale error string.
    # (10.10: a LIVE fault is an error plus a RECENT attempt — exactly what a
    # failed cycle records; a bare old string is not a live failure anymore.)
    store.set_meta("whaleflow_last_attempt",
                   datetime.now(timezone.utc).isoformat())
    store.set_meta("whaleflow_last_error", "boom")
    assert store.whaleflow_summary()["state"] == "scan_paused_by_owner"

    # Re-enabled (the loop clears the mark): the previous honesty ladder returns.
    store.set_meta("whaleflow_state", "")
    assert store.whaleflow_summary()["state"] == "scan_failed"
    assert store.whaleflow_summary()["paused_at"] is None
    store.set_meta("whaleflow_last_error", "")
    store.set_meta("whaleflow_last_attempt", "")
    assert store.whaleflow_summary()["state"] == "scan_not_started"


def test_the_whale_scan_switch_honours_the_env(monkeypatch):
    """WHALEFLOW_ENABLED=0 alone must stop the scanner from issuing requests."""
    import main

    for value, expected in (("0", False), ("false", False), ("no", False),
                            ("off", False), ("", False), ("1", True),
                            ("true", True)):
        monkeypatch.setenv("WHALEFLOW_ENABLED", value)
        assert main.whaleflow_scan_enabled() is expected, value
    monkeypatch.delenv("WHALEFLOW_ENABLED", raising=False)
    assert main.whaleflow_scan_enabled() is True      # default: scanning

def test_whale_events_are_deduped_by_tx_hash_and_log_index(tmp_path):
    """The "1M whales" scare, answered mechanically.

    Diagnosed 18.09 against the LIVE Postgres: 1,043,954 rows / 1,043,954 distinct
    (tx_hash, log_index) — zero duplicate groups — and 3/3 sampled rows matched
    real USDC transfers on-chain to the cent. So the guard that makes repeated
    backfills safe must stay: the same on-chain log can be written only once,
    while a different log_index in the same tx is a different transfer.
    """
    from datetime import datetime, timezone

    from integrations.dashboard_store import DashboardStore

    store = DashboardStore(tmp_path / "whales.db")
    ts = datetime.now(timezone.utc).isoformat()
    tx = "0x" + "ab" * 32

    for _ in range(3):          # three overlapping backfill passes, one log
        store.history.record_whale_event(tx, 7, ts, "USDC", 6_000_000.0,
                                         "0x" + "11" * 20, "0x" + "22" * 20,
                                         51416322)

    summary = store.whaleflow_summary()
    assert summary["count"] == 1, "the same log was stored more than once"
    assert summary["all_time_count"] == 1

    # A different log index in the SAME transaction is a different transfer.
    store.history.record_whale_event(tx, 8, ts, "USDC", 5_000_000.0,
                                     "0x" + "11" * 20, "0x" + "33" * 20, 51416322)
    summary = store.whaleflow_summary()
    assert summary["count"] == 2
    assert summary["all_time_count"] == 2

    # Below-threshold noise is not stored at all (the scan filters before insert,
    # and the summary applies the threshold again at read time).
    store.history.record_whale_event("0x" + "cd" * 32, 1, ts, "USDC", 1000.0,
                                     "0x" + "11" * 20, "0x" + "44" * 20, 51416323)
    assert store.whaleflow_summary()["all_time_count"] == 2


def test_whale_retention_deletes_only_rows_past_the_horizon(tmp_path):
    """Retention (30 days) runs at boot: the whale feed is rolling, so old rows go —
    and the pass is idempotent, so a second boot deletes nothing.
    """
    from datetime import datetime, timedelta, timezone

    from integrations.dashboard_store import DashboardStore

    store = DashboardStore(tmp_path / "retention.db")
    old_ts = (datetime.now(timezone.utc) - timedelta(days=40)).isoformat()
    fresh_ts = datetime.now(timezone.utc).isoformat()
    store.history.record_whale_event("0x" + "aa" * 32, 1, old_ts, "USDC",
                                     6000000.0, "0x" + "11" * 20,
                                     "0x" + "22" * 20, 1)
    store.history.record_whale_event("0x" + "bb" * 32, 1, fresh_ts, "USDC",
                                     7000000.0, "0x" + "11" * 20,
                                     "0x" + "33" * 20, 2)
    assert store.whaleflow_summary()["all_time_count"] == 2

    assert store.purge_old_whale_events() == 1        # the 40-day-old row
    assert store.whaleflow_summary()["all_time_count"] == 1
    assert store.purge_old_whale_events() == 0        # idempotent


def test_sargable_day_range_is_boundary_exact(tmp_path):
    """Option B (double-door 11.10): the new `ts >= today AND ts < tomorrow`
    predicate must count EXACTLY the rows the old `substr(ts, 1, 10) = today`
    matched — a midnight-boundary row must not leak in or out, and the
    unified funnel GROUP BY must agree with the row counts."""
    from datetime import datetime, timedelta, timezone
    from integrations.dashboard_store import DashboardStore

    store = DashboardStore(tmp_path / "d.db")
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    yesterday = (datetime.now(timezone.utc)
                 - timedelta(days=1)).strftime("%Y-%m-%d")
    tomorrow = (datetime.now(timezone.utc)
                + timedelta(days=1)).strftime("%Y-%m-%d")
    boundary_rows = [
        f"{today}T12:00:00",             # today (midday)
        f"{today}T12:00:00.000001+00:00",  # today (isoformat shape)
        f"{yesterday}T23:59:59.999999+00:00",  # yesterday — just outside
        f"{tomorrow}T00:00:00",          # tomorrow — just outside
    ]
    with store._write_lock, store._connect() as conn:
        for ts in boundary_rows:
            conn.execute(
                """INSERT INTO request_log
                       (ts, method, path, source, status_code, user_agent,
                        referer, funnel)
                   VALUES (?, 'GET', '/api/v1/signal', 'api', 402, 'node',
                           '', NULL)""", (ts,))
        conn.commit()

    s = _served(store)
    assert s["total"] == 4
    assert s["today"] == 2, "day window must include exactly today's rows"
    f = s["funnel"]["/api/v1/signal"]
    assert f["challenges_total"] == 4
    assert f["challenges_today"] == 2
    assert f["paid_total"] == 0
    assert f["paid_today"] == 0

    assert store.purge_old_whale_events() == 0        # idempotent