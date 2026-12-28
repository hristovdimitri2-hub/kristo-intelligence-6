"""What Glama says about us RIGHT NOW — connector row, servers row, badge.

*A measurement from 18.12 is not a measurement on 28.12*, and the owner's screenshots of
Glama's #support channel are the reason to re-take it: Frank's own answer there
("we don't have a way to list these, and adding a thin wrapper flip get flagged and
auto-removed") may settle the question this project has been re-deriving from the outside.

Read-only. The API key, if present, is never printed.
"""
from __future__ import annotations

import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

CONNECTOR = ("https://glama.ai/mcp/connectors/"
             "com.onrender.kristo-intelligence-api/kristo-intelligence")
SERVER_SLUG = "hristovdimitri2-hub/kristo-intelligence-6"
UA = {"User-Agent": "kristo-intelligence-6/1.0 (+https://kristo-intelligence-api.onrender.com)"}


def get(url: str, accept: str = "text/html") -> tuple[int, str]:
    req = urllib.request.Request(url, headers={**UA, "Accept": accept})
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")
    except Exception as exc:                                  # noqa: BLE001
        return 0, f"ERROR {type(exc).__name__}: {exc}"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    code, html = get(CONNECTOR)
    print(f"CONNECTOR PAGE  {code}  {len(html)} bytes")
    if code == 200:
        # The facts a buyer would read off the page.
        print("  mentions:", {k: html.count(k) for k in
                              ("TDQS", "Streamable HTTP", "ownership", "Healthy")})
        tools = sorted(set(re.findall(r"get_[a-z_]+|verify_[a-z_]+", html)))
        print(f"  tool names on the page: {len(tools)} -> {tools[:12]}")
        for probe in ("not listed on Glama", "Not found in ChatGPT"):
            if probe in html:
                print(f"  page says: {probe!r}")

    for query in ("kristo", "defi"):
        code, html = get(f"https://glama.ai/mcp/connectors?query={query}")
        print(f"\nCONNECTOR SEARCH ?query={query}  {code}  {len(html)} bytes  "
              f"kristo occurrences: {html.count('kristo')}")

    code, html = get("https://glama.ai/mcp/servers?query=kristo")
    print(f"\nSERVERS SEARCH ?query=kristo  {code}  {len(html)} bytes  "
          f"kristo occurrences: {html.count('kristo')}")

    code, svg = get(f"https://glama.ai/mcp/servers/{SERVER_SLUG}/badges/score.svg")
    print(f"\nSERVERS SCORE BADGE  {code}  {len(svg)} bytes")
    print("  " + re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", svg)).strip()[:300])

    key_file = Path("secrets/glama_api_key.txt")
    if key_file.exists():
        key = key_file.read_text(encoding="utf-8").strip()
        url = ("https://glama.ai/api/mcp/v1/servers?query=kristo"
               if False else "https://glama.ai/api/mcp/v1/servers")
        req = urllib.request.Request(url, headers={
            **UA, "Authorization": f"Bearer {key}", "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            rows = data if isinstance(data, list) else data.get("servers", data)
            print(f"\nAPI /v1/servers -> {type(rows).__name__} "
                  f"{len(rows) if hasattr(rows, '__len__') else '?'}")
            text = json.dumps(data)
            print(f"  'kristo' in payload: {'kristo' in text.lower()}")
            for row in (rows if isinstance(rows, list) else [])[:5]:
                if isinstance(row, dict):
                    print("   ", {k: row.get(k) for k in
                                  ("slug", "name", "repository", "url")})
        except Exception as exc:                              # noqa: BLE001
            print(f"\nAPI /v1/servers -> {type(exc).__name__}: {exc}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
