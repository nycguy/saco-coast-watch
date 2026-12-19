# INFRA-006-E1 offline integration preparation

Task: `INFRA-006-E1`
Assignment: `docs/coordination/INFRA-006-DURABLE-AGENT-HARNESS.md`
Coordination checkpoint: `471c0dbe7bb3771fe339af9c9a25d6408de7fb8b`
Status: **offline prototype PASS; E1 live/native gate remains HOLD**

## Scope and safety boundary

This is a host-independent, nonproduction preparation segment. It uses the
accepted D1 kernel exactly as published at
`73888f15d868539f1250cd857b9c3a44031ef6b6`, with implementation commit
`d9e65241df231f528cc4020f1ab13cd32aaa7380`. The D1 worktree was detached and
unchanged. The H1 corrective package at publication
`205e5534a1486c00bcfb38ecfcaeda76e219fad1` was treated as uncompiled and
unaccepted; it was not installed, imported, or relied on.

The prototype has no network client, credentials, GitHub issue mutation,
provider dispatch, Oracle, MacBook, Jarvis, host provisioning, production,
Worker/D1, workflow, or additional-spend path. All identities and receipts
are synthetic offline fixtures. No transition receives live E1 or F1 credit.

The available Codex execution seam was inspected read-only:

```text
codex app-server --help
  stdio:// is the default transport; daemon and proxy lifecycle commands exist.
codex exec --help
  non-interactive execution exposes resume/fork and JSON event output.
```

No app-server, `codex exec`, Symphony service, or provider session was
started. The fake provider deliberately uses the same bounded OS-process
stdin/stdout lifecycle shape, but is not presented as Codex or as external
attestation. This isolates the D1-to-execution boundary until H1 host and
native provider gates are independently accepted.

## Executable evidence

The prototype imports the actual D1 `DurableKernel` and calls these public
interfaces: `prepare_admission`, `record_provider_admission`,
`record_admission_unknown`, `recover_after_restart`, `reconcile_unknown`,
`mark_running`, `complete`, `independently_accept`, `task`, and `audit`.
The fake provider is a real child process using JSONL IPC and an atomically
replaced durable JSON journal. Its submission record binds task key, attempt,
scope digest and D1 intent ID; the controller verifies that correlation before
recording the receipt.

The exact scratch source is reproduced below. Set `SACOCAST_ACCEPTED_D1` to a
checkout of the accepted D1 commit, then run this file with Python 3.12+.

