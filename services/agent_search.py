"""`/.well-known/search` — our site's content, queryable by agents.

WHY WE SERVE THIS OURSELVES. Cloudflare launched *Search for Agents* in beta on
2026-11-25: turn it on for a domain and it indexes the site and exposes a search
endpoint at `https://<domain>/.well-known/search`, returning **Markdown, not a
generated answer**, and advertises the endpoint in the page `<head>` under
`agent:endpoint` / `agent:instructions` / `agent:method` / `agent:documentation`.

The feature requires the domain to be onboarded to a Cloudflare account. **This
host is a Render subdomain, so we cannot switch it on** — the same constraint
that already rules out DNS-based domain proofs for 402 Reviews, 402 Index and
Agent Economy. But nothing about the convention requires Cloudflare: an agent
reads the advertised endpoint and calls it. So we implement the endpoint and
advertise it ourselves, and agents that understand the convention can use us
today.

WHAT THE INDEX COVERS, AND WHAT IT DOES NOT. The corpus is built from the two
sources we already police with tests — the priced route table (`REAL_X402_ROUTES`)
and the repository README — and the response says so. This is **keyword search,
not semantic search**: it counts query terms, weights title over URL over body,
and returns nothing when nothing matches. Calling it "AI search" would be the
kind of claim this project exists to avoid, so the response names its own scope
and its own method.

Source of truth for the wire shape:
https://developers.cloudflare.com/ai-search/how-to/search-for-agents/
"""

from __future__ import annotations

import os
import pathlib
import re
from typing import Dict, Iterable, List, Tuple

#: Terms carrying no signal in this corpus. Deliberately short: a long stopword
#: list is a semantic judgement smuggled into a keyword search.
STOPWORDS = frozenset("""
a an and are as at be by can do does for from how i in is it its me my of on or
the to us what when where which who why with you your
""".split())

_WORD = re.compile(r"[a-z0-9]+")

#: Field weights. A term in the title is a stronger statement about a document
#: than the same term buried in prose, and the URL is the thing an agent must
#: call, so it sits between the two.
WEIGHT_TITLE = 3
WEIGHT_URL = 2
WEIGHT_BODY = 1

#: How much of a matching document to show. Enough to judge relevance, not so
#: much that the response becomes the document.
SNIPPET_CHARS = 320


def tokenize(text: str) -> List[str]:
    """Lowercase alphanumeric tokens, stopwords and single characters removed."""
    return [w for w in _WORD.findall((text or "").lower())
            if len(w) > 1 and w not in STOPWORDS]


def _read_readme(limit_chars: int = 200_000) -> str:
    """The repository README, or "" when there is none to read."""
    root = pathlib.Path(__file__).resolve().parent.parent
    path = root / "README.md"
    try:
        return path.read_text(encoding="utf-8", errors="replace")[:limit_chars]
    except OSError:
        return ""


def _chunk_by_heading(text: str, max_chars: int = 1200) -> Iterable[Tuple[str, str]]:
    """Split Markdown into (heading, body) chunks at `#` headings.

    Chunking is what makes a README searchable: one 9,000-line document is a
    single result for every query, and the snippet would be an arbitrary slice
    of it. Splitting on headings means a hit points at a section.
    """
    heading = ""
    buf: List[str] = []
    for line in text.splitlines():
        if line.startswith("#"):
            if buf:
                yield heading, "\n".join(buf)[:max_chars]
                buf = []
            heading = line.lstrip("#").strip()
        else:
            buf.append(line)
    if buf:
        yield heading, "\n".join(buf)[:max_chars]


def build_corpus(base_url: str) -> List[Dict[str, str]]:
    """The documents this endpoint searches, built from single sources only.

    `REAL_X402_ROUTES` is the priced route table every price test already reads,
    so a price change reaches this index without a second edit. The README is
    read from disk. Nothing here is typed twice.
    """
    docs: List[Dict[str, str]] = []
    try:
        from main import REAL_X402_ROUTES

        for route in REAL_X402_ROUTES:
            endpoint = route["endpoint"]
            docs.append({
                "title": "%s — %s" % (route["name"], endpoint),
                "url": base_url + endpoint,
                "body": "%s\nPrice: $%.3f USDC per call.\nFree sample: %s%s"
                        % (route.get("description") or route["name"],
                           float(route["price_usdc"]),
                           base_url, endpoint + "/sample"),
            })
    except Exception:  # noqa: BLE001 — no app context (e.g. a unit test)
        pass

    readme = _read_readme()
    for heading, body in _chunk_by_heading(readme):
        if len(body.strip()) < 40:
            continue
        docs.append({
            "title": heading or "README",
            "url": base_url + "/README.md",
            "body": body,
        })
    return docs


