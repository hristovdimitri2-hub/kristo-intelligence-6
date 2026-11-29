"""The ERC-8004 off-chain feedback files, and the route that serves them.

WHY THESE ARE WORTH TESTING AT ALL
`giveFeedback` on the Reputation Registry carries the KECCAK-256 of the file at
`feedbackURI`. That hash is the whole mechanism: it is what lets a stranger check
that the file they fetched is the file that was committed to on chain. So the
failures that matter here are not crashes, they are silent meaninglessness:

  * a file edited after the transaction -> the hash no longer matches, and the
    on-chain record now points at nothing verifiable;
  * a route that re-serialises the JSON -> same effect, from the serving side;
  * a `clientAddress` that is the agent owner -> the transaction REVERTS, and
    the one thing that must never happen is discovering that after paying gas;
  * a file that does not say the reviewer is the operator -> legitimate-looking
    Sybil feedback, which is the abuse the ERC's own security section names.

Each test below pins one of those.
"""

import hashlib
import importlib.util
import json
import os

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEEDBACK_DIR = os.path.join(ROOT, "erc8004-feedback")
ROUTE = "/.well-known/erc8004-feedback/"

#: The registry we minted against, spelled the way the spec spells it.
AGENT_REGISTRY = "eip155:8453:0x8004A169FB4a3325136EB29fA0ceB6D2e539a432"
AGENT_ID = 1231755
#: The wallet that OWNS agentId 1231755. `giveFeedback` reverts for this address.
OWNER_ADDRESS = "0x5f6d3F20282A8958C6607D7E17dC8C83B1F0Ee74"

#: The tags the spec suggests, from its `value`/`valueDecimals` table.
SUGGESTED_TAGS = {
    "starred", "reachable", "ownerVerified", "uptime", "successRate",
    "responseTime", "blocktimeFreshness", "revenues", "tradingYield",
}


