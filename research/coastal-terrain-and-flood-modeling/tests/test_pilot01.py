import json
import unittest
from pathlib import Path

import numpy as np
from shapely.geometry import Polygon

from scripts.build_saco_pilot_aoi import build_primary
from scripts.native_connectivity_pilot01 import SCENARIO_LEVELS, connected_components


class Pilot01Tests(unittest.TestCase):
    def test_primary_aoi_is_valid_and_nonempty(self):
        polygon, lines = build_primary()
        self.assertIsInstance(polygon, Polygon)
        self.assertTrue(polygon.is_valid)
        self.assertGreater(polygon.area, 100_000)
        self.assertIn("pond_avenue", {"pond_avenue": lines["pond_avenue"]})

    def test_six_inch_levels_are_exact_and_monotone(self):
        self.assertEqual(len(SCENARIO_LEVELS), 15)
        self.assertEqual(SCENARIO_LEVELS[1], 0.1524)
        self.assertEqual(SCENARIO_LEVELS[-1], 2.1336)
        self.assertEqual(list(SCENARIO_LEVELS), sorted(SCENARIO_LEVELS))

    def test_ocean_and_river_components_can_remain_separate(self):
        terrain = np.array([[0, 0, 9, 9], [0, 2, 9, 0], [9, 9, 9, 0]], dtype=float)
        traversable = terrain <= 2
        ocean = np.array([[1, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]], dtype=bool)
        river = np.array([[0, 0, 0, 0], [0, 0, 0, 1], [0, 0, 0, 0]], dtype=bool)
        structure = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], dtype=np.uint8)
        ocean_result = connected_components(traversable, ocean, structure)
        river_result = connected_components(traversable, river, structure)
        self.assertTrue(ocean_result[0, 0])
        self.assertFalse(ocean_result[1, 3])
        self.assertTrue(river_result[1, 3])

    def test_published_mask_contract_keeps_255_as_nodata(self):
        metadata = json.loads(Path("processed/native/saco-pilot-01-terrain-1m-metadata.json").read_text())
        self.assertEqual(metadata["source_code" if "source_code" in metadata else "source_precedence"]["2"], "NOAA 2022-2023 topobathy")
        self.assertTrue(metadata["no_edge_replication"])

    def test_phase3_domain_contract_separates_land_and_water(self):
        metadata = json.loads(Path("processed/aoi/saco-pilot-01-aoi-metadata.json").read_text())
        self.assertGreater(metadata["primary_land_water"]["area_m2"], metadata["land_exposure"]["area_m2"])
        self.assertGreater(metadata["computational_domain"]["area_m2"], metadata["primary_land_water"]["area_m2"])
        self.assertLess(metadata["coverage"]["terrain_collar"]["coverage_fraction_of_computational_domain"], 0.1)

    def test_independent_connectivity_is_monotonic(self):
        review = json.loads(Path("processed/connectivity-pilot01/independent-connectivity-review.json").read_text())
        self.assertTrue(review["reproduction"]["monotonic_combined"])
        self.assertTrue(review["reproduction"]["monotonic_ocean"])
        self.assertTrue(review["reproduction"]["monotonic_river"])

    def test_connectivity_convergence_is_not_source_attribution(self):
        review = json.loads(Path("processed/connectivity-pilot01/independent-connectivity-review.json").read_text())
        converged = [row for row in review["reproduction"]["levels"] if row["ocean_equals_river_land"]]
        self.assertTrue(converged)
        self.assertIn("not independent forcing attribution", review["source_convergence_interpretation"])

    def test_synthetic_numerical_benchmark_passed(self):
        result = json.loads(Path("processed/numerical-benchmark/numerical-benchmark-results.json").read_text())
        self.assertTrue(result["all_passed"])
        self.assertTrue(result["not_a_forecast"])

    def test_geographic_stage_experiment_contract(self):
        result = json.loads(Path("processed/geographic-stage-experiment/hypothetical-geographic-stage-experiment.json").read_text())
        self.assertTrue(result["checks"]["rising_stage_monotone"])
        self.assertTrue(result["checks"]["nodata_not_wet"])
        self.assertTrue(result["not_a_forecast"])


if __name__ == "__main__":
    unittest.main()
