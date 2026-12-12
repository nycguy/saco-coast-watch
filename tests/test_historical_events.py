import importlib.util
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("historical_events", ROOT / "scripts/analyze_historical_events.py")
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class HistoricalEventTests(unittest.TestCase):
    def test_offset_free_noaa_timestamp_is_explicitly_utc(self):
        parsed = MODULE.parse_time("2024-01-13 17:06")
        self.assertEqual(parsed.tzinfo, timezone.utc)
        self.assertEqual(parsed.isoformat(), "2024-01-13T17:06:00+00:00")

    def test_cluster_preserves_episode_level_timing(self):
        start = datetime(2024, 1, 10, 13, 0, tzinfo=timezone.utc)
        second = datetime(2024, 1, 13, 10, 0, tzinfo=timezone.utc)
        observed = {
            start: 13.0,
            start + timedelta(minutes=6): 13.5,
            start + timedelta(minutes=12): 11.8,
            second: 14.0,
            second + timedelta(minutes=6): 14.5,
            second + timedelta(minutes=12): 11.8,
        }
        predicted = {key: 11.0 for key in observed}
        camp = {
            start + timedelta(minutes=6): {"value": 8.0},
            second: {"value": 9.0},
        }
        events, episodes = MODULE.build_events(observed, predicted, camp, expected=360)
        self.assertEqual(len(episodes), 2)
        self.assertEqual(len(events), 1)
        self.assertIsNone(events[0]["peak_timing_difference_minutes"])
        self.assertEqual(episodes[0]["peak_timing_difference_minutes"], 0.0)
        self.assertEqual(episodes[1]["peak_timing_difference_minutes"], -6.0)

    def test_duration_does_not_bridge_long_missing_gap(self):
        start = datetime(2024, 1, 1, tzinfo=timezone.utc)
        rows = [(start, 12.2), (start + timedelta(minutes=6), 12.1), (start + timedelta(hours=2), 12.4)]
        self.assertAlmostEqual(MODULE.duration_above(rows, 12.0, 360), 720.0)


if __name__ == "__main__":
    unittest.main()
