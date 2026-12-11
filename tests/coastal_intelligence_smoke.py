#!/usr/bin/env python3
"""Browser smoke for source labels, beach comparison and mobile layout."""
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright
from browser_runtime import launch_configured_browser
from publication_fixtures import install as install_publication_fixtures

BASE = os.environ.get("SACOCAST_SMOKE_URL", "http://127.0.0.1:8765/").rstrip("/") + "/"
SCREENSHOTS = Path(os.environ.get("SACOCAST_COASTAL_INTELLIGENCE_SCREENSHOT_DIR", "/tmp/sacocast-coastal-intelligence"))


def fixture():
    at = datetime.now(timezone.utc).replace(second=0, microsecond=0)
    return {
        "schema_version": 1,
        "generated_at": at.isoformat().replace("+00:00", "Z"),
        "sources": [
            {"name": "NDBC 44007 offshore wave observation", "status": "available", "detail": "Recent observation."},
            {"name": "NWS Coastal York Surf Zone Forecast", "status": "available", "detail": "Regional guidance."},
        ],
        "offshore_observation": {"status": "available", "observed_at": at.isoformat().replace("+00:00", "Z"), "significant_wave_height_ft": 6.0, "dominant_period_sec": 12.0, "average_period_sec": 10.0, "incoming_direction_deg": 115, "relative_energy_proxy_kw_m": 16.4, "coverage": "Offshore observation; not a breaking-wave measurement at any beach."},
        "forecast_windows": [
            {"window": "next_24h", "camp_ellis_total_water_peak_ft_mllw": 11.9, "camp_ellis_peak_at": (at + timedelta(hours=12)).isoformat().replace("+00:00", "Z"), "nws_coastal_york_surf_max_ft": 8.0},
            {"window": "next_72h", "camp_ellis_total_water_peak_ft_mllw": 12.4, "camp_ellis_peak_at": (at + timedelta(hours=48)).isoformat().replace("+00:00", "Z"), "nws_coastal_york_surf_max_ft": 8.0},
        ],
        "impact_timeline": [{"start": (at + timedelta(hours=12)).isoformat().replace("+00:00", "Z"), "end": (at + timedelta(hours=15)).isoformat().replace("+00:00", "Z"), "driver_count": 2, "drivers": [{"label": "Astronomical high tide", "value": "11.2 ft MLLW"}, {"label": "Regional surf guidance", "value": "8.0 ft"}], "interpretation": "Multiple forecast drivers overlap; exposure may be greater during this window.", "basis": "Not a composite risk score."}],
        "outlook": {"schema_version": 1, "time_basis": "UTC storage; local display may use Eastern Time", "generated_at": at.isoformat().replace("+00:00", "Z"), "horizons": [{"id": "next_24h", "start": at.isoformat().replace("+00:00", "Z"), "end": (at + timedelta(hours=24)).isoformat().replace("+00:00", "Z")}, {"id": "next_72h", "start": at.isoformat().replace("+00:00", "Z"), "end": (at + timedelta(hours=72)).isoformat().replace("+00:00", "Z")}], "lanes": [{"id": "camp_ellis_rr9", "label": "Camp Ellis RR9 Total Water", "status": "available", "points": [{"valid_at": (at + timedelta(hours=12)).isoformat().replace("+00:00", "Z"), "value": 11.9, "unit": "ft MLLW"}], "limitation": "Point-specific guidance."}, {"id": "coastal_york_surf", "label": "NWS Coastal York Surf Guidance", "status": "available", "points": [], "limitation": "No timing is invented."}], "limitations": "Gaps remain gaps."},
        "wave_forecast": {"schema_version": 1, "status": "available", "source": {"grid_id": "GYX/70,49", "updated_at": at.isoformat().replace("+00:00", "Z")}, "lanes": [{"id": "wave_height", "label": "NWS wave height", "unit": "m", "points": [{"valid_at": (at + timedelta(hours=6)).isoformat().replace("+00:00", "Z"), "valid_end": (at + timedelta(hours=10)).isoformat().replace("+00:00", "Z"), "value": 0.6096, "value_ft": 2.0, "unit": "m"}], "limitation": "Native NWS grid guidance; not a beach breaking-wave measurement."}], "unsupported_fields": ["wave_direction"], "limitations": "Directional fields remain unavailable."},
        "map_layers": {"schema_version": 1, "layers": [{"name": "MGS shoreline proxy", "source_id": "mgs", "source_role": "historical_shoreline_proxy", "status": "available", "feature_count": 1, "display_semantics": "Historical geometry only; not current shoreline, erosion rate or inundation."}, {"name": "Official warning polygon", "source_id": "nws-alert", "source_role": "official_warning_polygon", "status": "available", "feature_count": 1, "display_semantics": "Official warning/alert geometry only; not modeled exposure."}], "limitations": "Map layers preserve source roles; they are not property-level hazard forecasts."},
        "river_context": {"schema_version": 1, "status": "available", "station": {"id": "USGS-01066000", "name": "Saco River at Cornish, Maine"}, "observations": [{"parameter_code": "00060", "valid_at": at.isoformat().replace("+00:00", "Z"), "value": 3010, "unit": "ft^3/s", "approval_status": "Provisional", "qualifiers": ["ESTIMATED"]}, {"parameter_code": "00065", "valid_at": at.isoformat().replace("+00:00", "Z"), "value": 4.56, "unit": "ft", "approval_status": "Provisional", "qualifiers": []}], "limitation": "Upstream context only; station gage datum is not MLLW."},
        "locations": [{"id": str(index), "name": name, "setting": "Test setting", "orientation": "Test orientation", "exposure_context": "Test geographic context", "qualifier": "No quantitative rating."} for index, name in enumerate(["Camp Ellis", "Ferry Beach", "Bay View Beach", "Kinney Shores", "Ocean Park", "Old Orchard Beach", "Pine Point", "Scarborough Beach", "Higgins Beach", "Hampton Beach, New Hampshire"])],
        "comparison": {"hampton_vs_saco_bay": "Hampton and Saco Bay have different coastal settings; this is qualitative context only."},
        "methodology": {"energy": "Relative offshore proxy; not a nearshore energy flux."},
    }


