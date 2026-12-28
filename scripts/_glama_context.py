"""Two things the Glama question depends on, measured rather than assumed.

1. Does `scripts/mcp_stdio_bridge.py` still answer `initialize` + `tools/list`, and with
   how many tools? *The draft in `docs/OUTREACH_DRAFTS.md` §K says 7; the connector page
   says 8 today. A number we quote to a third party has to be the one we just measured.*
2. What are the 64 occurrences of "kristo" on `/mcp/servers?query=kristo`? *A count is not
   an answer -- it could be a row, or it could be our own query echoed into embedded JSON.*

Offline for (1) except the endpoint the bridge itself calls; read-only for (2).
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

UA = {"User-Agent": "kristo-intelligence-6/1.0 (+https://kristo-intelligence-api.onrender.com)"}


def bridge_tools() -> int | None:
    proc = subprocess.run([sys.executable, "scripts/mcp_stdio_bridge.py"],
                          input='{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}\n'
                                '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}\n',
                          capture_output=True, text=True, encoding="utf-8", timeout=180)
    tools = None
    for line in (proc.stdout or "").splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        if msg.get("id") == 1:
            info = msg.get("result", {}).get("serverInfo", {})
            print(f"  initialize -> serverInfo={info} protocol={msg.get('result',{}).get('protocolVersion')}")
        if msg.get("id") == 2:
            names = [t.get("name") for t in msg.get("result", {}).get("tools", [])]
            tools = names
    if tools is None:
        print("  tools/list -> NO ANSWER")
        print("  stderr tail:", (proc.stderr or "")[-400:])
    else:
        print(f"  tools/list -> {len(tools)} tools: {tools}")
    return len(tools) if tools else None


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    dockerfile = Path("Dockerfile.glama")
    print(f"Dockerfile.glama present: {dockerfile.exists()}")
    if dockerfile.exists():
        for line in dockerfile.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.strip().startswith("#"):
                print("   ", line)

    print("\nstdio bridge:")
    bridge_tools()

    print("\n/mcp/servers?query=kristo — what the 64 occurrences ARE:")
    req = urllib.request.Request("https://glama.ai/mcp/servers?query=kristo", headers=UA)
    with urllib.request.urlopen(req, timeout=45) as resp:
        html = resp.read().decode("utf-8", "replace")
    plain = re.sub(r"<[^>]+>", " ", html)
    plain = re.sub(r"\s+", " ", plain)
    for match in list(re.finditer(r"kristo", plain, re.I))[:6]:
        start = max(0, match.start() - 120)
        print("   ...", plain[start:match.start() + 120].strip())
    rows = re.findall(r'/mcp/servers/[A-Za-z0-9._/-]+', html)
    print(f"  server links on the page: {len(set(rows))}; ours: "
          f"{[r for r in set(rows) if 'kristo' in r.lower()]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
