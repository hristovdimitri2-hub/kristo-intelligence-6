"""Show the Cyrillic characters left in one file, with their line numbers."""
import re
import sys

path = sys.argv[1]
cyr = re.compile("[\u0400-\u04FF]")
for i, line in enumerate(open(path, encoding="utf-8"), 1):
    hits = cyr.findall(line)
    if hits:
        print(f"{i}: {len(hits)} -> {line.rstrip()[:160]}")
