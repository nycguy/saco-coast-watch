#!/usr/bin/env python3
"""Browser smoke for the Campaign VIII roadway-QC consumer view."""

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
        browser = launch_configured_browser(playwright, "campaign-8-road-qc")
        for width in (390, 1440):
            page = browser.new_page(viewport={"width": width, "height": 1000})
            page.goto(args.base_url + "?view=atlas", wait_until="networkidle", timeout=45000)
            page.get_by_role("button", name="Test map fallback").click()
            panel = page.locator(".road-qc-panel")
            assert panel.is_visible()
            text = panel.inner_text()
            assert "Terrain-centerline candidates" in text
            assert "Operational use disabled" in text
            assert "Eagle Avenue" in text and "Island View Avenue" in text
            assert "near intersection: confirmed" in text
            assert "pavement survey unsupported" in text
            assert "NAVD88" in text and "EPSG:26919" in text
            pavement = page.locator(".pavement-qc-panel")
            assert pavement.is_visible()
            pavement_text = pavement.inner_text()
            assert "Pavement-supported ground check" in pavement_text
            assert "Access window" in pavement_text and "Interior window" in pavement_text
            assert "not a pavement survey" in pavement_text
            extension_panel = page.locator(".science-extension-panel")
            assert extension_panel.is_visible()
            assert "Corrected Extension V modeled road scenarios" in extension_panel.inner_text()
            assert "Extension VI" in extension_panel.inner_text()
            assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
            if args.output_dir and width == 1440:
                args.output_dir.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(args.output_dir / "campaign-8-road-qc-1440.png"), full_page=True)
            page.close()
        print("PASS: Campaign VIII roadway QC research-only consumer at 390/1440 CSS px")
        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
