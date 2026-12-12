import datetime as dt
import urllib.error
import unittest

from scripts.coastal_operational_adapters import (
    parse_ndbc_text,
    parse_neracoos_erddap,
    parse_noaa_predictions,
    parse_noaa_water,
    parse_nws_grid,
    parse_nws_marine,
    parse_usgs_continuous,
    fetch_noaa_portland,
    recover_last_known_good,
)
from scripts.neracoos_erddap import ERDDAPConnector


NOW = dt.datetime(2026, 12, 12, 12, 0, tzinfo=dt.timezone.utc)


class OperationalAdapterTests(unittest.TestCase):
    def test_noaa_water_preserves_datum_quality_and_freshness(self):
        doc = {
            "metadata": {"id": "8418150", "name": "Portland"},
            "data": [
                {"t": "2026-12-12 11:54", "v": "8.301", "s": "0.052", "f": "1,0,0,0", "q": "p"},
                {"t": "2026-12-12 12:00", "v": "M", "q": "p"},
            ],
        }
        result = parse_noaa_water(doc, retrieved_at=NOW)
        self.assertEqual(result["source_status"]["status"], "available")
        self.assertEqual(result["freshness"]["status"], "fresh")
        self.assertEqual(result["records"][0]["vertical_reference"], "MLLW")
        self.assertEqual(result["records"][0]["quality_flag"], "1,0,0,0")
        self.assertEqual(len(result["records"]), 1)

    def test_noaa_water_rejects_station_substitution_and_datum_change(self):
        doc = {"metadata": {"id": "8419870"}, "data": [{"t": "2026-12-12 11:54", "v": "2.0"}]}
        result = parse_noaa_water(doc, datum="NAVD88", retrieved_at=NOW)
        self.assertEqual(result["source_status"]["status"], "malformed")
        self.assertEqual([c["status"] for c in result["quality"]["checks"]], ["fail", "fail", "pass"])

    def test_noaa_predictions_are_role_safe_and_missing_values_are_ignored(self):
        doc = {"predictions": [{"t": "2026-12-12 17:53", "v": "9.43", "type": "H"}, {"t": "2026-12-12 18:01", "v": "M", "type": "L"}, {"t": "bad", "v": "1", "type": "H"}]}
        result = parse_noaa_predictions(doc, retrieved_at=NOW)
        self.assertEqual(result["source_status"]["status"], "available")
        self.assertEqual(result["records"][0]["data_role"], "predicted")
        self.assertEqual(result["records"][0]["prediction_type"], "H")
        self.assertEqual(len(result["records"]), 1)

    def test_nws_grid_keeps_native_intervals_and_model_role(self):
        doc = {"id": "https://api.weather.gov/gridpoints/GYX/70,49", "properties": {"updateTime": "2026-12-12T11:19:10Z", "waveHeight": {"uom": "wmoUnit:m", "values": [{"validTime": "2026-12-12T05:00:00Z/PT8H", "value": 0.6096}]}, "wavePeriod": {"uom": "wmoUnit:s", "values": [{"validTime": "2026-12-12T05:00:00Z/PT3H", "value": 6}]}}}
        result = parse_nws_grid(doc, retrieved_at=NOW)
        self.assertEqual(result["source_status"]["status"], "available")
        self.assertEqual(result["source"]["role"], "modeled")
        self.assertEqual(result["records"][0]["valid_end_utc"], "2026-12-12T13:00:00Z")
        self.assertEqual(result["geography"]["region_ids"], ["saco-bay"])

    def test_nws_marine_alerts_are_reported_and_zone_is_not_a_beach_measurement(self):
        zone = {"id": "https://api.weather.gov/zones/forecast/ANZ154", "properties": {"id": "ANZ154", "name": "Coastal Waters from Cape Elizabeth, ME to Merrimack River, MA out 25 NM"}}
        alerts = {"features": [{"id": "alert-1", "properties": {"event": "Small Craft Advisory", "severity": "Minor", "effective": "2026-12-12T02:24:00Z", "expires": "2026-12-12T21:00:00Z", "headline": "Advisory"}}]}
        result = parse_nws_marine(zone, alerts, retrieved_at=NOW)
        self.assertEqual(result["source_status"]["status"], "available")
        self.assertEqual(result["geography"]["zone_id"], "ANZ154")
        self.assertEqual(result["records"][1]["event"], "Small Craft Advisory")
        self.assertIn("marine zone", result["source"]["product"])

    def test_ndbc_malformed_and_fresh_paths(self):
        raw = "#YY MM DD hh mm WDIR WSPD GST WVHT DPD APD MWD\n2026 12 12 11 54 180 5.0 7.0 1.2 5.0 4.0 190\n"
        result = parse_ndbc_text(raw, "44007", retrieved_at=NOW)
        self.assertEqual(result["source_status"]["status"], "available")
        self.assertEqual(result["records"][0]["value"], 1.2)
        self.assertEqual(result["records"][0]["unit"], "m")
        malformed = parse_ndbc_text("not an NDBC response", "44007", retrieved_at=NOW)
        self.assertEqual(malformed["source_status"]["status"], "malformed")
        self.assertEqual(malformed["quality"]["status"], "unavailable")

    def test_usgs_filters_station_parameter_and_preserves_native_datum(self):
        doc = {"features": [
            {"properties": {"monitoring_location_id": "USGS-432742070225401", "parameter_code": "00065", "time": "2026-12-12T11:54:00Z", "value": "-3.4", "unit_of_measure": "ft", "approval_status": "Provisional"}},
            {"properties": {"monitoring_location_id": "USGS-01066000", "parameter_code": "00060", "time": "2026-12-12T11:54:00Z", "value": "10", "unit_of_measure": "ft3/s"}},
        ]}
        result = parse_usgs_continuous(doc, "432742070225401", retrieved_at=NOW)
        self.assertEqual(result["source_status"]["status"], "available")
        self.assertEqual(result["records"][0]["quality_state"], "Provisional")
        self.assertEqual(result["records"][0]["vertical_reference"], "native_gage_reference")
        self.assertEqual(len(result["records"]), 1)

    def test_neracoos_erddap_table_is_reusable_without_assuming_station_datum(self):
        doc = {"table": {"columnNames": ["time", "latitude", "longitude", "PRES"], "rows": [["2026-12-12T11:54:00Z", 43.4, -70.2, 1.2]]}}
        result = parse_neracoos_erddap(doc, "A01_met_all", {"latitude": "degrees_north", "longitude": "degrees_east", "PRES": "dbar"}, station="A01", retrieved_at=NOW)
        self.assertEqual(result["source_status"]["status"], "available")
        self.assertEqual(result["records"][0]["unit"], "degrees_north")
        self.assertEqual(result["records"][0]["variables"]["PRES"], 1.2)

    def test_stale_and_missing_states_are_explicit(self):
        old = {"metadata": {"id": "8418150"}, "data": [{"t": "2026-12-11 00:00", "v": "1.0"}]}
        stale = parse_noaa_water(old, retrieved_at=NOW, max_age_seconds=3600)
        self.assertEqual(stale["source_status"]["status"], "stale")
        missing = parse_noaa_water({"metadata": {"id": "8418150"}, "data": []}, retrieved_at=NOW)
        self.assertEqual(missing["source_status"]["status"], "missing")
        self.assertEqual(missing["freshness"]["status"], "unknown")

    def test_fetch_recovery_keeps_each_source_result_independent(self):
        calls = []

        def fetcher(url):
            calls.append(url)
            if "water_level" in url:
                return {"metadata": {"id": "8418150"}, "data": [{"t": "2026-12-12 11:54", "v": "1.0"}]}
            raise OSError("simulated prediction outage")

        result = fetch_noaa_portland("20261212", "20261213", retrieved_at=NOW, fetcher=fetcher)
        self.assertEqual(len(calls), 2)
        self.assertEqual(result["source_status"]["status"], "unavailable")
        self.assertEqual(result["observations"], {})

    def test_bounded_last_known_good_is_explicit_and_expires(self):
        previous = parse_noaa_water({"metadata": {"id": "8418150"}, "data": [{"t": "2026-12-12 11:54", "v": "1.0"}]}, retrieved_at=NOW - dt.timedelta(minutes=10))
        failed = {"schema_version": 1, "source_status": {"status": "unavailable", "detail": "timeout"}}
        recovered = recover_last_known_good(failed, previous, now=NOW)
        self.assertEqual(recovered["source_status"]["status"], "stale")
        self.assertTrue(recovered["recovery"]["used"])
        self.assertEqual(len(recovered["records"]), 1)
        expired_previous = parse_noaa_water({"metadata": {"id": "8418150"}, "data": [{"t": "2026-12-01 11:54", "v": "1.0"}]}, retrieved_at=NOW - dt.timedelta(days=2))
        expired = recover_last_known_good(failed, expired_previous, now=NOW)
        self.assertFalse(expired["recovery"]["used"])
        self.assertEqual(expired["recovery"]["status"], "expired_or_absent")


