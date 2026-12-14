"""Deterministic, synthetic orchestration qualification prototype.

This module intentionally has no provider, network, credential, browser, or
session-control adapter.  SQLite is the durable boundary; all timestamps and
completion receipts are injected synthetic values.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Protocol


SCOPE_PREFIX = "research/infra-005-cloud-orchestration/"
TERMINAL = {"completed", "failed"}


class OrchestrationError(RuntimeError):
    pass


class AdmissionRejected(OrchestrationError):
    pass


class StaleReceipt(OrchestrationError):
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


@dataclass(frozen=True)
class ExecutionContext:
    model: str
    effort: str
    allowance: str
    authorization_digest: str
    branch: str
    scope: str = SCOPE_PREFIX


@dataclass(frozen=True)
class TaskSpec:
    task_id: str
    lane: str
    feature: str
    assignment_digest: str
    expected_branch: str
    checkpoint_identity: str
    dependencies: tuple[str, ...] = ()
    successors: tuple[dict[str, Any], ...] = ()
    expected_model: str = "GPT-5.6 Luna High"
    expected_effort: str = "high"
    allowance: str = "standard-included"
    authorization_digest: str = "infra-005-owner-authorization"
    scope: str = SCOPE_PREFIX
    requires_acceptance: bool = False
    review_target: str | None = None
    callback_timeout: int = 30
    max_recoveries: int = 1
    expires_at: int | None = None


@dataclass(frozen=True)
class AdapterContract:
    name: str
    role: str
    live: bool = False

    def describe(self) -> dict[str, Any]:
        return {"name": self.name, "role": self.role, "live": self.live, "synthetic": True}


class SyntheticAdapter:
    """Contract-only adapter; it produces data and never calls a provider."""

    contract = AdapterContract("synthetic", "generic")

    def __init__(self, role: str) -> None:
        self.contract = AdapterContract(f"synthetic-{role}", role)

    def terminal_receipt(
        self,
        task: dict[str, Any],
        *,
        checkpoint: str,
        outcome: str = "success",
        accepted_task_id: str | None = None,
        reason: str | None = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "synthetic": True,
            "terminal": True,
            "task_id": task["task_id"],
            "attempt": task["attempt"],
            "assignment_digest": task["assignment_digest"],
            "expected_branch": task["expected_branch"],
            "checkpoint_identity": checkpoint,
            "outcome": outcome,
        }
        if accepted_task_id:
            payload["accepted_task_id"] = accepted_task_id
        if reason:
            payload["reason"] = reason
        return payload


class PlanningAdapter(SyntheticAdapter):
    def __init__(self) -> None:
        super().__init__("planning")


class CodexAdapter(SyntheticAdapter):
    def __init__(self) -> None:
        super().__init__("codex")


class WorkAdapter(SyntheticAdapter):
    def __init__(self) -> None:
        super().__init__("work")


class IndependentReviewAdapter(SyntheticAdapter):
    def __init__(self) -> None:
        super().__init__("independent-review")


class EscalationAdapter(SyntheticAdapter):
    def __init__(self) -> None:
        super().__init__("escalation")

    def escalation(self, task_id: str, reason: str) -> dict[str, Any]:
        return {"synthetic": True, "task_id": task_id, "reason": reason, "dedupe_key": f"{task_id}:{reason}"}


def digest(value: Any) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


class Orchestrator:
    def __init__(self, database: str | Path, *, clock: Clock, context: ExecutionContext) -> None:
        self.database = str(database)
        self.clock = clock
        self.context = context
        self._db = sqlite3.connect(self.database, timeout=5, isolation_level=None)
        self._db.row_factory = sqlite3.Row
        self._db.execute("PRAGMA foreign_keys = ON")
        self._db.execute("PRAGMA busy_timeout = 5000")
        self._create_schema()

    def close(self) -> None:
        self._db.close()

    def _create_schema(self) -> None:
        self._db.executescript(
            """
            CREATE TABLE IF NOT EXISTS tasks (
              task_id TEXT PRIMARY KEY,
              lane TEXT NOT NULL,
              feature TEXT NOT NULL,
              attempt INTEGER NOT NULL,
              assignment_digest TEXT NOT NULL,
              expected_branch TEXT NOT NULL,
              checkpoint_identity TEXT NOT NULL,
              dependencies_json TEXT NOT NULL,
              successors_json TEXT NOT NULL,
              expected_model TEXT NOT NULL,
              expected_effort TEXT NOT NULL,
              allowance TEXT NOT NULL,
              authorization_digest TEXT NOT NULL,
              scope TEXT NOT NULL,
              requires_acceptance INTEGER NOT NULL,
              review_target TEXT,
              state TEXT NOT NULL,
              accepted INTEGER NOT NULL,
              paused INTEGER NOT NULL,
              stop_requested INTEGER NOT NULL,
              expires_at INTEGER,
              callback_timeout INTEGER NOT NULL,
              callback_deadline INTEGER,
              recovery_count INTEGER NOT NULL,
              max_recoveries INTEGER NOT NULL,
              created_at INTEGER NOT NULL,
              updated_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS events (
              seq INTEGER PRIMARY KEY AUTOINCREMENT,
              event_id TEXT NOT NULL UNIQUE,
              task_id TEXT NOT NULL,
              attempt INTEGER NOT NULL,
              kind TEXT NOT NULL,
              payload_json TEXT NOT NULL,
              synthetic INTEGER NOT NULL,
              created_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS writers (
              lane TEXT PRIMARY KEY,
              writer_token TEXT NOT NULL,
              task_id TEXT NOT NULL,
              acquired_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS escalations (
              task_id TEXT NOT NULL,
              reason TEXT NOT NULL,
              event_id TEXT NOT NULL,
              created_at INTEGER NOT NULL,
              PRIMARY KEY(task_id, reason)
            );
            """
        )

    def _tx(self) -> None:
        self._db.execute("BEGIN IMMEDIATE")

    def _row(self, task_id: str) -> sqlite3.Row:
        row = self._db.execute("SELECT * FROM tasks WHERE task_id = ?", (task_id,)).fetchone()
        if row is None:
            raise KeyError(task_id)
        return row

    def _event(self, task_id: str, attempt: int, kind: str, payload: dict[str, Any]) -> str:
        event_id = digest({"task_id": task_id, "attempt": attempt, "kind": kind, "payload": payload})
        self._db.execute(
            "INSERT OR IGNORE INTO events(event_id,task_id,attempt,kind,payload_json,synthetic,created_at) VALUES(?,?,?,?,?,?,?)",
            (event_id, task_id, attempt, kind, json.dumps(payload, sort_keys=True), 1, self.clock.now()),
        )
        return event_id

    def register(self, spec: TaskSpec) -> bool:
        if not spec.scope.startswith(SCOPE_PREFIX):
            raise AdmissionRejected("task scope is outside the registered research subtree")
        now = self.clock.now()
        self._tx()
        try:
            existing = self._db.execute("SELECT * FROM tasks WHERE task_id = ?", (spec.task_id,)).fetchone()
            if existing:
                expected = {
                    "lane": spec.lane,
                    "feature": spec.feature,
                    "assignment_digest": spec.assignment_digest,
                    "expected_branch": spec.expected_branch,
                    "checkpoint_identity": spec.checkpoint_identity,
                    "dependencies_json": json.dumps(list(spec.dependencies)),
                    "successors_json": json.dumps(list(spec.successors), sort_keys=True),
                }
                if any(existing[key] != value for key, value in expected.items()):
                    raise AdmissionRejected("task registration conflicts with durable task")
                self._db.commit()
                return False
            self._db.execute(
                """INSERT INTO tasks(task_id,lane,feature,attempt,assignment_digest,expected_branch,checkpoint_identity,
                   dependencies_json,successors_json,expected_model,expected_effort,allowance,authorization_digest,scope,
                   requires_acceptance,review_target,state,accepted,paused,stop_requested,expires_at,callback_timeout,
                   callback_deadline,recovery_count,max_recoveries,created_at,updated_at)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    spec.task_id, spec.lane, spec.feature, 1, spec.assignment_digest, spec.expected_branch,
                    spec.checkpoint_identity, json.dumps(list(spec.dependencies)), json.dumps(list(spec.successors), sort_keys=True),
                    spec.expected_model, spec.expected_effort, spec.allowance, spec.authorization_digest, spec.scope,
                    int(spec.requires_acceptance), spec.review_target, "registered", 0, 0, 0, spec.expires_at,
                    spec.callback_timeout, None, 0, spec.max_recoveries, now, now,
                ),
            )
            self._event(spec.task_id, 1, "task_registered", {"synthetic": True, "lane": spec.lane, "feature": spec.feature})
            self._db.commit()
            return True
        except Exception:
            self._db.rollback()
            raise

    def _dependencies_ready(self, row: sqlite3.Row) -> tuple[bool, str | None]:
        for dependency in json.loads(row["dependencies_json"]):
            dep = self._row(dependency)
            if dep["state"] != "completed":
                return False, f"dependency {dependency} is {dep['state']}"
            if dep["requires_acceptance"] and not dep["accepted"] and row["lane"] != "independent-review":
                return False, f"dependency {dependency} lacks independent acceptance"
        return True, None

    def _eligibility_reason(self, row: sqlite3.Row) -> str | None:
        now = self.clock.now()
        if row["state"] not in {"registered", "ready"}:
            return f"state is {row['state']}"
        if row["paused"]:
            return "paused"
        if row["stop_requested"]:
            return "stop requested"
        if row["expires_at"] is not None and now >= row["expires_at"]:
            return "expired"
        ready, reason = self._dependencies_ready(row)
        return None if ready else reason

    def eligibility(self, task_id: str) -> dict[str, Any]:
        row = self._row(task_id)
        reason = self._eligibility_reason(row)
        return {"task_id": task_id, "eligible": reason is None, "reason": reason, "state": row["state"], "attempt": row["attempt"]}

    def admit(self, task_id: str, writer_token: str) -> dict[str, Any]:
        self._tx()
        try:
            row = self._row(task_id)
            if row["state"] == "admitted":
                owner = self._db.execute("SELECT * FROM writers WHERE lane = ?", (row["lane"],)).fetchone()
                if owner and owner["writer_token"] == writer_token and owner["task_id"] == task_id:
                    self._db.commit()
                    return {"task_id": task_id, "attempt": row["attempt"], "idempotent": True}
                raise AdmissionRejected("task is already admitted by another writer")
            reason = self._eligibility_reason(row)
            if reason:
                raise AdmissionRejected(reason)
            checks = {
                "model": (row["expected_model"], self.context.model),
                "effort": (row["expected_effort"], self.context.effort),
                "allowance": (row["allowance"], self.context.allowance),
                "authorization": (row["authorization_digest"], self.context.authorization_digest),
                "branch": (row["expected_branch"], self.context.branch),
            }
            for label, (expected, actual) in checks.items():
                if expected != actual:
                    raise AdmissionRejected(f"{label} mismatch")
            if not self.context.scope.startswith(row["scope"]):
                raise AdmissionRejected("scope mismatch")
            owner = self._db.execute("SELECT * FROM writers WHERE lane = ?", (row["lane"],)).fetchone()
            if owner and owner["writer_token"] != writer_token:
                raise AdmissionRejected("exclusive lane writer is held")
            now = self.clock.now()
            deadline = now + row["callback_timeout"]
            self._db.execute("UPDATE tasks SET state='admitted',callback_deadline=?,updated_at=? WHERE task_id=?", (deadline, now, task_id))
            self._db.execute("INSERT OR REPLACE INTO writers(lane,writer_token,task_id,acquired_at) VALUES(?,?,?,?)", (row["lane"], writer_token, task_id, now))
            self._event(task_id, row["attempt"], "admitted", {"synthetic": True, "writer_token_digest": digest(writer_token), "deadline": deadline})
            self._db.commit()
            return {"task_id": task_id, "attempt": row["attempt"], "idempotent": False}
        except Exception:
            self._db.rollback()
            raise

    def _release_writer(self, row: sqlite3.Row) -> None:
        self._db.execute("DELETE FROM writers WHERE lane = ? AND task_id = ?", (row["lane"], row["task_id"]))

    def _register_successors(self, row: sqlite3.Row) -> list[str]:
        successors = json.loads(row["successors_json"])
        created = []
        for successor in successors:
            spec = TaskSpec(
                task_id=successor["task_id"], lane=successor["lane"], feature=successor.get("feature", row["feature"]),
                assignment_digest=successor.get("assignment_digest", row["assignment_digest"]),
                expected_branch=successor.get("expected_branch", row["expected_branch"]),
                checkpoint_identity=successor.get("checkpoint_identity", row["checkpoint_identity"]),
                dependencies=tuple(successor.get("dependencies", [row["task_id"]])),
                successors=tuple(successor.get("successors", [])), expected_model=successor.get("expected_model", row["expected_model"]),
                expected_effort=successor.get("expected_effort", row["expected_effort"]), allowance=successor.get("allowance", row["allowance"]),
                authorization_digest=successor.get("authorization_digest", row["authorization_digest"]), scope=successor.get("scope", SCOPE_PREFIX),
                requires_acceptance=successor.get("requires_acceptance", False), review_target=successor.get("review_target"),
                callback_timeout=successor.get("callback_timeout", row["callback_timeout"]), max_recoveries=successor.get("max_recoveries", row["max_recoveries"]),
                expires_at=successor.get("expires_at"),
            )
            # Inline registration keeps successor generation atomic with terminal receipt.
            existing = self._db.execute("SELECT 1 FROM tasks WHERE task_id = ?", (spec.task_id,)).fetchone()
            if not existing:
                now = self.clock.now()
                self._db.execute(
                    """INSERT INTO tasks(task_id,lane,feature,attempt,assignment_digest,expected_branch,checkpoint_identity,
                       dependencies_json,successors_json,expected_model,expected_effort,allowance,authorization_digest,scope,
                       requires_acceptance,review_target,state,accepted,paused,stop_requested,expires_at,callback_timeout,
                       callback_deadline,recovery_count,max_recoveries,created_at,updated_at)
                       VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (spec.task_id, spec.lane, spec.feature, 1, spec.assignment_digest, spec.expected_branch, spec.checkpoint_identity,
                     json.dumps(list(spec.dependencies)), json.dumps(list(spec.successors), sort_keys=True), spec.expected_model, spec.expected_effort,
                     spec.allowance, spec.authorization_digest, spec.scope, int(spec.requires_acceptance), spec.review_target, "registered", 0, 0, 0,
                     spec.expires_at, spec.callback_timeout, None, 0, spec.max_recoveries, now, now),
                )
                self._event(spec.task_id, 1, "successor_registered", {"synthetic": True, "depends_on": list(spec.dependencies)})
                created.append(spec.task_id)
        return created

    def submit_receipt(self, receipt: dict[str, Any]) -> dict[str, Any]:
        required = {"synthetic", "terminal", "task_id", "attempt", "assignment_digest", "expected_branch", "checkpoint_identity", "outcome"}
        missing = required - set(receipt)
        if missing:
            raise StaleReceipt(f"receipt missing fields: {sorted(missing)}")
        if receipt["synthetic"] is not True or receipt["terminal"] is not True:
            raise StaleReceipt("only synthetic terminal receipts are accepted")
        self._tx()
        try:
            row = self._row(receipt["task_id"])
            for key in ("attempt", "assignment_digest", "expected_branch", "checkpoint_identity"):
                expected = row[key]
                if receipt[key] != expected:
                    raise StaleReceipt(f"receipt {key} mismatch")
            if row["state"] != "admitted":
                raise StaleReceipt(f"task is not admitted: {row['state']}")
            if receipt["outcome"] not in {"success", "failure"}:
                raise StaleReceipt("unknown terminal outcome")
            now = self.clock.now()
            new_state = "completed" if receipt["outcome"] == "success" else "failed"
            self._db.execute("UPDATE tasks SET state=?,updated_at=? WHERE task_id=?", (new_state, now, row["task_id"]))
            self._release_writer(row)
            event_id = self._event(row["task_id"], row["attempt"], "terminal_receipt", receipt)
            successors = self._register_successors(row) if new_state == "completed" else []
            accepted = None
            if new_state == "completed" and row["lane"] == "independent-review" and row["review_target"]:
                target = self._row(row["review_target"])
                if target["state"] != "completed":
                    raise OrchestrationError("review target is not terminal")
                self._db.execute("UPDATE tasks SET accepted=1,updated_at=? WHERE task_id=?", (now, target["task_id"]))
                self._event(target["task_id"], target["attempt"], "independent_acceptance", {"synthetic": True, "review_task": row["task_id"], "receipt_event": event_id})
                accepted = target["task_id"]
            self._db.commit()
            return {"event_id": event_id, "task_id": row["task_id"], "state": new_state, "successors": successors, "accepted_task": accepted}
        except Exception:
            self._db.rollback()
            raise

    def detect_missing_callbacks(self) -> list[str]:
        now = self.clock.now()
        self._tx()
        try:
            rows = self._db.execute("SELECT * FROM tasks WHERE state='admitted' AND callback_deadline IS NOT NULL AND callback_deadline < ?", (now,)).fetchall()
            missing = []
            for row in rows:
                self._db.execute("UPDATE tasks SET state='unknown',updated_at=? WHERE task_id=?", (now, row["task_id"]))
                self._release_writer(row)
                self._event(row["task_id"], row["attempt"], "missing_callback", {"synthetic": True, "observed_at": now})
                missing.append(row["task_id"])
            self._db.commit()
            return missing
        except Exception:
            self._db.rollback()
            raise

    def recover_unknown(self, task_id: str) -> dict[str, Any]:
        self._tx()
        try:
            row = self._row(task_id)
            if row["state"] != "unknown":
                raise AdmissionRejected("task is not in unknown execution state")
            now = self.clock.now()
            if row["recovery_count"] >= row["max_recoveries"]:
                self._db.commit()
                return self.escalate(task_id, "recovery-bound-exhausted")
            next_attempt = row["attempt"] + 1
            self._db.execute("UPDATE tasks SET state='ready',attempt=?,recovery_count=recovery_count+1,updated_at=? WHERE task_id=?", (next_attempt, now, task_id))
            self._event(task_id, next_attempt, "bounded_recovery", {"synthetic": True, "prior_attempt": row["attempt"], "new_attempt": next_attempt})
            self._db.commit()
            return {"task_id": task_id, "state": "ready", "attempt": next_attempt}
        except Exception:
            self._db.rollback()
            raise

    def escalate(self, task_id: str, reason: str) -> dict[str, Any]:
        self._tx()
        try:
            row = self._row(task_id)
            event_id = digest({"task_id": task_id, "reason": reason})
            inserted = self._db.execute("INSERT OR IGNORE INTO escalations(task_id,reason,event_id,created_at) VALUES(?,?,?,?)", (task_id, reason, event_id, self.clock.now())).rowcount
            if inserted:
                self._event(task_id, row["attempt"], "escalation", EscalationAdapter().escalation(task_id, reason))
            self._db.commit()
            return {"task_id": task_id, "reason": reason, "deduplicated": not bool(inserted)}
        except Exception:
            self._db.rollback()
            raise

    def set_control(self, task_id: str, *, paused: bool | None = None, stop: bool | None = None) -> None:
        self._tx()
        try:
            row = self._row(task_id)
            values = [row["paused"] if paused is None else int(paused), row["stop_requested"] if stop is None else int(stop), self.clock.now(), task_id]
            self._db.execute("UPDATE tasks SET paused=?,stop_requested=?,updated_at=? WHERE task_id=?", values)
            self._event(task_id, row["attempt"], "control_changed", {"synthetic": True, "paused": bool(values[0]), "stop": bool(values[1])})
            self._db.commit()
        except Exception:
            self._db.rollback()
            raise

    def task(self, task_id: str) -> dict[str, Any]:
        row = dict(self._row(task_id))
        row["dependencies"] = json.loads(row.pop("dependencies_json"))
        row["successors"] = json.loads(row.pop("successors_json"))
        return row

    def events(self) -> list[dict[str, Any]]:
        rows = self._db.execute("SELECT seq,event_id,task_id,attempt,kind,payload_json,synthetic,created_at FROM events ORDER BY seq").fetchall()
        result = []
        for row in rows:
            item = dict(row)
            item["payload"] = json.loads(item.pop("payload_json"))
            result.append(item)
        return result

    def queue(self) -> list[dict[str, Any]]:
        rows = self._db.execute("SELECT task_id,lane,feature,attempt,state,accepted,paused,stop_requested FROM tasks ORDER BY task_id").fetchall()
        return [dict(row) for row in rows]

