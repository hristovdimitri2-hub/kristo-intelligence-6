"""Does `scripts/mcp_stdio_bridge.py` answer `initialize` and `tools/list` TODAY?

WHY THIS EXISTS, AND WHY THE FIRST ATTEMPT DOES NOT COUNT. *The first version of this probe
read the child's stdout as text with `text=True`, and the reader thread died on byte `0xef`
with a `UnicodeDecodeError` -- so the probe printed "NO ANSWER" while the real cause was the
probe's own decoder.* **A measurement that fails in the instrument is not a measurement of
the subject**, and reporting it as one is the defect this whole repository keeps finding.

So: bytes out, decoded deliberately, with the raw length printed, and the exit code and
stderr kept. Nothing here is asserted about the bridge until its own output says so.
"""
from __future__ import annotations

import json
import subprocess
import sys

FRAME = (b'{"jsonrpc":"2.0","id":1,"method":"initialize","params":'
         b'{"protocolVersion":"2024-11-05","capabilities":{},'
         b'"clientInfo":{"name":"probe","version":"1"}}}\n'
         b'{"jsonrpc":"2.0","method":"notifications/initialized"}\n'
         b'{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}\n')


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    proc = subprocess.run([sys.executable, "scripts/mcp_stdio_bridge.py"],
                          input=FRAME, capture_output=True, timeout=300)
    out, err = proc.stdout or b"", proc.stderr or b""
    print(f"exit code   : {proc.returncode}")
    print(f"stdout bytes: {len(out)}   stderr bytes: {len(err)}")
    print(f"first bytes : {out[:16]!r}")
    if out[:3] == b"\xef\xbb\xbf":
        print("NOTE: stdout starts with a UTF-8 BOM — a JSON-RPC peer parsing strictly "
              "will refuse the first frame")

    text = out.decode("utf-8", "replace")
    seen = {"initialize": False, "tools/list": False}
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            if line:
                print("non-JSON line:", line[:200])
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError as exc:
            print("unparseable frame:", line[:160], "->", exc)
            continue
        if msg.get("id") == 1:
            seen["initialize"] = True
            result = msg.get("result") or {}
            print(f"initialize  : serverInfo={result.get('serverInfo')} "
                  f"protocol={result.get('protocolVersion')}")
        elif msg.get("id") == 2:
            seen["tools/list"] = True
            tools = (msg.get("result") or {}).get("tools") or []
            print(f"tools/list  : {len(tools)} tools")
            for tool in tools:
                schema = tool.get("inputSchema") or {}
                print(f"   - {tool.get('name'):<28} "
                      f"props={len((schema.get('properties') or {}))}")
        elif "error" in msg:
            print(f"id={msg.get('id')} ERROR: {json.dumps(msg['error'])[:300]}")

    print(f"\nanswered: initialize={seen['initialize']} tools/list={seen['tools/list']}")
    if err:
        print("\nstderr tail:\n" + err.decode("utf-8", "replace")[-1200:])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
