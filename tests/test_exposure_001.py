import json
import tempfile
import unittest
from pathlib import Path

from scripts.build_exposure_001 import compact_road, normalize, validate_features


class Exposure001Tests(unittest.TestCase):
    def test_stable_ids_and_source_roles(self):
        feature = {"geometry": {"type": "Point", "coordinates": [-70.3, 43.5]}, "properties": {"brdgno": "123", "OBJECTID": 9, "link_id": 77}}
        normalized = normalize(feature, "SRC", "bridge")
        self.assertEqual(normalized["properties"]["asset_id"], "mainedot:bridge:123")
        self.assertEqual(normalized["properties"]["record_role"], "public_inventory_record")

    def test_missing_geometry_is_rejected(self):
        result = validate_features([{"properties": {"asset_id": "x"}, "geometry": None}])
        self.assertFalse(result["valid"])
        self.assertEqual(result["geometry_missing"], ["x"])

    def test_road_context_does_not_claim_exposure(self):
        road = compact_road({"geometry": {"type": "LineString", "coordinates": [[-70.3, 43.5], [-70.31, 43.51]]}, "properties": {"link_id": 1, "strtname": "TEST"}})
        self.assertEqual(road["properties"]["asset_category"], "public_road_context")
        self.assertEqual(road["properties"]["current_status"], "not_inferred")


if __name__ == "__main__":
    unittest.main()
