from publication_fixtures import install as install_publication_fixtures
#!/usr/bin/env python3
"""Browser regression for the Camp Ellis official total-water forecast panel."""
import json
import os
from datetime import datetime, timedelta, timezone

from playwright.sync_api import sync_playwright
from browser_runtime import launch_configured_browser

BASE = os.environ.get("SACOCAST_SMOKE_URL", "http://127.0.0.1:8765/").rstrip("/") + "/"


def fixture():
    issued = datetime.now(timezone.utc).replace(second=0, microsecond=0)
    points = [
        {"time": (issued + timedelta(hours=offset)).isoformat().replace("+00:00", "Z"), "total_water_ft_mllw": value}
        for offset, value in ((-4, 13.0), (0, 9.8), (1, 10.4), (2, 11.2), (3, 10.7))
    ]
    return {
        "schema_version": 1,
        "generated_at": issued.isoformat().replace("+00:00", "Z"),
        "source_status": {"status": "available", "detail": None},
        "source": {"issued_at": issued.isoformat().replace("+00:00", "Z")},
        "site": {"id": "CAMP_ELLIS_SPLASHOVER"},
        "measurement": {"vertical_datum": "Mean Lower Low Water (MLLW)"},
        "series": points,
        "summary": {"peak_ft_mllw": 13.0, "peak_at": points[0]["time"], "forecast_hours": 5},
    }


def main():
    errors = []
    with sync_playwright() as playwright:
        browser = launch_configured_browser(playwright, "camp-ellis-total-water")
        for width in (390, 1440):
            page = browser.new_page(viewport={"width": width, "height": 900}, has_touch=width < 500, is_mobile=width < 500)
            install_publication_fixtures(page)
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.route("**/data/wave-runup.json*", lambda route: route.fulfill(status=200, content_type="application/json", body=json.dumps(fixture())))
            page.goto(BASE, wait_until="domcontentloaded", timeout=30000)
            page.wait_for_function("document.querySelector('#campEllisPeak')?.textContent.includes('11.2')", timeout=20000)
            assert page.locator("#campEllisPanel").is_visible()
            assert "NWS Gray forecast" in page.locator("#campEllisForecastState").inner_text()
            assert "13.0" not in page.locator("#campEllisPeak").inner_text()
            assert page.locator("#campEllisNext24").inner_text().strip().startswith("11.2")
            assert "not an observed beach condition" in page.locator("#campEllisPanel").inner_text()
            badge = page.locator("#campEllisStatus")
            assert "official" in (badge.get_attribute("class") or "").split(), {
                "badge_text": badge.text_content(),
                "badge_class": badge.get_attribute("class"),
            }
            page.locator(".camp-ellis-limitations > summary").click()
            assert "does not publish separate tide" in page.locator(".camp-ellis-limitations").inner_text()
            assert page.evaluate("document.querySelector('#conditions').compareDocumentPosition(document.querySelector('#officialAlerts')) & Node.DOCUMENT_POSITION_FOLLOWING")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), ("horizontal overflow", width)
            page.close()
        browser.close()
    assert not errors, errors
    print("PASS: Camp Ellis official total-water forecast renders at mobile and desktop widths with source limitations.")


if __name__ == "__main__":
    main()
