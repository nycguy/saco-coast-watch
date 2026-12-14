"""INFRA-005-B-R1 deterministic synthetic orchestration core.

The module is intentionally offline and standard-library-only. Authority is
constructed outside task specifications; SQLite transactions protect durable
admission/resource ownership; all adapters emit synthetic receipts only.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any, Protocol

SCOPE_PREFIX = "research/infra-005-cloud-orchestration/"
ROLE_MODELS = {"planning": "GPT-6.2 High", "independent-review": "GPT-6.2 High", "codex": "GPT-5.6 Luna High", "work": "GPT-5.6 Luna High", "escalation": "GPT-6.2 High"}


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


@dataclass(frozen=True)
class ExecutionContext:
    model: str
    effort: str
    allowance: str
    authorization_digest: str
    branch: str
    scope: str = SCOPE_PREFIX


@dataclass(frozen=True)
class Authority:
    assignment_digest: str
    branch: str
    scope_prefix: str = SCOPE_PREFIX
    effort: str = "high"
    allowance: str = "standard-included"
    window_start: int = 1000
    window_end: int = 2000
    authorization_digest: str = "infra-005-b-r1-owner-authorization"
    models: dict[str, str] = field(default_factory=lambda: dict(ROLE_MODELS))

    @property
    def authority_digest(self) -> str:
        return digest({"assignment": self.assignment_digest, "branch": self.branch, "scope": self.scope_prefix, "effort": self.effort, "allowance": self.allowance, "window": [self.window_start, self.window_end], "authorization": self.authorization_digest, "models": self.models})

    def normalized_path(self, path: str) -> str:
        candidate = PurePosixPath(path)
        if candidate.is_absolute() or ".." in candidate.parts:
            raise AuthorityViolation("path escapes authority scope")
        normalized = candidate.as_posix()
        if not normalized.startswith(self.scope_prefix) or normalized == self.scope_prefix:
            raise AuthorityViolation("path is outside authority scope")
        return normalized

    def validate_spec(self, spec: "TaskSpec") -> None:
        if spec.assignment_digest != self.assignment_digest:
            raise AuthorityViolation("assignment digest conflicts with immutable authority")
        if spec.expected_branch != self.branch:
            raise AuthorityViolation("branch conflicts with immutable authority")
        self.normalized_path(spec.path)
        if spec.role not in self.models or spec.model != self.models[spec.role]:
            raise AuthorityViolation("role/model conflicts with immutable authority")
        if spec.effort != self.effort or spec.allowance != self.allowance:
            raise AuthorityViolation("effort or allowance expands immutable authority")
        if spec.review_target and spec.role != "independent-review":
            raise AuthorityViolation("only independent review may name a review target")
        if not spec.resource or "/" in spec.resource:
            raise AuthorityViolation("resource identity is invalid")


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
        receipt: dict[str, Any] = {"synthetic": True, "terminal": True, "admission_id": admission["admission_id"], "task_id": admission["task_id"], "attempt": admission["attempt"], "assignment_digest": admission["assignment_digest"], "expected_branch": admission["expected_branch"], "checkpoint_identity": admission["checkpoint_identity"], "resource": admission["resource"], "writer_id": admission["writer_id"], "adapter_role": self.contract.role, "model": self.contract.model, "effort": admission["effort"], "allowance": admission["allowance"], "outcome": outcome, "result": {} if result is None else result}
        if review:
            receipt.update(review)
        receipt["terminal_digest"] = digest({key: receipt[key] for key in ("admission_id", "task_id", "attempt", "checkpoint_identity", "outcome", "result")})
        return receipt


class PlanningAdapter(SyntheticAdapter):
    def __init__(self) -> None: super().__init__("planning")


class CodexAdapter(SyntheticAdapter):
    def __init__(self) -> None: super().__init__("codex")


class WorkAdapter(SyntheticAdapter):
    def __init__(self) -> None: super().__init__("work")


class IndependentReviewAdapter(SyntheticAdapter):
    def __init__(self) -> None: super().__init__("independent-review")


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
            INSERT OR IGNORE INTO meta(key,value) VALUES('paused','0'),('stop','0'),('expiry','');
            CREATE TABLE IF NOT EXISTS tasks(
              task_id TEXT PRIMARY KEY, spec_json TEXT NOT NULL, spec_digest TEXT NOT NULL,
              lane TEXT NOT NULL, feature TEXT NOT NULL, attempt INTEGER NOT NULL, state TEXT NOT NULL,
              accepted INTEGER NOT NULL, terminal_digest TEXT, recovery_count INTEGER NOT NULL,
              created_at INTEGER NOT NULL, updated_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS admissions(
              admission_id TEXT PRIMARY KEY, task_id TEXT NOT NULL, attempt INTEGER NOT NULL,
              resource TEXT NOT NULL, writer_id TEXT NOT NULL, adapter_role TEXT NOT NULL, model TEXT NOT NULL,
              effort TEXT NOT NULL, allowance TEXT NOT NULL, assignment_digest TEXT NOT NULL,
              expected_branch TEXT NOT NULL, checkpoint_identity TEXT NOT NULL, state TEXT NOT NULL,
              reserved_at INTEGER NOT NULL, acknowledged_at INTEGER, deadline INTEGER, terminal_digest TEXT
            );
            CREATE UNIQUE INDEX IF NOT EXISTS admission_resource_guard ON admissions(resource) WHERE state IN ('reserved','active','unknown');
            CREATE TABLE IF NOT EXISTS events(
              seq INTEGER PRIMARY KEY AUTOINCREMENT, event_id TEXT NOT NULL UNIQUE, kind TEXT NOT NULL,
              task_id TEXT NOT NULL, attempt INTEGER NOT NULL, admission_id TEXT, payload_json TEXT NOT NULL,
              synthetic INTEGER NOT NULL, created_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS escalations(
              incident_key TEXT PRIMARY KEY, task_id TEXT NOT NULL, reason TEXT NOT NULL,
              event_id TEXT NOT NULL, created_at INTEGER NOT NULL
            );
            """
        )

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
        expiry = int(rows["expiry"]) if rows["expiry"] else self.authority.window_end
        return rows["paused"] == "1", rows["stop"] == "1", expiry

    def _context_allowed(self, spec: TaskSpec) -> None:
        if self.context.model != spec.model or self.context.effort != spec.effort or self.context.allowance != spec.allowance:
            raise AdmissionRejected("runtime model, effort or allowance mismatch")
        if self.context.branch != self.authority.branch or not self.context.scope.startswith(self.authority.scope_prefix):
            raise AdmissionRejected("runtime branch or scope mismatch")
        if self.context.authorization_digest != self.authority.authorization_digest:
            raise AdmissionRejected("runtime authorization mismatch")

    def register(self, spec: TaskSpec) -> bool:
        self.authority.validate_spec(spec)
        now = self.clock.now()
        self._tx()
        try:
            existing = self._db.execute("SELECT * FROM tasks WHERE task_id=?", (spec.task_id,)).fetchone()
            canonical = json.dumps(spec.canonical(), sort_keys=True, separators=(",", ":"))
            spec_digest = digest(spec.canonical())
            if existing:
                if existing["spec_digest"] != spec_digest:
                    raise AuthorityViolation("conflicting re-registration rejected")
                self._db.commit()
                return False
            self._db.execute("INSERT INTO tasks(task_id,spec_json,spec_digest,lane,feature,attempt,state,accepted,terminal_digest,recovery_count,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", (spec.task_id, canonical, spec_digest, spec.lane, spec.feature, 1, "waiting", 0, None, 0, now, now))
            self._event("task_registered", spec.task_id, 1, {"spec_digest": spec_digest, "authority_digest": self.authority.authority_digest})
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
        if row["state"] in {"completed", "failed", "terminal", "stopped", "expired"}:
            return {"task_id": task_id, "status": row["state"], "eligible": False, "reason": row["state"]}
        if row["state"] == "unknown":
            return {"task_id": task_id, "status": "unknown", "eligible": False, "reason": "authoritative recovery proof required"}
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
        if existing and existing["state"] in {"reserved", "active", "unknown"}:
            if existing["writer_id"] == writer_id:
                return dict(existing)
            raise AdmissionRejected("task attempt already has another admission")
        admission_id = digest({"task_id": task_id, "attempt": row["attempt"], "resource": spec["resource"], "writer_id": writer_id, "authority": self.authority.authority_digest})
        now = self.clock.now()
        try:
            self._db.execute("INSERT INTO admissions(admission_id,task_id,attempt,resource,writer_id,adapter_role,model,effort,allowance,assignment_digest,expected_branch,checkpoint_identity,state,reserved_at,acknowledged_at,deadline,terminal_digest) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (admission_id, task_id, row["attempt"], spec["resource"], writer_id, spec["role"], spec["model"], spec["effort"], spec["allowance"], spec["assignment_digest"], spec["expected_branch"], spec["checkpoint_identity"], "reserved", now, None, None, None))
        except sqlite3.IntegrityError as error:
            raise AdmissionRejected("protected resource is already reserved by another task") from error
        self._db.execute("UPDATE tasks SET state='reserved',updated_at=? WHERE task_id=?", (now, task_id))
        self._event("admission_reserved", task_id, row["attempt"], {"resource": spec["resource"], "writer_id": writer_id, "authority_digest": self.authority.authority_digest}, admission_id)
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
        if admission["writer_id"] != writer_id or admission["state"] != "reserved":
            raise AdmissionRejected("reservation acknowledgement ownership/state mismatch")
        task = self._row(admission["task_id"])
        paused, stopped, expiry = self._controls()
        if self.clock.now() < self.authority.window_start or self.clock.now() >= self.authority.window_end or paused or stopped or self.clock.now() >= expiry:
            raise AdmissionRejected("project control blocks acknowledgement")
        now = self.clock.now()
        deadline = now + self._spec(task)["callback_timeout"]
        self._db.execute("UPDATE admissions SET state='active',acknowledged_at=?,deadline=? WHERE admission_id=?", (now, deadline, admission_id))
        self._db.execute("UPDATE tasks SET state='active',updated_at=? WHERE task_id=?", (now, task["task_id"]))
        self._event("admission_acknowledged", task["task_id"], task["attempt"], {"deadline": deadline, "writer_id": writer_id}, admission_id)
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
        """Reserve and acknowledge exactly one eligible task atomically."""
        self._tx()
        try:
            candidates = self._db.execute("SELECT task_id FROM tasks WHERE state='waiting' ORDER BY created_at,task_id").fetchall()
            for item in candidates:
                if not self.eligibility(item["task_id"])["eligible"]:
                    continue
                row = self._row(item["task_id"])
                writer = f"driver:{row['task_id']}:{row['attempt']}"
                admission = self._reserve_locked(row["task_id"], writer)
                active = self._ack_locked(admission["admission_id"], writer)
                self._db.commit()
                return active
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
        values.setdefault("dependencies", [parent["task_id"]])
        values.setdefault("successors", [])
        values.setdefault("requires_acceptance", False)
        values.setdefault("review_target", None)
        values.setdefault("callback_timeout", parent_spec["callback_timeout"])
        values.setdefault("max_recoveries", parent_spec["max_recoveries"])
        values.setdefault("expires_at", None)
        spec = TaskSpec(**values)
        self.authority.validate_spec(spec)
        if spec.assignment_digest != parent_spec["assignment_digest"] or spec.expected_branch != parent_spec["expected_branch"]:
            raise AuthorityViolation("successor expands assignment or branch authority")
        return spec

    def _register_successors_locked(self, parent: sqlite3.Row) -> list[str]:
        created = []
        for raw in self._spec(parent)["successors"]:
            spec = self._build_successor(parent, raw)
            existing = self._db.execute("SELECT * FROM tasks WHERE task_id=?", (spec.task_id,)).fetchone()
            canonical = json.dumps(spec.canonical(), sort_keys=True, separators=(",", ":"))
            if existing:
                if existing["spec_digest"] != digest(spec.canonical()):
                    raise AuthorityViolation("successor re-registration conflicts with immutable authority")
                continue
            now = self.clock.now()
            self._db.execute("INSERT INTO tasks(task_id,spec_json,spec_digest,lane,feature,attempt,state,accepted,terminal_digest,recovery_count,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", (spec.task_id, canonical, digest(spec.canonical()), spec.lane, spec.feature, 1, "waiting", 0, None, 0, now, now))
            self._event("successor_registered", spec.task_id, 1, {"depends_on": list(spec.dependencies), "authority_digest": self.authority.authority_digest})
            created.append(spec.task_id)
        return created

    def _validate_receipt(self, receipt: dict[str, Any]) -> tuple[sqlite3.Row, sqlite3.Row]:
        required = {"synthetic", "terminal", "admission_id", "task_id", "attempt", "assignment_digest", "expected_branch", "checkpoint_identity", "resource", "writer_id", "adapter_role", "model", "effort", "allowance", "outcome", "result", "terminal_digest"}
        missing = required - set(receipt)
        if missing or receipt.get("synthetic") is not True or receipt.get("terminal") is not True:
            raise StaleReceipt(f"incomplete or non-synthetic receipt: {sorted(missing)}")
        admission = self._admission_row(receipt["admission_id"])
        task = self._row(receipt["task_id"])
        if admission["task_id"] != task["task_id"] or admission["attempt"] != receipt["attempt"] or admission["state"] not in {"active", "unknown"}:
            raise StaleReceipt("receipt admission or attempt is stale")
        for key in ("task_id", "attempt", "assignment_digest", "expected_branch", "checkpoint_identity", "resource", "writer_id", "adapter_role", "model", "effort", "allowance"):
            if receipt[key] != admission[key]:
                raise StaleReceipt(f"receipt {key} mismatch")
        expected_digest = digest({key: receipt[key] for key in ("admission_id", "task_id", "attempt", "checkpoint_identity", "outcome", "result")})
        if receipt["terminal_digest"] != expected_digest or receipt["outcome"] not in {"success", "failure"}:
            raise StaleReceipt("terminal digest or outcome mismatch")
        return admission, task

    def _accept_review_locked(self, review_receipt: dict[str, Any], review_admission: sqlite3.Row) -> None:
        required = {"reviewed_task_id", "reviewed_attempt", "reviewed_checkpoint_identity", "reviewed_terminal_digest", "reviewer_id", "reviewer_role", "reviewer_model", "reviewer_admission_id"}
        if not required.issubset(review_receipt):
            raise StaleReceipt("independent acceptance provenance is incomplete")
        target = self._row(review_receipt["reviewed_task_id"])
        target_spec = self._spec(target)
        if review_admission["adapter_role"] != "independent-review" or review_receipt["reviewer_role"] != "independent-review" or review_receipt["reviewer_model"] != ROLE_MODELS["independent-review"]:
            raise StaleReceipt("reviewer role/model is not independent")
        if review_receipt["reviewer_admission_id"] != review_admission["admission_id"] or review_receipt["reviewer_id"] != review_admission["writer_id"]:
            raise StaleReceipt("reviewer admission identity mismatch")
        target_admission = self._db.execute("SELECT * FROM admissions WHERE task_id=? AND attempt=? AND state='terminal'", (target["task_id"], review_receipt["reviewed_attempt"])).fetchone()
        if not target_admission or target["state"] != "completed" or target_spec["requires_acceptance"] is not True:
            raise StaleReceipt("review target is not the exact completed acceptance target")
        if target_admission["writer_id"] == review_receipt["reviewer_id"]:
            raise StaleReceipt("self-review is forbidden")
        if review_receipt["reviewed_checkpoint_identity"] != target_admission["checkpoint_identity"] or review_receipt["reviewed_terminal_digest"] != target_admission["terminal_digest"]:
            raise StaleReceipt("reviewed checkpoint or terminal digest mismatch")
        self._db.execute("UPDATE tasks SET accepted=1,updated_at=? WHERE task_id=?", (self.clock.now(), target["task_id"]))
        self._event("independent_acceptance", target["task_id"], target["attempt"], {"review_admission_id": review_admission["admission_id"], "reviewer_id": review_receipt["reviewer_id"], "reviewed_terminal_digest": target_admission["terminal_digest"]}, review_admission["admission_id"])

    def submit_receipt(self, receipt: dict[str, Any]) -> dict[str, Any]:
        self._tx()
        try:
            admission, task = self._validate_receipt(receipt)
            now = self.clock.now()
            terminal_state = "completed" if receipt["outcome"] == "success" else "failed"
            self._db.execute("UPDATE admissions SET state='terminal',terminal_digest=? WHERE admission_id=?", (receipt["terminal_digest"], admission["admission_id"]))
            self._db.execute("UPDATE tasks SET state=?,terminal_digest=?,updated_at=? WHERE task_id=?", (terminal_state, receipt["terminal_digest"], now, task["task_id"]))
            event_kind = "late_terminal_reconciled" if admission["state"] == "unknown" else "terminal_receipt"
            event_id = self._event(event_kind, task["task_id"], task["attempt"], {"receipt_digest": receipt["terminal_digest"], "outcome": receipt["outcome"]}, admission["admission_id"])
            successors = self._register_successors_locked(task) if terminal_state == "completed" else []
            accepted = None
            if terminal_state == "completed" and self._spec(task)["role"] == "independent-review":
                self._accept_review_locked(receipt, admission)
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
            self._event("execution_unknown", admission["task_id"], admission["attempt"], {"deadline": admission["deadline"]}, admission_id)
            self._db.commit()
            return dict(self._admission_row(admission_id))
        except Exception:
            self._db.rollback()
            raise

    def recover(self, admission_id: str, proof: dict[str, Any]) -> dict[str, Any]:
        self._tx()
        try:
            admission = self._admission_row(admission_id)
            if admission["state"] not in {"reserved", "unknown"}:
                raise AdmissionRejected("only reserved or unknown admissions can be bounded-recovered")
            if proof.get("synthetic") is not True or proof.get("authority_digest") != self.authority.authority_digest or not (proof.get("non_admission_proof") or proof.get("safe_termination")):
                raise AuthorityViolation("trusted non-admission or safe-termination proof required")
            task = self._row(admission["task_id"])
            if task["recovery_count"] >= self._spec(task)["max_recoveries"]:
                self._db.commit()
                return self.escalate(task["task_id"], "recovery-bound-exhausted", admission_id=admission_id)
            self._db.execute("UPDATE admissions SET state='terminated' WHERE admission_id=?", (admission_id,))
            self._db.execute("UPDATE tasks SET state='waiting',attempt=attempt+1,recovery_count=recovery_count+1,updated_at=? WHERE task_id=?", (self.clock.now(), task["task_id"]))
            self._event("admission_terminated_for_recovery", task["task_id"], task["attempt"], {"proof_digest": digest(proof)}, admission_id)
            self._db.commit()
            return {"task_id": task["task_id"], "state": "waiting", "attempt": task["attempt"] + 1, "admission_id": admission_id}
        except Exception:
            self._db.rollback()
            raise

    def set_project_controls(self, *, paused: bool | None = None, stop: bool | None = None, expiry: int | None = None) -> None:
        self._tx()
        try:
            for key, value in (("paused", paused), ("stop", stop), ("expiry", expiry)):
                if value is not None:
                    self._db.execute("UPDATE meta SET value=? WHERE key=?", (str(int(value)) if isinstance(value, bool) else str(value), key))
            self._db.commit()
        except Exception:
            self._db.rollback()
            raise

    def escalate(self, task_id: str, reason: str, *, admission_id: str | None = None) -> dict[str, Any]:
        self._tx()
        try:
            task = self._row(task_id)
            incident = digest({"task_id": task_id, "attempt": task["attempt"], "reason": reason, "admission_id": admission_id})
            inserted = self._db.execute("INSERT OR IGNORE INTO escalations(incident_key,task_id,reason,event_id,created_at) VALUES(?,?,?,?,?)", (incident, task_id, reason, incident, self.clock.now())).rowcount
            if inserted:
                self._event("escalation", task_id, task["attempt"], {"reason": reason, "incident_key": incident}, admission_id)
            self._db.commit()
            return {"task_id": task_id, "reason": reason, "incident_key": incident, "deduplicated": not bool(inserted)}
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

