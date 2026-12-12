import datetime as dt
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts import fcst002_operations as ops


UTC = dt.timezone.utc


class FCST002OperationsTests(unittest.TestCase):
    def test_slot_identity_is_deterministic_and_utc_aligned(self):
        value = "2026-12-12T17:59:59-05:00"
        self.assertEqual(ops.slot_id(value), "fcst-002-slot-20261212T180000Z")
        self.assertEqual(ops.collection_id(value), "fcst-002-20261212T180000Z")

    def test_duplicate_schedule_and_dispatch_share_one_slot(self):
        state = ops.new_state("2026-12-12T18:00:00Z")
        first = ops.begin_slot(state, "2026-12-12T18:00:00Z", "github_schedule", "2026-12-12T18:00:02Z")
        second = ops.begin_slot(state, "2026-12-12T18:00:00Z", "repository_dispatch", "2026-12-12T18:00:05Z")
        self.assertEqual(first["status"], "started")
        self.assertEqual(second["status"], "duplicate")
        self.assertEqual(len(state["slots"]), 1)
        self.assertEqual(state["slots"][0]["duplicate_attempts"], 1)

    def test_missing_slot_and_workflow_success_are_distinguished(self):
        state = ops.new_state("2026-12-12T18:00:00Z")
        ops.begin_slot(state, "2026-12-12T12:00:00Z", "manual", "2026-12-12T12:01:00Z")
        ops.finish_slot(state, ops.slot_id("2026-12-12T12:00:00Z"), status="degraded", workflow_status="success",
                        finished_at="2026-12-12T12:01:20Z", actual_capture=True,
                        rejected_pairs=4, artifact={"size_bytes": 100, "sha256": "a" * 64})
        health = ops.health_snapshot(state, now="2026-12-12T18:01:00Z", window_hours=6)
        self.assertEqual(health["workflow_success_count"], 1)
        self.assertEqual(health["actual_capture_count"], 1)
        self.assertEqual(health["status"], "degraded")
        self.assertEqual(len(health["missing_slots"]), 1)

    def test_artifact_cap_and_rolling_retention_are_enforced(self):
        state = ops.new_state("2026-12-12T00:00:00Z")
        ops.begin_slot(state, "2026-12-12T00:00:00Z", "manual", "2026-12-12T00:01:00Z")
        with self.assertRaises(ops.OperationsError):
            ops.finish_slot(state, ops.slot_id("2026-12-12T00:00:00Z"), status="completed", workflow_status="success",
                            finished_at="2026-12-12T00:01:01Z", artifact={"size_bytes": ops.MAX_BUNDLE_BYTES + 1, "sha256": "b" * 64})
        old = ops.begin_slot(state, "2026-09-01T00:00:00Z", "manual", "2026-09-01T00:01:00Z")
        self.assertEqual(old["status"], "started")
        ops.prune_state(state, "2026-12-12T00:00:00Z")
        self.assertEqual(len(state["slots"]), 1)
        self.assertEqual(state["history"]["expired_slots"], 1)

    def test_checksum_metadata_and_atomic_state_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            artifact = root / "bundle.json"
            artifact.write_bytes(b"verified")
            metadata = ops.artifact_metadata(artifact)
            self.assertEqual(metadata["size_bytes"], 8)
            self.assertEqual(len(metadata["sha256"]), 64)
            state = ops.new_state("2026-12-12T00:00:00Z")
            state_path = root / "ledger.json"
            state_path.write_text(json.dumps(state), encoding="utf-8")
            loaded = ops.load_state(state_path)
            self.assertEqual(loaded["task"], "FCST-002")

    def test_cli_persists_begin_finish_and_health_atomically(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            artifact = root / "bundle.zip"
            artifact.write_bytes(b"bundle")
            script = Path(__file__).parents[1] / "scripts/fcst002_operations.py"
            base = [sys.executable, str(script), "--state-dir", str(root / "state")]
            begin = subprocess.run(base + ["begin", "--slot-at", "2026-12-12T18:00:00Z", "--trigger", "manual"], capture_output=True, text=True, check=True)
            started = json.loads(begin.stdout)
            finish = subprocess.run(base + ["finish", "--slot-id", started["slot_id"], "--status", "completed", "--artifact", str(artifact), "--actual-capture"], capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(finish.stdout)["status"], "completed")
            health = subprocess.run(base + ["health", "--now", "2026-12-12T18:01:00Z", "--state-dir", str(root / "state")], capture_output=True, text=True, check=True)
            snapshot = json.loads(health.stdout)
            self.assertEqual(snapshot["actual_capture_count"], 1)
            self.assertTrue((root / "state" / "ledger.json").is_file())
            self.assertTrue((root / "state" / "health.json").is_file())


if __name__ == "__main__":
    unittest.main()
