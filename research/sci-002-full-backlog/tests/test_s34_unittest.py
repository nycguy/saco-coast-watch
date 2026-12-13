import json
import unittest
from pathlib import Path


RESULT = Path(__file__).parents[1] / "results" / "s34" / "s34-audit.json"


class S34AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audit = json.loads(RESULT.read_text())

    def test_source_ledger_is_compact_and_non_raw(self):
        ledger = {row["name"]: row for row in self.audit["source_ledger"]}
        self.assertEqual(ledger["roads"]["bytes"], 28238)
        self.assertTrue(all(row["raw_persisted"] is False for row in ledger.values()))

    def test_road_geometry_counts_and_length(self):
        road = self.audit["road_geometry_recomputation"]
        self.assertEqual((road["crs"], road["aoi_crs"], road["source_features"]), ("EPSG:26919", "EPSG:26919", 78))
        self.assertTrue(road["aoi_valid"])
        self.assertEqual(road["clipped_line_features"], 76)
        self.assertEqual(road["clipped_geometry_parts"], 85)
        self.assertAlmostEqual(road["total_clipped_centerline_length_m"], 7231.825, places=3)

    def test_disputed_road_values_are_visible(self):
        rows = {r["road_name"]: r for r in self.audit["road_value_comparisons"]}
        self.assertAlmostEqual(rows["Eagle Avenue"]["ledger_m_navd88"], 2.68, places=6)
        self.assertAlmostEqual(rows["Island View Avenue"]["ledger_m_navd88"], 2.90, places=6)
        self.assertEqual(rows["Island View Street"]["status"], "discrepancy")
        self.assertEqual(self.audit["road_profile_metadata"]["selected_profiles"], [])

    def test_protective_geometry_reprojection_and_vertical_nulls(self):
        p = self.audit["protective_geometry_recomputation"]
        self.assertEqual(p["reprojection"], "EPSG:4326 to EPSG:26919, always_xy")
        self.assertEqual(len(p["aoi_intersections"]), 1)
        self.assertAlmostEqual(p["aoi_intersections"][0]["intersection_area_m2"], 157.505, places=2)
        self.assertAlmostEqual(p["aoi_intersections"][0]["intersection_length_m"], 52.014, places=2)
        self.assertEqual(p["vertical_fields_observed"]["HEIGHT"], [None])

    def test_public_mgs_exhibit_boundary_is_explicit(self):
        mgs = self.audit["mgs_point_cloud_recomputation"]
        self.assertEqual(mgs["records"], 4906)
        self.assertFalse(mgs["required_fields_present"])
        self.assertEqual(mgs["missing_required_field_row_sample"], [2325])
        self.assertTrue(any(g["gate"] == "private-mgs-raw" for g in self.audit["gaps"]))

    def test_policy_keeps_external_writes_closed(self):
        self.assertFalse(self.audit["policy"]["external_correspondence"])
        self.assertFalse(self.audit["policy"]["github_writes"])
        self.assertFalse(self.audit["policy"]["service_queries"])


if __name__ == "__main__":
    unittest.main()
