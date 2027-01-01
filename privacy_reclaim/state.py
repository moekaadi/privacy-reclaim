"""SQLite state: request history, state machine, dedup, rate limits, recovery."""

from __future__ import annotations

import datetime
import os
import sqlite3
from pathlib import Path
from typing import Callable

from . import paths

SCHEMA_VERSION = 1

REQUEST_STATES = (
    "pending",
    "sending",
    "opened",
    "sent",
    "delivery_uncertain",
    "failed",
    "manual_required",
    "manual_done",
    "removal_confirmed",
)
REQUEST_TYPES = ("email", "manual_form", "self_service")

# States that block a duplicate request for the same (profile, endpoint, type).
BLOCKING_STATES = (
    "sending",
    "sent",
    "delivery_uncertain",
    "manual_required",
    "manual_done",
    "removal_confirmed",
)

# Legal transitions per the plan. Any transition not listed here is rejected.
LEGAL_TRANSITIONS: dict[str, frozenset[str]] = {
    "pending": frozenset({"sending", "failed"}),
    "sending": frozenset({"sent", "delivery_uncertain", "failed"}),
    "opened": frozenset({"sent"}),
    "failed": frozenset({"sending"}),
    "manual_required": frozenset({"manual_done"}),
    "manual_done": frozenset({"removal_confirmed"}),
    "sent": frozenset({"removal_confirmed"}),
    # delivery_uncertain -> sent|failed is reserved for resolve_uncertain().
    "delivery_uncertain": frozenset(),
    "removal_confirmed": frozenset(),
}

