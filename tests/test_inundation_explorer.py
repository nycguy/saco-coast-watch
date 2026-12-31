"""Local contract tests for the compact Inundation Explorer.

These tests never call a network endpoint, GitHub Actions, or a paid service.
"""
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
EXPLORER = ROOT / "prototypes" / "inundation-explorer"


class InundationExplorerContract(unittest.TestCase):
    def setUp(self):
        self.config = json.loads((EXPLORER / "config.json").read_text())
        self.manifest = json.loads((EXPLORER / "terrain-manifest.json").read_text())
        self.source = json.loads((EXPLORER / "source-qualification.json").read_text())
        self.roads = json.loads((EXPLORER / "road-evidence.json").read_text())
        self.grid = json.loads((EXPLORER / "terrain-grid.json").read_text())
        self.acquisition = json.loads((EXPLORER / "acquisition-manifest.json").read_text())
        self.comparison = json.loads((EXPLORER / "terrain-comparison.json").read_text())
        self.pointcloud = json.loads((EXPLORER / "pointcloud-terrain-manifest.json").read_text())
        self.fixture = json.loads((EXPLORER / "fixtures" / "terrain-manifest.json").read_text())
        self.html = (EXPLORER / "index.html").read_text()
        self.app = (EXPLORER / "app.js").read_text()

    def test_exact_half_inch_scenario_contract(self):
        scenarios = self.config["elevation_scenarios"]
        self.assertEqual(scenarios["count"], 97)
        self.assertEqual(scenarios["min_ft_navd88"], 11)
        self.assertEqual(scenarios["max_ft_navd88"], 15)
        self.assertEqual(scenarios["increment_inches"], 0.5)
        self.assertAlmostEqual(
            scenarios["min_ft_navd88"] + (scenarios["count"] - 1) * scenarios["increment_inches"] / 12,
            scenarios["max_ft_navd88"],
        )

    def test_compact_manifest_and_fixture_schema(self):
        self.assertEqual(self.manifest["status"], "reused_preliminary_artifacts")
        self.assertEqual(len(self.manifest["scenario_layers"]), 97)
        self.assertEqual(self.manifest["scenario_layers"][0]["layer_key"], "528")
        self.assertEqual(self.manifest["scenario_layers"][-1]["layer_key"], "720")
        self.assertEqual(self.manifest["overlays"]["buildings"]["feature_count_observed"], 1255)
        self.assertEqual(self.manifest["overlays"]["parcels"]["feature_count_observed"], 1282)
        self.assertEqual(self.fixture["grid"]["width"] * self.fixture["grid"]["height"], len(self.fixture["grid"]["elevations_m"]))
        self.assertEqual(len(self.fixture["grid"]["permanent_water_mask"]), len(self.fixture["grid"]["elevations_m"]))
        self.assertEqual(self.fixture["overlays"]["subject_property_id"], "fixture-subject")

    def test_static_scientific_boundary_is_explicit(self):
        mode = self.config["scientific_mode"]
        self.assertFalse(mode["forecast"])
        self.assertFalse(mode["connectivity_required"])
        self.assertTrue(mode["permanent_water_excluded"])
        self.assertIn("not a flood forecast", mode["disclaimer"])
        self.assertIn("not a flood forecast", self.html.lower())
        self.assertIn("not a flood forecast", self.app.lower())

    def test_source_and_road_qualification_are_visible_and_conservative(self):
        self.assertEqual(self.source["application_source"]["status"], "reused_preliminary_threshold_layers")
        self.assertEqual(self.source["preferred_sources"][0]["collection_id"], "ME_SouthCoastal_2020_A20")
        self.assertEqual(self.source["preferred_sources"][1]["acquisition_date"], "2022-10-06 through 2023-12-16")
        self.assertIn("not_verified", " ".join(self.roads["infrastructure_evidence"].values()))
        self.assertEqual(len(self.roads["profiles"]), 5)
        self.assertIn("source-qualification.json", self.app)
        self.assertIn("road-evidence.json", self.app)

    def test_acquired_compact_candidate_and_comparison(self):
        self.assertEqual(self.grid["status"], "acquired_ogis_2025_mosaic_processed_partial_overlap")
        self.assertEqual(self.grid["grid_resolution_m"], 8.0)
        self.assertEqual(self.grid["crs"], "EPSG:26919")
        self.assertEqual(self.grid["vertical_datum"], "NAVD88")
        self.assertEqual(self.grid["width"] * self.grid["height"], len(self.grid["elevations_cm"]))
        self.assertEqual(len(self.grid["permanent_water_mask"]), len(self.grid["elevations_cm"]))
        self.assertEqual(self.acquisition["acquired_files"][0]["sha256"], "ab5d1163c4bf2c3732e3bd726c229e8c571f8faf97983b7f33d9a7970e8269ca")
        self.assertAlmostEqual(self.comparison["agreement_fraction"], 0.956558)
        self.assertIn("?compact=1", self.html)
        self.assertIn("L.canvas", self.app)
        self.assertIn("8 m averaged terrain representation", self.app)
        self.assertEqual(self.manifest["multiresolution"]["status"], "point_cloud_blocked_no_native_products_emitted")
        self.assertIn("Native 25 cm", self.html)

    def test_mobile_controls_and_error_path_exist(self):
        self.assertIn('viewport-fit=cover', self.html)
        self.assertIn('id="scenario-select"', self.html)
        self.assertIn('id="previous"', self.html)
        self.assertIn('id="next"', self.html)
        self.assertIn("97", self.html)
        self.assertIn("Explorer unavailable:", self.app)
        self.assertIn("Map library unavailable.", self.app)
        self.assertIn("Terrain layer unavailable:", self.app)
        self.assertIn("fetchGeoJSON", self.app)

    def test_pointcloud_scope_is_fail_closed(self):
        self.assertEqual(self.pointcloud["status"], "blocked_point_cloud_unavailable")
        self.assertEqual(self.pointcloud["requested_resolutions_m"], [0.25, 0.5, 1.0])
        self.assertEqual(len(self.pointcloud["products"]), 3)
        self.assertTrue(all(product["status"] == "not_generated" for product in self.pointcloud["products"]))
        self.assertIn("not resampled", self.pointcloud["scientific_boundary"])
        script = (EXPLORER / "build_pointcloud_dem_products.py").read_text()
        self.assertIn("classified LAS/LAZ/COPC", script)
        self.assertIn("GROUND_CLASSES", script)

    def test_no_runtime_workflow_dependency(self):
        for path in (EXPLORER / "index.html", EXPLORER / "app.js", EXPLORER / "config.json"):
            self.assertNotRegex(path.read_text(), r"gh run|workflow_dispatch|GITHUB_RUN_ID")

    def test_processing_scripts_use_authoritative_config(self):
        for name in ("prepare_dem.py", "prepare_statewide_dem.py", "compute_inundation.py"):
            source = (EXPLORER / name).read_text()
            self.assertIn("config.json", source)
        self.assertNotIn("BBOX=(", (EXPLORER / "prepare_statewide_dem.py").read_text())

    def test_compact_manifest_builder(self):
        source = {
            "bbox_wgs84": [-70.4, 43.4, -70.3, 43.5],
            "vertical_datum": "NAVD88",
            "units": "metres",
            "grid": {
                "width": 2,
                "height": 2,
                "elevations_m": [1.0, 2.0, 3.0, 4.0],
                "permanent_water_mask": [False, True, False, False],
            },
        }
        script = EXPLORER / "build_client_manifest.py"
        with tempfile.TemporaryDirectory() as directory:
            directory = pathlib.Path(directory)
            source_path = directory / "source.json"
            output_path = directory / "terrain-manifest.json"
            source_path.write_text(json.dumps(source))
            subprocess.run(
                [
                    sys.executable,
                    str(script),
                    "--input",
                    str(source_path),
                    "--output",
                    str(output_path),
                    "--revision",
                    "test-revision",
                    "--source",
                    "synthetic-test",
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            manifest = json.loads(output_path.read_text())
            self.assertEqual(manifest["grid"]["permanent_water_mask"], [False, True, False, False])
            self.assertEqual(manifest["revision"], "test-revision")

    def test_reused_artifact_manifest_has_exact_scenarios(self):
        script = EXPLORER / "build_reused_artifact_manifest.py"
        with tempfile.TemporaryDirectory() as directory:
            output = pathlib.Path(directory) / "terrain-manifest.json"
            subprocess.run(
                [sys.executable, str(script), "--output", str(output)],
                check=True,
                capture_output=True,
                text=True,
            )
            manifest = json.loads(output.read_text())
        layers = manifest["scenario_layers"]
        self.assertEqual(len(layers), 97)
        self.assertEqual(layers[0]["water_surface_ft_navd88"], 11)
        self.assertEqual(layers[-1]["water_surface_ft_navd88"], 15)
        self.assertEqual(len({layer["url"] for layer in layers}), 97)
        self.assertTrue(all(layer["url"].startswith("https://raw.githubusercontent.com/") for layer in layers))
        self.assertFalse(manifest["permanent_water_exclusion"]["ocean_connectivity_required"])


if __name__ == "__main__":
    unittest.main()
