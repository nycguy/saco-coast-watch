import hashlib
import json
import re
import subprocess
import unittest
from pathlib import Path


ROOT = Path('/tmp/sacocast-gates')
RESULT = ROOT / 'results/sci-002-gates-qualification.json'
SCRIPT = ROOT / 'scripts/qualify_gates.py'


class GateQualificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run(['python3', str(SCRIPT)], check=True)
        cls.data = json.loads(RESULT.read_text())

    def test_coverage_recomputed_against_audit(self):
        c = self.data['coverage']
        noaa = c['sources']['noaa_enc_depth_areas']
        usgs = c['sources']['usgs_3dhp_waterbody']
        self.assertAlmostEqual(noaa['primary_fraction'], 0.734874, places=5)
        self.assertAlmostEqual(noaa['domain_fraction'], 0.491276, places=5)
        self.assertAlmostEqual(usgs['primary_fraction'], 0.720431, places=5)
        self.assertAlmostEqual(usgs['domain_fraction'], 0.496680, places=5)
        self.assertEqual(noaa['feature_count'], 287)
        self.assertEqual(c['bathymetry_attributes']['noaa_sounding_z_native']['count'], 1498)

    def test_gates_remain_closed_without_inference(self):
        g = self.data['gate_decisions']
        self.assertTrue(g['authoritative_water_geometry'])
        self.assertTrue(g['charted_bathymetry_footprint'])
        self.assertFalse(g['continuous_local_bathymetry'])
        self.assertFalse(g['common_vertical_reference'])
        self.assertFalse(g['independent_spatial_flood_validation'])
        self.assertFalse(g['dynamic_model'])
        self.assertFalse(self.data['method']['vertical_conversion'])
        self.assertFalse(self.data['method']['dynamic_model'])

    def test_candidate_leads_have_no_qualified_geometry_claim(self):
        rows = self.data['independent_spatial_validation_candidates']
        self.assertGreaterEqual(sum(r['official_or_research_lead'] for r in rows), 1)
        self.assertTrue(all(r['qualified_for_spatial_calibration_now'] is False for r in rows))
        self.assertTrue(all(r['has_geometry'] is False for r in rows))
        self.assertTrue(any(r['candidate_id'] == 'CAL-JAN-CAMP-ELLIS-DUNES' for r in rows))

    def test_privacy_sanitization(self):
        text = RESULT.read_text()
        self.assertNotIn('drive.google.com', text)
        self.assertNotIn('oaiusercontent.com', text)
        self.assertNotIn('sdmntpr', text)
        # Drive identifiers commonly begin with 1 and are non-hex opaque
        # strings; SHA-256 values are intentionally allowed by the manifest.
        self.assertNotRegex(text, re.compile(r'(?<![A-Za-z0-9_-])1[A-Za-z0-9_-]{20,}(?![A-Za-z0-9_-])'))
        self.assertTrue(self.data['privacy']['drive_ids_emitted'] is False)
        self.assertTrue(self.data['privacy']['signed_urls_emitted'] is False)

    def test_deterministic_rerun(self):
        before = hashlib.sha256(RESULT.read_bytes()).hexdigest()
        subprocess.run(['python3', str(SCRIPT)], check=True, stdout=subprocess.DEVNULL)
        after = hashlib.sha256(RESULT.read_bytes()).hexdigest()
        self.assertEqual(before, after)


if __name__ == '__main__':
    unittest.main(verbosity=2)
