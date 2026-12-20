from __future__ import annotations

import json
import os
from pathlib import Path
import signal
import subprocess
import tempfile
import time
import unittest

from .e1_process_recovery import BASELINE, FIXTURE, TRUST
from .kernel import DurableKernel


PACKAGE_ROOT = Path(__file__).resolve().parent
REPO_ROOT = PACKAGE_ROOT.parents[1]


class E1ProcessRecoveryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="sacocast-e1-process-")
        self.root = Path(self.temp.name)
        self.database = self.root / "controller.sqlite3"
        self.journal = self.root / "provider.json"
        self.marker = self.root / "accepted.json"
        self.gate = self.root / "release-gate"
        self.kernel = DurableKernel(
            self.database,
            trusted_verifier=lambda _purpose, evidence: all(evidence.get(key) == value for key, value in TRUST.items()),
        )
        self.kernel.configure_budget("offline-standard", 8)
        self.task = self.kernel.add_task(
            project="SacoCast", task_id="E1-process-recovery", scope_revision="INFRA-006-E1-process-v1",
            writer_lane="e1-process-lane", baseline_commit=BASELINE, required_model="GPT-5.6 Luna",
            budget_name="offline-standard", estimate_units=1,
        )
        row = self.kernel.task(self.task)
        self.kernel.mark_review_cleared(self.task, review_receipt={
            "receipt_id": "scope:e1-process", "task_key": self.task,
            "scope_revision": row["scope_revision"], "scope_digest": row["scope_digest"],
            "baseline_commit": BASELINE, "reviewer_identity": "offline-independent-reviewer",
            "reviewer_model": "GPT-6.2", "observed_model": "unknown", "usage_tier": "standard-included",
            "review_commit": "offline-e1-scope", "decision": "GO", "independent": True,
        }, trusted_evidence=TRUST)

    def tearDown(self) -> None:
        self.temp.cleanup()

    def command(self, action: str, *extra: str) -> list[str]:
        return [
            os.environ.get("PYTHON", "python3"), "-m",
            "research.infra_006_durable_orchestration.e1_process_recovery", action,
            str(self.database), str(self.journal), self.task, str(self.marker), *extra,
        ]

    def wait_for(self, path: Path, timeout: float = 3.0) -> None:
        deadline = time.monotonic() + timeout
        while not path.exists() and time.monotonic() < deadline:
            time.sleep(0.01)
        self.assertTrue(path.exists(), f"timed out waiting for {path}")

    def test_kill_after_durable_acceptance_restarts_provider_and_controller_without_duplicate(self) -> None:
        controller = subprocess.Popen(
            self.command("controller-admit", str(self.gate), "--timeout", "30"),
            cwd=REPO_ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        self.wait_for(self.marker)
        marker = json.loads(self.marker.read_text(encoding="utf-8"))
        self.assertEqual(marker["phase"], "provider-accepted")
        provider_pid_file = self.marker.with_suffix(".provider.pid")
        self.wait_for(provider_pid_file)
        provider_pid = json.loads(provider_pid_file.read_text(encoding="utf-8"))["pid"]

        os.kill(controller.pid, signal.SIGKILL)
        self.assertEqual(controller.wait(timeout=3), -signal.SIGKILL)
        if controller.stdout:
            controller.stdout.close()
        if controller.stderr:
            controller.stderr.close()
        os.kill(provider_pid, signal.SIGKILL)
        self.assertEqual(self.kernel.task(self.task)["status"], "intent-recorded")

        restarted = subprocess.run(
            self.command("controller-recover", "--timeout", "0.5"),
            cwd=REPO_ROOT, capture_output=True, text=True, check=False,
        )
        self.assertEqual(restarted.returncode, 0, restarted.stderr)
        result = json.loads(restarted.stdout.strip().splitlines()[-1])
        self.assertEqual(result["status"], "admitted")
        self.assertTrue(result["lookup_only"])
        state = json.loads(self.journal.read_text(encoding="utf-8"))
        self.assertEqual(state["submit_count"], 1)
        self.assertEqual(state["lookup_count"], 1)
        self.assertEqual(DurableKernel(self.database).task(self.task)["status"], "admitted")

        # A second restart performs another lookup but can never submit a duplicate.
        second = subprocess.run(
            self.command("controller-recover", "--timeout", "0.5"),
            cwd=REPO_ROOT, capture_output=True, text=True, check=False,
        )
        self.assertNotEqual(second.returncode, 0)
        state = json.loads(self.journal.read_text(encoding="utf-8"))
        self.assertEqual(state["submit_count"], 1)

    def test_bounded_provider_timeout_records_unknown_and_does_not_retry(self) -> None:
        result = subprocess.run(
            self.command("controller-admit", str(self.gate), "--timeout", "0.05", "--provider-delay", "0.25"),
            cwd=REPO_ROOT, capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout.strip().splitlines()[-1])
        self.assertEqual(output["status"], "admission_unknown")
        self.assertEqual(DurableKernel(self.database).task(self.task)["status"], "admission_unknown")
        state = json.loads(self.journal.read_text(encoding="utf-8"))
        self.assertEqual(state["submit_count"], 1)


if __name__ == "__main__":
    unittest.main()
