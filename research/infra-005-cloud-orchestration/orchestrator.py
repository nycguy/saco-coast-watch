"""INFRA-005-B-R2 deterministic synthetic orchestration core.

This module is standard-library-only and offline. The authority is an
immutable, database-pinned policy; task labels never become trusted resource
or producer identities. SQLite transactions are the durable boundary and all
adapters emit synthetic receipts or synthetic reconciliation evidence.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from types import MappingProxyType
from typing import Any, Mapping, Protocol

SCOPE_PREFIX = "research/infra-005-cloud-orchestration/"
ROLE_MODELS = {
    "planning": "GPT-6.2 High",
    "independent-review": "GPT-6.2 High",
    "reconciliation": "GPT-6.2 High",
    "codex": "GPT-5.6 Luna High",
    "work": "GPT-5.6 Luna High",
    "escalation": "GPT-6.2 High",
}
SCHEMA_VERSION = "2"


class OrchestrationError(RuntimeError):
    pass


class AdmissionRejected(OrchestrationError):
    pass


class StaleReceipt(OrchestrationError):
    pass


class AuthorityViolation(OrchestrationError):
    pass


class Clock(Protocol):
    def now(self) -> int: ...


class ManualClock:
    def __init__(self, value: int = 1_700_000_000) -> None:
        self.value = value

    def now(self) -> int:
        return self.value

    def advance(self, seconds: int) -> None:
        self.value += seconds


def digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _receipt_digest(receipt: Mapping[str, Any]) -> str:
    return digest({key: value for key, value in receipt.items() if key != "terminal_digest"})


def _review_decision_digest(review: Mapping[str, Any]) -> str:
    keys = ("review_decision", "reviewer_admission_id", "reviewer_producer_id", "reviewed_task_id", "reviewed_admission_id", "reviewed_attempt", "reviewed_checkpoint_identity", "reviewed_terminal_digest")
    return digest({key: review[key] for key in keys})


def _proof_digest(proof: Mapping[str, Any]) -> str:
    return digest({key: value for key, value in proof.items() if key != "proof_digest"})


@dataclass(frozen=True)
class ExecutionContext:
    model: str
    effort: str
    allowance: str
    authorization_digest: str
    branch: str
    scope: str = SCOPE_PREFIX
    producer_id: str = "synthetic-producer-primary"


@dataclass(frozen=True)
class Authority:
    assignment_digest: str
    branch: str
    scope_prefix: str = SCOPE_PREFIX
    effort: str = "high"
    allowance: str = "standard-included"
    window_start: int = 1000
    window_end: int = 2000
    authorization_digest: str = "infra-005-b-r2-owner-authorization"
    models: Mapping[str, str] = field(default_factory=lambda: dict(ROLE_MODELS))
    reconciliation_verifier_id: str = "synthetic-independent-reconciler"
    trusted_producer_ids: tuple[str, ...] = ("synthetic-producer-primary", "synthetic-producer-review")

    def __post_init__(self) -> None:
        object.__setattr__(self, "models", MappingProxyType(dict(sorted(dict(self.models).items()))))

    def policy_document(self) -> dict[str, Any]:
        return {"assignment_digest": self.assignment_digest, "branch": self.branch, "scope_prefix": self.scope_prefix, "effort": self.effort, "allowance": self.allowance, "window": [self.window_start, self.window_end], "authorization_digest": self.authorization_digest, "models": dict(self.models), "reconciliation_verifier_id": self.reconciliation_verifier_id, "trusted_producer_ids": list(self.trusted_producer_ids)}

    @property
    def authority_digest(self) -> str:
        return digest(self.policy_document())

    def normalized_path(self, path: str) -> str:
        candidate = PurePosixPath(path)
        if candidate.is_absolute() or ".." in candidate.parts:
            raise AuthorityViolation("path escapes authority scope")
        normalized = candidate.as_posix()
        if not normalized.startswith(self.scope_prefix) or normalized == self.scope_prefix:
            raise AuthorityViolation("path is outside authority scope")
        return normalized

    def normalized_resource_label(self, resource: str) -> str:
        value = str(resource).strip().casefold()
        candidate = PurePosixPath(value)
        if not value or candidate.is_absolute() or ".." in candidate.parts or "/" in value or value in {".", ".."}:
            raise AuthorityViolation("resource label is outside trusted policy")
        return candidate.as_posix()

    def resource_identity(self, resource: str) -> str:
        self.normalized_resource_label(resource)
        return digest({"policy": self.authority_digest, "branch": self.branch, "scope": self.scope_prefix, "protected_resource": "engineering-branch"})

    def producer_identity(self, producer_id: str) -> str:
        if producer_id not in self.trusted_producer_ids:
            raise AuthorityViolation("producer identity is not in trusted synthetic policy")
        return producer_id

    def reconciliation_identity(self) -> str:
        return digest({"policy": self.authority_digest, "producer_label": self.reconciliation_verifier_id})

    def validate_spec(self, spec: "TaskSpec") -> None:
        if spec.assignment_digest != self.assignment_digest:
            raise AuthorityViolation("assignment digest conflicts with immutable authority")
        if spec.expected_branch != self.branch:
            raise AuthorityViolation("branch conflicts with immutable authority")
        self.normalized_path(spec.path)
        if spec.role not in self.models or spec.model != self.models[spec.role]:
            raise AuthorityViolation("role/model conflicts with immutable authority")
        if spec.lane != spec.role:
            raise AuthorityViolation("lane and role conflict")
        if spec.effort != self.effort or spec.allowance != self.allowance:
            raise AuthorityViolation("effort or allowance expands immutable authority")
        if spec.review_target and spec.role != "independent-review":
            raise AuthorityViolation("only independent review may name a review target")
        self.normalized_resource_label(spec.resource)


@dataclass(frozen=True)
class TaskSpec:
    task_id: str
    lane: str
    feature: str
    assignment_digest: str
    expected_branch: str
    checkpoint_identity: str
    path: str
    resource: str
    role: str
    model: str
    effort: str
    allowance: str
    dependencies: tuple[str, ...] = ()
    successors: tuple[dict[str, Any], ...] = ()
    requires_acceptance: bool = False
    review_target: str | None = None
    callback_timeout: int = 30
    max_recoveries: int = 1
    expires_at: int | None = None

    def canonical(self) -> dict[str, Any]:
        return {"task_id": self.task_id, "lane": self.lane, "feature": self.feature, "assignment_digest": self.assignment_digest, "expected_branch": self.expected_branch, "checkpoint_identity": self.checkpoint_identity, "path": self.path, "resource": self.resource, "role": self.role, "model": self.model, "effort": self.effort, "allowance": self.allowance, "dependencies": list(self.dependencies), "successors": list(self.successors), "requires_acceptance": self.requires_acceptance, "review_target": self.review_target, "callback_timeout": self.callback_timeout, "max_recoveries": self.max_recoveries, "expires_at": self.expires_at}


@dataclass(frozen=True)
class AdapterContract:
    name: str
    role: str
    model: str
    live: bool = False

    def describe(self) -> dict[str, Any]:
        return {"name": self.name, "role": self.role, "model": self.model, "live": self.live, "synthetic": True}


class SyntheticAdapter:
    def __init__(self, role: str) -> None:
        self.contract = AdapterContract(f"synthetic-{role}", role, ROLE_MODELS[role])

    def terminal_receipt(self, admission: dict[str, Any], *, outcome: str = "success", result: Any = None, review: dict[str, Any] | None = None) -> dict[str, Any]:
        receipt: dict[str, Any] = {"synthetic": True, "terminal": True, "admission_id": admission["admission_id"], "task_id": admission["task_id"], "attempt": admission["attempt"], "assignment_digest": admission["assignment_digest"], "expected_branch": admission["expected_branch"], "checkpoint_identity": admission["checkpoint_identity"], "resource": admission["resource"], "writer_id": admission["writer_id"], "producer_id": admission["producer_id"], "adapter_role": self.contract.role, "model": self.contract.model, "effort": admission["effort"], "allowance": admission["allowance"], "outcome": outcome, "result": {} if result is None else result}
        if review:
            receipt.update(review)
        receipt["terminal_digest"] = _receipt_digest(receipt)
        return receipt


class PlanningAdapter(SyntheticAdapter):
    def __init__(self) -> None: super().__init__("planning")


class CodexAdapter(SyntheticAdapter):
    def __init__(self) -> None: super().__init__("codex")


class WorkAdapter(SyntheticAdapter):
    def __init__(self) -> None: super().__init__("work")


class IndependentReviewAdapter(SyntheticAdapter):
    def __init__(self) -> None: super().__init__("independent-review")

    def review_payload(self, reviewer_admission: dict[str, Any], target_admission: dict[str, Any], *, decision: str = "accept") -> dict[str, Any]:
        payload: dict[str, Any] = {"reviewed_task_id": target_admission["task_id"], "reviewed_admission_id": target_admission["admission_id"], "reviewed_attempt": target_admission["attempt"], "reviewed_checkpoint_identity": target_admission["checkpoint_identity"], "reviewed_terminal_digest": target_admission["terminal_digest"], "reviewer_id": reviewer_admission["writer_id"], "reviewer_producer_id": reviewer_admission["producer_id"], "reviewer_role": "independent-review", "reviewer_model": ROLE_MODELS["independent-review"], "reviewer_admission_id": reviewer_admission["admission_id"], "review_decision": decision}
        payload["review_decision_digest"] = _review_decision_digest(payload)
        return payload


@dataclass(frozen=True)
class SyntheticObservation:
    """Immutable, independently supplied synthetic reconciliation evidence."""

    synthetic: bool
    proof_kind: str
    admission_id: str
    task_id: str
    attempt: int
    resource: str
    producer_id: str
    verifier_id: str
    source: str
    proof_digest: str

    @classmethod
    def from_fields(cls, *, proof_kind: str, admission_id: str, task_id: str, attempt: int, resource: str, producer_id: str, verifier_id: str, source: str = "independent-synthetic-verifier") -> "SyntheticObservation":
        fields = {"synthetic": True, "proof_kind": proof_kind, "admission_id": admission_id, "task_id": task_id, "attempt": attempt, "resource": resource, "producer_id": producer_id, "verifier_id": verifier_id, "source": source}
        return cls(**fields, proof_digest=_proof_digest(fields))

    def as_dict(self) -> dict[str, Any]:
        return {"synthetic": self.synthetic, "proof_kind": self.proof_kind, "admission_id": self.admission_id, "task_id": self.task_id, "attempt": self.attempt, "resource": self.resource, "producer_id": self.producer_id, "verifier_id": self.verifier_id, "source": self.source, "proof_digest": self.proof_digest}


class ReconciliationAdapter(SyntheticAdapter):
    def __init__(self) -> None: super().__init__("reconciliation")


class EscalationAdapter(SyntheticAdapter):
    def __init__(self) -> None: super().__init__("escalation")


class Orchestrator:
    def __init__(self, database: str | Path, *, clock: Clock, context: ExecutionContext, authority: Authority) -> None:
        self.database = str(database)
        self.clock = clock
        self.context = context
        self.authority = authority
        self._db = sqlite3.connect(self.database, timeout=5, isolation_level=None, check_same_thread=False)
        self._db.row_factory = sqlite3.Row
        self._db.execute("PRAGMA foreign_keys = ON")
        self._db.execute("PRAGMA busy_timeout = 5000")
        self._create_schema()

    def close(self) -> None:
        self._db.close()

    def _create_schema(self) -> None:
        self._db.executescript(
            """
            CREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS tasks(
              task_id TEXT PRIMARY KEY, spec_json TEXT NOT NULL, spec_digest TEXT NOT NULL,
              resource_id TEXT NOT NULL DEFAULT '', lane TEXT NOT NULL, feature TEXT NOT NULL,
              attempt INTEGER NOT NULL, state TEXT NOT NULL, accepted INTEGER NOT NULL,
              terminal_digest TEXT, recovery_count INTEGER NOT NULL,
              created_at INTEGER NOT NULL, updated_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS admissions(
              admission_id TEXT PRIMARY KEY, task_id TEXT NOT NULL, attempt INTEGER NOT NULL,
              resource TEXT NOT NULL, resource_id TEXT NOT NULL DEFAULT '', writer_id TEXT NOT NULL,
              producer_id TEXT NOT NULL DEFAULT '', adapter_role TEXT NOT NULL, model TEXT NOT NULL,
              effort TEXT NOT NULL, allowance TEXT NOT NULL, assignment_digest TEXT NOT NULL,
              expected_branch TEXT NOT NULL, checkpoint_identity TEXT NOT NULL, state TEXT NOT NULL,
              reserved_at INTEGER NOT NULL, acknowledged_at INTEGER, deadline INTEGER,
              terminal_digest TEXT
            );
            CREATE UNIQUE INDEX IF NOT EXISTS admission_resource_guard
              ON admissions(resource_id) WHERE state IN ('reserved','active','unknown');
            CREATE TABLE IF NOT EXISTS events(
              seq INTEGER PRIMARY KEY AUTOINCREMENT, event_id TEXT NOT NULL UNIQUE, kind TEXT NOT NULL,
              task_id TEXT NOT NULL, attempt INTEGER NOT NULL, admission_id TEXT,
              payload_json TEXT NOT NULL, synthetic INTEGER NOT NULL, created_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS escalations(
              incident_key TEXT PRIMARY KEY, task_id TEXT NOT NULL, reason TEXT NOT NULL,
              event_id TEXT NOT NULL, created_at INTEGER NOT NULL
            );
            """
        )
        self._ensure_column("tasks", "resource_id", "TEXT NOT NULL DEFAULT ''")
        self._ensure_column("admissions", "resource_id", "TEXT NOT NULL DEFAULT ''")
        self._ensure_column("admissions", "producer_id", "TEXT NOT NULL DEFAULT ''")
        self._pin_authority()

    def _ensure_column(self, table: str, column: str, declaration: str) -> None:
        columns = {row[1] for row in self._db.execute(f"PRAGMA table_info({table})")}
        if column not in columns:
            self._db.execute(f"ALTER TABLE {table} ADD COLUMN {column} {declaration}")

    def _pin_authority(self) -> None:
        policy_json = json.dumps(self.authority.policy_document(), sort_keys=True, separators=(",", ":"))
        existing = {row["key"]: row["value"] for row in self._db.execute("SELECT key,value FROM meta")}
        populated = self._db.execute("SELECT (SELECT COUNT(*) FROM tasks)+(SELECT COUNT(*) FROM admissions)").fetchone()[0] > 0
        if "authority_digest" not in existing:
            if populated:
                raise AuthorityViolation("database has no immutable authority pin")
            self._db.execute("INSERT INTO meta(key,value) VALUES('schema_version',?),('authority_digest',?),('policy_json',?)", (SCHEMA_VERSION, self.authority.authority_digest, policy_json))
            return
        if existing.get("schema_version") != SCHEMA_VERSION or existing.get("authority_digest") != self.authority.authority_digest or existing.get("policy_json") != policy_json:
            raise AuthorityViolation("database-pinned authority or schema conflicts on reopen")

    def _tx(self) -> None:
        self._db.execute("BEGIN IMMEDIATE")

    def _row(self, task_id: str) -> sqlite3.Row:
        row = self._db.execute("SELECT * FROM tasks WHERE task_id=?", (task_id,)).fetchone()
        if row is None:
            raise KeyError(task_id)
        return row

    def _admission_row(self, admission_id: str) -> sqlite3.Row:
        row = self._db.execute("SELECT * FROM admissions WHERE admission_id=?", (admission_id,)).fetchone()
        if row is None:
            raise StaleReceipt("unknown admission")
        return row

    def _event(self, kind: str, task_id: str, attempt: int, payload: dict[str, Any], admission_id: str | None = None) -> str:
        event_id = digest({"kind": kind, "task_id": task_id, "attempt": attempt, "admission_id": admission_id, "payload": payload})
        self._db.execute("INSERT OR IGNORE INTO events(event_id,kind,task_id,attempt,admission_id,payload_json,synthetic,created_at) VALUES(?,?,?,?,?,?,?,?)", (event_id, kind, task_id, attempt, admission_id, json.dumps(payload, sort_keys=True), 1, self.clock.now()))
        return event_id

    def _controls(self) -> tuple[bool, bool, int]:
        rows = {row["key"]: row["value"] for row in self._db.execute("SELECT key,value FROM meta")}
        expiry = int(rows.get("expiry") or self.authority.window_end)
        return rows.get("paused") == "1", rows.get("stop") == "1", expiry

    def _context_allowed(self, spec: TaskSpec) -> None:
        if self.context.model != spec.model or self.context.effort != spec.effort or self.context.allowance != spec.allowance:
            raise AdmissionRejected("runtime model, effort or allowance mismatch")
        if self.context.branch != self.authority.branch or self.context.scope != self.authority.scope_prefix:
            raise AdmissionRejected("runtime branch or scope mismatch")
        if self.context.authorization_digest != self.authority.authorization_digest or self.context.producer_id not in self.authority.trusted_producer_ids:
            raise AdmissionRejected("runtime authorization mismatch")

    def register(self, spec: TaskSpec) -> bool:
        self.authority.validate_spec(spec)
        resource_id = self.authority.resource_identity(spec.resource)
        now = self.clock.now()
        self._tx()
        try:
            existing = self._db.execute("SELECT * FROM tasks WHERE task_id=?", (spec.task_id,)).fetchone()
            canonical = json.dumps(spec.canonical(), sort_keys=True, separators=(",", ":"))
            spec_digest = digest(spec.canonical())
            if existing:
                if existing["spec_digest"] != spec_digest or existing["resource_id"] != resource_id:
                    raise AuthorityViolation("conflicting re-registration or protected-resource mutation rejected")
                self._db.commit()
                return False
            self._db.execute("INSERT INTO tasks(task_id,spec_json,spec_digest,resource_id,lane,feature,attempt,state,accepted,terminal_digest,recovery_count,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)", (spec.task_id, canonical, spec_digest, resource_id, spec.lane, spec.feature, 1, "waiting", 0, None, 0, now, now))
            self._event("task_registered", spec.task_id, 1, {"spec_digest": spec_digest, "authority_digest": self.authority.authority_digest, "resource_id": resource_id})
            self._db.commit()
            return True
        except Exception:
            self._db.rollback()
            raise

    def task(self, task_id: str) -> dict[str, Any]:
        row = self._row(task_id)
        result = dict(row)
        result["spec"] = json.loads(result.pop("spec_json"))
        return result

    def _spec(self, row: sqlite3.Row) -> dict[str, Any]:
        return json.loads(row["spec_json"])

    def _dependency_status(self, spec: dict[str, Any]) -> tuple[str, str | None]:
        for dep_id in spec["dependencies"]:
            dep = self._row(dep_id)
            if dep["state"] in {"failed", "blocked", "expired", "stopped"}:
                return "blocked", f"dependency {dep_id} is {dep['state']}"
            if dep["state"] != "completed":
                return "waiting", f"dependency {dep_id} is {dep['state']}"
            dep_spec = self._spec(dep)
            if dep_spec["requires_acceptance"] and not dep["accepted"] and spec["role"] != "independent-review":
                return "waiting", f"dependency {dep_id} lacks independent acceptance"
        return "ready", None

    def eligibility(self, task_id: str) -> dict[str, Any]:
        row = self._row(task_id)
        spec = self._spec(row)
        if row["state"] == "completed":
            return {"task_id": task_id, "status": "complete", "eligible": False, "reason": "complete"}
        if row["state"] in {"failed", "terminal", "stopped", "expired", "blocked"}:
            return {"task_id": task_id, "status": "blocked", "eligible": False, "reason": row["state"]}
        if row["state"] in {"reserved", "active"}:
            return {"task_id": task_id, "status": "waiting", "eligible": False, "reason": f"admission is {row['state']}"}
        if row["state"] == "unknown":
            return {"task_id": task_id, "status": "unknown", "eligible": False, "reason": "anchored reconciliation or exact late terminal receipt required"}
        paused, stopped, expiry = self._controls()
        now = self.clock.now()
        if stopped:
            return {"task_id": task_id, "status": "blocked", "eligible": False, "reason": "project stop requested"}
        if now < self.authority.window_start or now >= min(self.authority.window_end, expiry):
            return {"task_id": task_id, "status": "blocked", "eligible": False, "reason": "global window expired or not active"}
        if paused:
            return {"task_id": task_id, "status": "waiting", "eligible": False, "reason": "project paused"}
        if spec["expires_at"] is not None and now >= spec["expires_at"]:
            return {"task_id": task_id, "status": "blocked", "eligible": False, "reason": "task expired"}
        status, reason = self._dependency_status(spec)
        return {"task_id": task_id, "status": status, "eligible": status == "ready", "reason": reason}

    def _task_admission(self, task_id: str, attempt: int) -> sqlite3.Row | None:
        return self._db.execute("SELECT * FROM admissions WHERE task_id=? AND attempt=?", (task_id, attempt)).fetchone()

    def _reserve_locked(self, task_id: str, writer_id: str) -> dict[str, Any]:
        row = self._row(task_id)
        spec = self._spec(row)
        eligibility = self.eligibility(task_id)
        if not eligibility["eligible"]:
            raise AdmissionRejected(eligibility["reason"] or eligibility["status"])
        self._context_allowed(TaskSpec(**spec))
        existing = self._task_admission(task_id, row["attempt"])
        producer_id = self.authority.producer_identity(self.context.producer_id)
        if existing and existing["state"] in {"reserved", "active", "unknown"}:
            if existing["writer_id"] == writer_id and existing["producer_id"] == producer_id:
                return dict(existing)
            raise AdmissionRejected("task attempt already has another admission")
        resource_id = row["resource_id"]
        if not resource_id:
            raise AuthorityViolation("task has no trusted protected-resource identity")
        admission_id = digest({"task_id": task_id, "attempt": row["attempt"], "resource_id": resource_id, "producer_id": producer_id, "authority": self.authority.authority_digest})
        now = self.clock.now()
        try:
            self._db.execute("INSERT INTO admissions(admission_id,task_id,attempt,resource,resource_id,writer_id,producer_id,adapter_role,model,effort,allowance,assignment_digest,expected_branch,checkpoint_identity,state,reserved_at,acknowledged_at,deadline,terminal_digest) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (admission_id, task_id, row["attempt"], resource_id, resource_id, writer_id, producer_id, spec["role"], spec["model"], spec["effort"], spec["allowance"], spec["assignment_digest"], spec["expected_branch"], spec["checkpoint_identity"], "reserved", now, None, None, None))
        except sqlite3.IntegrityError as error:
            raise AdmissionRejected("protected resource is already reserved by another task") from error
        self._db.execute("UPDATE tasks SET state='reserved',updated_at=? WHERE task_id=?", (now, task_id))
        self._event("admission_reserved", task_id, row["attempt"], {"resource_id": resource_id, "producer_id": producer_id, "authority_digest": self.authority.authority_digest}, admission_id)
        return dict(self._admission_row(admission_id))

    def reserve(self, task_id: str, writer_id: str) -> dict[str, Any]:
        self._tx()
        try:
            result = self._reserve_locked(task_id, writer_id)
            self._db.commit()
            return result
        except Exception:
            self._db.rollback()
            raise

    def _ack_locked(self, admission_id: str, writer_id: str) -> dict[str, Any]:
        admission = self._admission_row(admission_id)
        if admission["writer_id"] != writer_id or admission["producer_id"] != self.authority.producer_identity(self.context.producer_id) or admission["state"] != "reserved":
            raise AdmissionRejected("reservation acknowledgement ownership/state mismatch")
        task = self._row(admission["task_id"])
        spec = self._spec(task)
        paused, stopped, expiry = self._controls()
        now = self.clock.now()
        if now < self.authority.window_start or now >= min(self.authority.window_end, expiry) or paused or stopped or (spec["expires_at"] is not None and now >= spec["expires_at"]):
            raise AdmissionRejected("project control blocks acknowledgement")
        deadline = now + spec["callback_timeout"]
        self._db.execute("UPDATE admissions SET state='active',acknowledged_at=?,deadline=? WHERE admission_id=?", (now, deadline, admission_id))
        self._db.execute("UPDATE tasks SET state='active',updated_at=? WHERE task_id=?", (now, task["task_id"]))
        self._event("admission_acknowledged", task["task_id"], task["attempt"], {"deadline": deadline, "producer_id": admission["producer_id"]}, admission_id)
        return dict(self._admission_row(admission_id))

    def acknowledge(self, admission_id: str, writer_id: str) -> dict[str, Any]:
        self._tx()
        try:
            result = self._ack_locked(admission_id, writer_id)
            self._db.commit()
            return result
        except Exception:
            self._db.rollback()
            raise

    def admission(self, admission_id: str) -> dict[str, Any]:
        return dict(self._admission_row(admission_id))

    def drive_once(self) -> dict[str, Any] | None:
        """Skip ineligible candidates and admit at most one eligible task."""
        self._tx()
        try:
            candidates = self._db.execute("SELECT task_id FROM tasks WHERE state='waiting' ORDER BY created_at,task_id").fetchall()
            for item in candidates:
                task_id = item["task_id"]
                eligibility = self.eligibility(task_id)
                if not eligibility["eligible"]:
                    self._event("candidate_skipped", task_id, self._row(task_id)["attempt"], {"status": eligibility["status"], "reason": eligibility["reason"]})
                    continue
                row = self._row(task_id)
                writer = f"driver:{task_id}:{row['attempt']}"
                self._db.execute("SAVEPOINT candidate_admission")
                try:
                    admission = self._reserve_locked(task_id, writer)
                    active = self._ack_locked(admission["admission_id"], writer)
                    self._db.execute("RELEASE SAVEPOINT candidate_admission")
                    self._db.commit()
                    return active
                except (AdmissionRejected, AuthorityViolation, sqlite3.IntegrityError) as error:
                    self._db.execute("ROLLBACK TO SAVEPOINT candidate_admission")
                    self._db.execute("RELEASE SAVEPOINT candidate_admission")
                    self._event("candidate_skipped", task_id, row["attempt"], {"status": "ineligible", "reason": str(error)})
                    continue
            self._db.commit()
            return None
        except Exception:
            self._db.rollback()
            raise

    def _build_successor(self, parent: sqlite3.Row, raw: dict[str, Any]) -> TaskSpec:
        parent_spec = self._spec(parent)
        values = dict(raw)
        values.setdefault("lane", "codex")
        values.setdefault("feature", parent_spec["feature"])
        values.setdefault("assignment_digest", self.authority.assignment_digest)
        values.setdefault("expected_branch", self.authority.branch)
        values.setdefault("checkpoint_identity", f"cp-{values['task_id']}")
        values.setdefault("path", parent_spec["path"])
        values.setdefault("resource", parent_spec["resource"])
        values.setdefault("role", values["lane"])
        values.setdefault("model", self.authority.models.get(values["role"], ""))
        values.setdefault("effort", self.authority.effort)
        values.setdefault("allowance", self.authority.allowance)
        dependencies = list(values.get("dependencies") or [])
        if parent["task_id"] not in dependencies:
            dependencies.append(parent["task_id"])
        values["dependencies"] = dependencies
        values.setdefault("successors", [])
        values.setdefault("requires_acceptance", False)
        values.setdefault("review_target", None)
        values.setdefault("callback_timeout", parent_spec["callback_timeout"])
        values.setdefault("max_recoveries", parent_spec["max_recoveries"])
        inherited_expiry = parent_spec["expires_at"]
        child_expiry = values.get("expires_at")
        if inherited_expiry is not None and (child_expiry is None or child_expiry > inherited_expiry):
            child_expiry = inherited_expiry
        values["expires_at"] = child_expiry
        spec = TaskSpec(**values)
        self.authority.validate_spec(spec)
        if spec.assignment_digest != parent_spec["assignment_digest"] or spec.expected_branch != parent_spec["expected_branch"]:
            raise AuthorityViolation("successor expands assignment or branch authority")
        return spec

    def _register_successors_locked(self, parent: sqlite3.Row) -> list[str]:
        created: list[str] = []
        for raw in self._spec(parent)["successors"]:
            spec = self._build_successor(parent, raw)
            resource_id = self.authority.resource_identity(spec.resource)
            existing = self._db.execute("SELECT * FROM tasks WHERE task_id=?", (spec.task_id,)).fetchone()
            canonical = json.dumps(spec.canonical(), sort_keys=True, separators=(",", ":"))
            if existing:
                if existing["spec_digest"] != digest(spec.canonical()) or existing["resource_id"] != resource_id:
                    raise AuthorityViolation("successor re-registration conflicts with immutable authority")
                continue
            now = self.clock.now()
            self._db.execute("INSERT INTO tasks(task_id,spec_json,spec_digest,resource_id,lane,feature,attempt,state,accepted,terminal_digest,recovery_count,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)", (spec.task_id, canonical, digest(spec.canonical()), resource_id, spec.lane, spec.feature, 1, "waiting", 0, None, 0, now, now))
            self._event("successor_registered", spec.task_id, 1, {"depends_on": list(spec.dependencies), "resource_id": resource_id, "authority_digest": self.authority.authority_digest})
            created.append(spec.task_id)
        return created

    def _validate_receipt(self, receipt: dict[str, Any]) -> tuple[sqlite3.Row, sqlite3.Row]:
        required = {"synthetic", "terminal", "admission_id", "task_id", "attempt", "assignment_digest", "expected_branch", "checkpoint_identity", "resource", "writer_id", "producer_id", "adapter_role", "model", "effort", "allowance", "outcome", "result", "terminal_digest"}
        missing = required - set(receipt)
        if missing or receipt.get("synthetic") is not True or receipt.get("terminal") is not True:
            raise StaleReceipt(f"incomplete or non-synthetic receipt: {sorted(missing)}")
        admission = self._admission_row(receipt["admission_id"])
        task = self._row(receipt["task_id"])
        if admission["task_id"] != task["task_id"] or admission["attempt"] != receipt["attempt"] or admission["state"] not in {"active", "unknown"}:
            raise StaleReceipt("receipt admission or attempt is stale")
        for key in ("task_id", "attempt", "assignment_digest", "expected_branch", "checkpoint_identity", "resource", "writer_id", "producer_id", "adapter_role", "model", "effort", "allowance"):
            if receipt[key] != admission[key]:
                raise StaleReceipt(f"receipt {key} mismatch")
        if receipt["producer_id"] != self.authority.producer_identity(self.context.producer_id):
            raise StaleReceipt("receipt producer is not anchored to trusted policy")
        if receipt["terminal_digest"] != _receipt_digest(receipt) or receipt["outcome"] not in {"success", "failure"}:
            raise StaleReceipt("terminal digest or outcome mismatch")
        return admission, task

    def _accept_review_locked(self, review_receipt: dict[str, Any], review_admission: sqlite3.Row, review_task: sqlite3.Row) -> None:
        required = {"reviewed_task_id", "reviewed_admission_id", "reviewed_attempt", "reviewed_checkpoint_identity", "reviewed_terminal_digest", "reviewer_id", "reviewer_producer_id", "reviewer_role", "reviewer_model", "reviewer_admission_id", "review_decision", "review_decision_digest"}
        if not required.issubset(review_receipt):
            raise StaleReceipt("independent acceptance provenance is incomplete")
        review_spec = self._spec(review_task)
        if review_spec["role"] != "independent-review" or review_spec.get("review_target") != review_receipt["reviewed_task_id"]:
            raise StaleReceipt("receipt does not name the registered review target")
        target = self._row(review_receipt["reviewed_task_id"])
        target_spec = self._spec(target)
        if review_admission["adapter_role"] != "independent-review" or review_receipt["reviewer_role"] != "independent-review" or review_receipt["reviewer_model"] != ROLE_MODELS["independent-review"]:
            raise StaleReceipt("reviewer role/model is not independent")
        if review_receipt["reviewer_admission_id"] != review_admission["admission_id"] or review_receipt["reviewer_id"] != review_admission["writer_id"] or review_receipt["reviewer_producer_id"] != review_admission["producer_id"]:
            raise StaleReceipt("reviewer admission or producer identity mismatch")
        target_admission = self._admission_row(review_receipt["reviewed_admission_id"])
        if target_admission["task_id"] != target["task_id"] or target_admission["attempt"] != review_receipt["reviewed_attempt"] or target_admission["state"] != "terminal" or target["state"] != "completed" or target_spec["requires_acceptance"] is not True:
            raise StaleReceipt("review target is not the exact completed acceptance target")
        if target_admission["producer_id"] == review_receipt["reviewer_producer_id"]:
            raise StaleReceipt("same trusted producer cannot independently review itself")
        if review_receipt["reviewed_checkpoint_identity"] != target_admission["checkpoint_identity"] or review_receipt["reviewed_terminal_digest"] != target_admission["terminal_digest"]:
            raise StaleReceipt("reviewed checkpoint or terminal digest mismatch")
        if review_receipt["review_decision"] != "accept" or review_receipt["review_decision_digest"] != _review_decision_digest(review_receipt):
            raise StaleReceipt("review decision digest mismatch")
        self._db.execute("UPDATE tasks SET accepted=1,updated_at=? WHERE task_id=?", (self.clock.now(), target["task_id"]))
        self._event("independent_acceptance", target["task_id"], target["attempt"], {"review_admission_id": review_admission["admission_id"], "reviewer_producer_id": review_admission["producer_id"], "reviewed_admission_id": target_admission["admission_id"], "reviewed_terminal_digest": target_admission["terminal_digest"]}, review_admission["admission_id"])

    def submit_receipt(self, receipt: dict[str, Any]) -> dict[str, Any]:
        self._tx()
        try:
            admission, task = self._validate_receipt(receipt)
            now = self.clock.now()
            terminal_state = "completed" if receipt["outcome"] == "success" else "failed"
            self._db.execute("UPDATE admissions SET state='terminal',terminal_digest=? WHERE admission_id=?", (receipt["terminal_digest"], admission["admission_id"]))
            self._db.execute("UPDATE tasks SET state=?,terminal_digest=?,updated_at=? WHERE task_id=?", (terminal_state, receipt["terminal_digest"], now, task["task_id"]))
            event_kind = "late_terminal_reconciled" if admission["state"] == "unknown" else "terminal_receipt"
            event_id = self._event(event_kind, task["task_id"], task["attempt"], {"receipt_digest": receipt["terminal_digest"], "outcome": receipt["outcome"], "admission_id": admission["admission_id"]}, admission["admission_id"])
            successors = self._register_successors_locked(task) if terminal_state == "completed" else []
            accepted = None
            if terminal_state == "completed" and self._spec(task)["role"] == "independent-review":
                self._accept_review_locked(receipt, admission, task)
                accepted = receipt["reviewed_task_id"]
            self._db.commit()
            return {"event_id": event_id, "task_id": task["task_id"], "state": terminal_state, "successors": successors, "accepted_task": accepted, "reconciled_late": admission["state"] == "unknown"}
        except Exception:
            self._db.rollback()
            raise

    def mark_unknown(self, admission_id: str) -> dict[str, Any]:
        self._tx()
        try:
            admission = self._admission_row(admission_id)
            if admission["state"] != "active" or admission["deadline"] is None or self.clock.now() <= admission["deadline"]:
                raise AdmissionRejected("callback is not overdue")
            self._db.execute("UPDATE admissions SET state='unknown' WHERE admission_id=?", (admission_id,))
            self._db.execute("UPDATE tasks SET state='unknown',updated_at=? WHERE task_id=?", (self.clock.now(), admission["task_id"]))
            self._event("execution_unknown", admission["task_id"], admission["attempt"], {"deadline": admission["deadline"], "resource_id": admission["resource_id"], "producer_id": admission["producer_id"]}, admission_id)
            self._db.commit()
            return dict(self._admission_row(admission_id))
        except Exception:
            self._db.rollback()
            raise

    def reconciliation_proof(self, admission_id: str, *, kind: str = "safe-termination") -> dict[str, Any]:
        raise AuthorityViolation("orchestrator cannot manufacture reconciliation observations")

    def _validate_reconciliation_proof(self, admission: sqlite3.Row, proof: dict[str, Any]) -> None:
        required = {"synthetic", "proof_kind", "admission_id", "task_id", "attempt", "resource", "producer_id", "verifier_id", "source", "proof_digest"}
        if not required.issubset(proof) or proof.get("synthetic") is not True:
            raise AuthorityViolation("complete synthetic reconciliation evidence is required")
        for key in ("admission_id", "task_id", "attempt", "resource"):
            if proof[key] != admission[key]:
                raise AuthorityViolation("reconciliation evidence is bound to another admission")
        if proof["producer_id"] != self.authority.reconciliation_identity() or proof["verifier_id"] != self.authority.reconciliation_verifier_id or proof["source"] != "independent-synthetic-verifier":
            raise AuthorityViolation("reconciliation producer is not trusted policy")
        if proof["producer_id"] == admission["producer_id"] or proof["verifier_id"] == admission["writer_id"]:
            raise AuthorityViolation("self-supplied reconciliation evidence is forbidden")
        if proof["proof_kind"] not in {"non-admission", "safe-termination"} or proof["proof_digest"] != _proof_digest(proof):
            raise AuthorityViolation("reconciliation evidence digest or kind is invalid")

    def _escalate_locked(self, task_id: str, reason: str, admission_id: str | None = None) -> dict[str, Any]:
        task = self._row(task_id)
        incident = digest({"task_id": task_id, "attempt": task["attempt"], "reason": reason, "admission_id": admission_id})
        inserted = self._db.execute("INSERT OR IGNORE INTO escalations(incident_key,task_id,reason,event_id,created_at) VALUES(?,?,?,?,?)", (incident, task_id, reason, incident, self.clock.now())).rowcount
        if inserted:
            self._event("escalation", task_id, task["attempt"], {"reason": reason, "incident_key": incident}, admission_id)
        return {"task_id": task_id, "reason": reason, "incident_key": incident, "deduplicated": not bool(inserted)}

    def recover(self, admission_id: str, proof: dict[str, Any]) -> dict[str, Any]:
        self._tx()
        try:
            admission = self._admission_row(admission_id)
            if admission["state"] not in {"reserved", "unknown"}:
                raise AdmissionRejected("only reserved or unknown admissions can be bounded-recovered")
            self._validate_reconciliation_proof(admission, proof)
            task = self._row(admission["task_id"])
            spec = self._spec(task)
            paused, stopped, expiry = self._controls()
            now = self.clock.now()
            if paused or stopped or now < self.authority.window_start or now >= min(self.authority.window_end, expiry) or (spec["expires_at"] is not None and now >= spec["expires_at"]):
                raise AdmissionRejected("project control blocks recovery")
            if task["recovery_count"] >= spec["max_recoveries"]:
                escalation = self._escalate_locked(task["task_id"], "recovery-bound-exhausted", admission_id=admission_id)
                self._db.execute("UPDATE tasks SET state='blocked',updated_at=? WHERE task_id=?", (now, task["task_id"]))
                self._db.commit()
                return {"task_id": task["task_id"], "state": "blocked", "escalation": escalation}
            self._db.execute("UPDATE admissions SET state='terminated' WHERE admission_id=?", (admission_id,))
            self._db.execute("UPDATE tasks SET state='waiting',attempt=attempt+1,recovery_count=recovery_count+1,updated_at=? WHERE task_id=?", (now, task["task_id"]))
            self._event("admission_terminated_for_recovery", task["task_id"], task["attempt"], {"proof_digest": proof["proof_digest"], "resource_id": admission["resource_id"], "reconciliation_producer_id": proof["producer_id"]}, admission_id)
            self._db.commit()
            return {"task_id": task["task_id"], "state": "waiting", "attempt": task["attempt"] + 1, "admission_id": admission_id, "proof_digest": proof["proof_digest"]}
        except Exception:
            self._db.rollback()
            raise

    def set_project_controls(self, *, paused: bool | None = None, stop: bool | None = None, expiry: int | None = None) -> None:
        self._tx()
        try:
            for key, value in (("paused", paused), ("stop", stop), ("expiry", expiry)):
                if value is not None:
                    self._db.execute("INSERT INTO meta(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, str(int(value)) if isinstance(value, bool) else str(value)))
            self._db.commit()
        except Exception:
            self._db.rollback()
            raise

    def escalate(self, task_id: str, reason: str, *, admission_id: str | None = None) -> dict[str, Any]:
        self._tx()
        try:
            result = self._escalate_locked(task_id, reason, admission_id)
            self._db.commit()
            return result
        except Exception:
            self._db.rollback()
            raise

    def events(self) -> list[dict[str, Any]]:
        rows = self._db.execute("SELECT seq,event_id,kind,task_id,attempt,admission_id,payload_json,synthetic,created_at FROM events ORDER BY seq").fetchall()
        output = []
        for row in rows:
            item = dict(row)
            item["payload"] = json.loads(item.pop("payload_json"))
            output.append(item)
        return output

    def queue(self) -> list[dict[str, Any]]:
        return [{**dict(row), "eligibility": self.eligibility(row["task_id"])} for row in self._db.execute("SELECT task_id,state,attempt,accepted FROM tasks ORDER BY created_at,task_id")]

    def aggregate_state(self) -> str:
        """Return one truthful queue-level state: ready, waiting, blocked, complete."""
        rows = self.queue()
        if not rows:
            return "complete"
        statuses = [item["eligibility"]["status"] for item in rows]
        if any(item["eligibility"]["eligible"] for item in rows):
            return "ready"
        if all(status == "complete" for status in statuses):
            return "complete"
        if any(status in {"waiting", "unknown"} for status in statuses):
            return "waiting"
        return "blocked"
