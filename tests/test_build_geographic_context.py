import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("geographic", ROOT / "scripts/build_geographic_context.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class GeographicContextTests(unittest.TestCase):
    def test_offline_context_keeps_beaches_and_explicit_unknowns(self):
        with tempfile.TemporaryDirectory() as directory:
            result = MOD.build(Path(directory) / "geographic-context.json", offline=True)
            self.assertEqual(len(result["beach_comparisons"]), 10)
            self.assertEqual(result["layers"]["historical_shorelines"]["feature_count"], 4)
            self.assertEqual(result["layers"]["marine_zones"]["status"], "unavailable")
            self.assertEqual(result["layers"]["coastal_structures"]["status"], "unavailable")

    def test_zone_feature_is_retained_as_authoritative_linked_geometry(self):
        zone = {"type": "Feature", "geometry": {"type": "MultiPolygon", "coordinates": [[[[ -70.4, 43.4 ], [ -70.3, 43.4 ], [ -70.3, 43.5 ], [ -70.4, 43.4 ]]]]}, "id": "ANZ154"}
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(MOD, "get_json", return_value=(zone, "a" * 64)):
                result = MOD.build(Path(directory) / "geographic-context.json")
            self.assertEqual(result["layers"]["marine_zones"]["status"], "available")
            self.assertEqual(result["sources"][1]["raw_sha256"], "a" * 64)
            self.assertTrue((Path(directory) / "map-layers/anz154-marine-zone.geojson").is_file())

    def test_proxy_bearing_is_not_exposure_claim(self):
        with tempfile.TemporaryDirectory() as directory:
            result = MOD.build(Path(directory) / "geographic-context.json", offline=True)
            old_orchard = next(item for item in result["layers"]["historical_shorelines"]["features"] if item["name"] == "Old Orchard")
            self.assertIsNotNone(old_orchard["orientation_bearing_deg"])
            self.assertIn("not validated wave exposure", old_orchard["orientation_status"])
            self.assertTrue(all(item["wave_exposure_status"] == "not_validated" for item in result["beach_comparisons"]))


if __name__ == "__main__":
    unittest.main()
