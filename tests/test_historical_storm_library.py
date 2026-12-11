import datetime as dt
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("historical", ROOT / "scripts/build_historical_storm_library.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class HistoricalStormLibraryTests(unittest.TestCase):
    def test_real_library_has_prioritized_events_and_explicit_gaps(self):
        document = json.loads((ROOT / "data/historical-storms.json").read_text(encoding="utf-8"))
        self.assertEqual(len(document["events"]), 4)
        self.assertTrue(all(event["water_level"] and event["astronomical_tide"] and event["departure"] for event in document["events"]))
        self.assertTrue(all(event["wave"]["status"] == "unavailable" and event["river"]["status"] == "unavailable" for event in document["events"]))
        self.assertTrue(all(event["documented_impacts"] for event in document["events"]))

    def test_departure_matches_nearest_hourly_prediction_within_bound(self):
        observed = [{"observed_at": "2024-01-10T12:00:00Z", "value_ft_mllw": 10.5}]
        predictions = [{"valid_at": "2024-01-10T12:00:00Z", "value_ft_mllw": 9.25}]
        result = MODULE.nearest_prediction(observed, predictions)
        self.assertEqual(result[0]["departure_ft"], 1.25)
        self.assertIn("nearest hourly", result[0]["method"])

    def test_offline_capture_does_not_fabricate_records(self):
        event = MODULE.acquire_event(MODULE.EVENTS[0], offline=True)
        self.assertEqual(event["water_level"], [])
        self.assertEqual(event["astronomical_tide"], [])
        self.assertEqual(event["wave"]["status"], "unavailable")
        self.assertEqual(event["river"]["status"], "unavailable")

    def test_source_identity_failure_isolated_from_other_products(self):
        now = dt.datetime(2026, 12, 11, tzinfo=MODULE.UTC)
        payloads = {
            "water_level": ({"metadata": {"id": "wrong", "name": "Wrong"}, "data": []}, "water", "hash"),
            "predictions": ({"predictions": [{"t": "2024-01-10 12:00", "v": "9.0"}]}, "pred", "hash"),
            "wind": ({"metadata": {"id": "8418150", "name": "Portland"}, "data": []}, "wind", "hash"),
            "air_pressure": ({"metadata": {"id": "8418150", "name": "Portland"}, "data": []}, "pressure", "hash"),
        }
        def fake(params):
            product = params["product"]
            return payloads[product]
        with mock.patch.object(MODULE, "get_json", side_effect=fake):
            event = MODULE.acquire_event(MODULE.EVENTS[2])
        water_source = next(item for item in event["sources"] if item["product"] == "water_level")
        prediction_source = next(item for item in event["sources"] if item["product"] == "predictions")
        self.assertEqual(water_source["status"], "unavailable")
        self.assertEqual(prediction_source["status"], "available")


if __name__ == "__main__":
    unittest.main()
