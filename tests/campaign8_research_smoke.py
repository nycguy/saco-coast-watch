#!/usr/bin/env python3
"""Browser smoke for the isolated Campaign VIII research gallery."""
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
        browser = launch_configured_browser(playwright, "campaign-8-research")
        page = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)
        page.goto(args.base_url + "research.html", wait_until="networkidle", timeout=45000)
        assert "Campaign VIII" in page.title()
        assert "Research Lab" in page.locator("h1").inner_text()
        assert "not redistributed here" in page.locator(".warning").inner_text()
        assert page.locator("#pointCloudCanvas").is_visible()
        assert "review-fixture points" in page.locator("#pointCloudReadout").inner_text()
        before = page.locator("#pointCloudReadout").inner_text()
        page.select_option("#yearFilter", "2016")
        assert page.locator("#pointCloudReadout").inner_text() != before
        page.set_viewport_size({"width": 1440, "height": 1000})
        assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
        if args.output_dir:
            args.output_dir.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(args.output_dir / "campaign-8-research-1440.png"), full_page=True)
        print("PASS: Campaign VIII research gallery, filters, canvas and responsive route")
        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
