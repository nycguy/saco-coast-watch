import hashlib
import json
import pathlib
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from verify_data_delivery import verify, verify_convergence
from build_data_manifest import DATASETS


class DeliveryVerificationTests(unittest.TestCase):
    def setUp(self):
        self.resolver = patch('verify_data_delivery.resolve', side_effect=lambda base: base)
        self.resolver.start()
        self.addCleanup(self.resolver.stop)
        self.new_data = b'{"wind":"new"}'
        self.old_data = b'{"wind":"old"}'
        self.manifest = {
            "manifest_schema_version": 1,
            "publication_id": "new-commit",
            "datasets": {logical: {
                "path": "current/" + logical,
                "sha256": hashlib.sha256(self.new_data).hexdigest(),
            } for logical in DATASETS},
        }
        self.headers = {"cache-control": "public, max-age=60"}

    def response(self, data):
        return data, self.headers

    def test_immutable_commit_verifies(self):
        def fetch(url, attempts=1):
            return self.response(json.dumps(self.manifest).encode() if url.endswith("manifest.json") else self.new_data)

        with patch("verify_data_delivery.fetch", side_effect=fetch):
            self.assertEqual(verify("https://raw.example/commit/current"), self.manifest)

    def test_new_manifest_with_old_asset_reports_both_hashes(self):
        def fetch(url, attempts=1):
            return self.response(json.dumps(self.manifest).encode() if url.endswith("manifest.json") else self.old_data)

        with patch("verify_data_delivery.fetch", side_effect=fetch):
            with self.assertRaisesRegex(RuntimeError, hashlib.sha256(self.old_data).hexdigest()) as caught:
                verify("https://raw.example/branch/current")
        self.assertIn(self.manifest["datasets"]["data/wind.json"]["sha256"], str(caught.exception))

    def test_mixed_mutable_snapshot_converges_after_retry(self):
        calls = {"wind": 0}

        def fetch(url, attempts=1):
            if url.endswith("manifest.json"):
                return self.response(json.dumps(self.manifest).encode())
            calls["wind"] += 1
            return self.response(self.old_data if calls["wind"] == 1 else self.new_data)

        with patch("verify_data_delivery.fetch", side_effect=fetch), patch("verify_data_delivery.time.sleep") as sleep:
            self.assertEqual(verify_convergence("https://raw.example/branch/current", self.manifest, attempts=3), self.manifest)
        self.assertEqual(calls["wind"], 10)
        sleep.assert_called_once_with(5)

    def test_persistent_mismatch_fails_after_bounded_checks(self):
        def fetch(url, attempts=1):
            return self.response(json.dumps(self.manifest).encode() if url.endswith("manifest.json") else self.old_data)

        with patch("verify_data_delivery.fetch", side_effect=fetch) as fetched, patch("verify_data_delivery.time.sleep") as sleep:
            with self.assertRaisesRegex(RuntimeError, "did not converge after 3 checks"):
                verify_convergence("https://raw.example/branch/current", self.manifest, attempts=3)
        self.assertEqual(fetched.call_count, 6)
        self.assertEqual(sleep.call_count, 2)

    def test_complete_old_publication_is_not_accepted(self):
        old = {**self.manifest, "publication_id": "old-commit"}

        def fetch(url, attempts=1):
            return self.response(json.dumps(old).encode() if url.endswith("manifest.json") else self.new_data)

        with patch("verify_data_delivery.fetch", side_effect=fetch), patch("verify_data_delivery.time.sleep"):
            with self.assertRaisesRegex(RuntimeError, "old-commit differs from published commit new-commit"):
                verify_convergence("https://raw.example/branch/current", self.manifest, attempts=2)


if __name__ == "__main__":
    unittest.main()
