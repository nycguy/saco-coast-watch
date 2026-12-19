from __future__ import annotations

import json
import hashlib
import multiprocessing
import sqlite3
import subprocess
import sys
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .kernel import AdmissionBlocked, AdmissionUnknown, DurableKernel, KernelError


def _offline_trusted_verifier(_purpose, evidence) -> bool:
    return evidence.get("fixture") == "offline-trusted" and evidence.get("verified_by") == "test-verifier"


def _create_schema_v1(database: Path) -> dict[str, str]:
    connection = sqlite3.connect(database)
    connection.executescript(
        """
        CREATE TABLE kernel_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
        CREATE TABLE controls (id INTEGER PRIMARY KEY CHECK (id=1), state TEXT NOT NULL,
            reason TEXT, updated_at TEXT NOT NULL);
        CREATE TABLE budgets (name TEXT PRIMARY KEY, max_units INTEGER NOT NULL,
            reserved_units INTEGER NOT NULL DEFAULT 0, consumed_units INTEGER NOT NULL DEFAULT 0,
            expires_at TEXT, usage_tier TEXT NOT NULL, paid_fallback INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT NOT NULL);
        CREATE TABLE tasks (task_key TEXT PRIMARY KEY, project TEXT NOT NULL, task_id TEXT NOT NULL,
            scope_revision TEXT NOT NULL, attempt INTEGER NOT NULL, writer_lane TEXT NOT NULL,
            baseline_commit TEXT NOT NULL, required_model TEXT NOT NULL, usage_tier TEXT NOT NULL,
            budget_name TEXT NOT NULL, estimate_units INTEGER NOT NULL, reserved_units INTEGER NOT NULL DEFAULT 0,
            status TEXT NOT NULL, review_receipt TEXT, evidence_hash TEXT,
            provider_receipt_digest TEXT, lease_owner TEXT, lease_epoch INTEGER NOT NULL DEFAULT 0,
            lease_expires_at TEXT, failure_reason TEXT, hold_reason TEXT, created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL, UNIQUE(project, task_id, scope_revision, attempt));
        CREATE TABLE dependencies (task_key TEXT NOT NULL, depends_on TEXT NOT NULL,
            PRIMARY KEY(task_key, depends_on));
        CREATE TABLE writer_lanes (lane TEXT PRIMARY KEY, state TEXT NOT NULL DEFAULT 'open',
            owner_task TEXT, lease_epoch INTEGER NOT NULL DEFAULT 0, lease_expires_at TEXT,
            stop_reason TEXT, updated_at TEXT NOT NULL);
        CREATE TABLE intents (intent_id TEXT PRIMARY KEY, task_key TEXT NOT NULL UNIQUE,
            idempotency_key TEXT NOT NULL UNIQUE, writer_epoch INTEGER NOT NULL, state TEXT NOT NULL,
            created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
        CREATE TABLE provider_receipts (provider_receipt_id TEXT PRIMARY KEY, task_key TEXT NOT NULL UNIQUE,
            receipt_digest TEXT NOT NULL, observed_at TEXT NOT NULL);
        CREATE TABLE events (sequence INTEGER PRIMARY KEY AUTOINCREMENT, event_id TEXT NOT NULL UNIQUE,
            task_key TEXT, event_type TEXT NOT NULL, payload_digest TEXT NOT NULL, created_at TEXT NOT NULL);
        INSERT INTO kernel_meta VALUES ('schema_version', '1');
        INSERT INTO controls VALUES (1, 'running', 'legacy', '1970-01-01T00:00:00.000Z');
        INSERT INTO budgets VALUES ('included', 20, 0, 0, NULL, 'standard-included', 0, '1970-01-01T00:00:00.000Z');
        """
    )
    result = {}
    now = "2026-12-19T00:00:00.000Z"
    for task_id, status, lane, owner, epoch, intent_state in (
        ("review", "review-cleared", "legacy-review", None, 0, None),
        ("active", "intent-recorded", "legacy-active", "legacy-owner", 1, "intent-recorded"),
        ("unknown", "admission_unknown", "legacy-unknown", "legacy-owner", 2, "admission_unknown"),
        ("terminal", "terminal_evidence", "legacy-terminal", None, 0, None),
    ):
        task_key = f"p/{task_id}@scope-v1#attempt-1"
        result[task_id] = task_key
        connection.execute(
            """INSERT INTO tasks(task_key, project, task_id, scope_revision, attempt, writer_lane,
                baseline_commit, required_model, usage_tier, budget_name, estimate_units, status,
                review_receipt, lease_owner, lease_epoch, lease_expires_at, created_at, updated_at)
                VALUES (?, 'p', ?, 'scope-v1', 1, ?, 'baseline', 'required-model',
                'standard-included', 'included', 1, ?, 'legacy-review', ?, ?, ?, ?, ?)""",
            (task_key, task_id, lane, status, owner, epoch, "9999-01-01T00:00:00.000Z" if owner else None, now, now),
        )
        connection.execute(
            "INSERT INTO writer_lanes(lane, owner_task, lease_epoch, lease_expires_at, updated_at) VALUES (?, ?, ?, ?, ?)",
            (lane, task_key if owner else None, epoch, "9999-01-01T00:00:00.000Z" if owner else None, now),
        )
        if intent_state:
            connection.execute(
                "INSERT INTO intents VALUES (?, ?, ?, ?, ?, ?, ?)",
                (f"intent-{task_id}", task_key, f"{task_key}:attempt-1", epoch, intent_state, now, now),
            )
    connection.commit()
    connection.close()
    return result


