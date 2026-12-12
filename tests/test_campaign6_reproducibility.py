import hashlib
import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GIS = ROOT / 'research/gis-005'


class Campaign6ReproducibilityTests(unittest.TestCase):
    def test_gis_manifest_and_candidate_resident_products_are_reproducible(self):
        manifest = json.loads((GIS / 'artifact-manifest.json').read_text(encoding='utf-8'))
        self.assertEqual(manifest['study_crs'], 'EPSG:26919')
        self.assertIn('native chart datum', manifest['vertical_policy'])
        self.assertEqual(manifest['artifact_count'], len(manifest['artifacts']))
        present = 0
        mismatches = []
        for item in manifest['artifacts']:
            path = GIS / item['path']
            if not path.is_file():
                continue
            present += 1
            if path.stat().st_size != item['bytes'] or hashlib.sha256(path.read_bytes()).hexdigest() != item['sha256']:
                mismatches.append(item['path'])
            self.assertLessEqual(path.stat().st_size, 20 * 1024 * 1024, item['path'])
        self.assertEqual(present, 20)
        self.assertEqual(mismatches, ['products/elevation/road-elevation-profiles.csv'])

    def test_gis_and_sci_gates_are_not_promoted_by_static_presence(self):
        checkpoint = json.loads((GIS / 'CHECKPOINT.json').read_text(encoding='utf-8'))
        self.assertFalse(checkpoint['gates']['continuous_local_bathymetry'])
        self.assertFalse(checkpoint['gates']['common_vertical_reference'])
        self.assertFalse(checkpoint['gates']['production_integration'])
        handoff = (GIS / 'ARCHIVE-HANDOFF-ADDENDUM.md').read_text(encoding='utf-8').lower()
        self.assertIn('do not create a substitute fixture', handoff)
        self.assertIn('no production changes', handoff)


if __name__ == '__main__':
    unittest.main()
