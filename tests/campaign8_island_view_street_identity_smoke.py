#!/usr/bin/env python3
"""Browser smoke for the Island View Street identity detail."""

from __future__ import annotations

import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

from browser_runtime import launch_configured_browser


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8765/")
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = launch_configured_browser(playwright, "campaign-8-island-view-street-identity")
        for width in (320, 375, 390, 430, 768, 1440):
            page = browser.new_page(viewport={"width": width, "height": 1000})
            page.goto(args.base_url + "?view=atlas", wait_until="networkidle", timeout=45000)
            page.get_by_role("button", name="Test map fallback").click()
            panel = page.locator('.island-view-street-panel[data-island-status="verified"]')
            panel.wait_for(state="visible", timeout=15000)
            text = panel.inner_text()
            assert "Island View Street" in text
            assert "E911 OBJECTID 103539" in text
            assert "EPSG:26919" in text
            assert "115 rows" in text
            assert "3.539999962 m" in text
            assert "3.710000038 m" in text
            assert "Operational use disabled" in text
            assert "pavement" in text.lower()
            images = page.locator('img[data-island-view-asset]')
            assert images.count() == 2
            images.evaluate_all("imgs => Promise.all(imgs.map(img => img.decode()))")
            image_state = images.evaluate_all("imgs => imgs.map(img => ({complete: img.complete, width: img.naturalWidth, height: img.naturalHeight}))")
            assert all(item["complete"] and item["width"] > 0 and item["height"] > 0 for item in image_state)
            assert page.locator('img[alt*="Island View Street locations map"]').count() == 1
            assert page.locator('img[alt*="longitudinal terrain profile"]').count() == 1
            assert page.locator(".island-view-street-panel table").count() == 1
            assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
            if args.output_dir and width == 1440:
                args.output_dir.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(args.output_dir / "campaign-8-island-view-street-identity-1440.png"), full_page=True)
            page.close()
        print("PASS: Island View Street identity detail at 320/375/390/430/768/1440 CSS px")
        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
