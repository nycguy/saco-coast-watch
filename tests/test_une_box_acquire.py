import hashlib
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("une_box_acquire", ROOT / "scripts/une_box_acquire.py")
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class UneBoxAcquireTests(unittest.TestCase):
    def item(self, size=3):
        return MODULE.Item(1, "file", "sample.csv", size, 2, "Spotter_RamIsland", 1, "https://example.invalid")

    def test_existing_same_size_file_is_rehashed_and_reused(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.csv"
            raw = b"abc"
            path.write_bytes(raw)
            result = MODULE.download(self.item(), path, 100, retries=0)
        self.assertEqual(result["status"], "already_present")
        self.assertEqual(result["sha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual(result["bytes"], 3)

    def test_explicit_access_denial_is_not_retried(self):
        error = HTTPError("https://example.invalid", 403, "Forbidden", {}, None)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.csv"
            with patch.object(MODULE.urllib.request, "urlopen", side_effect=error) as opener:
                result = MODULE.download(self.item(), path, 100, retries=3)
        self.assertEqual(result["status"], "access_denied")
        self.assertEqual(result["http_status"], 403)
        self.assertEqual(opener.call_count, 1)
        self.assertFalse(path.exists())
        self.assertFalse(path.with_suffix(".csv.part").exists())


if __name__ == "__main__":
    unittest.main()
