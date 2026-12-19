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


SCHEMA_VERSION = 1
CONTROL_RUNNING = "running"
CONTROL_PAUSED = "paused"
CONTROL_EMERGENCY_STOP = "emergency_stop"
TERMINAL_STATES = {"terminal_evidence", "independently_accepted", "successor_eligible"}
HOLD_STATES = {"admission_unknown", "held", "failed", "lease_expired", "budget_blocked"}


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


class DurableKernel:
    """SQLite-backed journal and admission control plane.

    A separate connection is opened for every operation.  This keeps the class
    safe for threads and makes process restart recovery exercise the same
    durable database that production adapters would use later.
    """

    def __init__(self, database: str | Path, *, read_attempts: int = 3, read_backoff: float = 0.01):
        self.database = str(database)
        self.read_attempts = max(1, int(read_attempts))
        self.read_backoff = max(0.0, float(read_backoff))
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
                CREATE INDEX IF NOT EXISTS events_task_idx ON events(task_key, sequence);
                CREATE INDEX IF NOT EXISTS tasks_lane_idx ON tasks(writer_lane, status);
                INSERT OR IGNORE INTO kernel_meta(key, value) VALUES ('schema_version', '1');
                INSERT OR IGNORE INTO controls(id, state, reason, updated_at)
                    VALUES (1, 'running', 'initial state', '1970-01-01T00:00:00.000Z');
                """
            )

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
        result = db.execute(
            "INSERT OR IGNORE INTO events(event_id, task_key, event_type, payload_digest, created_at) VALUES (?, ?, ?, ?, ?)",
            (event_id, task_key, event_type, _digest(payload), _utc()),
        )
        return result.rowcount == 1

    def append_event(self, event_id: str, event_type: str, payload: Mapping[str, Any], task_key: str | None = None) -> bool:
        """Append an idempotent, sanitized event; duplicate IDs are no-ops."""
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
        if usage_tier != "standard-included":
            raise AdmissionBlocked("only standard-included usage is permitted")
        if max_units < 0:
            raise ValueError("max_units must be non-negative")
        now = _utc()
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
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
    ) -> str:
        if attempt < 1 or estimate_units < 0:
            raise ValueError("attempt must be positive and estimate_units non-negative")
        if usage_tier != "standard-included":
            raise AdmissionBlocked("only standard-included usage is permitted")
        task_key = f"{project}/{task_id}@{scope_revision}#attempt-{attempt}"
        now = _utc()
        deps = tuple(dict.fromkeys(dependencies))
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM budgets WHERE name = ?", (budget_name,)).fetchone() is None:
                raise AdmissionBlocked(f"budget is not configured: {budget_name}")
            if db.execute("SELECT 1 FROM tasks WHERE task_key = ?", (task_key,)).fetchone() is not None:
                raise KernelError(f"duplicate task identity: {task_key}")
            for dependency in deps:
                if db.execute("SELECT 1 FROM tasks WHERE task_key = ?", (dependency,)).fetchone() is None:
                    raise KernelError(f"dependency does not exist: {dependency}")
            db.execute(
                """INSERT INTO tasks(task_key, project, task_id, scope_revision, attempt, writer_lane,
                   baseline_commit, required_model, usage_tier, budget_name, estimate_units, status,
                   created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'proposed', ?, ?)""",
                (task_key, project, task_id, scope_revision, attempt, writer_lane, baseline_commit,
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

    def mark_scoped(self, task_key: str, *, scope_digest: str) -> None:
        self._set_status(task_key, "scoped", {"scope_digest": scope_digest})

    def mark_review_cleared(self, task_key: str, *, review_receipt: str) -> None:
        if not review_receipt:
            raise AdmissionBlocked("review receipt is required")
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            row = self._task_row(db, task_key)
            if row["status"] not in {"proposed", "scoped", "review-cleared"}:
                raise AdmissionBlocked(f"cannot review-clear task in state {row['status']}")
            db.execute("UPDATE tasks SET status='review-cleared', review_receipt=?, updated_at=? WHERE task_key=?", (review_receipt, _utc(), task_key))
            self._event(db, f"review:{task_key}:{_digest(review_receipt)}", task_key, "review_cleared", {"receipt_digest": _digest(review_receipt)})

    def _set_status(self, task_key: str, status: str, payload: Mapping[str, Any]) -> None:
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            row = self._task_row(db, task_key)
            db.execute("UPDATE tasks SET status=?, updated_at=? WHERE task_key=?", (status, _utc(), task_key))
            self._event(db, f"status:{task_key}:{status}:{_digest(payload)}", task_key, status, payload)

    def _dependencies_ready(self, db: sqlite3.Connection, task_key: str) -> bool:
        rows = db.execute(
            """SELECT t.status FROM dependencies d JOIN tasks t ON t.task_key=d.depends_on
               WHERE d.task_key=?""", (task_key,)
        ).fetchall()
        return all(row[0] in {"independently_accepted", "successor-eligible", "successor_eligible"} for row in rows)

    def eligible(self, task_key: str) -> bool:
        def read(db: sqlite3.Connection) -> bool:
            task = self._task_row(db, task_key)
            control = db.execute("SELECT state FROM controls WHERE id=1").fetchone()[0]
            return (
                control == CONTROL_RUNNING
                and task["status"] in {"review-cleared", "eligible"}
                and self._dependencies_ready(db, task_key)
                and task["provider_receipt_digest"] is None
                and task["lease_owner"] is None
            )
        return bool(self._run_read(read))

    def prepare_admission(self, task_key: str, *, owner: str, lease_seconds: int = 60) -> str:
        """Persist write-ahead intent and a fenced lane lease.

        This is the only admission preparation operation.  It performs no
        external call, so a process crash after commit leaves an inspectable
        intent instead of an untracked provider submission.
        """
        if lease_seconds <= 0:
            raise ValueError("lease_seconds must be positive")
        now = _utc()
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            task = self._task_row(db, task_key)
            control = db.execute("SELECT state FROM controls WHERE id=1").fetchone()[0]
            if control != CONTROL_RUNNING:
                raise AdmissionBlocked(f"controller is {control}")
            if task["status"] not in {"review-cleared", "eligible"}:
                raise AdmissionBlocked(f"task is not eligible from {task['status']}")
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
            if lane["owner_task"] and lane["owner_task"] != task_key and lane["lease_expires_at"] and lane["lease_expires_at"] > now:
                raise AdmissionBlocked("writer lane is occupied")
            if task["provider_receipt_digest"] is not None or db.execute("SELECT 1 FROM intents WHERE task_key=?", (task_key,)).fetchone():
                raise AdmissionBlocked("task already has an admission intent or provider receipt")
            epoch = int(lane["lease_epoch"]) + 1
            expires_at = _plus_seconds(lease_seconds)
            intent_id = str(uuid.uuid4())
            idempotency_key = f"{task_key}:attempt-{task['attempt']}"
            db.execute("UPDATE writer_lanes SET owner_task=?, lease_epoch=?, lease_expires_at=?, updated_at=? WHERE lane=?", (task_key, epoch, expires_at, now, task["writer_lane"]))
            db.execute("UPDATE budgets SET reserved_units=reserved_units+?, updated_at=? WHERE name=?", (task["estimate_units"], now, task["budget_name"]))
            db.execute("UPDATE tasks SET status='intent-recorded', reserved_units=?, lease_owner=?, lease_epoch=?, lease_expires_at=?, updated_at=? WHERE task_key=?", (task["estimate_units"], owner, epoch, expires_at, now, task_key))
            db.execute("INSERT INTO intents(intent_id, task_key, idempotency_key, writer_epoch, state, created_at, updated_at) VALUES (?, ?, ?, ?, 'intent-recorded', ?, ?)", (intent_id, task_key, idempotency_key, epoch, now, now))
            self._event(db, f"intent:{intent_id}", task_key, "admission_intent_recorded", {"intent_id": intent_id, "writer_epoch": epoch, "idempotency_key": idempotency_key})
            return intent_id

    def record_provider_admission(self, task_key: str, *, intent_id: str, provider_receipt_id: str) -> None:
        if not provider_receipt_id:
            raise AdmissionUnknown("provider receipt is required to confirm admission")
        now = _utc()
        digest = hashlib.sha256(provider_receipt_id.encode("utf-8")).hexdigest()
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            task = self._task_row(db, task_key)
            intent = db.execute("SELECT * FROM intents WHERE intent_id=? AND task_key=?", (intent_id, task_key)).fetchone()
            if intent is None:
                raise AdmissionBlocked("unknown admission intent")
            existing = db.execute("SELECT task_key FROM provider_receipts WHERE provider_receipt_id=?", (provider_receipt_id,)).fetchone()
            if existing and existing[0] != task_key:
                raise KernelError("provider receipt is already bound to another task")
            if task["provider_receipt_digest"] and task["provider_receipt_digest"] != digest:
                raise KernelError("conflicting provider receipt")
            db.execute("INSERT OR IGNORE INTO provider_receipts(provider_receipt_id, task_key, receipt_digest, observed_at) VALUES (?, ?, ?, ?)", (provider_receipt_id, task_key, digest, now))
            db.execute("UPDATE intents SET state='admitted', updated_at=? WHERE intent_id=?", (now, intent_id))
            db.execute("UPDATE tasks SET status='admitted', provider_receipt_digest=?, updated_at=? WHERE task_key=?", (digest, now, task_key))
            self._event(db, f"provider-admitted:{task_key}:{digest}", task_key, "provider_admitted", {"receipt_digest": digest})

    def mark_running(self, task_key: str, *, intent_id: str) -> None:
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            self._task_row(db, task_key)
            intent = db.execute("SELECT state FROM intents WHERE intent_id=? AND task_key=?", (intent_id, task_key)).fetchone()
            if intent is None or intent[0] not in {"admitted", "running"}:
                raise AdmissionBlocked("task has no admitted intent")
            now = _utc()
            db.execute("UPDATE intents SET state='running', updated_at=? WHERE intent_id=?", (now, intent_id))
            db.execute("UPDATE tasks SET status='running', updated_at=? WHERE task_key=?", (now, task_key))
            self._event(db, f"running:{task_key}:{intent_id}", task_key, "provider_running", {"intent_id": intent_id})

    def record_admission_unknown(self, task_key: str, *, intent_id: str, reason: str) -> None:
        """Quarantine a timed-out submission; this never makes a task eligible."""
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            self._task_row(db, task_key)
            if db.execute("SELECT 1 FROM intents WHERE intent_id=? AND task_key=?", (intent_id, task_key)).fetchone() is None:
                raise AdmissionBlocked("unknown admission intent")
            now = _utc()
            db.execute("UPDATE intents SET state='admission_unknown', updated_at=? WHERE intent_id=?", (now, intent_id))
            db.execute("UPDATE tasks SET status='admission_unknown', hold_reason=?, updated_at=? WHERE task_key=?", (reason, now, task_key))
            self._event(db, f"unknown:{task_key}:{intent_id}", task_key, "admission_unknown", {"intent_id": intent_id, "reason": reason})

    def reconcile_unknown(self, task_key: str, *, provider_receipt_id: str | None, authoritative_non_admission: bool = False) -> str:
        """Resolve an unknown only with an authoritative provider answer.

        A receipt resumes the existing intent; an authoritative non-admission
        closes it as held.  ``None`` without that proof remains unknown.
        """
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            task = self._task_row(db, task_key)
            intent = db.execute("SELECT * FROM intents WHERE task_key=?", (task_key,)).fetchone()
            if task["status"] != "admission_unknown" or intent is None:
                raise AdmissionBlocked("task is not an admission unknown")
            if provider_receipt_id:
                digest = hashlib.sha256(provider_receipt_id.encode("utf-8")).hexdigest()
                existing = db.execute("SELECT task_key FROM provider_receipts WHERE provider_receipt_id=?", (provider_receipt_id,)).fetchone()
                if existing and existing[0] != task_key:
                    raise KernelError("provider receipt is bound to another task")
                db.execute("INSERT OR IGNORE INTO provider_receipts(provider_receipt_id, task_key, receipt_digest, observed_at) VALUES (?, ?, ?, ?)", (provider_receipt_id, task_key, digest, _utc()))
                db.execute("UPDATE intents SET state='admitted', updated_at=? WHERE task_key=?", (_utc(), task_key))
                db.execute("UPDATE tasks SET status='admitted', provider_receipt_digest=?, hold_reason=NULL, updated_at=? WHERE task_key=?", (digest, _utc(), task_key))
                self._event(db, f"reconciled:{task_key}:{digest}", task_key, "admission_reconciled", {"receipt_digest": digest})
                return "admitted"
            if authoritative_non_admission:
                db.execute("UPDATE intents SET state='quarantined', updated_at=? WHERE task_key=?", (_utc(), task_key))
                db.execute("UPDATE tasks SET status='held', hold_reason='authoritative non-admission; manual review required', updated_at=? WHERE task_key=?", (_utc(), task_key))
                self._event(db, f"quarantined:{task_key}", task_key, "admission_quarantined", {})
                return "held"
            raise AdmissionUnknown("provider identity remains ambiguous")

    def complete(self, task_key: str, *, evidence_hash: str, actual_units: int, independently_accepted: bool = False) -> None:
        if actual_units < 0:
            raise ValueError("actual_units must be non-negative")
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            task = self._task_row(db, task_key)
            if task["status"] not in {"admitted", "running", "terminal_evidence"}:
                raise AdmissionBlocked(f"cannot complete task in state {task['status']}")
            budget = db.execute("SELECT * FROM budgets WHERE name=?", (task["budget_name"],)).fetchone()
            projected = budget["consumed_units"] + actual_units
            if projected > budget["max_units"]:
                raise AdmissionBlocked("actual usage exceeds included budget")
            now = _utc()
            db.execute("UPDATE budgets SET reserved_units=MAX(0, reserved_units-?), consumed_units=consumed_units+?, updated_at=? WHERE name=?", (task["reserved_units"], actual_units, now, task["budget_name"]))
            status = "independently_accepted" if independently_accepted else "terminal_evidence"
            db.execute("UPDATE tasks SET status=?, evidence_hash=?, reserved_units=0, updated_at=? WHERE task_key=?", (status, evidence_hash, now, task_key))
            self._release_lane(db, task, now)
            self._event(db, f"complete:{task_key}:{evidence_hash}:{status}", task_key, status, {"evidence_hash": evidence_hash, "actual_units": actual_units})

    def independently_accept(self, task_key: str, *, review_receipt: str, artifact_hash: str) -> None:
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            task = self._task_row(db, task_key)
            if task["status"] != "terminal_evidence" or task["evidence_hash"] != artifact_hash:
                raise AdmissionBlocked("review must bind to the exact terminal artifact")
            now = _utc()
            db.execute("UPDATE tasks SET status='independently_accepted', review_receipt=?, updated_at=? WHERE task_key=?", (review_receipt, now, task_key))
            self._event(db, f"accepted:{task_key}:{_digest(review_receipt)}", task_key, "independent_acceptance", {"review_digest": _digest(review_receipt), "artifact_hash": artifact_hash})

    def _release_lane(self, db: sqlite3.Connection, task: sqlite3.Row, now: str) -> None:
        db.execute("UPDATE writer_lanes SET owner_task=NULL, lease_expires_at=NULL, updated_at=? WHERE lane=? AND owner_task=?", (now, task["writer_lane"], task["task_key"]))
        db.execute("UPDATE tasks SET lease_owner=NULL, lease_expires_at=NULL, updated_at=? WHERE task_key=?", (now, task["task_key"]))

    def renew_lease(self, task_key: str, *, owner: str, lease_seconds: int = 60) -> None:
        now = _utc()
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            task = self._task_row(db, task_key)
            if task["lease_owner"] != owner or task["status"] in HOLD_STATES:
                raise AdmissionBlocked("lease is not owned by this task/owner")
            expires = _plus_seconds(lease_seconds)
            db.execute("UPDATE tasks SET lease_expires_at=?, updated_at=? WHERE task_key=?", (expires, now, task_key))
            db.execute("UPDATE writer_lanes SET lease_expires_at=?, updated_at=? WHERE lane=? AND owner_task=?", (expires, now, task["writer_lane"], task_key))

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
                "SELECT task_key FROM tasks WHERE lease_expires_at IS NOT NULL AND lease_expires_at <= ? AND status NOT IN ('terminal_evidence', 'independently_accepted', 'successor_eligible', 'held', 'admission_unknown')",
                (current,),
            ).fetchall()
            for row in rows:
                db.execute("UPDATE tasks SET status='lease_expired', hold_reason='lease expired; provider reconciliation required', updated_at=? WHERE task_key=?", (current, row["task_key"]))
                self._event(db, f"lease-expired:{row['task_key']}", row["task_key"], "lease_expired", {})
            return len(rows)

    def recover_after_restart(self) -> dict[str, int]:
        """Reconcile durable intents without ever re-dispatching them."""
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            now = _utc()
            rows = db.execute("SELECT task_key, state FROM intents WHERE state='intent-recorded'").fetchall()
            for row in rows:
                db.execute("UPDATE intents SET state='admission_unknown', updated_at=? WHERE task_key=?", (now, row["task_key"]))
                db.execute("UPDATE tasks SET status='admission_unknown', hold_reason='controller restarted before provider receipt', updated_at=? WHERE task_key=?", (now, row["task_key"]))
                self._event(db, f"restart-unknown:{row['task_key']}", row["task_key"], "restart_recovered_unknown", {})
            running = db.execute("SELECT COUNT(*) FROM tasks WHERE status IN ('running','admitted')").fetchone()[0]
            unknown = db.execute("SELECT COUNT(*) FROM tasks WHERE status='admission_unknown'").fetchone()[0]
            return {"converted_intents": len(rows), "running_or_admitted": running, "unknown": unknown}

    def set_control(self, state: str, *, reason: str) -> None:
        if state not in {CONTROL_RUNNING, CONTROL_PAUSED, CONTROL_EMERGENCY_STOP}:
            raise ValueError("invalid controller state")
        now = _utc()
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("UPDATE controls SET state=?, reason=?, updated_at=? WHERE id=1", (state, reason, now))
            self._event(db, f"control:{state}:{now}", None, "control_changed", {"state": state, "reason": reason})

    def stop_lane(self, lane: str, *, reason: str) -> None:
        now = _utc()
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM writer_lanes WHERE lane=?", (lane,)).fetchone() is None:
                raise KernelError(f"unknown writer lane: {lane}")
            db.execute("UPDATE writer_lanes SET state='stopped', stop_reason=?, updated_at=? WHERE lane=?", (reason, now, lane))
            db.execute("UPDATE tasks SET status='held', hold_reason=?, updated_at=? WHERE writer_lane=? AND status IN ('proposed','scoped','review-cleared','eligible')", (f"lane stopped: {reason}", now, lane))
            self._event(db, f"lane-stop:{lane}:{now}", None, "writer_lane_stopped", {"lane": lane, "reason": reason})

    def reopen_lane(self, lane: str, *, reason: str) -> None:
        now = _utc()
        with self._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM writer_lanes WHERE lane=?", (lane,)).fetchone() is None:
                raise KernelError(f"unknown writer lane: {lane}")
            db.execute("UPDATE writer_lanes SET state='open', stop_reason=NULL, updated_at=? WHERE lane=?", (now, lane))
            self._event(db, f"lane-open:{lane}:{now}", None, "writer_lane_reopened", {"lane": lane, "reason": reason})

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
            control = dict(db.execute("SELECT state, reason, updated_at FROM controls WHERE id=1").fetchone())
            tasks = []
            for row in db.execute("SELECT * FROM tasks ORDER BY task_key"):
                item = {key: row[key] for key in row.keys() if key not in {"review_receipt", "lease_owner", "failure_reason", "hold_reason"}}
                item["dependencies"] = [r[0] for r in db.execute("SELECT depends_on FROM dependencies WHERE task_key=? ORDER BY depends_on", (row["task_key"],))]
                tasks.append(item)
            events = [dict(row) for row in db.execute("SELECT sequence, event_id, task_key, event_type, payload_digest, created_at FROM events ORDER BY sequence")]
            return {
                "schema_version": SCHEMA_VERSION,
                "control": control,
                "budgets": [dict(row) for row in db.execute("SELECT name, max_units, reserved_units, consumed_units, expires_at, usage_tier, paid_fallback FROM budgets ORDER BY name")],
                "tasks": tasks,
                "writer_lanes": [dict(row) for row in db.execute("SELECT lane, state, owner_task, lease_epoch, lease_expires_at, stop_reason FROM writer_lanes ORDER BY lane")],
                "intents": [dict(row) for row in db.execute("SELECT intent_id, task_key, idempotency_key, writer_epoch, state, created_at, updated_at FROM intents ORDER BY created_at")],
                "events": events,
            }
        return self._run_read(read)

    def export_audit(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.audit(), indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _plus_seconds(seconds: int) -> str:
    return datetime.fromtimestamp(time.time() + seconds, timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
