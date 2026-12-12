import json
import tempfile
import unittest
from pathlib import Path

from scripts.fcst002_bundle import BundleError, build_bundle


class FCST002BundleTests(unittest.TestCase):
    def test_bundle_is_compact_and_hashable(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source"
            source.mkdir()
            for name in ("collection-manifest.json", "evidence.json", "verification.json", "pair-inventory.json", "checksums.json"):
                (source / name).write_text(json.dumps({"name": name}), encoding="utf-8")
            result = build_bundle(source, Path(directory) / "bundle.zip")
            self.assertLessEqual(result["size_bytes"], 1 * 1024 * 1024)
            self.assertEqual(len(result["sha256"]), 64)

    def test_bundle_requires_all_compact_evidence(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source"
            source.mkdir()
            with self.assertRaisesRegex(BundleError, "missing"):
                build_bundle(source, Path(directory) / "bundle.zip")

    def test_bundle_hard_cap_rejects_large_archive(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source"
            source.mkdir()
            for name in ("collection-manifest.json", "evidence.json", "verification.json", "pair-inventory.json", "checksums.json"):
                (source / name).write_bytes(b"x" * 100)
            with self.assertRaises(BundleError):
                build_bundle(source, Path(directory) / "bundle.zip", max_bytes=10)


if __name__ == "__main__":
    unittest.main()
