import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("build_beach_geometry", ROOT / "scripts" / "build_beach_geometry.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


class BeachGeometryTests(unittest.TestCase):
    def test_endpoint_bearing_is_normalized(self):
        self.assertAlmostEqual(MOD.bearing_deg([-70.0, 43.0], [-70.1, 43.0]), 270.0, places=1)

    def test_surveyed_layer_preserves_metadata_and_limits_interpretation(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "layer.json"
            path.write_text(json.dumps({"type": "FeatureCollection", "features": [{"id": 7, "geometry": {"type": "LineString", "coordinates": [[-70, 43], [-70.1, 43]]}, "properties": {"Beach_Name": "Test", "Survey_Year": 2020, "Shore_Type": "VEG"}}]}), encoding="utf-8")
            result = MOD.load(path)
        self.assertEqual(result["status"], "available")
        self.assertEqual(result["segments"][0]["survey_year"], 2020)
        self.assertIn("not a shoreline normal", result["segments"][0]["interpretation"])

    def test_missing_or_invalid_layer_is_unavailable(self):
        self.assertEqual(MOD.load(Path("/not/a/layer.json"))["status"], "unavailable")
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "layer.json"
            path.write_text('{"type":"Point"}', encoding="utf-8")
            self.assertEqual(MOD.load(path)["status"], "unavailable")


if __name__ == "__main__":
    unittest.main()
