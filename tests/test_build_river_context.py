import datetime as dt
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("build_river_context", ROOT / "scripts" / "build_river_context.py")
MOD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MOD)
UTC = dt.timezone.utc
NOW = dt.datetime(2026, 12, 11, 1, 0, tzinfo=UTC)
START = dt.datetime(2026, 12, 10, 0, tzinfo=UTC)
END = dt.datetime(2026, 12, 11, 1, tzinfo=UTC)


def feature(parameter, stamp, value, unit, approval="Provisional", feature_id=None, station=MOD.STATION_ID):
    return {"type": "Feature", "id": feature_id or f"{parameter}-{stamp}", "properties": {
        "monitoring_location_id": station, "parameter_code": parameter, "time": stamp,
        "value": value, "unit_of_measure": unit, "approval_status": approval,
        "qualifier": ["ESTIMATED"] if parameter == MOD.DISCHARGE else None,
    }}


def page(features, next_link=None):
    links = []
    if next_link:
        links.append({"rel": "next", "href": next_link})
    return {"type": "FeatureCollection", "features": features, "links": links}


def snapshot(pages, metadata=None, retrieved="2026-12-11T00:55:00Z"):
    return {
        "retrieved_at": retrieved,
        "request": {"start": "2026-12-10T00:00:00Z", "end": "2026-12-11T01:00:00Z"},
        "metadata": metadata or {"id": MOD.STATION_ID, "name": MOD.STATION_NAME, "latitude": 43.8081, "longitude": -70.7817, "altitude_ft_navd88": 262.92},
        "pages": pages,
    }