```python
#!/usr/bin/env python3
"""Host-independent E1 preparation against the accepted D1 kernel.

This file is scratch-only.  It imports the frozen D1 package from a detached
worktree and talks to a durable fake provider in a real subprocess over JSONL
stdin/stdout.  The provider is an offline fixture, never a network client.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from typing import Any


ACCEPTED_D1 = Path(os.environ.get("SACOCAST_ACCEPTED_D1", "/workspace/.e1-d1"))
sys.path.insert(0, str(ACCEPTED_D1))
from research.infra_006_durable_orchestration.kernel import (  # noqa: E402
    AdmissionBlocked,
    AdmissionUnknown,
    DurableKernel,
    KernelError,
)


BASELINE = "d9e65241df231f528cc4020f1ab13cd32aaa7380"
TRUST = {"fixture": "offline-e1", "verified_by": "offline-fixture-verifier"}


def offline_verifier(_purpose: str, evidence: dict[str, Any]) -> bool:
    """Synthetic fixture only; this is not provider or reviewer authority."""
    return evidence.get("fixture") == TRUST["fixture"] and evidence.get("verified_by") == TRUST["verified_by"]


def provider_main(journal_path: str) -> int:
    """Durable fake provider subprocess; protocol is one JSON request per line."""
    journal = Path(journal_path)
    if journal.exists():
        state = json.loads(journal.read_text(encoding="utf-8"))
    else:
        state = {"submissions": {}}
    for line in sys.stdin:
        request = json.loads(line)
        action = request["action"]
        key = request["idempotency_key"]
        if action == "submit":
            existing = state["submissions"].get(key)
            if existing is None:
                digest = hashlib.sha256(key.encode("utf-8")).hexdigest()[:20]
                existing = {
                    "provider_receipt_id": f"offline-provider:{digest}",
                    "task_key": request["task_key"],
                    "attempt": request["attempt"],
                    "scope_digest": request["scope_digest"],
                    "intent_id": request["intent_id"],
                    "accepted": True,
                }
                state["submissions"][key] = existing
                journal.with_suffix(".tmp").write_text(json.dumps(state, sort_keys=True), encoding="utf-8")
                journal.with_suffix(".tmp").replace(journal)
            print(json.dumps({"ok": True, "submission": existing}, sort_keys=True), flush=True)
        elif action == "lookup":
            print(json.dumps({"ok": True, "submission": state["submissions"].get(key)}, sort_keys=True), flush=True)
        else:
            print(json.dumps({"ok": False, "error": "unsupported action"}), flush=True)
    return 0


class FakeProvider:
    def __init__(self, journal: Path) -> None:
        self.journal = journal
        self.process = subprocess.Popen(
            [sys.executable, __file__, "provider", str(journal)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            bufsize=1,
        )

    def request(self, action: str, *, task_key: str, attempt: int, scope_digest: str, intent_id: str) -> dict[str, Any]:
        assert self.process.stdin is not None and self.process.stdout is not None
        self.process.stdin.write(json.dumps({
            "action": action,
            "idempotency_key": intent_id,
            "task_key": task_key,
            "attempt": attempt,
            "scope_digest": scope_digest,
            "intent_id": intent_id,
        }) + "\n")
        self.process.stdin.flush()
        return json.loads(self.process.stdout.readline())

    def close(self) -> None:
        if self.process.stdin:
            self.process.stdin.close()
        self.process.wait(timeout=5)


def expect(label: str, function: Any, exception: type[BaseException]) -> str:
    try:
        function()
    except exception:
        return label
    raise AssertionError(f"expected {exception.__name__}: {label}")


def task_setup(kernel: DurableKernel, name: str, lane: str, *, dependencies: tuple[str, ...] = ()) -> str:
    key = kernel.add_task(
        project="SacoCast",
        task_id=name,
        scope_revision="INFRA-006-E1-offline-v1",
        writer_lane=lane,
        baseline_commit=BASELINE,
        required_model="GPT-5.6 Luna",
        budget_name="offline-standard",
        estimate_units=1,
        dependencies=dependencies,
    )
    row = kernel.task(key)
    receipt = {
        "receipt_id": f"scope:{name}",
        "task_key": key,
        "scope_revision": row["scope_revision"],
        "scope_digest": row["scope_digest"],
        "baseline_commit": BASELINE,
        "reviewer_identity": "offline-independent-reviewer",
        "reviewer_model": "GPT-6.2",
        "observed_model": "unknown",
        "usage_tier": "standard-included",
        "review_commit": "offline-scope-fixture",
        "decision": "GO",
        "independent": True,
    }
    kernel.mark_review_cleared(key, review_receipt=receipt, trusted_evidence=TRUST)
    return key


def provider_evidence() -> dict[str, str]:
    return dict(TRUST)


def admit(kernel: DurableKernel, provider: FakeProvider, key: str, owner: str = "offline-controller") -> tuple[str, str]:
    intent = kernel.prepare_admission(key, owner=owner, lease_seconds=60)
    row = kernel.task(key)
    response = provider.request(
        "submit",
        task_key=key,
        attempt=row["attempt"],
        scope_digest=row["scope_digest"],
        intent_id=intent,
    )
    submission = response["submission"]
    assert submission["task_key"] == key and submission["intent_id"] == intent
    kernel.record_provider_admission(
        key,
        intent_id=intent,
        provider_receipt_id=submission["provider_receipt_id"],
        trusted_evidence=provider_evidence(),
    )
    return intent, submission["provider_receipt_id"]


def finish(kernel: DurableKernel, key: str, artifact: str, reviewer: str = "offline-independent-reviewer") -> None:
    intent = next(item["intent_id"] for item in kernel.audit()["intents"] if item["task_key"] == key)
    kernel.mark_running(key, intent_id=intent)
    kernel.complete(key, evidence_hash=artifact, actual_units=1, usage_receipt_id=f"usage:{key}")
    row = kernel.task(key)
    receipt = {
        "receipt_id": f"accept:{key}",
        "task_key": key,
        "attempt": row["attempt"],
        "scope_revision": row["scope_revision"],
        "scope_digest": row["scope_digest"],
        "baseline_commit": row["baseline_commit"],
        "artifact_hash": artifact,
        "reviewer_identity": reviewer,
        "reviewer_model": "GPT-6.2",
        "observed_model": "unknown",
        "usage_tier": "standard-included",
        "review_commit": "offline-result-fixture",
        "decision": "ACCEPT",
        "independent": True,
    }
    kernel.independently_accept(key, review_receipt=receipt, artifact_hash=artifact, trusted_evidence=TRUST)


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "provider":
        return provider_main(sys.argv[2])

    root = Path(tempfile.mkdtemp(prefix="sacocast-e1-"))
    try:
        database = root / "controller.sqlite3"
        provider_journal = root / "fake-provider.json"
        kernel = DurableKernel(database, trusted_verifier=offline_verifier)
        kernel.configure_budget("offline-standard", 40)
        provider = FakeProvider(provider_journal)
        checks: list[str] = []
        try:
            # Default-deny external verification boundary.
            deny_db = root / "default-deny.sqlite3"
            bare = DurableKernel(deny_db)
            bare.configure_budget("offline-standard", 2)
            bare_key = bare.add_task(
                project="SacoCast", task_id="default-deny", scope_revision="offline",
                writer_lane="deny-lane", baseline_commit=BASELINE, required_model="GPT-5.6 Luna",
                budget_name="offline-standard", estimate_units=1,
            )
            bare_row = bare.task(bare_key)
            deny_receipt = {
                "receipt_id": "scope:default-deny", "task_key": bare_key,
                "scope_revision": bare_row["scope_revision"], "scope_digest": bare_row["scope_digest"],
                "baseline_commit": BASELINE, "reviewer_identity": "offline-independent-reviewer",
                "reviewer_model": "GPT-6.2", "usage_tier": "standard-included",
                "review_commit": "offline-scope-fixture", "decision": "GO", "independent": True,
            }
            checks.append(expect("default-deny verifier", lambda: bare.mark_review_cleared(bare_key, review_receipt=deny_receipt), AdmissionBlocked))

            # Two independent writer lanes can progress without sharing a fence.
            lane_a = task_setup(kernel, "independent-a", "lane-a")
            lane_b = task_setup(kernel, "independent-b", "lane-b")
            admit(kernel, provider, lane_a, owner="lane-a-owner")
            admit(kernel, provider, lane_b, owner="lane-b-owner")
            assert kernel.task(lane_a)["lease_epoch"] == 1 and kernel.task(lane_b)["lease_epoch"] == 1
            checks.append("two independent lanes admitted with separate fences")
            finish(kernel, lane_a, "sha256:lane-a")
            finish(kernel, lane_b, "sha256:lane-b")

            # Crash after fake provider acceptance, before D1 receipt persistence.
            crash = task_setup(kernel, "crash-before-receipt", "crash-lane")
            intent = kernel.prepare_admission(crash, owner="crash-controller")
            crash_row = kernel.task(crash)
            response = provider.request("submit", task_key=crash, attempt=1, scope_digest=crash_row["scope_digest"], intent_id=intent)
            assert response["submission"]["accepted"] is True
            del kernel
            restarted = DurableKernel(database, trusted_verifier=offline_verifier)
            recovered = restarted.recover_after_restart()
            assert recovered["converted_intents"] == 1 and restarted.task(crash)["status"] == "admission_unknown"
            lookup = provider.request("lookup", task_key=crash, attempt=1, scope_digest=crash_row["scope_digest"], intent_id=intent)
            assert lookup["submission"]["provider_receipt_id"] == response["submission"]["provider_receipt_id"]
            assert restarted.reconcile_unknown(crash, provider_receipt_id=lookup["submission"]["provider_receipt_id"], trusted_evidence=TRUST) == "admitted"
            kernel = restarted
            finish(kernel, crash, "sha256:crash-recovered")
            checks.append("controller restart recovered fake-provider acceptance by durable lookup")

            # Callback loss: unknown remains unknown until authoritative lookup.
            loss = task_setup(kernel, "callback-loss", "loss-lane")
            admit(kernel, provider, loss)
            # Use a second task to exercise the actual unknown callback path.
            unknown = task_setup(kernel, "callback-loss-unknown", "unknown-lane")
            unknown_intent = kernel.prepare_admission(unknown, owner="offline-controller")
            unknown_row = kernel.task(unknown)
            provider.request("submit", task_key=unknown, attempt=1, scope_digest=unknown_row["scope_digest"], intent_id=unknown_intent)
            kernel.record_admission_unknown(unknown, intent_id=unknown_intent, reason="callback dropped")
            checks.append(expect("unknown stays quarantined without proof", lambda: kernel.reconcile_unknown(unknown, provider_receipt_id=None), AdmissionUnknown))
            lookup = provider.request("lookup", task_key=unknown, attempt=1, scope_digest=unknown_row["scope_digest"], intent_id=unknown_intent)
            assert kernel.reconcile_unknown(unknown, provider_receipt_id=lookup["submission"]["provider_receipt_id"], trusted_evidence=TRUST) == "admitted"
            finish(kernel, loss, "sha256:callback-loss")
            finish(kernel, unknown, "sha256:callback-loss-unknown")
            checks.append("callback loss required lookup-backed reconciliation")

            # Exact duplicate receipt is a no-op; conflicting receipt is rejected.
            duplicate = task_setup(kernel, "duplicate-receipt", "duplicate-lane")
            duplicate_intent, duplicate_receipt = admit(kernel, provider, duplicate)
            kernel.record_provider_admission(duplicate, intent_id=duplicate_intent, provider_receipt_id=duplicate_receipt, trusted_evidence=TRUST)
            checks.append(expect("conflicting provider receipt rejected", lambda: kernel.record_provider_admission(duplicate, intent_id=duplicate_intent, provider_receipt_id="offline-provider:conflict", trusted_evidence=TRUST), KernelError))
            finish(kernel, duplicate, "sha256:duplicate")

            # Late callback after expiry is stale; authoritative lookup may reconcile.
            stale = task_setup(kernel, "stale-fence", "stale-lane")
            stale_intent = kernel.prepare_admission(stale, owner="stale-owner", lease_seconds=1)
            stale_row = kernel.task(stale)
            stale_response = provider.request("submit", task_key=stale, attempt=1, scope_digest=stale_row["scope_digest"], intent_id=stale_intent)
            assert kernel.expire_leases(now="2999-01-01T00:00:00.000Z") == 1
            checks.append(expect("late callback rejected by stale fence", lambda: kernel.record_provider_admission(stale, intent_id=stale_intent, provider_receipt_id=stale_response["submission"]["provider_receipt_id"], trusted_evidence=TRUST), AdmissionBlocked))
            assert kernel.reconcile_unknown(stale, provider_receipt_id=stale_response["submission"]["provider_receipt_id"], trusted_evidence=TRUST) == "admitted"
            finish(kernel, stale, "sha256:stale-reconciled")

            # Pause/resume and stopped-lane control are admission gates.
            control = task_setup(kernel, "pause-resume", "control-lane")
            kernel.set_control("paused", reason="offline pause fixture")
            checks.append(expect("paused controller blocks admission", lambda: kernel.prepare_admission(control, owner="blocked"), AdmissionBlocked))
            kernel.set_control("running", reason="offline resume fixture")
            admit(kernel, provider, control)
            finish(kernel, control, "sha256:pause-resume")
            stopped = task_setup(kernel, "stopped-lane", "stopped-lane")
            kernel.stop_lane("stopped-lane", reason="offline stop fixture")
            checks.append(expect("stopped lane blocks admission", lambda: kernel.prepare_admission(stopped, owner="blocked"), AdmissionBlocked))
            kernel.reopen_lane("stopped-lane", reason="offline reopen fixture")
            assert kernel.task(stopped)["status"] == "held"
            checks.append("recovery remains explicitly blocked after stop; no blind retry")

            # Successor cannot pass before independent acceptance, then progresses.
            predecessor = task_setup(kernel, "predecessor", "successor-lane")
            successor = task_setup(kernel, "successor", "successor-next-lane", dependencies=(predecessor,))
            admit(kernel, provider, predecessor)
            kernel.mark_running(predecessor, intent_id=kernel.audit()["intents"][-1]["intent_id"])
            kernel.complete(predecessor, evidence_hash="sha256:predecessor", actual_units=1, usage_receipt_id="usage:predecessor")
            checks.append(expect("successor waits for independent acceptance", lambda: kernel.prepare_admission(successor, owner="successor"), AdmissionBlocked))
            pred_row = kernel.task(predecessor)
            kernel.independently_accept(predecessor, review_receipt={
                "receipt_id": "accept:predecessor", "task_key": predecessor, "attempt": pred_row["attempt"],
                "scope_revision": pred_row["scope_revision"], "scope_digest": pred_row["scope_digest"],
                "baseline_commit": pred_row["baseline_commit"], "artifact_hash": "sha256:predecessor",
                "reviewer_identity": "offline-independent-reviewer", "reviewer_model": "GPT-6.2",
                "observed_model": "unknown", "usage_tier": "standard-included", "review_commit": "offline-result-fixture",
                "decision": "ACCEPT", "independent": True,
            }, artifact_hash="sha256:predecessor", trusted_evidence=TRUST)
            successor_intent, _ = admit(kernel, provider, successor)
            assert successor_intent and successor != predecessor and kernel.task(successor)["status"] == "admitted"
            checks.append("independent acceptance released a distinct successor task")

            # Read-only projection is sanitized and retains correlation digests.
            projection = kernel.task(successor)
            audit = kernel.audit()
            assert projection["task_key"] == successor and all("provider_receipt_id" not in event for event in audit["events"])
            assert all("reason" not in event for event in audit["events"])
            checks.append("task/audit read-only projection preserves digests and redacts provider IDs/reasons")

            # Same assignment is not blindly retried: the existing attempt is fenced.
            checks.append(expect("same assignment cannot be admitted twice", lambda: kernel.prepare_admission(successor, owner="retry"), AdmissionBlocked))

            print(json.dumps({
                "status": "PASS",
                "offline_only": True,
                "accepted_d1": "73888f15d868539f1250cd857b9c3a44031ef6b6",
                "fake_provider_journal": str(provider_journal),
                "checks": checks,
                "projection_status": projection["status"],
                "audit_task_count": len(audit["tasks"]),
                "audit_event_count": len(audit["events"]),
            }, indent=2, sort_keys=True))
        finally:
            provider.close()
    finally:
        shutil.rmtree(root, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

## Reproduction and results

Materialize the accepted D1 checkout without modifying it:

```sh
git worktree add --detach /workspace/.e1-d1 73888f15d868539f1250cd857b9c3a44031ef6b6
export SACOCAST_ACCEPTED_D1=/workspace/.e1-d1
python3 -m py_compile /workspace/.e1-offline-prototype.py
python3 /workspace/.e1-offline-prototype.py
```

Observed results:

```text
PASS checks=14 tasks=11 events=77
PASS checks=14 tasks=11 events=77
PASS checks=14 tasks=11 events=77
prototype SHA-256: 4448e143fce30cae93b1fb44866761f57a967f49980354f718c877e59bece212
```

The accepted D1 compatibility suite was also run from the detached checkout:

```text
python3 -m unittest discover -s research/infra_006_durable_orchestration -t . -q
Ran 43 tests ... OK
```

The three prototype runs each recorded these checks:

- default-deny verifier rejected missing trusted evidence;
- two independent writer lanes admitted with separate epochs;
- fake-provider acceptance survived controller restart through durable lookup;
- callback loss remained `admission_unknown` until lookup-backed reconciliation;
- exact duplicate provider receipt was idempotent and a conflicting receipt was rejected;
- late callback after lease expiry was rejected by stale fencing, while authoritative reconciliation was allowed;
- pause blocked admission, resume restored it, and stopped-lane recovery remained explicitly held;
- completion occurred before independent acceptance, and a successor was blocked until acceptance;
- independent acceptance admitted a distinct successor task;
- read-only task/audit projection retained correlation digests while omitting provider IDs and free-form reasons;
- the same assignment could not be blindly admitted a second time.

## API and lifecycle mapping

| Boundary | Prototype call | Subsequent Symphony integration seam |
| --- | --- | --- |
| Authoritative scope | D1 `mark_review_cleared` with immutable scope/base receipt | Registered GitHub assignment and pinned branch/baseline; GitHub issue is only a projection. |
| Admission | D1 `prepare_admission` creates intent, lane epoch and budget reservation | Symphony scheduler/dispatcher selects one eligible task and invokes one native execution thread/turn through the approved app-server or qualified CLI route. |
| Provider correlation | Fake subprocess persists `intent_id`, task, attempt and scope digest | Native thread/turn/session identifiers must be mapped to the immutable D1 intent and returned in a trusted provider receipt. |
| Callback loss/restart | D1 `recover_after_restart` then `reconcile_unknown` from provider lookup | App-server/CLI lifecycle reader must query the same native session/thread, never infer acceptance from timeout, and never blind-retry. |
| Work completion | D1 `complete` records exact artifact and usage receipt | Worker result/artifact is persisted, then separate reviewer calls D1 `independently_accept`. |
| Successor | D1 dependency readiness releases a distinct task only after acceptance | Scheduler projects `independently_accepted` as successor eligibility; same assignment/attempt remains fenced. |
| Controls | D1 controller and lane pause/stop gates | Symphony dispatcher must stop admission, preserve the journal, and expose held/unknown state without owning a second queue. |
| Audit | D1 `task`/`audit` read-only projection | Sanitized GitHub/audit projection; no provider IDs, secrets, raw review text or arbitrary tracker writes. |

The H1 package remains a separate security and toolchain gate. The next
integration branch must not import it until its independent review and actual
compilation are accepted.

## Subsequent integration scope

Proposed future branch/base: `integration/infra-006-symphony-adapter`, based
on the exact accepted D1 code commit `d9e65241df231f528cc4020f1ab13cd32aaa7380`
and retaining the D1 package unchanged. Proposed paths are limited to a new
adapter package and its tests, for example:

```text
research/infra_006_symphony_adapter/
  app_server_transport.py       # stdio/JSON-RPC lifecycle client only
  execution_adapter.py          # native thread/turn -> D1 receipt mapping
  provider_receipt_verifier.py  # trusted host-side verification boundary
  test_execution_adapter.py     # subprocess, crash, callback, fence tests
  RESULTS.md
