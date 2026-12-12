from publication_fixtures import install as install_publication_fixtures
#!/usr/bin/env python3
import sys
from pathlib import Path
import json
import os
from playwright.sync_api import sync_playwright
from browser_runtime import launch_configured_browser

BASE=os.environ.get("SACOCAST_EASTCAST_BASE_URL","http://127.0.0.1:8765/eastcast/")
# Browser layout fixture only: neutral cards with no invented measurements. The
# production collector and artifact remain independently validated.
COASTAL_FIXTURE={
    "schema_version":2,"generated_at":"2026-01-01T00:00:00Z",
    "summary":{"active_alerts":0,"warnings":0,"states_affected":0,"state_counts":{},"top_states":[],"top_events":[]},
    "alerts":{"type":"FeatureCollection","features":[]},"state_alerts":{},"outlooks":{},"tropical":[],
    "coastal_pulse":[
        {"state":"ME","name":"Portland fixture","lat":43.659,"lon":-70.257,"coops":"8418150","buoy":"44007"},
        {"state":"MA","name":"Boston fixture","lat":42.360,"lon":-71.058,"coops":"8443970","buoy":"44013"},
        {"state":"NY","name":"Montauk fixture","lat":41.035,"lon":-71.954,"coops":"8510560","buoy":"44017"},
        {"state":"FL","name":"Miami fixture","lat":25.762,"lon":-80.192,"coops":"8723214","buoy":"42001"}
    ],"sources":{"coastal_pulse":{"ok":False,"note":"Browser layout fixture; no observation data"},"wpc_outlooks":{"ok":False}}
}

def install_snapshot_fixture(page):
    page.route("**/eastcast/data/snapshot.json*",lambda route: route.fulfill(status=200,content_type="application/json",body=json.dumps(COASTAL_FIXTURE)))

