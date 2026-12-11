import copy
import datetime as dt
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("build_wave_intelligence", ROOT / "scripts" / "build_wave_intelligence.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)
NOW = dt.datetime(2026, 12, 11, 12, tzinfo=dt.timezone.utc)


def grid():
    start = "2026-12-11T10:00:00Z"
    return {
        "geometry": {"type": "Polygon", "coordinates": [[[-70.39, 43.47], [-70.35, 43.47], [-70.35, 43.50], [-70.39, 43.47]]]},
        "properties": {
            "updateTime": "2026-12-11T11:00:00Z",
            "waveHeight": {"uom": "wmoUnit:m", "values": [{"validTime": f"{start}/PT4H", "value": 0.6096}, {"validTime": "2026-12-11T14:00:00Z/PT4H", "value": 0}]},
            "wavePeriod": {"uom": "nwsUnit:s", "values": [{"validTime": f"{start}/PT8H", "value": 8}]},
            "wavePeriod2": {"uom": "nwsUnit:s", "values": [{"validTime": f"{start}/PT8H", "value": 4}]},
            "waveDirection": {"values": []},
        },
    }


class WaveIntelligenceTests(unittest.TestCase):
    def test_native_height_and_period_lanes_preserve_intervals_and_units(self):
        result = MOD.parse(grid(), NOW)
        self.assertEqual(result["status"], "available")
        self.assertEqual([lane["id"] for lane in result["lanes"]], ["wave_height", "wave_period", "wave_period_2"])
        self.assertEqual(result["lanes"][0]["points"][0]["value_ft"], 2.0)
        self.assertIn("wave_direction", result["unsupported_fields"])
        self.assertIn("No beach wave height", result["limitations"])
        self.assertEqual(result["derived_indicators"]["linear_wave_energy_density"]["status"], "available")
        self.assertGreater(result["derived_indicators"]["linear_wave_energy_density"]["points"][0]["value_j_m2"], 200)

    def test_zero_guidance_is_preserved_and_not_converted_to_missing(self):
        result = MOD.parse(grid(), NOW)
        heights = result["lanes"][0]["points"]
        self.assertEqual(heights[-1]["value"], 0)
        self.assertEqual(heights[-1]["value_ft"], 0)
        self.assertEqual(result["lanes"][0]["endpoint_change"]["direction"], "falling")
        self.assertEqual(result["lanes"][0]["endpoint_change"]["sample_count"], 2)

    def test_endpoint_change_is_insufficient_without_two_intervals(self):
        document = grid()
        document["properties"]["wavePeriod"]["values"] = document["properties"]["wavePeriod"]["values"][:1]
        result = MOD.parse(document, NOW)
        period = next(lane for lane in result["lanes"] if lane["id"] == "wave_period")
        self.assertEqual(period["endpoint_change"]["status"], "insufficient_sample")
        self.assertEqual(period["endpoint_change"]["direction"], "unavailable")

    def test_endpoint_change_tolerance_reports_steady_without_smoothing(self):
        document = grid()
        document["properties"]["waveHeight"]["values"][1]["value"] = 0.62
        result = MOD.parse(document, NOW)
        height = next(lane for lane in result["lanes"] if lane["id"] == "wave_height")
        self.assertEqual(height["endpoint_change"]["direction"], "steady")
        self.assertIn("no smoothing", height["endpoint_change"]["method"])

    def test_direction_unit_and_range_are_validated(self):
        document = grid()
        document["properties"]["waveDirection"] = {"uom": "wmoUnit:degree_(angle)", "values": [{"validTime": "2026-12-11T10:00:00Z/PT4H", "value": 361}]}
        self.assertEqual(MOD.parse(document, NOW)["status"], "unavailable")

    def test_direction_is_not_summarized_as_linear_endpoint_change(self):
        document = grid()
        document["properties"]["waveDirection"] = {
            "uom": "wmoUnit:degree_(angle)",
            "values": [
                {"validTime": "2026-12-11T10:00:00Z/PT4H", "value": 350},
                {"validTime": "2026-12-11T14:00:00Z/PT4H", "value": 10},
            ],
        }
        result = MOD.parse(document, NOW)
        direction = next(lane for lane in result["lanes"] if lane["id"] == "wave_direction")
        self.assertEqual(direction["endpoint_change"]["status"], "not_applicable")
        self.assertEqual(direction["endpoint_change"]["direction"], "unavailable")
        self.assertIn("circular", direction["endpoint_change"]["method"])

    def test_missing_directional_and_partition_fields_are_explicit(self):
        document = grid()
        document["properties"].pop("wavePeriod2")
        document["properties"].pop("waveDirection")
        result = MOD.parse(document, NOW)
        self.assertIn("wave_period_2", result["unsupported_fields"])
        self.assertIn("wave_direction", result["unsupported_fields"])
        self.assertNotIn("wave_direction", [lane["id"] for lane in result["lanes"]])

    def test_stale_future_and_malformed_coverage_fail_closed(self):
        stale = grid(); stale["properties"]["updateTime"] = "2026-12-10T00:00:00Z"
        future = grid(); future["properties"]["updateTime"] = "2026-12-11T13:00:00Z"
        malformed = grid(); malformed["geometry"] = {"type": "Point", "coordinates": [-70.3, 43.5]}
        self.assertEqual(MOD.parse(stale, NOW)["status"], "stale")
        self.assertIn("future", MOD.parse(future, NOW)["reason"])
        self.assertEqual(MOD.parse(malformed, NOW)["status"], "unavailable")

    def test_malformed_interval_duplicate_and_wrong_units_fail_closed(self):
        malformed = grid(); malformed["properties"]["waveHeight"]["values"][0]["validTime"] = "not-an-interval"
        duplicate = grid(); duplicate["properties"]["wavePeriod"]["values"].append(copy.deepcopy(duplicate["properties"]["wavePeriod"]["values"][0]))
        wrong_unit = grid(); wrong_unit["properties"]["waveHeight"]["uom"] = "nwsUnit:s"
        self.assertEqual(MOD.parse(malformed, NOW)["status"], "unavailable")
        self.assertIn("duplicate", MOD.parse(duplicate, NOW)["reason"])
        self.assertIn("unexpected native unit", MOD.parse(wrong_unit, NOW)["reason"])

    def test_horizon_excludes_distant_intervals_without_extrapolation(self):
        document = grid()
        document["properties"]["waveHeight"]["values"].append({"validTime": "2026-12-15T00:00:00Z/PT4H", "value": 9})
        result = MOD.parse(document, NOW, horizon_hours=72)
        self.assertNotIn("2026-12-15T00:00:00Z", [point["valid_at"] for point in result["lanes"][0]["points"]])

    def test_missing_and_malformed_files_are_unavailable(self):
        self.assertEqual(MOD.load(Path("/not/a/wave-grid.json"), NOW)["status"], "unavailable")
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "grid.json"
            path.write_text("{bad", encoding="utf-8")
            self.assertEqual(MOD.load(path, NOW)["status"], "unavailable")


if __name__ == "__main__":
    unittest.main()
