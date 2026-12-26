"""Ensure the private Local Impact Evidence foundation never enters the public artifact."""
from pathlib import Path
import unittest

ROOT=Path(__file__).parents[1]

class LocalImpactEvidenceBoundaryTests(unittest.TestCase):
    def test_private_contract_is_not_loaded_or_copied_into_dist(self):
        index=(ROOT/'dist/index.html').read_text() if (ROOT/'dist/index.html').exists() else ''
        self.assertNotIn('intel_local_impact_evidence',index)
        self.assertNotIn('local-impact-evidence',index)
        self.assertFalse((ROOT/'dist/scripts/intel_local_impact_evidence.mjs').exists())

    def test_public_app_has_no_local_impact_ui_or_record_fixture(self):
        index=(ROOT/'index.html').read_text()
        self.assertNotIn('localImpact',index)
        self.assertNotIn('splashover',index)
        self.assertFalse((ROOT/'data/intel').exists())
