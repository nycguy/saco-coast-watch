#!/usr/bin/env python3
"""Browser rejection smoke for the Island View Street v1.1 failure contract."""

from __future__ import annotations

import argparse
import copy
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from browser_runtime import launch_configured_browser


ROOT = Path(__file__).resolve().parents[1]
CONSUMER = json.loads((ROOT / "data/research/sci-002-full-backlog/island-view-street-identity-consumer.json").read_text())
PROFILE = (ROOT / "research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.csv").read_text()


def seed_invalid_lkg(page):
    invalid = copy.deepcopy(CONSUMER)
    invalid["road"]["name"] = "Island View Avenue"
    payload = {"product": "coastal-intelligence-platform", "publication_id": "fixture", "data": {"islandViewStreetIdentity": invalid, "islandViewStreetProfile": PROFILE}}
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

        corrupt_image = browser.new_page(viewport={"width": 390, "height": 1000})
        corrupt_image.route("**/data/research/sci-002-full-backlog/results/continuation/roads/island-view-street-longitudinal-profile.png*", lambda route: route.fulfill(status=200, content_type="image/png", body=b"not-a-png"))
        corrupt_image.goto(args.base_url + "?view=atlas", wait_until="networkidle", timeout=45000)
        corrupt_panel = corrupt_image.locator('.island-view-street-panel[data-island-status="unavailable"]')
        corrupt_panel.wait_for(state="visible", timeout=15000)
        assert corrupt_image.locator(".island-view-street-panel table").count() == 0
        corrupt_image.close()

        browser.close()
    print("PASS: Island View invalid LKG and corrupt image inputs fail closed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
