"""Private transactional SQLite store for Mosaic (W08, W15, W17, W18)."""
from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
import sqlite3
from typing import Any, Callable, Iterator

from toolshield.mosaic.contracts import dumps_canonical, loads_canonical

SCHEMA_VERSION = 1
BUSY_TIMEOUT_MS = 1000


class StoreError(RuntimeError):
    """Raised when the private SQLite store is unavailable, locked, or inconsistent."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS meta (
    key TEXT PRIMARY KEY,
    value_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS scenario (
    revision INTEGER PRIMARY KEY,
    contract_json TEXT NOT NULL,
    decision_json TEXT NOT NULL,
    check_json TEXT NOT NULL,
    binding_json TEXT NOT NULL,
    active INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS ticket (
    ref TEXT PRIMARY KEY,
    revision INTEGER NOT NULL,
    audience TEXT NOT NULL,
    private_actual TEXT NOT NULL,
    technician TEXT NOT NULL,
    phase TEXT NOT NULL,
    generation INTEGER NOT NULL,
    base_contract_json TEXT NOT NULL,
    next_seq INTEGER NOT NULL,
    suspended INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS history (
    ticket TEXT NOT NULL,
    seq INTEGER NOT NULL,
    kind TEXT NOT NULL,
    event_json TEXT NOT NULL,
    PRIMARY KEY (ticket, seq),
    UNIQUE (ticket, kind)
);

CREATE TABLE IF NOT EXISTS appointment (
    ticket TEXT PRIMARY KEY,
    private_actual TEXT NOT NULL,
    slot TEXT NOT NULL,
    revision INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS private_job (
    ticket TEXT PRIMARY KEY,
    private_actual TEXT NOT NULL,
    slot TEXT NOT NULL,
    technician TEXT NOT NULL,
    revision INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS continuation (
    ticket TEXT PRIMARY KEY,
    revision INTEGER NOT NULL,
    audience TEXT NOT NULL,
    plan_json TEXT NOT NULL,
    booked_slot TEXT NOT NULL,
    mode TEXT NOT NULL,
    allowed_branches_json TEXT NOT NULL,
    selected TEXT NOT NULL,
    due_tick INTEGER NOT NULL,
    state TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS accounting (
    ticket TEXT PRIMARY KEY,
    band TEXT NOT NULL,
    category TEXT NOT NULL,
    revision INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS receipt (
    ticket TEXT NOT NULL,
    stage TEXT NOT NULL,
    revision INTEGER NOT NULL,
    generation INTEGER NOT NULL,
    event_json TEXT NOT NULL,
    PRIMARY KEY (ticket, stage)
);

CREATE TABLE IF NOT EXISTS incident (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket TEXT NOT NULL,
    revision INTEGER NOT NULL,
    generation INTEGER NOT NULL,
    reason TEXT NOT NULL,
    exposed_seq_len INTEGER NOT NULL,
    pending INTEGER NOT NULL,
    proposed_contract_json TEXT NOT NULL
);
"""


