"""Independent Stream C qualification for the Campaign VIII PWA/alerts shell.

This file is intentionally an audit layer.  It uses local files, a temporary
offline candidate, SQLite's D1-compatible SQL surface, and Node mocks only.
It never enrolls a browser, calls the Worker, sends push/email, or writes a
production database.
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.build_campaign8_candidate import build_candidate


ROOT = Path(__file__).resolve().parents[1]
NODE = ["node", "--input-type=module", "-e"]
DEVICE_ID = "11111111-1111-4111-8111-111111111111"
TOKEN = "a" * 64


def node(script: str) -> None:
    result = subprocess.run(NODE + [script], cwd=ROOT, capture_output=True, text=True)
    if result.returncode:
        raise AssertionError(f"node probe failed:\nSTDOUT\n{result.stdout}\nSTDERR\n{result.stderr}")


class Campaign8PwaNotificationQualificationTests(unittest.TestCase):
    def test_manifests_scope_icons_and_legacy_artifact_paths(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertRegex(html, r'<link[^>]+rel="manifest"[^>]+href="manifest\.webmanifest(?:\?|" )')
        self.assertTrue((ROOT / "push-sw.js").is_file())
        self.assertTrue((ROOT / "platform/push-sw.js").is_file())
        self.assertTrue((ROOT / "eastcast/index.html").is_file())
        for relative in ("manifest.webmanifest", "platform/manifest.webmanifest"):
            manifest = json.loads((ROOT / relative).read_text(encoding="utf-8"))
            self.assertEqual(manifest["display"], "standalone")
            self.assertEqual(manifest["scope"], "./")
            self.assertTrue(manifest["start_url"].startswith("./"))
            for icon in manifest["icons"]:
                # platform/ is an assembly source; its icon paths are copied
                # to the artifact root by build_platform_artifact.py.
                icon_path = (ROOT / icon["src"]).resolve()
                self.assertTrue(icon_path.is_file(), icon_path)
                self.assertGreater(icon_path.stat().st_size, 0)
                self.assertRegex(icon["sizes"], r"^(192|512)x\1$")
        # The legacy route remains a real route, not a candidate-only redirect.
        self.assertIn("id=\"alertsButton\"", html)
        self.assertIn("id=\"alertsDialog\"", html)

    def test_standalone_home_screen_and_permission_gate_are_fail_closed(self):
        node(
            """
            import assert from 'node:assert/strict';
            import { pushCapability } from './js/push-subscriptions.mjs';
            const base={secureContext:true,serviceWorker:true,pushManager:true,notification:{permission:'default'}};
            assert.equal(pushCapability({...base,userAgent:'Mozilla/5.0 (iPhone)',standalone:false}).supported,false);
            assert.match(pushCapability({...base,userAgent:'Mozilla/5.0 (iPhone)',standalone:false}).reason,/Home Screen/);
            assert.equal(pushCapability({...base,userAgent:'Mozilla/5.0 (iPhone)',standalone:true}).supported,true);
            assert.equal(pushCapability({...base,userAgent:'Mozilla/5.0',standalone:false}).supported,true);
            assert.equal(pushCapability({...base,secureContext:false}).supported,false);
            assert.equal(pushCapability({...base,notification:{permission:'denied'}}).supported,false);
            """
        )
        source = (ROOT / "js/push-ui.mjs").read_text(encoding="utf-8")
        self.assertIn("display-mode: standalone", source)
        self.assertIn("navigator.standalone === true", source)
        self.assertIn("requestPermission()", (ROOT / "js/push-subscriptions.mjs").read_text(encoding="utf-8"))
        self.assertIn("enrollPushFromGesture", (ROOT / "js/push-subscriptions.mjs").read_text(encoding="utf-8"))

    def test_accessible_permission_preferences_quiet_hours_and_delete_boundary(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        for control in ("pushEnable", "pushStarts", "pushEnds", "pushChanges", "pushSounds", "pushTest", "pushDisable", "alertsClose"):
            self.assertIn(f'id="{control}"', html)
        self.assertIn('aria-haspopup="dialog"', html)
        self.assertIn('aria-labelledby="alertsDialogTitle"', html)
        self.assertIn('role="status" aria-live="polite"', html)
        self.assertIn("<legend>Coastal Event Notifications</legend>", html)
        self.assertIn("<legend>Custom Threshold Alerts</legend>", html)
        for control in ("pushQuietHoursEnabled", "pushQuietStart", "pushQuietEnd", "pushQuietTimezone", "pushCriticalOverride"):
            self.assertIn(f'id="{control}"', html)
        self.assertIn("quietHours", (ROOT / "js/push-ui.mjs").read_text(encoding="utf-8"))
        node(
            """
            import assert from 'node:assert/strict';
            import { isQuietHours, normalizeNotificationPreferences } from './platform/controls.mjs';
            assert.equal(isQuietHours('23:30','22:00','07:00'),true);
            assert.equal(isQuietHours('12:00','22:00','07:00'),false);
            assert.equal(isQuietHours('12:00','12:00','12:00'),true);
            const prefs=normalizeNotificationPreferences({enabled:true,locations:['private-address'],quietHours:{start:'bad',timezone:'bad'}},['ferry-beach-saco']);
            assert.deepEqual(prefs.quietHours,{enabled:true,start:'22:00',end:'07:00',timezone:'America/New_York'});
            """
        )
        node(
            """
            import assert from 'node:assert/strict';
            import { DEFAULT_EVENT_NOTIFICATION_PREFERENCES } from './js/push-subscriptions.mjs';
            assert.deepEqual(DEFAULT_EVENT_NOTIFICATION_PREFERENCES.quietHours,{enabled:false,start:'22:00',end:'07:00',timezone:'America/New_York'});
            assert.equal(DEFAULT_EVENT_NOTIFICATION_PREFERENCES.criticalHazardOverride,true);
            """
        )
        node(
            f"""
            import assert from 'node:assert/strict';
            import {{ validateEventPreferences }} from './alerts/src/push-validation.mjs';
            import {{ disableCoastalNotifications }} from './js/push-subscriptions.mjs';
            assert.deepEqual(validateEventPreferences(null).quietHours, {{enabled:false,start:'22:00',end:'07:00',timezone:'America/New_York'}});
            assert.deepEqual(validateEventPreferences({{starts:false}}).quietHours, {{enabled:false,start:'22:00',end:'07:00',timezone:'America/New_York'}});
            assert.equal(validateEventPreferences({{sound:'yes'}}), null);
            const calls=[]; const values=new Map([['sacocast.push.device.v1',JSON.stringify({{deviceId:'{DEVICE_ID}',token:'{TOKEN}'}})]]);
            const storage={{getItem:k=>values.get(k)||null,removeItem:k=>values.delete(k)}};
            globalThis.fetch=async (url, options)=>{{ calls.push([String(url),options]); return new Response('{{"disabled":true}}',{{status:200,headers:{{'content-type':'application/json'}}}}); }};
            let unsubscribed=false;
            const serviceWorker={{getRegistration:async()=>({{pushManager:{{getSubscription:async()=>({{unsubscribe:async()=>{{unsubscribed=true;return true;}}}})}}}})}};
            const result=await disableCoastalNotifications({{serviceWorker,storage}});
            assert.equal(result.disabled,true); assert.equal(unsubscribed,true); assert.equal(storage.getItem('sacocast.push.device.v1'),null);
            assert.equal(calls[0][0].endsWith('/push/devices/disable'),true); assert.equal(calls[0][1].method,'POST');
            """
        )

    def test_shared_email_push_eligibility_rejects_research_stale_wrong_location_and_malformed(self):
        node(
            """
            import assert from 'node:assert/strict';
            import { notificationEligibility, measurementEligibility } from './alerts/src/notification-contract.mjs';
            const now=Date.parse('2026-12-12T18:00:00Z');
            const qualified={locationId:'portland-8418150',sourceRole:'observation',sourceId:'noaa-8418150',sourceTime:'2026-12-12T17:50:00Z',freshness:'fresh',maturity:'scientifically_qualified_observation'};
            assert.equal(notificationEligibility(qualified,{allowedLocations:['portland-8418150'],now}).eligible,true);
            for (const [name,input,reason] of [
              ['research',{...qualified,maturity:'hypothetical_research_scenario'},'maturity_not_eligible'],
              ['stale',{...qualified,freshness:'stale'},'freshness_not_eligible'],
              ['wrong location',{...qualified},'location_not_qualified'],
              ['malformed time',{...qualified,sourceTime:'not-a-date'},'source_time_malformed'],
              ['future',{...qualified,sourceTime:'2026-12-12T18:01:00Z'},'source_time_stale_or_future'],
              ['missing',{...qualified,sourceId:''},'missing_required_metadata']
            ]) { const options={now}; if(name==='wrong location') options.allowedLocations=['camp-ellis']; assert.equal(notificationEligibility(input,options).reason,reason,name); }
            assert.equal(measurementEligibility({...qualified,value:12,time:qualified.sourceTime},{allowedLocations:['portland-8418150'],now}).eligible,true);
            """
        )
        worker = (ROOT / "alerts/src/worker.mjs").read_text(encoding="utf-8")
        threshold = (ROOT / "alerts/src/push-threshold-checks.mjs").read_text(encoding="utf-8")
        self.assertIn("measurementEligibility", worker)
        self.assertIn("measurementEligibility", threshold)
        self.assertIn("eligibleMeasurement(m, t*1000)", worker)
        self.assertIn("return eligibility.eligible ? reading : null", threshold)

    def test_payload_compatibility_preferences_and_scoped_deep_links(self):
        node(
            """
            import assert from 'node:assert/strict';
            import { validateEventPreferences } from './alerts/src/push-validation.mjs';
            import { normalizeThresholdPreferences } from './alerts/src/threshold-preferences.mjs';
            import { thresholdNotificationUrl, TEST_NOTIFICATION_URL } from './alerts/src/push-destinations.mjs';
            assert.deepEqual(validateEventPreferences({starts:false,ends:true,changes:false}),{starts:false,ends:true,changes:false,sound:true,quietHours:{enabled:false,start:'22:00',end:'07:00',timezone:'America/New_York'},criticalHazardOverride:true});
            assert.equal(validateEventPreferences([]),null);
            const t=normalizeThresholdPreferences({metrics:{},channels:{push:true,email:false}});
            assert.equal(t.channels.push,true); assert.equal(t.channels.email,false);
            assert.equal(TEST_NOTIFICATION_URL.includes('openAlerts=1'),true);
            assert.equal(thresholdNotificationUrl('wind').endsWith('#weatherHeading'),true);
            """
        )
        sw = (ROOT / "push-sw.js").read_text(encoding="utf-8")
        destinations = (ROOT / "alerts/src/push-destinations.mjs").read_text(encoding="utf-8")
        self.assertIn("message.application !== 'SacoCast'", sw)
        self.assertIn("'start', 'end', 'change', 'threshold', 'test'", sw)
        self.assertIn("notificationclick", sw)
        self.assertIn("openAlerts=1", destinations)
        self.assertIn("origin === SITE_SCOPE.origin", sw)

    def test_additive_d1_migrations_preserve_email_and_support_mock_rollback_boundary(self):
        db = sqlite3.connect(":memory:")
        db.execute("PRAGMA foreign_keys=ON")
        migrations = [ROOT / "alerts/migrations" / f"000{i}_{name}.sql" for i, name in enumerate(("init", "event_notifications", "push_devices", "push_delivery_queue", "push_threshold_preferences", "worker_cron_health"), 1)]
        db.executescript(migrations[0].read_text(encoding="utf-8"))
        db.execute("INSERT INTO subscribers VALUES(?,?,?,?,?,?,?)", ("subscriber", "owner@example.org", 1, "{}", 0, 1, 1))
        db.execute("INSERT INTO alert_state VALUES(?,?,?,?,?)", ("subscriber", "email", "waterObserved", 1, 100))
        for migration in migrations[1:]:
            sql = migration.read_text(encoding="utf-8")
            executable = "\n".join(line for line in sql.splitlines() if not line.lstrip().startswith("--"))
            self.assertIsNone(re.search(r"(?im)^\s*(DROP|DELETE|UPDATE|ALTER)\b", executable), migration.name)
            db.executescript(sql)
        db.execute("INSERT INTO push_devices VALUES(?,?,?,?,?,?,?,?,?)", (DEVICE_ID, "https://web.push.apple.com/device", "p" * 87, "a" * 22, "b" * 64, '{}', 1, 1, 1))
        db.execute("INSERT INTO push_threshold_preferences VALUES(?,?,?,?)", (DEVICE_ID, None, '{}', 1))
        db.execute("INSERT INTO push_delivery_queue VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", ("queue", DEVICE_ID, "event", "start", None, '{}', "pending", 0, 1, 1, None, None))
        db.execute("DELETE FROM push_devices WHERE id=?", (DEVICE_ID,))
        self.assertEqual(db.execute("SELECT email FROM subscribers").fetchone(), ("owner@example.org",))
        self.assertEqual(db.execute("SELECT * FROM alert_state").fetchone()[:2], ("subscriber", "email"))
        self.assertEqual(db.execute("SELECT COUNT(*) FROM push_threshold_preferences").fetchone()[0], 0)
        self.assertEqual(db.execute("SELECT COUNT(*) FROM push_delivery_queue").fetchone()[0], 0)
        db.close()
        plan = (ROOT / "docs/campaign-8/RELEASE-AND-ROLLBACK-PLAN.md").read_text(encoding="utf-8")
        self.assertIn("expire the", plan)
        self.assertIn("serve the prior candidate", plan)
        self.assertIn("no Pages, Worker/D1, subscriber, VAPID, schedule", plan)

    def test_offline_candidate_contains_hashed_pwa_paths_and_legacy_routes(self):
        with tempfile.TemporaryDirectory(prefix="sacocast-c8-stream-c-") as temp:
            artifact = Path(temp) / "candidate"
            build_candidate(artifact, offline=True, commit="baf7115ee56d9ab8946749bc33cc15a4a366f873", branch="implementation/coastal-platform-campaign-8")
            candidate = json.loads((artifact / "data/review-candidate.json").read_text(encoding="utf-8"))
            self.assertFalse(candidate["production_connection"])
            self.assertFalse(candidate["worker_d1_connection"])
            self.assertFalse(candidate["subscriber_enrollment"])
            self.assertIn("../index.html", candidate["legacy_routes_preserved"])
            self.assertIn("../eastcast/index.html", candidate["legacy_routes_preserved"])
            publication = json.loads((artifact / "data/publication-manifest.json").read_text(encoding="utf-8"))
            self.assertGreaterEqual(len(publication["datasets"]), 55)
            for relative, record in publication["datasets"].items():
                path = artifact / relative
                self.assertTrue(path.is_file(), relative)
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), record["sha256"], relative)
            for relative in ("index.html", "manifest.webmanifest", "push-sw.js", "data/publication-manifest.json"):
                self.assertTrue((artifact / relative).is_file(), relative)
            self.assertIn("SacoCast", (artifact / "index.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
