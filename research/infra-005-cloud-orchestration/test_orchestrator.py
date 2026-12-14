#!/usr/bin/env python3
"""Deterministic INFRA-005-B unit/integration qualification."""

from __future__ import annotations

import json
import sqlite3
import sys
import tempfile
import threading
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from orchestrator import (  # noqa: E402
    AdmissionRejected,
    CodexAdapter,
    ExecutionContext,
    IndependentReviewAdapter,
    ManualClock,
    Orchestrator,
    PlanningAdapter,
    StaleReceipt,
    TaskSpec,
    WorkAdapter,
    digest,
)


BRANCH = "research/cloud-orchestration-qualification"
AUTH = "infra-005-owner-authorization"


class OrchestratorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="infra-005-")
        self.db = Path(self.temp.name) / "state.sqlite3"
        self.clock = ManualClock(1000)
        self.context = ExecutionContext("GPT-5.6 Luna High", "high", "standard-included", AUTH, BRANCH)
        self.orch = Orchestrator(self.db, clock=self.clock, context=self.context)

    def tearDown(self) -> None:
        self.orch.close()
        self.temp.cleanup()

    def spec(self, task_id: str, *, lane: str = "codex", deps=(), successors=(), feature="feature-a", **kwargs) -> TaskSpec:
        return TaskSpec(
            task_id=task_id, lane=lane, feature=feature, assignment_digest=digest({"assignment": task_id}),
            expected_branch=BRANCH, checkpoint_identity=f"cp-{task_id}", dependencies=tuple(deps), successors=tuple(successors), **kwargs,
        )

    def admit_and_finish(self, task_id: str, adapter=None, *, outcome="success", writer="writer"):
        adapter = adapter or CodexAdapter()
        self.orch.admit(task_id, writer)
        task = self.orch.task(task_id)
        return self.orch.submit_receipt(adapter.terminal_receipt(task, checkpoint=task["checkpoint_identity"], outcome=outcome))

    def test_complete_task_to_review_acceptance_and_successor(self):
        deploy = {"task_id": "deploy", "lane": "codex", "feature": "feature-a", "requires_acceptance": False}
        review = {"task_id": "review", "lane": "independent-review", "feature": "feature-a", "review_target": "work", "dependencies": ["work"]}
        work = self.spec("work", lane="codex", deps=("plan",), feature="feature-a", requires_acceptance=True, successors=(review, deploy))
        plan = self.spec("plan", lane="planning", successors=(work.__dict__,))
        self.orch.register(plan)
        self.assertTrue(self.orch.eligibility("plan")["eligible"])
        self.admit_and_finish("plan", PlanningAdapter())
        self.assertEqual(self.orch.task("work")["state"], "registered")
        self.admit_and_finish("work", CodexAdapter())
        self.assertFalse(self.orch.eligibility("deploy")["eligible"])
        self.assertTrue(self.orch.eligibility("review")["eligible"])
        self.orch.admit("review", "reviewer")
        review_task = self.orch.task("review")
        result = self.orch.submit_receipt(IndependentReviewAdapter().terminal_receipt(review_task, checkpoint=review_task["checkpoint_identity"], accepted_task_id="work"))
        self.assertEqual(result["accepted_task"], "work")
        self.assertTrue(self.orch.task("work")["accepted"])
        self.assertTrue(self.orch.eligibility("deploy")["eligible"])

    def test_durable_restart_exact_receipt_and_stale_rejection(self):
        self.orch.register(self.spec("restart"))
        self.orch.admit("restart", "writer")
        task = self.orch.task("restart")
        self.orch.close()
        reopened = Orchestrator(self.db, clock=self.clock, context=self.context)
        self.orch = reopened
        receipt = CodexAdapter().terminal_receipt(task, checkpoint="cp-restart")
        self.assertEqual(reopened.submit_receipt(receipt)["state"], "completed")
        self.assertEqual(reopened.task("restart")["state"], "completed")
        self.assertEqual(len(reopened.events()), 3)
        self.assertRaises(StaleReceipt, reopened.submit_receipt, {**receipt, "attempt": 99})

    def test_idempotent_admission_and_exclusive_writer_concurrency(self):
        self.orch.register(self.spec("exclusive", lane="codex"))
        self.assertFalse(self.orch.admit("exclusive", "same-writer")["idempotent"])
        self.assertTrue(self.orch.admit("exclusive", "same-writer")["idempotent"])
        self.assertRaises(AdmissionRejected, self.orch.admit, "exclusive", "other-writer")

        second = Orchestrator(self.db, clock=self.clock, context=self.context)
        self.orch.submit_receipt(CodexAdapter().terminal_receipt(self.orch.task("exclusive"), checkpoint="cp-exclusive"))
        self.orch.register(self.spec("concurrent", lane="codex"))
        barrier = threading.Barrier(2)
        results = []

        def attempt(token: str) -> None:
            contender = Orchestrator(self.db, clock=self.clock, context=self.context)
            barrier.wait()
            try:
                results.append((token, "admitted", contender.admit("concurrent", token)))
            except Exception as exc:  # expected for one contender
                results.append((token, type(exc).__name__, str(exc)))
            finally:
                contender.close()

        first_thread = threading.Thread(target=attempt, args=("a",))
        second_thread = threading.Thread(target=attempt, args=("b",))
        first_thread.start(); second_thread.start(); first_thread.join(); second_thread.join()
        self.assertEqual(sum(item[1] == "admitted" for item in results), 1)
        self.assertEqual(len(results), 2)
        second.close()

    def test_missing_callback_unknown_recovery_and_deduplicated_escalation(self):
        self.orch.register(self.spec("lost", max_recoveries=1))
        self.orch.admit("lost", "writer")
        self.clock.advance(31)
        self.assertEqual(self.orch.detect_missing_callbacks(), ["lost"])
        recovered = self.orch.recover_unknown("lost")
        self.assertEqual((recovered["state"], recovered["attempt"]), ("ready", 2))
        self.orch.admit("lost", "writer-2")
        stale = CodexAdapter().terminal_receipt({**self.orch.task("lost"), "attempt": 1}, checkpoint="cp-lost")
        self.assertRaises(StaleReceipt, self.orch.submit_receipt, stale)
        self.clock.advance(31)
        self.orch.detect_missing_callbacks()
        first = self.orch.recover_unknown("lost")
        second = self.orch.escalate("lost", "recovery-bound-exhausted")
        self.assertFalse(first["deduplicated"])
        self.assertTrue(second["deduplicated"])
        self.assertEqual(len([e for e in self.orch.events() if e["kind"] == "missing_callback"]), 2)

    def test_failure_isolation_and_global_controls(self):
        self.orch.register(self.spec("bad", feature="isolated-a"))
        self.orch.register(self.spec("good", feature="isolated-b"))
        self.orch.admit("bad", "a")
        bad = self.orch.task("bad")
        self.orch.submit_receipt(CodexAdapter().terminal_receipt(bad, checkpoint="cp-bad", outcome="failure", reason="synthetic failure"))
        self.assertEqual(self.orch.task("bad")["state"], "failed")
        self.assertTrue(self.orch.eligibility("good")["eligible"])
        mismatch = Orchestrator(self.db, clock=self.clock, context=ExecutionContext("different", "high", "standard-included", AUTH, BRANCH))
        mismatch.register(self.spec("blocked-model"))
        self.assertRaises(AdmissionRejected, mismatch.admit, "blocked-model", "x")
        mismatch.close()
        self.orch.set_control("good", paused=True)
        self.assertRaises(AdmissionRejected, self.orch.admit, "good", "good-writer")
        self.orch.set_control("good", paused=False, stop=True)
        self.assertRaises(AdmissionRejected, self.orch.admit, "good", "good-writer")

    def test_expiry_scope_and_receipt_identity_are_fail_closed(self):
        self.orch.register(self.spec("expires", expires_at=1010))
        self.clock.advance(10)
        self.assertRaises(AdmissionRejected, self.orch.admit, "expires", "writer")
        with self.assertRaises(AdmissionRejected):
            self.orch.register(self.spec("outside", scope="other/"))
        self.orch.register(self.spec("identity"))
        self.orch.admit("identity", "writer")
        bad = CodexAdapter().terminal_receipt(self.orch.task("identity"), checkpoint="wrong-checkpoint")
        self.assertRaises(StaleReceipt, self.orch.submit_receipt, bad)

    def test_contracts_are_synthetic_only_and_trace_is_append_only(self):
        adapters = [PlanningAdapter(), CodexAdapter(), WorkAdapter(), IndependentReviewAdapter()]
        self.assertEqual({adapter.contract.role for adapter in adapters}, {"planning", "codex", "work", "independent-review"})
        self.assertTrue(all(adapter.contract.describe()["synthetic"] and not adapter.contract.live for adapter in adapters))
        self.orch.register(self.spec("trace"))
        self.admit_and_finish("trace")
        events = self.orch.events()
        self.assertEqual([event["seq"] for event in events], list(range(1, len(events) + 1)))
        self.assertTrue(all(event["synthetic"] == 1 for event in events))


if __name__ == "__main__":
    unittest.main(verbosity=2)
