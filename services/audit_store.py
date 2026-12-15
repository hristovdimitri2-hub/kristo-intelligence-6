"""A verdict that outlives the worker that computed it.

**WHY THIS FILE EXISTS, MEASURED.** The cheap tier's mechanism (`?cached=1`) shipped on 13.12, and it answers
from `_CACHE` — **a dict in the process.** With `AUDIT_CACHE_SECONDS = 900` that means a cheap check succeeds
only when a full audit of the same address happened in the last fifteen minutes **on the same worker**, which
in production is close to never.

**So the mechanism was real and the product was not:** *a cheap check that answers "not computed" almost every
time does not enter a loop; it only looks as though it could.* This is the store that makes it enter one.

**THE DESIGN RULE IS THE SAME ONE THE CACHE FOLLOWS.** A stored verdict carries the instant it was computed,
because a stale verdict that cannot say its age is worse than no verdict — it looks fresh. And a read that
fails returns `None` rather than raising: *an unavailable store is a missing answer, never a wrong one.*
"""
from __future__ import annotations

import json
import os
import sqlite3
import threading
from datetime import datetime, timezone
from typing import Optional

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_PATH = os.path.join(REPO, "data", "audit_store.sqlite3")

_LOCK = threading.Lock()

SCHEMA = """
CREATE TABLE IF NOT EXISTS audits (
    receiver    TEXT NOT NULL,
    days        INTEGER NOT NULL,
    computed_at TEXT NOT NULL,
    payload     TEXT NOT NULL,
    PRIMARY KEY (receiver, days)
);
"""


def _path() -> str:
    return os.getenv("KRISTO_AUDIT_STORE", DEFAULT_PATH)


def _connect(path: str = "") -> sqlite3.Connection:
    target = path or _path()
    os.makedirs(os.path.dirname(target), exist_ok=True)
    conn = sqlite3.connect(target, timeout=15)
    conn.row_factory = sqlite3.Row
    # WAL for the same reason the dashboard uses it: readers must not wait on a writer.
    try:
        conn.execute("PRAGMA journal_mode=WAL")
    except sqlite3.Error:
        pass
    conn.execute(SCHEMA)
    return conn


def save(receiver: str, days: int, payload: dict, *, path: str = "") -> bool:
    """Remember a verdict across workers. Returns False rather than raising: caching is an optimisation."""
    if not receiver or not isinstance(payload, dict):
        return False
    record = dict(payload)
    record.setdefault("computed_at", datetime.now(timezone.utc).isoformat(timespec="seconds"))
    try:
        with _LOCK, _connect(path) as conn:
            conn.execute(
                "INSERT INTO audits (receiver, days, computed_at, payload) VALUES (?, ?, ?, ?) "
                "ON CONFLICT(receiver, days) DO UPDATE SET computed_at=excluded.computed_at, "
                "payload=excluded.payload",
                (receiver.lower(), int(days), record["computed_at"], json.dumps(record)))
        return True
    except Exception:                                               # noqa: BLE001
        return False


def load(receiver: str, days: int, *, max_age_seconds: int = 0, path: str = "") -> Optional[dict]:
    """The stored verdict, or None. **None is a miss, never a guess.**

    `max_age_seconds = 0` means no expiry: the caller decides whether an old verdict is usable, and the
    payload carries `computed_at` so it can say how old it is. *A store that silently refuses old rows
    teaches the caller nothing; one that returns them with their date lets it choose.*
    """
    if not receiver:
        return None
    try:
        with _LOCK, _connect(path) as conn:
            row = conn.execute(
                "SELECT payload, computed_at FROM audits WHERE receiver = ? AND days = ?",
                (receiver.lower(), int(days))).fetchone()
    except Exception:                                               # noqa: BLE001
        return None
    if not row:
        return None
    if max_age_seconds:
        try:
            age = (datetime.now(timezone.utc)
                   - datetime.fromisoformat(str(row["computed_at"]).replace("Z", "+00:00"))).total_seconds()
            if age > max_age_seconds:
                return None
        except Exception:                                           # noqa: BLE001
            return None
    try:
        payload = json.loads(row["payload"])
    except Exception:                                               # noqa: BLE001
        return None
    return payload if isinstance(payload, dict) else None


def clear(*, path: str = "") -> bool:
    """Forget every stored verdict. **For tests that reason about caching explicitly.**

    A test that clears the in-process cache and then asserts the engine was reached is asserting that the
    cache is the ONLY place a verdict lives — which stopped being true when the store was added. *A cache test
    must be able to clear every cache, or it is testing one of them.*
    """
    try:
        with _LOCK, _connect(path) as conn:
            conn.execute("DELETE FROM audits")
        return True
    except Exception:                                               # noqa: BLE001
        return False
