import datetime as dt
import importlib.util
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("fetch_wave_runup", ROOT / "scripts" / "fetch_wave_runup.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)
UTC = dt.timezone.utc

PRODUCT = {
    "id": "example-product",
    "productName": "Hydro-Met Data Report Part 9",
    "issuanceTime": "2026-11-30T21:11:00+00:00",
    "productText": """TOTAL WATER LEVEL FORECAST
:  ALL WATER LEVELS IN FEET ABOVE MEAN LOWER LOW WATER
:  CAMP ELLIS ME - WAVE RUNUP SITE
:THESE TABLES ARE NOT VALID FOR LONG PERIOD SWELL EVENTS.
.E CAMP_ELLIS_SPLASHOVER 1130 Z DH21/DC2611302111/HMIFEZ/DIH1/
.E1 10.9/ 9.5/ M/ 4.4/
.E2  1.9/ 0.0/-0.7/-0.3/
:  NEXT SITE
""",
}


class CampEllisRR9Tests(unittest.TestCase):
    def test_parser_preserves_hourly_mllw_forecast_without_relabeling_it_as_runup(self):
        result = MOD.parse_product(PRODUCT, dt.datetime(2026, 11, 30, 21, 20, tzinfo=UTC))
        self.assertEqual(result["source_status"]["status"], "available")
        self.assertEqual(result["measurement"]["vertical_datum"], "Mean Lower Low Water (MLLW)")
        self.assertEqual(result["measurement"]["temporal_resolution"], "1 hour")
        self.assertEqual(result["measurement"]["official_label"], "Total Water Level Forecast")
        self.assertIn("does not treat this as an observed", result["measurement"]["interpretation"])
        self.assertEqual(len(result["series"]), 7)
        self.assertEqual(result["series"][0], {"time": "2026-11-30T21:00:00Z", "total_water_ft_mllw": 10.9})
        self.assertEqual(result["series"][-1]["time"], "2026-11-31T04:00:00Z".replace("11-31", "12-01"))
        self.assertEqual(result["summary"]["peak_ft_mllw"], 10.9)
        self.assertEqual(result["summary"]["forecast_hours"], 8)

    def test_missing_site_is_never_reported_as_a_zero_or_normal_forecast(self):
        product = dict(PRODUCT, productText="TOTAL WATER LEVEL FORECAST\n.E OTHER 1130 Z DH21/DC2611302111/HMIFEZ/DIH1/\n.E1 1.0/\n")
        result = MOD.parse_product(product)
        self.assertEqual(result["source_status"]["status"], "missing")
        self.assertEqual(result["series"], [])
        self.assertIsNone(result["summary"]["peak_ft_mllw"])

    def test_malformed_values_are_ignored_without_shifting_the_hourly_clock(self):
        product = dict(PRODUCT, productText=PRODUCT["productText"].replace("10.9/ 9.5/ M/ 4.4", "10.9/not-a-number/M/4.4"))
        result = MOD.parse_product(product)
        self.assertEqual([row["time"] for row in result["series"][:2]], ["2026-11-30T21:00:00Z", "2026-12-01T00:00:00Z"])


if __name__ == "__main__":
    unittest.main()
