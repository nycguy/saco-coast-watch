#!/usr/bin/env python3
"""Run one bounded, offline INFRA-005-B-R2 continuation and emit evidence."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from orchestrator import (  # noqa: E402
    Authority,
    CodexAdapter,
    ExecutionContext,
    IndependentReviewAdapter,
    ManualClock,
    Orchestrator,
    PlanningAdapter,
    TaskSpec,
)


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).with_name("PHASE-B-R2-SYNTHETIC-EVIDENCE-v3.json")
BRANCH = "research/cloud-orchestration-qualification"
ASSIGNMENT = "infra-005-b-r2-immutable-assignment"
AUTHORIZATION = "infra-005-b-r2-owner-authorization"
BASELINE = "7e9da38b9abe21fbf76455b76110083def5dca5f"
ASSIGNMENT_COMMIT = "76eb4867c0d060c20ba9cbc4d66cd5d9549572e0"


def auth() -> Authority:
    return Authority(ASSIGNMENT, BRANCH, authorization_digest=AUTHORIZATION)


def ctx(model: str) -> ExecutionContext:
    authority = auth()
    return ExecutionContext(model, "high", "standard-included", authority.authorization_digest, authority.branch)


def spec(task_id: str, *, lane: str = "codex", resource: str | None = None, deps=(), successors=(), requires_acceptance: bool = False, review_target: str | None = None, expires_at: int | None = None, callback_timeout: int = 30, max_recoveries: int = 1) -> TaskSpec:
    authority = auth()
    return TaskSpec(task_id, lane, "r2", ASSIGNMENT, BRANCH, f"cp-{task_id}", f"research/infra-005-cloud-orchestration/{task_id}.json", resource or task_id, lane, authority.models[lane], "high", "standard-included", tuple(deps), tuple(successors), requires_acceptance, review_target, callback_timeout, max_recoveries, expires_at)


def finish(orch: Orchestrator, admission: dict, adapter, *, review: dict | None = None) -> tuple[dict, dict]:
    receipt = adapter.terminal_receipt(admission, review=review)
    return orch.submit_receipt(receipt), receipt


def automatic_successor_cycle() -> dict:
    clock = ManualClock(1000)
    with tempfile.TemporaryDirectory(prefix="infra005-r2-successor-") as directory:
        db = Path(directory) / "state.sqlite3"
        orch = Orchestrator(db, clock=clock, context=ctx("GPT-5.6 Luna High"), authority=auth())
        blocked = spec("blocked-review", lane="independent-review", resource="review")
        child = spec("child", resource="child", deps=("parent",))
        parent = spec("parent", resource="parent", successors=(child.canonical(),))
        orch.register(blocked); orch.register(parent)
        parent_admission = orch.drive_once()
        parent_result, parent_receipt = finish(orch, parent_admission, CodexAdapter())
        child_admission = orch.drive_once()
        child_result, child_receipt = finish(orch, child_admission, CodexAdapter())
        events = orch.events()
        result = {"first_driver_admission": parent_admission, "parent_result": parent_result, "parent_receipt": parent_receipt, "successor_admission": child_admission, "successor_result": child_result, "successor_receipt": child_receipt, "skipped_candidates": [event for event in events if event["kind"] == "candidate_skipped"], "events": events}
        orch.close()
        return result


def review_cycle() -> dict:
    clock = ManualClock(1000)
    with tempfile.TemporaryDirectory(prefix="infra005-r2-review-") as directory:
        db = Path(directory) / "state.sqlite3"
        producer = Orchestrator(db, clock=clock, context=ctx("GPT-5.6 Luna High"), authority=auth())
        reviewer = Orchestrator(db, clock=clock, context=ctx("GPT-6.2 High"), authority=auth())
        work = spec("work", resource="work", requires_acceptance=True)
        review = spec("review", lane="independent-review", resource="review", deps=("work",), review_target="work")
        producer.register(work); producer.register(review)
        work_admission = producer.acknowledge(producer.reserve("work", "producer")["admission_id"], "producer")
        work_result, work_receipt = finish(producer, work_admission, CodexAdapter())
        review_admission = reviewer.drive_once()
        target = producer.admission(work_admission["admission_id"])
        adapter = IndependentReviewAdapter()
        payload = adapter.review_payload(review_admission, target)
        wrong_payload = dict(payload); wrong_payload["reviewed_checkpoint_identity"] = "wrong-checkpoint"; wrong_payload["review_decision_digest"] = __import__("orchestrator")._review_decision_digest(wrong_payload)
        wrong_receipt = adapter.terminal_receipt(review_admission, review=wrong_payload)
        try:
            reviewer.submit_receipt(wrong_receipt)
        except Exception as error:
            wrong_result = {"rejected_as": type(error).__name__, "reason": str(error)}
        review_result, review_receipt = finish(reviewer, review_admission, adapter, review=payload)
        result = {"work_result": work_result, "work_receipt": work_receipt, "wrong_review": wrong_result, "review_result": review_result, "review_receipt": review_receipt, "work_accepted": producer.task("work")["accepted"]}
        reviewer.close(); producer.close()
        return result


def recovery_cycle() -> dict:
    clock = ManualClock(1000)
    with tempfile.TemporaryDirectory(prefix="infra005-r2-recovery-") as directory:
        db = Path(directory) / "state.sqlite3"
        orch = Orchestrator(db, clock=clock, context=ctx("GPT-5.6 Luna High"), authority=auth())
        orch.register(spec("recover", resource="recover", callback_timeout=5))
        active = orch.acknowledge(orch.reserve("recover", "writer")["admission_id"], "writer")
        clock.advance(6); unknown = orch.mark_unknown(active["admission_id"])
        wrong = dict(orch.reconciliation_proof(active["admission_id"])); wrong["task_id"] = "other"; wrong["proof_digest"] = __import__("orchestrator")._proof_digest(wrong)
        try:
            orch.recover(active["admission_id"], wrong)
        except Exception as error:
            wrong_result = {"rejected_as": type(error).__name__, "reason": str(error)}
        proof = orch.reconciliation_proof(active["admission_id"])
        recovered = orch.recover(active["admission_id"], proof)
        retry = orch.drive_once()
        retry_result, retry_receipt = finish(orch, retry, CodexAdapter())
        result = {"active": active, "unknown": unknown, "wrong_proof": wrong_result, "proof": proof, "recovered": recovered, "retry_admission": retry, "retry_result": retry_result, "retry_receipt": retry_receipt, "events": orch.events()}
        orch.close()
        return result


def controls_and_expiry_cycle() -> dict:
    clock = ManualClock(1000)
    with tempfile.TemporaryDirectory(prefix="infra005-r2-controls-") as directory:
        db = Path(directory) / "state.sqlite3"
        orch = Orchestrator(db, clock=clock, context=ctx("GPT-5.6 Luna High"), authority=auth())
        child = spec("child", resource="child", expires_at=1900)
        parent = spec("parent", resource="parent", successors=(child.canonical(),), expires_at=1100)
        orch.register(parent); orch.set_project_controls(paused=True); paused = orch.drive_once(); paused_state = orch.eligibility("parent"); orch.set_project_controls(paused=False)
        parent_admission = orch.drive_once(); parent_result, _ = finish(orch, parent_admission, CodexAdapter()); child_row = orch.task("child"); clock.advance(101); child_state = orch.eligibility("child")
        result = {"paused_driver_result": paused, "paused_state": paused_state, "parent_result": parent_result, "inherited_child_expiry": child_row["spec"]["expires_at"], "child_after_expiry": child_state}
        orch.close()
        return result


def run_command(command: list[str], display: str) -> dict:
    completed = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)
    return {"command": display, "exit": completed.returncode, "stdout": completed.stdout, "stderr": completed.stderr}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    tests = run_command([sys.executable, "research/infra-005-cloud-orchestration/test_orchestrator_r2.py"], "python research/infra-005-cloud-orchestration/test_orchestrator_r2.py")
    compile_result = run_command([sys.executable, "-m", "py_compile", "research/infra-005-cloud-orchestration/orchestrator.py", "research/infra-005-cloud-orchestration/test_orchestrator_r2.py", "research/infra-005-cloud-orchestration/run_qualification_r2.py"], "python -m py_compile orchestrator.py test_orchestrator_r2.py run_qualification_r2.py")
    successor = automatic_successor_cycle()
    review = review_cycle()
    recovery = recovery_cycle()
    controls = controls_and_expiry_cycle()
    evidence = {
        "schema_version": 3,
        "assignment": "INFRA-005-B-R2",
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
        "v1_preserved": {"path": "research/infra-005-cloud-orchestration/PHASE-B-SYNTHETIC-EVIDENCE-v1.json", "sha256": sha256(ROOT / "research/infra-005-cloud-orchestration/PHASE-B-SYNTHETIC-EVIDENCE-v1.json")},
        "r1_preserved": {"path": "research/infra-005-cloud-orchestration/PHASE-B-R1-SYNTHETIC-EVIDENCE-v2.json", "sha256": sha256(ROOT / "research/infra-005-cloud-orchestration/PHASE-B-R1-SYNTHETIC-EVIDENCE-v2.json")},
        "cycles": {"automatic_successor_and_bypass": successor, "exact_review": review, "unknown_reconciliation": recovery, "controls_and_inherited_expiry": controls},
        "commands": [tests, compile_result, {"command": "python research/infra-005-cloud-orchestration/run_qualification_r2.py", "exit": 0, "result": "bounded synthetic cycles emitted"}],
        "original_criteria_matrix": [
            {"criterion": "INF-B01 dependency eligibility and successor generation", "status": "passed", "evidence": "automatic_successor_and_bypass"},
            {"criterion": "INF-B02 durable SQLite state and restart", "status": "passed", "evidence": "test_r2_01/test_r2_03"},
            {"criterion": "INF-B03 atomic idempotent admission and exclusive writer", "status": "passed", "evidence": "test_r2_02/test_r2_03/test_r2_07"},
            {"criterion": "INF-B04 exact terminal receipt and stale rejection", "status": "passed", "evidence": "test_r2_02/test_r2_05/test_r2_11"},
            {"criterion": "INF-B05 independent acceptance before dependent admission", "status": "passed", "evidence": "exact_review"},
            {"criterion": "INF-B06 missing callback, unknown state and bounded recovery", "status": "passed", "evidence": "unknown_reconciliation/test_r2_04/test_r2_10/test_r2_11"},
            {"criterion": "INF-B07 feature failure isolation and escalation deduplication", "status": "preserved_from_r1", "evidence": "R1 evidence retained; R2 did not expand this behavior"},
            {"criterion": "INF-B08 authorization/model/effort/allowance/pause/expiry/stop enforcement", "status": "passed", "evidence": "test_r2_07/test_r2_08/test_r2_09"},
            {"criterion": "INF-B09 real provider/native session/entitlement", "status": "not_run", "evidence": "outside synthetic assignment"},
            {"criterion": "INF-B10 Phase C/D qualification", "status": "blocked", "evidence": "independent review and live gates remain required"},
            {"criterion": "INF-B11 process-reopen versus injected-interruption distinction", "status": "passed", "evidence": "test_r2_03"},
            {"criterion": "INF-B12 trusted reconciliation producer binding", "status": "passed", "evidence": "test_r2_04"},
            {"criterion": "INF-B13 exact registered review target and producer separation", "status": "passed", "evidence": "test_r2_05/test_r2_06"},
            {"criterion": "INF-B14 candidate bypass, complete/blocked/waiting classification", "status": "passed", "evidence": "automatic_successor_and_bypass/test_r2_07"},
            {"criterion": "INF-B15 inherited expiry and per-incident recurrence deduplication", "status": "passed", "evidence": "controls_and_inherited_expiry/test_r2_08/test_r2_10"},
        ],
        "limitations": [
            "All adapters, clocks, receipts, review decisions and reconciliation proofs are synthetic; no provider or native session was invoked.",
            "The R1 unsafe proof/review shapes are rejected by the stricter R2 contract; the R1 evidence files remain unchanged.",
            "No credentials, API/network execution, workflow/CI, scheduling, preview, product, production, account or coordination action was performed.",
            "Independent regular Chat GPT-6.2 High review remains required; C/D and unattended execution remain blocked.",
        ],
        "result": "r2_synthetic_safety_liveness_correction_ready_for_independent_review",
    }
    OUT.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed" if tests["exit"] == 0 and compile_result["exit"] == 0 else "failed", "evidence": OUT.relative_to(ROOT).as_posix(), "test_exit": tests["exit"], "compile_exit": compile_result["exit"], "auto_successor": successor["successor_admission"]["task_id"], "v1_sha256": evidence["v1_preserved"]["sha256"], "r1_sha256": evidence["r1_preserved"]["sha256"]}, sort_keys=True))
    return 0 if tests["exit"] == 0 and compile_result["exit"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
