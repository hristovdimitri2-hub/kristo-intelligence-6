"""Make the Router's guard refuse, on purpose: two ways, and both are the code as it was.

THE RULE: **a guard that has never been seen to refuse is not a guard.** The claims in
`tests/test_the_router_key_opens_one_door.py` are that a sold tool REFUSES a call without Glama's key and
SERVES one with it. *Neither claim is worth anything unless disabling the mechanism turns the test red*, and
both injections below are the behaviour that shipped before this change:

1. **Nothing on sale** (`GLAMA_SOLD_TOOLS` empty) — the code before the change, which knew nothing about a
   Router. The refusal test must go red.
2. **The key does not match** (`_is_glama_request` always False) — the key arrives and opens nothing. The
   serve test must go red.

Run: python scripts/prove_the_router_guard_refuses.py
"""

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import test_the_router_key_opens_one_door as guard  # noqa: E402
from app.blueprints import discovery  # noqa: E402


class _MonkeyPatch:
    """The two lines of pytest's monkeypatch this script needs, without pytest."""

    def __init__(self):
        self._undo = []

    def setattr(self, obj, name, value, raising=True):
        self._undo.append((obj, name, getattr(obj, name, None), hasattr(obj, name)))
        setattr(obj, name, value)

    def delenv(self, name, raising=True):
        import os
        self._undo.append((os.environ, name, os.environ.get(name), name in os.environ))
        os.environ.pop(name, None)

    def setenv(self, name, value):
        import os
        self._undo.append((os.environ, name, os.environ.get(name), name in os.environ))
        os.environ[name] = value

    def undo(self):
        for obj, name, old, existed in reversed(self._undo):
            if existed:
                setattr(obj, name, old)
            else:
                try:
                    delattr(obj, name)
                except AttributeError:
                    pass
        self._undo = []


def refuses(label, run):
    """A refusal is an ASSERTION from the guard, and nothing else.

    *The first version of this function counted `AttributeError` as a refusal* — it had called a test whose
    name was mistyped, so the harness crashed and the proof reported success. **An error is not a refusal:
    a checker that fails on everything is a checker to doubt before it is a checker to trust.** So only
    `AssertionError` counts, and anything else is printed as what it is and failed.
    """
    try:
        run()
    except AssertionError as exc:
        detail = str(exc).splitlines()[0][:100] if str(exc) else "(no message)"
        print("REFUSED  %-52s %s" % (label, detail))
        return True
    except BaseException as exc:                                   # noqa: BLE001
        print("ERROR    %-52s %s: %s — not a refusal, the harness broke"
              % (label, type(exc).__name__, str(exc).splitlines()[0][:80] if str(exc) else ""))
        return False
    print("PASSED   %-52s <- the guard did NOT refuse; it is not a guard" % label)
    return False


def main() -> int:
    failures = []

    # 1. Nothing on sale: the shipped code, which had never heard of a Router.
    def nothing_on_sale():
        monkey = _MonkeyPatch()
        monkey.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
        monkey.setenv("GLAMA_KEY", guard.ROUTER_TEST_KEY)
        monkey.setattr(discovery, "GLAMA_SOLD_TOOLS", frozenset())    # the defect, injected
        try:
            guard.test_a_sold_tool_without_the_key_is_refused_as_a_tool_error(guard_client())
        finally:
            monkey.undo()

    def guard_client():
        import main
        main._free_tier_usage.clear()
        main._free_tier_usage["127.0.0.1"] = 999
        return main.app.test_client()

    # 2. The key arrives and opens nothing.
    def the_key_opens_nothing():
        monkey = _MonkeyPatch()
        monkey.setenv("KRISTO_DISABLE_BACKGROUND_THREADS", "true")
        monkey.setenv("GLAMA_KEY", guard.ROUTER_TEST_KEY)
        monkey.setattr(discovery, "GLAMA_SOLD_TOOLS", frozenset({guard.SOLD_TOOL}))
        import main
        monkey.setattr(main, "_is_glama_request", lambda: False, raising=False)  # the defect, injected
        try:
            guard.test_a_sold_tool_with_the_key_is_served_and_charges_nothing(
                guard_client(), _Recorder())
        finally:
            monkey.undo()

    class _Recorder:
        def setattr(self, obj, name, value, raising=True):
            setattr(obj, name, value)

    if not refuses("nothing on sale (the code before the change)", nothing_on_sale):
        failures.append("refusal absent when nothing is on sale")
    if not refuses("a key that arrives and opens nothing", the_key_opens_nothing):
        failures.append("serve leg did not depend on the key")

    print()
    if failures:
        print("NOT PROVEN: %s" % ", ".join(failures))
        return 1
    print("Both refusals observed. The guard refuses without the key and serves with it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
