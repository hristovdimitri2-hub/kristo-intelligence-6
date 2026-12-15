"""The cheap mode must answer from the cache and never scan — and `not_computed` is not a zero.

§51 and §52 settled this from measurement: one full audit is **63 RPC requests** over a seven-day window, so
a check that runs before every payment cannot be that. **The one thing that must be true of the cheap mode is
that it makes no chain request at all**, and the one thing that must be true of its empty answer is that it
says `not_computed` rather than `0`.

*A zero would be a statement about the address; `not_computed` is a statement about us.*
"""

import pytest


@pytest.fixture()
def client(monkeypatch, tmp_path):
    """A client that reaches the route, through the free tier — and a store of its own.

    The route answers 402 before any handler code runs, so a test that wants the handler must either pay or
    be inside the free tier. **Setting the limit and clearing the usage is the honest way in: it exercises
    the real handler rather than bypassing the paywall it lives behind.**

    **AND THE AUDIT STORE IS REDIRECTED TO A TEMPORARY FILE.** A verdict now persists across workers by
    design, which means a test that saves one would otherwise be read by the next test — *a test that
    measures the suite instead of the code, in a file this time rather than a dict.*
    """
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("KRISTO_DEMO_SURFACES", raising=False)
    monkeypatch.setenv("KRISTO_AUDIT_STORE", str(tmp_path / "audits.sqlite3"))
    import main

    monkeypatch.setattr(main, "FREE_TIER_LIMIT", 20)
    main._free_tier_usage.clear()

    # AND THE IN-PROCESS CACHE, WHICH IS MODULE-GLOBAL TOO.
    import services.seller_audit as audit

    with audit._CACHE_LOCK:
        audit._CACHE.clear()
    return main, main.app.test_client()


ADDRESS = "0x1111111111111111111111111111111111111111"


def test_the_cheap_mode_makes_no_chain_request_at_all(client, monkeypatch):
    """THE POINT OF THE MODE. If it ever scans, it is the expensive route wearing a different name."""
    import services.seller_audit as audit

    def explode(*args, **kwargs):
        raise AssertionError("the cheap mode read the chain, which is the whole defect it exists to avoid")

    monkeypatch.setattr(audit, "audit_receiver", explode)
    _, http = client
    response = http.get("/api/v1/verify-seller?receiver=%s&cached=1" % ADDRESS)
    assert response.status_code == 200, response.get_data(as_text=True)[:200]
    body = response.get_json()
    assert body["read"] == "not_computed", body


def test_the_empty_answer_is_not_computed_and_not_a_zero(client):
    """A zero would be a claim about the address. `not_computed` is a claim about us."""
    _, http = client
    body = http.get("/api/v1/verify-seller?receiver=%s&cached=1" % ADDRESS).get_json()
    assert body["read"] == "not_computed"
    assert body.get("computed_at") is None
    assert body.get("served_from_cache") is False
    assert "distinct_payers" not in body, "an uncached answer must not carry figures at all"
    assert body.get("would_cost"), "the mode must say what a real audit costs"


def test_the_cheap_mode_serves_a_cached_verdict_when_there_is_one(client):
    """And when we do hold a read, it comes back with its date — the staleness contract from the tier below."""
    import services.seller_audit as audit

    audit.store_audit(ADDRESS, audit.DEFAULT_AUDIT_DAYS,
                      {"read": "clean", "distinct_payers": 3, "coverage": {"complete": True}})
    _, http = client
    body = http.get("/api/v1/verify-seller?receiver=%s&cached=1" % ADDRESS).get_json()
    assert body["read"] == "clean"
    assert body["served_from_cache"] is True
    assert body.get("computed_at"), "a cached verdict served to a buyer must carry its date"


def test_without_the_parameter_the_route_still_does_its_old_job(client, monkeypatch):
    """The mode is additive: the paid route keeps scanning when it is not asked for the cache."""
    import services.seller_audit as audit

    called = {"n": 0}

    def counted(*args, **kwargs):
        called["n"] += 1
        return {"read": "clean", "distinct_payers": 0, "coverage": {"complete": True}}

    monkeypatch.setattr(audit, "audit_receiver", counted)
    _, http = client
    # A DIFFERENT ADDRESS ON PURPOSE: the cache is module-global, and an earlier test in this file stored a
    # verdict for the first one — *a test that fails because another test ran first is a test that measures
    # the suite rather than the code.*
    body = http.get(
        "/api/v1/verify-seller?receiver=0x2222222222222222222222222222222222222222").get_json()
    assert called["n"] == 1, "the normal route no longer scans"
    assert body["served_from_cache"] is False
