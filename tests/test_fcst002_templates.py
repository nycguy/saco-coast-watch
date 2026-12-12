import re
import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]
WORKFLOW = ROOT / "infra/fcst002-private-repository-template/.github/workflows/fcst-002-research-capture.yml"
WRANGLER = ROOT / "infra/fcst002-research-dispatcher/wrangler.toml.example"
WORKER = ROOT / "infra/fcst002-research-dispatcher/src/index.mjs"


class FCST002TemplateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workflow = WORKFLOW.read_text()
        cls.wrangler = WRANGLER.read_text()
        cls.worker = WORKER.read_text()

    def test_private_workflow_has_all_trigger_paths_and_protection(self):
        self.assertIn("schedule:", self.workflow)
        self.assertIn("cron: '0 */6 * * *'", self.workflow)
        self.assertIn("repository_dispatch:", self.workflow)
        self.assertIn("workflow_dispatch:", self.workflow)
        self.assertIn("contents: write", self.workflow)
        self.assertIn("cancel-in-progress: false", self.workflow)
        self.assertIn("retention-days: 90", self.workflow)
        self.assertIn("fcst002_operations.py", self.workflow)
        self.assertIn("fcst002_bundle.py", self.workflow)

    def test_dispatcher_has_no_storage_bindings_and_bounded_retry(self):
        self.assertIn('crons = ["0 */6 * * *"]', self.wrangler)
        self.assertNotIn("d1_databases", self.wrangler)
        self.assertNotIn("kv_namespaces", self.wrangler)
        self.assertNotIn("r2_buckets", self.wrangler)
        self.assertIn("const MAX_ATTEMPTS = 2", self.worker)
        self.assertIn("GITHUB_DISPATCH_TOKEN", self.worker)
        self.assertNotIn("console.log(env.GITHUB_DISPATCH_TOKEN", self.worker)

    def test_private_template_does_not_reference_production_worker(self):
        combined = self.workflow + self.wrangler + self.worker
        self.assertNotIn("saco-coastal-alerts", combined)
        self.assertNotIn("d1_databases", combined)
        self.assertNotIn("subscriber", combined.lower())


if __name__ == "__main__":
    unittest.main()
