"""The answer carries a digest, and the sentence that makes the digest checkable.

Romans Sereda, AI Lounge, 26.12.2026: *"I'd want a digest in every answer and the transactions only on
request. The digest is one short line, so the response stays small. An agent that doubts the number
asks for the rows, hashes them and compares. **The order and format of the rows would have to be
written down first. Otherwise two honest sides get two different hashes.**"*

**The second sentence is the one that makes the first work**, and it is why `digest_algorithm` travels
in the same payload as the digest rather than in a footnote elsewhere. *A digest without its
canonicalisation is a number two honest people will disagree about, and the disagreement reads as
dishonesty.*

*And this closes the gap admitted in the thread two days earlier: we were auditable but not
self-auditing, because checking us required an RPC and there was no digest of the rows.* **The digest
does not remove the RPC -- it removes the need to trust us while using one.**
"""

from __future__ import annotations

import json

from services.seller_audit import DIGEST_ALGORITHM, build_audit

ROWS = [
    {"payer": "0xbb", "amount_usdc": 0.003, "block_number": 52907878, "tx_hash": "0xaa"},
    {"payer": "0xaa", "amount_usdc": 0.005, "block_number": 52907879, "tx_hash": "0xbb"},
]


def _audit(rows):
    # THE RECEIVER IS SPELLED IN ITS CANONICAL EIP-55 FORM, capitals and all. *This file first carried
    # `...D2BAe94...` where the canonical address is `...D2baE94...` -- three characters of case -- and
    # `test_every_published_address_is_checksummed.py` caught it on CI and not locally, because the
    # file was still untracked when the suite ran here.* **The same trap as the Cyrillic homoglyph that
    # reached a commit in December: a character that looks right and is not.**
    return build_audit(rows, {"complete": True},
                       receiver="0xB4FcF8ef52b5DC275924AeD2baE94FE6cb7fC844", days=7)


def test_the_digest_does_not_depend_on_the_order_the_rows_arrived_in():
    """THE PROPERTY HE NAMED, and the one that decides whether two honest sides agree.

    *The chain does not promise to return transfers in any particular order, and two callers reading
    the same range will not necessarily receive them in the same one.* **So the digest is over a
    SORTED canonical form, and reversing the input must not move it.**
    """
    forward = _audit(ROWS)["reference_digest"]
    backward = _audit(list(reversed(ROWS)))["reference_digest"]
    assert forward == backward, (
        "the digest moved when the rows were reordered, so two honest sides would compute two "
        "different hashes for the same block range")
    assert forward.startswith("sha256:")


def test_a_changed_row_changes_the_digest():
    """A DIGEST THAT DOES NOT MOVE IS A DIGEST THAT PROVES NOTHING.

    *The point of the field is that it changes when the thing it describes changes* -- so a re-run can
    prove it counted the same rows, and a disagreement can be located rather than argued about.
    """
    base = _audit(ROWS)["reference_digest"]
    assert _audit(ROWS[:1])["reference_digest"] != base
    changed = [dict(ROWS[0], amount_usdc=0.004), ROWS[1]]
    assert _audit(changed)["reference_digest"] != base
    renamed = [dict(ROWS[0], payer="0xcc"), ROWS[1]]
    assert _audit(renamed)["reference_digest"] != base


def test_the_canonicalisation_travels_with_the_digest():
    """A DIGEST WITHOUT ITS FORMULA IS AN ASSERTION WITH A HASH ON IT.

    *The sentence has to say what was hashed, in what order, with which separators, and what is NOT in
    the payload* -- because a caller who assumes the rows are included will look for them and conclude
    we are hiding something.
    """
    payload = _audit(ROWS)
    assert payload["digest_algorithm"] == DIGEST_ALGORITHM
    for needed in ("sha256", "sorted", "separators", "NOT in the response", "recomputes it"):
        assert needed in payload["digest_algorithm"], needed


def test_an_empty_result_still_carries_a_digest():
    """*"NOTHING WAS COUNTED" IS A CLAIM LIKE ANY OTHER.*

    **A clean read that found no transfers is exactly the answer a buyer most wants to check**, because
    it is the one a seller has the strongest motive to fake. *So it gets a digest too, rather than a
    null that reads as "we did not look".*
    """
    payload = _audit([])
    assert payload["transfers_counted"] == 0
    assert payload["reference_digest"].startswith("sha256:")
    assert payload["reference_digest"] != _audit(ROWS)["reference_digest"]


def test_the_digest_is_reproducible_by_a_stranger_from_the_formula_alone():
    """THE WHOLE POINT, EXECUTED RATHER THAN DESCRIBED.

    *This test recomputes the digest from the published sentence and the rows, the way a third party
    would.* **If the formula and the code ever drift, this is what fails** -- and it fails on the side
    that matters, because a stranger following our own instructions would otherwise get a different
    number and conclude we lied.
    """
    canonical = json.dumps(
        sorted(({"payer": str(t.get("payer") or ""),
                 "amount_usdc": str(t.get("amount_usdc") or ""),
                 "block_number": str(t.get("block_number") or ""),
                 "tx_hash": str(t.get("tx_hash") or "")}
                for t in ROWS),
               key=lambda r: (int(r["block_number"] or 0), r["tx_hash"], r["payer"])),
        sort_keys=True, separators=(",", ":"))
    import hashlib

    expected = "sha256:" + hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    assert _audit(ROWS)["reference_digest"] == expected
