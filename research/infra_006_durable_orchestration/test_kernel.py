from __future__ import annotations

import json
import sqlite3
import subprocess
import sys
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .kernel import AdmissionBlocked, AdmissionUnknown, DurableKernel, KernelError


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
        self.kernel.mark_review_cleared(task, review_receipt=f"review:{task}")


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
        self.kernel.independently_accept(predecessor, review_receipt="review-predecessor", artifact_hash="sha256:predecessor")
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
        self.kernel.independently_accept(task, review_receipt="independent-review", artifact_hash="sha256:evidence")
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
        self.assertEqual(report["schema_version"], 1)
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


if __name__ == "__main__":
    unittest.main()
