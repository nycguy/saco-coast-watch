import json
import re
import tempfile
import unittest
from pathlib import Path

from scripts.build_platform_artifact import build


ROOT = Path(__file__).resolve().parents[1]


class Campaign6PwaTests(unittest.TestCase):
    def test_platform_declares_online_first_pwa_identity(self):
        html = (ROOT / "platform/index.html").read_text(encoding="utf-8")
        manifest = json.loads((ROOT / "platform/manifest.webmanifest").read_text(encoding="utf-8"))
        self.assertIn('rel="manifest"', html)
        self.assertIn('apple-touch-icon', html)
        self.assertEqual(manifest["id"], "./")
        self.assertEqual(manifest["display"], "standalone")
        self.assertEqual(manifest["short_name"], "SacoCast Review")
        self.assertEqual({icon["sizes"] for icon in manifest["icons"]}, {"192x192", "512x512"})
        self.assertTrue(any(icon["purpose"] == "maskable" for icon in manifest["icons"]))

    def test_build_carries_every_pwa_asset(self):
        with tempfile.TemporaryDirectory() as directory:
            artifact = Path(directory) / "artifact"
            build(artifact, offline=True)
            manifest = json.loads((artifact / "manifest.webmanifest").read_text(encoding="utf-8"))
            for icon in manifest["icons"]:
                self.assertTrue((artifact / icon["src"]).is_file(), icon["src"])
            self.assertTrue((artifact / "apple-touch-icon.png").is_file())
            self.assertTrue((artifact / "push-sw.js").is_file())
            self.assertTrue((artifact / "time-format.mjs").is_file())
            html = (artifact / "index.html").read_text(encoding="utf-8")
            for asset in re.findall(r'(?:href|src)="([^"]+)"', html):
                if asset.startswith(("http", "#")):
                    continue
                self.assertTrue((artifact / asset).is_file(), asset)

    def test_service_worker_is_push_only_and_scoped(self):
        worker = (ROOT / "platform/push-sw.js").read_text(encoding="utf-8")
        self.assertIn("notificationclick", worker)
        self.assertIn("freshDataRequired: true", worker)
        self.assertIn("renotify: false", worker)
        self.assertIn("message.application !== APP", worker)
        self.assertNotIn("caches.open", worker)
        self.assertNotIn("addEventListener('fetch'", worker)

    def test_initial_load_does_not_request_notification_permission(self):
        app = (ROOT / "platform/app.mjs").read_text(encoding="utf-8")
        self.assertIn("request-notification-permission", app)
        self.assertNotIn("Notification.requestPermission()", app.split("async function boot()", 1)[1])
        self.assertIn("registerNotificationWorker", app)
        self.assertIn("freshness", app)

    def test_eastern_display_contract_replaces_raw_human_timestamps(self):
        app = (ROOT / "platform/app.mjs").read_text(encoding="utf-8")
        self.assertIn("formatEastern", app)
        self.assertIn("Time (Eastern)", app)
        self.assertIn("Valid start (Eastern)", app)
        self.assertNotIn("<td>${esc(row.observed_at)}", app)
        self.assertNotIn("<td>${esc(point.valid_at)}", app)
        self.assertNotIn("${esc(item.at)} · local review fixture", app)
        self.assertIn("${esc(date(item.at))} · local review fixture", app)

    def test_current_platform_and_eastcast_do_not_boot_leaflet_from_a_cdn(self):
        platform = (ROOT / "platform/index.html").read_text(encoding="utf-8")
        eastcast = (ROOT / "eastcast/index.html").read_text(encoding="utf-8")
        self.assertIn('src="vendor/leaflet-1.9.4.js"', platform)
        self.assertIn('href="../js/vendor/leaflet-1.9.4.css"', eastcast)
        self.assertIn('src="../js/vendor/leaflet-1.9.4.js"', eastcast)
        self.assertNotIn("unpkg.com/leaflet", eastcast)
        self.assertNotIn("cdn.jsdelivr.net/npm/leaflet", eastcast)


if __name__ == "__main__":
    unittest.main()
