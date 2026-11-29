"""`/.well-known/search` — the Cloudflare *Search for Agents* convention, ours.

WHY THESE TESTS EXIST. The endpoint is a convention we are joining from the
outside: Cloudflare's beta publishes `agent:endpoint` in the page `<head>` and
agents call whatever they find there. Two things follow, and neither is
checkable by "the route returns 200":

  1. The ADVERTISEMENT has to be there, because nothing else tells an agent the
     endpoint exists. A perfect search endpoint nobody advertises is a search
     endpoint nobody calls.
  2. The RESPONSE must not overstate what it did. This is keyword search over a
     stated corpus, and the document says so. If a later edit ever lets it call
     itself "AI search" or return prose without naming what it searched, that is
     the exact overclaiming this project keeps finding in other people's
     catalogues, and it should fail here first.

Wire shape: https://developers.cloudflare.com/ai-search/how-to/search-for-agents/
"""

import json

import pytest

from services import agent_search as ags

PATH = "/.well-known/search"


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("ADMIN_API_TOKEN", "test-admin-token")
    monkeypatch.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
    monkeypatch.delenv("DATABASE_URL", raising=False)
    import main
    main._free_tier_usage.clear()
    main._free_tier_usage["127.0.0.1"] = 999
    yield main.app.test_client()
    main._free_tier_usage.clear()


# ── the endpoint answers in the documented shapes ──────────────────────────


def test_get_with_a_query_returns_markdown(client):
    response = client.get(PATH + "?q=whale")
    assert response.status_code == 200
    assert response.mimetype == "text/markdown"


def test_the_query_method_takes_a_plain_text_body(client):
    """The convention's second shape: UTF-8 search text as the body."""
    response = client.open(PATH, method="QUERY", data="whale flow",
                           content_type="text/plain")
    assert response.status_code == 200
    assert response.mimetype == "text/markdown"


def test_the_query_method_takes_a_json_body(client):
    response = client.open(PATH, method="QUERY",
                           data=json.dumps({"q": "whale flow"}),
                           content_type="application/json")
    assert response.status_code == 200


def test_post_is_accepted_as_a_fallback_for_clients_that_cannot_send_QUERY(
        client):
    """Flask routes QUERY fine, but proxies and curl builds vary; refusing a
    body an agent clearly sent, on a technicality about the verb, loses the
    call. The documented verbs are still the advertised ones."""
    response = client.post(PATH, data=json.dumps({"q": "whale"}),
                           content_type="application/json")
    assert response.status_code == 200


def test_a_missing_query_is_a_400_not_an_empty_200(client):
    """200-with-nothing means 'no results', which is a different fact."""
    response = client.get(PATH)
    assert response.status_code == 400
    assert b"?q=" in response.get_data()


def test_an_empty_json_body_is_refused_rather_than_guessed(client):
    for body, ctype in ((b"", "application/json"), (b"{}", "application/json"),
                        (b"not json", "application/json"),
                        (b"", "text/plain")):
        response = client.open(PATH, method="QUERY", data=body,
                               content_type=ctype)
        assert response.status_code == 400, (body, ctype)


# ── the search itself is honest about what it is ───────────────────────────


def test_the_response_names_its_corpus_and_its_method(client):
    body = client.get(PATH + "?q=whale").get_data(as_text=True)
    assert "not a generated" in body
    assert "keyword match" in body
    assert "Corpus:" in body


def test_the_response_headers_carry_the_numbers_behind_the_answer(client):
    response = client.get(PATH + "?q=whale")
    assert response.headers["X-Search-Method"] == "keyword"
    assert int(response.headers["X-Search-Corpus"]) > 0
    assert int(response.headers["X-Search-Results"]) >= 1


def test_every_result_carries_its_source_and_its_score(client):
    body = client.get(PATH + "?q=whale").get_data(as_text=True)
    assert "- Source: http" in body
    assert "- Score: " in body


