import unittest

from scripts.run_static_scenarios import SCENARIOS


class ScenarioContractTests(unittest.TestCase):
    def test_scenarios_are_local_navd88_values(self):
        self.assertEqual(SCENARIOS, (0.0, 0.5, 1.0, 1.5, 2.0))
        self.assertNotIn(14.0, SCENARIOS)


if __name__ == "__main__":
    unittest.main()