_SCHEMA = """
CREATE TABLE IF NOT EXISTS requests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    profile_id TEXT NOT NULL,
    service_id TEXT NOT NULL,
    country TEXT NOT NULL,
    request_type TEXT NOT NULL,
    endpoint TEXT NOT NULL,
    state TEXT NOT NULL,
    error_code TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS send_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sent_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""


class StateError(ValueError):
    """Raised on an illegal state transition or malformed state operation."""


def _normalize_endpoint(endpoint: str) -> str:
    return endpoint.strip().lower()


def _to_local_date(value: datetime.datetime) -> datetime.date:
    """Return the local calendar date of ``value`` (naive values are local)."""
    if value.tzinfo is None:
        return value.date()
    return value.astimezone().date()


def _parse_utc_stored(value: str) -> datetime.datetime:
    """Parse a persisted UTC ISO timestamp into an aware datetime."""
    parsed = datetime.datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=datetime.timezone.utc)
    return parsed


class StateDB:
    """Persistent request state with an injectable clock for tests."""

    def __init__(
        self,
        db_path: Path,
        now_fn: Callable[[], datetime.datetime] = lambda: datetime.datetime.now(),
    ) -> None:
        self.db_path = Path(db_path)
        self.now_fn = now_fn
        paths.ensure_state_dir(self.db_path.parent)
        self._conn = sqlite3.connect(str(self.db_path), timeout=10)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()
        try:
            os.chmod(self.db_path, 0o600)
        except OSError:
            pass

    def _init_schema(self) -> None:
        with self._conn:
            self._conn.executescript(_SCHEMA)
            self._conn.execute(
                "INSERT OR IGNORE INTO meta(key, value) VALUES (?, ?)",
                ("schema_version", str(SCHEMA_VERSION)),
            )

    def _now_iso(self) -> str:
        return self.now_fn().isoformat()

    def record_request(
        self,
        profile_id: str,
        service_id: str,
        country: str,
        request_type: str,
        endpoint: str,
        state: str = "pending",
    ) -> int:
        if state not in REQUEST_STATES:
            raise StateError(f"unknown request state '{state}'")
        if request_type not in REQUEST_TYPES:
            raise StateError(f"unknown request type '{request_type}'")
        now = self._now_iso()
        with self._conn:
            cursor = self._conn.execute(
                "INSERT INTO requests "
                "(profile_id, service_id, country, request_type, endpoint, "
                "state, error_code, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, ?, ?, NULL, ?, ?)",
                (
                    profile_id,
                    service_id,
                    country,
                    request_type,
                    endpoint,
                    state,
                    now,
                    now,
                ),
            )
            return int(cursor.lastrowid)

    def _get_state(self, row_id: int) -> str:
        row = self._conn.execute(
            "SELECT state FROM requests WHERE id = ?", (row_id,)
        ).fetchone()
        if row is None:
            raise StateError(f"request row {row_id} does not exist")
        return row["state"]

    def transition(
        self,
        row_id: int,
        new_state: str,
        error_code: str | None = None,
    ) -> None:
        if new_state not in REQUEST_STATES:
            raise StateError(f"unknown request state '{new_state}'")
        current = self._get_state(row_id)
        allowed = LEGAL_TRANSITIONS.get(current, frozenset())
        if new_state not in allowed:
            raise StateError(
                f"illegal transition {current} -> {new_state} for row {row_id}"
            )
        with self._conn:
            self._conn.execute(
                "UPDATE requests SET state = ?, error_code = ?, updated_at = ? "
                "WHERE id = ?",
                (new_state, error_code, self._now_iso(), row_id),
            )

    def already_requested(
        self, profile_id: str, endpoint: str, request_type: str
    ) -> bool:
        placeholders = ",".join("?" for _ in BLOCKING_STATES)
        row = self._conn.execute(
            "SELECT 1 FROM requests WHERE profile_id = ? "
            "AND LOWER(TRIM(endpoint)) = ? AND request_type = ? "
            f"AND state IN ({placeholders}) LIMIT 1",
            (
                profile_id,
                _normalize_endpoint(endpoint),
                request_type,
                *BLOCKING_STATES,
            ),
        ).fetchone()
        return row is not None

    def sends_today(self) -> int:
        today = _to_local_date(self.now_fn())
        count = 0
        rows = self._conn.execute("SELECT sent_at FROM send_log").fetchall()
        for row in rows:
            try:
                sent_local_date = _to_local_date(
                    _parse_utc_stored(row["sent_at"]).astimezone()
                )
            except (ValueError, TypeError):
                continue
            if sent_local_date == today:
                count += 1
        return count

    def seconds_since_last_send(self) -> float:
        row = self._conn.execute(
            "SELECT sent_at FROM send_log ORDER BY id DESC LIMIT 1"
        ).fetchone()
        if row is None:
            return float("inf")
        last = _parse_utc_stored(row["sent_at"])
        now = self.now_fn()
        if now.tzinfo is None:
            now = now.astimezone()
        return (now - last).total_seconds()

    def record_send(self) -> None:
        now = self.now_fn()
        if now.tzinfo is None:
            now = now.astimezone()
        utc_iso = now.astimezone(datetime.timezone.utc).isoformat()
        with self._conn:
            self._conn.execute(
                "INSERT INTO send_log(sent_at) VALUES (?)", (utc_iso,)
            )

    def recover_interrupted(self) -> int:
        now = self._now_iso()
        with self._conn:
            cursor = self._conn.execute(
                "UPDATE requests SET state = 'delivery_uncertain', "
                "error_code = 'interrupted', updated_at = ? "
                "WHERE state = 'sending'",
                (now,),
            )
            return int(cursor.rowcount)

    def _transition_many(
        self,
        profile_id: str,
        service_id: str,
        from_states: tuple[str, ...],
        to_state: str,
    ) -> int:
        placeholders = ",".join("?" for _ in from_states)
        now = self._now_iso()
        with self._conn:
            cursor = self._conn.execute(
                "UPDATE requests SET state = ?, updated_at = ? "
                "WHERE profile_id = ? AND service_id = ? "
                f"AND state IN ({placeholders})",
                (to_state, now, profile_id, service_id, *from_states),
            )
            return int(cursor.rowcount)

    def complete_manual(self, profile_id: str, service_id: str) -> int:
        return self._transition_many(
            profile_id, service_id, ("manual_required",), "manual_done"
        )

    def confirm_removal(self, profile_id: str, service_id: str) -> int:
        return self._transition_many(
            profile_id,
            service_id,
            ("sent", "manual_done"),
            "removal_confirmed",
        )

    def mark_sent(self, profile_id: str, service_id: str) -> int:
        return self._transition_many(
            profile_id, service_id, ("opened",), "sent"
        )

    def resolve_uncertain(
        self, profile_id: str, service_id: str, outcome: str
    ) -> int:
        if outcome not in ("sent", "failed"):
            raise StateError(
                f"resolve outcome must be 'sent' or 'failed' (got {outcome!r})"
            )
        return self._transition_many(
            profile_id, service_id, ("delivery_uncertain",), outcome
        )

    def history(self, profile_id: str | None = None) -> list[dict]:
        columns = (
            "id",
            "service_id",
            "country",
            "request_type",
            "endpoint",
            "state",
            "error_code",
            "created_at",
            "updated_at",
        )
        if profile_id is None:
            rows = self._conn.execute(
                f"SELECT {', '.join(columns)} FROM requests ORDER BY id"
            ).fetchall()
        else:
            rows = self._conn.execute(
                f"SELECT {', '.join(columns)} FROM requests "
                "WHERE profile_id = ? ORDER BY id",
                (profile_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    def close(self) -> None:
        try:
            self._conn.close()
        except Exception:
            pass
