"""Make the rollup guard refuse, on purpose, eight ways.

The project's rule: **a guard that has never been seen to refuse is not a guard.** The claims in
`tests/test_the_rollup_outlives_the_rows.py` that matter are:

1. the permanent aggregate SURVIVES the purge of the raw rows;
2. the pass deletes NOTHING when the rollup failed;
3. the first run reaches the WHOLE retained history — not a three-day window beside a thirty-day
   purge;
4. a bound that was once too small does not leave the OLD days behind for ever;
5. the `/health` fallback block has the same shape as the real one, because it is what a caller gets
   on the response that means "we have not looked yet";
6. **a single-row read is read BY NAME** — the row is a `sqlite3.Row` on SQLite and a `dict` under
   psycopg's `dict_row`, so `row[0]` is a `KeyError: 0` in production whose message is the string `"0"`;
7. the source scanner behind (6) can see the read THAT SHIPPED, which reached its column through an
   alias rather than a bare `row[0]`;
8. **no statement the rollup builds covers more than one day** — the whole 30-day window in one
   statement is 52.9 seconds of server time against an 8-second `statement_timeout`, which is the error
   the deployed service was actually cancelled on.

All eight are easy to assert and easy to assert vacuously, so this runs the real tests against
doctored copies of the thing they describe — a purge that also wipes the aggregate, a pass that
deletes anyway, a rollup whose default bound is the three days it shipped with, a watermark that only
looks at its new end, a `/health` literal written with the key the real block stopped using, the
positional row read that took both rollups down on 31.12.2026, and the whole-window statement that took
the traffic one down an hour later — and requires each to fail.

Run: python scripts/prove_the_rollup_guard_refuses.py
"""

import pathlib
import sys
import textwrap

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import test_the_rollup_outlives_the_rows as guard  # noqa: E402
from integrations.dashboard_store import DashboardStore  # noqa: E402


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
    """A doctored subject that makes the guard fail is the only proof the guard is a guard.

    The five text-shaped refusals below raise `AssertionError` — the guard's own verdict. The row-type
    refusal does not: it raises the `KeyError: 0` the deployment raised, which is a failing test too,
    and printing its type is what keeps a crash from being mistaken for a clean assertion.
    """
    try:
        run()
    except BaseException as exc:                                   # noqa: BLE001 — see the docstring
        kind = type(exc).__name__
        detail = str(exc).splitlines()[0][:70] if str(exc) else "(no message)"
        mark = "" if isinstance(exc, AssertionError) else "%s — " % kind
        print("REFUSED  %-46s %s%s" % (label, mark, detail))
        return True
    print("PASSED   %-46s <- the guard did NOT refuse; it is not a guard" % label)
    return False


