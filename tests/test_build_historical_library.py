import copy
import datetime as dt
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("build_historical_library", ROOT / "scripts" / "build_historical_library.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


def event(event_id="storm-a", observed=True):
    item = {
        "schema_version": 1, "id": event_id, "name": "Test Coastal Storm", "start_at": "2022-12-23T00:00:00Z", "end_at": "2022-12-26T00:00:00Z", "lifecycle": "reviewed", "locations": ["Camp Ellis", "Southern Maine"], "hazards": ["coastal flooding"], "evidence": [{"role": "official_report", "url": "https://example.gov/report", "claim": "Regional official report claim.", "limitations": ["Regional report, not local depth."], "hash_status": "not_retained"}], "capture_completeness": "Report only; observations incomplete.", "revision": 1,
    }
    if observed:
        item["portland_observed_peak"] = {"station": "8418150", "vertical_datum": "MLLW", "value_ft": 13.716, "valid_at": "2022-12-23T15:24:00Z"}
        item["evidence"].append({"role": "observed", "url": "https://api.tidesandcurrents.noaa.gov/", "claim": "Portland fixed-window observation.", "limitations": ["Not a Saco depth."], "hash_status": "not_captured"})
    return item


class HistoricalLibraryTests(unittest.TestCase):
    def test_seed_loads_and_preserves_roles_and_incomplete_event(self):
        result = MOD.load_events(ROOT / "docs/campaign-12h/historical-library-seed.json")
        self.assertEqual(result["status"], "available")
        self.assertEqual(len(result["events"]), 7)
        self.assertIn("coastal-2024-jan-13", {event["id"] for event in result["events"]})
        self.assertIn("observed", {e["role"] for e in result["events"][0]["evidence"]})
        self.assertIsNone(next(e for e in result["events"] if e["id"] == "coastal-2012-oct").get("portland_observed_peak"))

    def test_search_filters_query_location_hazard_and_role(self):
        library = {"events": [event(), {**event("storm-b"), "name": "Other Event", "locations": ["Hampton Beach"], "hazards": ["erosion"]}]}
        self.assertEqual([e["id"] for e in MOD.search_events(library, query="coastal", location="Camp Ellis", hazard="flood", role="official_report")], ["storm-a"])
        self.assertEqual(MOD.search_events(library, location="missing"), [])

    def test_comparison_requires_same_portland_station_and_datum(self):
        library = {"events": [event(), event("no-observation", observed=False)]}
        result = MOD.compare_portland_peak(13.0, library)
        comparable = next(item for item in result["comparisons"] if item["event_id"] == "storm-a")
        self.assertEqual(comparable["delta_ft"], -0.72)
        self.assertEqual(next(item for item in result["comparisons"] if item["event_id"] == "no-observation")["status"], "not_comparable")
        self.assertEqual(MOD.compare_portland_peak(None, library)["status"], "unavailable")

    def test_malformed_duplicate_and_missing_hash_records_are_rejected(self):
        bad = event("bad")
        bad["evidence"][0].pop("hash_status")
        duplicate = event("good")
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "library.json"
            path.write_text(json.dumps({"events": [bad, duplicate, copy.deepcopy(duplicate)]}), encoding="utf-8")
            result = MOD.load_events(path)
        self.assertEqual(result["status"], "available")
        self.assertEqual([e["id"] for e in result["events"]], ["good"])
        self.assertTrue(any("missing source hash" in reason for reason in result["rejected"]))
        self.assertIn("duplicate event id", result["rejected"])

    def test_wrong_station_or_datum_metric_is_rejected(self):
        bad = event("bad")
        bad["portland_observed_peak"]["station"] = "USGS-01066000"
        valid, reason = MOD.validate_event(bad)
        self.assertFalse(valid)
        self.assertIn("station/datum", reason)


if __name__ == "__main__":
    unittest.main()
