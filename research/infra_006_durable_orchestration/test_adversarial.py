from __future__ import annotations

import json
import threading
from concurrent.futures import ThreadPoolExecutor

from .kernel import AdmissionBlocked, AdmissionUnknown, DurableKernel, KernelError
from .test_kernel import KernelFixture


class OriginalAdversarialMatrix(KernelFixture):
    """Independent reconstruction of the original 13-assertion matrix."""

    def test_01_expired_lane_is_not_reusable(self) -> None:
        first, second = self.add("first", "shared"), self.add("second", "shared")
        self.review(first); self.review(second)
        self.kernel.prepare_admission(first, owner="owner-a", lease_seconds=1)
        self.assertEqual(self.kernel.expire_leases(now="9999-01-01T00:00:00.000Z"), 1)
        with self.assertRaises(AdmissionBlocked):
            self.kernel.prepare_admission(second, owner="owner-b")

    def test_02_stale_owner_cannot_renew_detached_lease(self) -> None:
        task = self.add("stale", "shared"); self.review(task)
        self.kernel.prepare_admission(task, owner="owner-a", lease_seconds=1)
        with self.kernel._connection() as db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("UPDATE writer_lanes SET owner_task=NULL, lease_epoch=lease_epoch+1 WHERE lane='shared'")
        with self.assertRaises(AdmissionBlocked):
            self.kernel.renew_lease(task, owner="owner-a")

    def test_03_repeated_completion_has_one_budget_effect(self) -> None:
        task = self.add("complete", estimate=2); self.review(task); intent = self.kernel.prepare_admission(task, owner="owner")
        self.provider(task, intent, "provider-complete")
        self.kernel.complete(task, evidence_hash="sha256:one", actual_units=2, usage_receipt_id="usage-one")
        self.kernel.complete(task, evidence_hash="sha256:one", actual_units=2, usage_receipt_id="usage-one")
        self.assertEqual(self.kernel.audit()["budgets"][0]["consumed_units"], 2)
        with self.assertRaises(KernelError):
            self.kernel.complete(task, evidence_hash="sha256:other", actual_units=1, usage_receipt_id="usage-other")

    def test_04_direct_self_acceptance_is_rejected(self) -> None:
        task = self.add("self-accept"); self.review(task); intent = self.kernel.prepare_admission(task, owner="owner")
        self.provider(task, intent, "provider-self")
        with self.assertRaises(AdmissionBlocked):
            self.kernel.complete(task, evidence_hash="sha256:self", actual_units=1, independently_accepted=True)

    def _terminal_task(self, name: str):
        task = self.add(name); self.review(task); intent = self.kernel.prepare_admission(task, owner="owner")
        self.provider(task, intent, f"provider-{name}")
        self.kernel.complete(task, evidence_hash=f"sha256:{name}", actual_units=1)
        return task, intent

    def test_05_terminal_cannot_regress_to_admitted(self) -> None:
        task, intent = self._terminal_task("admitted")
        self.kernel.record_provider_admission(
            task, intent_id=intent, provider_receipt_id="provider-admitted", trusted_evidence=self.trust()
        )
        self.assertEqual(self.kernel.task(task)["status"], "terminal_evidence")

    def test_06_terminal_cannot_regress_to_scoped(self) -> None:
        task, _ = self._terminal_task("scoped")
        with self.assertRaises(AdmissionBlocked):
            self.kernel.mark_scoped(task, scope_digest=self.kernel.task(task)["scope_digest"])

    def test_07_terminal_cannot_regress_to_unknown(self) -> None:
        task, intent = self._terminal_task("unknown")
        with self.assertRaises(AdmissionBlocked):
            self.kernel.record_admission_unknown(task, intent_id=intent, reason="late")

    def test_08_missing_policy_and_opaque_review_are_rejected(self) -> None:
        with self.assertRaises(AdmissionBlocked):
            self.kernel.add_task(project="p", task_id="missing", scope_revision="", writer_lane="lane",
                                 baseline_commit="base", required_model="model", budget_name="included", estimate_units=1)
        task = self.add("opaque")
        with self.assertRaises(AdmissionBlocked):
            self.kernel.mark_review_cleared(task, review_receipt="arbitrary")

    def test_09_conflicting_duplicate_event_is_rejected(self) -> None:
        self.assertTrue(self.kernel.append_event("same", "one", {"value": 1}))
        self.assertFalse(self.kernel.append_event("same", "one", {"value": 1}))
        with self.assertRaises(KernelError):
            self.kernel.append_event("same", "one", {"value": 2})

    def test_10_free_form_audit_reasons_are_redacted(self) -> None:
        task = self.add("redaction"); self.review(task)
        self.kernel.set_control("paused", reason="SECRET-CONTROL-REASON")
        self.kernel.stop_lane("engineering", reason="SECRET-LANE-REASON")
        rendered = json.dumps(self.kernel.audit(), sort_keys=True)
        self.assertNotIn("SECRET-CONTROL-REASON", rendered)
        self.assertNotIn("SECRET-LANE-REASON", rendered)

    def test_11_concurrent_budget_reservation_has_one_winner(self) -> None:
        first, second = self.add("budget-a", "lane-a", estimate=20), self.add("budget-b", "lane-b", estimate=20)
        self.review(first); self.review(second)
        barrier = threading.Barrier(2)
        def attempt(task: str) -> str:
            barrier.wait()
            try:
                DurableKernel(self.db).prepare_admission(task, owner=task)
                return "won"
            except AdmissionBlocked:
                return "blocked"
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sorted(pool.map(attempt, (first, second))), ["blocked", "won"])

    def test_12_unknown_admission_is_not_eligible_without_authority(self) -> None:
        task = self.add("unknown-hold"); self.review(task); intent = self.kernel.prepare_admission(task, owner="owner")
        self.kernel.record_admission_unknown(task, intent_id=intent, reason="timeout")
        self.assertFalse(self.kernel.eligible(task))
        with self.assertRaises(AdmissionUnknown):
            self.kernel.reconcile_unknown(task, provider_receipt_id=None)

    def test_13_authoritative_non_admission_stays_held(self) -> None:
        task = self.add("non-admission"); self.review(task); intent = self.kernel.prepare_admission(task, owner="owner")
        self.kernel.record_admission_unknown(task, intent_id=intent, reason="timeout")
        self.assertEqual(
            self.kernel.reconcile_unknown(task, provider_receipt_id=None, authoritative_non_admission=True,
                                          trusted_evidence=self.trust()),
            "held",
        )
        self.assertEqual(self.kernel.task(task)["status"], "held")
        self.assertFalse(self.kernel.eligible(task))
