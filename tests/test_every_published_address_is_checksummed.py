# -*- coding: utf-8 -*-
"""No hand-written receiver can reach a buyer, or the record, with a wrong checksum.

WHY THIS FILE EXISTS, AND WHY IT IS THE SECOND ATTEMPT. On an earlier date `HANDOVER.md`
carried the receiver with an uppercase `B` at position 26 — the wrong EIP-55 checksum —
while twenty-five other files had it right. That session found it, fixed it, and wrote:

    "Both are fixed, and the whole repository now holds zero occurrences of the wrong
     spelling — verified by walking every text file rather than by trusting the two edits.
     ... I wrote the address by hand in two sections instead of reading it from the one
     place it lives."

**It came back.** On 07.12.2026 the wrong form was in two test fixtures, and the author of
this file reported it to the owner as a *production* defect before checking the live value —
which was, and had always been, correct. So the earlier verification was a **snapshot of a
tree**, and a snapshot does not survive new writing. **This is the guard that does**, and it
checks two different things because they fail differently:

  * **the buyer-facing surface** — the live 402 and every discovery document. A wrong
    checksum here makes a strict wallet refuse to sign, silently, which is what the
    September sale died of. That is money.
  * **the written record** — the tree. A wrong checksum here is a trap for the next reader
    who copies the value onward, which is exactly how it spread the first time.

The two are tested separately so that a network failure cannot silently disable the tree
check, and so a documented quotation of the mistake is not "fixed" into a lie.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

ADDRESS_RE = re.compile(r"0x[0-9a-fA-F]{40}")
BASE = "https://kristo-intelligence-api.onrender.com"
UA = "Mozilla/5.0 (compatible; kristo-intelligence/1.0)"

#: The receiver, read from the one place it lives rather than typed here. **This line is the
#: whole point of the file**: if this file hand-wrote the address it would be the third
#: place to get it wrong.
#:
#: `config.BOUND_BASE_FEE_RECEIVER` is already passed through `config._checksum()`, and the
#: comment beside it says why: *"EIP-55 canonical form: every consumer (402 header, body
#: mirrors, manifests, tests) inherits ONE spelling from here."* **The codebase knew. The
#: tests that hand-wrote the address did not read it.**
def _receiver() -> str:
    import config
    value = (getattr(config, "BOUND_BASE_FEE_RECEIVER", None)
             or os.getenv("BASE_FEE_RECEIVER"))
    assert value, "the receiver is not configured — this test cannot check anything"
    return value


def _keccak(data: bytes) -> bytes:
    from web3 import Web3
    return Web3.keccak(data)


def is_valid_eip55(address: str) -> bool:
    """EIP-55. All-one-case is valid; mixed case must match the hash.

    The first version of this helper rejected all-lowercase addresses and reported sixteen
    invented findings on `/api/dashboard/data`. **A checker that cannot say NO proves
    nothing; one that says NO too often discredits the next real finding.**
    """
    body = address[2:]
    letters = [c for c in body if c in "abcdefABCDEF"]
    if not letters:
        return True
    if all(c.islower() for c in letters) or all(c.isupper() for c in letters):
        return True
    digest = _keccak(body.lower().encode("ascii")).hex()
    for i, ch in enumerate(body):
        if ch not in "abcdefABCDEF":
            continue
        if int(digest[i], 16) >= 8:
            if ch != ch.upper():
                return False
        elif ch != ch.lower():
            return False
    return True


def test_the_checker_can_say_no():
    """Calibrated against a value known to be wrong, or the checks below are vacuous.

    **The wrong value is BUILT, not written.** The first version of this test typed the bad
    address as a literal — and the tree check below flagged this very file for containing it.
    A guard that cannot hold its own calibration fixture without failing is a guard that
    teaches its reader to allowlist things. Flipping one character's case produces exactly
    the defect — a mixed-case address whose checksum does not match — with no literal to
    flag.
    """
    right = _canonical(_receiver())
    assert is_valid_eip55(right)
    assert is_valid_eip55(right.lower()), "all-lowercase is valid under EIP-55"

    # Uppercase a letter at position 26 — the position the earlier mistake was made at. The
    # canonical form has a lowercase letter there, and a mixed-case address must match the
    # hash, so flipping it is invalid by construction.
    assert right[26].islower(), (
        "position 26 of the canonical receiver is not a lowercase letter, so this "
        "calibration no longer builds a wrong checksum — pick another position")
    wrong = right[:26] + right[26].upper() + right[27:]
    assert not is_valid_eip55(wrong), "the checker cannot detect the mistake it exists for"

    assert not is_valid_eip55("0xd4cdA900839C0FED4374EE37EA0DBE8e4c6fd08f"), (
        "the retired receiver that cost the September sale must still read as invalid")


def test_the_configured_receiver_is_canonical():
    """The value that reaches buyers, checked against the EIP-55 rule."""
    receiver = _receiver()
    assert is_valid_eip55(receiver), (
        "the configured receiver %r is not a valid EIP-55 address; a strict wallet refuses "
        "to sign it and the refusal is silent" % receiver)
    assert receiver == _canonical(receiver), (
        "the configured receiver is valid but not the canonical spelling — write the "
        "canonical form so the next reader copies the right one")


def _canonical(address: str) -> str:
    from eth_utils import to_checksum_address
    return to_checksum_address(address.lower())


#: THE LIVE CHECKS DO NOT RUN PER COMMIT, AND THE FIRST VERSION OF THIS FILE HAD THEM DO
#: EXACTLY THAT. Eight routes plus six documents, on every push, from CI — against the
#: production service, which records every request in its own ledger. **A test suite that
#: writes to the data it is testing is not a test suite**, and the burst is indistinguishable
#: from a small crawler in the numbers we publish. It also made the suite depend on the
#: network, which is how a checksum guard comes to fail for a reason that has nothing to do
#: with a checksum.
#:
#: So the live surface is checked **once a day**, by the scheduled job that already exists for
#: dated claims, with `KRISTO_LIVE_ADDRESS_CHECK=1`. The tree check below is offline and runs
#: on every commit, because that is where the mistake actually reappeared.
LIVE = os.getenv("KRISTO_LIVE_ADDRESS_CHECK") == "1"

requires_live = pytest.mark.skipif(
    not LIVE,
    reason="the live address check runs in the daily job (KRISTO_LIVE_ADDRESS_CHECK=1), not "
           "on every commit — it must not write to the production ledger 14 times a push")


def _fetch(path):
    request = urllib.request.Request(BASE + path)
    request.add_header("User-Agent", UA)
    request.add_header("Accept", "*/*")
    with urllib.request.urlopen(request, timeout=45) as response:
        return response.read().decode("utf-8", "replace")


@requires_live
@pytest.mark.parametrize("path", [
    "/api/v1/signal", "/api/v1/whaleflow", "/api/arb/opportunities", "/api/bot-status",
    "/api/sales", "/api/stats", "/api/v1/verify-seller", "/api/v1/demand-census",
])
def test_the_live_402_serves_a_valid_checksum(path):
    """The address a buyer's wallet actually validates before signing."""
    try:
        body = _fetch(path)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")
    except Exception as exc:                                       # noqa: BLE001
        pytest.skip("the live service is unreachable (%s) — this is a network skip, not a "
                    "pass" % type(exc).__name__)
    parsed = json.loads(body)
    accepts = parsed.get("accepts") or parsed.get("x402_accepts") or []
    assert accepts, "%s served no accepts block" % path
    for field in ("payTo", "asset"):
        value = str(accepts[0].get(field))
        assert is_valid_eip55(value), (
            "%s serves %s=%r with an invalid EIP-55 checksum" % (path, field, value))


