import json
import tempfile
import unittest
from pathlib import Path

from shapely.geometry import mapping, Polygon

from building_geometry_audit import main


class BuildingAuditTests(unittest.TestCase):
    def test_union_and_score_are_deterministic(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            buildings = root / "buildings.json"
            aoi = root / "aoi.json"
            output = root / "result.json"
            buildings.write_text(json.dumps({
                "type": "FeatureCollection",
                "crs": {"properties": {"name": "EPSG:26919"}},
                "features": [
                    {"type": "Feature", "properties": {"VA_Score": 2}, "geometry": mapping(Polygon([(0,0),(2,0),(2,2),(0,2)]))},
                    {"type": "Feature", "properties": {"VA_Score": 3}, "geometry": mapping(Polygon([(1,0),(3,0),(3,1),(1,1)]))},
                ],
            }))
            aoi.write_text(json.dumps({"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {}, "geometry": mapping(Polygon([(-1,-1),(4,-1),(4,4),(-1,4)]))}]}))
            import sys
            old = sys.argv
            try:
                sys.argv = ["audit", "--buildings", str(buildings), "--aoi", str(aoi), "--output", str(output)]
                main()
            finally:
                sys.argv = old
            result = json.loads(output.read_text())
            self.assertEqual(result["geometry"]["exact_aoi_features"], 2)
            self.assertAlmostEqual(result["geometry"]["union_area_m2"], 5.0)
            self.assertEqual(result["geometry"]["overlap_residual_m2"], 1.0)


if __name__ == "__main__":
    unittest.main()
