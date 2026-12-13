import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]


class OptionalWebcamPublicationContractTests(unittest.TestCase):
    def test_live_publication_does_not_install_from_unrelated_package_sources(self):
        workflow = (ROOT / '.github/workflows/update-wind-and-publish.yml').read_text(encoding='utf-8')
        block = workflow.split('      - name: Capture current coastal webcam previews', 1)[1].split('      - name: Assemble site', 1)[0]
        self.assertIn('command -v ffmpeg', block)
        self.assertIn('publishing an explicit unavailable camera state', block)
        self.assertIn('scripts/fetch_webcam_snapshots.py', block)
        self.assertNotIn('apt-get', block)
        self.assertNotIn('pip install', block)

    def test_history_capture_keeps_authoritative_history_independent_of_optional_archive(self):
        workflow = (ROOT / '.github/workflows/capture-history.yml').read_text(encoding='utf-8')
        block = workflow.split('      - name: Archive Ferry Beach frame during significant conditions', 1)[1].split('      - name: Validate durable history', 1)[0]
        self.assertIn('command -v ffmpeg', block)
        self.assertIn('durable coastal history remains publishable', block)
        self.assertIn('scripts/archive_ferry_camera.py', block)
        self.assertNotIn('apt-get', block)

    def test_collectors_have_bounded_retry_and_no_fake_fallback(self):
        source = (ROOT / 'scripts/fetch_webcam_snapshots.py').read_text(encoding='utf-8')
        self.assertIn('retries=1', source)
        self.assertIn('timeout=35', source)
        self.assertIn('status":"unavailable"', source)
        self.assertIn('image":None', source)
        archive = (ROOT / 'scripts/archive_ferry_camera.py').read_text(encoding='utf-8')
        self.assertIn('timeout=35', archive)
        self.assertIn('result["error"]', archive)


if __name__ == '__main__':
    unittest.main()