class RiverContextTests(unittest.TestCase):
    def test_bounded_url_is_canonical_and_explicit(self):
        url = MOD.bounded_url(START, END)
        self.assertIn("/ogcapi/v1/collections/continuous/items", url)
        self.assertIn("monitoring_location_id=USGS-01066000", url)
        self.assertIn("datetime=2026-12-10T00%3A00%3A00Z%2F2026-12-11T01%3A00%3A00Z", url)

    def test_pagination_accepts_only_allowlisted_https_ogc_links(self):
        good = "https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items?cursor=x"
        self.assertEqual(MOD.safe_next(good), good)
        for bad in ("http://api.waterdata.usgs.gov/ogcapi/v1/x", "https://evil.example/ogcapi/v1/x", "https://api.waterdata.usgs.gov/other"):
            self.assertIsNone(MOD.safe_next(bad))

    def test_pages_preserve_discharge_stage_units_and_provisional_flags(self):
        payload = page([
            feature(MOD.DISCHARGE, "2026-12-11T00:45:00Z", "3010", "ft^3/s"),
            feature(MOD.STAGE, "2026-12-11T00:45:00Z", "4.56", "ft"),
        ])
        result = MOD.parse_pages([payload], START, END, NOW)
        self.assertEqual(result["status"], "available")
        self.assertEqual(len(result["records"]), 2)
        stage = next(row for row in result["records"] if row["parameter_code"] == MOD.STAGE)
        self.assertEqual(stage["vertical_datum"], "station_gage_datum")
        self.assertEqual(stage["approval_status"], "Provisional")

    def test_two_pages_deduplicate_exact_observation_and_keep_next_link(self):
        row = feature(MOD.DISCHARGE, "2026-12-11T00:45:00Z", 3010, "ft^3/s", feature_id="one")
        duplicate = feature(MOD.DISCHARGE, "2026-12-11T00:45:00Z", 3010, "ft^3/s", feature_id="two")
        next_url = "https://api.waterdata.usgs.gov/ogcapi/v1/collections/continuous/items?cursor=two"
        result = MOD.parse_pages([page([row], next_url), page([duplicate])], START, END, NOW)
        self.assertEqual(len(result["records"]), 1)
        self.assertEqual(result["duplicate_count"], 1)
        self.assertEqual(result["next_links"], [next_url])

    def test_conflicting_duplicate_is_unavailable(self):
        a = feature(MOD.STAGE, "2026-12-11T00:45:00Z", 4.5, "ft")
        b = feature(MOD.STAGE, "2026-12-11T00:45:00Z", 4.6, "ft")
        result = MOD.parse_pages([page([a]), page([b])], START, END, NOW)
        self.assertEqual(result["status"], "unavailable")
        self.assertIn("conflicting duplicate", result["reason"])

    def test_empty_stale_malformed_and_wrong_station_are_not_zero(self):
        empty = MOD.parse_pages([page([])], START, END, NOW)
        malformed = MOD.parse_pages([{"not": "geojson"}], START, END, NOW)
        wrong = MOD.parse_pages([page([feature(MOD.DISCHARGE, "2026-12-11T00:45:00Z", 1, "ft^3/s", station="USGS-99999999")])], START, END, NOW)
        self.assertEqual(empty["status"], "unavailable")
        self.assertEqual(malformed["status"], "unavailable")
        self.assertEqual(wrong["status"], "unavailable")
        self.assertEqual(empty["records"], [])

    def test_invalid_unit_future_and_out_of_window_rows_are_rejected(self):
        payload = page([
            feature(MOD.STAGE, "2026-12-11T00:45:00Z", 4.5, "m"),
            feature(MOD.STAGE, "2026-12-11T02:00:00Z", 4.5, "ft"),
            feature(MOD.STAGE, "2026-12-09T23:45:00Z", 4.5, "ft"),
        ])
        result = MOD.parse_pages([payload], START, END, NOW)
        self.assertEqual(result["records"], [])
        self.assertEqual(len(result["rejected"]), 3)

    def test_snapshot_returns_fresh_bounded_context_without_estuary_claim(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "river-context.json"
            path.write_text(json.dumps(snapshot([page([
                feature(MOD.DISCHARGE, "2026-12-11T00:45:00Z", 3010, "ft^3/s"),
                feature(MOD.STAGE, "2026-12-11T00:45:00Z", 4.56, "ft"),
            ])])), encoding="utf-8")
            result = MOD.build(path, NOW)
        self.assertEqual(result["status"], "available")
        self.assertIn("No estuary", result["limitation"])
        self.assertEqual(result["station"]["id"], MOD.STATION_ID)

    def test_snapshot_stale_or_wrong_identity_is_unavailable(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "river-context.json"
            path.write_text(json.dumps(snapshot([page([feature(MOD.STAGE, "2026-12-11T00:45:00Z", 4.56, "ft")])], retrieved="2026-12-10T00:00:00Z")), encoding="utf-8")
            stale = MOD.build(path, NOW)
            path.write_text(json.dumps(snapshot([page([])], metadata={"id": MOD.STATION_ID, "name": "Wrong River"})), encoding="utf-8")
            wrong = MOD.build(path, NOW)
        self.assertEqual(stale["status"], "unavailable")
        self.assertIn("stale", stale["reason"])
        self.assertEqual(wrong["status"], "unavailable")

    def test_missing_snapshot_is_explicitly_unavailable(self):
        result = MOD.build(Path("/not/a/real/river-context.json"), NOW)
        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(result["observations"], [])
        self.assertNotIn("value", result)

    def test_nwps_not_current_sentinel_is_unavailable_not_zero(self):
        response = {"usgsId": "01066000", "name": "Saco River at Cornish", "status": {"forecast": {"primary": -999, "secondary": -999, "floodCategory": "fcst_not_current", "validTime": "0001-01-01T00:00:00Z"}}}
        result = MOD.validate_nwps_forecast(response)
        self.assertEqual(result["status"], "unavailable")
        self.assertIn("not current", result["reason"])

    def test_nwps_wrong_station_is_rejected(self):
        result = MOD.validate_nwps_forecast({"usgsId": "01066001", "name": "Other River", "status": {"forecast": {}}})
        self.assertEqual(result["status"], "unavailable")
        self.assertIn("identity", result["reason"])


if __name__ == "__main__":
    unittest.main()
