# -*- coding: utf-8 -*-
"""A scanner whose job is to prove a negative must never report a refusal as one.

On 29.11.2026 this repository's own `scripts/recent_receiver_transfers.py`
reported **0 USDC transfers in seven days** into the receiver, and the zero was
wrong in the way that matters: a public Base node had refused the 3,000,000-block
range with `{"error": {"code": -32701, "message": "exceed maximum block range"}}`,
which is a perfectly good HTTP 200 and not an exception. The script read it as
`.get("result") or []` and printed an empty window.

An RPC refusal and an absence of transfers are different findings. The first is a
hole in the measurement; the second is a measurement. These tests pin the
distinction, because the script is used to check whether a paid route was ever
paid, and "nobody paid" is exactly the claim that must not be produced by a
broken scanner.
"""
import importlib
import json
import urllib.error


def _module():
    return importlib.import_module("scripts.recent_receiver_transfers")


class _Response:
    """Stand-in for `urlopen`'s context manager around a JSON body."""

    def __init__(self, payload):
        self._body = json.dumps(payload).encode()

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_a_json_rpc_error_is_a_refusal_not_an_empty_result(monkeypatch):
    """The defect, pinned: every endpoint refusing must raise, never return []."""
    mod = _module()

    def refuse(*_args, **_kwargs):
        return _Response({"jsonrpc": "2.0", "id": 1,
                          "error": {"code": -32701,
                                    "message": "exceed maximum block range: 50000"}})

    monkeypatch.setattr(mod.urllib.request, "urlopen", refuse)
    try:
        mod.rpc("eth_getLogs", [{}])
    except SystemExit as exc:
        assert "refusing" in str(exc), exc
    else:
        raise AssertionError(
            "a refused range was returned as a successful empty scan — this is "
            "the 29.11 bug, and it reported '0 transfers' over seven days")


def test_it_falls_through_to_an_endpoint_that_answers(monkeypatch):
    """One node refusing is not the network refusing: try the next one."""
    mod = _module()
    seen = []

    def mixed(url, *_args, **_kwargs):
        seen.append(url)
        if len(seen) == 1:
            return _Response({"error": {"code": -32701, "message": "too wide"}})
        return _Response({"result": [{"ok": True}]})

    monkeypatch.setattr(mod.urllib.request, "urlopen", mixed)
    assert mod.rpc("eth_getLogs", [{}]) == [{"ok": True}]
    assert len(seen) == 2, "it must not stop at the endpoint that refused"


def test_a_network_exception_also_falls_through(monkeypatch):
    """A dead endpoint raises rather than replying; that must not end the scan."""
    mod = _module()
    seen = []

    def flaky(url, *_args, **_kwargs):
        seen.append(url)
        if len(seen) == 1:
            raise urllib.error.URLError("name resolution failed")
        return _Response({"result": "0x10"})

    monkeypatch.setattr(mod.urllib.request, "urlopen", flaky)
    assert mod.rpc("eth_blockNumber", []) == "0x10"


def test_the_scan_stays_inside_the_span_it_was_asked_for(monkeypatch):
    """A 100,000-block request must not quietly read 147,000 at 49,000 a chunk.

    The first chunked version stepped `range(head, head - span, -CHUNK)`, which
    overruns the span whenever it is not a multiple of the chunk size. It only
    ever over-reads, so it cannot invent a transfer — but a scan that reports a
    different window from the one it names is a scan nobody can cite.
    """
    mod = _module()
    ranges = []

    def fake_rpc(method, params):
        if method == "eth_blockNumber":
            return hex(1_000_000)
        if method == "eth_getLogs":
            ranges.append((params[0]["fromBlock"], params[0]["toBlock"]))
            return []
        return {}

    monkeypatch.setattr(mod, "rpc", fake_rpc)
    monkeypatch.setattr(mod, "CHUNK", 49_000)
    found = mod.main(["100000"])

    assert found == []
    covered = [(int(lo, 16), int(hi, 16)) for lo, hi in ranges]
    low = min(lo for lo, _hi in covered)
    high = max(hi for _lo, hi in covered)
    assert (high - low) == 100_000, (
        "the scan read %d blocks for a 100000-block request" % (high - low))
