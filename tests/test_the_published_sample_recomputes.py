"""The digest published for a field sample must still be the digest of the file published with it.

WHY THIS GUARD EXISTS, and it is the same defect class as the export's own digest one level down. On
30.12.2026 `Ansinger` asked in `x402-foundation/x402#4367` for one response published exactly as served,
with its SHA-256, so a committed comparator could be run against bytes a buyer received rather than against
a description of them. The bytes went to `docs/FIELD_SAMPLE_VERIFY_SELLER.json` and the digest went into
the comment, the companion document and `docs/POSTED/README.md`.

*That digest is a promise to a stranger, and until this file existed nothing in this repository could tell
whether it was still true.* A re-serialised JSON, a normalised line ending, or an edit tool that "tidies"
the file would leave three documents quoting a hash that no longer matches the pinned artifact — and the
failure would surface in someone else's comparator run, as our error read by them. **A published digest with
no guard is a claim that stops being checked the moment it is made.**

These tests recompute it from the bytes on disk and compare against every place the value is written down,
so the check is that the documents and the artifact agree rather than that each is internally consistent.
"""
from __future__ import annotations

import hashlib
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent

SAMPLE = ROOT / "docs" / "FIELD_SAMPLE_VERIFY_SELLER.json"
COMPANION = ROOT / "docs" / "FIELD_SAMPLE_VERIFY_SELLER.md"
COMMENT = ROOT / "docs" / "POSTED" / "reply_ansinger_sample_4367.md"
INDEX = ROOT / "docs" / "POSTED" / "README.md"

# Typed once, as the value the posted comment carries. The direction matters: this test does not define the
# digest, it checks that the artifact still hashes to the one a stranger was told to expect.
PUBLISHED_SHA256 = "af5845c035fa2c315515ecee9fb8a361650c0e1619019696731a6bb3f10ceeb2"
PUBLISHED_BYTES = 6252


def _digest() -> str:
    return hashlib.sha256(SAMPLE.read_bytes()).hexdigest()


def test_the_pinned_file_still_hashes_to_the_published_digest():
    assert SAMPLE.is_file(), "the pinned sample is missing, so the published digest has nothing behind it"
    assert _digest() == PUBLISHED_SHA256


def test_the_pinned_file_is_the_size_that_was_published():
    # Bytes and digest are two statements about the same read; the comment published both.
    assert SAMPLE.stat().st_size == PUBLISHED_BYTES


def test_the_pinned_file_is_the_byte_sequence_that_was_served():
    # The two differences that would silently change the digest without changing a single value in the
    # document: CRLF from an editor, and a reader stripping the trailing newline before hashing.
    #
    # MEASURED, and it is the opposite of what "as served" suggests at first glance: the response body
    # itself ENDS WITH ONE LF. `scripts/field_sample_verify_seller.py` writes `response.body` verbatim, and
    # the last bytes of the pinned file are `}\n` — so the newline is part of what a buyer received and
    # removing it would break the digest. This test states that rather than assuming either way.
    raw = SAMPLE.read_bytes()
    assert b"\r" not in raw, "the pinned sample carries CR, so it is not the byte sequence that was served"
    assert raw.endswith(b"}\n"), (
        "the served body ends with `}\\n`; a trimmed or re-terminated file no longer matches the published "
        "digest"
    )
    assert not raw.endswith(b"}\n\n"), "a second trailing newline was added, which changes the digest"


def test_every_document_that_quotes_the_digest_quotes_this_one():
    # Three places promised a stranger the same value. If one of them drifts, a reader who takes that one
    # gets a mismatch and reports it as our response being wrong — which is why all three are read here
    # rather than the artifact alone being checked.
    for path in (COMPANION, COMMENT, INDEX):
        assert path.is_file(), f"{path.name} is quoted as carrying the digest and is missing"
        assert PUBLISHED_SHA256 in path.read_text(encoding="utf-8"), (
            f"{path.name} quotes a digest that is not the digest of the pinned sample"
        )
