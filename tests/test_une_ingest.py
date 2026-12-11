import importlib.util
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("une_ingest", ROOT / "scripts/une_ingest.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class UneIngestTests(unittest.TestCase):
    def test_fixture_preserves_offsets_qc_and_dst_distinctness(self):
        path = ROOT / "tests/fixtures/une/spotter-sample.csv"
        result = MODULE.parse_csv_file(path, station_id="Spotter_RamIsland", source_url="https://example.invalid/spotter-sample.csv")
        self.assertEqual(result["status"], "available")
        self.assertEqual(result["profile"]["rows_seen"], 5)
        self.assertEqual(result["profile"]["records"], 4)
        self.assertEqual(result["profile"]["rejected_rows"], 1)
        self.assertEqual(result["profile"]["interval_seconds_median"], 300.0)
        self.assertEqual(result["records"][0]["original_offset"], "-04:00")
        self.assertEqual(result["records"][1]["original_offset"], "-05:00")
        self.assertNotEqual(result["records"][0]["observed_at"], result["records"][1]["observed_at"])
        wave = result["records"][1]["values"]["significant_wave_height_m"]
        self.assertEqual(wave["quality"]["meaning"], "not_checked")
        self.assertFalse(wave["qualified"])
        missing = result["records"][2]["values"]["significant_wave_height_m"]
        self.assertEqual(missing["quality"]["meaning"], "missing")
        self.assertIsNone(missing["normalized"])

    def test_conflicting_duplicate_timestamp_is_rejected(self):
        raw = b"timestamp,value,value_qc\n2026-12-01T00:00:00+00:00,1.0,1\n2026-12-01T00:00:00+00:00,2.0,1\n"
        result = MODULE.parse_csv_bytes(raw, station_id="Marsh", source_url="https://example.invalid/marsh.csv")
        self.assertEqual(result["profile"]["records"], 1)
        self.assertEqual(result["duplicate_count"], 1)
        self.assertEqual(result["rejected_rows"][0]["reason"], "duplicate_timestamp_conflict")

    def test_missing_quality_column_is_not_promoted_to_good(self):
        raw = b"timestamp,value\n2026-12-01T00:00:00+00:00,1.0\n"
        result = MODULE.parse_csv_bytes(raw, station_id="BlueSonde_JordanPoint", source_url="https://example.invalid/jordan.csv")
        quality = result["records"][0]["values"]["value"]["quality"]
        self.assertEqual(quality["meaning"], "missing_flag")
        self.assertFalse(result["records"][0]["values"]["value"]["qualified"])

    def test_invalid_numeric_value_is_retained_but_not_qualified(self):
        raw = b"timestamp,Hs,Hs_qc\n2026-12-01T00:00:00+00:00,oops,1\n"
        result = MODULE.parse_csv_bytes(raw, station_id="Spotter_RamIsland", source_url="https://example.invalid")
        value = result["records"][0]["values"]["Hs"]
        self.assertEqual(value["normalized"], "oops")
        self.assertFalse(value["qualified"])

    def test_extra_csv_columns_are_rejected_without_crashing(self):
        raw = b"timestamp,Hs\n2026-12-01T00:00:00+00:00,1.0,unexpected\n"
        result = MODULE.parse_csv_bytes(raw, station_id="Spotter_RamIsland", source_url="https://example.invalid")
        self.assertEqual(result["records"], [])
        self.assertEqual(result["rejected_rows"][0]["reason"], "extra_csv_columns")

    def test_unavailable_source_is_explicit_and_not_zero(self):
        result = MODULE.unavailable_source("UNE_PORTAL", "https://data.iceandclimate.org/", "environment tunnel blocked")
        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(result["records"], [])
        self.assertIsNone(result["raw_sha256"])

    def test_oversized_file_fails_before_csv_interpretation(self):
        result = MODULE.parse_csv_bytes(b"timestamp,value\n" + b"x" * 50, station_id="Marsh", source_url="https://example.invalid/marsh.csv", max_bytes=10)
        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(result["rejected_rows"][0]["reason"], "file_exceeds_byte_budget")


if __name__ == "__main__":
    unittest.main()
