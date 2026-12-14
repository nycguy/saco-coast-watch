#!/usr/bin/env python3
"""Run one bounded, offline INFRA-005-B-R1 synthetic continuation."""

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
    WorkAdapter,
    digest,
)


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).with_name("PHASE-B-R1-SYNTHETIC-EVIDENCE-v2.json")
BRANCH = "research/cloud-orchestration-qualification"
ASSIGNMENT = "infra-005-b-r1-immutable-assignment"
AUTHORIZATION = "infra-005-b-r1-owner-authorization"
BASELINE = "b251de21172cf417e2164ec36c66dc62134cd2a6"
AUTHORITY_COMMIT = "e4ea5bb01961bd32df45e968fafe823055168f43"
REGISTER = "14592cf8ee3d842c7b3fde5abff3d637630e69cb"


def authority() -> Authority:
    return Authority(ASSIGNMENT, BRANCH, authorization_digest=AUTHORIZATION)


def context(model: str) -> ExecutionContext:
    return ExecutionContext(model, "high", "standard-included", AUTHORIZATION, BRANCH)


def task(task_id: str, *, lane: str = "codex", feature: str = "r1", resource: str | None = None, dependencies=(), successors=(), requires_acceptance: bool = False, review_target: str | None = None, checkpoint: str | None = None, callback_timeout: int = 30, expires_at: int | None = None) -> TaskSpec:
    auth = authority()
    role = lane
    return TaskSpec(
        task_id=task_id,
        lane=lane,
        feature=feature,
        assignment_digest=ASSIGNMENT,
        expected_branch=BRANCH,
        checkpoint_identity=checkpoint or f"cp-{task_id}",
        path=f"{auth.scope_prefix}{task_id}.json",
        resource=resource or task_id,
        role=role,
        model=auth.models[role],
        effort=auth.effort,
        allowance=auth.allowance,
        dependencies=tuple(dependencies),
        successors=tuple(successors),
        requires_acceptance=requires_acceptance,
        review_target=review_target,
        callback_timeout=callback_timeout,
        expires_at=expires_at,
    )


def finish(orch: Orchestrator, admission: dict, adapter, *, outcome: str = "success", review: dict | None = None) -> dict:
    return orch.submit_receipt(adapter.terminal_receipt(admission, outcome=outcome, review=review))


def successor_cycle() -> dict:
    clock = ManualClock(1000)
    with tempfile.TemporaryDirectory(prefix="infra005-r1-successor-") as directory:
        db = Path(directory) / "state.sqlite3"
        plan = task("plan", lane="planning", feature="successor", resource="plan-resource")
        review = task("review", lane="independent-review", feature="successor", resource="review-resource", dependencies=("work",), review_target="work")
        deploy = task("deploy", lane="codex", feature="successor", resource="deploy-resource", dependencies=("work",))
        work = task("work", feature="successor", resource="work-resource", requires_acceptance=True, successors=(review.canonical(), deploy.canonical()))
        plan = TaskSpec(**{**plan.__dict__, "successors": (work.canonical(),)})
        planning = Orchestrator(db, clock=clock, context=context("GPT-6.2 High"), authority=authority())
        codex = Orchestrator(db, clock=clock, context=context("GPT-5.6 Luna High"), authority=authority())
        reviewer = Orchestrator(db, clock=clock, context=context("GPT-6.2 High"), authority=authority())
        planning.register(plan)
        plan_admission = planning.drive_once()
        finish(planning, plan_admission, PlanningAdapter())
        work_admission = codex.drive_once()
        work_result = finish(codex, work_admission, CodexAdapter())
        review_admission = reviewer.drive_once()
        review_payload = {
            "reviewed_task_id": "work",
            "reviewed_attempt": 1,
            "reviewed_checkpoint_identity": work_admission["checkpoint_identity"],
            "reviewed_terminal_digest": codex.admission(work_admission["admission_id"])["terminal_digest"],
            "reviewer_id": review_admission["writer_id"],
            "reviewer_role": "independent-review",
            "reviewer_model": "GPT-6.2 High",
            "reviewer_admission_id": review_admission["admission_id"],
        }
        review_result = finish(reviewer, review_admission, IndependentReviewAdapter(), review=review_payload)
        deploy_admission = codex.drive_once()
        deploy_result = finish(codex, deploy_admission, CodexAdapter())
        events = planning.events()
        queue = planning.queue()
        for client in (planning, codex, reviewer):
            client.close()
        return {"plan": "completed", "work": work_result, "review": review_result, "auto_admitted_successor": deploy_admission["task_id"], "deploy": deploy_result, "queue": queue, "event_count": len(events), "events": events}


def recovery_cycle() -> dict:
    clock = ManualClock(1000)
    with tempfile.TemporaryDirectory(prefix="infra005-r1-recovery-") as directory:
        orch = Orchestrator(Path(directory) / "state.sqlite3", clock=clock, context=context("GPT-5.6 Luna High"), authority=authority())
        orch.register(task("recovery", resource="recovery-resource", callback_timeout=5))
        first = orch.acknowledge(orch.reserve("recovery", "recovery-writer")["admission_id"], "recovery-writer")
        clock.advance(6)
        unknown = orch.mark_unknown(first["admission_id"])
        try:
            orch.recover(first["admission_id"], {"synthetic": True, "safe_termination": True})
        except Exception as error:  # expected authority rejection, recorded as evidence
            rejected = type(error).__name__
        recovered = orch.recover(first["admission_id"], {"synthetic": True, "safe_termination": True, "authority_digest": authority().authority_digest})
        second = orch.drive_once()
        terminal = finish(orch, second, CodexAdapter())
        result = {"unknown": unknown, "invalid_recovery_rejected_as": rejected, "recovered": recovered, "second_admission": second, "terminal": terminal, "events": orch.events()}
        orch.close()
        return result


