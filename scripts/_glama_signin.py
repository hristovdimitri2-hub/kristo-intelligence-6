"""Ad-hoc: what does Glama's sign-in offer, so the owner is told the shortest path in?

`Add Server` on /mcp/servers is a <button>, not a link, and `/mcp/servers/add` is a search for the
word "add" -- so the flow needs a signed-in session and the session needs a way in. *This says which
ways in exist rather than guessing that GitHub is one of them.*

Read-only.
"""
import re
import sys
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
UA = {"User-Agent": "Mozilla/5.0 (compatible; kristo-intelligence-6/1.0)"}

for url in ("https://glama.ai/sign-in", "https://glama.ai/sign-up"):
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=45) as resp:
            html = resp.read().decode("utf-8", "replace")
        print("=" * 78)
        print("%s -> %s, %d bytes, final %s" % (url, resp.status, len(html), resp.geturl()))
        title = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
        print("  title: %s" % (title.group(1).strip()[:110] if title else "(none)"))
        for probe in ("GitHub", "Google", "Discord", "Continue with", "email",
                      "password", "Create an account", "Sign up", "Sign in"):
            if probe.lower() in html.lower():
                print("  mentions: %r" % probe)
        print("  <form> tags: %d" % len(re.findall(r"<form", html, re.I)))
        oauth = sorted({h for h in re.findall(r'href="([^"]+)"', html)
                        if any(k in h.lower() for k in ("oauth", "github", "google", "auth"))})
        print("  oauth-ish hrefs: %s" % (oauth[:8] or "(none)"))
        buttons = re.findall(r"<button[^>]*>(.*?)</button>", html, re.S | re.I)
        texts = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", b)).strip() for b in buttons]
        print("  button texts: %s" % [t[:40] for t in texts if t][:8])
    except urllib.error.HTTPError as exc:
        print("%s -> HTTP %s" % (url, exc.code))
    except Exception as exc:                                          # noqa: BLE001
        print("%s -> %s: %s" % (url, type(exc).__name__, exc))
