"""Executable guardrails for permanent repository engineering policy."""

from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


class EngineeringGovernanceTests(unittest.TestCase):
    def read(self, relative):
        return (ROOT / relative).read_text(encoding="utf-8")

    def test_entry_point_and_governance_documents_exist(self):
        entry = self.read("AGENTS.md")
        self.assertIn("mandatory engineering entry point", entry)
        self.assertIn("$0 recurring-cost target", entry)
        self.assertIn("protected acceptance cohort", entry)
        for name in (
            "README.md",
            "ARCHITECTURE.md",
            "DATA-AND-SCIENCE.md",
            "VALIDATION-AND-RELEASE.md",
            "ENVIRONMENT.md",
        ):
            self.assertTrue((ROOT / "docs/engineering" / name).is_file(), name)

    def test_workflows_keep_production_boundaries(self):
        refresh = self.read(".github/workflows/update-wind-and-publish.yml")
        worker = self.read(".github/workflows/release-worker.yml")
        health = self.read(".github/workflows/data-delivery-health.yml")
        self.assertRegex(refresh, r"branches:\s*\[main\]")
        self.assertIn("repository_dispatch:", refresh)
        self.assertIn("group: pages", refresh)
        self.assertIn("environment:", refresh)
        self.assertIn("workflow_dispatch:", worker)
        self.assertIn("default: false", worker)
        self.assertIn("Verify the live email Worker and D1 schema before any write", worker)
        self.assertNotIn("pages: write", health)
        self.assertNotIn("id-token: write", health)

    def test_forecast_archive_workflow_is_validation_only(self):
        workflow = self.read(".github/workflows/forecast-archive-validation.yml")
        self.assertIn("pull_request:", workflow)
        self.assertIn("workflow_dispatch:", workflow)
        self.assertIn("contents: read", workflow)
        self.assertIn("actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02 # v4.6.2", workflow)
        self.assertNotIn("schedule:", workflow)
        self.assertNotIn("pages:", workflow)
        self.assertNotIn("CLOUDFLARE", workflow)
        self.assertNotIn("contents: write", workflow)

    def test_no_unpinned_action_is_introduced_in_workflows(self):
        workflows = "\n".join(
            p.read_text(encoding="utf-8")
            for p in (ROOT / ".github/workflows").glob("*.yml")
        )
        uses = re.findall(r"^\s*-\s*uses:\s*([^\s#]+)", workflows, re.MULTILINE)
        self.assertTrue(uses)
        for action in uses:
            self.assertRegex(action, r"@(?:v?\d+(?:\.\d+){1,2}|[0-9a-f]{40})$", action)

    def test_scientific_guardrails_are_written(self):
        science = self.read("docs/engineering/DATA-AND-SCIENCE.md")
        for phrase in (
            "Missing data is unavailable",
            "Portland gauge thresholds",
            "native valid intervals",
            "Geometry-only orientation",
        ):
            self.assertIn(phrase, science)


if __name__ == "__main__":
    unittest.main()
