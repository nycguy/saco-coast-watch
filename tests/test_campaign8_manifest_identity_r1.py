#!/usr/bin/env python3
"""Focused ENG-009 P5-A-R1 Campaign VIII manifest identity regression."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_CAMPAIGN_NAME = "SacoCast Coastal Intelligence · Campaign VIII Review"
OLD_CAMPAIGN_NAME = "SacoCast Coastal Intelligence · Campaign VII Review"
PLATFORM_MANIFEST_SHA = "dbf1f23d45fddf379b311da3aefdb55040f7aec1797879f25a2577fde057d4db"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Campaign8ManifestIdentityR1Tests(unittest.TestCase):
    def test_campaign_viii_builder_changes_only_name_and_preserves_legacy_manifests(self):
        platform_manifest = ROOT / "platform/manifest.webmanifest"
        legacy_paths = [ROOT / "manifest.webmanifest", ROOT / "eastcast/manifest.webmanifest"]
        before = {str(path): path.read_bytes() for path in [platform_manifest, *legacy_paths] if path.is_file()}
        self.assertEqual(digest(platform_manifest), PLATFORM_MANIFEST_SHA)
        original = json.loads(platform_manifest.read_text(encoding="utf-8"))
        self.assertEqual(original["name"], OLD_CAMPAIGN_NAME)

        with tempfile.TemporaryDirectory(prefix="eng009-p5a-r1-test-") as temp_dir:
            output = Path(temp_dir) / "candidate"
            command = [
                sys.executable,
                str(ROOT / "scripts/build_campaign8_candidate.py"),
                "--output",
                str(output),
                "--offline",
                "--commit",
                "1f3e724c6da10d8b564c4f0a42bc6bf74a598b9a",
                "--branch",
                "implementation/coastal-platform-campaign-8",
            ]
            completed = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            corrected_path = output / "manifest.webmanifest"
            corrected = json.loads(corrected_path.read_text(encoding="utf-8"))
            self.assertEqual(corrected["name"], EXPECTED_CAMPAIGN_NAME)
            self.assertEqual({key: value for key, value in corrected.items() if key != "name"}, {key: value for key, value in original.items() if key != "name"})

            old_fixture = output / "old-name-fixture"
            shutil.copytree(output, old_fixture, ignore=shutil.ignore_patterns("old-name-fixture"))
            old_manifest_path = old_fixture / "manifest.webmanifest"
            old_manifest = json.loads(old_manifest_path.read_text(encoding="utf-8"))
            old_manifest["name"] = OLD_CAMPAIGN_NAME
            old_manifest_path.write_text(json.dumps(old_manifest, indent=2) + "\n", encoding="utf-8")
            rejected = subprocess.run([sys.executable, str(ROOT / "scripts/qualify_campaign8_release.py"), str(old_fixture)], cwd=ROOT, capture_output=True, text=True, check=False)
            self.assertNotEqual(rejected.returncode, 0)
            self.assertIn("Campaign VIII web manifest name is not the candidate identity", rejected.stdout)

        for path_text, content in before.items():
            self.assertEqual(Path(path_text).read_bytes(), content, path_text)

    def test_candidate_qualifier_accepts_corrected_identity(self):
        with tempfile.TemporaryDirectory(prefix="eng009-p5a-r1-qualifier-") as temp_dir:
            output = Path(temp_dir) / "candidate"
            completed = subprocess.run([sys.executable, str(ROOT / "scripts/build_campaign8_candidate.py"), "--output", str(output), "--offline", "--commit", "1f3e724c6da10d8b564c4f0a42bc6bf74a598b9a", "--branch", "implementation/coastal-platform-campaign-8"], cwd=ROOT, capture_output=True, text=True, check=False)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            qualified = subprocess.run([sys.executable, str(ROOT / "scripts/qualify_campaign8_release.py"), str(output)], cwd=ROOT, capture_output=True, text=True, check=False)
            self.assertEqual(qualified.returncode, 0, qualified.stdout + qualified.stderr)
            self.assertIn('"status": "qualified"', qualified.stdout)


if __name__ == "__main__":
    unittest.main()
