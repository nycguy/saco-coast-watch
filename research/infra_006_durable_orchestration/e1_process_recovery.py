"""E1 offline process-recovery fixture.

This module is deliberately provider-neutral and non-production.  It drives the
accepted D1 kernel through a bounded JSONL subprocess boundary so the test can
kill a real controller after a fake provider has durably accepted a submission.
Recovery starts a fresh provider and controller, performs lookup only, and
reconciles the original D1 intent.  No network, credentials, model provider or
SacoCast runtime is involved.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import selectors
import subprocess
import sys
import time
from typing import Any

from .kernel import AdmissionBlocked, DurableKernel


FIXTURE = "offline-e1-process"
BASELINE = "d9e65241df231f528cc4020f1ab13cd32aaa7380"
TRUST = {"fixture": FIXTURE, "verified_by": "process-recovery-fixture"}
MAX_LINE_BYTES = 64 * 1024


def trusted_fixture_verifier(_purpose: str, evidence: dict[str, Any]) -> bool:
    """Synthetic verifier only; never an external provider or reviewer authority."""
    return all(evidence.get(key) == value for key, value in TRUST.items())


def _atomic_json(path: Path, value: dict[str, Any]) -> None:
    temporary = path.with_name(f".{path.name}.tmp-{os.getpid()}")
    temporary.write_text(json.dumps(value, sort_keys=True), encoding="utf-8")
    temporary.replace(path)


def _read_state(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"schema": 1, "submissions": {}, "submit_count": 0, "lookup_count": 0}
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict) or not isinstance(value.get("submissions"), dict):
        raise ValueError("provider journal is malformed")
    return value


def _provider_response(ok: bool, **values: Any) -> None:
    payload = {"ok": ok, **values}
    encoded = json.dumps(payload, sort_keys=True).encode("utf-8")
    if len(encoded) > MAX_LINE_BYTES:
        raise ValueError("provider response exceeds bounded IPC line size")
    sys.stdout.buffer.write(encoded + b"\n")
    sys.stdout.buffer.flush()


def provider_main(journal_path: str, *, delay_response: float = 0.0, pid_file: str | None = None) -> int:
    """Serve a tiny durable fake provider over bounded JSONL stdin/stdout."""
    journal = Path(journal_path)
    if pid_file:
        _atomic_json(Path(pid_file), {"pid": os.getpid(), "fixture": FIXTURE})
    state = _read_state(journal)
    for raw in sys.stdin.buffer:
        if len(raw) > MAX_LINE_BYTES:
            _provider_response(False, error="request exceeds bounded IPC line size")
            continue
        try:
            request = json.loads(raw.decode("utf-8"))
            if not isinstance(request, dict):
                raise ValueError("request must be an object")
            action = request.get("action")
            key = request.get("idempotency_key")
            if not isinstance(key, str) or not key or request.get("intent_id") != key:
                raise ValueError("idempotency key and intent binding are required")
            if delay_response:
                time.sleep(delay_response)
            if action == "submit":
                binding = {
                    field: request.get(field)
                    for field in ("task_key", "attempt", "scope_digest", "intent_id")
                }
                if not binding["task_key"] or not isinstance(binding["attempt"], int) or not binding["scope_digest"]:
                    raise ValueError("submission binding is incomplete")
                existing = state["submissions"].get(key)
                if existing is not None:
                    if any(existing.get(field) != value for field, value in binding.items()):
                        raise ValueError("conflicting idempotency binding")
                    _provider_response(True, submission=existing, operation="duplicate-no-op", fixture=FIXTURE)
                    continue
                digest = hashlib.sha256(key.encode("utf-8")).hexdigest()[:24]
                submission = {
                    **binding,
                    "provider_receipt_id": f"offline-provider:{digest}",
                    "accepted": True,
                    "fixture": FIXTURE,
                }
                state["submissions"][key] = submission
                state["submit_count"] = int(state.get("submit_count", 0)) + 1
                _atomic_json(journal, state)
                _provider_response(True, submission=submission, operation="accepted", fixture=FIXTURE)
            elif action == "lookup":
                state["lookup_count"] = int(state.get("lookup_count", 0)) + 1
                _atomic_json(journal, state)
                _provider_response(True, submission=state["submissions"].get(key), operation="lookup", fixture=FIXTURE)
            else:
                raise ValueError("unsupported provider action")
        except (ValueError, json.JSONDecodeError) as error:
            _provider_response(False, error=str(error), fixture=FIXTURE)
    return 0


class BoundedJsonlClient:
    """A fail-closed, line-bounded client for the local fixture process."""

    def __init__(self, process: subprocess.Popen[str], timeout: float) -> None:
        self.process = process
        self.timeout = timeout
        if process.stdin is None or process.stdout is None:
            raise RuntimeError("provider pipes are unavailable")
        self._selector = selectors.DefaultSelector()
        self._selector.register(process.stdout, selectors.EVENT_READ)

    def request(self, payload: dict[str, Any]) -> dict[str, Any]:
        encoded = json.dumps(payload, sort_keys=True).encode("utf-8")
        if len(encoded) > MAX_LINE_BYTES:
            raise ValueError("request exceeds bounded IPC line size")
        assert self.process.stdin is not None and self.process.stdout is not None
        if self.process.poll() is not None:
            raise EOFError("provider exited before request")
        self.process.stdin.write(encoded.decode("utf-8") + "\n")
        self.process.stdin.flush()
        ready = self._selector.select(self.timeout)
        if not ready:
            raise TimeoutError("provider response exceeded bounded IPC timeout")
        raw = self.process.stdout.buffer.readline(MAX_LINE_BYTES + 1)
        if not raw:
            raise EOFError("provider closed IPC before response")
        if len(raw) > MAX_LINE_BYTES:
            raise ValueError("provider response exceeds bounded IPC line size")
        value = json.loads(raw.decode("utf-8"))
        if not isinstance(value, dict):
            raise ValueError("provider response must be an object")
        return value

    def close(self) -> None:
        self._selector.close()
        if self.process.stdin and not self.process.stdin.closed:
            self.process.stdin.close()
        try:
            self.process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait(timeout=2)


def _start_provider(journal: Path, pid_file: Path, delay: float = 0.0) -> tuple[subprocess.Popen[str], BoundedJsonlClient]:
    process = subprocess.Popen(
        [sys.executable, "-m", "research.infra_006_durable_orchestration.e1_process_recovery",
         "provider", str(journal), "--pid-file", str(pid_file), "--delay", str(delay)],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, bufsize=1,
    )
    deadline = time.monotonic() + 2
    while not pid_file.exists() and time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError("provider exited during startup")
        time.sleep(0.01)
    if not pid_file.exists():
        process.kill()
        raise TimeoutError("provider startup exceeded bounded deadline")
    return process, BoundedJsonlClient(process, timeout=0.5)


def _verify_submission(submission: Any, *, task_key: str, attempt: int, scope_digest: str, intent_id: str) -> str:
    if not isinstance(submission, dict):
        raise ValueError("provider returned no submission")
    expected = {"task_key": task_key, "attempt": attempt, "scope_digest": scope_digest, "intent_id": intent_id}
    if any(submission.get(field) != value for field, value in expected.items()):
        raise ValueError("provider receipt binding mismatch")
    if submission.get("accepted") is not True or submission.get("fixture") != FIXTURE:
        raise ValueError("provider receipt is not a strict offline fixture acceptance")
    receipt = submission.get("provider_receipt_id")
    if not isinstance(receipt, str) or not receipt:
        raise ValueError("provider receipt is missing")
    return receipt


def controller_admit(database: Path, journal: Path, task_key: str, marker: Path, gate: Path,
                     timeout: float, provider_delay: float) -> int:
    kernel = DurableKernel(database, trusted_verifier=trusted_fixture_verifier)
    provider_process, provider = _start_provider(journal, marker.with_suffix(".provider.pid"), provider_delay)
    try:
        intent_id = kernel.prepare_admission(task_key, owner="e1-controller", lease_seconds=60)
        row = kernel.task(task_key)
        response = provider.request({
            "action": "submit", "idempotency_key": intent_id, "intent_id": intent_id,
            "task_key": task_key, "attempt": row["attempt"], "scope_digest": row["scope_digest"],
        })
        if response.get("ok") is not True:
            raise ValueError("provider rejected submit")
        receipt = _verify_submission(response.get("submission"), task_key=task_key,
                                     attempt=row["attempt"], scope_digest=row["scope_digest"], intent_id=intent_id)
        _atomic_json(marker, {"phase": "provider-accepted", "task_key": task_key, "intent_id": intent_id,
                              "provider_receipt_id": receipt, "fixture": FIXTURE})
        deadline = time.monotonic() + timeout
        while not gate.exists() and time.monotonic() < deadline:
            time.sleep(0.01)
        if not gate.exists():
            kernel.record_admission_unknown(task_key, intent_id=intent_id, reason="bounded controller wait expired")
            print(json.dumps({"status": "admission_unknown", "intent_id": intent_id}, sort_keys=True), flush=True)
            return 0
        kernel.record_provider_admission(task_key, intent_id=intent_id, provider_receipt_id=receipt, trusted_evidence=TRUST)
        print(json.dumps({"status": "admitted", "intent_id": intent_id}, sort_keys=True), flush=True)
        return 0
    finally:
        provider.close()


def controller_recover(database: Path, journal: Path, task_key: str, marker: Path, timeout: float) -> int:
    kernel = DurableKernel(database, trusted_verifier=trusted_fixture_verifier)
    recovered = kernel.recover_after_restart()
    provider_process, provider = _start_provider(journal, marker.with_suffix(".provider.pid"))
    try:
        row = kernel.task(task_key)
        intents = [item for item in kernel.audit()["intents"] if item["task_key"] == task_key]
        if len(intents) != 1:
            raise ValueError("recovery requires exactly one durable intent")
        intent_id = intents[0]["intent_id"]
        response = provider.request({
            "action": "lookup", "idempotency_key": intent_id, "intent_id": intent_id,
            "task_key": task_key, "attempt": row["attempt"], "scope_digest": row["scope_digest"],
        })
        if response.get("ok") is not True:
            raise ValueError("provider lookup failed")
        receipt = _verify_submission(response.get("submission"), task_key=task_key,
                                     attempt=row["attempt"], scope_digest=row["scope_digest"], intent_id=intent_id)
        status = kernel.reconcile_unknown(task_key, provider_receipt_id=receipt, trusted_evidence=TRUST)
        print(json.dumps({"status": status, "converted_intents": recovered["converted_intents"],
                          "lookup_only": True, "intent_id": intent_id}, sort_keys=True), flush=True)
        return 0
    finally:
        provider.close()


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    provider = sub.add_parser("provider")
    provider.add_argument("journal")
    provider.add_argument("--pid-file", required=True)
    provider.add_argument("--delay", type=float, default=0.0)
    admit = sub.add_parser("controller-admit")
    admit.add_argument("database")
    admit.add_argument("journal")
    admit.add_argument("task")
    admit.add_argument("marker")
    admit.add_argument("gate")
    admit.add_argument("--timeout", type=float, default=5.0)
    admit.add_argument("--provider-delay", type=float, default=0.0)
    recover = sub.add_parser("controller-recover")
    recover.add_argument("database")
    recover.add_argument("journal")
    recover.add_argument("task")
    recover.add_argument("marker")
    recover.add_argument("--timeout", type=float, default=0.5)
    args = parser.parse_args()
    if args.command == "provider":
        return provider_main(args.journal, delay_response=args.delay, pid_file=args.pid_file)
    if args.command == "controller-admit":
        return controller_admit(Path(args.database), Path(args.journal), args.task, Path(args.marker), Path(args.gate), args.timeout, args.provider_delay)
    return controller_recover(Path(args.database), Path(args.journal), args.task, Path(args.marker), args.timeout)


if __name__ == "__main__":
    raise SystemExit(main())
