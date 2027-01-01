from publication_fixtures import install as install_publication_fixtures
#!/usr/bin/env python3
"""Deterministic browser regression for the 14-day tide + NOAA OFS outlook."""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import base64
import json
from playwright.sync_api import sync_playwright
from browser_runtime import launch_configured_browser

BASE="http://127.0.0.1:8765/index.html"
VALUES=[9.84,9.98,10.23,10.54,10.71,10.70,10.52,10.23,9.94,9.76,9.73,9.85,10.01,10.11,10.12,10.32,10.36,10.24,10.00,9.67,9.31,8.96,8.67,8.50,8.47,8.56,8.78,9.07,9.38,9.87]

def stamp(dt):
    return dt.strftime("%Y-%m-%d %H:%M")

def install_noaa_fixture(page):
    install_publication_fixtures(page, archive=True)
    # Daily summaries are keyed in America/New_York; keep fixture day zero aligned
    # even when UTC has crossed midnight before the local coastal day changes.
    start=datetime.now(ZoneInfo("America/New_York")).date()
    highs=[]
    for i,value in enumerate(VALUES):
        dt=datetime.combine(start+timedelta(days=i),datetime.min.time(),tzinfo=timezone.utc)+timedelta(hours=16)
        highs.append({"t":stamp(dt),"v":f"{value:.2f}","type":"H"})

    # Six-hour tide samples are sufficient for unrelated dashboard components;
    # the 14-day trend itself is deliberately driven by NOAA-style H records.
    tide=[]
    for i,value in enumerate(VALUES):
        day=datetime.combine(start+timedelta(days=i),datetime.min.time(),tzinfo=timezone.utc)
        for hour,delta in ((4,-7.7),(10,-2.0),(16,0.0),(22,-6.5)):
            tide.append({"t":stamp(day+timedelta(hours=hour)),"v":f"{value+delta:.2f}"})

    now=datetime.now(timezone.utc).replace(second=0,microsecond=0)
    observed=now-timedelta(minutes=10); wave_observed=now-timedelta(minutes=20)
    marine={"generated_at":now.isoformat().replace("+00:00","Z"),"stations":{"44007":{"id":"44007","observed_at":observed.isoformat().replace("+00:00","Z"),"wave_observed_at":wave_observed.isoformat().replace("+00:00","Z"),"speed_mph":6.7,"gust_mph":8.9,"wave_height_ft":4.6,"dominant_period_sec":7.0,"wave_direction_deg":96,"pressure_mb":1006.5},"WEXM1":{"id":"WEXM1","observed_at":observed.isoformat().replace("+00:00","Z"),"speed_mph":3.4,"gust_mph":None}}}
    page.route("**/data/wind.json*",lambda route: route.fulfill(status=200,content_type="application/json",body=json.dumps(marine)))
    observed_values=[7.2,8.5,9.8,8.4,7.1,8.6,9.9,8.5,7.3]
    obs=[]
    for i,value in enumerate(observed_values):
        t=now-timedelta(hours=24-i*3)
        obs.append({"t":stamp(t),"v":f"{value:.2f}"})
        tide.append({"t":stamp(t),"v":f"{value-0.65:.2f}"})
    model=[]
    for h in range(0,73,3):
        t=now+timedelta(hours=h)
        # Stable synthetic total-water guidance.
        model.append({"t":stamp(t),"v":f"{9.2+1.4*((h%12)/12):.2f}"})
        # Add a tide sample at the same timestamp so the chart can verify the
        # model-vs-astronomical difference exactly as the real 6-minute feed does.
        tide.append({"t":stamp(t),"v":f"{9.00+0.20*((h%12)/12):.2f}"})

    def handler(route):
        from urllib.parse import urlparse, parse_qs
        q=parse_qs(urlparse(route.request.url).query)
        product=q.get("product",[""])[0]
        interval=q.get("interval",[""])[0]
        if product=="predictions" and interval=="hilo":
            route.fulfill(status=200,content_type="application/json",body=json.dumps({"predictions":highs}))
        elif product=="predictions":
            route.fulfill(status=200,content_type="application/json",body=json.dumps({"predictions":tide}))
        elif product=="water_level":
            route.fulfill(status=200,content_type="application/json",body=json.dumps({"data":obs}))
        elif product=="ofs_water_level":
            route.fulfill(status=200,content_type="application/json",body=json.dumps({"data":model}))
        else:
            route.continue_()
    page.route("**/api/prod/datagetter**",handler)
    # Keep parallel browser-direct NWS requests deterministic too. A live
    # station response could otherwise replace the seeded observation between
    # the fixture render and its assertion.
    page.route("https://api.weather.gov/**",lambda route: route.fulfill(
        status=503,content_type="application/geo+json",body=json.dumps({"title":"Fixture: NWS unavailable"})))

    peak_at=(now+timedelta(hours=4)).isoformat().replace("+00:00","Z")
    event_state={"phase":"Approaching","show_focus":True,"primary_display":"Coastal Storm","impact":{"rank":1,"level":"yellow","label":"Elevated"},"recent_impact":{"rank":0,"level":"green","label":"Routine"},"event_identity":None,"active_hazards":[{"code":"coastal_impact","label":"Coastal Impact","basis":["Synthetic coastal impact"]},{"code":"high_surf","label":"High Surf / Wave Impact","basis":["Synthetic browser event"]}],"official_alerts":[{"event":"High Surf Advisory"}],"recent_impacts":[],"reasons":["Synthetic browser event"],"event_timing":{"peak_at":peak_at,"window_start":(now+timedelta(hours=2.5)).isoformat().replace("+00:00","Z"),"window_end":(now+timedelta(hours=5.5)).isoformat().replace("+00:00","Z"),"hours_until_peak":4,"basis":"Highest SacoCast compound coastal-impact window"},"coastal_impact":{"method":"SacoCast combines official forecasts and observations into this local coastal-impact rating. The rating is not an official NOAA/NWS forecast.","impact":{"score":44,"rank":1,"level":"yellow","label":"Elevated"},"data_coverage":{"available":4,"assessed":5,"total":5,"available_sources":["NOAA forecast water level","NOAA tide predictions","NWS surf forecast","NWS wind forecast"],"missing":["NDBC 44007 wave observation"],"unassessed":[],"sources":[{"name":"NOAA forecast water level","status":"available"},{"name":"NOAA tide predictions","status":"available"},{"name":"NWS surf forecast","status":"available"},{"name":"NWS wind forecast","status":"available"},{"name":"NDBC 44007 wave observation","status":"missing"}]},"drivers":[{"label":"NOAA forecast water level","value":"11.80 ft MLLW","source":"NOAA OFS"},{"label":"NWS surf forecast","value":"8 ft max","source":"NWS Surf Zone Forecast"},{"label":"Wind pushing toward shore","value":"24 mph","source":"Calculated from NWS hourly wind direction and speed"}],"peak_window":{"high_tide_at":peak_at,"window_start":(now+timedelta(hours=2.5)).isoformat().replace("+00:00","Z"),"window_end":(now+timedelta(hours=5.5)).isoformat().replace("+00:00","Z"),"onshore_component_mph":24,"forecast_wind_direction":"ESE","impact":{"score":44,"rank":1,"level":"yellow","label":"Elevated"}},"wave_context":{"power_proxy_kw_m":24.0}}}
    duplicate_sca={"product_id":"urn:oid:2.49.0.1.840.0.browser-small-craft","event":"Small Craft Advisory","effective":(now-timedelta(hours=1)).isoformat().replace("+00:00","Z"),"ends":(now+timedelta(hours=8)).isoformat().replace("+00:00","Z"),"area":"Coastal waters from Cape Elizabeth ME to Merrimack River MA out 25 NM","headline":"Small Craft Advisory until 5 PM EST","description":"WHAT...South winds 15 to 20 kt with gusts up to 25 kt. Seas 4 to 6 feet.\n* WHERE...Coastal waters from Cape Elizabeth ME to Merrimack River MA out 25 NM.","instruction":"Boaters should use extra caution.","source":"NWS point alert feed","url":"https://api.weather.gov/alerts/browser-point"}
    unrelated_alert={"event":"High Surf Advisory","effective":(now-timedelta(hours=2)).isoformat().replace("+00:00","Z"),"ends":(now+timedelta(hours=6)).isoformat().replace("+00:00","Z"),"area":"Coastal York and Cumberland County beaches","headline":"High Surf Advisory","description":"Large breaking waves are expected along the beaches.","instruction":"Remain out of the surf.","source":"NWS surf alert feed","url":"https://api.weather.gov/alerts/browser-surf"}
    event_state["official_alerts"]=[unrelated_alert,duplicate_sca,{**duplicate_sca,"source":"NWS marine alert feed","url":"https://api.weather.gov/alerts/browser-marine"}]
    event_history=[
        {"title":"Winter Storm","started_at":(now-timedelta(hours=44)).isoformat().replace("+00:00","Z"),"ended_at":(now-timedelta(hours=40)).isoformat().replace("+00:00","Z"),"phase":"Recent","highest_impact":{"rank":1,"label":"Elevated"},"official_products":["Winter Storm Warning"],"snapshot_count":3},
        {"title":"Coastal Storm","started_at":(now-timedelta(hours=18)).isoformat().replace("+00:00","Z"),"ended_at":now.isoformat().replace("+00:00","Z"),"captured_coverage_hours":18.0,"duration_hours":18.0,"coverage_basis":"This is how much of the event SacoCast captured, not how long the storm itself lasted.","phase":"Recent","highest_impact":{"rank":2,"label":"Significant"},"max_observed_water_ft":11.4,"max_residual_ft":1.1,"max_modeled_water_ft":11.9,"max_wave_ft":None,"max_gust_mph":None,"max_surf_ft":9.0,"official_products":["High Surf Advisory"],"snapshot_count":12,"data_quality":[{"type":"superseded_surf_parse","count":1,"message":"One earlier surf value was corrected after the same NWS forecast was re-read. This summary uses the corrected value."}]},
        {"title":"Tropical Storm Alex","started_at":(now-timedelta(hours=1)).isoformat().replace("+00:00","Z"),"ended_at":now.isoformat().replace("+00:00","Z"),"phase":"Recent","highest_impact":{"rank":1,"label":"Elevated"},"official_products":[],"snapshot_count":2},
    ]
    briefing={
        "schema_version":2,
        "generated_at":datetime.now(timezone.utc).isoformat().replace("+00:00","Z"),
        "window_basis":"Fixed rolling windows; never based on a visitor's last app visit.",
        "past_24h":{"text":"Past 24 hours: the Portland gauge remained below the Minor Flood threshold. Full source-backed details remain available in the full briefing.","dashboard_text":"In the past 24 hours, Portland's gauge stayed below the Minor Flood threshold."},
        "forecast_change_24h":{"text":"Compared with about 24 hours ago, the modeled 72-hour peak increased by 0.50 ft. Full comparison details remain available in the full briefing.","dashboard_text":"The highest NOAA-predicted water level over the next 72 hours increased by 0.50 ft compared with the forecast captured about 24 hours ago."},
        "next_24h":{"text":"The next 24 hours remain focused on the midday high-water period. Full forecast detail remains available in the full briefing.","dashboard_text":"The next 24 hours focus on the midday high-water period."},
        "next_72h":{"text":"The next 72 hours trend toward improving water levels after Monday."},
        "forecast_evolution":{"basis":"Captured forecast snapshots nearest 24, 12 and 6 hours ago plus current.","items":[
            {"label":"24h ago","target_hours_ago":24,"snapshot_at":(now-timedelta(hours=24)).isoformat().replace("+00:00","Z"),"peak_ft":10.9,"peak_time":(now+timedelta(hours=18)).isoformat().replace("+00:00","Z"),"minor_margin_ft":1.1},
            {"label":"12h ago","target_hours_ago":12,"snapshot_at":(now-timedelta(hours=12)).isoformat().replace("+00:00","Z"),"peak_ft":11.1,"peak_time":(now+timedelta(hours=19)).isoformat().replace("+00:00","Z"),"minor_margin_ft":0.9},
            {"label":"6h ago","target_hours_ago":6,"snapshot_at":(now-timedelta(hours=6)).isoformat().replace("+00:00","Z"),"peak_ft":11.3,"peak_time":(now+timedelta(hours=20)).isoformat().replace("+00:00","Z"),"minor_margin_ft":0.7},
            {"label":"Now","target_hours_ago":0,"snapshot_at":now.isoformat().replace("+00:00","Z"),"peak_ft":11.5,"peak_time":(now+timedelta(hours=21)).isoformat().replace("+00:00","Z"),"minor_margin_ft":0.5}
        ]},
        "event_state":event_state,
        "priorities":[
            {"kind":"high_water","title":"Higher-impact high-water window · Elevated","text":"Around 4:00 PM, NOAA total-water guidance is 11.80 ft MLLW, 0.20 ft below Portland's Minor Flood threshold."},
            {"kind":"forecast_change","title":"Forecast change","text":"NOAA's compatible 72-hour peak forecast rose by 0.50 ft versus the captured forecast nearest 24 hours ago."}
        ],
        "current_snapshot":{"event_state":event_state},
        "event_briefing":{"active":True,"title":"Coastal Storm Briefing","phase":"Approaching","severity":{"rank":1,"level":"yellow","label":"Elevated"},"summary":"Coastal Storm: Elevated · Approaching.","modes":event_state["active_hazards"],"change_text":""},
        "recent_event":{"active":False,"summary":"","items":[],"impact":{"rank":0,"level":"green","label":"Routine"}},
        "event_history":event_history,
        "impact_timeline":[{"at":(now-timedelta(hours=2)).isoformat().replace("+00:00","Z"),"type":"water","title":"Portland observed water level test event","source":"NOAA CO-OPS station 8418150","source_type":"official_observation","url":None,"anecdotal":False}],
        "local_pulse":{
            "summary":"2 public local items found in the rolling public scan (1 news, 1 Reddit). Community reports are anecdotal. The feed scan is not comprehensive.",
            "dashboard_summary":"2 public weather/coastal reports found; community posts are anecdotal.",
            "facebook_note":"Public Facebook posts are not included because reliable public indexing and access are inconsistent.",
            "items":[
                {"type":"news","source":"Local News","title":"Saco and Biddeford high surf update","url":"https://example.com/news","published_at":(now-timedelta(hours=2)).isoformat()},
                {"type":"reddit","source":"Reddit","title":"Camp Ellis high surf report","url":"https://www.reddit.com/r/Maine/example","published_at":(now-timedelta(hours=1)).isoformat(),"anecdotal":True}
            ]
        },
        "alerts":[],
        "history":[],
        "sources":{}
    }
    page.route("**/data/coastal-briefing.json*",lambda route: route.fulfill(status=200,content_type="application/json",body=json.dumps(briefing)))
    archive={
        "schema_version":1,
        "camera":"ferry_beach",
        "retention_hours":24,
        "frames":[
            {"captured_at":(now-timedelta(hours=5)).isoformat().replace("+00:00","Z"),"file":"frame-one.jpg","reasons":["Portland water-level residual is +0.82 ft"],"context":{"event":"Coastal Storm","phase":"Ongoing","impact":"Elevated","water_level_ft":11.2,"residual_ft":0.82,"wave_height_ft":6.4,"dominant_period_sec":11.0,"gust_mph":31}},
            {"captured_at":(now-timedelta(hours=1)).isoformat().replace("+00:00","Z"),"file":"frame-two.jpg","reasons":["24-hour Portland residual reached +1.11 ft"],"context":{"event":"Coastal Storm","phase":"Improving","impact":"Elevated","water_level_ft":10.9,"residual_ft":0.63,"wave_height_ft":5.8,"dominant_period_sec":10.0,"gust_mph":26}}
        ]
    }
    page.route("**/data/webcams/ferry-history/index.json*",lambda route: route.fulfill(status=200,content_type="application/json",body=json.dumps(archive)))
    tiny_png=base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=")
    page.route("**/data/webcams/ferry-history/*.jpg*",lambda route: route.fulfill(status=200,content_type="image/png",body=tiny_png))
    preview={"schema_version":1,"generated_at":now.isoformat().replace("+00:00","Z"),"cameras":{"ferry_beach":{"name":"Ferry Beach","status":"ok","image":"data:image/png;base64,"+base64.b64encode(tiny_png).decode("ascii"),"fetched_at":now.isoformat().replace("+00:00","Z")},"abellona":{"status":"live_embed","image":None}}}
    page.route("**/data/webcams/webcams.json*",lambda route: route.fulfill(status=200,content_type="application/json",body=json.dumps(preview)))
    page.route("**/data/webcams/ferry-beach.jpg*",lambda route: route.fulfill(status=200,content_type="image/png",body=tiny_png))

