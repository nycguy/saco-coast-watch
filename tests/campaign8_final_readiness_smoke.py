#!/usr/bin/env python3
"""Independent-readiness browser smoke for the exact Campaign VIII candidate."""
from __future__ import annotations

import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

from browser_runtime import launch_configured_browser


WIDTHS = (320, 375, 390, 430, 768, 1440)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8878/")
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = launch_configured_browser(playwright, "campaign-8-final-readiness")
        page = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)
        page.goto(args.base_url + "?view=science", wait_until="networkidle", timeout=45000)
        assert "Independent-readiness evidence" in page.locator("body").inner_text()
        page.select_option("#continuationFocus", "terrain")
        terrain = page.locator(".continuation-panel").inner_text()
        assert "Island View Street" in terrain and "Island View Avenue" in terrain
        page.select_option("#continuationFocus", "gates")
        gates = page.locator(".continuation-panel").inner_text()
        assert "Not qualified" in gates and "ENC depth polygons" in gates
        for width in WIDTHS:
            page.set_viewport_size({"width": width, "height": 900})
            assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
        page.goto(args.base_url + "?view=monitor", wait_until="networkidle", timeout=45000)
        monitor = page.locator("body").inner_text()
        assert "notification preferences" in monitor.lower()
        assert "no delivery" in monitor.lower()
        if args.output_dir:
            args.output_dir.mkdir(parents=True, exist_ok=True)
            page.goto(args.base_url + "?view=science", wait_until="networkidle", timeout=45000)
            page.set_viewport_size({"width": 390, "height": 844})
            page.screenshot(path=str(args.output_dir / "campaign8-science-390.png"), full_page=True)
            page.set_viewport_size({"width": 1440, "height": 1000})
            page.screenshot(path=str(args.output_dir / "campaign8-science-1440.png"), full_page=True)
        print("PASS: final readiness science interaction and responsive widths 320/375/390/430/768/1440")
        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
