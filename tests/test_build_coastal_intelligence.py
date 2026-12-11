import datetime as dt
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("build_coastal_intelligence", ROOT / "scripts" / "build_coastal_intelligence.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)
UTC = dt.timezone.utc
AT = dt.datetime(2026, 12, 11, 12, 0, tzinfo=UTC)


def write(folder, name, value):
    (folder / name).write_text(json.dumps(value), encoding="utf-8")


class CoastalIntelligenceTests(unittest.TestCase):
    def base(self):
        return {
            "wind": {"stations": {"44007": {
                "wave_observed_at": "2026-12-11T11:40:00Z", "observed_at": "2026-12-11T11:40:00Z",
                "wave_height_ft": 6.0, "dominant_period_sec": 12.0, "average_period_sec": 10.0,
                "wave_direction_deg": 115,
            }}},
            "hazards": {
                "surf": {"max_surf_height_ft": 8.0, "issued_at": "2026-12-11T10:00:00Z"},
                "event_state": {"coastal_impact": {"windows": [{
                    "window_start": "2026-12-12T14:00:00Z", "window_end": "2026-12-12T17:00:00Z",
                    "high_tide_at": "2026-12-12T15:30:00Z", "astronomical_ft": 11.2,
                    "modeled_total_ft": 12.1, "onshore_component_mph": 18, "surf_context_ft": 8,
                }]}}
            },
            "rr9": {"source_status": {"status": "available"}, "series": [
                {"time": "2026-12-11T11:00:00Z", "total_water_ft_mllw": 14.0},
                {"time": "2026-12-11T13:00:00Z", "total_water_ft_mllw": 10.8},
                {"time": "2026-12-11T15:00:00Z", "total_water_ft_mllw": 11.9},
                {"time": "2026-12-13T10:00:00Z", "total_water_ft_mllw": 12.4},
            ]},
        }

    def test_future_windows_exclude_elapsed_rr9_peak_and_preserve_sources(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            values = self.base()
            for name, value in values.items():
                write(folder, {"rr9": "wave-runup", "wind": "wind", "hazards": "hazards"}[name] + ".json", value)
            result = MOD.build(folder, AT)
        self.assertEqual(result["forecast_windows"][0]["camp_ellis_total_water_peak_ft_mllw"], 11.9)
        self.assertEqual(result["forecast_windows"][1]["camp_ellis_total_water_peak_ft_mllw"], 12.4)
        self.assertEqual(result["offshore_observation"]["significant_wave_height_ft"], 6.0)
        self.assertEqual(result["offshore_observation"]["relative_energy_proxy_kw_m"], 16.4)
        self.assertEqual(len(result["impact_timeline"][0]["drivers"]), 4)
        self.assertNotIn("score", result["impact_timeline"][0])

    def test_missing_and_stale_data_never_becomes_zero_or_all_clear(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            values = self.base()
            values["wind"]["stations"]["44007"]["wave_height_ft"] = None
            values["wind"]["stations"]["44007"]["wave_observed_at"] = "2026-12-11T08:00:00Z"
            values["rr9"]["source_status"] = {"status": "missing"}
            for name, value in values.items():
                write(folder, {"rr9": "wave-runup", "wind": "wind", "hazards": "hazards"}[name] + ".json", value)
            result = MOD.build(folder, AT)
        self.assertIsNone(result["offshore_observation"]["significant_wave_height_ft"])
        self.assertEqual(result["offshore_observation"]["status"], "unavailable")
        self.assertTrue(all(source["status"] != "available" for source in result["sources"] if "RR9" in source["name"]))
        self.assertIn("Missing", result["methodology"]["missing_data"])

    def test_malformed_and_missing_files_are_qualified(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            write(folder, "wind.json", {"stations": {}})
            (folder / "hazards.json").write_text("{bad", encoding="utf-8")
            result = MOD.build(folder, AT)
        self.assertEqual(result["offshore_observation"]["status"], "unavailable")
        self.assertTrue(any(source["status"] == "malformed" for source in result["sources"]))
        self.assertTrue(any(source["status"] == "missing" for source in result["sources"]))

    def test_requested_location_set_and_qualitative_hampton_comparison(self):
        names = {item["name"] for item in MOD.BEACHES}
        self.assertEqual(names, {"Camp Ellis", "Ferry Beach", "Bay View Beach", "Kinney Shores", "Ocean Park", "Old Orchard Beach", "Pine Point", "Scarborough Beach", "Higgins Beach", "Hampton Beach, New Hampshire"})
        self.assertIn("qualitative", MOD.build(Path("/definitely/not/a/data/dir"), AT)["comparison"]["explanation"].lower())
        self.assertIn("Hampton", MOD.build(Path("/definitely/not/a/data/dir"), AT)["comparison"]["hampton_vs_saco_bay"])

    def test_geometry_context_is_optional_and_never_an_exposure_score(self):
        result = MOD.build(Path("/definitely/not/a/data/dir"), AT)
        self.assertEqual(result["geometry_context"]["status"], "unavailable")
        self.assertIn("geometry", result["methodology"])

    def test_unified_outlook_preserves_native_times_and_gaps(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            values = self.base()
            for name, value in values.items():
                write(folder, {"rr9": "wave-runup", "wind": "wind", "hazards": "hazards"}[name] + ".json", value)
            result = MOD.build(folder, AT)
        outlook = result["outlook"]
        rr9 = next(lane for lane in outlook["lanes"] if lane["id"] == "camp_ellis_rr9")
        surf = next(lane for lane in outlook["lanes"] if lane["id"] == "coastal_york_surf")
        self.assertEqual([point["valid_at"] for point in rr9["points"]], ["2026-12-11T13:00:00Z", "2026-12-11T15:00:00Z", "2026-12-13T10:00:00Z"])
        self.assertNotIn("valid_end", rr9["points"][1])
        self.assertEqual(surf["points"], [])
        self.assertIn("no timing is invented", surf["limitation"])
        self.assertEqual([h["id"] for h in outlook["horizons"]], ["next_24h", "next_72h"])
        self.assertNotIn("score", outlook)

    def test_unified_outlook_missing_inputs_are_unavailable_not_zero(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            write(folder, "wind.json", {"stations": {}})
            write(folder, "hazards.json", {})
            write(folder, "wave-runup.json", {"source_status": {"status": "missing"}, "series": []})
            result = MOD.build(folder, AT)
        self.assertTrue(all(lane["status"] == "unavailable" for lane in result["outlook"]["lanes"]))
        self.assertEqual(result["outlook"]["lanes"][0]["points"], [])


if __name__ == "__main__":
    unittest.main()
