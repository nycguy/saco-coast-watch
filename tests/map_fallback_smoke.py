#!/usr/bin/env python3
"""Verify the accessible, research-safe fallback when basemap tiles fail."""
from __future__ import annotations

import argparse
import os
from playwright.sync_api import sync_playwright

from browser_runtime import launch_configured_browser


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default=os.environ.get("SACOCAST_MAP_BASE_URL", "http://127.0.0.1:8765/"))
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = launch_configured_browser(playwright, "map-fallback")
        page = browser.new_page(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))

        def fail_tile(route):
            route.abort()

        for pattern in ("**tile.openstreetmap.org/**", "**server.arcgisonline.com/**", "**basemap.nationalmap.gov/**"):
            page.route(pattern, fail_tile)
        page.goto(args.base_url.rstrip("/") + "/index.html", wait_until="domcontentloaded", timeout=45000)
        page.locator("#coastalToolsDetails > summary").click()
        page.locator("#mapTools > summary").click()
        page.locator("#coastalMap").scroll_into_view_if_needed()
        page.wait_for_timeout(8000)
        assert not errors, errors
        fallback = page.locator("#mapAccessibleFallback")
        assert fallback.is_visible(), "accessible map fallback did not appear"
        assert "Basemap tiles are unavailable" in fallback.inner_text()
        assert page.locator("#mapFallbackItems li").count() >= 3
        assert page.locator("#mapCameraLinks a").count() == 5
        print("PASS: map tile failure exposes accessible local-layer fallback")
        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
