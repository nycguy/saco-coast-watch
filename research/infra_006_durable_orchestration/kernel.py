"""Persistent, provider-neutral orchestration state for INFRA-006-D1.

The kernel owns deterministic state transitions only.  A caller may submit an
intent to an external provider after :meth:`prepare_admission` commits, but the
kernel itself has no network or subprocess dispatch path.  Ambiguous provider
responses are persisted as ``admission_unknown`` and cannot be retried blindly.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterable, Iterator, Mapping


SCHEMA_VERSION = 2
CONTROL_RUNNING = "running"
CONTROL_PAUSED = "paused"
CONTROL_EMERGENCY_STOP = "emergency_stop"
MIGRATION_QUARANTINED = "migration-quarantined"
TERMINAL_STATES = {"terminal_evidence", "independently_accepted", "successor_eligible"}
HOLD_STATES = {"admission_unknown", "held", "failed", "lease_expired", "budget_blocked", MIGRATION_QUARANTINED}
ACTIVE_LEASE_STATES = {"intent-recorded", "admitted", "running"}

# All public task mutators use this graph. There is no generic caller-supplied
# state transition, so terminal and held tasks cannot be reopened by callbacks.
TRANSITIONS = {
    "proposed": {"scoped", "review-cleared", "held", "budget_blocked"},
    "scoped": {"review-cleared", "held"},
    "review-cleared": {"intent-recorded", "held", "budget_blocked"},
    "intent-recorded": {"admitted", "admission_unknown", "lease_expired", "held"},
    "admitted": {"running", "terminal_evidence", "lease_expired", "held"},
    "running": {"terminal_evidence", "lease_expired", "held", "failed"},
    "admission_unknown": {"admitted", "held", "lease_expired"},
    "lease_expired": {"admitted", "held"},
    MIGRATION_QUARANTINED: {"review-cleared", "admission_unknown", "admitted", "held"},
    "terminal_evidence": {"independently_accepted"},
    "independently_accepted": {"successor_eligible"},
    "successor_eligible": set(),
    "held": set(),
    "failed": set(),
    "budget_blocked": set(),
}

CONTROL_TRANSITIONS = {
    CONTROL_RUNNING: {CONTROL_PAUSED, CONTROL_EMERGENCY_STOP},
    CONTROL_PAUSED: {CONTROL_RUNNING, CONTROL_EMERGENCY_STOP},
    CONTROL_EMERGENCY_STOP: {CONTROL_RUNNING},
}


class KernelError(RuntimeError):
    """Base error for deterministic kernel violations."""


class TaskNotFound(KernelError):
    """Raised when a task identity is not present in the journal."""


class AdmissionBlocked(KernelError):
    """Raised when policy or a control state refuses an admission."""


class AdmissionUnknown(KernelError):
    """Raised when a provider response cannot be reconciled safely."""


def _utc() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def _json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def _digest(value: Any) -> str:
    return hashlib.sha256(_json(value).encode("utf-8")).hexdigest()


def _required_text(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value.strip() or any(ord(char) == 0 for char in value):
        raise AdmissionBlocked(f"{field} must be a non-empty string")
    return value


def _required_int(value: Any, field: str, *, minimum: int = 0) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise AdmissionBlocked(f"{field} must be an integer >= {minimum}")
    return value


class DurableKernel:
    """SQLite-backed journal and admission control plane.

    A separate connection is opened for every operation.  This keeps the class
    safe for threads and makes process restart recovery exercise the same
    durable database that production adapters would use later.
    """

    def __init__(
        self,
        database: str | Path,
        *,
        read_attempts: int = 3,
        read_backoff: float = 0.01,
        trusted_verifier: Callable[[str, Mapping[str, Any]], bool] | None = None,
    ):
        self.database = str(database)
        self.read_attempts = max(1, int(read_attempts))
        self.read_backoff = max(0.0, float(read_backoff))
        self.trusted_verifier = trusted_verifier
        if self.database != ":memory:":
            Path(self.database).parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.database, timeout=5.0, isolation_level=None)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 5000")
        connection.execute("PRAGMA journal_mode = WAL")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def _initialize(self) -> None:
        with self._connection() as db:
            existing_tasks_table = db.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='tasks'"
            ).fetchone() is not None
            db.executescript(
                """
                CREATE TABLE IF NOT EXISTS kernel_meta (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS controls (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    state TEXT NOT NULL CHECK (state IN ('running', 'paused', 'emergency_stop')),
                    reason TEXT,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS budgets (
                    name TEXT PRIMARY KEY,
                    max_units INTEGER NOT NULL CHECK (max_units >= 0),
                    reserved_units INTEGER NOT NULL DEFAULT 0 CHECK (reserved_units >= 0),
                    consumed_units INTEGER NOT NULL DEFAULT 0 CHECK (consumed_units >= 0),
                    expires_at TEXT,
                    usage_tier TEXT NOT NULL,
                    paid_fallback INTEGER NOT NULL DEFAULT 0 CHECK (paid_fallback = 0),
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS tasks (
                    task_key TEXT PRIMARY KEY,
                    project TEXT NOT NULL,
                    task_id TEXT NOT NULL,
                    scope_revision TEXT NOT NULL,
                    scope_digest TEXT NOT NULL DEFAULT '',
                    attempt INTEGER NOT NULL CHECK (attempt > 0),
                    writer_lane TEXT NOT NULL,
                    baseline_commit TEXT NOT NULL,
                    required_model TEXT NOT NULL,
                    usage_tier TEXT NOT NULL,
                    budget_name TEXT NOT NULL REFERENCES budgets(name),
                    estimate_units INTEGER NOT NULL CHECK (estimate_units >= 0),
                    reserved_units INTEGER NOT NULL DEFAULT 0 CHECK (reserved_units >= 0),
                    status TEXT NOT NULL,
                    review_receipt TEXT,
                    evidence_hash TEXT,
                    provider_receipt_digest TEXT,
                    implementation_owner TEXT,
                    completion_digest TEXT,
                    completion_actual_units INTEGER,
                    completion_receipt_id TEXT,
                    acceptance_receipt_digest TEXT,
                    lease_owner TEXT,
                    lease_epoch INTEGER NOT NULL DEFAULT 0,
                    lease_expires_at TEXT,
                    failure_reason TEXT,
                    hold_reason TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    UNIQUE(project, task_id, scope_revision, attempt)
                );
                CREATE TABLE IF NOT EXISTS dependencies (
                    task_key TEXT NOT NULL REFERENCES tasks(task_key) ON DELETE CASCADE,
                    depends_on TEXT NOT NULL REFERENCES tasks(task_key) ON DELETE RESTRICT,
                    PRIMARY KEY(task_key, depends_on),
                    CHECK(task_key <> depends_on)
                );
                CREATE TABLE IF NOT EXISTS writer_lanes (
                    lane TEXT PRIMARY KEY,
                    state TEXT NOT NULL DEFAULT 'open' CHECK (state IN ('open', 'stopped')),
                    owner_task TEXT REFERENCES tasks(task_key),
                    lease_epoch INTEGER NOT NULL DEFAULT 0,
                    lease_expires_at TEXT,
                    stop_reason TEXT,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS intents (
                    intent_id TEXT PRIMARY KEY,
                    task_key TEXT NOT NULL UNIQUE REFERENCES tasks(task_key),
                    idempotency_key TEXT NOT NULL UNIQUE,
                    writer_epoch INTEGER NOT NULL,
                    state TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS provider_receipts (
                    provider_receipt_id TEXT PRIMARY KEY,
                    task_key TEXT NOT NULL UNIQUE REFERENCES tasks(task_key),
                    receipt_digest TEXT NOT NULL,
                    observed_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS events (
                    sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_id TEXT NOT NULL UNIQUE,
                    task_key TEXT REFERENCES tasks(task_key),
                    event_type TEXT NOT NULL,
                    payload_digest TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS migration_quarantine (
                    task_key TEXT PRIMARY KEY REFERENCES tasks(task_key) ON DELETE RESTRICT,
                    reason TEXT NOT NULL,
                    status_at_migration TEXT NOT NULL,
                    quarantined_at TEXT NOT NULL,
                    resolved_at TEXT,
                    resolution TEXT
                );
                CREATE INDEX IF NOT EXISTS events_task_idx ON events(task_key, sequence);
                CREATE INDEX IF NOT EXISTS tasks_lane_idx ON tasks(writer_lane, status);
                INSERT OR IGNORE INTO controls(id, state, reason, updated_at)
                    VALUES (1, 'running', 'initial state', '1970-01-01T00:00:00.000Z');
                """
            )
            db.execute("BEGIN IMMEDIATE")
            version_row = db.execute("SELECT value FROM kernel_meta WHERE key='schema_version'").fetchone()
            version = int(version_row[0]) if version_row is not None else (0 if existing_tasks_table else SCHEMA_VERSION)
            if version_row is None:
                db.execute("INSERT INTO kernel_meta(key, value) VALUES ('schema_version', ?)", (str(version),))
            if version > SCHEMA_VERSION:
                raise KernelError(f"unsupported schema version: {version}")
            columns = {row[1] for row in db.execute("PRAGMA table_info(tasks)")}
            legacy = {
                "scope_digest": "TEXT NOT NULL DEFAULT ''",
                "implementation_owner": "TEXT",
                "completion_digest": "TEXT",
                "completion_actual_units": "INTEGER",
                "completion_receipt_id": "TEXT",
                "acceptance_receipt_digest": "TEXT",
            }
            for name, definition in legacy.items():
                if name not in columns:
                    db.execute(f"ALTER TABLE tasks ADD COLUMN {name} {definition}")
            if version < SCHEMA_VERSION:
                self._quarantine_legacy_tasks(db)
                db.execute("UPDATE kernel_meta SET value=? WHERE key='schema_version'", (str(SCHEMA_VERSION),))
                db.execute(
                    "INSERT INTO kernel_meta(key, value) VALUES ('migration_v2', 'complete') "
                    "ON CONFLICT(key) DO UPDATE SET value=excluded.value"
                )

    def _quarantine_legacy_tasks(self, db: sqlite3.Connection) -> None:
        """Record incomplete v1 rows without rewriting history or releasing fences."""
        now = _utc()
        for row in db.execute("SELECT * FROM tasks ORDER BY task_key").fetchall():
            reason = "legacy schema requires explicit current-scope re-review"
            db.execute(
                """INSERT OR IGNORE INTO migration_quarantine(
                    task_key, reason, status_at_migration, quarantined_at
                ) VALUES (?, ?, ?, ?)""",
                (row["task_key"], reason, row["status"], now),
            )
            self._event(
                db,
                f"migration-quarantine:{row['task_key']}",
                row["task_key"],
                "legacy_task_quarantined",
                {"reason_code": "legacy_scope_revalidation_required"},
            )

    @staticmethod
    def _stored_review_receipt_valid(value: Any) -> bool:
        return isinstance(value, str) and len(value) == 64 and all(char in "0123456789abcdef" for char in value)

    @staticmethod
    def _policy_evidence_complete(task: Mapping[str, Any]) -> bool:
        def value(field: str) -> Any:
            try:
                return task[field]
            except (KeyError, IndexError):
                return None

        required = ("project", "task_id", "scope_revision", "baseline_commit", "required_model", "budget_name")
        if any(not isinstance(value(field), str) or not value(field).strip() for field in required):
            return False
        if value("usage_tier") != "standard-included" or not isinstance(value("scope_digest"), str):
            return False
        expected = DurableKernel._expected_scope_digest(
            project=value("project"), task_id=value("task_id"), scope_revision=value("scope_revision"),
            attempt=value("attempt"), writer_lane=value("writer_lane"), baseline_commit=value("baseline_commit"),
            required_model=value("required_model"), usage_tier=value("usage_tier"), budget_name=value("budget_name"),
        )
        return bool(value("scope_digest")) and value("scope_digest") == expected

    def _migration_quarantined(self, db: sqlite3.Connection, task_key: str) -> bool:
        row = db.execute(
            "SELECT 1 FROM migration_quarantine WHERE task_key=? AND resolved_at IS NULL", (task_key,)
        ).fetchone()
        return row is not None

    def _verify_trusted(self, purpose: str, evidence: Mapping[str, Any] | None, **binding: Any) -> None:
        """Cross an explicitly configured trusted boundary; never trust caller flags alone."""
        if self.trusted_verifier is None:
            raise AdmissionBlocked("trusted verifier is not configured")
        if not isinstance(evidence, Mapping):
            raise AdmissionBlocked("trusted evidence must be structured")
        envelope = dict(evidence)
        envelope.update(binding)
        envelope["purpose"] = purpose
        try:
            verified = self.trusted_verifier(purpose, envelope)
        except Exception as error:
            raise AdmissionBlocked("trusted evidence verification failed") from error
        if verified is not True:
            raise AdmissionBlocked("trusted evidence verification failed")

    def _run_read(self, operation: Callable[[sqlite3.Connection], Any]) -> Any:
        last_error: Exception | None = None
        for attempt in range(self.read_attempts):
            try:
                with self._connection() as db:
                    return operation(db)
            except sqlite3.OperationalError as error:
                if "locked" not in str(error).lower() or attempt == self.read_attempts - 1:
                    raise
                last_error = error
                time.sleep(self.read_backoff * (attempt + 1))
        raise last_error or KernelError("bounded read retry exhausted")

    def _event(self, db: sqlite3.Connection, event_id: str, task_key: str | None, event_type: str, payload: Any) -> bool:
        event_id = _required_text(event_id, "event_id")
        event_type = _required_text(event_type, "event_type")
        payload_digest = _digest(payload)
        existing = db.execute(
            "SELECT task_key, event_type, payload_digest FROM events WHERE event_id=?", (event_id,)
        ).fetchone()
        if existing is not None:
            if existing["task_key"] == task_key and existing["event_type"] == event_type and existing["payload_digest"] == payload_digest:
                return False
            raise KernelError("conflicting duplicate event ID")
        db.execute(
            "INSERT INTO events(event_id, task_key, event_type, payload_digest, created_at) VALUES (?, ?, ?, ?, ?)",
            (event_id, task_key, event_type, payload_digest, _utc()),
        )
        return True

    @staticmethod
    def _expected_scope_digest(
        *, project: str, task_id: str, scope_revision: str, attempt: int,
        writer_lane: str, baseline_commit: str, required_model: str,
        usage_tier: str, budget_name: str,
    ) -> str:
        return _digest({
            "project": project, "task_id": task_id, "scope_revision": scope_revision,
            "attempt": attempt, "writer_lane": writer_lane, "baseline_commit": baseline_commit,
            "required_model": required_model, "usage_tier": usage_tier, "budget_name": budget_name,
        })

    def append_event(self, event_id: str, event_type: str, payload: Mapping[str, Any], task_key: str | None = None) -> bool:
        """Append an exact-idempotent event; conflicting IDs are rejected."""
        if not isinstance(payload, Mapping):
            raise AdmissionBlocked("event payload must be structured")
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            return self._event(db, event_id, task_key, event_type, payload)

    def configure_budget(
        self,
        name: str,
        max_units: int,
        *,
        usage_tier: str = "standard-included",
        expires_at: str | None = None,
    ) -> None:
        _required_text(name, "budget name")
        _required_int(max_units, "max_units")
        if usage_tier != "standard-included":
            raise AdmissionBlocked("only standard-included usage is permitted")
        if expires_at is not None:
            _required_text(expires_at, "budget expiry")
        now = _utc()
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            old = db.execute("SELECT * FROM budgets WHERE name=?", (name,)).fetchone()
            if old is not None and max_units < old["reserved_units"] + old["consumed_units"]:
                raise AdmissionBlocked("budget cannot be reduced below accounted usage")
            db.execute(
                """INSERT INTO budgets(name, max_units, expires_at, usage_tier, updated_at)
                   VALUES (?, ?, ?, ?, ?)
                   ON CONFLICT(name) DO UPDATE SET max_units=excluded.max_units,
                     expires_at=excluded.expires_at, usage_tier=excluded.usage_tier, updated_at=excluded.updated_at""",
                (name, max_units, expires_at, usage_tier, now),
            )
            self._event(db, f"budget:{name}:{now}", None, "budget_configured", {"name": name, "max_units": max_units})

    def add_task(
        self,
        *,
        project: str,
        task_id: str,
        scope_revision: str,
        attempt: int = 1,
        writer_lane: str,
        baseline_commit: str,
        required_model: str,
        budget_name: str,
        estimate_units: int,
        dependencies: Iterable[str] = (),
        usage_tier: str = "standard-included",
        scope_digest: str | None = None,
    ) -> str:
        project = _required_text(project, "project")
        task_id = _required_text(task_id, "task_id")
        scope_revision = _required_text(scope_revision, "scope_revision")
        writer_lane = _required_text(writer_lane, "writer_lane")
        baseline_commit = _required_text(baseline_commit, "baseline_commit")
        required_model = _required_text(required_model, "required_model")
        budget_name = _required_text(budget_name, "budget_name")
        _required_int(attempt, "attempt", minimum=1)
        _required_int(estimate_units, "estimate_units")
        if usage_tier != "standard-included":
            raise AdmissionBlocked("only standard-included usage is permitted")
        task_key = f"{project}/{task_id}@{scope_revision}#attempt-{attempt}"
        expected_digest = self._expected_scope_digest(
            project=project, task_id=task_id, scope_revision=scope_revision, attempt=attempt,
            writer_lane=writer_lane, baseline_commit=baseline_commit, required_model=required_model,
            usage_tier=usage_tier, budget_name=budget_name,
        )
        if scope_digest is not None and scope_digest != expected_digest:
            raise AdmissionBlocked("scope digest does not match immutable task policy")
        now = _utc()
        deps = tuple(dict.fromkeys(dependencies))
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM budgets WHERE name = ?", (budget_name,)).fetchone() is None:
                raise AdmissionBlocked(f"budget is not configured: {budget_name}")
            if db.execute(
                """SELECT 1 FROM tasks t JOIN migration_quarantine q ON q.task_key=t.task_key
                   WHERE t.project=? AND t.task_id=? AND q.resolved_at IS NULL""",
                (project, task_id),
            ).fetchone() is not None:
                raise AdmissionBlocked("an earlier task attempt remains quarantined")
            if db.execute("SELECT 1 FROM tasks WHERE task_key = ?", (task_key,)).fetchone() is not None:
                raise KernelError(f"duplicate task identity: {task_key}")
            for dependency in deps:
                if db.execute("SELECT 1 FROM tasks WHERE task_key = ?", (dependency,)).fetchone() is None:
                    raise KernelError(f"dependency does not exist: {dependency}")
            db.execute(
                """INSERT INTO tasks(task_key, project, task_id, scope_revision, scope_digest, attempt, writer_lane,
                   baseline_commit, required_model, usage_tier, budget_name, estimate_units, status,
                   created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'proposed', ?, ?)""",
                (task_key, project, task_id, scope_revision, expected_digest, attempt, writer_lane, baseline_commit,
                 required_model, usage_tier, budget_name, estimate_units, now, now),
            )
            db.execute(
                "INSERT OR IGNORE INTO writer_lanes(lane, updated_at) VALUES (?, ?)", (writer_lane, now)
            )
            for dependency in deps:
                db.execute("INSERT INTO dependencies(task_key, depends_on) VALUES (?, ?)", (task_key, dependency))
            if self._has_cycle(db, task_key):
                raise KernelError("dependency graph cycle detected")
            self._event(db, f"task-created:{task_key}", task_key, "task_created", {"task_key": task_key, "dependencies": deps})
        return task_key

    def add_dependency(self, task_key: str, depends_on: str) -> None:
        """Add one edge to an existing DAG, rejecting a cycle atomically."""
        if task_key == depends_on:
            raise KernelError("a task cannot depend on itself")
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            self._task_row(db, task_key)
            self._task_row(db, depends_on)
            try:
                db.execute("INSERT INTO dependencies(task_key, depends_on) VALUES (?, ?)", (task_key, depends_on))
            except sqlite3.IntegrityError as error:
                raise KernelError("duplicate dependency") from error
            if self._has_cycle(db, task_key):
                raise KernelError("dependency graph cycle detected")
            self._event(db, f"dependency:{task_key}:{depends_on}", task_key, "dependency_added", {"depends_on": depends_on})

    @staticmethod
    def _has_cycle(db: sqlite3.Connection, start: str) -> bool:
        visiting: set[str] = set()
        visited: set[str] = set()

        def visit(node: str) -> bool:
            if node in visiting:
                return True
            if node in visited:
                return False
            visiting.add(node)
            for row in db.execute("SELECT depends_on FROM dependencies WHERE task_key = ?", (node,)):
                if visit(row[0]):
                    return True
            visiting.remove(node)
            visited.add(node)
            return False

        return visit(start)

    def _task_row(self, db: sqlite3.Connection, task_key: str) -> sqlite3.Row:
        row = db.execute("SELECT * FROM tasks WHERE task_key = ?", (task_key,)).fetchone()
        if row is None:
            raise TaskNotFound(task_key)
        return row

    @staticmethod
    def _transition(current: str, target: str) -> None:
        if current != target and target not in TRANSITIONS.get(current, set()):
            raise AdmissionBlocked(f"invalid task transition {current}->{target}")

    def mark_scoped(self, task_key: str, *, scope_digest: str) -> None:
        _required_text(scope_digest, "scope_digest")
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            row = self._task_row(db, task_key)
            if not row["scope_digest"] or row["scope_digest"] != scope_digest:
                raise AdmissionBlocked("scope digest does not match immutable task policy")
            if row["status"] == "scoped":
                return
            self._transition(row["status"], "scoped")
            now = _utc()
            db.execute("UPDATE tasks SET status='scoped', updated_at=? WHERE task_key=?", (now, task_key))
            self._event(db, f"scoped:{task_key}:{scope_digest}", task_key, "task_scoped", {"scope_digest": scope_digest})

    @staticmethod
    def _validate_scope_receipt(receipt: Any, task: sqlite3.Row) -> str:
        if not isinstance(receipt, Mapping):
            raise AdmissionBlocked("review receipt must be structured")
        required = (
            "receipt_id", "task_key", "scope_revision", "scope_digest", "baseline_commit",
            "reviewer_identity", "reviewer_model", "usage_tier", "review_commit", "decision",
        )
        for field in required:
            _required_text(receipt.get(field), f"review receipt {field}")
        if receipt["task_key"] != task["task_key"] or receipt["scope_revision"] != task["scope_revision"]:
            raise AdmissionBlocked("review receipt task or scope mismatch")
        expected_scope_digest = task["scope_digest"] or DurableKernel._expected_scope_digest(
            project=task["project"], task_id=task["task_id"], scope_revision=task["scope_revision"],
            attempt=task["attempt"], writer_lane=task["writer_lane"], baseline_commit=task["baseline_commit"],
            required_model=task["required_model"], usage_tier=task["usage_tier"], budget_name=task["budget_name"],
        )
        if receipt["scope_digest"] != expected_scope_digest or receipt["baseline_commit"] != task["baseline_commit"]:
            raise AdmissionBlocked("review receipt scope/base mismatch")
        if receipt["usage_tier"] != task["usage_tier"] or receipt["usage_tier"] != "standard-included":
            raise AdmissionBlocked("review receipt usage tier mismatch")
        if receipt["decision"] != "GO" or receipt.get("independent") is not True:
            raise AdmissionBlocked("review receipt is not an independent GO")
        observed = receipt.get("observed_model")
        if observed is not None and observed != "unknown":
            _required_text(observed, "observed_model")
        return _digest(dict(receipt))

    def mark_review_cleared(
        self,
        task_key: str,
        *,
        review_receipt: Mapping[str, Any],
        trusted_evidence: Mapping[str, Any] | None = None,
    ) -> None:
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            row = self._task_row(db, task_key)
            receipt_digest = self._validate_scope_receipt(review_receipt, row)
            self._verify_trusted(
                "scope_review",
                trusted_evidence,
                task_key=task_key,
                attempt=row["attempt"],
                scope_revision=row["scope_revision"],
                scope_digest=review_receipt["scope_digest"],
                baseline_commit=row["baseline_commit"],
                reviewer_identity=review_receipt["reviewer_identity"],
                review_commit=review_receipt["review_commit"],
            )
            quarantined = self._migration_quarantined(db, task_key)
            if quarantined and (
                row["lease_owner"] is not None
                or db.execute("SELECT 1 FROM intents WHERE task_key=?", (task_key,)).fetchone() is not None
            ):
                raise AdmissionBlocked("legacy task with durable activity requires reconciliation before re-review")
            if row["status"] == "review-cleared":
                if row["review_receipt"] == receipt_digest:
                    return
                if not quarantined and self._stored_review_receipt_valid(row["review_receipt"]):
                    raise KernelError("conflicting review receipt")
            if row["status"] not in {"proposed", "scoped", "review-cleared", MIGRATION_QUARANTINED}:
                raise AdmissionBlocked(f"cannot review-clear task in state {row['status']}")
            now = _utc()
            db.execute(
                "UPDATE tasks SET status='review-cleared', scope_digest=?, review_receipt=?, hold_reason=NULL, updated_at=? WHERE task_key=?",
                (review_receipt["scope_digest"], receipt_digest, now, task_key),
            )
            if quarantined:
                db.execute(
                    "UPDATE migration_quarantine SET resolved_at=?, resolution=? WHERE task_key=? AND resolved_at IS NULL",
                    (now, "explicit current-scope re-review", task_key),
                )
            self._event(db, f"review:{task_key}:{receipt_digest}", task_key, "review_cleared", {"receipt_digest": receipt_digest})

    def _set_status(self, task_key: str, status: str, payload: Mapping[str, Any]) -> None:
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            row = self._task_row(db, task_key)
            self._transition(row["status"], status)
            db.execute("UPDATE tasks SET status=?, updated_at=? WHERE task_key=?", (status, _utc(), task_key))
            self._event(db, f"status:{task_key}:{status}:{_digest(payload)}", task_key, status, payload)

    def _dependencies_ready(self, db: sqlite3.Connection, task_key: str) -> bool:
        rows = db.execute(
            """SELECT t.status FROM dependencies d JOIN tasks t ON t.task_key=d.depends_on
               WHERE d.task_key=?""", (task_key,)
        ).fetchall()
        return all(row[0] in {"independently_accepted", "successor_eligible"} for row in rows)

    def eligible(self, task_key: str) -> bool:
        def read(db: sqlite3.Connection) -> bool:
            task = self._task_row(db, task_key)
            if self._migration_quarantined(db, task_key) or not self._policy_evidence_complete(task) or not self._stored_review_receipt_valid(task["review_receipt"]):
                return False
            control = db.execute("SELECT state FROM controls WHERE id=1").fetchone()[0]
            budget = db.execute("SELECT * FROM budgets WHERE name=?", (task["budget_name"],)).fetchone()
            return bool(
                control == CONTROL_RUNNING
                and task["status"] == "review-cleared"
                and self._dependencies_ready(db, task_key)
                and task["provider_receipt_digest"] is None
                and task["lease_owner"] is None
                and budget is not None
                and budget["usage_tier"] == "standard-included"
                and not budget["paid_fallback"]
                and (not budget["expires_at"] or budget["expires_at"] > _utc())
                and budget["consumed_units"] + budget["reserved_units"] + task["estimate_units"] <= budget["max_units"]
            )
        return bool(self._run_read(read))

    def _lane_guard(
        self, db: sqlite3.Connection, task: sqlite3.Row, *, now: str,
        allow_expired_provider_receipt: bool = False,
    ) -> sqlite3.Row:
        lane = db.execute("SELECT * FROM writer_lanes WHERE lane=?", (task["writer_lane"],)).fetchone()
        intent = db.execute("SELECT * FROM intents WHERE task_key=?", (task["task_key"],)).fetchone()
        if lane is None or intent is None or task["lease_owner"] is None or task["lease_epoch"] <= 0:
            raise AdmissionBlocked("task has no durable lease fence")
        if lane["owner_task"] != task["task_key"] or lane["lease_epoch"] != task["lease_epoch"]:
            raise AdmissionBlocked("lane fence no longer matches task epoch")
        if intent["writer_epoch"] != task["lease_epoch"]:
            raise AdmissionBlocked("intent fence no longer matches task epoch")
        if not allow_expired_provider_receipt and task["lease_expires_at"] and task["lease_expires_at"] <= now:
            raise AdmissionBlocked("task lease has expired")
        return lane

    def prepare_admission(self, task_key: str, *, owner: str, lease_seconds: int = 60) -> str:
        """Persist write-ahead intent and a fenced lane lease.

        This is the only admission preparation operation.  It performs no
        external call, so a process crash after commit leaves an inspectable
        intent instead of an untracked provider submission.
        """
        _required_text(owner, "owner")
        _required_int(lease_seconds, "lease_seconds", minimum=1)
        now = _utc()
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            task = self._task_row(db, task_key)
            if self._migration_quarantined(db, task_key):
                raise AdmissionBlocked("task is quarantined pending explicit legacy re-review")
            control = db.execute("SELECT state FROM controls WHERE id=1").fetchone()[0]
            if control != CONTROL_RUNNING:
                raise AdmissionBlocked(f"controller is {control}")
            if task["status"] != "review-cleared":
                raise AdmissionBlocked(f"task is not eligible from {task['status']}")
            if not self._policy_evidence_complete(task) or not self._stored_review_receipt_valid(task["review_receipt"]):
                raise AdmissionBlocked("complete immutable policy evidence is required")
            if not self._dependencies_ready(db, task_key):
                raise AdmissionBlocked("dependencies are not independently accepted")
            budget = db.execute("SELECT * FROM budgets WHERE name=?", (task["budget_name"],)).fetchone()
            if budget is None or budget["usage_tier"] != "standard-included" or budget["paid_fallback"]:
                raise AdmissionBlocked("included-only budget policy is not satisfied")
            if budget["expires_at"] and budget["expires_at"] <= now:
                raise AdmissionBlocked("budget has expired")
            if budget["reserved_units"] + budget["consumed_units"] + task["estimate_units"] > budget["max_units"]:
                db.execute("UPDATE tasks SET status='budget_blocked', hold_reason='budget exhausted', updated_at=? WHERE task_key=?", (now, task_key))
                self._event(db, f"budget-blocked:{task_key}:{now}", task_key, "budget_blocked", {"budget": task["budget_name"]})
                db.commit()
                raise AdmissionBlocked("budget exhausted")
            lane = db.execute("SELECT * FROM writer_lanes WHERE lane=?", (task["writer_lane"],)).fetchone()
            if lane is None:
                raise KernelError("writer lane was not initialized")
            if lane["state"] == "stopped":
                raise AdmissionBlocked(f"writer lane is stopped: {task['writer_lane']}")
            if lane["owner_task"] is not None:
                raise AdmissionBlocked("writer lane is occupied and fenced")
            if task["provider_receipt_digest"] is not None or db.execute("SELECT 1 FROM intents WHERE task_key=?", (task_key,)).fetchone():
                raise AdmissionBlocked("task already has an admission intent or provider receipt")
            epoch = int(lane["lease_epoch"]) + 1
            expires_at = _plus_seconds(lease_seconds)
            intent_id = str(uuid.uuid4())
            idempotency_key = f"{task_key}:attempt-{task['attempt']}"
            db.execute("UPDATE writer_lanes SET owner_task=?, lease_epoch=?, lease_expires_at=?, updated_at=? WHERE lane=?", (task_key, epoch, expires_at, now, task["writer_lane"]))
            db.execute("UPDATE budgets SET reserved_units=reserved_units+?, updated_at=? WHERE name=?", (task["estimate_units"], now, task["budget_name"]))
            db.execute("UPDATE tasks SET status='intent-recorded', reserved_units=?, lease_owner=?, implementation_owner=?, lease_epoch=?, lease_expires_at=?, updated_at=? WHERE task_key=?", (task["estimate_units"], owner, owner, epoch, expires_at, now, task_key))
            db.execute("INSERT INTO intents(intent_id, task_key, idempotency_key, writer_epoch, state, created_at, updated_at) VALUES (?, ?, ?, ?, 'intent-recorded', ?, ?)", (intent_id, task_key, idempotency_key, epoch, now, now))
            self._event(db, f"intent:{intent_id}", task_key, "admission_intent_recorded", {"intent_id": intent_id, "writer_epoch": epoch, "idempotency_key": idempotency_key})
            return intent_id

    def record_provider_admission(
        self,
        task_key: str,
        *,
        intent_id: str,
        provider_receipt_id: str,
        trusted_evidence: Mapping[str, Any] | None = None,
    ) -> None:
        _required_text(intent_id, "intent_id")
        provider_receipt_id = _required_text(provider_receipt_id, "provider_receipt_id")
        now = _utc()
        digest = hashlib.sha256(provider_receipt_id.encode("utf-8")).hexdigest()
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            task = self._task_row(db, task_key)
            intent = db.execute("SELECT * FROM intents WHERE intent_id=? AND task_key=?", (intent_id, task_key)).fetchone()
            if intent is None:
                raise AdmissionBlocked("unknown admission intent")
            if self._migration_quarantined(db, task_key):
                raise AdmissionBlocked("legacy task is quarantined pending explicit current-scope re-review")
            self._verify_trusted(
                "provider_admission",
                trusted_evidence,
                task_key=task_key,
                attempt=task["attempt"],
                intent_id=intent_id,
                writer_epoch=task["lease_epoch"],
                provider_receipt_id=provider_receipt_id,
            )
            existing = db.execute("SELECT task_key FROM provider_receipts WHERE provider_receipt_id=?", (provider_receipt_id,)).fetchone()
            if existing and existing[0] != task_key:
                raise KernelError("provider receipt is already bound to another task")
            if task["provider_receipt_digest"] and task["provider_receipt_digest"] != digest:
                raise KernelError("conflicting provider receipt")
            if task["provider_receipt_digest"] == digest and intent["state"] in {"admitted", "running"}:
                return
            if task["status"] != "intent-recorded" or intent["state"] != "intent-recorded":
                raise AdmissionBlocked("provider admission is stale or task state is not intent-recorded")
            self._lane_guard(db, task, now=now)
            db.execute("INSERT INTO provider_receipts(provider_receipt_id, task_key, receipt_digest, observed_at) VALUES (?, ?, ?, ?)", (provider_receipt_id, task_key, digest, now))
            db.execute("UPDATE intents SET state='admitted', updated_at=? WHERE intent_id=?", (now, intent_id))
            self._transition(task["status"], "admitted")
            db.execute("UPDATE tasks SET status='admitted', provider_receipt_digest=?, updated_at=? WHERE task_key=?", (digest, now, task_key))
            self._event(db, f"provider-admitted:{task_key}:{digest}", task_key, "provider_admitted", {"receipt_digest": digest})

    def mark_running(self, task_key: str, *, intent_id: str) -> None:
        _required_text(intent_id, "intent_id")
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            task = self._task_row(db, task_key)
            intent = db.execute("SELECT state FROM intents WHERE intent_id=? AND task_key=?", (intent_id, task_key)).fetchone()
            if intent is None:
                raise AdmissionBlocked("task has no admitted intent")
            if task["status"] == "running" and intent["state"] == "running":
                return
            if task["status"] != "admitted" or intent["state"] != "admitted":
                raise AdmissionBlocked("task has no current admitted intent")
            now = _utc()
            self._lane_guard(db, task, now=now)
            self._transition(task["status"], "running")
            db.execute("UPDATE intents SET state='running', updated_at=? WHERE intent_id=?", (now, intent_id))
            db.execute("UPDATE tasks SET status='running', updated_at=? WHERE task_key=?", (now, task_key))
            self._event(db, f"running:{task_key}:{intent_id}", task_key, "provider_running", {"intent_id": intent_id})

    def record_admission_unknown(self, task_key: str, *, intent_id: str, reason: str) -> None:
        _required_text(intent_id, "intent_id")
        _required_text(reason, "reason")
        """Quarantine a timed-out submission; this never makes a task eligible."""
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            task = self._task_row(db, task_key)
            intent = db.execute("SELECT * FROM intents WHERE intent_id=? AND task_key=?", (intent_id, task_key)).fetchone()
            if intent is None:
                raise AdmissionBlocked("unknown admission intent")
            if task["status"] == "admission_unknown" and intent["state"] == "admission_unknown":
                return
            if task["status"] != "intent-recorded" or intent["state"] != "intent-recorded":
                raise AdmissionBlocked("unknown callback is stale or task is not intent-recorded")
            now = _utc()
            self._lane_guard(db, task, now=now)
            self._transition(task["status"], "admission_unknown")
            db.execute("UPDATE intents SET state='admission_unknown', updated_at=? WHERE intent_id=?", (now, intent_id))
            db.execute("UPDATE tasks SET status='admission_unknown', hold_reason=?, updated_at=? WHERE task_key=?", (reason, now, task_key))
            self._event(db, f"unknown:{task_key}:{intent_id}", task_key, "admission_unknown", {"intent_id": intent_id, "reason_digest": _digest(reason)})

    def reconcile_unknown(
        self,
        task_key: str,
        *,
        provider_receipt_id: str | None,
        authoritative_non_admission: bool = False,
        trusted_evidence: Mapping[str, Any] | None = None,
    ) -> str:
        """Resolve an unknown only with an authoritative provider answer.

        A receipt resumes the existing intent; an authoritative non-admission
        closes it as held.  ``None`` without that proof remains unknown.
        """
        if provider_receipt_id is not None:
            provider_receipt_id = _required_text(provider_receipt_id, "provider_receipt_id")
        if not isinstance(authoritative_non_admission, bool):
            raise AdmissionBlocked("authoritative_non_admission must be boolean")
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            task = self._task_row(db, task_key)
            intent = db.execute("SELECT * FROM intents WHERE task_key=?", (task_key,)).fetchone()
            if task["status"] not in {"admission_unknown", "lease_expired"} or intent is None:
                raise AdmissionBlocked("task is not an admission unknown")
            if provider_receipt_id and authoritative_non_admission:
                raise AdmissionBlocked("reconciliation must choose receipt or non-admission")
            self._lane_guard(db, task, now=_utc(), allow_expired_provider_receipt=True)
            if provider_receipt_id:
                if self._migration_quarantined(db, task_key) or not self._policy_evidence_complete(task):
                    raise AdmissionBlocked("legacy task requires explicit current-scope re-review before admission")
                self._verify_trusted(
                    "provider_reconciliation",
                    trusted_evidence,
                    task_key=task_key,
                    attempt=task["attempt"],
                    intent_id=intent["intent_id"],
                    writer_epoch=task["lease_epoch"],
                    provider_receipt_id=provider_receipt_id,
                )
                digest = hashlib.sha256(provider_receipt_id.encode("utf-8")).hexdigest()
                existing = db.execute("SELECT task_key FROM provider_receipts WHERE provider_receipt_id=?", (provider_receipt_id,)).fetchone()
                if existing and existing[0] != task_key:
                    raise KernelError("provider receipt is bound to another task")
                existing = db.execute("SELECT task_key FROM provider_receipts WHERE provider_receipt_id=?", (provider_receipt_id,)).fetchone()
                if existing is not None and existing[0] != task_key:
                    raise KernelError("provider receipt is bound to another task")
                if existing is None:
                    db.execute("INSERT INTO provider_receipts(provider_receipt_id, task_key, receipt_digest, observed_at) VALUES (?, ?, ?, ?)", (provider_receipt_id, task_key, digest, _utc()))
                if task["provider_receipt_digest"] and task["provider_receipt_digest"] != digest:
                    raise KernelError("conflicting provider receipt")
                now = _utc()
                self._transition(task["status"], "admitted")
                db.execute("UPDATE intents SET state='admitted', updated_at=? WHERE task_key=?", (now, task_key))
                db.execute("UPDATE tasks SET status='admitted', provider_receipt_digest=?, hold_reason=NULL, updated_at=? WHERE task_key=?", (digest, now, task_key))
                self._event(db, f"reconciled:{task_key}:{digest}", task_key, "admission_reconciled", {"receipt_digest": digest})
                return "admitted"
            if authoritative_non_admission:
                self._verify_trusted(
                    "authoritative_non_admission",
                    trusted_evidence,
                    task_key=task_key,
                    attempt=task["attempt"],
                    intent_id=intent["intent_id"],
                    writer_epoch=task["lease_epoch"],
                    authoritative_non_admission=True,
                )
                db.execute("UPDATE intents SET state='quarantined', updated_at=? WHERE task_key=?", (_utc(), task_key))
                now = _utc()
                self._transition(task["status"], "held")
                db.execute("UPDATE tasks SET status='held', hold_reason='authoritative non-admission; manual review required', lease_owner=NULL, lease_expires_at=NULL, updated_at=? WHERE task_key=?", (now, task_key))
                db.execute("UPDATE writer_lanes SET owner_task=NULL, lease_expires_at=NULL, updated_at=? WHERE lane=? AND owner_task=? AND lease_epoch=?", (now, task["writer_lane"], task_key, task["lease_epoch"]))
                self._event(db, f"quarantined:{task_key}", task_key, "admission_quarantined", {})
                return "held"
            raise AdmissionUnknown("provider identity remains ambiguous")

    def complete(self, task_key: str, *, evidence_hash: str, actual_units: int,
                 independently_accepted: bool = False, usage_receipt_id: str | None = None) -> None:
        if independently_accepted:
            raise AdmissionBlocked("completion cannot self-accept; submit an independent receipt")
        evidence_hash = _required_text(evidence_hash, "evidence_hash")
        _required_int(actual_units, "actual_units")
        if usage_receipt_id is None:
            usage_receipt_id = f"usage:{task_key}:{evidence_hash}:{actual_units}"
        usage_receipt_id = _required_text(usage_receipt_id, "usage_receipt_id")
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            task = self._task_row(db, task_key)
            if task["status"] == "terminal_evidence":
                expected = _digest({"task_key": task_key, "attempt": task["attempt"],
                                    "evidence_hash": evidence_hash, "actual_units": actual_units,
                                    "usage_receipt_id": usage_receipt_id})
                if task["completion_digest"] == expected:
                    return
                raise KernelError("conflicting repeated completion")
            if task["status"] in {"independently_accepted", "successor_eligible"}:
                raise AdmissionBlocked("terminal task cannot be completed again")
            if task["status"] not in {"admitted", "running"}:
                raise AdmissionBlocked(f"cannot complete task in state {task['status']}")
            now = _utc()
            self._lane_guard(db, task, now=now)
            budget = db.execute("SELECT * FROM budgets WHERE name=?", (task["budget_name"],)).fetchone()
            if budget is None:
                raise AdmissionBlocked("budget is missing")
            remaining_reserved = budget["reserved_units"] - task["reserved_units"]
            if remaining_reserved < 0:
                raise KernelError("budget reservation accounting is corrupt")
            if budget["consumed_units"] + remaining_reserved + actual_units > budget["max_units"]:
                raise AdmissionBlocked("actual usage exceeds included budget")
            completion_digest = _digest({"task_key": task_key, "attempt": task["attempt"],
                                         "evidence_hash": evidence_hash, "actual_units": actual_units,
                                         "usage_receipt_id": usage_receipt_id})
            db.execute("UPDATE budgets SET reserved_units=?, consumed_units=consumed_units+?, updated_at=? WHERE name=?",
                       (remaining_reserved, actual_units, now, task["budget_name"]))
            self._transition(task["status"], "terminal_evidence")
            db.execute("""UPDATE tasks SET status='terminal_evidence', evidence_hash=?, reserved_units=0,
                          completion_digest=?, completion_actual_units=?, completion_receipt_id=?, updated_at=?
                          WHERE task_key=?""",
                       (evidence_hash, completion_digest, actual_units, usage_receipt_id, now, task_key))
            self._release_lane(db, task, now)
            self._event(db, f"complete:{task_key}:{completion_digest}", task_key, "terminal_evidence",
                        {"evidence_hash": evidence_hash, "actual_units": actual_units,
                         "usage_receipt_digest": _digest(usage_receipt_id)})

    def independently_accept(
        self,
        task_key: str,
        *,
        review_receipt: Mapping[str, Any],
        artifact_hash: str,
        trusted_evidence: Mapping[str, Any] | None = None,
    ) -> None:
        artifact_hash = _required_text(artifact_hash, "artifact_hash")
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            task = self._task_row(db, task_key)
            receipt_digest = self._validate_acceptance_receipt(review_receipt, task, artifact_hash)
            self._verify_trusted(
                "result_review",
                trusted_evidence,
                task_key=task_key,
                attempt=task["attempt"],
                scope_revision=task["scope_revision"],
                scope_digest=task["scope_digest"],
                baseline_commit=task["baseline_commit"],
                artifact_hash=artifact_hash,
                reviewer_identity=review_receipt["reviewer_identity"],
                review_commit=review_receipt["review_commit"],
            )
            if task["status"] == "independently_accepted":
                if task["acceptance_receipt_digest"] == receipt_digest:
                    return
                raise KernelError("conflicting repeated independent acceptance")
            if task["status"] != "terminal_evidence" or task["evidence_hash"] != artifact_hash:
                raise AdmissionBlocked("review must bind to the exact terminal artifact")
            now = _utc()
            self._transition(task["status"], "independently_accepted")
            db.execute("UPDATE tasks SET status='independently_accepted', review_receipt=?, acceptance_receipt_digest=?, updated_at=? WHERE task_key=?",
                       (receipt_digest, receipt_digest, now, task_key))
            self._event(db, f"accepted:{task_key}:{receipt_digest}", task_key, "independent_acceptance",
                        {"review_digest": receipt_digest, "artifact_hash": artifact_hash})

    @staticmethod
    def _validate_acceptance_receipt(receipt: Any, task: sqlite3.Row, artifact_hash: str) -> str:
        if not isinstance(receipt, Mapping):
            raise AdmissionBlocked("independent review receipt must be structured")
        required = ("receipt_id", "task_key", "attempt", "scope_revision", "scope_digest",
                    "baseline_commit", "artifact_hash", "reviewer_identity", "reviewer_model",
                    "usage_tier", "review_commit", "decision")
        for field in required:
            value = receipt.get(field)
            if field == "attempt":
                _required_int(value, "acceptance receipt attempt", minimum=1)
            else:
                _required_text(value, f"acceptance receipt {field}")
        if receipt["task_key"] != task["task_key"] or receipt["attempt"] != task["attempt"]:
            raise AdmissionBlocked("independent receipt task/attempt mismatch")
        for field in ("scope_revision", "scope_digest", "baseline_commit"):
            if receipt[field] != task[field]:
                raise AdmissionBlocked(f"independent receipt {field} mismatch")
        if receipt["artifact_hash"] != artifact_hash or artifact_hash != task["evidence_hash"]:
            raise AdmissionBlocked("independent receipt artifact mismatch")
        if receipt["usage_tier"] != task["usage_tier"] or receipt["usage_tier"] != "standard-included":
            raise AdmissionBlocked("independent receipt usage tier mismatch")
        if receipt["decision"] != "ACCEPT" or receipt.get("independent") is not True:
            raise AdmissionBlocked("independent receipt is not an explicit independent ACCEPT")
        if receipt["reviewer_identity"] == task["implementation_owner"]:
            raise AdmissionBlocked("implementer cannot independently accept its own task")
        observed = receipt.get("observed_model")
        if observed is not None and observed != "unknown":
            _required_text(observed, "observed_model")
        return _digest(dict(receipt))

    def _release_lane(self, db: sqlite3.Connection, task: sqlite3.Row, now: str) -> None:
        result = db.execute("UPDATE writer_lanes SET owner_task=NULL, lease_expires_at=NULL, updated_at=? WHERE lane=? AND owner_task=? AND lease_epoch=?", (now, task["writer_lane"], task["task_key"], task["lease_epoch"]))
        if result.rowcount != 1:
            raise AdmissionBlocked("lane fence changed before release")
        db.execute("UPDATE tasks SET lease_owner=NULL, lease_expires_at=NULL, updated_at=? WHERE task_key=? AND lease_epoch=?", (now, task["task_key"], task["lease_epoch"]))

    def renew_lease(self, task_key: str, *, owner: str, lease_seconds: int = 60) -> None:
        _required_text(owner, "owner")
        _required_int(lease_seconds, "lease_seconds", minimum=1)
        now = _utc()
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            task = self._task_row(db, task_key)
            if task["lease_owner"] != owner or task["status"] not in ACTIVE_LEASE_STATES | {"lease_expired"}:
                raise AdmissionBlocked("lease is not owned by this task/owner")
            if task["status"] == "lease_expired" and task["provider_receipt_digest"] is None:
                raise AdmissionBlocked("expired intent requires authoritative reconciliation first")
            self._lane_guard(db, task, now=now, allow_expired_provider_receipt=task["status"] == "lease_expired")
            intent = db.execute("SELECT * FROM intents WHERE task_key=?", (task_key,)).fetchone()
            target = task["status"]
            if target == "lease_expired":
                target = intent["state"] if intent["state"] in {"admitted", "running"} else None
                if target is None:
                    raise AdmissionBlocked("expired task has no active authoritative state")
                self._transition(task["status"], target)
            expires = _plus_seconds(lease_seconds)
            db.execute("UPDATE tasks SET status=?, lease_expires_at=?, updated_at=? WHERE task_key=?", (target, expires, now, task_key))
            db.execute("UPDATE writer_lanes SET lease_expires_at=?, updated_at=? WHERE lane=? AND owner_task=? AND lease_epoch=?", (expires, now, task["writer_lane"], task_key, task["lease_epoch"]))

    def expire_leases(self, *, now: str | None = None) -> int:
        """Mark elapsed leases as held; never make them eligible again.

        The lane remains fenced by the task until an authoritative provider
        reconciliation or an operator-level cleanup outside this kernel.  This
        prevents a late provider response from colliding with a replacement.
        """
        current = now or _utc()
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            rows = db.execute(
                "SELECT * FROM tasks WHERE lease_expires_at IS NOT NULL AND lease_expires_at <= ? AND status IN ('intent-recorded', 'admitted', 'running')",
                (current,),
            ).fetchall()
            for row in rows:
                self._lane_guard(db, row, now=current, allow_expired_provider_receipt=True)
                self._transition(row["status"], "lease_expired")
                db.execute("UPDATE tasks SET status='lease_expired', hold_reason='lease expired; authoritative reconciliation required', updated_at=? WHERE task_key=?", (current, row["task_key"]))
                if row["status"] == "intent-recorded":
                    db.execute("UPDATE intents SET state='admission_unknown', updated_at=? WHERE task_key=?", (current, row["task_key"]))
                self._event(db, f"lease-expired:{row['task_key']}", row["task_key"], "lease_expired", {"writer_epoch": row["lease_epoch"]})
            return len(rows)

    def recover_after_restart(self) -> dict[str, int]:
        """Reconcile durable intents without ever re-dispatching them."""
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            now = _utc()
            rows = db.execute("SELECT * FROM intents WHERE state='intent-recorded'").fetchall()
            for row in rows:
                task = self._task_row(db, row["task_key"])
                self._lane_guard(db, task, now=now, allow_expired_provider_receipt=True)
                self._transition(task["status"], "admission_unknown")
                db.execute("UPDATE intents SET state='admission_unknown', updated_at=? WHERE task_key=?", (now, row["task_key"]))
                db.execute("UPDATE tasks SET status='admission_unknown', hold_reason='controller restarted before provider receipt', updated_at=? WHERE task_key=?", (now, row["task_key"]))
                self._event(db, f"restart-unknown:{row['task_key']}", row["task_key"], "restart_recovered_unknown", {})
            running = db.execute("SELECT COUNT(*) FROM tasks WHERE status IN ('running','admitted')").fetchone()[0]
            unknown = db.execute("SELECT COUNT(*) FROM tasks WHERE status='admission_unknown'").fetchone()[0]
            return {"converted_intents": len(rows), "running_or_admitted": running, "unknown": unknown}

    def set_control(self, state: str, *, reason: str) -> None:
        if state not in {CONTROL_RUNNING, CONTROL_PAUSED, CONTROL_EMERGENCY_STOP}:
            raise ValueError("invalid controller state")
        _required_text(reason, "reason")
        now = _utc()
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            old = db.execute("SELECT state FROM controls WHERE id=1").fetchone()[0]
            if old == state:
                return
            if state not in CONTROL_TRANSITIONS.get(old, set()):
                raise AdmissionBlocked(f"invalid controller transition {old}->{state}")
            db.execute("UPDATE controls SET state=?, reason=?, updated_at=? WHERE id=1", (state, reason, now))
            self._event(db, f"control:{state}:{now}", None, "control_changed", {"state": state, "reason_digest": _digest(reason)})

    def stop_lane(self, lane: str, *, reason: str) -> None:
        _required_text(lane, "lane")
        _required_text(reason, "reason")
        now = _utc()
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM writer_lanes WHERE lane=?", (lane,)).fetchone() is None:
                raise KernelError(f"unknown writer lane: {lane}")
            db.execute("UPDATE writer_lanes SET state='stopped', stop_reason=?, updated_at=? WHERE lane=?", (reason, now, lane))
            db.execute("UPDATE tasks SET status='held', hold_reason=?, updated_at=? WHERE writer_lane=? AND status IN ('proposed','scoped','review-cleared','eligible')", (f"lane stopped: {reason}", now, lane))
            self._event(db, f"lane-stop:{lane}:{now}", None, "writer_lane_stopped", {"lane": lane, "reason_digest": _digest(reason)})

    def reopen_lane(self, lane: str, *, reason: str) -> None:
        _required_text(lane, "lane")
        _required_text(reason, "reason")
        now = _utc()
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM writer_lanes WHERE lane=?", (lane,)).fetchone() is None:
                raise KernelError(f"unknown writer lane: {lane}")
            db.execute("UPDATE writer_lanes SET state='open', stop_reason=NULL, updated_at=? WHERE lane=?", (now, lane))
            self._event(db, f"lane-open:{lane}:{now}", None, "writer_lane_reopened", {"lane": lane, "reason_digest": _digest(reason)})

    def task(self, task_key: str) -> dict[str, Any]:
        def read(db: sqlite3.Connection) -> dict[str, Any]:
            row = self._task_row(db, task_key)
            result = dict(row)
            result["dependencies"] = [r[0] for r in db.execute("SELECT depends_on FROM dependencies WHERE task_key=? ORDER BY depends_on", (task_key,))]
            return result
        return self._run_read(read)

    def audit(self) -> dict[str, Any]:
        """Return a sanitized, deterministic audit snapshot.

        Provider IDs, raw review text and event payloads are intentionally not
        exported; digests and exact task/evidence refs remain available for an
        authorized independent reviewer.
        """
        def read(db: sqlite3.Connection) -> dict[str, Any]:
            control = dict(db.execute("SELECT state, updated_at FROM controls WHERE id=1").fetchone())
            tasks = []
            for row in db.execute("SELECT * FROM tasks ORDER BY task_key"):
                item = {key: row[key] for key in row.keys() if key in {
                    "task_key", "project", "task_id", "scope_revision", "scope_digest", "attempt",
                    "writer_lane", "baseline_commit", "required_model", "usage_tier", "budget_name",
                    "estimate_units", "reserved_units", "status", "evidence_hash",
                    "provider_receipt_digest", "lease_epoch", "lease_expires_at", "created_at", "updated_at",
                }}
                item["dependencies"] = [r[0] for r in db.execute("SELECT depends_on FROM dependencies WHERE task_key=? ORDER BY depends_on", (row["task_key"],))]
                tasks.append(item)
            events = [
                {
                    "sequence": row["sequence"],
                    "event_id_digest": hashlib.sha256(row["event_id"].encode("utf-8")).hexdigest(),
                    "task_key": row["task_key"],
                    "event_type": row["event_type"],
                    "payload_digest": row["payload_digest"],
                    "created_at": row["created_at"],
                }
                for row in db.execute("SELECT sequence, event_id, task_key, event_type, payload_digest, created_at FROM events ORDER BY sequence")
            ]
            return {
                "schema_version": SCHEMA_VERSION,
                "control": control,
                "budgets": [dict(row) for row in db.execute("SELECT name, max_units, reserved_units, consumed_units, expires_at, usage_tier, paid_fallback FROM budgets ORDER BY name")],
                "tasks": tasks,
                "writer_lanes": [dict(row) for row in db.execute("SELECT lane, state, lease_epoch, lease_expires_at, updated_at FROM writer_lanes ORDER BY lane")],
                "intents": [dict(row) for row in db.execute("SELECT intent_id, task_key, idempotency_key, writer_epoch, state, created_at, updated_at FROM intents ORDER BY created_at")],
                "events": events,
            }
        return self._run_read(read)

    def export_audit(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.audit(), indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _plus_seconds(seconds: int) -> str:
    return datetime.fromtimestamp(time.time() + seconds, timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")

