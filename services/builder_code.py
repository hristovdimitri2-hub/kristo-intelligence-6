"""The x402 `builder-code` extension: on-chain attribution for our 402s.

WHAT PROBLEM THIS SOLVES. Every x402 payment to our routes is settled by a
facilitator, not by us — the buyer signs an EIP-3009 authorization and the
facilitator broadcasts it. That means the transaction's calldata is written by
somebody else, and nothing in it says which application exposed the endpoint
that was paid for. Base's Builder Codes close that gap: the application
declares a code in its 402, the client echoes it, and the facilitator appends
an ERC-8021 attribution suffix to the settlement calldata. Off-chain indexers
read the suffix and credit the activity to us.

Both facilitators we depend on advertise the extension — measured 2026-11-29
against `GET /supported`:

    GET https://api.cdp.coinbase.com/platform/v2/x402/supported
      -> {"extensions": ["bazaar", "builder-code", "eip2612GasSponsoring"], ...}
    GET https://facilitator.payai.network/supported
      -> {"extensions": ["bazaar", "eip2612GasSponsoring",
                          "erc20ApprovalGasSponsoring", "builder-code"]}

THE SUFFIX. ERC-8021 Schema 2, read backwards from the end of calldata:

    [cborData][cborLength (2B, big-endian)][schemaId (1B)][ercMarker (16B)]

`ercMarker` is the constant `8021` repeated eight times. The CBOR map carries
`a` (the application that exposed the endpoint), `w` (the facilitator that
settled), `s` (service codes, contributed by client, server and facilitator)
and `m` (facilitator-authored settlement metadata). Only `a` and `s` are ours
to set.

WHY THE ENCODER IS HAND-WRITTEN. The spec fixes the byte layout, and the three
worked examples in `specs/extensions/builder-code.md` are exact hex strings.
A dependency that encodes CBOR "acceptably" but not *canonically* would
produce a suffix no indexer agrees with, and we would never notice: the
facilitator would still settle and the payment would still succeed. So the
encoder is 40 lines that we test byte-for-byte against the spec's examples,
rather than a library whose output we would have to take on faith.

Source of truth: x402-foundation/x402 `specs/extensions/builder-code.md`
(ERC-8021 Schema 2). The `r` field is unsupported, `m` is facilitator-only.
"""

from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional

#: Where our app code is configured. Empty (or unset) means we declare no
#: `builder-code` extension at all, which is the historic, unattributed
#: behaviour — see `challenge_extension`.
BUILDER_CODE_ENV = "X402_BUILDER_CODE"

_SCHEMA_URL = "https://json-schema.org/draft/2020-12/schema"

#: ERC-8021 end-of-calldata marker: `8021` repeated eight times.
ERC_MARKER = bytes.fromhex("8021" * 8)
#: ERC-8021 Schema 2 is the CBOR-encoded schema. Schema 1 (the `0x01` byte
#: form in Base's own docs) is a different, comma-separated layout, and the
#: x402 extension deliberately does not use it.
SCHEMA_ID = 2

#: `specs/extensions/builder-code.md` "Builder Code Format". Base-issued codes
#: (`bc_px0p0he7`) satisfy this, and so do the spec's own `my_app` examples.
CODE_RE = re.compile(r"^[a-z0-9_]{1,32}$")

#: Per-party reservations, so one participant cannot crowd another out. The
#: total is 11; the server's own budget is what a route may declare.
MAX_CLIENT_SERVICE_CODES = 5
MAX_SERVER_SERVICE_CODES = 5
MAX_FACILITATOR_SERVICE_CODES = 1
MAX_SERVICE_CODES = 11

#: The reason the resource server must reject a payment, verbatim from the
#: spec's "App Code Echo Validation".
ECHO_MISMATCH = "extension_echo_mismatch"

#: Top-level map order is fixed by the spec (`a`, `w`, `s`, `m`) and is NOT
#: bytewise order — the worked examples encode `{"a","w"}` as `a2 6161.. 6177..`
#: whereas a bytewise sort would put `m` (616d) before `s` (6173) before `w`.
_FIELD_ORDER = ("a", "w", "s", "m")


def app_code() -> str:
    """The code we declare as `a`, or `""` when attribution is switched off."""
    return (os.getenv(BUILDER_CODE_ENV) or "").strip()


def is_valid_code(code: Any) -> bool:
    """True when `code` matches the extension's `^[a-z0-9_]{1,32}$` rule."""
    return isinstance(code, str) and bool(CODE_RE.match(code))


# ── canonical CBOR (the subset the extension can emit) ──────────────────────


def _head(major: int, value: int) -> bytes:
    """A CBOR head in shortest form (RFC 8949 §4.2.1)."""
    if value < 24:
        return bytes([(major << 5) | value])
    if value < 0x100:
        return bytes([(major << 5) | 24, value])
    if value < 0x10000:
        return bytes([(major << 5) | 25]) + value.to_bytes(2, "big")
    if value < 0x100000000:
        return bytes([(major << 5) | 26]) + value.to_bytes(4, "big")
    return bytes([(major << 5) | 27]) + value.to_bytes(8, "big")