def main():
    SCREENSHOTS.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = launch_configured_browser(playwright, "coastal-intelligence")
        for width in (390, 1440):
            page = browser.new_page(viewport={"width": width, "height": 900}, has_touch=width < 500, is_mobile=width < 500)
            install_publication_fixtures(page)
            page.route("**/data/coastal-intelligence.json*", lambda route: route.fulfill(status=200, content_type="application/json", body=json.dumps(fixture())))
            page.route("**/data/coastal-history.json*", lambda route: route.fulfill(status=200, content_type="application/json", body=json.dumps({"schema_version": 2, "historical_library": {"schema_version": 1, "status": "available", "events": [{"id": "coastal-2022-dec", "name": "December 2022 Coastal Storm", "start_at": "2022-12-23T00:00:00Z", "end_at": "2022-12-26T00:00:00Z", "locations": ["Camp Ellis", "Old Orchard Beach"], "hazards": ["coastal flooding"], "portland_observed_peak": {"value_ft": 13.716, "valid_at": "2022-12-23T15:24:00Z"}, "evidence": [{"role": "observed", "url": "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"}, {"role": "official_report", "url": "https://www.ncei.noaa.gov/stormevents/"}], "capture_completeness": "Portland observation and regional report retained."}]}})))
            page.goto(BASE, wait_until="domcontentloaded", timeout=30000)
            # The assembled artifact still performs its normal source checks
            # before the independent coastal publication becomes available.
            # Allow the managed browser's bounded network fallbacks to finish
            # without weakening the exact ten-location assertion.
            page.wait_for_function("document.querySelectorAll('#coastalIntelLocationSelect option').length===10", timeout=60000)
            panel = page.locator("#coastalIntelligencePanel")
            assert panel.is_visible()
            assert "Offshore Observation" in panel.inner_text()
            assert "not a breaking-wave measurement" in panel.inner_text()
            assert "Not a composite risk score" in panel.inner_text()
            assert page.locator("#coastalIntelTimeline").locator(".coastal-intel-timeline-item").count() == 1
            page.locator("#coastalOutlook > summary").click()
            assert "Unified Coastal Outlook" in panel.inner_text()
            assert "Camp Ellis RR9 Total Water" in page.locator("#coastalOutlookLanes").inner_text()
            assert "No values are averaged" in page.locator("#coastalOutlookBasis").inner_text()
            page.locator("#coastalWaveGuidance > summary").click()
            assert "NWS wave height" in page.locator("#coastalWaveGuidanceRows").inner_text()
            assert "not a beach breaking-wave forecast" in page.locator("#coastalWaveGuidanceBasis").inner_text()
            page.locator("#coastalMapContext > summary").click()
            assert "MGS shoreline proxy" in page.locator("#coastalMapContextRows").inner_text()
            assert "Official warning polygon" in page.locator("#coastalMapContextRows").inner_text()
            assert "Saco River at Cornish" in panel.inner_text()
            assert "3,010 ft³/s" in page.locator("#coastalRiverMetrics").inner_text()
            assert "station gage datum, not MLLW" in panel.inner_text()
            page.locator("#coastalHistoryLibrary > summary").click()
            assert "December 2022 Coastal Storm" in page.locator("#coastalHistoryLibraryCards").inner_text()
            assert page.locator("#coastalHistoryLibraryCards .coastal-history-links a").count() == 2
            page.locator("#coastalHistoryLibrarySearch").fill("Camp Ellis")
            assert page.locator("#coastalHistoryLibraryCards .coastal-history-library-card").count() == 1
            page.locator(".coastal-intel-locations > summary").click()
            page.locator("#coastalIntelLocationSelect").select_option(label="Hampton Beach, New Hampshire")
            assert "different coastal settings" in page.locator("#coastalIntelComparison").inner_text()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), width
            page.screenshot(path=str(SCREENSHOTS / f"coastal-intelligence-{width}.png"), full_page=True)
            page.close()
        browser.close()
    print("PASS: coastal intelligence source labels, timeline, ten-location comparison and desktop/mobile overflow checks")


if __name__ == "__main__":
    main()
