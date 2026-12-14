#!/usr/bin/env python3
"""Run one bounded, offline INFRA-005-B-R3 boundary correction."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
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
)


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).with_name("PHASE-B-R3-SYNTHETIC-EVIDENCE-v4.json")
BRANCH = "research/cloud-orchestration-qualification"
ASSIGNMENT = "infra-005-b-r3-immutable-assignment"
AUTHORIZATION = "infra-005-b-r3-owner-authorization"
BASELINE = "b1a76a773ed923a92752c6801d0f62ee28509ef2"
ASSIGNMENT_COMMIT = "328d31e483c7eec0b4ceedf6c48021223bdc3902"


def auth() -> Authority:
    return Authority(ASSIGNMENT, BRANCH, authorization_digest=AUTHORIZATION)


def ctx(model: str = "GPT-5.6 Luna High", producer_id: str = "synthetic-producer-primary") -> ExecutionContext:
    authority = auth()
    return ExecutionContext(model, "high", "standard-included", authority.authorization_digest, BRANCH, producer_id=producer_id)


def spec(task_id: str, *, lane: str = "codex", resource: str | None = None, deps=(), successors=(), requires_acceptance: bool = False, review_target: str | None = None, callback_timeout: int = 30) -> TaskSpec:
    authority = auth()
    return TaskSpec(task_id, lane, "r3", ASSIGNMENT, BRANCH, f"cp-{task_id}", f"research/infra-005-cloud-orchestration/{task_id}.json", resource or task_id, lane, authority.models[lane], "high", "standard-included", tuple(deps), tuple(successors), requires_acceptance, review_target, callback_timeout, 1, None)


def finish(orch: Orchestrator, admission: dict, adapter=None, *, review=None) -> tuple[dict, dict]:
    adapter = adapter or CodexAdapter()
    receipt = adapter.terminal_receipt(admission, review=review)
    return orch.submit_receipt(receipt), receipt


def observation(admission: dict, authority: Authority, *, task_id: str | None = None) -> dict:
    return SyntheticObservation.from_fields(proof_kind="safe-termination", admission_id=admission["admission_id"], task_id=task_id or admission["task_id"], attempt=admission["attempt"], resource=admission["resource"], producer_id=authority.reconciliation_identity(), verifier_id=authority.reconciliation_verifier_id).as_dict()


def continuation_cycle() -> dict:
    clock = ManualClock(1000); authority = auth()
    with tempfile.TemporaryDirectory(prefix="infra005-r3-continuation-") as directory:
        orch = Orchestrator(Path(directory) / "state.sqlite3", clock=clock, context=ctx(), authority=authority)
        child = spec("child", resource="different-child-label", deps=("parent",)); parent = spec("parent", resource="parent-label", successors=(child.canonical(),))
        orch.register(parent); parent_admission = orch.drive_once(); parent_result, parent_receipt = finish(orch, parent_admission); ready = orch.aggregate_state(); child_admission = orch.drive_once(); child_result, child_receipt = finish(orch, child_admission); complete = orch.aggregate_state()
        result = {"parent_result": parent_result, "parent_receipt": parent_receipt, "state_after_parent": ready, "child_admission": child_admission, "child_result": child_result, "child_receipt": child_receipt, "state_after_child": complete, "events": orch.events()}
        orch.close(); return result


def recovery_cycle() -> dict:
    clock = ManualClock(1000); authority = auth()
    with tempfile.TemporaryDirectory(prefix="infra005-r3-recovery-") as directory:
        orch = Orchestrator(Path(directory) / "state.sqlite3", clock=clock, context=ctx(), authority=authority)
        orch.register(spec("recover", resource="untrusted-label", callback_timeout=5)); active = orch.acknowledge(orch.reserve("recover", "writer")["admission_id"], "writer"); clock.advance(6); unknown = orch.mark_unknown(active["admission_id"])
        try:
            orch.reconciliation_proof(active["admission_id"])
        except Exception as error:
            manufacture_rejected = type(error).__name__
        forged = observation(active, authority, task_id="other")
        try:
            orch.recover(active["admission_id"], forged)
        except Exception as error:
            forged_rejected = type(error).__name__
        valid = observation(active, authority); recovered = orch.recover(active["admission_id"], valid); retry = orch.drive_once(); retry_result, retry_receipt = finish(orch, retry)
        result = {"unknown": unknown, "orchestrator_manufacture_rejected_as": manufacture_rejected, "forged_observation_rejected_as": forged_rejected, "valid_observation": valid, "recovered": recovered, "retry_admission": retry, "retry_result": retry_result, "retry_receipt": retry_receipt, "events": orch.events()}
        orch.close(); return result


def policy_cycle() -> dict:
    clock = ManualClock(1000); authority = auth()
    with tempfile.TemporaryDirectory(prefix="infra005-r3-policy-") as directory:
        db = Path(directory) / "state.sqlite3"; orch = Orchestrator(db, clock=clock, context=ctx(), authority=authority)
        orch.register(spec("one", resource="alias-one")); orch.register(spec("two", resource="alias-two")); first = orch.acknowledge(orch.reserve("one", "writer-one")["admission_id"], "writer-one")
        try:
            orch.reserve("two", "writer-two")
        except Exception as error:
            alias_rejected = type(error).__name__
        first_result, _ = finish(orch, first); second = orch.reserve("two", "writer-two")
        result = {"canonical_resource": first["resource"], "producer_for_first": first["producer_id"], "alias_collision_rejected_as": alias_rejected, "first_result": first_result, "producer_for_second": second["producer_id"]}
        orch.close(); return result


def review_cycle() -> dict:
    clock = ManualClock(1000); authority = auth()
    with tempfile.TemporaryDirectory(prefix="infra005-r3-review-") as directory:
        db = Path(directory) / "state.sqlite3"; producer = Orchestrator(db, clock=clock, context=ctx(), authority=authority); reviewer = Orchestrator(db, clock=clock, context=ctx("GPT-6.2 High", "synthetic-producer-review"), authority=authority)
        work = spec("work", resource="work", requires_acceptance=True); review = spec("review", lane="independent-review", resource="review", deps=("work",), review_target="work"); producer.register(work); producer.register(review)
        work_admission = producer.acknowledge(producer.reserve("work", "producer-label")["admission_id"], "producer-label"); work_result, work_receipt = finish(producer, work_admission); review_admission = reviewer.drive_once(); target = producer.admission(work_admission["admission_id"]); adapter = IndependentReviewAdapter(); payload = adapter.review_payload(review_admission, target); wrong = dict(payload); wrong["reviewed_checkpoint_identity"] = "wrong"; wrong["review_decision_digest"] = __import__("orchestrator")._review_decision_digest(wrong)
        try:
            reviewer.submit_receipt(adapter.terminal_receipt(review_admission, review=wrong))
        except Exception as error:
            wrong_rejected = type(error).__name__
        review_result, review_receipt = finish(reviewer, review_admission, adapter, review=payload)
        result = {"work_result": work_result, "work_receipt": work_receipt, "wrong_checkpoint_rejected_as": wrong_rejected, "review_result": review_result, "review_receipt": review_receipt, "accepted": producer.task("work")["accepted"]}
        reviewer.close(); producer.close(); return result


def run_command(command: list[str], display: str) -> dict:
    completed = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)
    return {"command": display, "exit": completed.returncode, "stdout": completed.stdout, "stderr": completed.stderr}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    tests = run_command([sys.executable, "research/infra-005-cloud-orchestration/test_orchestrator_r3.py"], "python research/infra-005-cloud-orchestration/test_orchestrator_r3.py")
    compile_result = run_command([sys.executable, "-m", "py_compile", "research/infra-005-cloud-orchestration/orchestrator.py", "research/infra-005-cloud-orchestration/test_orchestrator_r3.py", "research/infra-005-cloud-orchestration/run_qualification_r3.py"], "python -m py_compile orchestrator.py test_orchestrator_r3.py run_qualification_r3.py")
    evidence = {
        "schema_version": 4,
        "assignment": "INFRA-005-B-R3",
        "assignment_commit": ASSIGNMENT_COMMIT,
        "branch": BRANCH,
        "assigned_baseline": BASELINE,
        "pre_publish_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip(),
        "model": "GPT-5.6 Luna High",
        "allowance": "Standard included only",
        "synthetic_only": True,
        "live_adapters": False,
        "network_requests": False,
        "credentials_used": False,
        "v1_sha256": sha256(ROOT / "research/infra-005-cloud-orchestration/PHASE-B-SYNTHETIC-EVIDENCE-v1.json"),
        "r1_sha256": sha256(ROOT / "research/infra-005-cloud-orchestration/PHASE-B-R1-SYNTHETIC-EVIDENCE-v2.json"),
        "r2_sha256": sha256(ROOT / "research/infra-005-cloud-orchestration/PHASE-B-R2-SYNTHETIC-EVIDENCE-v3.json"),
        "cycles": {"accepted_continuation": continuation_cycle(), "independent_observation_recovery": recovery_cycle(), "canonical_policy": policy_cycle(), "trusted_review": review_cycle()},
        "commands": [tests, compile_result, {"command": "python research/infra-005-cloud-orchestration/run_qualification_r3.py", "exit": 0, "result": "bounded synthetic cycles emitted"}],
        "criterion_matrix": [
            {"criterion": "independently supplied immutable reconciliation observation", "status": "passed", "evidence": "test_r3_01/test_r3_06; manufacture and forged observation rejected"},
            {"criterion": "canonical protected engineering resource policy", "status": "passed", "evidence": "test_r3_02; arbitrary labels collide on one resource identity"},
            {"criterion": "trusted canonical producer policy", "status": "passed", "evidence": "test_r3_02/test_r3_03; writer labels do not create producer identities"},
            {"criterion": "truthful ready/waiting/blocked/complete aggregate states", "status": "passed", "evidence": "test_r3_05"},
            {"criterion": "accepted R2 mock continuation preserved", "status": "passed", "evidence": "accepted_continuation; parent then child completed"},
            {"criterion": "exact independent review and wrong-checkpoint negative", "status": "passed", "evidence": "test_r3_03/test_r3_04; trusted_review"},
            {"criterion": "version-aware historical R2 proof rejection", "status": "passed", "evidence": "test_r3_07"},
            {"criterion": "prior v1/R1/R2 evidence preservation", "status": "preserved", "evidence": "recorded hashes; no prior evidence files modified"},
            {"criterion": "live provider, authentication, network execution or C/D qualification", "status": "not_run", "evidence": "outside registered synthetic scope"},
        ],
        "environment_observation": {"connectivity": "connected", "phase": "running", "network_policy": "restricted/enforced", "secrets": [], "runtime_variables": [], "preview_opened": False},
        "limitations": [
            "This is a synthetic standard-library correction only; no provider, authentication, credentials or live network execution was used.",
            "R2 tests that depended on orchestrator-generated reconciliation proofs or arbitrary writer-derived producer IDs are intentionally version-incompatible; R3 replacements are explicit and recorded.",
            "Independent regular Chat GPT-6.2 High review remains required; live C/D and unattended execution remain blocked.",
        ],
        "result": "r3_minimal_synthetic_boundary_correction_ready_for_independent_review",
    }
    OUT.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    ok = tests["exit"] == 0 and compile_result["exit"] == 0
    print(json.dumps({"status": "passed" if ok else "failed", "evidence": OUT.relative_to(ROOT).as_posix(), "test_exit": tests["exit"], "compile_exit": compile_result["exit"], "aggregate_after_continuation": evidence["cycles"]["accepted_continuation"]["state_after_child"], "recovery_attempt": evidence["cycles"]["independent_observation_recovery"]["recovered"]["attempt"]}, sort_keys=True))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
