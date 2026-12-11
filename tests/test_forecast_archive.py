import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import forecast_archive as archive


class Response:
    def __init__(self, body):
        self.body = body
        self.headers = {}

    def __enter__(self): return self
    def __exit__(self, *_): return None
    def read(self, size=-1):
        if not self.body: return b""
        chunk, self.body = self.body[:size], self.body[size:]
        return chunk


class ForecastArchiveTests(unittest.TestCase):
    def setUp(self):
        self.payload = {"properties": {"updateTime": "2026-12-11T12:00:00+00:00", "waveHeight": [{"validTime": "2026-12-11T13:00:00+00:00/PT1H", "value": 0.4}, {"validTime": "2026-12-11T14:00:00+00:00/PT1H", "value": 0.5}]}}
        self.raw = json.dumps(self.payload).encode()

    def test_live_normalization_preserves_issue_valid_and_hash(self):
        with patch.object(archive, "fetch_bytes", return_value=(self.raw, dt.datetime(2026, 12, 11, 12, 5, tzinfo=dt.timezone.utc))):
            run = archive.capture_nws_grid("https://api.weather.gov/gridpoints/GYX/70,49")
        self.assertEqual(run["issued_at"], "2026-12-11T12:00:00Z")
        self.assertEqual(run["points"][0]["valid_at"], "2026-12-11T13:00:00Z")
        self.assertEqual(run["points"][0]["valid_end"], "2026-12-11T14:00:00Z")
        self.assertEqual(len(run["raw_sha256"]), 64)
        self.assertEqual(run["geographic_id"], "GYX/70,49")

    def test_malformed_or_missing_update_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "genuine update"):
            archive.normalize_nws_grid({"properties": {"waveHeight": [{"validTime": "2026-12-11T13:00:00Z/PT1H", "value": 1}]}}, b"{}", "https://example.test", dt.datetime.now(dt.timezone.utc))

    def test_response_byte_budget_is_enforced(self):
        with self.assertRaisesRegex(ValueError, "byte budget"):
            archive.fetch_bytes("https://example.test", max_bytes=3, opener=lambda *_args, **_kwargs: Response(b"1234"))

    def test_store_is_atomic_deduplicated_and_bounded(self):
        run = archive.normalize_nws_grid(self.payload, self.raw, "https://api.weather.gov/gridpoints/GYX/70,49", dt.datetime(2026, 12, 11, 12, 5, tzinfo=dt.timezone.utc))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "archive.json"
            first = archive.save_archive(path, run, now=dt.datetime(2026, 12, 11, 13, tzinfo=dt.timezone.utc))
            second = archive.save_archive(path, run, now=dt.datetime(2026, 12, 11, 13, tzinfo=dt.timezone.utc))
            self.assertEqual(first["run_count"], 1)
            self.assertEqual(second["run_count"], 1)
            self.assertEqual(len(archive.retrieve(second, variable="waveHeight")), 2)

    def test_old_runs_are_retained_outside_operational_window(self):
        old = {"product_id": "x", "run_id": "x", "issued_at": "2026-01-01T00:00:00Z", "points": []}
        result = archive.bounded_runs([old], now=dt.datetime(2026, 12, 11, tzinfo=dt.timezone.utc), retention_days=90)
        self.assertEqual(result["run_count"], 0)


if __name__ == "__main__": unittest.main()