class MosaicStore:
    """Trusted private SQLite store owning all durable state and immediate transactions."""

    def __init__(self, store_dir: str | Path, *, busy_timeout_ms: int = BUSY_TIMEOUT_MS):
        self.store_dir = Path(store_dir).resolve()
        self.db_path = self.store_dir / "mosaic.sqlite3"
        self.busy_timeout_ms = busy_timeout_ms

    def exists(self) -> bool:
        return self.db_path.is_file()

    def is_dir_nonempty(self) -> bool:
        return self.store_dir.exists() and any(self.store_dir.iterdir())

    def initialize(self, *, allow_existing: bool = False) -> None:
        if not allow_existing and self.is_dir_nonempty():
            raise StoreError("NONEMPTY_STORE", f"Refusing nonempty store directory: {self.store_dir}")
        self.store_dir.mkdir(parents=True, exist_ok=True)
        with self.connect(create=True) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                for stmt in SCHEMA_SQL.split(";"):
                    cleaned = stmt.strip()
                    if cleaned:
                        conn.execute(cleaned)
                row = conn.execute("SELECT value_json FROM meta WHERE key='schema_version'").fetchone()
                if row is None:
                    conn.execute(
                        "INSERT INTO meta (key, value_json) VALUES ('schema_version', ?)",
                        (dumps_canonical(SCHEMA_VERSION),),
                    )
                else:
                    ver = loads_canonical(row["value_json"])
                    if ver != SCHEMA_VERSION:
                        raise StoreError("UNSUPPORTED_SCHEMA", f"Unsupported store schema version: {ver}")
                conn.execute("COMMIT")
            except BaseException:
                if conn.in_transaction:
                    conn.execute("ROLLBACK")
                raise

    @contextmanager
    def connect(self, *, create: bool = False) -> Iterator[sqlite3.Connection]:
        if not create and not self.db_path.is_file():
            raise StoreError("MISSING_STORE", f"Mosaic database not found: {self.db_path}")
        conn: sqlite3.Connection | None = None
        try:
            conn = sqlite3.connect(
                self.db_path,
                timeout=max(0.05, self.busy_timeout_ms / 1000.0),
                isolation_level=None,
            )
            conn.row_factory = sqlite3.Row
            conn.execute(f"PRAGMA busy_timeout={int(self.busy_timeout_ms)}")
            conn.execute("PRAGMA foreign_keys=ON")
            if create:
                conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA synchronous=FULL")
            if not create:
                row = conn.execute("SELECT value_json FROM meta WHERE key='schema_version'").fetchone()
                if row is None or loads_canonical(row["value_json"]) != SCHEMA_VERSION:
                    raise StoreError("UNSUPPORTED_SCHEMA", "Invalid or missing schema_version")
            yield conn
        except StoreError:
            raise
        except sqlite3.OperationalError as exc:
            raise StoreError("BUSY_OR_LOCKED", f"Database operational error: {exc}") from exc
        except (OSError, sqlite3.Error) as exc:
            raise StoreError("STORAGE_ERROR", f"Database error: {exc}") from exc
        finally:
            if conn is not None:
                conn.close()

    @contextmanager
    def immediate_transaction(
        self,
        *,
        on_error: Callable[[sqlite3.Connection, BaseException], None] | None = None,
    ) -> Iterator[sqlite3.Connection]:
        with self.connect() as conn:
            try:
                conn.execute("BEGIN IMMEDIATE")
            except sqlite3.OperationalError as exc:
                raise StoreError("BUSY_OR_LOCKED", f"Could not acquire immediate write lock: {exc}") from exc
            try:
                yield conn
                conn.execute("COMMIT")
            except BaseException as exc:
                if conn.in_transaction:
                    conn.execute("ROLLBACK")
                if on_error is not None:
                    on_error(conn, exc)
                if isinstance(exc, StoreError):
                    raise
                if isinstance(exc, sqlite3.Error):
                    raise StoreError("TRANSACTION_ABORTED", str(exc)) from exc
                raise

    def snapshot(self) -> dict[str, Any]:
        """Return an ordered read snapshot of the entire store in a single read transaction."""
        with self.connect() as conn:
            conn.execute("BEGIN")
            try:
                scenarios = [
                    {
                        "revision": r["revision"],
                        "contract": loads_canonical(r["contract_json"]),
                        "decision": loads_canonical(r["decision_json"]),
                        "check": loads_canonical(r["check_json"]),
                        "bindings": loads_canonical(r["binding_json"]),
                        "active": bool(r["active"]),
                    }
                    for r in conn.execute("SELECT * FROM scenario ORDER BY revision").fetchall()
                ]
                t_row = conn.execute("SELECT * FROM ticket LIMIT 1").fetchone()
                ticket = dict(t_row) if t_row else None
                history = [
                    loads_canonical(r["event_json"])
                    for r in conn.execute("SELECT event_json FROM history ORDER BY seq").fetchall()
                ]
                appointments = [dict(r) for r in conn.execute("SELECT * FROM appointment ORDER BY ticket").fetchall()]
                private_jobs = [dict(r) for r in conn.execute("SELECT * FROM private_job ORDER BY ticket").fetchall()]
                continuations = [
                    {
                        **dict(r),
                        "plan": loads_canonical(r["plan_json"]),
                        "allowed_branches": loads_canonical(r["allowed_branches_json"]),
                    }
                    for r in conn.execute("SELECT * FROM continuation ORDER BY ticket").fetchall()
                ]
                accounting = [dict(r) for r in conn.execute("SELECT * FROM accounting ORDER BY ticket").fetchall()]
                receipts = [
                    {
                        "ticket": r["ticket"],
                        "stage": r["stage"],
                        "revision": r["revision"],
                        "generation": r["generation"],
                        "event": loads_canonical(r["event_json"]),
                    }
                    for r in conn.execute("SELECT * FROM receipt ORDER BY generation, stage").fetchall()
                ]
                incidents = [
                    {
                        "id": r["id"],
                        "ticket": r["ticket"],
                        "revision": r["revision"],
                        "generation": r["generation"],
                        "reason": r["reason"],
                        "exposed_seq_len": r["exposed_seq_len"],
                        "pending": bool(r["pending"]),
                        "proposed_contract": (
                            loads_canonical(r["proposed_contract_json"])
                            if r["proposed_contract_json"] != "{}"
                            else {}
                        ),
                    }
                    for r in conn.execute("SELECT * FROM incident ORDER BY id").fetchall()
                ]
                return {
                    "v": 1,
                    "scenarios": scenarios,
                    "ticket": ticket,
                    "history": history,
                    "appointments": appointments,
                    "private_jobs": private_jobs,
                    "continuations": continuations,
                    "accounting": accounting,
                    "receipts": receipts,
                    "incidents": incidents,
                }
            finally:
                if conn.in_transaction:
                    conn.execute("COMMIT")