def test_a_stopword_only_query_matches_nothing_rather_than_everything():
    """'what is the' must not return the whole site ranked alphabetically."""
    corpus = ags.build_corpus("https://example.test")
    assert ags.search(corpus, "what is the") == []


def test_an_unmatched_query_says_what_the_index_covers(client):
    """Scope disclosure: a miss must not read as 'this site has nothing'."""
    body = client.get(PATH + "?q=zzzzqqqxxyy").get_data(as_text=True)
    assert "No indexed passage matched" in body
    assert "covers the priced route table" in body
    assert "llms.txt" in body


def test_the_title_outweighs_the_body_and_the_url_sits_between():
    doc = {"title": "whale", "url": "https://x.test/none", "body": ""}
    assert ags.score_document(doc, ["whale"]) == ags.WEIGHT_TITLE
    doc = {"title": "", "url": "https://x.test/whale", "body": ""}
    assert ags.score_document(doc, ["whale"]) == ags.WEIGHT_URL
    doc = {"title": "", "url": "", "body": "whale"}
    assert ags.score_document(doc, ["whale"]) == ags.WEIGHT_BODY
    assert ags.WEIGHT_TITLE > ags.WEIGHT_URL > ags.WEIGHT_BODY


def test_a_term_repeated_in_the_body_beats_a_single_title_mention():
    """Frequency is what a keyword search means; capping it would be a lie."""
    many = {"title": "", "url": "", "body": " " .join(["whale"] * 5)}
    once = {"title": "whale", "url": "", "body": ""}
    assert ags.score_document(many, ["whale"]) > ags.score_document(once, ["whale"])


def test_the_corpus_is_built_from_the_priced_route_table_not_typed_twice():
    """A price change must reach the index without a second edit."""
    import main
    corpus = ags.build_corpus("https://example.test")
    for route in main.REAL_X402_ROUTES:
        assert any(route["endpoint"] in d["url"] for d in corpus), route["endpoint"]


def test_a_paid_route_is_findable_by_the_words_in_its_own_description(client):
    """The end-to-end claim: an agent describing what it wants finds the route."""
    body = client.get(PATH + "?q=whale%20transfers").get_data(as_text=True)
    assert "/api/v1/whaleflow" in body


# ── the advertisement, without which none of the above is ever called ──────


def test_html_pages_advertise_the_endpoint_the_convention_reads(client):
    """The four `agent:*` meta tags Cloudflare documents."""
    html = client.get("/validation").get_data(as_text=True)
    assert 'name="agent:endpoint"' in html
    assert "/.well-known/search?q={query}" in html
    assert 'name="agent:instructions"' in html
    assert 'name="agent:method" content="GET"' in html
    assert 'name="agent:documentation"' in html


def test_the_advertisement_lands_inside_the_head(client):
    html = client.get("/validation").get_data(as_text=True)
    head = html.split("</head>")[0]
    assert "agent:endpoint" in head, "the metadata must be in <head>, not the body"


def test_the_advertised_url_is_the_one_that_answers(client):
    """Read the endpoint out of the page and call it. The two must agree."""
    import re
    html = client.get("/validation").get_data(as_text=True)
    match = re.search(r'name="agent:endpoint" content="([^"]+)"', html)
    assert match
    advertised = match.group(1).replace("{query}", "whale")
    path = advertised.split("127.0.0.1")[-1].split("localhost")[-1]
    assert path.startswith("/.well-known/search")
    assert client.get(path).status_code == 200


def test_a_non_html_response_is_left_alone(client):
    """The injection is HTML-only; a JSON body must not be rewritten."""
    payload = client.get("/openapi.json")
    assert payload.mimetype == "application/json"
    assert b"agent:endpoint" not in payload.get_data()


def test_the_search_endpoint_is_free(client):
    """A paywall on the instructions for paying us is a contradiction."""
    response = client.get(PATH + "?q=whale")
    assert response.status_code != 402
    assert "PAYMENT-REQUIRED" not in response.headers