def score_document(doc: Dict[str, str], terms: List[str]) -> int:
    """Weighted term frequency across title, URL and body."""
    title = tokenize(doc.get("title", ""))
    url = tokenize(doc.get("url", ""))
    body = tokenize(doc.get("body", ""))
    total = 0
    for term in set(terms):
        total += WEIGHT_TITLE * title.count(term)
        total += WEIGHT_URL * url.count(term)
        total += WEIGHT_BODY * body.count(term)
    return total


def _snippet(body: str, terms: List[str]) -> str:
    """A window around the first matching term, with whitespace collapsed."""
    flat = " ".join((body or "").split())
    lowered = flat.lower()
    at = -1
    for term in terms:
        at = lowered.find(term)
        if at != -1:
            break
    if at == -1:
        return flat[:SNIPPET_CHARS]
    start = max(0, at - SNIPPET_CHARS // 3)
    return ("…" if start else "") + flat[start:start + SNIPPET_CHARS]


def search(corpus: List[Dict[str, str]], query: str,
           limit: int = 10) -> List[Dict[str, object]]:
    """Ranked results for `query`. An empty or stopword-only query matches nothing.

    Every result carries its own score, because a result list without the numbers
    behind it is a ranking the caller cannot check.
    """
    terms = tokenize(query)
    if not terms:
        return []
    results = []
    for doc in corpus:
        value = score_document(doc, terms)
        if value > 0:
            results.append({
                "title": doc.get("title", ""),
                "url": doc.get("url", ""),
                "score": value,
                "snippet": _snippet(doc.get("body", ""), terms),
            })
    results.sort(key=lambda r: (-int(r["score"]), str(r["url"])))
    return results[:limit]


def render_markdown(query: str, results: List[Dict[str, object]],
                    corpus_size: int, base_url: str) -> str:
    """The Markdown response an agent reads.

    It states the corpus size, the method and the fact that nothing was
    generated — the three things a caller needs in order to know what the answer
    is worth. A search that returns prose without saying what it searched is the
    failure mode this whole project keeps finding in other people's catalogues.
    """
    lines = [
        "# Search: %s" % (query or "(empty query)"),
        "",
        "*Retrieved content from this site's own index — not a generated "
        "answer. Method: keyword match over %d indexed passages; no model, no "
        "embeddings, no ranking learned from anyone.*" % corpus_size,
        "",
    ]
    if not results:
        lines += [
            "No indexed passage matched. The index covers the priced route "
            "table and this repository's README; for anything else, read "
            "%s/llms.txt or crawl the site." % base_url,
            "",
        ]
        return "\n".join(lines)

    for rank, result in enumerate(results, 1):
        lines += [
            "## %d. %s" % (rank, result["title"]),
            "",
            "- Source: %s" % result["url"],
            "- Score: %s" % result["score"],
            "",
            result["snippet"],
            "",
        ]
    lines += [
        "---",
        "",
        "- Endpoint: %s/.well-known/search?q={query}" % base_url,
        "- Also accepts the HTTP QUERY method with a plain-text or JSON `q` body",
        "- Corpus: %d passages (priced routes and README)" % corpus_size,
        "",
    ]
    return "\n".join(lines)


def query_from_request_body(mimetype: str, raw_body: bytes) -> str:
    """The query text from a QUERY request body, or "".

    The documented shapes are `Content-Type: text/plain` with the UTF-8 query as
    the body, or `application/json` with `{"q": ...}`. Anything else is refused
    by the caller rather than guessed at.
    """
    if not raw_body:
        return ""
    if "application/json" in (mimetype or ""):
        import json
        try:
            payload = json.loads(raw_body.decode("utf-8", "replace"))
        except ValueError:
            return ""
        if isinstance(payload, dict) and isinstance(payload.get("q"), str):
            return payload["q"]
        return ""
    if "text/plain" in (mimetype or ""):
        return raw_body.decode("utf-8", "replace")
    return ""


def repo_root() -> str:
    """The repository root, for callers that need to resolve a served file."""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