def assert_historical_comparison(page):
    panel=page.locator(".comparison-panel")
    tiles=panel.locator(".compare-tile")
    expected=[("January 10, 2024","8:36 AM EST","2024-01-10T08:36:00-05:00","≈13.80 ft MLLW"),
              ("January 13, 2024","12:06 PM EST","2024-01-13T12:06:00-05:00","14.57 ft MLLW")]
    def assert_labels():
        assert "Portland station 8418150" in panel.inner_text()
        assert tiles.count()==2
        for index,(date,peak,iso,height) in enumerate(expected):
            tile=tiles.nth(index)
            time=tile.locator("time")
            assert time.is_visible(), tile.inner_text()
            assert date in tile.inner_text() and height in tile.inner_text()
            assert time.inner_text()==peak and time.get_attribute("datetime")==iso
            assert tile.evaluate("el => el.scrollWidth <= el.clientWidth + 1")
            assert time.evaluate("el => {const t=el.getBoundingClientRect(),c=el.closest('.compare-tile').getBoundingClientRect();return t.left>=c.left && t.right<=c.right && t.top>=c.top && t.bottom<=c.bottom}")
    page.wait_for_function("document.querySelector('#comparePeakValue').textContent.match(/\\d+\\.\\d+ ft MLLW/)",timeout=20000)
    assert_labels()
    assert "below the 2024 peak" in panel.locator("#compareJan10").inner_text()
    assert "below the 2024 peak" in panel.locator("#compareJan13").inner_text()
    saved_model=page.evaluate("state.model")
    try:
        page.evaluate("state.model=[]; renderHistoricalComparison()")
        assert panel.locator("#comparePeakValue").inner_text()=="Unavailable"
        assert panel.locator("#compareJan10").inner_text()=="Forecast unavailable"
        assert panel.locator("#compareJan13").inner_text()=="Forecast unavailable"
        assert_labels()
    finally:
        page.evaluate("model => {state.model=model;renderHistoricalComparison()}",saved_model)

