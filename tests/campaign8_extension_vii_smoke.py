#!/usr/bin/env python3
"""Browser smoke for the integrated SCI-002 Extension VII panel."""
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
        browser = launch_configured_browser(playwright, "campaign-8-extension-vii")
        page = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)
        page.goto(args.base_url + "?view=science", wait_until="networkidle", timeout=45000)
        body = page.locator("body").inner_text()
        assert "Historical storm and coastal intelligence" in body
        assert "No operational eligibility" in body
        assert "14.572 ft MLLW" not in body
        page.select_option("#extensionViiWindow", "january_13_2024_fixed_window")
        changed = page.locator(".extension-vii-panel").inner_text()
        assert "14.572 ft MLLW" in changed
        assert "9.430 ft native NAVD88" in changed
        assert "Skill not qualified" in changed
        assert "not closures" in changed
        assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
        page.set_viewport_size({"width": 1440, "height": 1000})
        assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
        if args.output_dir:
            args.output_dir.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(args.output_dir / "campaign-8-extension-vii-1440.png"), full_page=True)
        print("PASS: Extension VII historical, network, monitoring and uncertainty panel at 390/1440 CSS px")
        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
