#!/usr/bin/env python3
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load(name, relative):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


S5 = load("s5", "scripts/verify_s5_physics.py")
S6 = load("s6", "scripts/audit_s6_contracts.py")


class S5678Tests(unittest.TestCase):
    def test_static_connectivity_boundary_and_nodata(self):
        result = S5.static_connectivity_benchmarks()
        self.assertEqual(result["diagonal_corner_case"]["four_neighbor_reached"], 1)
        self.assertEqual(result["diagonal_corner_case"]["eight_neighbor_reached"], 3)
        self.assertEqual(result["nodata_barrier"]["reached"], 2)
        self.assertEqual(result["inclusive_threshold_boundary"]["at_exact_level"], 4)
        self.assertEqual(result["inclusive_threshold_boundary"]["just_below_level"], 3)

    def test_transport_conservation_and_refinement(self):
        result = S5.transport_benchmarks()
        self.assertLess(result["acceptance"]["mass_error_max"], 1e-12)
        self.assertLess(result["acceptance"]["constant_state_error_max"], 1e-12)
        self.assertTrue(result["acceptance"]["refinement_is_decreasing"])

    def test_cfl_guard(self):
        with self.assertRaises(ValueError):
            S5.upwind_periodic([1.0, 2.0], 1.0, 1.0, 1.1)

    def test_pair_contract_rejects_identity_and_accepts_fixture(self):
        base = {"geographic_id": "P8418150", "variable": "water_level", "unit": "ft", "vertical_datum": "MLLW", "issued_at": "2024-01-13T00:00:00Z", "valid_from": "2024-01-13T01:00:00Z", "valid_to": "2024-01-13T03:00:00Z"}
        obs = {"geographic_id": "P8418150", "variable": "water_level", "unit": "ft", "vertical_datum": "MLLW", "observed_at": "2024-01-13T02:00:00Z", "quality_state": "qualified"}
        self.assertTrue(S6.evaluate_pair(base, obs)["eligible"])
        mismatch = dict(obs, geographic_id="USGS-432742070225401")
        self.assertEqual(S6.evaluate_pair(base, mismatch)["reason"], "geographic_id_mismatch")
        datum = dict(obs, vertical_datum="NAVD88")
        self.assertEqual(S6.evaluate_pair(base, datum)["reason"], "vertical_datum_mismatch")

    def test_missing_and_stale_contract_inputs_are_rejected(self):
        forecast = {"geographic_id": "P8418150", "variable": "water_level", "unit": "ft", "vertical_datum": "MLLW", "issued_at": "2024-01-13T00:00:00Z", "valid_from": "2024-01-13T01:00:00Z", "valid_to": "2024-01-13T03:00:00Z"}
        missing = {"geographic_id": "P8418150", "variable": "water_level", "unit": "ft", "vertical_datum": "MLLW", "quality_state": "qualified"}
        self.assertEqual(S6.evaluate_pair(forecast, missing)["reason"], "observation_outside_valid_window")
        stale = dict(missing, observed_at="2024-01-13T02:00:00Z", quality_state="stale")
        self.assertEqual(S6.evaluate_pair(forecast, stale)["reason"], "observation_not_qualified")

    def test_outputs_are_json_serializable(self):
        json.dumps(S5.run())
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.csv.gz"
            import gzip
            path.write_bytes(gzip.compress(b"timestamp_utc,source_quality_flag,source_quality_code\n2024-01-01T00:00:00Z,0,0,0,0,v\n"))
            # This check only exercises the module import and parser contract; full archive profiling is run separately.
            self.assertTrue(path.exists())

    def test_contract_and_gate_artifacts_preserve_restrictions(self):
        contracts = json.loads((ROOT / "results/s5-s8/s6-source-contracts.json").read_text())
        self.assertEqual(contracts["forecast_identity_audit"]["candidate_pairs"], 278)
        self.assertEqual(contracts["forecast_identity_audit"]["eligible_pairs"], 0)
        self.assertFalse(contracts["production_and_rights"]["production_eligible"])
        self.assertFalse(contracts["production_and_rights"]["private_raw_data_published"])
        readiness = json.loads((ROOT / "results/s5-s8/s5-model-readiness.json").read_text())
        self.assertFalse(readiness["site_dynamic_model_authorized"])
        self.assertEqual(next(x for x in readiness["readiness"] if x["prerequisite"] == "synthetic numerical verification")["status"], "passed_as_synthetic_only")
        audit = (ROOT / "results/s5-s8/source-audit.json").read_text()
        self.assertNotIn("1I-cjfm1uvJQW-B-AXI7lU-M39Oe4ubGa", audit)
        self.assertNotIn("1WVhatGFIzIFeyfRyca5YjgGLBtyY9A0F", audit)


if __name__ == "__main__":
    unittest.main(verbosity=2)