def assert_common(page):
    page.goto(BASE,wait_until="domcontentloaded",timeout=30000)
    page.locator("#coastalToolsDetails > summary").click()
    for selector in ("#tideTools > summary","#comparisonTools > summary","#sourceTools > summary","#hourlyDetails > summary"):
        page.locator(selector).click()
    page.wait_for_function("state.lastFetched.weatherObservation && state.lastFetched.weatherForecast",timeout=20000)
    page.wait_for_function("document.querySelector('#tideOutlookPeak').textContent.includes('10.71')",timeout=20000)
    page.wait_for_function("document.querySelector('#briefPast').textContent.includes('past 24 hours')",timeout=10000)
    page.wait_for_function("document.querySelectorAll('#ferryArchiveThumbs .ferry-archive-thumb').length===2",timeout=10000)
    assert_header_weather(page)
    section=page.locator(".calendar-panel")
    section.scroll_into_view_if_needed()
    page.wait_for_timeout(300)

    assert page.locator("#ferryArchive").is_visible()
    assert page.locator("#ferryArchiveCount").inner_text().startswith("2 saved images")
    thumbs=page.locator("#ferryArchiveThumbs .ferry-archive-thumb")
    assert thumbs.count()==2
    assert page.locator("#ferryArchiveRange").is_hidden()
    assert "Elevated · Ongoing" in thumbs.first.inner_text()
    thumbs.first.click()
    assert page.locator("#ferryPreview").is_visible(), page.locator("#ferryPreview").evaluate("el => ({hidden:el.hidden,display:getComputedStyle(el).display,cameraHidden:el.closest('.ferry-camera')?.hidden,activeCamera:document.querySelector('.camera-choice.active')?.dataset.camera,archiveOpen:document.querySelector('#ferryArchive')?.hidden})")
    assert "frame-one.jpg" in page.locator("#ferryPreviewImage").get_attribute("src")
    assert page.locator("#ferryArchiveThumbs .ferry-archive-thumb.active").count()==1
    assert "Difference From Predicted Tide" in page.locator("#ferryArchiveContext").inner_text()
    assert "Portland water was +0.82 ft" in page.locator("#ferryArchiveReason").inner_text()
    page.locator("#ferryReturnLive").click()
    assert page.locator("#ferryArchiveThumbs .ferry-archive-thumb.active").count()==0

    assert page.locator("#tideOutlookPeak").inner_text().strip()=="10.71 ft"
    assert page.locator("#tideOutlookChange").inner_text().strip()=="+0.87 ft"
    assert page.locator("#tideOutlookMinorGap").inner_text().strip()=="1.29 ft below"
    assert page.locator("#tideTrend .tide-point").count()==14
    assert page.locator("#tideTrend .tide-value").count()==14
    assert page.locator("#tideTrend .tide-value").first.get_attribute("text-anchor")=="start"
    ofs_points=page.locator("#tideTrend .ofs-trend-point").count()
    assert ofs_points>=3,f"expected NOAA OFS daily peaks for the available ~72h model window, got {ofs_points}"
    assert page.locator("#tideTrend .ofs-trend-value").count()==ofs_points
    assert page.locator("#tideTrend .ofs-trend-point[data-partial=\"true\"]").count()>=1, "incomplete days must be marked explicitly"
    assert page.locator("#tideTrend .zone-label").count()==3
    labels=page.eval_on_selector_all("#tideTrend .zone-label","els => els.map(el => el.textContent)")
    assert labels==["Minor 12–13 ft","Moderate 13–14 ft","Major 14+ ft"],labels

    initial=page.locator("#tideTrendSelection").inner_text()
    assert "astronomical high 10.71 ft MLLW" in initial,initial
    page.locator('#tideTrend .tide-hit[data-index="0"]').click()
    selected=page.locator("#tideTrendSelection").inner_text()
    assert "astronomical high 9.84 ft MLLW" in selected,selected
    # A current-day forecast peak may fall after local midnight near the edge of
    # the Eastern day. Select the first actual forecast day instead of assuming
    # that every test run's current day has future model guidance.
    forecast_index=int(page.locator("#tideTrend .ofs-trend-point").first.get_attribute("data-index"))
    if forecast_index != 0:
        page.locator(f'#tideTrend .tide-hit[data-index="{forecast_index}"]').click()
    forecast_selected=page.locator("#tideTrendSelection").inner_text()
    assert "NOAA OFS forecast peak" in forecast_selected or "Partial-day NOAA guidance maximum" in forecast_selected,forecast_selected
    assert "vs astronomical tide at that time" in forecast_selected,forecast_selected
    assert page.locator("#tideTrend .tide-point.selected").count()==1
    assert page.locator("#tideTrend .ofs-trend-point.selected").count()==1
    assert "NOAA OFS total-water peak" in section.inner_text()
    assert_historical_comparison(page)

    # Short-range water-level outlook restores continuous tide-cycle lines,
    # clips the lower part of each cycle, and does not plot astronomical tide.
    chart_period=page.locator("#chartPeriod").inner_text()
    assert "each forecast high aligned to exact ET time" in chart_period,chart_period
    assert "clipped below 8 ft" in chart_period,chart_period
    flood_control=page.locator("label.check").filter(has=page.locator("#showFlood")).inner_text()
    assert "Flood thresholds" in flood_control and "Flood zones" not in flood_control,flood_control

    y_labels=page.eval_on_selector_all("#chart .y-axis-label","els => els.map(el => Number(el.textContent))")
    assert y_labels and min(y_labels)==8,y_labels
    assert 0 not in y_labels and 2 not in y_labels and 4 not in y_labels and 6 not in y_labels,y_labels
    assert page.locator("#chart path.obs").count()==1
    assert page.locator("#chart path.ofs").count()==1
    assert page.locator("#chart path.pred").count()==0
    assert page.locator("#chart .short-tide-point").count()==0
    assert page.locator("#chart .short-model-point").count()>=3
    chart_text=page.locator("#chart").text_content() or ""
    assert "Astronomical high" not in chart_text,chart_text

    threshold_fills=page.eval_on_selector_all("#chart .threshold-band","els => els.map(el => el.getAttribute('fill'))")
    assert threshold_fills==["#FFFF00","#FFA500","#FF0000"],threshold_fills
    threshold_names=page.eval_on_selector_all("#chart .threshold-band","els => els.map(el => el.getAttribute('data-threshold'))")
    assert threshold_names==["minor","moderate","major"],threshold_names
    threshold_labels=page.eval_on_selector_all("#chart .zone-label","els => els.map(el => el.textContent)")
    assert threshold_labels==["Minor flood 12–13 ft","Moderate flood 13–14 ft","Major flood 14+ ft"],threshold_labels
    threshold_label_fills=page.eval_on_selector_all("#chart .zone-label","els => els.map(el => getComputedStyle(el).fill)")
    assert threshold_label_fills==["rgb(245, 248, 252)"]*3,threshold_label_fills
    computed_bands=page.locator("#chart .threshold-band").evaluate_all("nodes=>nodes.map(e=>getComputedStyle(e).fill)")
    assert all("rgba" in fill for fill in computed_bands),computed_bands
    peak_points=page.locator("#chart [data-series='noaa-model-high']").count()
    peak_guides=page.locator("#chart [data-peak-guide='true']").count()
    peak_ticks=page.locator("#chart [data-peak-tick='true']").count()
    assert peak_points>=2,peak_points
    assert peak_guides==peak_points,(peak_guides,peak_points)
    assert peak_ticks==peak_points,(peak_ticks,peak_points)
    assert "exact ET time" in page.locator("#chartPeriod").inner_text()

    # App-wide readability: proper-case labels, higher contrast, and undistorted SVG text.
    assert page.locator(".brand h1").inner_text().strip()=="SacoCast"
    assert page.locator(".brand .logomark img").get_attribute("src")=="sacocast-app-icon-192.png"
    assert page.locator('link[rel="manifest"]').get_attribute("href").split("?")[0]=="manifest.webmanifest"
    assert page.locator('meta[name="apple-mobile-web-app-title"]').get_attribute("content")=="SacoCast"
    label_style=page.locator(".metric .label").first.evaluate("el => ({transform:getComputedStyle(el).textTransform,color:getComputedStyle(el).color,fontWeight:getComputedStyle(el).fontWeight})")
    assert label_style["transform"]=="none",label_style
    eyebrow_style=page.locator(".eyebrow").first.evaluate("el => ({transform:getComputedStyle(el).textTransform,letter:getComputedStyle(el).letterSpacing})")
    assert eyebrow_style["transform"]=="none",eyebrow_style
    th_style=page.locator("th").first.evaluate("el => ({transform:getComputedStyle(el).textTransform,color:getComputedStyle(el).color})")
    assert th_style["transform"]=="none",th_style
    chart_dims=page.locator("#chart").evaluate("el => ({cw:el.clientWidth,ch:el.clientHeight,vw:el.viewBox.baseVal.width,vh:el.viewBox.baseVal.height})")
    rendered_ratio=chart_dims["cw"]/chart_dims["ch"]
    view_ratio=chart_dims["vw"]/chart_dims["vh"]
    assert abs(rendered_ratio-view_ratio)<0.03,(rendered_ratio,view_ratio,chart_dims)

    # Fixed-window briefing stays compact and never depends on the visitor's previous app visit.
    briefing=page.locator(".coastal-briefing")
    assert briefing.count()==1
    brief_text=briefing.inner_text()
    assert "24h / 72h" in brief_text
    assert "Fixed rolling windows" in page.locator("#briefModalUpdated").inner_text()
    assert "0.50 ft" in brief_text
    assert "2 distinct local weather reports" in brief_text
    assert "Community reports are anecdotal" in page.locator("#briefFullPulse").inner_text()
    assert "Higher-impact high-water window" in page.locator("#briefPriorityRow").inner_text()
    assert page.locator("#briefPriorityItems .brief-priority-item").count()>=1, "priority evidence remains in full briefing"
    assert page.locator("#briefPriorities").inner_text().count("Forecast change")==0, "secondary priority should stay in full briefing, not add another dashboard summary"
    assert page.locator("#briefEventRow").is_hidden(), "active event detail is already represented by the event panel above"
    priority_colors=page.locator(".brief-priority-item").first.evaluate("""el => {
      const parse = value => value.match(/[0-9]+/g).slice(0,3).map(Number);
      const luminance = rgb => rgb.map(value => {const c=value/255;return c<=0.04045?c/12.92:((c+0.055)/1.055)**2.4;}).reduce((sum,value,index)=>sum+value*[0.2126,0.7152,0.0722][index],0);
      const bg=parse(getComputedStyle(el).backgroundColor);
      return [el.querySelector('h5'),el.querySelector('p')].map(node=>{const fg=parse(getComputedStyle(node).color),a=luminance(fg),b=luminance(bg);return (Math.max(a,b)+0.05)/(Math.min(a,b)+0.05);});
    }""")
    assert all(ratio>=4.5 for ratio in priority_colors),priority_colors
    # Regression: CSS must honor the hidden attribute so event-loading placeholders never appear as status.
    event_row=page.locator("#briefEventRow")
    event_section=page.locator("#briefEventSection")
    event_row.evaluate("el => el.hidden=true")
    event_section.evaluate("el => el.hidden=true")
    assert not event_row.is_visible()
    assert not event_section.is_visible()
    event_row.evaluate("el => el.hidden=false")
    event_section.evaluate("el => el.hidden=false")
    event_row.evaluate("el => el.hidden=true")
    assert page.locator("#forecastEvolutionRows .evolution-row").count()==4
    timeline=page.locator("#forecastDetails > summary")
    assert timeline.inner_text().startswith("Forecast Details")
    assert page.locator("#forecastDetails").is_visible()
    timeline.click()
    page.wait_for_function("document.querySelector('#forecastDetails')?.open && document.querySelector('#forecastDetails > summary')?.getAttribute('aria-expanded')==='true'")
    assert timeline.get_attribute("aria-expanded")=="true"
    assert timeline.get_attribute("aria-expanded")=="true"
    assert timeline.locator(".disclosure-chevron").count()==1
    assert timeline.locator(".disclosure-action").count()==0
    assert page.locator("#highWaterWindows .high-window").count()>=1
    assert "Distance to next flood threshold" in page.locator("#highWaterWindows").inner_text()
    assert page.locator("#stormModePanel").is_visible()
    assert page.locator("#eventFocusTitle").inner_text().strip()=="Coastal Storm"
    assert page.locator("#eventFocusBadge").inner_text().strip()=="Elevated · Approaching"
    official=page.locator("#eventOfficialAlerts .event-official-alert")
    assert official.count()==2, "duplicate point/marine advisory must render once while unrelated alerts remain visible"
    sca=official.filter(has_text="Small Craft Advisory")
    assert sca.count()==1
    assert official.filter(has_text="High Surf Advisory").count()==1
    assert "South winds 15 to 20 kt" in sca.inner_text()
    assert sca.locator("a").count()==2, "both official NWS source links must remain available"
    sca.locator("details > summary").click()
    page.wait_for_function("[...document.querySelectorAll('#eventOfficialAlerts .event-official-alert')].find(card=>card.textContent.includes('Small Craft Advisory'))?.querySelector('details > summary')?.getAttribute('aria-expanded')==='true'")
    assert sca.locator("details").evaluate("el => el.open"), "full advisory disclosure did not open"
    assert sca.locator("details > summary").get_attribute("aria-expanded")=="true", "advisory disclosure must expose expanded state"
    assert sca.locator("details > summary .disclosure-chevron").count()==1, "advisory disclosure must use the shared accessible affordance"
    marine_details=page.locator("#marine44007Secondary")
    assert marine_details.is_visible(), "available secondary buoy measurements should be discoverable"
    marine_details.locator(":scope > summary").click()
    assert marine_details.evaluate("el => el.open"), "buoy detail disclosure did not open"
    assert page.locator("#marine44007Wave").inner_text().strip()=="4.6 ft"
    assert "Wave reading" in page.locator("#marine44007Meta").inner_text()
    assert "Data available: 4 of 5 source types" in page.locator("#eventDataCoverage").inner_text()
    assert "NDBC 44007 wave observation" in page.locator("#eventDataCoverage").inner_text()
    assert "Peak coastal-impact window" in page.locator("#eventPeakSummary").inner_text()
    assert page.locator("#eventDataCoverage").inner_text().startswith("Data available: 4 of 5 source types")
    assert page.locator("#eventWhyList .event-why-row").count()==3
    assert page.locator("#eventHistoryPanel").is_visible()
    assert page.locator("#eventHistoryCards .event-history-card").count()==1
    assert page.locator("#recentEventPosition").inner_text()=="Event 1 of 3"
    assert page.locator("#eventHistoryCards .event-history-card").inner_text().startswith("Tropical Storm Alex")
    assert page.locator("#nextRecentEvent").is_disabled()
    previous_event=page.locator("#previousRecentEvent")
    previous_event.click()
    assert page.locator("#recentEventPosition").inner_text()=="Event 2 of 3"
    assert page.locator("#eventHistoryCards .event-history-card").inner_text().startswith("Coastal Storm")
    previous_event.click()
    assert page.locator("#recentEventPosition").inner_text()=="Event 3 of 3"
    assert page.locator("#previousRecentEvent").is_disabled()
    page.locator("#nextRecentEvent").click()
    assert page.locator("#recentEventPosition").inner_text()=="Event 2 of 3"
    high_water_label_size=page.locator("#highWaterWindows .high-window-grid span").first.evaluate("el => parseFloat(getComputedStyle(el).fontSize)")
    high_water_value_size=page.locator("#highWaterWindows .high-window-grid strong").first.evaluate("el => parseFloat(getComputedStyle(el).fontSize)")
    evolution_size=page.locator("#forecastEvolutionRows .evolution-row").first.evaluate("el => parseFloat(getComputedStyle(el).fontSize)")
    assert high_water_label_size>=10.5,high_water_label_size
    assert high_water_value_size>=11.5,high_water_value_size
    assert evolution_size>=10.5,evolution_size
    history_card=page.locator("#eventHistoryCards .event-history-card")
    history_metrics=history_card.locator(".event-history-metrics").inner_text()
    assert "Highest waves" not in history_metrics
    assert "0.0 ft" not in history_metrics
    history_grid=page.locator("#eventHistoryCards")
    card_box=history_card.bounding_box(); grid_box=history_grid.bounding_box()
    assert card_box["width"]>=grid_box["width"]*0.97,(card_box,grid_box)
    history_metric_size=history_card.locator(".event-history-metrics span").first.evaluate("el => parseFloat(getComputedStyle(el).fontSize)")
    history_value_size=history_card.locator(".event-history-metrics b").first.evaluate("el => parseFloat(getComputedStyle(el).fontSize)")
    assert history_metric_size>=9.5,history_metric_size
    assert history_value_size>=12,history_value_size
    decision_text=page.locator(".coastal-intelligence").inner_text().lower()
    assert "difference from predicted tide" in decision_text
    assert "storm-surge measurement" in decision_text
    assert "noaa forecast water level" in decision_text
    assert "forecast changes" in decision_text
    assert "Storm surge residual" not in decision_text
    assert "NOAA modeled total" not in decision_text
    assert "Modeled uplift" not in decision_text
    assert "Forecast evolution" not in decision_text
    history_text=history_card.inner_text()
    assert "Saved Coverage: 18 hours" in history_text
    assert "how much of the event SacoCast captured" in history_text
    assert "One earlier surf value was corrected after the same NWS forecast was re-read" in history_text
    assert "Difference From Predicted Tide" in history_text
    assert "Highest NOAA forecast" in history_text
    assert "Residual" not in history_text
    assert "Modeled water" not in history_text
    assert "superseded" not in history_text.lower()
    assert "parse" not in history_text.lower()
    assert "Captured duration" not in history_text
    badge_color=page.locator("#eventFocusBadge").evaluate("el => getComputedStyle(el).backgroundColor")
    assert badge_color=="rgb(244, 197, 66)",badge_color
    assert page.locator("#residualSpark .mini-line").count()==1
    residual_chart=page.locator("#residualSpark")
    assert residual_chart.get_attribute("tabindex")=="0"
    residual_chart.focus()
    page.keyboard.press("ArrowRight")
    residual_tip=page.locator('.mini-chart-tooltip[data-for="residualSpark"]')
    assert residual_tip.is_visible()
    assert "Observed water level" in residual_tip.inner_text()
    assert "Astronomical tide" in residual_tip.inner_text()
    page.keyboard.press("Escape")
    assert residual_tip.is_hidden()
    card_height=briefing.bounding_box()["height"]
    print("BRIEFING_LAYOUT",json.dumps(briefing.evaluate("el => ({width:innerWidth,height:el.getBoundingClientRect().height,grid:getComputedStyle(el.querySelector('.brief-grid')).gridTemplateColumns,rows:[...el.querySelectorAll('.brief-row:not([hidden])')].map(row=>({height:row.getBoundingClientRect().height,text:row.innerText,scroll:row.scrollHeight,client:row.clientHeight,display:getComputedStyle(row).display,columns:getComputedStyle(row).gridTemplateColumns}))})")))
    if card_height>=550: briefing.screenshot(path="tide-outlook-smoke-briefing-debug.png")
    assert card_height<550,f"briefing card should remain compact after showing complete summaries: {card_height}px"

    page.locator("#briefOpen").click()
    dialog=page.locator("#briefingDialog")
    assert dialog.evaluate("el => el.open")
    assert "Past 24 Hours" in dialog.inner_text()
    assert "What Is Happening Now?" in dialog.inner_text()
    assert "What to Watch Next" in dialog.inner_text()
    assert page.locator("#briefPriorityItems .brief-priority-item").count()==2, "full briefing should retain all ranked priorities"
    assert "NOAA total-water guidance is 11.80 ft MLLW" in dialog.inner_text()
    assert "Coastal Storm · Elevated impact · Approaching" in page.locator("#briefCurrentStatus").inner_text()
    assert "Active official NWS products: High Surf Advisory, Small Craft Advisory" in page.locator("#briefCurrentStatus").inner_text()
    assert "Additional active hazards: High Surf / Wave Impact." in page.locator("#briefEvent").inner_text()
    event_detail=page.locator("#briefFullEvent").text_content() or ""
    assert "Other active hazards: High Surf / Wave Impact" in event_detail
    assert "Coastal Storm: Elevated · Approaching." not in event_detail
    assert "What Changed Versus ~24 Hours Ago" in dialog.inner_text()
    assert "Next 72 Hours" in dialog.inner_text()
    assert "NDBC 44007 wave observation: no current value" in page.locator("#briefDataAvailability").inner_text()
    assert "does not mean conditions are safe" in page.locator("#briefDataAvailability").inner_text()
    assert dialog.locator(".brief-pulse-item").count()==2
    assert dialog.locator("#briefTimeline .impact-item").count()==1
    assert "Portland observed water level test event" in dialog.inner_text()
    assert "Public Facebook posts are not included" in dialog.inner_text()
    page.keyboard.press("Escape")
    assert not dialog.evaluate("el => el.open")
    assert page.locator("#briefOpen").evaluate("el => document.activeElement===el")

    # Archive request failure is visible and does not remove the live camera.
    page.route("**/data/webcams/ferry-history/index.json*",lambda route: route.fulfill(status=503,content_type="application/json",body="{}"))
    page.reload(wait_until="domcontentloaded")
    page.wait_for_function("document.querySelector('#ferryArchiveStatus').textContent.includes('temporarily unavailable')",timeout=10000)
    assert page.locator("#ferryArchiveStatus").is_visible()
    assert page.get_by_role("link",name="Open official Ferry Beach camera").is_visible()

    # A prior preview must not be presented as current after repeated refresh failures.
    stale_preview_at=(datetime.now(timezone.utc)-timedelta(hours=1)).isoformat().replace("+00:00","Z")
    stale_preview={"schema_version":1,"cameras":{"ferry_beach":{"status":"ok","image":"data/webcams/ferry-beach.jpg","fetched_at":stale_preview_at}}}
    page.route("**/data/webcams/webcams.json*",lambda route: route.fulfill(status=200,content_type="application/json",body=json.dumps(stale_preview)))
    page.reload(wait_until="domcontentloaded")
    page.wait_for_function("document.querySelector('#ferryPreviewTime').textContent.includes('older than 30 minutes')",timeout=10000)
    assert page.locator("#ferryPreviewImage").is_hidden()
    reference=page.locator(".threshold-reference")
    assert reference.locator("#thresholdHeading").inner_text().strip()=="Flood Thresholds"
    assert reference.locator(".threshold").count()==3
    rail_colors=reference.locator(".rail").evaluate_all("els => els.map(el => getComputedStyle(el).backgroundColor)")
    assert rail_colors==["rgb(255, 255, 0)","rgb(255, 165, 0)","rgb(255, 0, 0)"],rail_colors
    history=reference.locator(".history-reference")
    assert not history.evaluate("el => el.open")
    assert "January 2024 historical reference" in reference.inner_text()
    collapsed_height=reference.bounding_box()["height"]
    assert reference.locator(".threshold small").first.evaluate("e=>parseFloat(getComputedStyle(e).fontSize)")>=13
    assert collapsed_height<(480 if page.viewport_size["width"]<620 else 360),f"readable threshold reference should remain compact: {collapsed_height}px"
    history.locator("summary").click()
    assert history.evaluate("el => el.open")
    assert reference.locator(".history").count()==2
    history.locator("summary").click()
    assert not history.evaluate("el => el.open")

    page.locator('.section-links a[href="#tideTools"]').click()
    details=page.locator(".full-calendar")
    assert not details.evaluate("el => el.open")
    assert page.locator("#highTideCalendar .daytile").count()==30
    assert "Higher predicted tide" not in section.inner_text()
    page.locator(".full-calendar summary").click()
    assert details.evaluate("el => el.open")
    assert page.locator("#highTideCalendar .daytile").first.is_visible()
    return section