@requires_live
@pytest.mark.parametrize("path", [
    "/openapi.json", "/.well-known/x402", "/.well-known/x402.json",
    "/.well-known/agent-card.json", "/api/mcp/manifest", "/llms.txt",
])
def test_every_address_in_the_discovery_documents_is_valid(path):
    """A registry reads these, and an agent copies the address out of them."""
    try:
        body = _fetch(path)
    except Exception as exc:                                       # noqa: BLE001
        pytest.skip("the live service is unreachable (%s)" % type(exc).__name__)
    bad = [a for a in ADDRESS_RE.findall(body) if not is_valid_eip55(a)]
    assert not bad, "%s publishes invalid EIP-55 addresses: %s" % (path, bad)


#: Files allowed to contain the wrong spelling, each for a written reason. **The rule is
#: `.gitleaks.toml`'s: allowlist the VALUE in a named place with a reason, never a whole
#: directory, and never the rule.**
DOCUMENTED_QUOTATIONS = {
    "HANDOVER.md":
        "the section that documents this very mistake quotes the wrong form as its "
        "evidence; correcting it there would destroy the evidence and the lesson",
    "docs/NEXT_ACTIONS.md":
        "the summary row quotes the query that was sent with the wrong case, which is part "
        "of why that query returned zero rows",
}


def test_no_tracked_file_carries_the_receiver_with_a_wrong_checksum():
    """THE ONE THAT WAS MISSING. A snapshot of the tree did not survive new writing."""
    receiver = _receiver()
    canonical = _canonical(receiver)
    lower = receiver.lower()

    files = subprocess.run(["git", "ls-files"], cwd=REPO, capture_output=True,
                           text=True, timeout=120).stdout.split()
    offenders = []
    for relative in files:
        if os.path.splitext(relative)[1].lower() in (
                ".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico", ".woff", ".woff2",
                ".ttf", ".pdf", ".zip", ".gz", ".db", ".sqlite"):
            continue
        try:
            with open(os.path.join(REPO, relative), encoding="utf-8") as handle:
                text = handle.read()
        except (UnicodeDecodeError, OSError):
            continue
        if lower not in text.lower():
            continue
        for found in re.findall(r"0x[0-9a-fA-F]{40}", text):
            if found.lower() != lower:
                continue
            if found in (canonical, lower, lower.upper()):
                continue
            if relative in DOCUMENTED_QUOTATIONS:
                continue
            offenders.append((relative, found))

    assert not offenders, (
        "these files spell the receiver with a wrong EIP-55 checksum — write it in the "
        "canonical form, or read it from config instead of typing it:\n  "
        + "\n  ".join("%s: %s" % pair for pair in offenders))


def test_the_allowlist_has_not_gone_stale():
    """An allowlist entry for a file that no longer quotes the mistake hides a real one."""
    receiver = _receiver()
    canonical = _canonical(receiver)
    for relative, reason in DOCUMENTED_QUOTATIONS.items():
        assert reason.strip(), "%s is allowlisted with no reason" % relative
        with open(os.path.join(REPO, relative), encoding="utf-8") as handle:
            text = handle.read()
        wrong = [a for a in re.findall(r"0x[0-9a-fA-F]{40}", text)
                 if a.lower() == receiver.lower() and a not in (canonical, receiver.lower())]
        assert wrong, (
            "%s is allowlisted for quoting the wrong checksum but no longer does — remove "
            "the allowlist entry" % relative)