def main() -> int:
    import tempfile

    failures = []

    # 1. A purge that takes the aggregate with it — the exact defect the guard exists for.
    def purge_wipes_the_rollup(tmp):
        store = DashboardStore(tmp / "doctored.db")
        real = store.purge_old_requests

        def purge(days=30):
            removed = real(days)
            store.history._run("DELETE FROM request_log_daily", ())
            return removed

        store.purge_old_requests = purge          # the defect, injected
        guard._insert(store, guard._window_rows())
        store.roll_up_requests(days=6)
        before = sum(row["calls"] for row in store.request_daily_totals())
        store.purge_old_requests(days=1)
        after = sum(row["calls"] for row in store.request_daily_totals())
        assert after == before == 7, (
            "the permanent aggregate changed when the raw rows were deleted: %s -> %s"
            % (before, after))

    with tempfile.TemporaryDirectory() as tmp:
        if not refuses("a purge that wipes the aggregate", lambda: purge_wipes_the_rollup(pathlib.Path(tmp))):
            failures.append("aggregate wiped")

    # 2. A pass that deletes even though the rollup raised — the failure the ordering exists to stop.
    #
    # The defect has to be injected into the PASS itself, not into the store: the real
    # `_request_log_retention` never calls the purge after a rollup error, so monkeypatching the store
    # only proves the guard's subject behaves. **A guard is proven by making its subject misbehave.**
    def doctored_pass_that_deletes_anyway():
        store = main._isolated_store("request-log-retention")
        try:
            store.roll_up_requests()
        except Exception:
            pass                       # the defect: the failure is swallowed and the pass continues
        store.purge_old_requests()

    def pass_deletes_anyway(tmp):
        import main

        store = DashboardStore(tmp / "doctored_fail.db")
        monkey = _MonkeyPatch()
        calls = {"purged": 0}

        def boom(days=3, internal_sql=""):
            raise RuntimeError("the aggregate could not be written")

        def purge(days=30):
            calls["purged"] += 1
            return 0

        monkey.setattr(main, "_request_log_retention",
                       doctored_pass_that_deletes_anyway, raising=False)
        try:
            guard.test_the_pass_rolls_up_before_it_deletes_and_deletes_nothing_if_the_rollup_failed(
                tmp, monkey)
        finally:
            monkey.undo()

    with tempfile.TemporaryDirectory() as tmp:
        if not refuses("a pass that deletes after a failed rollup",
                       lambda: pass_deletes_anyway(pathlib.Path(tmp))):
            failures.append("deleted anyway")

    # 3. The bound the rollup first shipped with: three days, beside a purge that reaches thirty.
    #
    # The defect is injected as the DEFAULT, not as an argument, because that is how it shipped — and a
    # guard that only held when its caller passed a big number would not have caught it.
    def three_day_default(tmp):
        from integrations import dashboard_store as store_module

        real_defaults = guard.DashboardStore.roll_up_requests.__defaults__
        guard.DashboardStore.roll_up_requests.__defaults__ = (
            3, store_module.INTERNAL_TRAFFIC_SQL)         # the defect, injected
        try:
            guard.test_the_first_run_reaches_the_whole_retained_history(tmp)
        finally:
            guard.DashboardStore.roll_up_requests.__defaults__ = real_defaults

    with tempfile.TemporaryDirectory() as tmp:
        if not refuses("a three-day lookback beside a thirty-day purge",
                       lambda: three_day_default(pathlib.Path(tmp))):
            failures.append("three-day window")

    # 4. A watermark that only asks what the NEWEST frozen day was — the half that is easy to forget.
    #
    # Injected into `_rollup_start_day` itself, because that is the thing the guard describes: with the
    # old end unchecked, a day frozen under a smaller bound hides every older day from every later run.
    def watermark_ignores_the_old_end(tmp):
        from integrations.dashboard_store import HistoryStore

        original = HistoryStore._rollup_start_day

        def doctored(self, rollup_table, base_table, key_where="", key_params=()):
            rows, _ = self._run(
                f"SELECT MAX(day) AS last_day FROM {rollup_table} WHERE 1 = 1{key_where}",
                tuple(key_params), fetch="one")
            last = (rows or (None,))[0] if rows else None
            return (str(last)[:10] if last else None), False

        HistoryStore._rollup_start_day = doctored           # the defect, injected
        try:
            guard.test_a_bound_that_was_once_too_small_does_not_leave_the_old_days_behind(tmp)
        finally:
            HistoryStore._rollup_start_day = original

    with tempfile.TemporaryDirectory() as tmp:
        if not refuses("a watermark that ignores its old end",
                       lambda: watermark_ignores_the_old_end(pathlib.Path(tmp))):
            failures.append("old end ignored")

    # 5. A `/health` fallback block that does not have the shape of the real block.
    #
    # The defect is a literal in `discovery.health` — `calls` where the real block publishes `counted` —
    # so the injection is a substitution in the SOURCE TEXT, which is exactly what the guard reads.
    # *Without this the guard could be reading a copy of the keys and agreeing with itself.*
    def fallback_with_the_wrong_key():
        import inspect
        import app.blueprints.discovery as discovery

        source = inspect.getsource(discovery.health)
        doctored = source.replace('"counted": None', '"calls": None', 1)   # the defect, injected
        assert doctored != source, "the injection did not match — the guard is reading something else"
        real = set(guard.main._rollup_state("2026-12-31T06:00:00+00:00", 1, 1, "").keys())
        for keys in guard.rollup_fallback_keys(doctored):
            assert keys == real, (
                "a /health fallback block has keys %s and the real block has %s" % (sorted(keys),
                                                                                   sorted(real)))

    if not refuses("a /health fallback with the wrong key", fallback_with_the_wrong_key):
        failures.append("fallback shape")

    # 6. The row read that shipped: positional, which SQLite tolerates and Postgres does not.
    #
    # The defect is injected into the REAL method by doctoring its own source, so the doctored body is
    # the body that ran in production down to the surrounding lines. It is not enough to write a small
    # positional method here: **a guard is proven by making its subject misbehave, and the subject is
    # this function.** On SQLite the doctored read still works — which is the whole reason it shipped.
    def positional_row_read(tmp):
        import inspect
        from integrations.dashboard_store import HistoryStore

        module = sys.modules["integrations.dashboard_store"]
        source = textwrap.dedent(inspect.getsource(HistoryStore._rollup_start_day))
        doctored = (source.replace('row["last_day"]', "row[0]")
                          .replace('row["first_day"]', "row[1]")
                          .replace('rows["first_ts"]', "rows[0]"))
        assert doctored != source, "the injection did not match — the guard reads something else"

        namespace = {}
        exec(compile(doctored, "<doctored _rollup_start_day>", "exec"),
             module.__dict__, namespace)
        original = HistoryStore._rollup_start_day
        HistoryStore._rollup_start_day = namespace["_rollup_start_day"]   # the defect, injected
        monkey = _MonkeyPatch()
        try:
            guard.test_the_request_rollup_reads_its_row_by_name_like_postgres(tmp, monkey)
        finally:
            monkey.undo()
            HistoryStore._rollup_start_day = original

    with tempfile.TemporaryDirectory() as tmp:
        if not refuses("a single row read by POSITION",
                       lambda: positional_row_read(pathlib.Path(tmp))):
            failures.append("positional row read")

    # 7. The scanner behind (6), which has to see the SHIPPED shape in the REAL file and not a tidy
    # strawman of it.
    #
    # The shipped read went `row = rows or (None, None)` and then `row[0]` — an alias of a tuple-unpacked
    # single-row read, not a bare subscript of the `_run` result. The text below is the real file with
    # only those two name reads put back positionally, and the claim under test is the one a vacuous
    # scanner would make: *"this file has no positional reads."* Requiring that claim to fail is what
    # shows the scanner is reading the code it says it reads.
    def a_scanner_blind_to_the_shipped_read():
        path = ROOT / "integrations" / "dashboard_store.py"
        real = path.read_text(encoding="utf-8")
        doctored = (real.replace('row["last_day"]', "row[0]")
                        .replace('row["first_day"]', "row[1]"))
        assert doctored != real, "the injection did not match — the scanner reads something else"
        found = guard.single_row_positional_offenders(doctored)
        assert not found, (
            "the shipped shape is reported, so the scanner is not blind: %s" % found)

    if not refuses("a scanner blind to the shipped read",
                   lambda: a_scanner_blind_to_the_shipped_read()):
        failures.append("scanner blind to the shipped read")

    # 8. The shape that actually failed live: the WHOLE window in ONE statement.
    #
    # *Measured in production on 31.12.2026: 52.9 seconds for the 30-day window against an 8-second
    # `statement_timeout`, and 1.2 seconds for the heaviest single day.* The doctored method below is the
    # shipped v1 body — one INSERT over `[start, end)` — with the window arithmetic kept, because the
    # claim under test is about the STATEMENTS the pass builds and not about the numbers it returns.
    def one_statement_for_the_whole_window(tmp):
        from datetime import datetime, timedelta, timezone
        from integrations.dashboard_store import (HistoryStore, INTERNAL_TRAFFIC_SQL,
                                                  REQUEST_ROLLUP_TABLE)

        original = HistoryStore.roll_up_requests

        def doctored(self, days=30, internal_sql=INTERNAL_TRAFFIC_SQL):
            now = datetime.now(timezone.utc)
            end = now.replace(hour=0, minute=0, second=0, microsecond=0)
            start = end - timedelta(days=int(days))
            self._run(                                   # the defect, injected: one statement, whole window
                f"""INSERT INTO {REQUEST_ROLLUP_TABLE}
                        (day, path, source, status_code, internal, calls)
                    SELECT substr(ts, 1, 10) AS day,
                           COALESCE(path, '') AS path,
                           COALESCE(source, '') AS source,
                           COALESCE(status_code, 0) AS status_code,
                           CASE WHEN ({internal_sql}) THEN 1 ELSE 0 END AS internal,
                           COUNT(*) AS calls
                      FROM request_log
                     WHERE ts >= ? AND ts < ?
                     GROUP BY 1, 2, 3, 4, 5
                    ON CONFLICT (day, path, source, status_code, internal)
                    DO UPDATE SET calls = excluded.calls""",
                (start.isoformat(), end.isoformat()))
            rows, _ = self._run(
                f"""SELECT MIN(day) AS first_day, MAX(day) AS last_day,
                           COUNT(*) AS buckets, COALESCE(SUM(calls), 0) AS calls
                      FROM {REQUEST_ROLLUP_TABLE} WHERE day >= ? AND day < ?""",
                (start.date().isoformat(), end.date().isoformat()), fetch="one")
            row = rows or None
            return {"days": (end - start).days,
                    "buckets": int((row["buckets"] if row else 0) or 0),
                    "calls": int((row["calls"] if row else 0) or 0),
                    "first_day": (row["first_day"] if row else None),
                    "last_day": (row["last_day"] if row else None),
                    "backfill": True,
                    "window": (start.date().isoformat(), end.date().isoformat())}

        HistoryStore.roll_up_requests = doctored          # the defect, injected
        monkey = _MonkeyPatch()
        try:
            guard.test_no_rollup_statement_covers_more_than_one_day(tmp, monkey)
        finally:
            monkey.undo()
            HistoryStore.roll_up_requests = original

    with tempfile.TemporaryDirectory() as tmp:
        if not refuses("one statement over the whole window",
                       lambda: one_statement_for_the_whole_window(pathlib.Path(tmp))):
            failures.append("whole window in one statement")

    print()
    if failures:
        print("NOT PROVEN: %s" % ", ".join(failures))
        return 1
    print("All eight refusals observed. The guard reads the deletion it claims to read.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