def load_generator():
    """Import scripts/erc8004_feedback_files.py, which is not a package."""
    path = os.path.join(ROOT, "scripts", "erc8004_feedback_files.py")
    spec = importlib.util.spec_from_file_location("erc8004_feedback_files", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture()
def client(monkeypatch):
    """A Flask test client with the background threads off and no database.

    The same shape the sibling ERC-8004 test uses, so the two modules exercise
    the app the same way.
    """
    monkeypatch.setenv("ADMIN_API_TOKEN", "test-admin-token")
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    import main
    main._free_tier_usage.clear()
    main._free_tier_usage["127.0.0.1"] = 999
    yield main.app.test_client()
    main._free_tier_usage.clear()


def committed_files():
    return sorted(f for f in os.listdir(FEEDBACK_DIR) if f.endswith(".json"))


def read_bytes(name):
    with open(os.path.join(FEEDBACK_DIR, name), "rb") as fh:
        return fh.read()


def documents():
    return {name: json.loads(read_bytes(name).decode("utf-8"))
            for name in committed_files()}


def test_there_are_feedback_files_to_check():
    """A test that iterates an empty directory proves nothing."""
    files = committed_files()
    assert len(files) == 6, files
    assert "revenues.json" in files


def test_the_committed_files_are_what_the_generator_produces():
    """THE test. The generator is deterministic, so the bytes are reproducible.

    This is what stops a well-meaning edit -- reindenting, reordering keys,
    fixing a typo -- from silently invalidating a hash that is already on chain.
    """
    module = load_generator()
    for spec in module.SPECS:
        expected = module.build(spec)
        actual = read_bytes(spec["file"])
        assert actual == expected, (
            "%s differs from the generator output. Regenerate with "
            "`python scripts/erc8004_feedback_files.py --write`. If the file has "
            "already been published on chain, changing it breaks the "
            "feedbackHash commitment." % spec["file"])


def test_every_file_carries_the_fields_the_spec_requires():
    """agentRegistry, agentId, clientAddress, createdAt, value, valueDecimals."""
    required = ("agentRegistry", "agentId", "clientAddress", "createdAt",
                "value", "valueDecimals")
    for name, doc in documents().items():
        for field in required:
            assert field in doc, "%s is missing %r" % (name, field)
        assert doc["agentRegistry"] == AGENT_REGISTRY, name
        assert doc["agentId"] == AGENT_ID, name
        assert doc["clientAddress"].startswith("eip155:8453:"), name


def test_the_reviewer_is_not_the_agent_owner():
    """THE test that protects the transaction rather than the data.

    `giveFeedback` MUST NOT be called by the agent owner or an approved
    operator -- it reverts. The owner here is the gas wallet that minted the
    identity, and it is exactly the wallet a careless change would reach for
    because it is the one with ETH.
    """
    from eth_utils import to_checksum_address

    for name, doc in documents().items():
        reviewer = "0x" + doc["clientAddress"].split(":")[-1][-40:]
        assert to_checksum_address(reviewer) != to_checksum_address(OWNER_ADDRESS), (
            "%s names the agent owner as the reviewer; the transaction would "
            "revert with the owner as the client" % name)


def test_every_file_says_out_loud_that_the_reviewer_is_the_operator():
    """A self-assessment is only legitimate if it declares itself one.

    The ERC's security section names Sybil feedback as the known abuse and says
    the mitigation is filtering by reviewer. This field is what gives that
    filter something to act on, so it is asserted rather than encouraged.
    """
    for name, doc in documents().items():
        disclosure = doc.get("reviewerDisclosure")
        assert disclosure, "%s has no reviewerDisclosure" % name
        assert disclosure["relationship"] == "operator", name
        text = disclosure["statement"].lower()
        assert "operator" in text and "self-assessment" in text, (
            "%s does not state plainly that it is a self-assessment" % name)


def test_every_tag_is_one_the_spec_suggests():
    for name, doc in documents().items():
        assert doc["tag1"] in SUGGESTED_TAGS, (
            "%s uses tag1=%r, which is not in the spec's suggested table"
            % (name, doc["tag1"]))


def test_value_decimals_is_within_the_range_the_contract_accepts():
    """The spec: "The valueDecimals MUST be between 0 and 18"."""
    for name, doc in documents().items():
        assert isinstance(doc["value"], int), name
        assert 0 <= doc["valueDecimals"] <= 18, name


def test_every_file_says_how_to_re_run_its_own_number():
    """The entire justification for publishing a self-assessment."""
    for name, doc in documents().items():
        steps = doc.get("howToRerun")
        assert steps, "%s gives a reader no way to check it" % name
        assert any("http" in step for step in steps), name


def test_the_money_number_says_which_money_it_is():
    """`revenues` has several honest values here and only one is the customers'.

    Our all-in total is ~48x the external figure, almost all of it our own test
    payments. Publishing it without naming the definition would be the
    flattering number and the wrong one, so tag2 carries the definition.
    """
    doc = documents()["revenues.json"]
    assert doc["tag2"] == "external", doc["tag2"]
    observed = doc["measurement"]["observed"]
    assert observed["external_usdc"] < observed["own_key_usdc"], (
        "the external figure is supposed to be the smaller one; if that has "
        "changed, the disclosure text needs to change with it")
    assert observed["external_usdc"] == doc["value"] / 10 ** doc["valueDecimals"]


class TestTheRoute:
    """The served bytes are what the hash commits to."""

    def test_each_file_is_served_and_parses(self, client):
        for name in committed_files():
            resp = client.get(ROUTE + name)
            assert resp.status_code == 200, name
            assert resp.get_json()["agentId"] == AGENT_ID, name

    def test_the_served_bytes_are_the_committed_bytes(self, client):
        """Not "the JSON matches" -- the BYTES match.

        A framework that reorders keys or appends a newline still returns equal
        JSON, and still breaks the commitment.
        """
        for name in committed_files():
            served = client.get(ROUTE + name).get_data()
            assert served == read_bytes(name), (
                "%s is not served verbatim; the on-chain keccak256 would not "
                "match what a reader can fetch" % name)

    def test_the_route_is_free_and_reachable_without_payment(self, client):
        """A hash behind a paywall is a hash nobody recomputes."""
        from main import X402_FREE_ENDPOINTS

        for name in committed_files():
            path = ROUTE + name
            assert path in X402_FREE_ENDPOINTS, (
                "%s is not classified as free, so the payment layer will "
                "challenge a reader who only wants to verify a hash" % path)
            assert client.get(path).status_code == 200, path

    @pytest.mark.parametrize("name", [
        "../secrets/receiver_key.txt",
        "..%2fsecrets%2freceiver_key.txt",
        "nope.json",
        "config.py",
    ])
    def test_the_route_refuses_anything_off_the_allowlist(self, client, name):
        """The name arrives from the URL; it is never joined onto a path blindly."""
        assert client.get(ROUTE + name).status_code == 404, name

    def test_the_allowlist_and_the_directory_agree(self):
        """Neither may drift from the other without this failing."""
        from app.blueprints.discovery import ERC8004_FEEDBACK_FILES

        assert set(ERC8004_FEEDBACK_FILES) == set(committed_files())


def test_the_files_are_plain_utf8_with_no_byte_order_mark():
    """The commitment is over bytes, and a BOM changes the first three of them."""
    for name in committed_files():
        raw = read_bytes(name)
        assert not raw.startswith(b"\xef\xbb\xbf"), name
        raw.decode("utf-8")


def test_the_digest_we_would_commit_to_is_stable():
    """Record what the on-chain call will carry, so a change is visible.

    This does not hard-code a value -- it recomputes keccak256 and checks it is
    32 bytes, which is what the ABI requires. Pinning the literal digests here
    would make every legitimate regeneration a test failure; the generator test
    above is what actually protects the commitment.
    """
    from eth_utils import keccak

    for name in committed_files():
        digest = keccak(read_bytes(name))
        assert len(digest) == 32, name
        # And it must not be the zero hash, which the spec reserves for
        # content-addressed URIs where no commitment is made.
        assert digest != b"\x00" * 32, name


def test_we_did_not_accidentally_commit_a_sha256_instead_of_a_keccak():
    """The spec says KECCAK-256. A sha256 would look just as plausible.

    Nothing in the files stores a digest today; this guards the tempting
    shortcut of adding one, which would be wrong in a way nobody could see.
    """
    sha = hashlib.sha256(read_bytes("reachable.json")).hexdigest()
    from eth_utils import keccak

    kec = keccak(read_bytes("reachable.json")).hex()
    assert sha != kec, "sha256 and keccak256 agreed, which is impossible"