def _process_operation(database: str, operation: str, task: str, output) -> None:
    kernel = DurableKernel(database, trusted_verifier=_offline_trusted_verifier)
    try:
        if operation == "complete":
            kernel.complete(task, evidence_hash="sha256:race", actual_units=1, usage_receipt_id="usage-race")
        elif operation == "renew":
            kernel.renew_lease(task, owner="owner-a", lease_seconds=2)
        elif operation == "expire":
            kernel.expire_leases(now="9999-01-01T00:00:00.000Z")
        elif operation == "admit":
            kernel.prepare_admission(task, owner="owner-b")
        output.put("ok")
    except Exception as error:  # subprocess result is intentionally reduced to a safe class name
        output.put(type(error).__name__)


class KernelFixture(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.db = Path(self.tempdir.name) / "kernel.sqlite3"
        self.kernel = DurableKernel(self.db, trusted_verifier=_offline_trusted_verifier)
        self.kernel.configure_budget("included", 20)

    def tearDown(self) -> None:
        self.tempdir.cleanup()

    def add(self, task_id: str, lane: str = "engineering", deps=(), estimate: int = 1) -> str:
        return self.kernel.add_task(
            project="SacoCast",
            task_id=task_id,
            scope_revision="scope-v1",
            writer_lane=lane,
            baseline_commit="11cc6e8dd9fed2aee27cb59988388113ed7c9b6a",
            required_model="GPT-5.6 Luna",
            budget_name="included",
            estimate_units=estimate,
            dependencies=deps,
        )

    def review(self, task: str) -> None:
        row = self.kernel.task(task)
        self.kernel.mark_review_cleared(task, review_receipt={
            "receipt_id": f"scope-review:{task}",
            "task_key": task,
            "scope_revision": row["scope_revision"],
            "scope_digest": row["scope_digest"],
            "baseline_commit": row["baseline_commit"],
            "reviewer_identity": "scope-reviewer",
            "reviewer_model": "GPT-5.6 Luna",
            "observed_model": "unknown",
            "usage_tier": "standard-included",
            "review_commit": "scope-review-commit",
            "decision": "GO",
            "independent": True,
        }, trusted_evidence=self.trust())

    @staticmethod
    def trust() -> dict[str, str]:
        return {"fixture": "offline-trusted", "verified_by": "test-verifier"}

    def accept(self, task: str, artifact: str, reviewer: str = "independent-reviewer") -> None:
        row = self.kernel.task(task)
        self.kernel.independently_accept(task, review_receipt={
            "receipt_id": f"accept:{task}:{artifact}",
            "task_key": task,
            "attempt": row["attempt"],
            "scope_revision": row["scope_revision"],
            "scope_digest": row["scope_digest"],
            "baseline_commit": row["baseline_commit"],
            "artifact_hash": artifact,
            "reviewer_identity": reviewer,
            "reviewer_model": "GPT-5.6 Luna",
            "observed_model": "unknown",
            "usage_tier": "standard-included",
            "review_commit": "independent-review-commit",
            "decision": "ACCEPT",
            "independent": True,
        }, artifact_hash=artifact, trusted_evidence=self.trust())

    def provider(self, task: str, intent: str, receipt: str) -> None:
        self.kernel.record_provider_admission(
            task, intent_id=intent, provider_receipt_id=receipt, trusted_evidence=self.trust()
        )


class KernelTests(KernelFixture):
    def test_schema_dag_and_duplicate_identity(self) -> None:
        root = self.add("root")
        child = self.add("child", deps=(root,))
        self.review(root)
        self.review(child)
        self.assertTrue(self.kernel.eligible(root))
        self.assertFalse(self.kernel.eligible(child))
        with self.assertRaises(KernelError):
            self.add("root")
        with self.assertRaises(AdmissionBlocked):
            self.kernel.prepare_admission(child, owner="blocked")

        # A cycle is refused before the graph is committed.
        other = self.add("other")
        self.kernel.add_dependency(root, other)
        with self.assertRaises(KernelError):
            self.kernel.add_dependency(other, root)

    def test_writer_isolation_allows_independent_lane(self) -> None:
        first = self.add("first", lane="lane-a")
        second = self.add("second", lane="lane-a")
        independent = self.add("independent", lane="lane-b")
        for task in (first, second, independent):
            self.review(task)
        self.kernel.prepare_admission(first, owner="one")
        with self.assertRaises(AdmissionBlocked):
            self.kernel.prepare_admission(second, owner="two")
        self.kernel.prepare_admission(independent, owner="three")
        self.assertEqual(self.kernel.task(first)["status"], "intent-recorded")
        self.assertEqual(self.kernel.task(independent)["status"], "intent-recorded")

    def test_accepted_dependency_releases_successor_but_expiry_does_not(self) -> None:
        predecessor = self.add("predecessor", lane="lane-a")
        successor = self.add("successor", lane="lane-b", deps=(predecessor,))
        self.review(predecessor)
        self.review(successor)
        self.assertFalse(self.kernel.eligible(successor))
        intent = self.kernel.prepare_admission(predecessor, owner="executor", lease_seconds=1)
        self.provider(predecessor, intent, "provider-predecessor")
        self.kernel.complete(predecessor, evidence_hash="sha256:predecessor", actual_units=1)
        self.accept(predecessor, "sha256:predecessor")
        self.assertTrue(self.kernel.eligible(successor))

        successor_intent = self.kernel.prepare_admission(successor, owner="executor", lease_seconds=1)
        self.assertTrue(successor_intent)
        self.assertEqual(self.kernel.expire_leases(now="9999-01-01T00:00:00.000Z"), 1)
        self.assertEqual(self.kernel.task(successor)["status"], "lease_expired")
        self.assertFalse(self.kernel.eligible(successor))

    def test_duplicate_provider_receipt_and_unknown_fail_closed(self) -> None:
        task = self.add("ambiguous")
        self.review(task)
        intent = self.kernel.prepare_admission(task, owner="executor")
        self.kernel.record_admission_unknown(task, intent_id=intent, reason="provider timeout")
        self.assertFalse(self.kernel.eligible(task))
        with self.assertRaises(AdmissionUnknown):
            self.kernel.reconcile_unknown(task, provider_receipt_id=None)
        self.assertEqual(self.kernel.reconcile_unknown(task, provider_receipt_id="provider-123", trusted_evidence=self.trust()), "admitted")
        self.assertEqual(self.kernel.task(task)["status"], "admitted")
        # A repeated receipt is a no-op, while a conflicting identity is rejected.
        self.provider(task, intent, "provider-123")
        with self.assertRaises(KernelError):
            self.kernel.record_provider_admission(task, intent_id=intent, provider_receipt_id="provider-other", trusted_evidence=self.trust())

    def test_budget_reservation_and_actual_usage(self) -> None:
        too_large = self.add("too-large", estimate=21)
        self.review(too_large)
        with self.assertRaises(AdmissionBlocked):
            self.kernel.prepare_admission(too_large, owner="executor")
        self.assertEqual(self.kernel.task(too_large)["status"], "budget_blocked")

        task = self.add("bounded", estimate=2)
        self.review(task)
        self.kernel.prepare_admission(task, owner="executor")
        self.provider(task, self.kernel.audit()["intents"][0]["intent_id"], "provider-bounded")
        self.kernel.mark_running(task, intent_id=self.kernel.audit()["intents"][0]["intent_id"])
        self.kernel.complete(task, evidence_hash="sha256:evidence", actual_units=3)
        self.assertEqual(self.kernel.task(task)["status"], "terminal_evidence")
        self.assertEqual(self.kernel.audit()["budgets"][0]["consumed_units"], 3)
        self.accept(task, "sha256:evidence")
        self.assertEqual(self.kernel.task(task)["status"], "independently_accepted")

    def test_controls_and_stopped_lane_do_not_block_other_lane(self) -> None:
        paused_task = self.add("paused", lane="stopped-lane")
        other = self.add("other", lane="open-lane")
        self.review(paused_task)
        self.review(other)
        self.kernel.set_control("paused", reason="owner pause")
        with self.assertRaises(AdmissionBlocked):
            self.kernel.prepare_admission(paused_task, owner="executor")
        self.kernel.set_control("running", reason="resume observations")
        self.kernel.stop_lane("stopped-lane", reason="automatic escalation test")
        with self.assertRaises(AdmissionBlocked):
            self.kernel.prepare_admission(paused_task, owner="executor")
        self.kernel.prepare_admission(other, owner="executor")
        self.kernel.set_control("emergency_stop", reason="safety stop")
        with self.assertRaises(AdmissionBlocked):
            self.kernel.prepare_admission(self.add("third", lane="third-lane"), owner="executor")
        audit = self.kernel.audit()
        self.assertEqual(audit["control"]["state"], "emergency_stop")
        self.assertEqual(next(x for x in audit["writer_lanes"] if x["lane"] == "stopped-lane")["state"], "stopped")

    def test_json_audit_redacts_provider_ids_and_exports_events(self) -> None:
        task = self.add("audit")
        self.review(task)
        intent = self.kernel.prepare_admission(task, owner="executor")
        self.provider(task, intent, "private-provider-id")
        output = Path(self.tempdir.name) / "audit.json"
        self.kernel.export_audit(output)
        content = output.read_text(encoding="utf-8")
        self.assertNotIn("private-provider-id", content)
        report = json.loads(content)
        self.assertEqual(report["schema_version"], 2)
        self.assertTrue(any(event["event_type"] == "provider_admitted" for event in report["events"]))

    def test_bounded_read_retries_transient_lock(self) -> None:
        kernel = DurableKernel(self.db, read_attempts=3, read_backoff=0)
        calls = 0

        def flaky_read(_db):
            nonlocal calls
            calls += 1
            if calls < 3:
                raise sqlite3.OperationalError("database is locked")
            return "read-after-retry"

        self.assertEqual(kernel._run_read(flaky_read), "read-after-retry")
        self.assertEqual(calls, 3)

        duplicate_id = "duplicate-event"
        self.assertTrue(kernel.append_event(duplicate_id, "test_event", {"safe": True}))
        self.assertFalse(kernel.append_event(duplicate_id, "test_event", {"safe": True}))

    def test_concurrent_writers_have_one_winner(self) -> None:
        task_a = self.add("race-a", lane="race")
        task_b = self.add("race-b", lane="race")
        self.review(task_a)
        self.review(task_b)
        barrier = threading.Barrier(2)

        def attempt(task: str) -> str:
            barrier.wait()
            try:
                DurableKernel(self.db).prepare_admission(task, owner=task)
                return "won"
            except AdmissionBlocked:
                return "blocked"

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = sorted(pool.map(attempt, (task_a, task_b)))
        self.assertEqual(results, ["blocked", "won"])

    def test_real_process_crash_recovery_persists_unknown(self) -> None:
        task = self.add("process-crash")
        self.review(task)
        command = [sys.executable, "-m", "research.infra_006_durable_orchestration.process", str(self.db), "prepare", "--task", task, "--crash-after-intent"]
        result = subprocess.run(command, cwd=Path(__file__).parents[2], check=False, capture_output=True, text=True)
        self.assertEqual(result.returncode, 17)
        recovered = DurableKernel(self.db).recover_after_restart()
        self.assertEqual(recovered["converted_intents"], 1)
        self.assertEqual(DurableKernel(self.db).task(task)["status"], "admission_unknown")
        self.assertFalse(DurableKernel(self.db).eligible(task))

    def test_real_process_crash_after_receipt_persists_admission(self) -> None:
        task = self.add("process-receipt-crash")
        self.review(task)
        command = [sys.executable, "-m", "research.infra_006_durable_orchestration.process",
                   str(self.db), "admit", "--task", task, "--crash-after-receipt"]
        result = subprocess.run(command, cwd=Path(__file__).parents[2], check=False,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 17)
        self.assertEqual(DurableKernel(self.db).task(task)["status"], "admitted")
        self.assertIsNotNone(DurableKernel(self.db).task(task)["provider_receipt_digest"])

    def test_expired_lane_is_fenced_and_stale_owner_cannot_renew(self) -> None:
        first = self.add("expired-first", lane="shared")
        second = self.add("expired-second", lane="shared")
        self.review(first)
        self.review(second)
        self.kernel.prepare_admission(first, owner="owner-a", lease_seconds=1)
        self.assertEqual(self.kernel.expire_leases(now="9999-01-01T00:00:00.000Z"), 1)
        with self.assertRaises(AdmissionBlocked):
            self.kernel.prepare_admission(second, owner="owner-b")
        with self.assertRaises(AdmissionBlocked):
            self.kernel.renew_lease(first, owner="owner-a")

    def test_concurrent_expiry_admission_and_renewal_keep_one_fence(self) -> None:
        first = self.add("process-first", lane="process-race")
        second = self.add("process-second", lane="process-race")
        self.review(first)
        self.review(second)
        self.kernel.prepare_admission(first, owner="owner-a", lease_seconds=1)
        ctx = multiprocessing.get_context("fork")
        queue = ctx.Queue()
        workers = [
            ctx.Process(target=_process_operation, args=(str(self.db), "expire", first, queue)),
            ctx.Process(target=_process_operation, args=(str(self.db), "renew", first, queue)),
            ctx.Process(target=_process_operation, args=(str(self.db), "admit", second, queue)),
        ]
        for worker in workers:
            worker.start()
        for worker in workers:
            worker.join(10)
            self.assertEqual(worker.exitcode, 0)
        results = sorted(queue.get(timeout=2) for _ in workers)
        self.assertIn("AdmissionBlocked", results)
        self.assertEqual(self.kernel.task(first)["status"], "lease_expired")
        self.assertEqual(self.kernel.task(second)["status"], "review-cleared")

    def test_duplicate_completion_is_idempotent_and_consumes_budget_once(self) -> None:
        task = self.add("completion-once", estimate=2)
        self.review(task)
        intent = self.kernel.prepare_admission(task, owner="owner-a")
        self.provider(task, intent, "provider-once")
        self.kernel.complete(task, evidence_hash="sha256:once", actual_units=2, usage_receipt_id="usage-once")
        self.kernel.complete(task, evidence_hash="sha256:once", actual_units=2, usage_receipt_id="usage-once")
        self.assertEqual(self.kernel.audit()["budgets"][0]["consumed_units"], 2)
        with self.assertRaises(KernelError):
            self.kernel.complete(task, evidence_hash="sha256:other", actual_units=1, usage_receipt_id="usage-other")

    def test_concurrent_duplicate_completion_has_one_budget_effect(self) -> None:
        task = self.add("completion-process-race", estimate=1)
        self.review(task)
        intent = self.kernel.prepare_admission(task, owner="owner-a")
        self.provider(task, intent, "provider-race")
        ctx = multiprocessing.get_context("fork")
        queue = ctx.Queue()
        workers = [ctx.Process(target=_process_operation, args=(str(self.db), "complete", task, queue)) for _ in range(2)]
        for worker in workers:
            worker.start()
        for worker in workers:
            worker.join(10)
            self.assertEqual(worker.exitcode, 0)
        self.assertEqual(sorted(queue.get(timeout=2) for _ in workers), ["ok", "ok"])
        self.assertEqual(self.kernel.audit()["budgets"][0]["consumed_units"], 1)

    def test_direct_self_acceptance_and_malformed_review_are_rejected(self) -> None:
        task = self.add("review-gate")
        with self.assertRaises(AdmissionBlocked):
            self.kernel.mark_review_cleared(task, review_receipt="arbitrary")
        self.review(task)
        intent = self.kernel.prepare_admission(task, owner="owner-a")
        self.provider(task, intent, "provider-review")
        with self.assertRaises(AdmissionBlocked):
            self.kernel.complete(task, evidence_hash="sha256:self", actual_units=1, independently_accepted=True)
        self.kernel.complete(task, evidence_hash="sha256:self", actual_units=1)
        with self.assertRaises(AdmissionBlocked):
            self.kernel.independently_accept(task, review_receipt="self", artifact_hash="sha256:self")
        with self.assertRaises(AdmissionBlocked):
            self.accept(task, "sha256:self", reviewer="owner-a")

    def test_terminal_callbacks_cannot_regress_state(self) -> None:
        task = self.add("monotonic")
        self.review(task)
        intent = self.kernel.prepare_admission(task, owner="owner-a")
        self.provider(task, intent, "provider-monotonic")
        self.kernel.complete(task, evidence_hash="sha256:monotonic", actual_units=1)
        with self.assertRaises(AdmissionBlocked):
            self.kernel.record_admission_unknown(task, intent_id=intent, reason="late")
        with self.assertRaises(AdmissionBlocked):
            self.kernel.mark_scoped(task, scope_digest=self.kernel.task(task)["scope_digest"])
        with self.assertRaises(AdmissionBlocked):
            self.kernel.reconcile_unknown(task, provider_receipt_id=None)
        self.assertEqual(self.kernel.task(task)["status"], "terminal_evidence")

    def test_missing_policy_fields_and_stale_receipts_are_rejected(self) -> None:
        with self.assertRaises(AdmissionBlocked):
            self.kernel.add_task(project="SacoCast", task_id="missing", scope_revision="", writer_lane="lane",
                                 baseline_commit="base", required_model="model", budget_name="included", estimate_units=1)
        task = self.add("stale-receipt")
        row = self.kernel.task(task)
        receipt = {
            "receipt_id": "stale", "task_key": task, "scope_revision": row["scope_revision"],
            "scope_digest": "wrong", "baseline_commit": row["baseline_commit"],
            "reviewer_identity": "reviewer", "reviewer_model": "model",
            "usage_tier": "standard-included", "review_commit": "commit", "decision": "GO",
        }
        with self.assertRaises(AdmissionBlocked):
            self.kernel.mark_review_cleared(task, review_receipt=receipt)

    def test_conflicting_event_id_is_rejected(self) -> None:
        self.assertTrue(self.kernel.append_event("same", "one", {"value": 1}))
        self.assertFalse(self.kernel.append_event("same", "one", {"value": 1}))
        with self.assertRaises(KernelError):
            self.kernel.append_event("same", "one", {"value": 2})
        with self.assertRaises(KernelError):
            self.kernel.append_event("same", "two", {"value": 1})

    def test_audit_omits_free_form_control_and_lane_reasons(self) -> None:
        task = self.add("redaction")
        self.review(task)
        self.kernel.set_control("paused", reason="SECRET-CONTROL-REASON")
        self.kernel.stop_lane("engineering", reason="SECRET-LANE-REASON")
        content = json.dumps(self.kernel.audit(), sort_keys=True)
        self.assertNotIn("SECRET-CONTROL-REASON", content)
        self.assertNotIn("SECRET-LANE-REASON", content)

    def test_budget_accounting_rejects_negative_excess_and_reconfiguration(self) -> None:
        with self.assertRaises(AdmissionBlocked):
            self.kernel.configure_budget("negative", -1)
        task = self.add("budget-excess", estimate=1)
        self.review(task)
        intent = self.kernel.prepare_admission(task, owner="owner-a")
        self.provider(task, intent, "provider-budget")
        with self.assertRaises(AdmissionBlocked):
            self.kernel.complete(task, evidence_hash="sha256:excess", actual_units=21)
        with self.assertRaises(AdmissionBlocked):
            self.kernel.complete(task, evidence_hash="sha256:negative", actual_units=-1)
        with self.assertRaises(AdmissionBlocked):
            self.kernel.configure_budget("included", 0)

    def test_legacy_migration_quarantines_rows_preserves_history_and_is_idempotent(self) -> None:
        legacy_db = Path(self.tempdir.name) / "legacy.sqlite3"
        keys = _create_schema_v1(legacy_db)
        migrated = DurableKernel(legacy_db, trusted_verifier=_offline_trusted_verifier)

        with sqlite3.connect(legacy_db) as db:
            quarantine_count = db.execute("SELECT COUNT(*) FROM migration_quarantine WHERE resolved_at IS NULL").fetchone()[0]
            self.assertEqual(quarantine_count, 4)
        for key in keys.values():
            self.assertFalse(migrated.eligible(key))
            with self.assertRaises(AdmissionBlocked):
                migrated.prepare_admission(key, owner="must-not-admit")
        self.assertEqual(migrated.task(keys["active"])["lease_owner"], "legacy-owner")
        self.assertEqual(migrated.task(keys["unknown"])["status"], "admission_unknown")
        self.assertEqual(migrated.task(keys["terminal"])["status"], "terminal_evidence")
        self.assertEqual(migrated.audit()["intents"][0]["task_key"], keys["active"])

        DurableKernel(legacy_db, trusted_verifier=_offline_trusted_verifier)
        with sqlite3.connect(legacy_db) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM migration_quarantine").fetchone()[0], 4)
            self.assertEqual(db.execute("SELECT value FROM kernel_meta WHERE key='schema_version'").fetchone()[0], "2")

    def test_legacy_review_requires_explicit_revalidation_before_admission(self) -> None:
        legacy_db = Path(self.tempdir.name) / "legacy-review.sqlite3"
        keys = _create_schema_v1(legacy_db)
        kernel = DurableKernel(legacy_db, trusted_verifier=_offline_trusted_verifier)
        row = kernel.task(keys["review"])
        digest = DurableKernel._expected_scope_digest(
            project=row["project"], task_id=row["task_id"], scope_revision=row["scope_revision"],
            attempt=row["attempt"], writer_lane=row["writer_lane"], baseline_commit=row["baseline_commit"],
            required_model=row["required_model"], usage_tier=row["usage_tier"], budget_name=row["budget_name"],
        )
        receipt = {
            "receipt_id": "legacy-re-review", "task_key": keys["review"], "scope_revision": row["scope_revision"],
            "scope_digest": digest, "baseline_commit": row["baseline_commit"],
            "reviewer_identity": "scope-reviewer", "reviewer_model": "GPT-5.6 Luna",
            "observed_model": "unknown", "usage_tier": "standard-included",
            "review_commit": "legacy-re-review-commit", "decision": "GO", "independent": True,
        }
        kernel.mark_review_cleared(receipt["task_key"], review_receipt=receipt, trusted_evidence=self.trust())
        self.assertTrue(kernel.eligible(keys["review"]))
        with sqlite3.connect(legacy_db) as db:
            self.assertEqual(db.execute("SELECT resolved_at IS NOT NULL FROM migration_quarantine WHERE task_key=?", (keys["review"],)).fetchone()[0], 1)

    def test_legacy_receipt_truthiness_never_bypasses_quarantine_or_new_attempt_block(self) -> None:
        legacy_db = Path(self.tempdir.name) / "legacy-cross-product.sqlite3"
        keys = _create_schema_v1(legacy_db)
        kernel = DurableKernel(legacy_db, trusted_verifier=_offline_trusted_verifier)
        with sqlite3.connect(legacy_db) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM migration_quarantine WHERE resolved_at IS NULL").fetchone()[0], 4)
        for key in keys.values():
            self.assertFalse(kernel.eligible(key))
        with self.assertRaises(AdmissionBlocked):
            kernel.add_task(project="p", task_id="review", scope_revision="scope-v1", attempt=2,
                            writer_lane="new-lane", baseline_commit="baseline", required_model="required-model",
                            budget_name="included", estimate_units=1)

        row = kernel.task(keys["review"])
        review = {
            "receipt_id": "explicit-legacy-review", "task_key": keys["review"],
            "scope_revision": row["scope_revision"],
            "scope_digest": DurableKernel._expected_scope_digest(
                project=row["project"], task_id=row["task_id"], scope_revision=row["scope_revision"],
                attempt=row["attempt"], writer_lane=row["writer_lane"], baseline_commit=row["baseline_commit"],
                required_model=row["required_model"], usage_tier=row["usage_tier"], budget_name=row["budget_name"],
            ),
            "baseline_commit": row["baseline_commit"], "reviewer_identity": "trusted-reviewer",
            "reviewer_model": "GPT-5.6 Luna", "usage_tier": "standard-included",
            "review_commit": "explicit-legacy-review-commit", "decision": "GO", "independent": True,
        }
        kernel.mark_review_cleared(keys["review"], review_receipt=review, trusted_evidence=self.trust())
        self.assertTrue(kernel.eligible(keys["review"]))
        kernel.add_task(project="p", task_id="review", scope_revision="scope-v1", attempt=2,
                        writer_lane="new-lane", baseline_commit="baseline", required_model="required-model",
                        budget_name="included", estimate_units=1)

        for name in ("active", "unknown", "terminal"):
            task = kernel.task(keys[name])
            blocked = dict(review, receipt_id=f"re-review-{name}", task_key=keys[name],
                           scope_revision=task["scope_revision"], baseline_commit=task["baseline_commit"],
                           scope_digest=DurableKernel._expected_scope_digest(
                               project=task["project"], task_id=task["task_id"], scope_revision=task["scope_revision"],
                               attempt=task["attempt"], writer_lane=task["writer_lane"], baseline_commit=task["baseline_commit"],
                               required_model=task["required_model"], usage_tier=task["usage_tier"], budget_name=task["budget_name"],
                           ))
            with self.assertRaises(AdmissionBlocked):
                kernel.mark_review_cleared(keys[name], review_receipt=blocked, trusted_evidence=self.trust())

    def test_version_two_opaque_review_is_not_eligible_until_trusted_revalidation(self) -> None:
        task = self.add("opaque-v2")
        with sqlite3.connect(self.db) as db:
            db.execute("UPDATE tasks SET status='review-cleared', review_receipt='opaque-review' WHERE task_key=?", (task,))
            db.commit()
        kernel = DurableKernel(self.db, trusted_verifier=_offline_trusted_verifier)
        self.assertFalse(kernel.eligible(task))
        with self.assertRaises(AdmissionBlocked):
            kernel.prepare_admission(task, owner="must-not-admit")
        row = kernel.task(task)
        receipt = {
            "receipt_id": "v2-revalidation", "task_key": task, "scope_revision": row["scope_revision"],
            "scope_digest": row["scope_digest"], "baseline_commit": row["baseline_commit"],
            "reviewer_identity": "trusted-reviewer", "reviewer_model": "GPT-5.6 Luna",
            "usage_tier": "standard-included", "review_commit": "v2-revalidation-commit",
            "decision": "GO", "independent": True,
        }
        kernel.mark_review_cleared(task, review_receipt=receipt, trusted_evidence=self.trust())
        self.assertTrue(kernel.eligible(task))

    def test_interrupted_legacy_migration_rolls_back_and_retries(self) -> None:
        legacy_db = Path(self.tempdir.name) / "legacy-interrupted.sqlite3"
        _create_schema_v1(legacy_db)
        with sqlite3.connect(legacy_db) as db:
            db.execute("CREATE TRIGGER fail_legacy_quarantine BEFORE INSERT ON events WHEN NEW.event_type='legacy_task_quarantined' BEGIN SELECT RAISE(ABORT, 'synthetic interruption'); END")
            db.commit()
        with self.assertRaises(sqlite3.DatabaseError):
            DurableKernel(legacy_db, trusted_verifier=_offline_trusted_verifier)
        with sqlite3.connect(legacy_db) as db:
            self.assertEqual(db.execute("SELECT value FROM kernel_meta WHERE key='schema_version'").fetchone()[0], "1")
            db.execute("DROP TRIGGER fail_legacy_quarantine")
            db.commit()
        DurableKernel(legacy_db, trusted_verifier=_offline_trusted_verifier)
        with sqlite3.connect(legacy_db) as db:
            self.assertEqual(db.execute("SELECT value FROM kernel_meta WHERE key='schema_version'").fetchone()[0], "2")
            self.assertEqual(db.execute("SELECT COUNT(*) FROM migration_quarantine").fetchone()[0], 4)

    def test_incomplete_schema_metadata_migrates_fail_closed_and_future_schema_rolls_back(self) -> None:
        missing_meta_db = Path(self.tempdir.name) / "missing-meta.sqlite3"
        _create_schema_v1(missing_meta_db)
        with sqlite3.connect(missing_meta_db) as db:
            db.execute("DELETE FROM kernel_meta WHERE key='schema_version'")
            db.commit()
        migrated = DurableKernel(missing_meta_db, trusted_verifier=_offline_trusted_verifier)
        with sqlite3.connect(missing_meta_db) as db:
            self.assertEqual(db.execute("SELECT value FROM kernel_meta WHERE key='schema_version'").fetchone()[0], "2")
            self.assertEqual(db.execute("SELECT COUNT(*) FROM migration_quarantine").fetchone()[0], 4)
        self.assertFalse(migrated.eligible(migrated.task("p/review@scope-v1#attempt-1")["task_key"]))

        future_db = Path(self.tempdir.name) / "future.sqlite3"
        fresh = DurableKernel(future_db, trusted_verifier=_offline_trusted_verifier)
        with sqlite3.connect(future_db) as db:
            db.execute("UPDATE kernel_meta SET value='99' WHERE key='schema_version'")
            db.commit()
        with self.assertRaises(KernelError):
            DurableKernel(future_db, trusted_verifier=_offline_trusted_verifier)
        with sqlite3.connect(future_db) as db:
            self.assertEqual(db.execute("SELECT value FROM kernel_meta WHERE key='schema_version'").fetchone()[0], "99")

    def test_trusted_boundary_defaults_deny_and_rejects_forged_reviewer(self) -> None:
        bare_db = Path(self.tempdir.name) / "bare.sqlite3"
        bare = DurableKernel(bare_db)
        bare.configure_budget("included", 5)
        task = bare.add_task(project="p", task_id="bare", scope_revision="scope", writer_lane="lane",
                             baseline_commit="baseline", required_model="model", budget_name="included", estimate_units=1)
        row = bare.task(task)
        receipt = {
            "receipt_id": "bare-review", "task_key": task, "scope_revision": row["scope_revision"],
            "scope_digest": row["scope_digest"], "baseline_commit": row["baseline_commit"],
            "reviewer_identity": "forged", "reviewer_model": "forged-model", "usage_tier": "standard-included",
            "review_commit": "forged-commit", "decision": "GO", "independent": True,
        }
        with self.assertRaises(AdmissionBlocked):
            bare.mark_review_cleared(task, review_receipt=receipt, trusted_evidence=self.trust())

        strict = DurableKernel(
            Path(self.tempdir.name) / "strict.sqlite3",
            trusted_verifier=lambda purpose, evidence: (
                evidence.get("fixture") == "offline-trusted"
                and evidence.get("verified_by") == "test-verifier"
                and (purpose not in {"scope_review", "result_review"} or evidence.get("reviewer_identity") == "trusted-reviewer")
            ),
        )
        strict.configure_budget("included", 5)
        strict_task = strict.add_task(project="p", task_id="strict", scope_revision="scope", writer_lane="lane",
                                      baseline_commit="baseline", required_model="model", budget_name="included", estimate_units=1)
        strict_row = strict.task(strict_task)
        forged = dict(receipt, task_key=strict_task, scope_digest=strict_row["scope_digest"], reviewer_identity="forged")
        with self.assertRaises(AdmissionBlocked):
            strict.mark_review_cleared(strict_task, review_receipt=forged, trusted_evidence=self.trust())

    def test_scope_review_requires_boolean_true_and_provider_authority_is_verified(self) -> None:
        task = self.add("boolean-review")
        row = self.kernel.task(task)
        base = {
            "receipt_id": "boolean-review", "task_key": task, "scope_revision": row["scope_revision"],
            "scope_digest": row["scope_digest"], "baseline_commit": row["baseline_commit"],
            "reviewer_identity": "reviewer", "reviewer_model": "model", "usage_tier": "standard-included",
            "review_commit": "commit", "decision": "GO",
        }
        for value in (None, False, "true", 1):
            candidate = dict(base)
            if value is not None:
                candidate["independent"] = value
            with self.assertRaises(AdmissionBlocked):
                self.kernel.mark_review_cleared(task, review_receipt=candidate, trusted_evidence=self.trust())

        self.review(task)
        intent = self.kernel.prepare_admission(task, owner="owner")
        with self.assertRaises(AdmissionBlocked):
            self.kernel.record_provider_admission(task, intent_id=intent, provider_receipt_id="forged-provider")
        self.provider(task, intent, "trusted-provider")
        self.assertEqual(self.kernel.task(task)["status"], "admitted")

    def test_audit_hashes_arbitrary_event_identifiers(self) -> None:
        secret_id = "SECRET-EVENT-ID"
        self.assertTrue(self.kernel.append_event(secret_id, "custom", {"safe": True}))
        report = self.kernel.audit()
        rendered = json.dumps(report, sort_keys=True)
        self.assertNotIn(secret_id, rendered)
        event = next(item for item in report["events"] if item["event_type"] == "custom")
        self.assertNotIn("event_id", event)
        self.assertEqual(event["event_id_digest"], hashlib.sha256(secret_id.encode()).hexdigest())


if __name__ == "__main__":
    unittest.main()