def main():
    errors=[]
    with sync_playwright() as p:
        browser=launch_configured_browser(p,"eastcast")
        page=browser.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
        install_publication_fixtures(page)
        page.on("pageerror",lambda exc: errors.append("pageerror: "+str(exc)))
        install_snapshot_fixture(page)
        page.goto(BASE,wait_until="domcontentloaded",timeout=30000)
        page.wait_for_function("document.querySelector('#metricAlerts') && document.querySelector('#metricAlerts').textContent.trim() !== '…'",timeout=25000)

        headline=page.locator("#nowHeadline").inner_text()
        assert "Loading" not in headline, headline
        assert page.locator("#changesList").count()==1
        assert page.locator("#watchList .watch-card").count()>=1
        assert page.locator("#impactTimeline .timeline-card").count()==5
        assert page.locator("#stateStory .state-row").count()>=10
        assert page.locator("#outlookCards .outlook-card").count()>=4
        assert page.locator("#coastalPulse .coastal-card").count()>=4
        coastal_text=page.locator("#coastal-section").inner_text()
        assert "Departure" in coastal_text
        assert "not a storm-surge estimate" in coastal_text

        page.wait_for_function("document.querySelector('#eastMap .leaflet-pane') !== null",timeout=20000)
        assert page.locator("#eastMap .leaflet-pane").count()>=1
        assert page.locator("#mapLayerStatus").inner_text().strip()

        page.locator('.map-mode[data-mode="rain"]').click()
        assert "active" in (page.locator('.map-mode[data-mode="rain"]').get_attribute("class") or "")
        page.locator('#forecastHorizon button[data-horizon="12"]').click()
        assert "active" in (page.locator('#forecastHorizon button[data-horizon="12"]').get_attribute("class") or "")

        page.locator('.map-mode[data-mode="cameras"]').click()
        assert "WebCOOS" in page.locator("#mapLayerStatus").inner_text()

        page.locator('#radar-section').scroll_into_view_if_needed()
        page.wait_for_timeout(1200)
        radar_ok=page.eval_on_selector("#radarGif","el => el.complete && el.naturalWidth > 0")
        fallback_visible=page.locator("#radarOpen").is_visible()
        assert radar_ok or fallback_visible
        if radar_ok:
            gif_box=page.locator("#radarGif").bounding_box()
            wrap_box=page.locator(".gif-wrap").bounding_box()
            assert abs(gif_box["width"]-wrap_box["width"]) <= 2, f"radar gif does not fill container: {gif_box['width']} vs {wrap_box['width']}"

        overflow=page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        assert overflow <= 3, f"mobile horizontal overflow: {overflow}px"
        # Installed iPhone PWAs have a native status-area overlay. Simulate a
        # non-zero safe-area inset and verify the header actions remain usable.
        safe=browser.new_page(viewport={"width":390,"height":844},device_scale_factor=3)
        install_snapshot_fixture(safe)
        safe.goto(BASE,wait_until="domcontentloaded",timeout=30000)
        safe.add_style_tag(content=":root{--test-safe-top:47px}.site-header{padding-top:max(env(safe-area-inset-top),var(--test-safe-top))}")
        safe.wait_for_timeout(100)
        refresh_box=safe.locator("#refreshBtn").bounding_box()
        share_box=safe.locator("#shareBtn").bounding_box()
        nav_box=safe.locator(".top-nav").bounding_box()
        assert refresh_box and share_box and nav_box
        assert refresh_box["x"]+refresh_box["width"] <= 390, f"refresh clipped on iPhone PWA: {refresh_box}"
        assert share_box["x"] >= 0, f"share clipped on iPhone PWA: {share_box}"
        assert refresh_box["y"] >= 47, f"refresh overlaps simulated iPhone safe area: {refresh_box}"
        safe_overflow=safe.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        assert safe_overflow <= 3, f"safe-area mobile horizontal overflow: {safe_overflow}px"
        safe.close()

        Path("eastcast-smoke-mobile.png").unlink(missing_ok=True)
        page.screenshot(path="eastcast-smoke-mobile.png",full_page=False,animations='disabled')

        # Desktop layout and key hierarchy.
        desktop=browser.new_page(viewport={"width":1440,"height":1000})
        install_publication_fixtures(desktop)
        install_snapshot_fixture(desktop)
        desktop.goto(BASE,wait_until="domcontentloaded",timeout=30000)
        desktop.wait_for_function("document.querySelector('#metricAlerts').textContent.trim() !== '…'",timeout=25000)
        desktop.wait_for_function("document.querySelector('#eastMap .leaflet-pane') !== null",timeout=20000)
        assert desktop.locator(".now-grid").bounding_box()["y"] < desktop.locator("#map-section").bounding_box()["y"]

        # Desktop alignment regression checks.
        now_box=desktop.locator(".now-grid").bounding_box()
        metrics_box=desktop.locator(".metrics").bounding_box()
        fav_box=desktop.locator("#favoritesStrip").bounding_box()
        map_box=desktop.locator("#map-section").bounding_box()
        for box in (metrics_box,fav_box,map_box):
            assert abs(box["x"]-now_box["x"]) <= 2, f"desktop left-edge drift: {box['x']} vs {now_box['x']}"
            assert abs(box["width"]-now_box["width"]) <= 2, f"desktop width drift: {box['width']} vs {now_box['width']}"
        watch_box=desktop.locator(".watch-panel").bounding_box()
        now_card_box=desktop.locator(".now-card").bounding_box()
        assert watch_box["height"] < now_card_box["height"], "watch panel should not stretch to summary-card height"
        h2_size=float(desktop.locator("#map-section .section-head h2").evaluate("el => parseFloat(getComputedStyle(el).fontSize)"))
        assert h2_size <= 40.5, f"desktop section heading too large: {h2_size}px"
        desktop_overflow=desktop.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        assert desktop_overflow <= 3, f"desktop horizontal overflow: {desktop_overflow}px"

        desktop.screenshot(path="eastcast-smoke-desktop.png",full_page=False,animations='disabled')
        desktop.close()

        browser.close()

    if errors:
        raise AssertionError("\n".join(errors))
    print("EastCast browser smoke test passed")

if __name__=="__main__":
    try:
        main()
    except Exception as exc:
        print("EastCast smoke test failed:",exc,file=sys.stderr)
        raise
