"""The fields the secret scanner reads as credentials, pinned so they stay readable.

WHY THIS EXISTS, and it is a real failure from 17.12.2026: the working-tree secret
scan failed on `0b22cdd` with two `generic-api-key` findings in a committed raw
evidence dump. Both were the key name `token_address` holding a PUBLIC Solana token
contract address, copied out of a third party's own payment-envelope example.

Nothing was leaked and the scan was right to fire. A rule that cannot tell a token
address from an API key is a rule that will fire again, and the two possible
responses are both wrong on their own:

* turn the rule off, and the scan stops seeing actual keys;
* delete every file containing the word, and evidence goes with it.

So the rule kept and the practice named: a raw dump of somebody else's payment
envelopes is not evidence this repository needs to hold, because the probe that
produced it prints to stdout and re-runs unchanged. What must not happen next is
that a future session "fixes" the scan by renaming the field or excluding the path
without saying why.

MEASURED, this file only asserts two things:
  1. the probe scripts write no evidence files into the tree;
  2. the term `token_address` is not reintroduced as a bare field name holding a
     long opaque string.
"""

from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")

# A base58 Solana-style address, 32-44 chars, or a 40-char hex address: the shapes
# gitleaks' generic rule cannot separate from a key.
OPAQUE = re.compile(r"\"(?:token_address|token|mint)\"\s*:\s*\"([A-Za-z0-9]{32,44})\"")

# Probe scripts are read-only observers; an evidence dump in the tree is the thing
# that failed, and the fix was to delete it rather than to teach the scanner about it.
DUMP_SUFFIXES = (".json", ".html", ".har", ".log")


def test_no_probe_writes_a_raw_dump_into_the_tree():
    offenders = []
    for name in sorted(os.listdir(SCRIPTS)):
        if not name.endswith(DUMP_SUFFIXES):
            continue
        if not name.startswith(("_buyer", "_competitor", "_probe", "_trust", "_ours")):
            continue
        offenders.append(name)
    assert not offenders, (
        "a raw probe dump is committed again: %s. The scan reads an opaque value "
        "under a token-ish key as a credential, and the answer is not to rename the "
        "field: quote what you need in the report and leave the dump out of the tree."
        % ", ".join(offenders))


def test_a_public_token_address_is_never_stored_as_a_bare_field():
    hits = []
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in {".git", "node_modules", "__pycache__",
                                                ".venv", "venv"}]
        for name in files:
            if not name.endswith((".py", ".json", ".md")):
                continue
            path = os.path.join(root, name)
            try:
                with open(path, encoding="utf-8") as handle:
                    text = handle.read()
            except (OSError, UnicodeDecodeError):
                continue
            for m in OPAQUE.finditer(text):
                rel = os.path.relpath(path, ROOT).replace("\\", "/")
                # The registry legitimately holds checksummed contract addresses, and
                # so does the tokenized-equity data file; both are 0x-prefixed hex,
                # which this pattern deliberately does not match (no 0x in the class).
                hits.append("%s: %s" % (rel, m.group(1)[:8] + "..."))
    assert not hits, (
        "an opaque value sits under a token-ish key: %s. If it is a public contract "
        "address it is still what the scanner fires on; put a truncated form in prose "
        "instead of a full value in a field." % "; ".join(hits[:5]))
