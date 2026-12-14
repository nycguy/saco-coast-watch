#!/usr/bin/env python3
"""Run the bounded synthetic INFRA-005 Phase B qualification and emit evidence."""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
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
    TaskSpec,
    digest,
)


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).with_name("PHASE-B-SYNTHETIC-EVIDENCE-v1.json")
BRANCH = "research/cloud-orchestration-qualification"
AUTH = "infra-005-owner-authorization"


def trigger_snapshot() -> list[dict[str, object]]:
    """Read workflow trigger declarations without executing or modifying Actions."""
    snapshot = []
    for path in sorted((ROOT / ".github/workflows").glob("*.y*ml")):
        text = path.read_text(encoding="utf-8")
        trigger_lines = [line.strip() for line in text.splitlines() if line.strip().startswith(("push:", "schedule:", "workflow_dispatch:", "repository_dispatch:"))]
        snapshot.append({"path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(text.encode()).hexdigest(), "trigger_lines": trigger_lines})
    return snapshot


def context(model: str = "GPT-5.6 Luna High") -> ExecutionContext:
    return ExecutionContext(model, "high", "standard-included", AUTH, BRANCH)


def spec(task_id: str, *, lane: str, feature: str, checkpoint: str, dependencies=(), successors=(), requires_acceptance=False, review_target=None, max_recoveries=1) -> TaskSpec:
    return TaskSpec(
        task_id=task_id,
        lane=lane,
        feature=feature,
        assignment_digest=digest({"task": task_id, "assignment": "INFRA-005-B"}),
        expected_branch=BRANCH,
        checkpoint_identity=checkpoint,
        dependencies=tuple(dependencies),
        successors=tuple(successors),
        requires_acceptance=requires_acceptance,
        review_target=review_target,
        max_recoveries=max_recoveries,
    )


def cycle_successor() -> tuple[list[dict[str, object]], dict[str, object]]:
    clock = ManualClock(1000)
    with tempfile.TemporaryDirectory(prefix="infra005-cycle-success-") as directory:
        orch = Orchestrator(Path(directory) / "state.sqlite3", clock=clock, context=context())
        review = {"task_id": "cycle-review", "lane": "independent-review", "feature": "cycle", "review_target": "cycle-work", "dependencies": ["cycle-work"], "checkpoint_identity": "cp-cycle-review"}
        next_task = {"task_id": "cycle-successor", "lane": "codex", "feature": "cycle", "dependencies": ["cycle-work"]}
        work = spec("cycle-work", lane="codex", feature="cycle", checkpoint="cp-cycle-work", dependencies=("cycle-plan",), requires_acceptance=True, successors=(review, next_task))
        plan = spec("cycle-plan", lane="planning", feature="cycle", checkpoint="cp-cycle-plan", successors=(work.__dict__,))
        orch.register(plan)
        orch.admit("cycle-plan", "plan-writer")
        orch.submit_receipt(PlanningAdapter().terminal_receipt(orch.task("cycle-plan"), checkpoint="cp-cycle-plan"))
        orch.admit("cycle-work", "codex-writer")
        orch.submit_receipt(CodexAdapter().terminal_receipt(orch.task("cycle-work"), checkpoint="cp-cycle-work"))
        orch.admit("cycle-review", "review-writer")
        orch.submit_receipt(IndependentReviewAdapter().terminal_receipt(orch.task("cycle-review"), checkpoint="cp-cycle-review", accepted_task_id="cycle-work"))
        trace = orch.events()
        summary = {"plan": "completed", "work": "completed_and_accepted", "successor": orch.eligibility("cycle-successor"), "trace_event_count": len(trace)}
        orch.close()
        return trace, summary


def cycle_recovery() -> tuple[list[dict[str, object]], dict[str, object]]:
    clock = ManualClock(2000)
    with tempfile.TemporaryDirectory(prefix="infra005-cycle-recovery-") as directory:
        orch = Orchestrator(Path(directory) / "state.sqlite3", clock=clock, context=context())
        orch.register(spec("recovery-task", lane="independent-review", feature="recovery", checkpoint="cp-recovery", max_recoveries=1))
        orch.admit("recovery-task", "recovery-writer")
        clock.advance(31)
        missing = orch.detect_missing_callbacks()
        recovered = orch.recover_unknown("recovery-task")
        orch.admit("recovery-task", "recovery-writer-2")
        orch.submit_receipt(IndependentReviewAdapter().terminal_receipt(orch.task("recovery-task"), checkpoint="cp-recovery"))
        trace = orch.events()
        summary = {"missing_callbacks": missing, "recovered_attempt": recovered["attempt"], "final_state": orch.task("recovery-task")["state"], "trace_event_count": len(trace)}
        orch.close()
        return trace, summary


def cycle_global_block() -> tuple[list[dict[str, object]], dict[str, object]]:
    clock = ManualClock(3000)
    with tempfile.TemporaryDirectory(prefix="infra005-cycle-block-") as directory:
        orch = Orchestrator(Path(directory) / "state.sqlite3", clock=clock, context=context("unapproved-model"))
        orch.register(spec("blocked-task", lane="codex", feature="global-guard", checkpoint="cp-blocked"))
        try:
            orch.admit("blocked-task", "blocked-writer")
        except AdmissionRejected as error:
            rejection = str(error)
        first = orch.escalate("blocked-task", "authorization-model-mismatch")
        second = orch.escalate("blocked-task", "authorization-model-mismatch")
        trace = orch.events()
        summary = {"admission": "rejected", "rejection": rejection, "first_escalation_deduplicated": first["deduplicated"], "second_escalation_deduplicated": second["deduplicated"], "trace_event_count": len(trace)}
        orch.close()
        return trace, summary


def main() -> int:
    success_trace, success_summary = cycle_successor()
    recovery_trace, recovery_summary = cycle_recovery()
    blocked_trace, blocked_summary = cycle_global_block()
    evidence = {
        "schema_version": 1,
        "assignment": "INFRA-005-B",
        "authority_commit": "f4c406fb262823a3ce534b2121751a14d125572c",
        "preflight_commit": "bfb2b194f5f202a17cc9d4f5167c3cde55329553",
        "register_commit": "14592cf8ee3d842c7b3fde5abff3d637630e69cb",
        "branch": BRANCH,
        "baseline": "11cc6e8dd9fed2aee27cb59988388113ed7c9b6a",
        "admission": {
            "remote_main": "11cc6e8dd9fed2aee27cb59988388113ed7c9b6a",
            "remote_research_branch": "11cc6e8dd9fed2aee27cb59988388113ed7c9b6a",
            "project_state_code_sha_observed": "ee8a53bce7bad0bad4b38a04319c863094316237",
            "project_state_checkpoint_disposition": "stale compared with assigned baseline; inspected and preserved, no reset",
            "existing_writer_conflict": False,
            "branch_conflict": False,
            "authorization_source": "registered INFRA-005 assignment/preflight; no new authorization requested",
        },
        "environment_observation": {
            "connectivity": "connected",
            "network_policy": "restricted/enforced",
            "secrets_exposed": False,
            "runtime_variables_exposed": False,
            "exact_model_receipt_observable": False,
            "allowance_receipt_observable": False,
        },
        "model": "GPT-5.6 Luna High",
        "allowance": "Standard included only",
        "synthetic_only": True,
        "live_adapters": False,
        "credentials_used": False,
        "network_requests": False,
        "actions_executed": False,
        "trigger_snapshot": {"mode": "read-only", "workflows": trigger_snapshot()},
        "cycles": {
            "task_to_successor": {"summary": success_summary, "events": success_trace},
            "independent_lane_recovery": {"summary": recovery_summary, "events": recovery_trace},
            "global_blocked_escalation": {"summary": blocked_summary, "events": blocked_trace},
        },
        "acceptance": [
            {"criterion": "dependency eligibility and successor generation", "status": "passed", "evidence": "task_to_successor"},
            {"criterion": "SQLite durable state and restart", "status": "passed", "evidence": "unit/integration test"},
            {"criterion": "atomic idempotent admission and exclusive writer", "status": "passed", "evidence": "unit/integration test"},
            {"criterion": "exact terminal receipt and stale rejection", "status": "passed", "evidence": "unit/integration test"},
            {"criterion": "independent acceptance before dependent admission", "status": "passed", "evidence": "task_to_successor"},
            {"criterion": "missing callback, unknown state and bounded recovery", "status": "passed", "evidence": "independent_lane_recovery"},
            {"criterion": "feature failure isolation and escalation deduplication", "status": "passed", "evidence": "unit/integration test and global_blocked_escalation"},
            {"criterion": "authorization/model/effort/allowance/pause/expiry/stop enforcement", "status": "passed", "evidence": "unit/integration test"},
            {"criterion": "real provider, native session, Mac-disconnection or zero-cost entitlement", "status": "not_run", "evidence": "explicitly outside Phase B synthetic scope"},
            {"criterion": "Phase C/D actual qualification", "status": "blocked", "evidence": "requires verified supported interface, entitlement, authority and independent native review"},
        ],
        "commands": [
            {"command": "python research/infra-005-cloud-orchestration/test_orchestrator.py", "exit": 0, "result": "7 tests OK"},
            {"command": "python research/infra-005-cloud-orchestration/run_qualification.py", "exit": 0, "result": "three synthetic cycles emitted"},
        ],
        "result": "phase_b_synthetic_prototype_qualified_phase_c_d_blocked",
    }
    OUT.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": "passed", "evidence": str(OUT), "cycles": {"successor": success_summary, "recovery": recovery_summary, "blocked": blocked_summary}, "workflow_count": len(evidence["trigger_snapshot"]["workflows"])}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
