import copy
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("build_map_layers", ROOT / "scripts" / "build_map_layers.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)


def layer():
    return {"type": "FeatureCollection", "features": [{"type": "Feature", "id": "curve-1", "properties": {"proxy_type": "VEG", "survey_year": 2024}, "geometry": {"type": "LineString", "coordinates": [[-70.39, 43.47], [-70.38, 43.48]]}}]}


class MapLayerTests(unittest.TestCase):
    def valid(self, role="historical_shoreline_proxy"):
        return MOD.validate(layer(), "mgs", role, "https://example.gov/layer", rights_status="public_reference")

    def test_valid_layer_preserves_role_crs_and_semantics(self):
        result = self.valid()
        self.assertEqual(result["status"], "available")
        self.assertEqual(result["crs"], "EPSG:4326 GeoJSON coordinates")
        self.assertIn("Historical geometry only", result["display_semantics"])

    def test_roles_remain_distinct(self):
        self.assertIn("Official warning", self.valid("official_warning_polygon")["display_semantics"])
        self.assertIn("Observed or reported", self.valid("observed_impact")["display_semantics"])
        self.assertNotEqual(self.valid("modeled_hazard_area")["display_semantics"], self.valid()["display_semantics"])

    def test_missing_malformed_and_wrong_scope_fail_closed(self):
        malformed = MOD.validate({}, "mgs", "historical_shoreline_proxy", "https://example.gov/layer")
        wrong = copy.deepcopy(layer()); wrong["features"][0]["geometry"]["coordinates"][0] = [-80, 43]
        self.assertEqual(malformed["status"], "invalid")
        self.assertIn("outside", MOD.validate(wrong, "mgs", "historical_shoreline_proxy", "https://example.gov/layer")["reason"])

    def test_duplicate_features_forbidden_and_hazard_precision_rejected(self):
        duplicate = layer(); duplicate["features"].append(copy.deepcopy(duplicate["features"][0]))
        precise = layer(); precise["features"][0]["properties"]["flood_depth"] = 3
        self.assertIn("duplicated", MOD.validate(duplicate, "mgs", "historical_shoreline_proxy", "https://example.gov/layer")["reason"])
        self.assertIn("precision", MOD.validate(precise, "mgs", "historical_shoreline_proxy", "https://example.gov/layer")["reason"])

    def test_byte_feature_vertex_and_rights_budgets_are_bounded(self):
        self.assertIn("byte", MOD.validate(layer(), "mgs", "historical_shoreline_proxy", "https://example.gov/layer", max_bytes=2)["reason"])
        self.assertIn("feature", MOD.validate(layer(), "mgs", "historical_shoreline_proxy", "https://example.gov/layer", max_features=0)["reason"])
        self.assertIn("rights", MOD.validate(layer(), "mgs", "historical_shoreline_proxy", "https://example.gov/layer", rights_status="unknown")["reason"])

    def test_missing_and_malformed_files_are_unavailable(self):
        kwargs = {"source_id": "mgs", "source_role": "historical_shoreline_proxy", "source_url": "https://example.gov/layer"}
        self.assertEqual(MOD.load(Path("/not/a/layer.json"), **kwargs)["status"], "unavailable")
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "layer.json"; path.write_text("{bad", encoding="utf-8")
            self.assertEqual(MOD.load(path, **kwargs)["status"], "unavailable")

    def test_campaign_shoreline_subset_is_source_bounded_and_populated(self):
        result = MOD.load(ROOT / "data/map-layers/mgs-shoreline-saco-bay.geojson", source_id="mgs-beach-mapping", source_role="historical_shoreline_proxy", source_url="https://services1.arcgis.com/RbMX0mRVOFNTdLzd/ArcGIS/rest/services/MGS_Beach_Mapping/FeatureServer", rights_status="public_reference", max_features=10, max_vertices=100)
        self.assertEqual(result["status"], "available")
        self.assertEqual(result["feature_count"], 4)
        self.assertEqual(result["vertex_count"], 40)


if __name__ == "__main__":
    unittest.main()