def assert_header_weather(page):
    page.evaluate("""() => {
      const now=Date.now();
      state.weatherForecast=[{t:now-60000,end:now+3600000,summary:'Heavy Rain'}];
      state.weatherObservation={t:now,wind:27};
      state.hazards={alerts:[{event:'Coastal Flood Warning'}],active_modes:[]};
      window.SacoHeaderWeather.render();
    }""")
    items=page.locator('#headerWeather .header-weather-item')
    assert items.count()==3,items.count()
    captions=items.locator('span').all_inner_texts()
    assert captions==['Rain','Windy','Coastal Flood'],captions
    labels=items.evaluate_all("els => els.map(el => el.getAttribute('aria-label'))")
    assert 'NWS hourly forecast' in labels[0]
    assert 'Observed 27 mph' in labels[1]
    assert 'Official NWS alert' in labels[2]
    assert page.evaluate('document.documentElement.scrollWidth-window.innerWidth')<=3

    page.emulate_media(reduced_motion='reduce')
    duration=page.locator('#headerWeather .wx-drops').evaluate('el => getComputedStyle(el).animationDuration')
    assert duration=='0s',duration
    page.emulate_media(reduced_motion='no-preference')

    page.evaluate("""() => {
      state.weatherForecast=[];
      state.weatherObservation={t:Date.now()-3*3600000,wind:40};
      state.hazards={alerts:[],active_modes:[]};
      window.SacoHeaderWeather.render();
    }""")
    assert page.locator('#headerWeather .header-weather-item').count()==1
    assert page.locator('#headerWeather .header-weather-item span').inner_text()=='Weather Unavailable'

    page.evaluate("""() => {
      const at=Date.now();
      state.briefing.current_snapshot.event_state={phase:'Routine',show_focus:false,active_hazards:[]};
      state.hazards={generated_at:new Date(at).toISOString(),hourly_full:[{end:new Date(at+72*3600000).toISOString()}],hourly:[],alerts:[],errors:{}};
      state.hazardsError=null;state.alerts=[];state.errors.alerts=null;state.lastFetched.alerts=at;
      renderUpcomingEvents();
    }""")
    assert page.locator("#upcomingEventCards .upcoming-status strong").inner_text()=="No Significant Coastal Hazards Identified"
    assert page.locator("#upcomingEventCards").inner_text().count("Routine high tides") == 1
    assert page.locator("#upcomingForecastPeriod").inner_text()=="Next 72 hours"
    page.evaluate("""() => {
      const at=Date.now();state.alerts=[{id:'https://api.weather.gov/alerts/test',properties:{event:'Coastal Flood Warning',severity:'Severe',onset:new Date(at+3600000).toISOString(),ends:new Date(at+6*3600000).toISOString(),headline:'Test official coastal flood warning',description:'Test source-backed details.'}}];
      renderUpcomingEvents();
    }""")
    active_event=page.locator("#upcomingEventCards .upcoming-event")
    assert active_event.count()==1
    assert "Severe" in active_event.inner_text()
    assert active_event.get_attribute("class").endswith("--red")
    assert active_event.locator("a.upcoming-event-source").get_attribute("href")=="https://api.weather.gov/alerts/test"
    page.evaluate("""() => {
      state.hazards.generated_at=new Date(Date.now()-46*60000).toISOString();state.lastFetched.alerts=Date.now()-31*60000;state.alerts=[];
      renderUpcomingEvents();
    }""")
    assert page.locator("#upcomingEventCards .upcoming-status strong").inner_text()=="Coastal Forecast Unavailable"
    assert "No Significant Coastal Hazards Identified" not in page.locator("#upcomingEventCards").inner_text()

