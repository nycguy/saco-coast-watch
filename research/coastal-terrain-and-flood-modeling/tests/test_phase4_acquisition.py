import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
PHASE4 = ROOT / "processed" / "phase4"


class Phase4AcquisitionTests(unittest.TestCase):
    def load(self, name):
        return json.loads((PHASE4 / name).read_text())

    def test_geometry_audit_has_authoritative_sources_and_bounded_fractions(self):
        audit = self.load("phase4-coverage-audit.json")
        water = audit["authoritative_water_geometry"]
        bathy = audit["noaa_enc_bathymetry"]
        self.assertGreater(water["waterbody_polygon_count"], 0)
        self.assertGreater(water["flowline_count"], 0)
        self.assertGreater(bathy["depth_area_polygon_count"], 0)
        self.assertGreater(bathy["sounding_point_count"], 0)
        for item in (water["waterbody_polygon_coverage"], bathy["continuous_depth_area_coverage"]):
            self.assertGreaterEqual(item["primary_fraction"], 0.0)
            self.assertLessEqual(item["primary_fraction"], 1.0)
            self.assertGreaterEqual(item["domain_fraction"], 0.0)
            self.assertLessEqual(item["domain_fraction"], 1.0)

    def test_audit_does_not_promote_chart_vectors_to_continuous_local_bathymetry(self):
        audit = self.load("phase4-coverage-audit.json")
        self.assertFalse(audit["release_gate"]["continuous_local_bathymetry_passed"])
        self.assertIn("not a continuous local elevation raster", audit["noaa_enc_bathymetry"]["qualification"])

    def test_vertical_datum_audit_preserves_unavailable_vdatum_sample(self):
        datum = self.load("vertical-datum-audit.json")
        crosswalk = datum["vdatum_crosswalk"]
        self.assertFalse(datum["vertical_datum_gate_passed"])
        self.assertGreaterEqual(crosswalk["sample_count"], 1)
        self.assertGreaterEqual(len(crosswalk["unavailable_samples"]), 1)
        self.assertEqual(datum["usgs_camp_ellis"]["native_reference_reported_by_usgs"], "Feet above NAVD88, radar")

    def test_dynamic_gate_blocks_actual_model_but_records_benchmark(self):
        gate = self.load("dynamic-model-gate.json")
        self.assertTrue(gate["deterministic_benchmark"]["all_passed"])
        self.assertFalse(gate["actual_data_dynamic_model"]["executed"])
        self.assertFalse(gate["release_gate_passed"])

    def test_source_failure_is_explicitly_recorded(self):
        metadata = json.loads((ROOT / "metadata" / "phase4-source-retrieval.json").read_text())
        self.assertIn("noaa_enc_harbour_shoreline_construction", metadata["failures"])


if __name__ == "__main__":
    unittest.main()