```

Required gates before any real native transition:

1. Independent review of this report and a separately reviewed adapter scope;
2. H1 corrective package independent security review, compilation, and
   toolchain/package acceptance;
3. one authorized persistent host, exact pinned Symphony/Codex versions,
   supported authentication, actual GPT-5.6 Luna model, Standard included
   usage, quota readback, no paid fallback, and owner-offline proof;
4. trusted native provider receipt verification bound to task, attempt, scope,
   baseline, intent, epoch, session/thread and artifact; synthetic fixture
   verification is insufficient;
5. actual native callback holdout, controller crash after provider acceptance,
   hosted interruption recovery, duplicate/conflict and stale callback tests;
6. independent result review on exact adapter HEAD, then the unchanged E2 and
   F1 gates, including the 20-transition trial requirements.

No branch/source implementation was published by this preparation. This
coordination report is the only intended repository change. E1 live status,
E2, F1, host qualification and production/release status remain HOLD.

## Limitations and handoff

This evidence proves only that the accepted D1 API can be driven safely by a
durable local subprocess fixture. It does not prove native Codex/Symphony
authentication, provider attestation, hosted interruption recovery, model or
quota provenance, H1 security, or production readiness. The synthetic
`offline-fixture-verifier` is intentionally not a trusted external authority.

The report is ready for a separate independent E1 preparation review. The
review must bind to coordination HEAD after this commit, the accepted D1 SHA,
the complete source above, and the observed test commands; it must not convert
offline checks into live-transition credit or modify the frozen D1 kernel.
