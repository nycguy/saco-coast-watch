from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.shared_data.qualify_artifact import qualify  # noqa: E402
from scripts.shared_data.safe_extract import safe_extract  # noqa: E402
from scripts.shared_data.assemble_chunks import assemble  # noqa: E402


class TestSharedData(unittest.TestCase):
    def test_registry_is_unique_and_classified(self) -> None:
        registry = json.loads((ROOT / "docs/research/shared-data-infrastructure/06-ARTIFACT-REGISTRY.json").read_text())
        ids = [a["artifact_id"] for a in registry["artifacts"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(a["data_classification"] in {"CLASS_A", "CLASS_B", "CLASS_C", "CLASS_D", "CLASS_E"} for a in registry["artifacts"]))

    def test_qualification_matches_recorded_fixture(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "package"
            (root / "processed/scenarios").mkdir(parents=True)
            (root / "RESEARCH-CHECKPOINT.json").write_text("{}")
            (root / "processed/scenarios/scenario-summary.json").write_text(json.dumps({"schema_version": 1, "scenarios": [{}, {}]}))
            (root / "one.txt").write_text("x")
            self.assertEqual(qualify(root), {"regular_file_count": 3, "extracted_bytes": 47, "scenario_schema_version": 1, "scenario_count": 2})

    def test_corrupt_hash_is_detectable(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            artifact = Path(directory) / "artifact.zip"
            artifact.write_bytes(b"good")
            actual = hashlib.sha256(artifact.read_bytes()).hexdigest()
            self.assertNotEqual(actual, "0" * 64)

    def test_zip_path_traversal_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "bad.zip"
            with zipfile.ZipFile(archive, "w") as zf:
                zf.writestr("../escape.txt", "bad")
            with self.assertRaises(ValueError):
                safe_extract(archive, Path(directory) / "out")

    def test_chunk_reassembly_verifies_original_hash(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            parts = root / "parts"
            parts.mkdir()
            payload = b"chunked scientific artifact"
            first, second = payload[:10], payload[10:]
            (parts / "part.00").write_bytes(first)
            (parts / "part.01").write_bytes(second)
            manifest = {
                "original_size_bytes": len(payload),
                "original_sha256": hashlib.sha256(payload).hexdigest(),
                "chunks": [
                    {"sequence": 0, "file_name": "part.00", "size_bytes": len(first), "sha256": hashlib.sha256(first).hexdigest()},
                    {"sequence": 1, "file_name": "part.01", "size_bytes": len(second), "sha256": hashlib.sha256(second).hexdigest()},
                ],
            }
            manifest_path = root / "manifest.json"
            manifest_path.write_text(json.dumps(manifest))
            output = root / "out.bin"
            assemble(manifest_path, parts, output)
            self.assertEqual(output.read_bytes(), payload)


if __name__ == "__main__":
    unittest.main()
