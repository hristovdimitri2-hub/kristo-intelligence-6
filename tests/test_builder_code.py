"""`services/builder_code.py` against the spec's own worked examples.

The point of these tests is that the encoder produces the EXACT bytes the
extension specifies. A CBOR encoder that is merely self-consistent would pass
a round-trip test and still never be read by an indexer, because the
facilitator appends whatever we hand it and the payment succeeds either way —
the failure is silent and costs us the attribution we are paying gas for.

Ground truth: `specs/extensions/builder-code.md` in x402-foundation/x402,
sections "Examples" and "Parsing".
"""

import pytest

from services import builder_code as bc

#: The constant ERC-8021 end-of-calldata marker, `8021` eight times.
MARKER = "80218021802180218021802180218021"


# ── the spec's three worked examples, byte for byte ────────────────────────


def test_single_app_attribution_matches_the_spec_example():
    """`{"a": "bc_myapp"}` -> `…a161616862635f6d796170700 00c 02 <marker>`."""
    assert bc.encode_suffix({"a": "bc_myapp"}) == (
        "a161616862635f6d79617070" "000c" "02" + MARKER
    )


def test_app_plus_facilitator_matches_the_spec_example():
    """The facilitator adds `w`; the order is a then w, not alphabetical."""
    assert bc.encode_suffix(
        {"a": "bc_myapp", "w": "bc_myfacilitator"}) == (
        "a261616862635f6d79617070"
        "61777062635f6d79666163696c697461746f72" "001f" "02" + MARKER
    )


def test_app_plus_facilitator_plus_metadata_matches_the_spec_example():
    """`m` is facilitator-authored; we encode it only to verify a settlement."""
    assert bc.encode_suffix(
        {"a": "bc_myapp", "w": "bc_myfacilitator", "m": {"x402Example": 7}}
    ) == (
        "a361616862635f6d79617070"
        "61777062635f6d79666163696c697461746f72"
        "616da16b783430324578616d706c6507" "002f" "02" + MARKER
    )


def test_the_top_level_order_is_a_w_s_m_and_not_bytewise():
    """A bytewise sort would emit a, m, s, w — the spec fixes a, w, s, m.

    The two rules in the spec look contradictory until you read the examples:
    "map keys sorted bytewise by their encoded form" governs the maps INSIDE
    `m`, while the top level has an explicit order. Encoding `m` before `w`
    would still decode correctly and still be credited to us, which is exactly
    why it needs a test rather than a second opinion.
    """
    suffix = bc.encode_suffix({"w": "bc_fac", "a": "bc_app", "m": {"k": 1}})
    assert suffix.startswith("a3" "6161" + "66" + "62635f617070")
    assert suffix.index("6177") < suffix.index("616d")


def test_an_empty_map_is_not_a_suffix():
    """The spec emits a suffix only when one of a/w/s/m is present."""
    assert bc.encode_suffix({}) == ""
    assert bc.encode_suffix({"a": None, "s": []}) == ""


# ── the parser, which is how we check a settlement for ourselves ───────────


@pytest.mark.parametrize("fields", [
    {"a": "bc_myapp"},
    {"a": "bc_myapp", "w": "bc_myfacilitator"},
    {"a": "bc_px0p0he7", "s": "bc_client", "m": {"x402Example": 7}},
    {"s": ["one", "two"]},
])
def test_every_suffix_we_emit_decodes_back_to_what_we_meant(fields):
    assert bc.decode_suffix(bc.encode_suffix(fields)) == fields


def test_the_prefix_is_prepended_and_the_marker_is_read_from_the_end():
    """A real settlement is `{transferWithAuthorization calldata}{suffix}`."""
    calldata = "e3ee160e" + "ab" * 200
    suffix = bc.encode_suffix({"a": "bc_myapp"})
    decoded = bc.decode_suffix(calldata + suffix)
    assert decoded == {"a": "bc_myapp"}


def test_ordinary_base_calldata_is_an_absence_not_an_error():
    """Most transactions carry no suffix; None is the honest answer."""
    assert bc.decode_suffix("0x" + "ab" * 68) is None
    assert bc.decode_suffix("") is None
    assert bc.decode_suffix("0x") is None


def test_a_marker_with_the_wrong_schema_is_a_finding_not_an_absence():
    """Schema 1 (Base's comma-separated form) must not be read as ours."""
    with pytest.raises(ValueError, match="schema"):
        bc.decode_suffix("a161616862635f6d79617070" "000c" "01" + MARKER)


def test_a_length_prefix_longer_than_the_calldata_is_a_finding():
    """A suffix that claims more CBOR bytes than exist must not be truncated."""
    with pytest.raises(ValueError, match="only"):
        bc.decode_suffix("00010203" "ffff" "02" + MARKER)


def test_trailing_bytes_inside_the_declared_cbor_are_a_finding():
    with pytest.raises(ValueError, match="trailing"):
        bc.decode_suffix("a161616862635f6d79617070" "ff" "000d" "02" + MARKER)


