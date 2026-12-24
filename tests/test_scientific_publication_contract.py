"""Scientific source-to-publication numerical contract tests. No network or paid API."""
import importlib.util
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

wind = load("fetch_wind")
hazards = load("fetch_hazards")

class ScientificPublicationContract(unittest.TestCase):
    def test_ndbc_source_to_published_units(self):
        raw = ("#YY MM DD hh mm WDIR WSPD GST WVHT DPD APD MWD PRES PTDY ATMP WTMP\\n"
               "2026 12 24 20 10 150 14.0 20.0 3.5 8 6 136 1011.5 0.0 11.7 8.7\\n")
        result = wind.parse(raw, "44007")
        # The pipeline must preserve source time, wind direction and physical units.
        station = result[0] if isinstance(result, tuple) else result
        self.assertEqual(station["observed_at"], "2026-12-24T20:10:00Z")
        self.assertEqual(station["direction_deg"], 150)
        self.assertAlmostEqual(station["speed_mph"], 31.3, places=1)
        self.assertAlmostEqual(station["gust_mph"], 44.7, places=1)
        self.assertAlmostEqual(station["wave_height_ft"], 11.5, places=1)
        self.assertAlmostEqual(station["air_temp_f"], 53.1, places=1)

    def test_nws_forecast_unit_contract(self):
        self.assertAlmostEqual(hazards.parse_speed({"value": 36, "unitCode": "wmoUnit:km_h-1"}), 22.369356, places=3)
        self.assertAlmostEqual(hazards.parse_speed({"value": 10, "unitCode": "wmoUnit:m_s-1"}), 22.36936, places=3)
        self.assertAlmostEqual(hazards.parse_speed({"value": 20, "unitCode": "wmoUnit:kn"}), 23.01558896, places=3)
        self.assertEqual(hazards.parse_speed({"value": 24, "unitCode": "wmoUnit:mi_h-1"}), 24)
        for value in (None, {}, {"value": None, "unitCode": "wmoUnit:km_h-1"}, {"value": 10, "unitCode": "unknown"}, {"value": 10, "unitCode": ""}):
            self.assertIsNone(hazards.parse_speed(value))

if __name__ == "__main__":
    unittest.main()
