#!/usr/bin/env python3
"""Browser smoke for the integrated SCI-002 Extension VIII surfaces."""
from __future__ import annotations

import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

from browser_runtime import launch_configured_browser


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8878/")
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = launch_configured_browser(playwright, "campaign-8-extension-viii")
        page = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)
        page.goto(args.base_url + "?view=ledger", wait_until="networkidle", timeout=45000)
        body = page.locator("body").inner_text()
        assert "Archive-wide event catalogue" in body
        assert "98 of 98 episodes" in body
        assert "921,179 qualified of 937,688" in body
        assert "no portland mllw transfer" in body.lower()
        page.locator("#extensionViiiSearch").fill("2024")
        assert "2024" in page.locator(".extension-viii-catalog").inner_text()
        page.select_option("#extensionViiiSeverity", "major")
        filtered = page.locator(".extension-viii-catalog").inner_text()
        assert "1 of 98 episodes" in filtered
        page.locator("[data-extension-viii-event]").first.click()
        assert "Departure at peak" in page.locator(".extension-viii-catalog").inner_text()
        page.goto(args.base_url + "?view=science", wait_until="networkidle", timeout=45000)
        science = page.locator("body").inner_text()
        assert "Archive, network and exposure controls" in science
        assert "2 / 16 / 112" in science
        assert "not route or closure" in science.lower()
        assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
        page.set_viewport_size({"width": 1440, "height": 1000})
        assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
        if args.output_dir:
            args.output_dir.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(args.output_dir / "campaign-8-extension-viii-1440.png"), full_page=True)
        print("PASS: Extension VIII archive catalogue and spatial controls at 390/1440 CSS px")
        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