def test_non_hex_calldata_raises_rather_than_silently_missing():
    with pytest.raises(ValueError, match="hex"):
        bc.decode_suffix("not-hex")


# ── the values the spec forbids ────────────────────────────────────────────


@pytest.mark.parametrize("bad", [{"a": "x", "m": {"n": -1}}, {"a": -1},
                                 {"a": "x", "m": {"f": 1.5}},
                                 {"a": True}])
def test_values_the_spec_forbids_raise_instead_of_being_coerced(bad):
    with pytest.raises(TypeError):
        bc.encode_suffix(bad)


def test_an_unknown_field_is_rejected_rather_than_dropped():
    """Dropping `r` silently would look like attribution for a field no
    indexer reads; the extension does not support `r` at all."""
    with pytest.raises(ValueError, match="unknown"):
        bc.encode_suffix({"a": "x", "r": "y"})


def test_cbor_longer_than_the_two_byte_length_prefix_fails_loudly():
    with pytest.raises(ValueError, match="65535"):
        bc.encode_suffix({"a": "x" * 32, "m": {"big": "z" * 70000}})


# ── the code, and when we declare the extension at all ─────────────────────


def test_a_base_issued_code_is_valid():
    """Measured from the live registration API, 2026-11-29."""
    assert bc.is_valid_code("bc_px0p0he7")
    assert bc.is_valid_code("bc_jgmqvzhk")
    assert bc.is_valid_code("bc_b7k3p9da")


@pytest.mark.parametrize("bad", ["", "BC_APP", "bc-app", "bc app", "a" * 33,
                                 None, 7, "bc_ápp"])
def test_codes_outside_the_pattern_are_rejected(bad):
    assert not bc.is_valid_code(bad)


def test_no_configured_code_means_no_extension_key_at_all(monkeypatch):
    """Not an empty block — the key is absent, which is the old wire shape."""
    monkeypatch.delenv(bc.BUILDER_CODE_ENV, raising=False)
    assert bc.challenge_extension() is None


def test_a_configured_code_declares_the_specs_info_and_schema(monkeypatch):
    monkeypatch.setenv(bc.BUILDER_CODE_ENV, "bc_px0p0he7")
    block = bc.challenge_extension()
    assert block["info"] == {"a": "bc_px0p0he7"}
    assert block["schema"]["properties"]["a"]["pattern"] == \
        "^[a-z0-9_]{1,32}$"
    assert block["schema"]["additionalProperties"] is False
    # `w` is the facilitator's and `s` is the client's; we may declare them in
    # the schema (the spec's own block does) but we never set them.
    assert set(block["schema"]["properties"]) == {"a", "w", "s"}
    assert "w" not in block["info"]


def test_a_malformed_configured_code_declares_nothing(monkeypatch):
    """A declared-but-invalid code is worse than none: it cannot be honoured."""
    monkeypatch.setenv(bc.BUILDER_CODE_ENV, "NOT A CODE")
    assert bc.challenge_extension() is None


# ── the echo rules, which the resource server enforces ─────────────────────


def test_the_echo_must_match_what_we_declared():
    assert bc.validate_echo("bc_app", "bc_app") is None
    assert bc.validate_echo("bc_app", "bc_someone_else") == bc.ECHO_MISMATCH


def test_a_payload_that_names_an_app_code_we_never_declared_is_rejected():
    """The spec: when the server did not advertise the extension the client
    MUST NOT set `a` — so a payload that does is hand-crafted."""
    assert bc.validate_echo(None, "bc_someone_else") == bc.ECHO_MISMATCH


def test_an_absent_echo_is_not_a_mismatch():
    assert bc.validate_echo("bc_app", None) is None
    assert bc.validate_echo("bc_app", "") is None
    assert bc.validate_echo(None, None) is None


def test_service_codes_concatenate_client_then_server_and_dedupe():
    assert bc.service_codes("bc_client", "bc_server") == \
        ["bc_client", "bc_server"]
    assert bc.service_codes(["a", "b"], ["b", "c"]) == ["a", "b", "c"]
    assert bc.service_codes("a", "a") == ["a"]
    assert bc.service_codes(None, None) == []


# ── the echo arrives in one of two shapes, and the spec shows the wrong one ─


def test_the_wrapped_echo_shape_the_reference_facilitator_reads():
    """`{"info": {"a": …}}` — what PaymentRequired uses and what CDP reads.

    MEASURED ON CHAIN 29.11.2026: two payments to our own receiver, same route,
    same amount. The flat echo produced `{"w": "cdp_facil1"}`; this form
    produced `{"a": "bc_jgmqvzhk", "w": "cdp_facil1"}`.
    """
    assert bc.echoed_app_code({"info": {"a": "bc_app"}}) == "bc_app"