def main():
    errors=[]
    with sync_playwright() as p:
        browser=launch_configured_browser(p,"tide-outlook")

        desktop=browser.new_page(viewport={"width":1440,"height":1000},device_scale_factor=1)
        desktop.on("pageerror",lambda exc: errors.append("desktop pageerror: "+str(exc)))
        install_noaa_fixture(desktop)
        section=assert_common(desktop)
        assert not desktop.locator(".tide-mobile-hint").is_visible()
        desktop_overflow=desktop.evaluate("document.documentElement.scrollWidth-window.innerWidth")
        assert desktop_overflow<=3,f"desktop horizontal overflow: {desktop_overflow}px"
        section.screenshot(path="tide-outlook-smoke-desktop.png")
        desktop.locator(".threshold-reference").screenshot(path="tide-outlook-smoke-threshold-desktop.png")
        desktop.close()

        mobile=browser.new_page(viewport={"width":390,"height":844},device_scale_factor=2)
        mobile.on("pageerror",lambda exc: errors.append("mobile pageerror: "+str(exc)))
        install_noaa_fixture(mobile)
        section=assert_common(mobile)
        assert mobile.locator(".tide-mobile-hint").is_visible()
        scroll=mobile.locator("#tideTrendScroll").evaluate("el => ({client:el.clientWidth,scroll:el.scrollWidth})")
        assert scroll["scroll"]>scroll["client"],f"mobile trend should use local horizontal scrolling: {scroll}"
        page_overflow=mobile.evaluate("document.documentElement.scrollWidth-window.innerWidth")
        assert page_overflow<=3,f"mobile page overflow: {page_overflow}px"
        mobile.locator(".full-calendar summary").click()  # close full calendar for compact screenshot
        section.screenshot(path="tide-outlook-smoke-mobile.png")
        mobile.locator(".threshold-reference").screenshot(path="tide-outlook-smoke-threshold-mobile.png")
        mobile.close()

        browser.close()

    if errors:
        raise AssertionError("\n".join(errors))
    print("PASS: tide/OFS outlook + fixed-window coastal briefing + modal + desktop/mobile containment")

if __name__=="__main__":
    main()
