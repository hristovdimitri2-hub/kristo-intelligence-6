"""PROVE THE GUARD IS REAL: remove the fix, watch it refuse, put the fix back.

THE OWED PROOF, in the task file's own words: *"`tests/test_the_returning_caller_is_told.py` passes and
would pass even if the assertion were weaker; the red-without proof is owed."* **And this project's own
rule: a guard that has never been seen to refuse is not a guard.**

WHAT IS REMOVED: the `delta_route` key from the `/api/v1/signal` response. *That one key is the entire
channel by which the paying subscriber can learn that `/api/v1/since` exists* -- a wallet cannot be
emailed, so a response body is the only way to tell a customer anything.

RUN:  python scripts/prove_the_guard_refuses.py
"""
import io
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
MAIN = "main.py"
TEST = "tests/test_the_returning_caller_is_told.py"

with io.open(MAIN, encoding="utf-8") as fh:
    original = fh.read()

# The block to remove: the key, its parenthesised string, and the trailing comma.
pattern = re.compile(
    r'\n        "delta_route": \(\n(?:.*?\n)*?        \),', re.M)
m = pattern.search(original)
if not m:
    raise SystemExit("could not locate the delta_route block -- the fix may have moved")
removed = m.group(0)
print("removing %d characters from %s:" % (len(removed), MAIN))
print(removed[:200] + "...")

broken = original.replace(removed, "", 1)
assert broken != original


def run_suite(label):
    r = subprocess.run([sys.executable, "-m", "pytest", TEST, "-q"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    tail = [l for l in (r.stdout or "").splitlines() if l.strip()][-3:]
    print("\n   %s -> exit %d" % (label, r.returncode))
    for line in tail:
        print("      " + line.strip()[:140])
    return r.returncode


try:
    print("\n" + "=" * 78)
    print("1. WITHOUT THE FIX")
    print("=" * 78)
    with io.open(MAIN, "w", encoding="utf-8", newline="") as fh:
        fh.write(broken)
    red = run_suite("guard with the fix removed")

    print("\n" + "=" * 78)
    print("2. WITH THE FIX RESTORED")
    print("=" * 78)
    with io.open(MAIN, "w", encoding="utf-8", newline="") as fh:
        fh.write(original)
    green = run_suite("guard with the fix in place")
finally:
    with io.open(MAIN, "w", encoding="utf-8", newline="") as fh:
        fh.write(original)
    print("\n   main.py restored from the in-memory copy")

print("\n" + "=" * 78)
print("VERDICT")
print("=" * 78)
if red != 0 and green == 0:
    print("   PROVEN: the guard REFUSES without the fix (exit %d) and passes with it (exit %d)." % (red, green))
    print("   A guard that has now been seen to refuse is a guard.")
else:
    print("   NOT PROVEN, and this must not be recorded as proof:")
    print("      without the fix: exit %d (a refusal was expected)" % red)
    print("      with the fix   : exit %d (success was expected)" % green)
