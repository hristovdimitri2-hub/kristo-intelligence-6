"""The Anansi Haven claim file, pinned to the address their verifier fetches.

WHY. `claim_listing_start` answers with a `verify_url`, and Haven fetches exactly
that address. We told Keith Burrus in writing that we would register and claim the
listing if a claim meant *"the flag, and your own words instead of an import"* — he
confirmed that is what it means, and that it is otherwise cosmetic. So the claim is
a promise being kept, and a claim is worth nothing if the token is not served at
the address the verifier reads.

THE PATH IS THEIRS. The first version of the SealKeeper claim used a path that
looked right and was not the one their checker fetched: a 404 to them, a 200 here,
and nothing in our own logs to say so. So the path below is copied from Haven's
reply, not inferred.
"""
import io
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
PATH = "/.well-known/anansi-haven-claim.txt"
#: The one-time token `claim_listing_start` issued on 03.12.2026. It is meant to be
#: public — it is fetched over the open internet by their verifier — so unlike the
#: API key that requested it, it is not a secret.
#:
#: IT WAS ROTATED ONCE, AND THAT IS WORTH KNOWING: `claim/start` issues a NEW token
#: on every call and silently invalidates the previous one. The first verify attempt
#: called `start` a second time, got a fresh token, and then checked against the file
#: it had just made stale — `403 token_mismatch`, which reads like a deployment
#: failure and was a second call to `start`. **Start once; verify as often as you
#: like.**
TOKEN = "haven-claim-658625b4df8274e540b143889ae69a01"


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    import main

    return main.app.test_client()


def test_the_file_carries_the_issued_token():
    raw = io.open(REPO / "anansi-haven-claim.txt", "rb").read()
    lines = [ln for ln in raw.decode("utf-8").splitlines() if ln.strip()]

    assert TOKEN in lines, (
        "the file must carry the token claim_listing_start issued; their "
        "instructions allow other lines, so the token is looked for, not assumed "
        "to be the whole file")


def test_the_route_serves_the_committed_bytes_unchanged(client):
    response = client.get(PATH)

    assert response.status_code == 200
    assert response.mimetype == "text/plain"
    assert response.data == io.open(REPO / "anansi-haven-claim.txt", "rb").read(), (
        "the bytes served must be the bytes committed — a rewrite here is a claim "
        "that silently stops verifying")


def test_a_missing_file_is_404_rather_than_an_empty_200(client, monkeypatch):
    """An empty 200 makes a verifier's "not verified" look like our bug."""
    real_open = open

    def refuse(path, *args, **kwargs):
        if str(path).endswith("anansi-haven-claim.txt"):
            raise FileNotFoundError(path)
        return real_open(path, *args, **kwargs)

    monkeypatch.setattr("builtins.open", refuse)
    response = client.get(PATH)

    assert response.status_code == 404


def test_the_claim_file_is_not_confused_with_the_other_claim_files(client):
    """Four verifiers, four paths — a copy-paste between them is a silent 404."""
    for path in ("/.well-known/sealkeeper-claim.txt",
                 "/.well-known/api-reviews.txt",
                 "/.well-known/402index-verify.txt",
                 PATH):
        response = client.get(path)
        assert response.status_code == 200, path
    assert client.get(PATH).data != client.get("/.well-known/api-reviews.txt").data