def _cbor(value: Any, sort_keys: bool = True) -> bytes:
    """Canonical CBOR for the value types the extension permits.

    Permitted by the spec: text strings, unsigned integers, arrays, and maps
    with text keys. Negative integers, floats, tags, byte strings and
    indefinite-length items are explicitly forbidden, so they raise here
    rather than reaching a facilitator that would reject the suffix.

    `sort_keys=False` is used for the TOP-LEVEL map only. The spec fixes that
    order as `a`, `w`, `s`, `m` — which is not bytewise order (`m` = `616d`
    sorts before `w` = `6177`), and the third worked example encodes `a`, `w`,
    `m` precisely that way. Every map nested inside `m` is still sorted,
    because there the RFC 8949 §4.2.1 rule does apply.
    """
    if isinstance(value, bool):
        # bool is an int subclass; the spec has no boolean field, and
        # encoding True as 1 would be a silent lie.
        raise TypeError("boolean is not a permitted builder-code value")
    if isinstance(value, int):
        if value < 0:
            raise TypeError("negative integers are not permitted")
        return _head(0, value)
    if isinstance(value, str):
        raw = value.encode("utf-8")
        return _head(3, len(raw)) + raw
    if isinstance(value, (list, tuple)):
        return _head(4, len(value)) + b"".join(_cbor(v) for v in value)
    if isinstance(value, dict):
        pairs = [(_cbor(k), _cbor(v)) for k, v in value.items()]
        if sort_keys:
            # "map keys sorted bytewise by their encoded form".
            pairs.sort(key=lambda kv: kv[0])
        return _head(5, len(pairs)) + b"".join(k + v for k, v in pairs)
    raise TypeError(f"unsupported builder-code value: {type(value).__name__}")


def encode_suffix(fields: Dict[str, Any]) -> str:
    """The ERC-8021 Schema 2 suffix for `fields`, as lowercase hex.

    Returns `""` when nothing is present: the spec emits a suffix only when at
    least one of `a`, `w`, `s`, `m` is set, so an empty dict is not a suffix.
    Raises `ValueError` if the CBOR would not fit the 2-byte length prefix —
    the spec requires encoders to fail rather than truncate.
    """
    present = {k: v for k, v in fields.items() if v not in (None, "", [], {})}
    if not present:
        return ""
    ordered = {k: present[k] for k in _FIELD_ORDER if k in present}
    unknown = set(present) - set(_FIELD_ORDER)
    if unknown:
        raise ValueError(f"unknown builder-code fields: {sorted(unknown)}")
    body = _cbor(ordered, sort_keys=False)
    if len(body) > 0xFFFF:
        raise ValueError(
            f"builder-code CBOR is {len(body)} bytes; the 2-byte length "
            f"prefix caps it at 65535"
        )
    return (body + len(body).to_bytes(2, "big") + bytes([SCHEMA_ID])
            + ERC_MARKER).hex()


def _read_head(buf: bytes, pos: int):
    if pos >= len(buf):
        raise ValueError("truncated CBOR head")
    initial = buf[pos]
    major, info = initial >> 5, initial & 0x1F
    pos += 1
    if info < 24:
        return major, info, pos
    sizes = {24: 1, 25: 2, 26: 4, 27: 8}
    if info not in sizes:
        raise ValueError(f"indefinite-length or reserved CBOR head 0x{initial:02x}")
    n = sizes[info]
    if pos + n > len(buf):
        raise ValueError("truncated CBOR argument")
    return major, int.from_bytes(buf[pos:pos + n], "big"), pos + n


def _decode(buf: bytes, pos: int):
    major, value, pos = _read_head(buf, pos)
    if major == 0:
        return value, pos
    if major == 3:
        if pos + value > len(buf):
            raise ValueError("truncated CBOR text")
        return buf[pos:pos + value].decode("utf-8"), pos + value
    if major == 4:
        out: List[Any] = []
        for _ in range(value):
            item, pos = _decode(buf, pos)
            out.append(item)
        return out, pos
    if major == 5:
        out_map: Dict[Any, Any] = {}
        for _ in range(value):
            key, pos = _decode(buf, pos)
            item, pos = _decode(buf, pos)
            out_map[key] = item
        return out_map, pos
    raise ValueError(f"unsupported CBOR major type {major}")


