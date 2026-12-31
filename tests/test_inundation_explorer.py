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
        self.assertEqual(self.manifest["status"], "unavailable")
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

    def test_mobile_controls_and_error_path_exist(self):
        self.assertIn('viewport-fit=cover', self.html)
        self.assertIn('id="scenario-select"', self.html)
        self.assertIn('id="previous"', self.html)
        self.assertIn('id="next"', self.html)
        self.assertIn("97", self.html)
        self.assertIn("Explorer unavailable:", self.app)
        self.assertIn("Map library unavailable.", self.app)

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


if __name__ == "__main__":
    unittest.main()
