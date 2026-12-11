import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("une_usgs", ROOT / "scripts/une_usgs.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class UneUsgsTests(unittest.TestCase):
    def test_parser_requires_camp_ellis_site_identity_and_preserves_native_fields(self):
        payload = {"value": {"timeSeries": [{"sourceInfo": {"siteCode": [{"value": MODULE.SITE_ID}], "siteName": "Camp Ellis", "geoLocation": {"geogLocation": {"latitude": 43.0, "longitude": -70.0}}}, "variable": {"variableCode": [{"value": "00065"}], "variableName": "Gage height", "unit": {"unitCode": "ft"}}, "values": [{"value": [{"dateTime": "2026-12-11T12:00:00-05:00", "value": "4.2", "qualifiers": ["A"]}]}]}]}}
        result = MODULE.parse_nwis_json(payload)
        self.assertEqual(result["status"], "available")
        self.assertEqual(result["site_id"], MODULE.SITE_ID)
        self.assertEqual(result["observations"][0]["observed_at"], "2026-12-11T17:00:00Z")
        self.assertEqual(result["observations"][0]["native_value"], "4.2")
        self.assertEqual(result["observations"][0]["unit"], "ft")
        self.assertEqual(result["site_metadata"]["site_name"], "Camp Ellis")
        self.assertFalse(result["thresholds"]["portland_thresholds_applied"])

    def test_wrong_site_and_empty_series_fail_closed(self):
        wrong = {"value": {"timeSeries": [{"sourceInfo": {"siteCode": [{"value": "8418150"}]}, "variable": {}, "values": []}]}}
        self.assertEqual(MODULE.parse_nwis_json(wrong)["status"], "unavailable")
        self.assertEqual(MODULE.parse_nwis_json({})["observations"], [])

    def test_missing_native_metadata_fails_closed(self):
        payload = {"value": {"timeSeries": [{"sourceInfo": {"siteCode": [{"value": MODULE.SITE_ID}]}, "variable": {}, "values": [{"value": [{"dateTime": "2026-12-11T12:00:00-05:00", "value": "4.2"}]}]}]}}
        self.assertEqual(MODULE.parse_nwis_json(payload)["status"], "unavailable")

    def test_ogc_parser_preserves_provisional_observation_and_geometry(self):
        payload = {"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {"monitoring_location_id": "USGS-" + MODULE.SITE_ID, "parameter_code": "00065", "statistic_id": "00011", "time": "2026-12-11T00:00:00+00:00", "value": "-3.87", "unit_of_measure": "ft", "approval_status": "Provisional", "qualifier": None, "time_series_id": "series"}, "geometry": {"type": "Point", "coordinates": [-70.3817, 43.46162777777778]}}]}
        result = MODULE.parse_ogc_json(payload, source_url="https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items")
        self.assertEqual(result["status"], "available")
        self.assertEqual(result["observations"][0]["approval_status"], "Provisional")
        self.assertFalse(result["observations"][0]["qualified"])
        self.assertEqual(result["site_metadata"]["coordinates"]["longitude"], -70.3817)
        self.assertFalse(result["thresholds"]["portland_thresholds_applied"])


if __name__ == "__main__":
    unittest.main()
