#!/usr/bin/env python3
"""Campaign VI nonproduction PWA/browser smoke; emulation is not device acceptance."""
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
    if args.output_dir:
        args.output_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = launch_configured_browser(playwright, "campaign-6-pwa")
        page = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)
        page.add_init_script("""
          window.__permissionCalls = 0;
          if (window.Notification) {
            const original = Notification.requestPermission.bind(Notification);
            Notification.requestPermission = (...args) => { window.__permissionCalls += 1; return original(...args); };
          }
        """)
        page.goto(args.base_url + "?view=monitor", wait_until="networkidle", timeout=45000)
        assert page.locator("h1").inner_text() == "Monitor"
        assert "SacoCast Coastal Intelligence" in page.locator(".brand").inner_text()
        assert page.locator('link[rel="manifest"]').get_attribute("href") == "manifest.webmanifest"
        assert page.get_by_role("button", name="Enable notifications").is_visible()
        assert page.evaluate("window.__permissionCalls") == 0
        assert page.get_by_text("On iPhone: open in Safari", exact=False).is_visible()
        page.get_by_role("button", name="Prepare test notification").click()
        assert "Test notification fixture" in page.locator(".notification-history").inner_text()
        for width in (320, 375, 390, 430, 768, 1440):
            page.set_viewport_size({"width": width, "height": 1000})
            assert page.locator("h1").inner_text() == "Monitor"
            assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
        page.goto(args.base_url + "?view=outlook", wait_until="networkidle", timeout=45000)
        assert page.locator("h1").inner_text() == "Outlook"
        if args.output_dir:
            page.screenshot(path=str(args.output_dir / "campaign-6-monitor-390.png"), full_page=True)
        print("PASS: Campaign VI PWA identity, install/permission workflow, local lifecycle rehearsal, deep link and responsive shell")
        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
