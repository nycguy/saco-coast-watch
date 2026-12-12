import hashlib
import importlib.util
import json
import tempfile
import unittest
from unittest import mock
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("build_platform_artifact", ROOT / "scripts/build_platform_artifact.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class Campaign3PlatformTests(unittest.TestCase):
    def test_region_registry_has_three_authoritative_station_identities(self):
        registry = json.loads((ROOT / "data/regions/v1.json").read_text(encoding="utf-8"))
        self.assertEqual(registry["default_region_id"], "saco-bay")
        self.assertEqual({region["id"] for region in registry["regions"]}, {"saco-bay", "new-hampshire-seacoast", "cape-cod"})
        self.assertEqual(registry["regions"][0]["water_level"]["station"], "8418150")
        self.assertEqual(registry["regions"][1]["water_level"]["station"], "8419870")
        self.assertEqual(registry["regions"][2]["water_level"]["station"], "8447930")
        self.assertNotEqual(registry["regions"][0]["water_level"]["thresholds_scope"], registry["regions"][1]["water_level"]["thresholds_scope"])

    def test_offline_build_is_complete_and_namespaced(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "artifact"
            manifest = MODULE.build(output, offline=True, now=MODULE.dt.datetime(2026, 12, 11, tzinfo=MODULE.UTC))
            self.assertEqual(manifest["product_id"], "coastal-intelligence-platform")
            self.assertEqual(manifest["release_boundary"], "development-only; no production target")
            for relative in ("index.html", "manifest.webmanifest", "push-sw.js", "controls.mjs", "data/regions/v1.json", "data/regions/saco-bay.json", "data/regions/new-hampshire-seacoast.json", "data/wave-intelligence.json", "data/forecast-archive.json", "data/forecast-verification.json", "data/geographic-context.json", "data/river-context.json", "data/camera-status.json", "data/source-register.json", "data/historical-catalog.json", "data/historical-statistics.json", "data/historical-provenance.json", "data/historical-export-manifest.json", "data/historical-export.csv.gz"):
                self.assertTrue((output / relative).is_file(), relative)
            self.assertTrue((output / "data/wave-guidance/cape-cod.json").is_file())
            self.assertTrue((output / "data/historical-storms-cape-cod.json").is_file())
            self.assertTrue((output / "data/region-tides/cape-cod.json").is_file())
            self.assertTrue((output / "data/map-layers/cape-cod-buzzards-bay-marine-zone.geojson").is_file())
            self.assertTrue((output / "data/forecast-archive-cape-cod.json").is_file())
            self.assertTrue((output / "data/forecast-verification-cape-cod.json").is_file())
            self.assertTrue((output / "data/une-monitoring-registry.json").is_file())
            self.assertTrue((output / "data/usgs-camp-ellis.json").is_file())
            self.assertTrue((output / "data/usgs-camp-ellis-event-samples.json").is_file())
            for relative in ("data/regions/v1.json", "data/regions/saco-bay.json", "data/regions/new-hampshire-seacoast.json", "data/wave-intelligence.json", "data/forecast-archive.json", "data/forecast-verification.json", "data/geographic-context.json", "data/river-context.json", "data/camera-status.json", "data/source-register.json", "data/historical-storms.json", "data/historical-catalog.json", "data/historical-statistics.json", "data/historical-provenance.json", "data/historical-export-manifest.json"):
                self.assertIn(relative, manifest["datasets"], relative)
            for relative in ("data/map-layers/mgs-shoreline-saco-bay.geojson", "data/map-layers/anz154-marine-zone.geojson"):
                self.assertIn(relative, manifest["datasets"], relative)
            self.assertIn("data/wave-guidance/cape-cod.json", manifest["datasets"])
            self.assertIn("data/historical-storms-cape-cod.json", manifest["datasets"])
            self.assertIn("data/region-tides/cape-cod.json", manifest["datasets"])
            self.assertIn("data/map-layers/cape-cod-buzzards-bay-marine-zone.geojson", manifest["datasets"])
            self.assertIn("data/forecast-archive-cape-cod.json", manifest["datasets"])
            self.assertIn("data/forecast-verification-cape-cod.json", manifest["datasets"])
            self.assertIn("data/une-monitoring-registry.json", manifest["datasets"])
            self.assertIn("data/historical-export-manifest.json", manifest["datasets"])
            tide = json.loads((output / "data/region-tides/cape-cod.json").read_text(encoding="utf-8"))
            self.assertEqual(tide["station"], "8447930")
            self.assertIn(tide["status"], {"available", "unavailable"})
            saco = json.loads((output / "data/regions/saco-bay.json").read_text(encoding="utf-8"))
            self.assertEqual(saco["water_level"]["status"], "unavailable")
            self.assertIn("coastal-intelligence-platform", (output / "push-sw.js").read_text())
            self.assertIn("cip:verified-publication:v1", (output / "app.mjs").read_text())
            archive = json.loads((output / "data/forecast-archive.json").read_text(encoding="utf-8"))
            verification = json.loads((output / "data/forecast-verification.json").read_text(encoding="utf-8"))
            self.assertEqual(archive["run_count"], 1)
            self.assertEqual(verification["coverage"]["matched_pair_count"], 0)
            self.assertEqual(verification["display_status"], "insufficient_sample")
            cape_archive = json.loads((output / "data/forecast-archive-cape-cod.json").read_text(encoding="utf-8"))
            self.assertEqual(cape_archive["runs"][0]["geographic_id"], "BOX/91,66")
            self.assertEqual(cape_archive["runs"][0]["product_id"], "nws-box-grid-91-66-wave-height")
            une = json.loads((output / "data/une-monitoring-registry.json").read_text(encoding="utf-8"))
            self.assertEqual(une["status"], "access_blocked")
            self.assertEqual(une["observations"], [])
            usgs = json.loads((output / "data/usgs-camp-ellis.json").read_text(encoding="utf-8"))
            self.assertEqual(usgs["status"], "available_bounded")
            self.assertEqual(usgs["observation_count"], 10)
            self.assertFalse(usgs["thresholds"]["portland_thresholds_applied"])
            event_samples = json.loads((output / "data/usgs-camp-ellis-event-samples.json").read_text(encoding="utf-8"))
            self.assertEqual({event["event_id"] for event in event_samples["events"]}, {"january-2024", "december-2022"})
            self.assertEqual(json.loads((output / "data/wave-intelligence.json").read_text(encoding="utf-8"))["applicable_region_ids"], ["saco-bay"])
            context = json.loads((output / "data/geographic-context.json").read_text(encoding="utf-8"))
            self.assertEqual(len(context["beach_comparisons"]), 10)
            self.assertEqual(context["layers"]["historical_shorelines"]["feature_count"], 4)
            self.assertIn(context["layers"]["marine_zones"]["status"], {"available", "unavailable"})
            river = json.loads((output / "data/river-context.json").read_text(encoding="utf-8"))
            self.assertEqual(river["status"], "unavailable")
            self.assertEqual(river["observations"], [])
            camera = json.loads((output / "data/camera-status.json").read_text(encoding="utf-8"))
            self.assertEqual(camera["status"], "link_only")

    def test_publication_hashes_cover_every_dataset(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "artifact"
            manifest = MODULE.build(output, offline=True, now=MODULE.dt.datetime(2026, 12, 11, tzinfo=MODULE.UTC))
            for relative, metadata in manifest["datasets"].items():
                actual = hashlib.sha256((output / relative).read_bytes()).hexdigest()
                self.assertEqual(actual, metadata["sha256"], relative)

    def test_historical_library_keeps_real_events_and_unavailable_roles_separate(self):
        library = json.loads((ROOT / "data/historical-storms.json").read_text(encoding="utf-8"))
        self.assertEqual({event["id"] for event in library["events"]}, {"portland-2018-01-coastal-flood", "portland-2022-12-coastal-storm", "portland-2024-01-10-coastal-storm", "portland-2024-01-13-coastal-storm"})
        for event in library["events"]:
            self.assertGreater(len(event["water_level"]), 100)
            self.assertGreater(len(event["astronomical_tide"]), 50)
            self.assertEqual(len(event["departure"]), len(event["water_level"]))
            self.assertGreater(len(event["air_pressure"]), 100)
            self.assertIn(event["wave"]["status"], {"unavailable", "missing"})
            self.assertIn(event["river"]["status"], {"unavailable", "missing"})
            self.assertTrue(event["documented_impacts"])

    def test_portland_catalog_and_statistics_are_published_as_compact_products(self):
        catalog = json.loads((ROOT / "data/historical-catalog.json").read_text(encoding="utf-8"))
        statistics = json.loads((ROOT / "data/historical-statistics.json").read_text(encoding="utf-8"))
        self.assertEqual(catalog["source"]["station_id"], "8418150")
        self.assertEqual(catalog["source"]["datum"], "MLLW")
        self.assertGreater(len(catalog["episodes"]), 0)
        self.assertIn("annual", statistics)
        self.assertTrue(any("trend" in item for item in statistics["limitations"]))

    def test_full_historical_counts_benchmarks_and_export_contract(self):
        catalog = json.loads((ROOT / "data/historical-catalog.json").read_text(encoding="utf-8"))
        statistics = json.loads((ROOT / "data/historical-statistics.json").read_text(encoding="utf-8"))
        provenance = json.loads((ROOT / "data/historical-provenance.json").read_text(encoding="utf-8"))
        export_manifest = json.loads((ROOT / "data/historical-export-manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(catalog["coverage"]["unique_observation_count"], 937688)
        self.assertEqual(catalog["coverage"]["qualified_observation_count"], 921179)
        self.assertEqual(catalog["coverage"]["prediction_count"], 942480)
        self.assertEqual(catalog["coverage"]["threshold_episode_count"], 98)
        self.assertEqual(catalog["coverage"]["descriptive_cluster_count"], 54)
        self.assertEqual(statistics["camp_ellis"]["unique_timestamp_count"], 932420)
        self.assertEqual(statistics["ndbc"]["valid_wave_record_count"], 19983)
        self.assertFalse(export_manifest["restricted_une_included"])
        self.assertEqual(provenance["private_inputs"]["une"], "not read, not copied, not published; reuse authorization unresolved")
        self.assertTrue((ROOT / "data/historical-export.csv.gz").is_file())

    def test_ndbc_parser_preserves_swell_and_direction_roles(self):
        region = {"marine": {"station": "44013"}}
        with mock.patch.object(MODULE, "get_bytes", return_value=(
            b"#YY MM DD hh mm WDIR WSPD WVHT DPD APD MWD SwH SwP SwD WWH WWP WWD\n"
            b"26 12 11 12 00 180 10 2.1 11 9 140 1.4 13 150 1.0 6 180\n"
        )):
            result = MODULE.ndbc_snapshot(region, MODULE.dt.datetime(2026, 12, 11, 12, 30, tzinfo=MODULE.UTC))
        self.assertEqual(result["status"], "available")
        self.assertAlmostEqual(result["significant_wave_height_ft"], 6.89, places=2)
        self.assertEqual(result["swell_1_period_sec"], 13.0)
        self.assertEqual(result["direction_deg"], 140.0)
        self.assertIn("no shoreline transformation", result["direction_role"])

    def test_cape_marine_zone_preserves_official_identity_and_unavailable_offline(self):
        feature = {"type": "Feature", "properties": {"id": "ANZ234", "name": "Buzzards Bay"}, "geometry": {"type": "MultiPolygon", "coordinates": []}}
        with mock.patch.object(MODULE, "fetch_json", return_value=feature):
            result = MODULE.cape_marine_zone(MODULE.dt.datetime(2026, 12, 11, tzinfo=MODULE.UTC))
        self.assertEqual(result["status"], "available")
        self.assertEqual(result["region_id"], "cape-cod")
        self.assertEqual(result["features"][0]["properties"]["id"], "ANZ234")
        self.assertIn("not a shoreline", result["role"])
        self.assertEqual(MODULE.cape_marine_zone(MODULE.dt.datetime(2026, 12, 11, tzinfo=MODULE.UTC), offline=True)["status"], "unavailable")

    def test_platform_publication_and_notification_namespaces_are_independent(self):
        app = (ROOT / "platform/app.mjs").read_text(encoding="utf-8")
        controls = (ROOT / "platform/controls.mjs").read_text(encoding="utf-8")
        worker = (ROOT / "platform/push-sw.js").read_text(encoding="utf-8")
        self.assertIn("const PRODUCT = 'coastal-intelligence-platform'", app)
        self.assertIn("cip:verified-publication:v1", app)
        self.assertIn("cip:notification-preferences:v1", app)
        self.assertIn("coastal-intelligence-platform", worker)
        self.assertIn("resourceStatus", controls)
        self.assertNotIn("sacocast", app.lower())
        self.assertIn("verifyCachedBundle", app)
        self.assertIn("Object.keys(rawDatasets).length !== entries.length", app)
        self.assertIn("!Object.keys(state.failures).length", app)


if __name__ == "__main__":
    unittest.main()