def test_the_flat_echo_shape_the_spec_documents():
    """The spec's PaymentPayload example, which the facilitator IGNORES.

    Kept working on our side because a client that follows the document must
    not be refused by our gate for following the document.
    """
    assert bc.echoed_app_code({"a": "bc_app"}) == "bc_app"


def test_a_client_echoing_the_wrong_code_is_caught_in_either_shape():
    for shape in ({"info": {"a": "bc_someone_else"}}, {"a": "bc_someone_else"}):
        assert bc.validate_echo("bc_app", bc.echoed_app_code(shape)) == \
            bc.ECHO_MISMATCH


@pytest.mark.parametrize("value", [
    None, {}, {"info": {}}, {"info": {"a": 7}}, {"a": 7}, {"s": "bc_x"}, "bc_x",
])
def test_an_echo_that_names_no_app_code_is_absent_not_a_mismatch(value):
    """Absent is not wrong: a client that sent no code has not named another."""
    assert bc.echoed_app_code(value) is None
    assert bc.validate_echo("bc_app", bc.echoed_app_code(value)) is None


def test_the_two_shapes_cannot_be_confused_for_one_another():
    """`info` wins when both are present — it is the shape actually read."""
    assert bc.echoed_app_code(
        {"info": {"a": "bc_wrapped"}, "a": "bc_flat"}) == "bc_wrapped"


def test_the_budgets_the_spec_reserves_add_up():
    assert (bc.MAX_CLIENT_SERVICE_CODES + bc.MAX_SERVER_SERVICE_CODES
            + bc.MAX_FACILITATOR_SERVICE_CODES) == bc.MAX_SERVICE_CODES


# ── the live challenge, through the app ────────────────────────────────────


@pytest.fixture()
def client(monkeypatch):
    """The same fixture the seller-trap audit uses: no DB, no threads."""
    monkeypatch.setenv("ADMIN_API_TOKEN", "test-admin-token")
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    import main
    main._free_tier_usage.clear()
    main._free_tier_usage["127.0.0.1"] = 999
    yield main.app.test_client()
    main._free_tier_usage.clear()


#: The canonical paid GET routes, from tests/test_seller_trap_audit.py.
PAID_ROUTES = [
    "/api/v1/signal",
    "/api/v1/whaleflow",
    "/api/arb/opportunities",
    "/api/bot-status",
    "/api/sales",
    "/api/stats",
    "/api/v1/verify-seller",
    "/api/v1/seller-check",
]


def test_without_a_configured_code_the_challenge_is_unchanged(client,
                                                              monkeypatch):
    """The default wire shape must stay exactly what it has always been."""
    monkeypatch.delenv(bc.BUILDER_CODE_ENV, raising=False)
    for route in PAID_ROUTES:
        body = client.get(route).get_json()
        assert body["x402Version"] == 2
        assert "builder-code" not in body["extensions"]
        assert set(body["extensions"]) == {"bazaar"}


def test_a_configured_code_appears_on_every_paid_route(client, monkeypatch):
    """Attribution is per-route in the middleware, so it must be on all of them.

    One route that forgot the declaration is one route whose payments are
    credited to nobody, and nothing about a successful settlement would say so.
    """
    monkeypatch.setenv(bc.BUILDER_CODE_ENV, "bc_px0p0he7")
    for route in PAID_ROUTES:
        body = client.get(route).get_json()
        assert body["extensions"]["builder-code"]["info"] == \
            {"a": "bc_px0p0he7"}, route
        assert "builder-code" not in body.get("accepts", [{}])[0], (
            "the extension belongs in `extensions`, never in `accepts` — "
            "an extra key there changes what the buyer signs")


def test_declaring_a_code_does_not_move_the_money_fields(client, monkeypatch):
    """The extension is additive: price, payTo and asset are untouched.

    This is the test that would fail if someone ever wired attribution through
    the payment terms instead of through `extensions`.
    """
    monkeypatch.delenv(bc.BUILDER_CODE_ENV, raising=False)
    before = client.get("/api/v1/whaleflow").get_json()["accepts"][0]
    monkeypatch.setenv(bc.BUILDER_CODE_ENV, "bc_px0p0he7")
    after = client.get("/api/v1/whaleflow").get_json()["accepts"][0]
    assert after == before
    assert after["payTo"] and after["amount"] and after["asset"]


def test_the_declared_challenge_publishes_the_specs_schema(client,
                                                           monkeypatch):
    monkeypatch.setenv(bc.BUILDER_CODE_ENV, "bc_jgmqvzhk")
    block = client.get("/api/v1/signal").get_json()["extensions"]["builder-code"]
    assert block["schema"]["$schema"] == \
        "https://json-schema.org/draft/2020-12/schema"
    assert block["schema"]["additionalProperties"] is False
    assert block["schema"]["properties"]["a"]["pattern"] == \
        "^[a-z0-9_]{1,32}$"
