import importlib.util
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).parents[1] / "scripts" / "s5_linear_wave_verification.py"
SPEC = importlib.util.spec_from_file_location("s5_linear_wave_verification", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class LinearWaveVerificationTests(unittest.TestCase):
    def test_periodic_wave_converges_second_order(self):
        cases = [MODULE.run_case(cells) for cells in (64, 128, 256)]
        orders = MODULE.convergence(cases)
        self.assertGreater(orders[-1]["observed_order"], 1.7)
        self.assertLess(max(case["mass_error_m2"] for case in cases), 1e-9)

    def test_cfl_is_stable_and_explicitly_below_one(self):
        case = MODULE.run_case(128)
        self.assertLess(case["cfl"], 1.0)


if __name__ == "__main__":
    unittest.main()
