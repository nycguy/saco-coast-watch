import json
import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]
EVIDENCE = ROOT / "docs/forecast-verification/FCST-002-EXECUTION-ENVIRONMENT-EVIDENCE.json"
DECISION = ROOT / "docs/forecast-verification/FCST-002-EXECUTION-ENVIRONMENT-DECISION.md"


class FCST002ExecutionEnvironmentDecisionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.evidence = json.loads(EVIDENCE.read_text())
        cls.decision = DECISION.read_text()

    def test_decision_is_approval_gated(self):
        self.assertFalse(self.evidence["decision"]["activation_authorized"])
        self.assertFalse(self.evidence["decision"]["external_infrastructure_created"])
        self.assertFalse(self.evidence["decision"]["production_modified"])
        self.assertIn("Do not activate a recurring runner", self.decision)

    def test_unresolved_account_specific_limits_are_explicit(self):
        github = self.evidence["github"]
        cloudflare = self.evidence["cloudflare"]
        self.assertFalse(github["dedicated_fcst002_private_repository"])
        self.assertEqual(github["fcst002_workflow_registration"], "404_not_found_on_github_actions_api")
        self.assertFalse(github["actions_settings_read"])
        self.assertFalse(cloudflare["account_plan_quota_billing_verified"])
        self.assertFalse(cloudflare["research_worker_found"])

    def test_budget_fits_planning_storage_limit_with_stop_margin(self):
        storage = self.evidence["storage"]
        self.assertEqual(storage["per_run_bundle_cap_bytes"] * 360, storage["ninety_day_budget_bytes"])
        self.assertLess(storage["ninety_day_budget_bytes"], 524288000)
        self.assertGreaterEqual(storage["planning_quota_headroom_bytes"], 100 * 1024 * 1024)
        self.assertLess(storage["existing_fcst002_bundle_bytes"], storage["per_run_bundle_cap_bytes"])

    def test_recommendation_names_both_isolated_layers(self):
        decision = self.evidence["decision"]
        self.assertIn("private_github_repository", decision["recommended"])
        self.assertIn("isolated_cloudflare_worker", decision["recommended"])
        self.assertIn("owner verifies account quotas", decision["next_gate"])


if __name__ == "__main__":
    unittest.main()
