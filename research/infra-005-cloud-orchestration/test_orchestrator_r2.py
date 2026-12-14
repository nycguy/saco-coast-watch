#!/usr/bin/env python3
"""INFRA-005-B-R2 targeted synthetic safety/liveness tests."""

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
    StaleReceipt,
    TaskSpec,
)


BRANCH = "research/cloud-orchestration-qualification"
ASSIGNMENT = "infra-005-b-r2-immutable-assignment"
AUTHORIZATION = "infra-005-b-r2-owner-authorization"


class R2Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="infra005-r2-")
        self.db = Path(self.temp.name) / "state.sqlite3"
        self.clock = ManualClock(1000)
        self.authority = Authority(ASSIGNMENT, BRANCH, authorization_digest=AUTHORIZATION)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def open(self, model: str = "GPT-5.6 Luna High", authority: Authority | None = None) -> Orchestrator:
        authority = authority or self.authority
        return Orchestrator(self.db, clock=self.clock, authority=authority, context=ExecutionContext(model, "high", "standard-included", authority.authorization_digest, authority.branch))

    def spec(self, task_id: str, *, lane: str = "codex", resource: str | None = None, deps=(), successors=(), requires_acceptance: bool = False, review_target: str | None = None, expires_at: int | None = None, callback_timeout: int = 30, max_recoveries: int = 1) -> TaskSpec:
        return TaskSpec(task_id, lane, "r2", ASSIGNMENT, BRANCH, f"cp-{task_id}", f"research/infra-005-cloud-orchestration/{task_id}.json", resource or task_id, lane, self.authority.models[lane], "high", "standard-included", tuple(deps), tuple(successors), requires_acceptance, review_target, callback_timeout, max_recoveries, expires_at)

    def finish(self, orch: Orchestrator, admission: dict, adapter=None, *, outcome: str = "success", review=None) -> dict:
        return orch.submit_receipt((adapter or CodexAdapter()).terminal_receipt(admission, outcome=outcome, review=review))

    def test_r2_01_database_pins_deep_policy_and_rejects_alias_reopen(self):
        models = dict(self.authority.models)
        authority = Authority(ASSIGNMENT, BRANCH, authorization_digest=AUTHORIZATION, models=models)
        models["codex"] = "mutated-after-construction"
        self.assertEqual(authority.models["codex"], "GPT-5.6 Luna High")
        orch = self.open(authority=authority)
        orch.register(self.spec("protected", resource="Protected"))
        held = orch.reserve("protected", "holder")
        orch.close()
        reopened = self.open(authority=authority)
        reopened.register(self.spec("alias", resource="protected"))
        with self.assertRaises(AdmissionRejected):
            reopened.reserve("alias", "writer")
        reopened.close()
        with self.assertRaises(AuthorityViolation):
            self.open(authority=Authority(ASSIGNMENT, "refs/heads/" + BRANCH, authorization_digest=AUTHORIZATION))

    def test_r2_02_trusted_resource_and_producer_identities_bind_receipts(self):
        orch = self.open(); orch.register(self.spec("identity", resource="Logical-Label"))
        admission = orch.acknowledge(orch.reserve("identity", "Producer-A")["admission_id"], "Producer-A")
        self.assertEqual(admission["resource"], self.authority.resource_identity("logical-label"))
        self.assertEqual(admission["producer_id"], self.authority.producer_identity("producer-a"))
        bad = CodexAdapter().terminal_receipt(admission); bad["producer_id"] = self.authority.producer_identity("Producer-B"); bad["terminal_digest"] = __import__("orchestrator")._receipt_digest(bad)
        with self.assertRaises(StaleReceipt): orch.submit_receipt(bad)
        orch.close()

    def test_r2_03_process_reopen_and_injected_interruption_keep_exclusion(self):
        orch = self.open(); orch.register(self.spec("reopen", resource="reopen-resource")); reserved = orch.reserve("reopen", "writer"); orch.close()
        reopened = self.open(); reopened.register(self.spec("reopen-alias", resource="REOPEN-RESOURCE"))
        with self.assertRaises(AdmissionRejected): reopened.reserve("reopen-alias", "other")
        active = reopened.acknowledge(reserved["admission_id"], "writer"); self.clock.advance(31); reopened.mark_unknown(active["admission_id"])
        with self.assertRaises(AdmissionRejected): reopened.reserve("reopen-alias", "other")
        receipt = CodexAdapter().terminal_receipt(active)
        self.assertTrue(reopened.submit_receipt(receipt)["reconciled_late"])
        self.assertEqual(reopened.task("reopen")["state"], "completed")
        reopened.close()

    def test_r2_04_reconciliation_is_exact_independent_and_nonreusable(self):
        orch = self.open(); orch.register(self.spec("one", resource="one")); orch.register(self.spec("two", resource="two"))
        first = orch.acknowledge(orch.reserve("one", "writer-one")["admission_id"], "writer-one")
        second = orch.acknowledge(orch.reserve("two", "writer-two")["admission_id"], "writer-two")
        self.clock.advance(31); orch.mark_unknown(first["admission_id"]); orch.mark_unknown(second["admission_id"])
        wrong = orch.reconciliation_proof(second["admission_id"])
        with self.assertRaises(AuthorityViolation): orch.recover(first["admission_id"], wrong)
        self_proof = orch.reconciliation_proof(first["admission_id"]); self_proof["verifier_id"] = first["writer_id"]
        self_proof["proof_digest"] = __import__("orchestrator")._proof_digest(self_proof)
        with self.assertRaises(AuthorityViolation): orch.recover(first["admission_id"], self_proof)
        valid = orch.reconciliation_proof(first["admission_id"])
        self.assertEqual(orch.recover(first["admission_id"], valid)["attempt"], 2)
        with self.assertRaises(StaleReceipt): orch.submit_receipt(CodexAdapter().terminal_receipt(first))
        orch.close()

    def test_r2_05_registered_review_target_producer_and_decision_digest(self):
        work = self.spec("work", resource="work", requires_acceptance=True)
        review = self.spec("review", lane="independent-review", resource="review", deps=("work",), review_target="work")
        producer = self.open(); producer.register(work); producer.register(review)
        work_admission = producer.acknowledge(producer.reserve("work", "producer")["admission_id"], "producer")
        self.finish(producer, work_admission)
        reviewer = self.open("GPT-6.2 High")
        review_admission = reviewer.acknowledge(reviewer.reserve("review", "reviewer")["admission_id"], "reviewer")
        target = producer.admission(work_admission["admission_id"])
        payload = IndependentReviewAdapter().review_payload(review_admission, target)
        wrong = dict(payload); wrong["reviewed_checkpoint_identity"] = "wrong"; wrong["review_decision_digest"] = __import__("orchestrator")._review_decision_digest(wrong)
        with self.assertRaises(StaleReceipt): reviewer.submit_receipt(IndependentReviewAdapter().terminal_receipt(review_admission, review=wrong))
        bad_digest = dict(payload); bad_digest["review_decision_digest"] = "bad"
        with self.assertRaises(StaleReceipt): reviewer.submit_receipt(IndependentReviewAdapter().terminal_receipt(review_admission, review=bad_digest))
        valid = IndependentReviewAdapter().terminal_receipt(review_admission, review=payload)
        self.assertEqual(reviewer.submit_receipt(valid)["accepted_task"], "work")
        with self.assertRaises(StaleReceipt): reviewer.submit_receipt(valid)
        reviewer.close(); producer.close()

    def test_r2_06_same_producer_review_is_rejected_even_with_distinct_labels(self):
        work = self.spec("work", resource="work", requires_acceptance=True)
        review = self.spec("review", lane="independent-review", resource="review", deps=("work",), review_target="work")
        producer = self.open(); producer.register(work); producer.register(review)
        work_admission = producer.acknowledge(producer.reserve("work", "same-producer")["admission_id"], "same-producer"); self.finish(producer, work_admission)
        reviewer = self.open("GPT-6.2 High")
        review_admission = reviewer.acknowledge(reviewer.reserve("review", "same-producer")["admission_id"], "same-producer")
        payload = IndependentReviewAdapter().review_payload(review_admission, producer.admission(work_admission["admission_id"]))
        with self.assertRaises(StaleReceipt): reviewer.submit_receipt(IndependentReviewAdapter().terminal_receipt(review_admission, review=payload))
        reviewer.close(); producer.close()

    def test_r2_07_driver_skips_role_and_resource_ineligible_candidates(self):
        orch = self.open()
        orch.register(self.spec("blocked-review", lane="independent-review", resource="review"))
        orch.register(self.spec("blocked-resource", resource="same"))
        held = orch.reserve("blocked-resource", "holder")
        orch.register(self.spec("collision", resource="same"))
        orch.register(self.spec("eligible", resource="eligible"))
        admitted = orch.drive_once()
        self.assertEqual(admitted["task_id"], "eligible")
        skipped = [event for event in orch.events() if event["kind"] == "candidate_skipped"]
        self.assertGreaterEqual(len(skipped), 2)
        self.assertEqual(orch.admission(held["admission_id"])["state"], "reserved")
        orch.close()

    def test_r2_08_successor_inherits_dependency_expiry_and_driver_admits_one(self):
        child = self.spec("child", resource="child", expires_at=1900)
        parent = self.spec("parent", resource="parent", successors=(child.canonical(),), expires_at=1100)
        orch = self.open(); orch.register(parent); parent_admission = orch.drive_once(); self.finish(orch, parent_admission)
        child_row = orch.task("child")
        self.assertIn("parent", child_row["spec"]["dependencies"])
        self.assertEqual(child_row["spec"]["expires_at"], 1100)
        self.clock.advance(101); self.assertEqual(orch.eligibility("child")["status"], "blocked")
        orch.close()

    def test_r2_09_controls_apply_during_ack_and_recovery(self):
        orch = self.open(); orch.register(self.spec("controlled", resource="controlled", callback_timeout=5)); reserved = orch.reserve("controlled", "writer")
        orch.set_project_controls(paused=True)
        with self.assertRaises(AdmissionRejected): orch.acknowledge(reserved["admission_id"], "writer")
        orch.set_project_controls(paused=False); active = orch.acknowledge(reserved["admission_id"], "writer"); self.clock.advance(6); orch.mark_unknown(active["admission_id"])
        orch.set_project_controls(stop=True)
        with self.assertRaises(AdmissionRejected): orch.recover(active["admission_id"], orch.reconciliation_proof(active["admission_id"]))
        orch.close()

    def test_r2_10_recovery_bound_and_recurring_incidents_are_distinct(self):
        orch = self.open(); orch.register(self.spec("bounded", resource="bounded", callback_timeout=5, max_recoveries=0)); active = orch.acknowledge(orch.reserve("bounded", "writer")["admission_id"], "writer"); self.clock.advance(6); orch.mark_unknown(active["admission_id"])
        result = orch.recover(active["admission_id"], orch.reconciliation_proof(active["admission_id"]))
        self.assertEqual(result["state"], "blocked")
        first = orch.escalate("bounded", "incident-a"); second = orch.escalate("bounded", "incident-a"); third = orch.escalate("bounded", "incident-b")
        self.assertFalse(first["deduplicated"]); self.assertTrue(second["deduplicated"]); self.assertFalse(third["deduplicated"])
        orch.close()

    def test_r2_11_version_aware_replay_rejects_unsafe_r1_shapes(self):
        orch = self.open(); orch.register(self.spec("legacy-receipt", resource="legacy-receipt")); active = orch.acknowledge(orch.reserve("legacy-receipt", "writer")["admission_id"], "writer")
        legacy_receipt = CodexAdapter().terminal_receipt(active); legacy_receipt.pop("producer_id"); legacy_receipt["terminal_digest"] = "legacy-r1-digest"
        with self.assertRaises(StaleReceipt): orch.submit_receipt(legacy_receipt)
        orch.register(self.spec("legacy-proof", resource="legacy-proof")); proof_admission = orch.acknowledge(orch.reserve("legacy-proof", "writer-2")["admission_id"], "writer-2"); self.clock.advance(31); orch.mark_unknown(proof_admission["admission_id"])
        with self.assertRaises(AuthorityViolation): orch.recover(proof_admission["admission_id"], {"synthetic": True, "safe_termination": True, "authority_digest": self.authority.authority_digest})
        orch.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
