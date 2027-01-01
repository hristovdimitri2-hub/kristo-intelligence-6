"""Make the idle-link guard refuse, on purpose: restore the shipped behaviour and require a red.

THE RULE: **a guard that has never been seen to refuse is not a guard.** The claim in
`tests/test_shared_pg_link_bounds.py` is that *a shared Postgres link idle past the bound is rebuilt before
it is used* — and the failure it exists for is the night of 01.01.2027, when the first write after a
suspension blocked on a socket that had died while the process was frozen, held the one link for 272
seconds, and left `/health` degraded until a fresh deploy.

Disabling the check IS the shipped behaviour: the shipped `_pg_connection` looked at `closed` and `broken`
only, so a link idle for fifteen hours was handed straight to the caller. With the bound set out of reach,
the guard must go red — and if it stays green, the guard is measuring something other than the fix.

Run: python scripts/prove_the_link_guard_refuses.py
"""

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import pytest  # noqa: E402
import test_shared_pg_link_bounds as guard  # noqa: E402
from integrations import dashboard_store as ds  # noqa: E402


class _MonkeyPatch:
    """The two lines of pytest's monkeypatch this script needs, without pytest."""

    def __init__(self):
        self._undo = []

    def setattr(self, obj, name, value, raising=True):
        self._undo.append((obj, name, getattr(obj, name, None), hasattr(obj, name)))
        setattr(obj, name, value)

    def undo(self):
        for obj, name, old, existed in reversed(self._undo):
            if existed:
                setattr(obj, name, old)
            else:
                delattr(obj, name)
        self._undo = []


def refuses(label, run):
    try:
        run()
    except BaseException as exc:                                   # noqa: BLE001 — a failing test has refused
        kind = type(exc).__name__
        detail = str(exc).splitlines()[0][:90] if str(exc) else "(no message)"
        mark = "" if isinstance(exc, AssertionError) else "%s — " % kind
        print("REFUSED  %-52s %s%s" % (label, mark, detail))
        return True
    print("PASSED   %-52s <- the guard did NOT refuse; it is not a guard" % label)
    return False


def main() -> int:
    failures = []

    # 1. THE SHIPPED BODY, restored: `closed` and `broken` only, and no idle check at all.
    #
    #    *Moving the bound does not work, and that is the guard's own strength:* the test computes the stale
    #    age as `PG_IDLE_RECONNECT_SECONDS + 60`, so an out-of-reach bound moves the stale link with it and
    #    the guard still fires. **A guard that can be disabled by moving the number it reads is a guard
    #    about the number; this one is about the behaviour, so the behaviour is what has to be put back.**
    def the_shipped_behaviour():
        from integrations.dashboard_store import HistoryStore, PG_STATEMENT_TIMEOUT_MS

        original = HistoryStore._pg_connection

        def shipped(self):
            conn = self._pg_conn
            if conn is None or conn.closed or getattr(conn, "broken", False):
                with self._pg_conn_lock:
                    conn = self._pg_conn
                    if conn is None or conn.closed or getattr(conn, "broken", False):
                        conn = self._pg_open(PG_STATEMENT_TIMEOUT_MS)
                        self._pg_conn = conn
            return conn

        HistoryStore._pg_connection = shipped               # the defect, injected
        monkey = _MonkeyPatch()
        try:
            guard.test_a_link_idle_past_the_bound_is_rebuilt_before_it_is_used(monkey)
        finally:
            monkey.undo()
            HistoryStore._pg_connection = original

    # 2. The stamp removed = a link in constant use looks idle. The guard against a reconnect per poll
    #    must go red when nothing stamps the link as used.
    def no_stamp_on_use():
        store_calls = {}
        real_run = ds.HistoryStore._run

        def run_without_stamping(self, sql, params=(), fetch=""):
            before = getattr(self, "_pg_last_used", None)
            result = real_run(self, sql, params, fetch)
            self._pg_last_used = before           # the defect: the statement does not stamp the link
            return result

        ds.HistoryStore._run = run_without_stamping
        try:
            guard.test_every_statement_stamps_the_link_as_used()
        finally:
            ds.HistoryStore._run = real_run

    if not refuses("the shipped body: `closed` and `broken` only", the_shipped_behaviour):
        failures.append("idle link reused")
    if not refuses("a statement that does not stamp the link as used", no_stamp_on_use):
        failures.append("no use stamp")

    print()
    if failures:
        print("NOT PROVEN: %s" % ", ".join(failures))
        return 1
    print("Both refusals observed. The guard reads the idle link it claims to read.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
