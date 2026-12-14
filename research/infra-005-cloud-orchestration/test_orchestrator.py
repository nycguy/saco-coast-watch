#!/usr/bin/env python3
"""INFRA-005-B-R1 criterion-level synthetic adversarial tests."""

from __future__ import annotations

import sys
import tempfile
import threading
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from orchestrator import (  # noqa: E402
    AdmissionRejected,
    Authority,
    AuthorityViolation,
    CodexAdapter,
    ExecutionContext,
    IndependentReviewAdapter,
    ManualClock,
    Orchestrator,
    PlanningAdapter,
    StaleReceipt,
    TaskSpec,
    WorkAdapter,
)

BRANCH = "research/cloud-orchestration-qualification"
ASSIGNMENT = "infra-005-b-r1-immutable-assignment"
AUTHORIZATION = "infra-005-b-r1-owner-authorization"


class R1Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="infra005-r1-")
        self.db = Path(self.temp.name) / "state.sqlite3"
        self.clock = ManualClock(1000)
        self.authority = Authority(ASSIGNMENT, BRANCH, authorization_digest=AUTHORIZATION)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def open(self, model: str = "GPT-5.6 Luna High") -> Orchestrator:
        return Orchestrator(self.db, clock=self.clock, authority=self.authority, context=ExecutionContext(model, "high", "standard-included", AUTHORIZATION, BRANCH))

    def spec(self, task_id: str, *, lane: str = "codex", feature: str = "feature", resource: str | None = None, deps=(), successors=(), requires_acceptance=False, review_target=None, role: str | None = None, model: str | None = None, path: str | None = None, allowance: str = "standard-included", **kwargs) -> TaskSpec:
        role = role or lane
        return TaskSpec(task_id, lane, feature, ASSIGNMENT, BRANCH, f"cp-{task_id}", path or f"{self.authority.scope_prefix}{task_id}.json", resource or task_id, role, model or self.authority.models[role], "high", allowance, tuple(deps), tuple(successors), requires_acceptance, review_target, **kwargs)

    def finish(self, orch: Orchestrator, admission: dict, adapter, *, outcome="success", review=None):
        return orch.submit_receipt(adapter.terminal_receipt(admission, outcome=outcome, review=review))

    def test_inf_b01_immutable_authority_and_conflicting_reregistration(self):
        orch = self.open()
        task = self.spec("authority")
        self.assertTrue(orch.register(task))
        self.assertFalse(orch.register(task))
        with self.assertRaises(AuthorityViolation):
            orch.register(self.spec("authority", path="research/infra-005-cloud-orchestration/changed.json"))
        with self.assertRaises(AuthorityViolation):
            orch.register(self.spec("escape", path="research/infra-005-cloud-orchestration/../outside.json"))
        orch.close()

    def test_inf_b02_role_model_effort_allowance_and_successor_inheritance(self):
        orch = self.open("GPT-6.2 High")
        with self.assertRaises(AuthorityViolation):
            orch.register(self.spec("bad-role", lane="planning", model="GPT-5.6 Luna High"))
        with self.assertRaises(AuthorityViolation):
            orch.register(self.spec("bad-allowance", allowance="paid-api"))
        child = self.spec("child", lane="planning", role="planning", model="GPT-6.2 High")
        parent = self.spec("parent", lane="planning", role="planning", model="GPT-6.2 High", successors=(child.canonical(),))
        orch.register(parent)
        self.finish(orch, orch.drive_once(), PlanningAdapter())
        self.assertEqual(orch.task("child")["spec"]["assignment_digest"], ASSIGNMENT)
        orch.close()

    def test_inf_b03_reservation_active_unknown_terminal_and_restart_exclusion(self):
        orch = self.open()
        orch.register(self.spec("states", resource="protected"))
        reserved = orch.reserve("states", "writer-a")
        self.assertEqual(orch.admission(reserved["admission_id"])["state"], "reserved")
        orch.close()
        reopened = self.open()
        reopened.register(self.spec("other", resource="protected"))
        with self.assertRaises(AdmissionRejected):
            reopened.reserve("other", "writer-b")
        active = reopened.acknowledge(reserved["admission_id"], "writer-a")
        self.assertEqual(active["state"], "active")
        self.clock.advance(31)
        unknown = reopened.mark_unknown(active["admission_id"])
        self.assertEqual(unknown["state"], "unknown")
        with self.assertRaises(AdmissionRejected):
            reopened.reserve("other", "writer-b")
        reopened.close()

    def test_inf_b04_same_token_cross_task_and_concurrent_resource_collision(self):
        orch = self.open()
        orch.register(self.spec("a", resource="shared"))
        orch.register(self.spec("b", resource="shared"))
        orch.reserve("a", "same-token")
        with self.assertRaises(AdmissionRejected):
            orch.reserve("b", "same-token")
        orch.close()
        seed = self.open(); seed.register(self.spec("c", resource="race")); seed.register(self.spec("d", resource="race")); seed.close()
        first = self.open(); second = self.open(); barrier = threading.Barrier(2); results = []

        def attempt(client, task):
            barrier.wait()
            try:
                results.append(client.reserve(task, "concurrent"))
            except Exception as error:
                results.append(type(error).__name__)

        t1 = threading.Thread(target=attempt, args=(first, "c")); t2 = threading.Thread(target=attempt, args=(second, "d")); t1.start(); t2.start(); t1.join(); t2.join()
        self.assertEqual(sum(isinstance(result, dict) for result in results), 1)
        first.close(); second.close()

    def test_inf_b05_receipt_binds_admission_writer_resource_role_and_digest(self):
        orch = self.open()
        orch.register(self.spec("receipt", resource="receipt-resource"))
        admission = orch.acknowledge(orch.reserve("receipt", "writer")["admission_id"], "writer")
        bad = CodexAdapter().terminal_receipt(admission); bad["resource"] = "other-resource"
        with self.assertRaises(StaleReceipt): orch.submit_receipt(bad)
        bad = CodexAdapter().terminal_receipt(admission); bad["adapter_role"] = "work"
        with self.assertRaises(StaleReceipt): orch.submit_receipt(bad)
        good = CodexAdapter().terminal_receipt(admission)
        self.assertEqual(orch.submit_receipt(good)["state"], "completed")
        with self.assertRaises(StaleReceipt): orch.submit_receipt(good)
        orch.close()

    def test_inf_b06_independent_review_provenance_rejects_self_wrong_and_replay(self):
        orch = self.open()
        work = self.spec("reviewed", resource="review-resource", requires_acceptance=True)
        review = self.spec("reviewer", lane="independent-review", role="independent-review", model="GPT-6.2 High", deps=("reviewed",), review_target="reviewed", resource="reviewer-resource")
        orch.register(work); orch.register(review)
        work_admission = orch.acknowledge(orch.reserve("reviewed", "producer")["admission_id"], "producer")
        orch.submit_receipt(CodexAdapter().terminal_receipt(work_admission))
        review_client = self.open("GPT-6.2 High")
        review_admission = review_client.acknowledge(review_client.reserve("reviewer", "reviewer")["admission_id"], "reviewer")
        review_adapter = IndependentReviewAdapter()
        base = {"reviewed_task_id": "reviewed", "reviewed_attempt": 1, "reviewed_checkpoint_identity": work_admission["checkpoint_identity"], "reviewed_terminal_digest": orch.admission(work_admission["admission_id"])["terminal_digest"], "reviewer_id": "producer", "reviewer_role": "independent-review", "reviewer_model": "GPT-6.2 High", "reviewer_admission_id": review_admission["admission_id"]}
        self_review = review_adapter.terminal_receipt(review_admission, review=base)
        with self.assertRaises(StaleReceipt): review_client.submit_receipt(self_review)
        base["reviewer_id"] = "reviewer"
        valid = review_adapter.terminal_receipt(review_admission, review=base)
        self.assertEqual(review_client.submit_receipt(valid)["accepted_task"], "reviewed")
        with self.assertRaises(StaleReceipt): review_client.submit_receipt(valid)
        review_client.close(); orch.close()

    def test_inf_b07_unknown_safe_recovery_and_authoritative_late_reconciliation(self):
        orch = self.open()
        orch.register(self.spec("late", resource="late-resource"))
        admission = orch.acknowledge(orch.reserve("late", "late-writer")["admission_id"], "late-writer")
        self.clock.advance(31); orch.mark_unknown(admission["admission_id"])
        self.assertTrue(orch.submit_receipt(CodexAdapter().terminal_receipt(admission))["reconciled_late"])
        orch.register(self.spec("recover", resource="recover-resource"))
        recover_admission = orch.acknowledge(orch.reserve("recover", "recover-writer")["admission_id"], "recover-writer")
        self.clock.advance(31); orch.mark_unknown(recover_admission["admission_id"])
        with self.assertRaises(AuthorityViolation): orch.recover(recover_admission["admission_id"], {"synthetic": True, "safe_termination": True})
        result = orch.recover(recover_admission["admission_id"], {"synthetic": True, "safe_termination": True, "authority_digest": self.authority.authority_digest})
        self.assertEqual(result["attempt"], 2)
        with self.assertRaises(StaleReceipt): orch.submit_receipt(CodexAdapter().terminal_receipt(recover_admission))
        orch.close()

    def test_inf_b08_driver_auto_admits_exactly_one_successor_after_acceptance(self):
        orch_plan = self.open("GPT-6.2 High"); orch_codex = self.open(); orch_review = self.open("GPT-6.2 High")
        review = self.spec("review", lane="independent-review", role="independent-review", model="GPT-6.2 High", deps=("work",), review_target="work", resource="review-resource")
        deploy = self.spec("deploy", resource="deploy-resource", deps=("work",))
        work = self.spec("work", resource="work-resource", requires_acceptance=True, successors=(review.canonical(), deploy.canonical()))
        plan = self.spec("plan", lane="planning", role="planning", model="GPT-6.2 High", resource="plan-resource", successors=(work.canonical(),))
        orch_plan.register(plan)
        plan_admission = orch_plan.drive_once(); self.finish(orch_plan, plan_admission, PlanningAdapter())
        work_admission = orch_codex.drive_once(); self.finish(orch_codex, work_admission, CodexAdapter())
        review_admission = orch_review.drive_once()
        review_payload = {"reviewed_task_id": "work", "reviewed_attempt": 1, "reviewed_checkpoint_identity": work_admission["checkpoint_identity"], "reviewed_terminal_digest": orch_codex.admission(work_admission["admission_id"])["terminal_digest"], "reviewer_id": review_admission["writer_id"], "reviewer_role": "independent-review", "reviewer_model": "GPT-6.2 High", "reviewer_admission_id": review_admission["admission_id"]}
        self.finish(orch_review, review_admission, IndependentReviewAdapter(), review=review_payload)
        deploy_admission = orch_codex.drive_once()
        self.assertIsNotNone(deploy_admission); self.assertEqual(deploy_admission["task_id"], "deploy"); self.assertEqual(orch_codex.task("deploy")["state"], "active")
        for client in (orch_plan, orch_codex, orch_review): client.close()

    def test_inf_b09_work_failure_does_not_block_independent_codex_lane(self):
        work_client = self.open(); codex_client = self.open()
        work_client.register(self.spec("work-fail", lane="work", role="work", resource="work-fail-resource"))
        codex_client.register(self.spec("independent-codex", resource="independent-resource"))
        work_admission = work_client.acknowledge(work_client.reserve("work-fail", "work-writer")["admission_id"], "work-writer")
        self.finish(work_client, work_admission, WorkAdapter(), outcome="failure")
        self.assertEqual(codex_client.drive_once()["task_id"], "independent-codex")
        work_client.close(); codex_client.close()

    def test_inf_b10_project_pause_stop_expiry_and_deduplicated_incident(self):
        orch = self.open(); orch.register(self.spec("controls", resource="controls-resource"))
        orch.set_project_controls(paused=True); self.assertEqual(orch.eligibility("controls")["status"], "waiting")
        orch.set_project_controls(paused=False, stop=True); self.assertEqual(orch.eligibility("controls")["status"], "blocked")
        first = orch.escalate("controls", "project-stop"); second = orch.escalate("controls", "project-stop")
        self.assertFalse(first["deduplicated"]); self.assertTrue(second["deduplicated"]); orch.close()

    def test_inf_b11_append_only_trace_and_all_adapters_are_synthetic(self):
        orch = self.open(); orch.register(self.spec("trace", resource="trace-resource")); self.finish(orch, orch.drive_once(), CodexAdapter())
        events = orch.events(); self.assertEqual([event["seq"] for event in events], list(range(1, len(events) + 1))); self.assertTrue(all(event["synthetic"] == 1 for event in events)); orch.close()

    def test_inf_b12_crash_before_and_after_ack_preserves_exclusion(self):
        orch = self.open(); orch.register(self.spec("before", resource="crash-before")); orch.register(self.spec("after", resource="crash-after"))
        reserved = orch.reserve("before", "writer-before")
        active = orch.acknowledge(orch.reserve("after", "writer-after")["admission_id"], "writer-after")
        orch.close()
        reopened = self.open(); reopened.register(self.spec("before-other", resource="crash-before"))
        with self.assertRaises(AdmissionRejected): reopened.reserve("before-other", "replacement")
        reopened.acknowledge(reserved["admission_id"], "writer-before"); reopened.close()
        second = self.open(); second.register(self.spec("after-other", resource="crash-after"))
        with self.assertRaises(AdmissionRejected): second.reserve("after-other", "replacement")
        self.assertEqual(second.admission(active["admission_id"])["state"], "active"); second.close()

    def test_inf_b13_incomplete_wrong_attempt_and_stale_receipts_rejected(self):
        orch = self.open(); orch.register(self.spec("stale", resource="stale-resource"))
        admission = orch.acknowledge(orch.reserve("stale", "writer")["admission_id"], "writer")
        incomplete = CodexAdapter().terminal_receipt(admission); incomplete.pop("terminal_digest")
        with self.assertRaises(StaleReceipt): orch.submit_receipt(incomplete)
        wrong_attempt = CodexAdapter().terminal_receipt(admission); wrong_attempt["attempt"] = 2
        with self.assertRaises(StaleReceipt): orch.submit_receipt(wrong_attempt)
        self.finish(orch, admission, CodexAdapter()); orch.close()

    def test_inf_b14_blocked_successor_resumes_only_after_control_clears(self):
        orch = self.open(); orch.register(self.spec("paused", resource="paused-resource")); orch.set_project_controls(paused=True)
        self.assertIsNone(orch.drive_once()); self.assertEqual(orch.task("paused")["state"], "waiting")
        orch.set_project_controls(paused=False); admission = orch.drive_once()
        self.assertIsNotNone(admission); self.assertEqual(admission["state"], "active"); orch.close()

    def test_inf_b15_expiry_blocks_admission_and_incident_recurrence_is_deduplicated(self):
        orch = self.open(); orch.register(self.spec("expired", resource="expired-resource", expires_at=1001)); self.clock.advance(2)
        self.assertEqual(orch.eligibility("expired")["status"], "blocked")
        first = orch.escalate("expired", "task-expired"); second = orch.escalate("expired", "task-expired")
        self.assertFalse(first["deduplicated"]); self.assertTrue(second["deduplicated"]); orch.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
