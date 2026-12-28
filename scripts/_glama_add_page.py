"""Ad-hoc: what IS at glama.ai/mcp/servers/add, and does it need a session?

The owner's screenshot lands on `glama.ai/mcp/servers?query=author%3Aadd` -- a SEARCH page with no
results -- after pressing Add Server, and the header still offers "Sign In". So the question is
whether `/add` is a form or a route that needs an account, and the answer decides what he is told to
do next. *A wrong instruction costs him another trip.*

Read-only.
"""
import re
import sys
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
UA = {"User-Agent": "Mozilla/5.0 (compatible; kristo-intelligence-6/1.0)"}

for label, url in (
    ("/mcp/servers/add", "https://glama.ai/mcp/servers/add"),
    ("/mcp/servers/add (as the browser would)", "https://glama.ai/mcp/servers/add?utm=x"),
    ("/mcp/servers", "https://glama.ai/mcp/servers"),
):
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            html = resp.read().decode("utf-8", "replace")
            print("=" * 78)
            print("%s -> %s, %d bytes, final URL %s" % (label, resp.status, len(html),
                                                        resp.geturl()))
            title = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
            print("  title: %s" % (title.group(1).strip()[:120] if title else "(none)"))
            for probe in ("Sign In", "Sign in", "signin", "Sign Up", "GitHub",
                          "repository URL", "Add Server", "Submit", "duplicate",
                          "needs review", "not authorized"):
                if probe.lower() in html.lower():
                    print("  mentions: %r" % probe)
            form = re.findall(r"<form[^>]*>", html)
            print("  <form> tags: %d %s" % (len(form), [f[:90] for f in form[:3]]))
    except urllib.error.HTTPError as exc:
        print("%s -> HTTP %s" % (label, exc.code))
    except Exception as exc:                                          # noqa: BLE001
        print("%s -> %s: %s" % (label, type(exc).__name__, exc))
