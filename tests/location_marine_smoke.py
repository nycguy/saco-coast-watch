#!/usr/bin/env python3
"""Deterministic browser regression for public profiles and optional CWF guidance."""
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright

from browser_runtime import launch_configured_browser
from tide_outlook_smoke import install_noaa_fixture


BASE = os.environ.get("SACOCAST_SMOKE_URL", "http://127.0.0.1:8765").rstrip("/") + "/"
OUT = Path(os.environ.get("SACOCAST_LOCATION_SCREENSHOT_DIR", "/tmp/sacocast-location-marine"))
MARINE_URL = "https://api.weather.gov/products/types/CWF/locations/GYX/latest"


def cwf_payload(issued):
    text = """ANZ154-111100-
Coastal Waters from Cape Elizabeth, ME to Merrimack River, MA out 25 NM-
1020 PM EST Thu Dec 10 2026

.TONIGHT...W winds 10 to 15 kt. Seas 3 to 4 ft. Wave Detail: W 3 ft at 5 seconds.
.FRI...W winds 15 to 20 kt with gusts up to 25 kt. Seas 4 to 6 ft. Wave Detail: W 5 ft at 6 seconds. Chance of snow showers.
.FRI NIGHT...NW winds 15 to 20 kt. Seas 4 to 6 ft. Patchy fog. Visibility 1 to 3 NM.
.SAT...NW winds 10 to 15 kt. Seas 3 to 5 ft.

$$
"""
    return {
        "id": "fixture-cwf-20261210",
        "productCode": "CWF",
        "issuingOffice": "KGYX",
        "issuanceTime": issued,
        "productText": text,
    }


def wait_for_core(page):
    page.wait_for_function("document.querySelectorAll('#locationSelect option').length === 8", timeout=20_000)
    page.wait_for_function("state.lastFetched.weatherObservation || state.weatherObservation", timeout=20_000)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    errors = []
    with sync_playwright() as playwright:
        browser = launch_configured_browser(playwright, "location-marine-profile")
        for width in (320, 375, 390, 430, 768, 1440):
            context = browser.new_context(
                viewport={"width": width, "height": 900},
                has_touch=width < 500,
                is_mobile=width < 500,
            )
            page = context.new_page()
            page.on("pageerror", lambda error: errors.append(str(error)))
            install_noaa_fixture(page)
            mode = {"value": "normal"}

            def marine_route(route):
                if mode["value"] == "outage":
                    route.fulfill(status=503, content_type="application/json", body=json.dumps({"title": "fixture outage"}))
                elif mode["value"] == "html":
                    route.fulfill(status=200, content_type="text/html", body="<!doctype html><html>not JSON</html>")
                else:
                    age = timedelta(hours=8) if mode["value"] == "stale" else timedelta(minutes=20)
                    issued = (datetime.now(timezone.utc) - age).isoformat().replace("+00:00", "Z")
                    route.fulfill(status=200, content_type="application/ld+json", body=json.dumps(cwf_payload(issued)))

            page.route(MARINE_URL, marine_route)
            page.goto(BASE, wait_until="domcontentloaded")
            wait_for_core(page)
            assert page.locator("#locationSelect").input_value() == "ferry-beach-saco"
            assert "ANZ154" in page.locator("#locationApplicability").inner_text()
            assert page.locator("#marineForecastStatus").inner_text() == "Official · Recent"
            assert page.locator(".marine-forecast-period").count() == 4
            original_text = page.locator("#marineForecastOriginal").text_content() or ""
            assert "W winds" in original_text, original_text
            assert "regional marine-zone guidance" in page.locator(".marine-forecast-limits").inner_text()
            assert page.locator("#marineForecastPanel").evaluate("el => !el.hidden")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), ("overflow", width)

            page.locator("#locationSelect").select_option("pine-point")
            page.wait_for_function("document.querySelector('#locationSelect').value === 'pine-point'")
            assert "Point forecast grid: not independently verified" in page.locator("#locationApplicability").inner_text()
            assert page.evaluate("localStorage.getItem('sacocast-selected-location')") == "pine-point"
            page.reload(wait_until="domcontentloaded")
            wait_for_core(page)
            assert page.locator("#locationSelect").input_value() == "pine-point"

            if width == 390:
                page.screenshot(path=str(OUT / "location-marine-390.png"), full_page=True, animations="disabled")
            if width == 1440:
                page.screenshot(path=str(OUT / "location-marine-1440.png"), full_page=True, animations="disabled")

            # Camp Ellis preserves its official identity but has no fabricated
            # point or marine-zone assignment.
            page.locator("#locationSelect").select_option("camp-ellis")
            page.wait_for_function("document.querySelector('#locationSelect').value === 'camp-ellis'")
            page.wait_for_function("document.querySelector('#marineForecastStatus').textContent === 'Unavailable'")
            camp_applicability = page.locator("#locationApplicability").inner_text()
            assert "Marine region: unavailable" in camp_applicability
            assert "Point forecast grid: not independently verified" in camp_applicability
            assert "no verified marine zone" in page.locator("#marineForecastMeta").inner_text().lower()
            assert "43." not in page.locator("#locationApplicability").inner_text()
            context.close()
            print(f"PASS location/marine viewport {width}px", flush=True)

        # Source-health states remain explicit while the existing dashboard is
        # still available.
        context = browser.new_context(viewport={"width": 390, "height": 900}, has_touch=True, is_mobile=True)
        page = context.new_page()
        install_noaa_fixture(page)
        mode = {"value": "stale"}

        def state_route(route):
            if mode["value"] == "outage":
                route.fulfill(status=503, content_type="application/json", body=json.dumps({"title": "fixture outage"}))
            elif mode["value"] == "html":
                route.fulfill(status=200, content_type="text/html", body="<html>unexpected document</html>")
            else:
                issued = (datetime.now(timezone.utc) - timedelta(hours=8)).isoformat().replace("+00:00", "Z")
                route.fulfill(status=200, content_type="application/ld+json", body=json.dumps(cwf_payload(issued)))

        page.route(MARINE_URL, state_route)
        page.goto(BASE, wait_until="domcontentloaded")
        wait_for_core(page)
        assert page.locator("#marineForecastStatus").inner_text() == "Official · Stale"
        assert "six-hour interpretation window" in page.locator("#marineForecastMeta").inner_text()
        mode["value"] = "outage"
        page.reload(wait_until="domcontentloaded")
        wait_for_core(page)
        assert page.locator("#marineForecastStatus").inner_text() == "Unavailable"
        assert "HTTP 503" in page.locator("#marineForecastMeta").inner_text()
        assert page.locator("#locationSelect").count() == 1
        mode["value"] = "html"
        page.reload(wait_until="domcontentloaded")
        wait_for_core(page)
        assert page.locator("#marineForecastStatus").inner_text() == "Unavailable"
        assert "not HTML" in page.locator("#marineForecastMeta").inner_text()
        context.close()
        browser.close()
    assert not errors, errors
    print("PASS: six responsive widths, persistence, Camp Ellis safeguards, recent/stale/outage/HTML states and optional-failure isolation")


if __name__ == "__main__":
    main()
