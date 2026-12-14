#!/usr/bin/env python3
"""INFRA-005-B-R3 minimal synthetic boundary regressions."""

from __future__ import annotations

import sys
import tempfile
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
    SyntheticObservation,
    TaskSpec,
    StaleReceipt,
)


BRANCH = "research/cloud-orchestration-qualification"
ASSIGNMENT = "infra-005-b-r3-immutable-assignment"
AUTHORIZATION = "infra-005-b-r3-owner-authorization"


class R3Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="infra005-r3-")
        self.db = Path(self.temp.name) / "state.sqlite3"
        self.clock = ManualClock(1000)
        self.authority = Authority(ASSIGNMENT, BRANCH, authorization_digest=AUTHORIZATION)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def open(self, model: str = "GPT-5.6 Luna High", producer_id: str = "synthetic-producer-primary") -> Orchestrator:
        return Orchestrator(self.db, clock=self.clock, authority=self.authority, context=ExecutionContext(model, "high", "standard-included", self.authority.authorization_digest, BRANCH, producer_id=producer_id))

    def spec(self, task_id: str, *, lane: str = "codex", resource: str | None = None, deps=(), successors=(), requires_acceptance: bool = False, review_target: str | None = None, callback_timeout: int = 30, expires_at: int | None = None) -> TaskSpec:
        return TaskSpec(task_id, lane, "r3", ASSIGNMENT, BRANCH, f"cp-{task_id}", f"research/infra-005-cloud-orchestration/{task_id}.json", resource or task_id, lane, self.authority.models[lane], "high", "standard-included", tuple(deps), tuple(successors), requires_acceptance, review_target, callback_timeout, 1, expires_at)

    def observation(self, admission: dict, *, task_id: str | None = None, proof_kind: str = "safe-termination") -> dict:
        return SyntheticObservation.from_fields(proof_kind=proof_kind, admission_id=admission["admission_id"], task_id=task_id or admission["task_id"], attempt=admission["attempt"], resource=admission["resource"], producer_id=self.authority.reconciliation_identity(), verifier_id=self.authority.reconciliation_verifier_id).as_dict()

    def finish(self, orch: Orchestrator, admission: dict, adapter=None, *, review=None) -> dict:
        return orch.submit_receipt((adapter or CodexAdapter()).terminal_receipt(admission, review=review))

    def test_r3_01_recovery_requires_independent_immutable_observation(self):
        orch = self.open(); orch.register(self.spec("recover", resource="arbitrary-label", callback_timeout=5)); active = orch.acknowledge(orch.reserve("recover", "writer")["admission_id"], "writer"); self.clock.advance(6); orch.mark_unknown(active["admission_id"])
        with self.assertRaises(AuthorityViolation): orch.reconciliation_proof(active["admission_id"])
        with self.assertRaises(AuthorityViolation): orch.recover(active["admission_id"], {"synthetic": True, "safe_termination": True, "authority_digest": self.authority.authority_digest})
        forged = self.observation(active, task_id="other-task")
        with self.assertRaises(AuthorityViolation): orch.recover(active["admission_id"], forged)
        valid = self.observation(active)
        result = orch.recover(active["admission_id"], valid)
        self.assertEqual(result["attempt"], 2)
        orch.close()

    def test_r3_02_resource_aliases_and_producer_labels_cannot_bypass_policy(self):
        orch = self.open(); orch.register(self.spec("one", resource="Branch-Alias")); orch.register(self.spec("two", resource="different-label"))
        first = orch.acknowledge(orch.reserve("one", "writer-one")["admission_id"], "writer-one")
        self.assertEqual(first["resource"], self.authority.resource_identity("anything"))
        self.assertEqual(first["producer_id"], "synthetic-producer-primary")
        with self.assertRaises(AdmissionRejected): orch.reserve("two", "writer-two")
        self.finish(orch, first)
        second = orch.reserve("two", "writer-two")
        self.assertEqual(second["producer_id"], first["producer_id"])
        orch.close()

    def test_r3_03_same_underlying_producer_cannot_self_review_with_new_writer_label(self):
        work = self.spec("work", resource="work", requires_acceptance=True)
        review = self.spec("review", lane="independent-review", resource="review", deps=("work",), review_target="work")
        producer = self.open(); producer.register(work); producer.register(review); work_admission = producer.acknowledge(producer.reserve("work", "producer-label")["admission_id"], "producer-label"); self.finish(producer, work_admission)
        reviewer = self.open("GPT-6.2 High", producer_id="synthetic-producer-primary"); review_admission = reviewer.drive_once(); payload = IndependentReviewAdapter().review_payload(review_admission, producer.admission(work_admission["admission_id"]))
        with self.assertRaises(StaleReceipt): reviewer.submit_receipt(IndependentReviewAdapter().terminal_receipt(review_admission, review=payload))
        reviewer.close(); producer.close()

    def test_r3_04_distinct_trusted_reviewer_can_accept_and_continue(self):
        child = self.spec("child", resource="child", deps=("parent",))
        parent = self.spec("parent", resource="parent", successors=(child.canonical(),))
        orch = self.open(); orch.register(parent); parent_admission = orch.drive_once(); self.finish(orch, parent_admission)
        self.assertEqual(orch.aggregate_state(), "ready")
        child_admission = orch.drive_once(); self.finish(orch, child_admission)
        self.assertEqual(orch.aggregate_state(), "complete")
        orch.close()

    def test_r3_05_aggregate_states_are_truthful_across_waiting_blocked_and_complete(self):
        orch = self.open(); self.assertEqual(orch.aggregate_state(), "complete"); orch.register(self.spec("state", resource="state")); self.assertEqual(orch.aggregate_state(), "ready")
        reserved = orch.reserve("state", "writer"); self.assertEqual(orch.aggregate_state(), "waiting"); orch.acknowledge(reserved["admission_id"], "writer"); self.assertEqual(orch.aggregate_state(), "waiting")
        orch.set_project_controls(stop=True); self.assertEqual(orch.aggregate_state(), "waiting")
        orch.close()
        blocked_temp = tempfile.TemporaryDirectory(prefix="infra005-r3-blocked-")
        blocked_db = Path(blocked_temp.name) / "state.sqlite3"
        blocked = Orchestrator(blocked_db, clock=self.clock, authority=self.authority, context=ExecutionContext("GPT-5.6 Luna High", "high", "standard-included", self.authority.authorization_digest, BRANCH))
        blocked.register(self.spec("blocked", resource="blocked")); blocked.set_project_controls(stop=True); self.assertEqual(blocked.aggregate_state(), "blocked"); blocked.close(); blocked_temp.cleanup()

    def test_r3_06_unknown_holds_resource_until_late_terminal_receipt(self):
        orch = self.open(); orch.register(self.spec("late", resource="first")); orch.register(self.spec("other", resource="second")); active = orch.acknowledge(orch.reserve("late", "writer")["admission_id"], "writer"); self.clock.advance(31); orch.mark_unknown(active["admission_id"])
        with self.assertRaises(AdmissionRejected): orch.reserve("other", "other-writer")
        self.assertTrue(orch.submit_receipt(CodexAdapter().terminal_receipt(active))["reconciled_late"])
        other = orch.reserve("other", "other-writer")
        self.assertEqual(other["state"], "reserved")
        orch.close()

    def test_r3_07_r2_proof_shape_is_version_aware_rejection(self):
        orch = self.open(); orch.register(self.spec("legacy", resource="legacy", callback_timeout=5)); active = orch.acknowledge(orch.reserve("legacy", "writer")["admission_id"], "writer"); self.clock.advance(6); orch.mark_unknown(active["admission_id"])
        legacy = {"synthetic": True, "proof_kind": "safe-termination", "admission_id": active["admission_id"], "task_id": active["task_id"], "attempt": active["attempt"], "resource": active["resource"], "producer_id": self.authority.reconciliation_identity(), "verifier_id": self.authority.reconciliation_verifier_id, "proof_digest": "old-r2-shape"}
        with self.assertRaises(AuthorityViolation): orch.recover(active["admission_id"], legacy)
        orch.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
