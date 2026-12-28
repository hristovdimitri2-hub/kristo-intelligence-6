"""Ad-hoc: find the REAL "Add Server" entry point on Glama.

`/mcp/servers/add` turned out to be a search for the word "add" -- title "MCP Servers by add", zero
results -- so the link handed to the owner was wrong and has to be replaced with the real one. This
reads `/mcp/servers` and prints the hrefs and the text around "Add Server", plus anything mentioning
submit, sign-in or duplicate. *A route that looks like a form and is a search is exactly the kind of
thing that costs somebody a trip.*

Read-only.
"""
import re
import sys
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
UA = {"User-Agent": "Mozilla/5.0 (compatible; kristo-intelligence-6/1.0)"}
req = urllib.request.Request("https://glama.ai/mcp/servers", headers=UA)
html = urllib.request.urlopen(req, timeout=45).read().decode("utf-8", "replace")

print("page: %d bytes" % len(html))

print("\n--- every href that could be an entry point ---")
hrefs = set(re.findall(r'href="([^"]+)"', html))
for href in sorted(hrefs):
    low = href.lower()
    if any(k in low for k in ("add", "submit", "signin", "sign-in", "login", "auth",
                              "new", "register")):
        print("   %s" % href)

print("\n--- links whose TEXT is Add Server / submit / sign in ---")
for match in re.finditer(r'<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>', html, re.S | re.I):
    text = re.sub(r"<[^>]+>", " ", match.group(2))
    text = re.sub(r"\s+", " ", text).strip()
    if any(k in text.lower() for k in ("add server", "submit", "sign in", "sign up")):
        print("   %-42s %s" % (text[:42], match.group(1)))

print("\n--- context around 'Add Server' ---")
for match in re.finditer(r"Add Server", html):
    start = max(0, match.start() - 500)
    chunk = html[start:match.end() + 300]
    chunk = re.sub(r"\s+", " ", chunk)
    print("   ...%s..." % chunk)
    print()

print("\n--- context around 'duplicate' ---")
for match in list(re.finditer(r"duplicate", html, re.I))[:3]:
    start = max(0, match.start() - 400)
    chunk = re.sub(r"\s+", " ", html[start:match.end() + 400])
    print("   ...%s...\n" % chunk)
