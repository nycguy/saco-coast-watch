#!/usr/bin/env python3
"""Browser smoke for the development-only Coastal Intelligence Platform artifact."""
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
        browser = launch_configured_browser(playwright, "coastal-intelligence-platform")
        page = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)
        page.goto(args.base_url, wait_until="networkidle", timeout=45000)
        assert page.locator("h1").inner_text() == "Coastal Intelligence Platform"
        assert page.locator("#integrityStatus").inner_text() == "Verified publication"
        assert page.locator("#historyStatus").inner_text() == "240 observations"
        assert page.locator("#stormsStatus").inner_text() == "4 events"
        assert "January 2018 Coastal Flood" in page.locator("#stormSelect").inner_text()
        assert "Portland gauge 8418150" in page.locator("#stormSummary").inner_text()
        assert "Issued forecast archive: 1 retained run" in page.locator("#forecastArchiveStatus").inner_text()
        assert "verification insufficient_sample" in page.locator("#forecastArchiveStatus").inner_text()
        assert "Linear wave energy density:" in page.locator("#waveEnergyStatus").inner_text()
        assert page.locator("#geoStatus").inner_text() == "10 beaches"
        assert "4 historical shoreline features" in page.locator("#geoSummary").inner_text()
        assert page.locator("#riverStatus").inner_text() == "Unavailable"
        assert "HTTP 403" in page.locator("#riverSummary").inner_text()
        assert "captured frames unavailable" in page.locator("#cameraStatus").inner_text()
        assert "27 datasets" in page.locator("#resourceStatus").inner_text()
        assert page.locator("#catalogStatus").inner_text() == "98 episodes"
        assert "54 descriptive event clusters" in page.locator("#catalogSummary").inner_text()
        assert page.locator("#historicalExportStatus").inner_text() == "Available"
        assert "2,832,571 rows" in page.locator("#historicalExportSummary").inner_text()
        assert "Historical threshold explorer" in page.locator("#catalogHeading").inner_text()
        assert page.locator("#comparisonStatus").inner_text() == "4 events"
        assert page.locator("#geoMap path").count() > 0
        assert page.locator("#waveValue").inner_text() == "Unavailable"
        assert "3 independently failed source dataset(s)" in page.locator("#sourceRegister").inner_text()
        assert "UNE Marine & Environmental Monitoring" in page.locator("#sourceRegister").inner_text()
        assert "USGS Camp Ellis" in page.locator("#sourceRegister").inner_text()
        assert "no observations published" in page.locator("#sourceRegister").inner_text()
        assert "Camp Ellis local gage" in page.locator(".conditions-grid").inner_text()
        assert page.locator("#regionSelect option").count() == 3
        page.select_option("#stormSelect", "portland-2024-01-10-coastal-storm")
        assert "USGS Camp Ellis bounded sample" in page.locator("#stormImpacts").inner_text()
        page.route("**/data/publication-manifest.json", lambda route: route.fulfill(status=503, body="unavailable"))
        page.reload(wait_until="networkidle", timeout=45000)
        assert page.locator("#integrityStatus").inner_text() == "Last known good"
        assert page.locator("#waterValue").is_visible()
        if args.output_dir:
            page.screenshot(path=str(args.output_dir / "platform-390.png"), full_page=True)
        page.select_option("#regionSelect", "new-hampshire-seacoast")
        assert "Seavey Island" in page.locator("#regionMeta").inner_text()
        assert page.locator("#waveStatus").inner_text() == "Unavailable for selected region"
        page.select_option("#regionSelect", "cape-cod")
        assert "Woods Hole" in page.locator("#regionMeta").inner_text()
        assert "next astronomical tide" in page.locator("#regionMeta").inner_text()
        assert page.locator("#waveStatus").inner_text() == "available"
        assert "Issued forecast archive: 1 retained run" in page.locator("#forecastArchiveStatus").inner_text()
        assert "BOX/91,66" in page.locator("#forecastArchiveStatus").inner_text()
        assert page.locator("#stormsStatus").inner_text() == "4 events"
        assert "Woods Hole gauge 8447930" in page.locator("#stormSummary").inner_text()
        assert page.locator("#geoStatus").inner_text() == "1 marine zone"
        assert "ANZ234 Buzzards Bay" in page.locator("#geoSummary").inner_text()
        if args.output_dir:
            page.screenshot(path=str(args.output_dir / "platform-new-hampshire-390.png"), full_page=True)
        page.set_viewport_size({"width": 1440, "height": 1000})
        page.goto(args.base_url, wait_until="networkidle", timeout=45000)
        assert page.locator("#historyStatus").inner_text() == "240 observations"
        if args.output_dir:
            page.screenshot(path=str(args.output_dir / "platform-1440.png"), full_page=True)
        for width in (320, 375, 390, 430, 768, 1440):
            page.set_viewport_size({"width": width, "height": 1000})
            assert page.locator("h1").inner_text() == "Coastal Intelligence Platform"
            assert page.get_by_role("checkbox", name="Water-level alerts").is_visible()
        page.get_by_role("checkbox", name="Water-level alerts").focus()
        assert page.evaluate("document.activeElement.id") == "alertWaterLevel"
        injected = browser.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=1)
        injected.route("**/data/camera-status.json", lambda route: route.fulfill(status=503, body="unavailable"))
        injected.goto(args.base_url, wait_until="networkidle", timeout=45000)
        assert injected.locator("#integrityStatus").inner_text() == "Degraded · verified partial"
        assert "source dataset failed" in injected.locator("#cameraStatus").inner_text()
        assert injected.locator("#waterValue").is_visible()
        injected.close()
        print("PASS: platform publication, history, region selector, source isolation, and 390/1440 layouts")
        browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
