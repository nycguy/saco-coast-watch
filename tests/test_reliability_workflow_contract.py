import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


class ReliabilityWorkflowContractTests(unittest.TestCase):
    def test_refresh_and_history_accept_independent_dispatch_events(self):
        pages = (ROOT / ".github/workflows/update-wind-and-publish.yml").read_text(encoding="utf-8")
        history = (ROOT / ".github/workflows/capture-history.yml").read_text(encoding="utf-8")
        self.assertIn("types: [sacocast-refresh]", pages)
        self.assertIn("types: [sacocast-history]", history)
        self.assertIn("github.event_name != 'repository_dispatch'", pages)

    def test_health_persists_validation_with_write_permission(self):
        health = (ROOT / ".github/workflows/data-delivery-health.yml").read_text(encoding="utf-8")
        self.assertIn("contents: write", health)
        self.assertIn("ops-validation", health)
        self.assertIn("record_operational_validation.py", health)
        self.assertIn("Enforce data-delivery health gate", health)

    def test_routine_refresh_cannot_deploy_pages(self):
        workflow=(ROOT / '.github/workflows/update-wind-and-publish.yml').read_text()
        for action in ('configure-pages','upload-pages-artifact','deploy-pages'):
            block=next(block for block in workflow.split('      - ') if 'uses: actions/'+action+'@' in block)
            self.assertIn("if: github.event_name == 'push' || github.event_name == 'workflow_dispatch'",block)
        self.assertIn('scripts/refresh_due.py',workflow)
        self.assertIn('scripts/publication_guard.py',workflow)
        self.assertNotIn('push --force',workflow)

    def test_worker_has_separate_refresh_and_history_crons(self):
        wrangler = (ROOT / "alerts/wrangler.toml").read_text(encoding="utf-8")
        self.assertIn('crons = ["*/10 * * * *", "*/15 * * * *"]', wrangler)


if __name__ == "__main__":
    unittest.main()