class ERDDAPConnectorTests(unittest.TestCase):
    def test_catalog_metadata_and_json_query_are_generic_and_provenanced(self):
        calls = []
        catalog = {"table": {"columnNames": ["Title", "Dataset ID"], "rows": [["* catalog *", "allDatasets"], ["B01 Waves", "B01_waves"]]}}
        metadata = {"table": {"columnNames": ["Row Type", "Variable Name", "Attribute Name", "Value"], "rows": [
            ["variable", "time", "", ""], ["variable", "significant_wave_height", "", ""],
            ["attribute", "NC_GLOBAL", "license", "free redistribution"],
        ]}}
        data = {"table": {"columnNames": ["time", "station", "significant_wave_height", "qartod_agg"], "rows": [
            ["2026-12-12T11:00:00Z", "B01", 1.2, 1],
            ["2026-12-12T11:00:00Z", "B01", 1.3, 3],
        ]}}

        def fetcher(url):
            calls.append(url)
            if "/info/index.json" in url:
                return json_bytes(catalog)
            if "/info/B01_waves/index.json" in url:
                return json_bytes(metadata)
            return json_bytes(data)

        connector = ERDDAPConnector(fetcher=fetcher, clock=lambda: NOW, cache_ttl_seconds=300)
        inventory = connector.discover_catalog()
        self.assertEqual(inventory["dataset_count"], 1)
        self.assertEqual(connector.discover_variables("B01_waves"), ["time", "significant_wave_height"])
        result = connector.query_normalized("B01_waves", ["time", "station", "significant_wave_height", "qartod_agg"], qc_fields=["qartod_agg"])
        self.assertEqual(result["source_status"]["status"], "available")
        self.assertEqual(result["record_count"], 1)
        self.assertEqual(result["records"][0]["observation_time_utc"], "2026-12-12T11:00:00Z")
        self.assertTrue(result["provenance"]["sha256"])
        connector.query_tabledap("B01_waves", ["time", "station", "significant_wave_height", "qartod_agg"], response_format="json")
        self.assertEqual(sum("/tabledap/" in call for call in calls), 1)

    def test_epoch_time_dedup_incremental_backfill_grid_and_cache_bound(self):
        calls = []
        grid_bytes = b"CDF fake fixture"

        def fetcher(url):
            calls.append(url)
            if "/griddap/" in url:
                return grid_bytes
            return b'{"table":{"columnNames":["time","station","value"],"rows":[[1797073200,"B01",2.0]]}}'

        connector = ERDDAPConnector(fetcher=fetcher, clock=lambda: NOW, max_cache_items=1)
        result = connector.query_incremental("B01_waves", ["time", "station", "value"], 1797070000, until=1797074000)
        self.assertEqual(result["records"][0]["observation_time_utc"], "2026-12-12T11:00:00Z")
        backfill = connector.historical_backfill("B01_waves", ["time", "station", "value"], NOW - dt.timedelta(hours=2), NOW, chunk_hours=1)
        self.assertEqual(len(backfill["chunks"]), 2)
        self.assertEqual(backfill["record_count"], 1)
        grid = connector.query_griddap("model_grid", "time[0:1]", response_format="netcdf")
        self.assertEqual(grid["bytes"], len(grid_bytes))
        self.assertGreaterEqual(len(calls), 3)

    def test_transport_retry_and_malformed_data_are_bounded(self):
        attempts = []
        sleeps = []

        def fetcher(url):
            attempts.append(url)
            if len(attempts) == 1:
                raise urllib.error.HTTPError(url, 429, "rate limited", {}, None)
            return b"not json"

        connector = ERDDAPConnector(fetcher=fetcher, retries=1, sleeper=sleeps.append, clock=lambda: NOW)
        result = connector.query_normalized("B01_waves", ["time"], max_age_seconds=60)
        self.assertEqual(result["source_status"]["status"], "unavailable")
        self.assertEqual(len(attempts), 2)
        self.assertEqual(len(sleeps), 1)


def json_bytes(value):
    import json
    return json.dumps(value).encode("utf-8")


if __name__ == "__main__":
    unittest.main()
