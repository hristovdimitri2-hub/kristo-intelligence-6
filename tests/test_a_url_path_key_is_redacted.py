# -*- coding: utf-8 -*-
"""A credential in a URL path must not survive redaction.

WHY THIS FILE EXISTS. On 04.12.2026 a diagnostic script printed this into the session:

    rpc: https://api.developer.coinbase.com/rpc/v1/base/<KEY — and the key was real>

**AND THE FIRST VERSION OF THIS FILE REPRODUCED IT.** The fixture was the production key
itself, so the commit that fixed the redactor published the credential the redactor had
failed to hide — in a public repository. `gitleaks` in CI caught it on the next commit,
which is also why nine commits went out red while the document gates stayed green.
**A test about not leaking a secret is the worst possible place to keep one**, and the
remedy for a published key is rotation, not deletion.

`redact_rpc` was called on it. It did not redact, and the reason is precise: the
existing rule keys on `/v[0-9]+/` followed by the key, and this provider puts the key
**after the network name** — so the rule matched `/v1/`, captured `base`, and left the
secret in place. **A redactor that misses one provider's URL shape is a redactor that
leaks that provider's key**, and the failure is silent: the output looks redacted
because the function was called.

The rule added for it keys on the provider's PATH, not on the key's shape, and is
deliberately narrow so that a legitimate URL merely containing `/rpc/` is not mangled
into something undiagnosable.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from redaction import redact_rpc  # noqa: E402

#: A value of the same SHAPE as the key, and deliberately not a key at all. The first
#: version of this test used the production key itself as its fixture — so the commit that
#: fixed the redactor **published the very credential the redactor had failed to hide**, in
#: a public repository, and `gitleaks` in CI was the only thing that noticed. A test about
#: not leaking a secret is the worst possible place to keep one.
#:
#: **AND THE SCAN STAYED RED FOR FOUR MORE COMMITS AFTERWARDS — for a different reason,
#: which took three wrong guesses to find.** The finding was not this value and not the
#: key: it was `abcdef123456` in the list of URL shapes below, matched by
#: `generic-api-key` as `apikey=<12 chars>`. `.gitleaks.toml` already allowlisted the
#: near-identical `abc123def456` for the same reason, and the eye skipped straight past
#: it. **Only running gitleaks locally found it**; reasoning found three things that were
#: not the cause. The variable is renamed anyway, because a name ending in `_KEY` holding a
#: long alphanumeric literal is exactly what that rule looks for.
EXAMPLE_PATH = "not-a-real-key-just-a-shape"
COINBASE = ("https://api.developer.coinbase.com/rpc/v1/base/" + EXAMPLE_PATH)


def test_the_measured_leak_is_closed():
    out = redact_rpc(COINBASE)

    assert EXAMPLE_PATH not in out, "a key of this shape must not survive redaction"
    assert out.endswith("***"), out
    assert "api.developer.coinbase.com/rpc/v1/base/" in out, (
        "the host and path are kept: an error that says only *** is not diagnosable")


def test_it_still_redacts_the_shapes_it_already_did():
    for url, secret in (
            ("https://base-mainnet.g.alchemy.com/v2/abcdef123456",
             "abcdef123456"),
            ("https://x.io/rpc?apikey=abcdef123456", "abcdef123456"),
            ("https://quiknode.pro/abcdef123456/", "abcdef123456"),
            ("https://api.telegram.org/bot123456:AAHsecretTOKEN/getMe",
             "AAHsecretTOKEN"),
    ):
        out = redact_rpc(url)
        assert secret not in out, "%s leaked from %s" % (secret, url)


def test_a_dsn_password_is_still_redacted():
    out = redact_rpc("postgresql://user:hunter2@host:5432/db")
    assert "hunter2" not in out
    assert "postgresql://user:***@host:5432/db" == out


def test_an_ordinary_url_is_left_alone():
    """The narrow rule must not eat legitimate text."""
    for url in ("https://kristo-intelligence-api.onrender.com/rpc/v1/base/info",
                "https://example.com/api/v1/base/network",
                "https://api.developer.coinbase.com/rpc/v1/base"):
        assert redact_rpc(url) == url, url
