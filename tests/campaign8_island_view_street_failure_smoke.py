#!/usr/bin/env python3
"""Browser rejection smoke for the Island View Street v1.2 integrity contract."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from browser_runtime import launch_configured_browser


ROOT = Path(__file__).resolve().parents[1]
CONSUMER = json.loads((ROOT / "data/research/sci-002-full-backlog/island-view-street-identity-consumer.json").read_text())
PROFILE = (ROOT / "research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.csv").read_text()
CONSUMER_PATH = "data/research/sci-002-full-backlog/island-view-street-identity-consumer.json"
PROFILE_PATH = "data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.csv"
CONSUMER_PIN = {"path": CONSUMER_PATH, "bytes": 5349, "sha256": "46ee6d8c8ad7a42befee3688812117547c810314c1e998e209a550e311722df4"}
PROFILE_PIN = {"path": PROFILE_PATH, "bytes": 10377, "sha256": "52c0b2c19411d41c1a6da8ffdd520e2f300ec08a41bdd8470124c268b015d1f4"}
MAP_BYTES = (ROOT / "research/sci-002-full-backlog/results/continuation/roads/island-view-street-verified-locations-map.png").read_bytes()


def seed_invalid_lkg(page):
    invalid = copy.deepcopy(CONSUMER)
    invalid["road"]["name"] = "Island View Avenue"
    payload = {"product": "coastal-intelligence-platform", "publication_id": "fixture", "data": {"islandViewStreetIdentity": invalid, "islandViewStreetProfile": PROFILE}}
    page.add_init_script(f"localStorage.setItem('cip:verified-publication:v1', {json.dumps(json.dumps(payload))});")


def seed_wrong_cached_readings(page):
    invalid = copy.deepcopy(CONSUMER)
    invalid["verified_measurements"]["native_raster_minimum_m_navd88"] = 99.0
    invalid["recomputed_distances_m"]["centerline_sample_to_published_point"] = 1.0
    identity_text = json.dumps(invalid, indent=2) + "\n"
    payload = {
        "product": "coastal-intelligence-platform",
        "publication_id": "fixture",
        "manifest": {"product_id": "coastal-intelligence-platform", "publication_id": "fixture", "datasets": {CONSUMER_PATH: CONSUMER_PIN, PROFILE_PATH: PROFILE_PIN}},
        "raw": {"islandViewStreetIdentity": identity_text, "islandViewStreetProfile": PROFILE},
        "data": {"islandViewStreetIdentity": invalid, "islandViewStreetProfile": PROFILE},
    }
    page.add_init_script(f"localStorage.setItem('cip:verified-publication:v1', {json.dumps(json.dumps(payload))});")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8765/")
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = launch_configured_browser(playwright, "campaign-8-island-view-street-failure-handling")

        invalid_lkg = browser.new_page(viewport={"width": 390, "height": 1000})
        seed_invalid_lkg(invalid_lkg)
        invalid_lkg.route("**/data/research/sci-002-full-backlog/island-view-street-identity-consumer.json*", lambda route: route.fulfill(status=503, body="unavailable"))
        invalid_lkg.route("**/data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.csv*", lambda route: route.fulfill(status=503, body="unavailable"))
        invalid_lkg.goto(args.base_url + "?view=atlas", wait_until="networkidle", timeout=45000)
        unavailable = invalid_lkg.locator('.island-view-street-panel[data-island-status="unavailable"]')
        unavailable.wait_for(state="visible", timeout=15000)
        assert "unavailable" in unavailable.inner_text().lower()
        assert invalid_lkg.locator(".island-view-street-panel table").count() == 0
        assert invalid_lkg.locator("img[data-island-view-asset]").count() == 0
        invalid_lkg.close()

        wrong_cached = browser.new_page(viewport={"width": 390, "height": 1000})
        seed_wrong_cached_readings(wrong_cached)
        wrong_cached.route("**/data/research/sci-002-full-backlog/island-view-street-identity-consumer.json*", lambda route: route.fulfill(status=503, body="unavailable"))
        wrong_cached.route("**/data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.csv*", lambda route: route.fulfill(status=503, body="unavailable"))
        wrong_cached.goto(args.base_url + "?view=atlas", wait_until="networkidle", timeout=45000)
        cached_panel = wrong_cached.locator('.island-view-street-panel[data-island-status="unavailable"]')
        cached_panel.wait_for(state="visible", timeout=15000)
        assert wrong_cached.locator(".island-view-street-panel table").count() == 0
        assert "99.000000000" not in cached_panel.inner_text()
        wrong_cached.close()

        missing_manifest = browser.new_page(viewport={"width": 390, "height": 1000})
        missing_manifest.route("**/data/publication-manifest.json*", lambda route: route.fulfill(status=503, body="unavailable"))
        missing_manifest.goto(args.base_url + "?view=atlas", wait_until="networkidle", timeout=45000)
        missing_manifest_panel = missing_manifest.locator('.island-view-street-panel[data-island-status="unavailable"]')
        missing_manifest_panel.wait_for(state="visible", timeout=15000)
        assert missing_manifest.locator(".island-view-street-panel table").count() == 0
        missing_manifest.close()

        corrupt_image = browser.new_page(viewport={"width": 390, "height": 1000})
        corrupt_image.route("**/data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.png*", lambda route: route.fulfill(status=200, content_type="image/png", body=b"not-a-png"))
        corrupt_image.goto(args.base_url + "?view=atlas", wait_until="networkidle", timeout=45000)
        corrupt_panel = corrupt_image.locator('.island-view-street-panel[data-island-status="unavailable"]')
        corrupt_panel.wait_for(state="visible", timeout=15000)
        assert corrupt_image.locator(".island-view-street-panel table").count() == 0
        corrupt_image.close()

        substituted_image = browser.new_page(viewport={"width": 390, "height": 1000})
        substituted_image.route("**/data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.png*", lambda route: route.fulfill(status=200, content_type="image/png", body=MAP_BYTES))
        substituted_image.goto(args.base_url + "?view=atlas", wait_until="networkidle", timeout=45000)
        substituted_panel = substituted_image.locator('.island-view-street-panel[data-island-status="unavailable"]')
        substituted_panel.wait_for(state="visible", timeout=15000)
        assert substituted_image.locator(".island-view-street-panel table").count() == 0
        substituted_image.close()

        browser.close()
    print("PASS: Island View invalid LKG, wrong cached readings, corrupt and substituted image inputs fail closed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
