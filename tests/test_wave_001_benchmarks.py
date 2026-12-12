import math
import unittest

from scripts.wave_001_benchmarks import (
    G,
    group_velocity,
    run_benchmarks,
    solve_wavenumber,
    stockdon_runup_2pct,
    transform_wave,
)


class Wave001BenchmarkTests(unittest.TestCase):
    def test_dispersion_residual_is_small(self):
        k = solve_wavenumber(10.0, 20.0)
        omega = 2 * math.pi / 10.0
        self.assertLess(abs(G * k * math.tanh(k * 20.0) / omega**2 - 1), 1e-10)

    def test_group_velocity_is_positive_and_shoaling_is_finite(self):
        self.assertGreater(group_velocity(10.0, 8.0), 0)
        result = transform_wave(2.0, 10.0, 30.0, 8.0, 25.0)
        self.assertTrue(math.isfinite(result["height_breaking_limited_m"]))
        self.assertLessEqual(result["height_breaking_limited_m"], result["breaker_limit_m"] + 1e-12)

    def test_energy_flux_like_invariant_for_no_refraction(self):
        result = transform_wave(2.0, 10.0, 30.0, 8.0, 0.0)
        expected = 2.0 * math.sqrt(result["group_velocity_from_mps"] / result["group_velocity_to_mps"])
        self.assertAlmostEqual(result["height_unconstrained_m"], expected, places=10)

    def test_runup_and_benchmark_output(self):
        self.assertGreater(stockdon_runup_2pct(2.0, 10.0, 0.04), 0)
        output = run_benchmarks()
        self.assertEqual(output["benchmark_status"], "executed_synthetic_cases")
        self.assertLess(abs(output["cases"]["dispersion"]["dispersion_relative_residual"]), 1e-10)

    def test_rejects_malformed_input(self):
        with self.assertRaises(ValueError):
            solve_wavenumber(0.0, 10.0)
        with self.assertRaises(ValueError):
            transform_wave(1.0, 10.0, 20.0, 10.0, 91.0)


if __name__ == "__main__":
    unittest.main()
