import csv
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PROFILE = load("qualify_une_archives")
SUMMARY = load("build_une_qualification_evidence")


class UneQualificationTests(unittest.TestCase):
    def write_csv(self, path, rows):
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["timestamp", "wave_height_m", "wave_height_m_qc"])
            writer.writerows(rows)

    def test_daily_monthly_overlap_and_qc_are_separated(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "wave" / "Spotter_RamIsland"
            self.write_csv(root / "2026-12-01.csv", [
                ["2026-12-01T00:00:00-05:00", "1.25", "1"],
                ["2026-12-01T00:05:00-05:00", "1.30", "3"],
                ["2026-12-01T00:10:00-05:00", "", "9"],
            ])
            self.write_csv(root / "month_2026-12.csv", [
                ["2026-12-01T00:00:00-05:00", "1.25", ""],
                ["2026-12-01T00:05:00-05:00", "1.30", ""],
            ])
            result = PROFILE.qualify([Path(temp) / "wave"], None)
            station = result["stations"]["Spotter_RamIsland"]
            self.assertEqual(station["families"]["overlap"]["daily_monthly_timestamp_overlap"], 2)
            self.assertEqual(station["families"]["daily_quality_timing"]["median_interval_seconds"], 300.0)
            summary = SUMMARY.build(result)
            variable = summary["stations"]["Spotter_RamIsland"]["variables"]["wave_height_m"]
            self.assertEqual(variable["rows"], 3)
            self.assertEqual(variable["qualified_flag_1"], 1)
            self.assertEqual(summary["stations"]["Spotter_RamIsland"]["coverage"]["monthly_rows"], 2)

    def test_naive_timestamp_is_rejected_and_summary_has_no_values(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "wave" / "Spotter_BiddefordPool"
            self.write_csv(root / "2026-12-01.csv", [["2026-12-01T00:00:00", "1.25", "1"]])
            result = PROFILE.qualify([Path(temp) / "wave"], None)
            item = result["files"][0]
            self.assertEqual(item["malformed_timestamps"], 1)
            summary = SUMMARY.build(result)
            serialized = json.dumps(summary)
            self.assertNotIn("1.25", serialized)
            self.assertNotIn("raw_values", serialized)
            self.assertNotIn("drive_file_id", serialized)


if __name__ == "__main__":
    unittest.main()
