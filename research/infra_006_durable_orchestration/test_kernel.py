from __future__ import annotations

import json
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


def _process_operation(database: str, operation: str, task: str, output) -> None:
    kernel = DurableKernel(database)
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
        self.kernel = DurableKernel(self.db)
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
        })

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
        }, artifact_hash=artifact)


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
        self.kernel.record_provider_admission(predecessor, intent_id=intent, provider_receipt_id="provider-predecessor")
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
        self.assertEqual(self.kernel.reconcile_unknown(task, provider_receipt_id="provider-123"), "admitted")
        self.assertEqual(self.kernel.task(task)["status"], "admitted")
        # A repeated receipt is a no-op, while a conflicting identity is rejected.
        self.kernel.record_provider_admission(task, intent_id=intent, provider_receipt_id="provider-123")
        with self.assertRaises(KernelError):
            self.kernel.record_provider_admission(task, intent_id=intent, provider_receipt_id="provider-other")

    def test_budget_reservation_and_actual_usage(self) -> None:
        too_large = self.add("too-large", estimate=21)
        self.review(too_large)
        with self.assertRaises(AdmissionBlocked):
            self.kernel.prepare_admission(too_large, owner="executor")
        self.assertEqual(self.kernel.task(too_large)["status"], "budget_blocked")

        task = self.add("bounded", estimate=2)
        self.review(task)
        self.kernel.prepare_admission(task, owner="executor")
        self.kernel.record_provider_admission(task, intent_id=self.kernel.audit()["intents"][0]["intent_id"], provider_receipt_id="provider-bounded")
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
        self.kernel.record_provider_admission(task, intent_id=intent, provider_receipt_id="private-provider-id")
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
        self.kernel.record_provider_admission(task, intent_id=intent, provider_receipt_id="provider-once")
        self.kernel.complete(task, evidence_hash="sha256:once", actual_units=2, usage_receipt_id="usage-once")
        self.kernel.complete(task, evidence_hash="sha256:once", actual_units=2, usage_receipt_id="usage-once")
        self.assertEqual(self.kernel.audit()["budgets"][0]["consumed_units"], 2)
        with self.assertRaises(KernelError):
            self.kernel.complete(task, evidence_hash="sha256:other", actual_units=1, usage_receipt_id="usage-other")

    def test_concurrent_duplicate_completion_has_one_budget_effect(self) -> None:
        task = self.add("completion-process-race", estimate=1)
        self.review(task)
        intent = self.kernel.prepare_admission(task, owner="owner-a")
        self.kernel.record_provider_admission(task, intent_id=intent, provider_receipt_id="provider-race")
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
        self.kernel.record_provider_admission(task, intent_id=intent, provider_receipt_id="provider-review")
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
        self.kernel.record_provider_admission(task, intent_id=intent, provider_receipt_id="provider-monotonic")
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
        self.kernel.record_provider_admission(task, intent_id=intent, provider_receipt_id="provider-budget")
        with self.assertRaises(AdmissionBlocked):
            self.kernel.complete(task, evidence_hash="sha256:excess", actual_units=21)
        with self.assertRaises(AdmissionBlocked):
            self.kernel.complete(task, evidence_hash="sha256:negative", actual_units=-1)
        with self.assertRaises(AdmissionBlocked):
            self.kernel.configure_budget("included", 0)


if __name__ == "__main__":
    unittest.main()