def decode_suffix(calldata_hex: str) -> Optional[Dict[str, Any]]:
    """The attribution map carried by `calldata_hex`, or None if it carries none.

    This is the parser from the spec's "Parsing" section, and it is the tool
    that lets us check a settlement for ourselves instead of trusting that the
    facilitator appended what we asked for. A transaction with no marker (the
    overwhelming majority on Base) returns None, which is an absence and not an
    error. Malformed bytes that *claim* to be a suffix raise, because that is a
    finding.
    """
    raw = (calldata_hex or "").strip()
    if raw.startswith(("0x", "0X")):
        raw = raw[2:]
    try:
        buf = bytes.fromhex(raw)
    except ValueError as exc:
        raise ValueError(f"calldata is not hex: {exc}") from exc
    if not buf.endswith(ERC_MARKER):
        return None
    pos = len(buf) - len(ERC_MARKER)
    if pos < 3:
        raise ValueError("suffix marker present but the header is truncated")
    if buf[pos - 1] != SCHEMA_ID:
        raise ValueError(
            f"ERC-8021 marker carries schema {buf[pos - 1]}, not "
            f"{SCHEMA_ID} — this is not a builder-code suffix"
        )
    cbor_len = int.from_bytes(buf[pos - 3:pos - 1], "big")
    start = pos - 3 - cbor_len
    if start < 0:
        raise ValueError(
            f"suffix declares {cbor_len} CBOR bytes but only {pos - 3} precede "
            f"the header"
        )
    data = buf[start:pos - 3]
    decoded, end = _decode(data, 0)
    if end != len(data):
        raise ValueError(
            f"{len(data) - end} trailing bytes after the CBOR map"
        )
    if not isinstance(decoded, dict):
        raise ValueError("builder-code CBOR did not decode to a map")
    return decoded


# ── the extension as it appears in PaymentRequired / PaymentPayload ─────────


def schema() -> Dict[str, Any]:
    """The `builder-code` JSON Schema, verbatim from the spec."""
    code_prop = {
        "type": "string",
        "pattern": "^[a-z0-9_]{1,32}$",
    }
    return {
        "$schema": _SCHEMA_URL,
        "type": "object",
        "properties": {
            "a": dict(code_prop, description="App builder code"),
            "w": dict(code_prop, description="Wallet builder code"),
            "s": {
                "type": "array",
                "items": dict(code_prop),
                "description": "Service builder codes",
            },
        },
        "additionalProperties": False,
    }


def challenge_extension(code: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """The `extensions["builder-code"]` block for our 402, or None.

    None — meaning the key is not added at all — whenever no valid code is
    configured. That is deliberate: declaring a malformed code would have a
    facilitator reject the suffix (or, worse, attribute our payments to
    somebody else's code), and declaring an empty one would put a key in every
    challenge that says nothing.
    """
    code = app_code() if code is None else code.strip()
    if not is_valid_code(code):
        return None
    return {"info": {"a": code}, "schema": schema()}


def echoed_app_code(extension: Any) -> Optional[str]:
    """The app code a payment payload declares, from either documented shape.

    WHY BOTH. The spec's `PaymentPayload` section shows a FLAT object —

        {"extensions": {"builder-code": {"a": "my_app", "s": "my_client"}}}

    — while the reference facilitator reads the SAME `info` wrapper that
    `PaymentRequired` uses (`builder-code/facilitator.ts`,
    `extractClientExtension`: `extensions?.["builder-code"]?.info`).
    Measured on chain 29.11.2026 with two controlled payments to our own
    receiver: a flat echo settled and produced a suffix of `{"w": "cdp_facil1"}`
    with **no `a` at all**, and the `info` form produced
    `{"a": "bc_jgmqvzhk", "w": "cdp_facil1"}`. A spec-conformant client is
    therefore attributed to nobody, silently.

    We read both, because the echo gate has to compare whatever actually
    arrives — and a gate that only understands the shape nobody sends is not a
    gate.
    """
    if not isinstance(extension, dict):
        return None
    info = extension.get("info")
    if isinstance(info, dict) and isinstance(info.get("a"), str):
        return info["a"]
    if isinstance(extension.get("a"), str):
        return extension["a"]
    return None


def validate_echo(required_a: Optional[str], payload_a: Any) -> Optional[str]:
    """`ECHO_MISMATCH` when a client's echoed app code is not ours, else None.

    The resource server is the authority for `a` — not the facilitator. A
    payload that names an app code we did not declare must be rejected before
    verification, even when we declared nothing (the spec is explicit that a
    client MUST NOT set `a` when the server did not advertise the extension).
    """
    if payload_a is None or payload_a == "":
        return None
    if not isinstance(payload_a, str) or payload_a != (required_a or ""):
        return ECHO_MISMATCH
    return None


def service_codes(payload_s: Any, required_s: Any = None) -> List[str]:
    """Client + server service codes, deduped, in the spec's concatenation order.

    The resource server MUST reject a payload whose echoed `s` exceeds the
    combined client+server budget, so the caller gets the list and the count
    to check. Scalars and arrays are accepted on either side: "a scalar on one
    side merges as a single-element array against an array on the other".
    """
    def _as_list(value: Any) -> List[str]:
        if value is None or value == "":
            return []
        if isinstance(value, str):
            return [value]
        if isinstance(value, (list, tuple)):
            return [v for v in value if isinstance(v, str)]
        return []

    out: List[str] = []
    for code in _as_list(payload_s) + _as_list(required_s):
        if code not in out:
            out.append(code)
    return out
