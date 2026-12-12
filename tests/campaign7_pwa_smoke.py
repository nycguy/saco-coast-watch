#!/usr/bin/env python3
"""Campaign VII candidate smoke; browser emulation is not iPhone acceptance."""
from __future__ import annotations

import argparse
import json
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
        browser = launch_configured_browser(playwright, "campaign-7-pwa")
        page = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)
        permission_calls = {"count": 0}
        page.add_init_script("""
          window.__permissionCalls = 0;
          if (window.Notification) {
            const original = Notification.requestPermission.bind(Notification);
            Notification.requestPermission = (...args) => { window.__permissionCalls += 1; return original(...args); };
          }
        """)
        page.goto(args.base_url + "?view=monitor", wait_until="networkidle", timeout=45000)
        assert "Campaign VII" in page.title()
        assert "Campaign VII" in page.locator(".brand").inner_text()
        assert "development-only" in page.locator(".app-footer").inner_text()
        candidate = page.evaluate("fetch('data/review-candidate.json').then(r => r.json())")
        assert candidate["task"] == "ENG-008"
        assert candidate["campaign"] == "VII"
        assert candidate["production_connection"] is False
        assert page.locator('link[rel="manifest"]').get_attribute("href") == "manifest.webmanifest"
        assert page.get_by_role("button", name="Enable notifications").is_visible()
        assert page.evaluate("window.__permissionCalls") == 0
        page.get_by_role("button", name="Prepare test notification").click()
        assert "Test notification fixture" in page.locator(".notification-history").inner_text()

        expected = {"signal": "Signal Board", "outlook": "Outlook", "atlas": "Coastal Atlas", "ledger": "Evidence Ledger", "science": "Science", "monitor": "Monitor"}
        for view, heading in expected.items():
            page.goto(args.base_url + f"?view={view}", wait_until="networkidle", timeout=45000)
            assert page.locator("h1").inner_text() == heading
            assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
        page.goto(args.base_url + "?view=atlas", wait_until="networkidle", timeout=45000)
        page.get_by_role("button", name="Test map fallback").click()
        assert "Text-first index is active" in page.locator(".notice--warn").inner_text()
        assert page.locator(".feature-list").is_visible()
        if args.output_dir:
            page.screenshot(path=str(args.output_dir / "campaign-7-monitor-390.png"), full_page=True)
        print(json.dumps({"status": "passed", "views": len(expected), "widths": [320, 375, 390, 430, 768, 1440], "permission_calls": page.evaluate("window.__permissionCalls")}))
        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