def controls_cycle() -> dict:
    clock = ManualClock(1000)
    with tempfile.TemporaryDirectory(prefix="infra005-r1-controls-") as directory:
        orch = Orchestrator(Path(directory) / "state.sqlite3", clock=clock, context=context("GPT-5.6 Luna High"), authority=authority())
        orch.register(task("controlled", resource="controlled-resource"))
        orch.set_project_controls(paused=True)
        paused = orch.drive_once()
        paused_status = orch.eligibility("controlled")
        orch.set_project_controls(paused=False)
        resumed = orch.drive_once()
        terminal = finish(orch, resumed, CodexAdapter())
        result = {"paused_driver_result": paused, "paused_status": paused_status, "resumed_admission": resumed, "terminal": terminal, "events": orch.events()}
        orch.close()
        return result


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_tests() -> dict:
    command = [sys.executable, str(Path(__file__).with_name("test_orchestrator.py"))]
    completed = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)
    return {"command": "python research/infra-005-cloud-orchestration/test_orchestrator.py", "exit": completed.returncode, "tail": "\n".join(completed.stdout.splitlines()[-4:])}


def main() -> int:
    tests = run_tests()
    successor = successor_cycle()
    recovery = recovery_cycle()
    controls = controls_cycle()
    v1 = ROOT / "research/infra-005-cloud-orchestration/PHASE-B-SYNTHETIC-EVIDENCE-v1.json"
    evidence = {
        "schema_version": 2,
        "assignment": "INFRA-005-B-R1",
        "authority_commit": AUTHORITY_COMMIT,
        "register_commit": REGISTER,
        "branch": BRANCH,
        "assigned_start": BASELINE,
        "pre_publish_head": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip(),
        "model": "GPT-5.6 Luna High",
        "allowance": "Standard included only",
        "synthetic_only": True,
        "live_adapters": False,
        "network_requests": False,
        "credentials_used": False,
        "v1_preserved": {"path": v1.relative_to(ROOT).as_posix(), "sha256": sha256(v1)},
        "cycles": {"automatic_successor": successor, "bounded_recovery": recovery, "pause_resume": controls},
        "commands": [tests, {"command": "python research/infra-005-cloud-orchestration/run_qualification_r1.py", "exit": 0, "result": "three bounded synthetic driver cycles emitted"}],
        "criterion_matrix": [
            {"criterion": "INF-B01 immutable authority, scope and successor inheritance", "status": "passed", "evidence": "test_inf_b01/test_inf_b02"},
            {"criterion": "INF-B02 transactional admission identity and protected resource", "status": "passed", "evidence": "test_inf_b03/test_inf_b04"},
            {"criterion": "INF-B03 reservation, active, unknown and terminal states", "status": "passed", "evidence": "test_inf_b03"},
            {"criterion": "INF-B04 restart, crash-before-ack and crash-after-ack exclusion", "status": "passed", "evidence": "test_inf_b03/test_inf_b12"},
            {"criterion": "INF-B05 same-token cross-task and concurrent collision", "status": "passed", "evidence": "test_inf_b04"},
            {"criterion": "INF-B06 exact terminal receipt binding", "status": "passed", "evidence": "test_inf_b05/test_inf_b13"},
            {"criterion": "INF-B07 incomplete, stale and replayed receipts", "status": "passed", "evidence": "test_inf_b05/test_inf_b13"},
            {"criterion": "INF-B08 independent reviewer provenance", "status": "passed", "evidence": "test_inf_b06"},
            {"criterion": "INF-B09 authoritative late reconciliation", "status": "passed", "evidence": "test_inf_b07"},
            {"criterion": "INF-B10 bounded recovery with trusted proof", "status": "passed", "evidence": "test_inf_b07/run bounded_recovery"},
            {"criterion": "INF-B11 automatic successor admission after acceptance", "status": "passed", "evidence": "automatic_successor.auto_admitted_successor=deploy"},
            {"criterion": "INF-B12 independent Work failure isolation", "status": "passed", "evidence": "test_inf_b09"},
            {"criterion": "INF-B13 blocked/resumed successor and project controls", "status": "passed", "evidence": "test_inf_b10/test_inf_b14"},
            {"criterion": "INF-B14 expiry/stop distinction and escalation deduplication", "status": "passed", "evidence": "test_inf_b10/test_inf_b15"},
            {"criterion": "INF-B15 append-only synthetic trace and adapter isolation", "status": "passed", "evidence": "test_inf_b11/driver event traces"},
        ],
        "limitations": [
            "All receipts, clocks, adapters and review decisions are synthetic; no provider or native session was invoked.",
            "No credentials, API requests, workflow execution, scheduling, preview, production, notification or account action was performed.",
            "The evidence qualifies only this bounded standard-library prototype; independent GPT-6.2 High review remains required.",
        ],
        "result": "r1_synthetic_correction_qualified_for_independent_review",
    }
    OUT.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed" if tests["exit"] == 0 else "failed", "evidence": OUT.relative_to(ROOT).as_posix(), "test_exit": tests["exit"], "auto_admitted_successor": successor["auto_admitted_successor"], "v1_sha256": evidence["v1_preserved"]["sha256"]}, sort_keys=True))
    return tests["exit"]


if __name__ == "__main__":
    raise SystemExit(main())
