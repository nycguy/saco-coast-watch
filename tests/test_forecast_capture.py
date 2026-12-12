import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import forecast_capture


class ForecastCaptureTests(unittest.TestCase):
    def test_chunks_are_ordered_and_hashed_under_twenty_mib(self):
        payload = b"abcdefghij"
        chunks = forecast_capture.chunk_bytes(payload, chunk_bytes=3)
        self.assertEqual([chunk["index"] for chunk in chunks], [0, 1, 2, 3])
        self.assertEqual([chunk["size_bytes"] for chunk in chunks], [3, 3, 3, 1])
        self.assertEqual(chunks[0]["sha256"], hashlib.sha256(b"abc").hexdigest())

    def test_chunk_limit_rejects_larger_than_twenty_mib(self):
        with self.assertRaises(ValueError):
            forecast_capture.chunk_bytes(b"x", chunk_bytes=(20 * 1024 * 1024) + 1)

    def test_capture_writes_atomic_source_and_manifest_hash(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(forecast_capture, "fetch_bytes", return_value=(b"raw-source", forecast_capture.datetime(2026, 12, 12, tzinfo=forecast_capture.UTC))):
                result = forecast_capture.capture_source("https://example.gov/issued", Path(directory), filename="issued.json", chunk_size=4)
            self.assertEqual(Path(result["path"]).read_bytes(), b"raw-source")
            self.assertEqual(result["size_bytes"], 10)
            self.assertEqual(result["sha256"], hashlib.sha256(b"raw-source").hexdigest())
            self.assertEqual(sum(chunk["size_bytes"] for chunk in result["chunks"]), 10)


if __name__ == "__main__":
    unittest.main()
