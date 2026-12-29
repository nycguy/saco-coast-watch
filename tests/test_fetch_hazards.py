import datetime as dt
import importlib.util
import json
import pathlib
import sys
import urllib.error
import unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/"scripts"))
P=ROOT/"scripts"/"fetch_hazards.py"; S=importlib.util.spec_from_file_location("fetch_hazards",P); h=importlib.util.module_from_spec(S); S.loader.exec_module(h)
UTC=dt.timezone.utc
class HazardTests(unittest.TestCase):
 def test_grid_accumulation_and_average_rate(self):
  now=dt.datetime(2026,1,1,0,tzinfo=UTC); prop={"uom":"wmoUnit:m","values":[{"validTime":"2026-01-01T00:00:00+00:00/PT6H","value":0.1524},{"validTime":"2026-01-01T06:00:00+00:00/PT6H","value":0.0762}]}
  self.assertAlmostEqual(h.grid_total_inches(prop,now,now+dt.timedelta(hours=12)),9.0,places=1); self.assertAlmostEqual(h.grid_max_average_rate(prop,now,now+dt.timedelta(hours=12)),1.0,places=1)
 def test_precip_category(self):
  self.assertEqual(h.precip_category("Heavy Snow"),"Snow"); self.assertEqual(h.precip_category("Freezing Rain and Sleet"),"Wintry Mix"); self.assertEqual(h.precip_category("Rain Showers"),"Rain")
 def test_surf_zone_parser_coastal_york(self):
  doc={"issuanceTime":"2026-09-29T12:00:00+00:00","productText":"SRFGYX\nMEZ023-292000-\nCoastal York-\n.TODAY...\nSurf Height.................6 to 8 feet.\nRip Current Risk*...........High.\n.WEDNESDAY...\nSurf Height.................Around 5 feet.\nMEZ024-292000-\nCoastal Cumberland-\n"}
  surf=h.surf_zone_snapshot(doc); self.assertTrue(surf["available"]); self.assertEqual(surf["max_surf_height_ft"],8.0); self.assertEqual(surf["rip_current_risk"],"High")
 def test_surf_parser_ignores_temperature_numbers_on_compact_line(self):
  doc={"productText":"SRFGYX\nMEZ023-292000-\nCoastal York-\n.TUESDAY...\nSurf Height.................Around 3 feet. Mostly sunny. Highs in the lower 60s.\nRip Current Risk*...........Moderate.\nMEZ024-292000-\nCoastal Cumberland-\n"}
  surf=h.surf_zone_snapshot(doc); self.assertEqual(surf["max_surf_height_ft"],3.0); self.assertEqual(surf["rip_current_risk"],"Moderate")
 def test_stale_surf_product_is_not_used_to_activate_current_hazard_modes(self):
  now=dt.datetime(2026,9,29,12,tzinfo=UTC)
  modes=h.detect_modes([],{}, {}, {}, {}, {"active":False},{"max_surf_height_ft":12,"rip_current_risk":"High","issued_at":"2026-09-28T00:00:00Z"},[],now)
  self.assertNotIn("high_surf",[item["code"] for item in modes])
  self.assertNotIn("beach_hazard",[item["code"] for item in modes])
 def test_modes_separate_coastal_surf_marine_and_land_wind(self):
  alerts=[{"event":"Coastal Flood Watch"},{"event":"High Surf Advisory"}]; marine=[{"event":"Gale Warning"}]
  codes=[m["code"] for m in h.detect_modes(alerts,{"snowfall_72h_in":0,"ice_72h_in":0},{"max_gust_72h_mph":20,"max_sustained_72h_mph":15},{"qpf_72h_in":0.2},{"min_temp_24h_f":30},{"active":False},{"max_surf_height_ft":8,"rip_current_risk":"High"},marine)]
  for code in ("coastal_flood","high_surf","beach_hazard","marine_hazard"): self.assertIn(code,codes)
  self.assertNotIn("high_wind",codes)
 def test_alert_filter_rejects_expired_future_malformed_and_canceled_products(self):
  now=dt.datetime(2026,9,29,12,tzinfo=UTC)
  def alert(event,start,end,**extra): return {"event":event,"effective":start,"ends":end,**extra}
  alerts=[alert("Coastal Flood Warning","2026-09-29T10:00:00Z","2026-09-29T16:00:00Z"),alert("Coastal Flood Watch","2026-09-29T13:00:00Z","2026-09-29T18:00:00Z"),alert("Expired Warning","2026-09-28T10:00:00Z","2026-09-29T11:00:00Z"),alert("Future Warning","2026-09-29T13:00:00Z","2026-09-29T18:00:00Z"),alert("Malformed Warning","not-a-time","2026-09-29T18:00:00Z"),alert("Canceled Warning","2026-09-29T10:00:00Z","2026-09-29T16:00:00Z",message_type="Cancel"),alert("Neighbor Warning","2026-09-29T10:00:00Z","2026-09-29T16:00:00Z",applicability=False)]
  current,rejected=h.filter_current_alerts(alerts,now)
  self.assertEqual([item["event"] for item in current],["Coastal Flood Warning"]); self.assertEqual(len(rejected),6)
  untimed,_=h.filter_current_alerts([{"event":"Untimed Warning"}],now); self.assertEqual(untimed,[])
  missing_end,_=h.filter_current_alerts([{"event":"Coastal Flood Warning","effective":"2026-09-29T10:00:00Z"}],now); self.assertEqual(missing_end,[])
  fallback,_=h.filter_current_alerts([{"event":"Coastal Flood Warning","effective":"2026-09-29T10:00:00Z","ends":"not-a-time","expires":"2026-09-29T16:00:00Z"}],now); self.assertEqual([item["event"] for item in fallback],["Coastal Flood Warning"])
  mixed_start,_=h.filter_current_alerts([{"event":"Coastal Flood Warning","effective":"not-a-time","onset":"2026-09-29T10:00:00Z","ends":"2026-09-29T16:00:00Z"}],now); self.assertEqual(mixed_start,[])
 def test_december_29_point_and_marine_small_craft_advisory_is_one_product(self):
  start="2026-12-29T10:00:00Z"; end="2026-12-29T22:00:00Z"
  def feature(feed_url,source):
   return h.normalize_alert({"id":feed_url,"properties":{
    "id":"urn:oid:2.49.0.1.840.0.duplicate-small-craft",
    "event":"Small Craft Advisory","effective":start,"ends":end,
    "areaDesc":"Coastal waters from Cape Elizabeth ME to Merrimack River MA out 25 NM",
    "headline":"Small Craft Advisory until 5 PM EST",
    "description":"WHAT...South winds 15 to 20 kt with gusts up to 25 kt. Seas 4 to 6 feet.",
    "instruction":"Boaters should use extra caution.","@id":feed_url}},source=source,applicability="fixture")
  point=h.normalize_alert({"id":"https://api.weather.gov/alerts/point-copy","properties":{
   "id":"urn:oid:2.49.0.1.840.0.duplicate-small-craft","event":"Small Craft Advisory","effective":start,"ends":end,
   "areaDesc":"Coastal waters from Cape Elizabeth ME to Merrimack River MA out 25 NM","headline":"Small Craft Advisory until 5 PM EST",
   "description":"WHAT...South winds 15 to 20 kt with gusts up to 25 kt. Seas 4 to 6 feet.",
   "instruction":"Boaters should use extra caution.","@id":"https://api.weather.gov/alerts/point-copy"}},"NWS point alert feed","Saco Bay reference point")
  marine=h.normalize_alert({"id":"https://api.weather.gov/alerts/marine-copy","properties":{
   "id":"urn:oid:2.49.0.1.840.0.duplicate-small-craft","event":"Small Craft Advisory","effective":start,"ends":end,
   "areaDesc":"Coastal waters from Cape Elizabeth ME to Merrimack River MA out 25 NM","headline":"Small Craft Advisory until 5 PM EST",
   "description":"WHAT...South winds 15 to 20 kt with gusts up to 25 kt. Seas 4 to 6 feet.",
   "instruction":"Boaters should use extra caution.","@id":"https://api.weather.gov/alerts/marine-copy"}},"NWS marine alert feed","NWS marine zone ANZ154")
  points,marines,count=h.consolidate_alerts([point],[marine])
  self.assertEqual(count,1); self.assertEqual(len(points),1); self.assertEqual(marines,[])
  self.assertEqual(points[0]["product_id"],"urn:oid:2.49.0.1.840.0.duplicate-small-craft")
  self.assertEqual(points[0]["sources"],["NWS point alert feed","NWS marine alert feed"])
  self.assertEqual(points[0]["source_urls"],["https://api.weather.gov/alerts/point-copy","https://api.weather.gov/alerts/marine-copy"])
 def test_event_state_dedupes_feed_url_id_against_cap_product_id(self):
  base={"event":"Small Craft Advisory","effective":"2026-12-29T10:00:00Z","ends":"2026-12-29T22:00:00Z","area":"Coastal waters ANZ154","headline":"Small Craft Advisory","description":"Southwest winds 20 to 30 kt with gusts up to 35 kt and seas 13 to 18 ft.","instruction":"Use caution."}
  point={**base,"id":"https://api.weather.gov/alerts/point-feed-copy","source":"NWS point alert feed"}
  marine={**base,"product_id":"urn:oid:example-cap-product","identifier":"urn:oid:example-cap-product","source":"NWS marine alert feed","geocode":{"UGC":["ANZ154"]},"parameters":{"VTEC":["/O.NEW.KGYX.SC.Y.0104."]}}
  state=h.derive_event_state({"active_modes":[],"alerts":[point],"marine_alerts":[marine]},now=dt.datetime(2026,12,29,12,tzinfo=UTC))
  products=[alert for alert in state["official_alerts"] if alert.get("event")=="Small Craft Advisory"]
  self.assertEqual(len(products),1); self.assertEqual(products[0]["sources"],["NWS point alert feed","NWS marine alert feed"])
 def test_fallback_consolidation_requires_matching_content_and_coverage(self):
  base={"event":"Small Craft Advisory","effective":"2026-12-29T10:00:00Z","ends":"2026-12-29T22:00:00Z","area":"ANZ154","description":"Winds 15 to 20 kt. Seas 4 to 6 feet.","headline":"Small Craft Advisory","instruction":"Use caution."}
  same={**base,"source":"NWS marine alert feed"}
  different_area={**base,"area":"ANZ155"}
  different_content={**base,"description":"Winds 20 to 25 kt. Seas 6 to 8 feet."}
  points,marines,count=h.consolidate_alerts([{**base,"source":"NWS point alert feed"}],[same,different_area,different_content])
  self.assertEqual(count,1); self.assertEqual(len(points),1); self.assertEqual(len(marines),2)
 def test_fallback_consolidation_keeps_distinct_machine_readable_products(self):
  base={"event":"Small Craft Advisory","effective":"2026-12-29T10:00:00Z","ends":"2026-12-29T22:00:00Z","area":"ANZ154","description":"Winds 15 to 20 kt. Seas 4 to 6 feet.","headline":"Small Craft Advisory","instruction":"Use caution.","parameters":{"windSpeed":["15 to 20 kt"]}}
  distinct={**base,"parameters":{"windSpeed":["20 to 25 kt"]},"source":"NWS marine alert feed"}
  points,marines,count=h.consolidate_alerts([{**base,"source":"NWS point alert feed"}],[distinct])
  self.assertEqual(count,0); self.assertEqual(len(points),1); self.assertEqual(len(marines),1)
 def test_overlapping_validity_periods_are_not_consolidated(self):
  left={"event":"Small Craft Advisory","effective":"2026-12-29T10:00:00Z","ends":"2026-12-29T22:00:00Z","area":"ANZ154","description":"Winds 15 kt","headline":"SCA","instruction":"Use caution."}
  right={**left,"effective":"2026-12-29T12:00:00Z","ends":"2026-12-30T00:00:00Z"}
  points,marines,count=h.consolidate_alerts([left],[right])
  self.assertEqual(count,0); self.assertEqual(len(points),1); self.assertEqual(len(marines),1)
 def test_consolidation_preserves_source_failure_and_missing_source_collections(self):
  marine={"event":"Gale Warning","effective":"2026-12-29T10:00:00Z","ends":"2026-12-29T22:00:00Z","area":"ANZ154","description":"Gale force winds.","headline":"Gale Warning","instruction":"Remain in port.","source":"NWS marine alert feed"}
  points,marines,count=h.consolidate_alerts([], [marine])
  self.assertEqual((points,marines,count),([], [marine], 0))
  original=h.safe_json
  try:
   h.safe_json=lambda url: (None,"upstream unavailable: fixture failure") if "alerts/active" in url else ({"features":[]},None)
   snapshot=h.build_snapshot(dt.datetime(2026,9,29,12,tzinfo=UTC))
   self.assertIn("nws_alerts",snapshot["errors"])
   self.assertIn("nws_marine_alerts",snapshot["errors"])
   self.assertEqual(snapshot["alerts"],[]); self.assertEqual(snapshot["marine_alerts"],[])
  finally: h.safe_json=original
 def test_malformed_alert_envelope_is_not_silent(self):
  original=h.safe_json
  try:
   h.safe_json=lambda url: ({"unexpected":[]},None) if 'alerts/active?point' in url else ({"features":[]},None)
   snapshot=h.build_snapshot(dt.datetime(2026,9,29,12,tzinfo=UTC)); self.assertIn('malformed response: features must be a list',snapshot['errors']['nws_alerts'])
  finally: h.safe_json=original
 def test_malformed_nested_alert_properties_do_not_crash_snapshot(self):
  original=h.safe_json
  try:
   h.safe_json=lambda url: ({"features":[{"properties":[]}]},None) if 'alerts/active?point' in url else ({"features":[]},None)
   snapshot=h.build_snapshot(dt.datetime(2026,9,29,12,tzinfo=UTC)); self.assertIn('alert feature must be an object',snapshot['errors']['nws_alerts'])
  finally: h.safe_json=original
 def test_malformed_alert_feature_does_not_crash_snapshot(self):
  original=h.safe_json
  try:
   h.safe_json=lambda url: ({"features":[None]},None) if 'alerts/active?point' in url else ({"features":[]},None)
   snapshot=h.build_snapshot(dt.datetime(2026,9,29,12,tzinfo=UTC)); self.assertIn('alert feature must be an object',snapshot['errors']['nws_alerts'])
  finally: h.safe_json=original
 def test_gust_guidance_distinguishes_available_missing_and_unavailable(self):
  now=dt.datetime(2026,9,29,12,tzinfo=UTC); rows=[{"start":"2026-09-29T13:00:00Z","end":"2026-09-29T14:00:00Z","gust_mph":None}]
  self.assertEqual(h.gust_guidance_status(rows,None,now,"https://api.weather.gov/hourly")["status"],"missing")
  rows[0]["gust_mph"]=31; self.assertEqual(h.gust_guidance_status(rows,None,now,"url")["status"],"available")
  rows[0]["gust_mph"]=None; self.assertEqual(h.gust_guidance_status([],"upstream unavailable",now,None)["status"],"unavailable")
 def test_coastal_warning_remains_authoritative_below_portland_threshold(self):
  now=dt.datetime(2026,9,29,12,tzinfo=UTC); warning={"event":"Coastal Flood Warning","effective":"2026-09-29T10:00:00Z","ends":"2026-09-29T16:00:00Z"}
  modes=h.detect_modes([warning],{}, {}, {}, {}, {"active":False},{},[],now)
  hazards={"active_modes":modes,"alerts":[warning],"marine_alerts":[],"winter":{},"rain":{},"wind":{},"cold":{},"tropical":{},"surf":{}}
  state=h.derive_event_state(hazards,water={"forecast_peak_24h_ft":11.74,"forecast_peak_72h_ft":11.74},marine={"stations":{}},now=now)
  self.assertIn("coastal_flood",[item["code"] for item in state["active_hazards"]]); self.assertIn("active NWS coastal warning",state["summary"])
 def test_heavy_rain_and_flooding_are_distinct(self):
  codes=[m["code"] for m in h.detect_modes([{"event":"Flood Watch"}],{"snowfall_72h_in":0,"ice_72h_in":0},{"max_gust_72h_mph":10,"max_sustained_72h_mph":10},{"qpf_72h_in":2.1},{"min_temp_24h_f":40},{"active":False},{},[])]
  self.assertIn("heavy_rain",codes); self.assertIn("flooding",codes)
 def test_recent_residual_does_not_keep_active_event_focus(self):
  now=dt.datetime(2026,9,29,18,tzinfo=UTC); hazards={"active_modes":[],"alerts":[],"marine_alerts":[],"winter":{},"rain":{},"wind":{},"cold":{},"tropical":{},"surf":{}}
  water={"forecast_peak_24h_ft":11.4,"forecast_peak_72h_ft":11.6,"latest_observed_ft":10.9,"residual_24h_max_ft":1.11,"residual_24h_max_time":"2026-09-29T08:00:00Z"}
  state=h.derive_event_state(hazards,water=water,marine={"stations":{}},now=now); self.assertEqual(state["phase"],"Recent"); self.assertFalse(state["show_focus"]); self.assertEqual(state["impact"]["label"],"Routine"); self.assertEqual(state["recent_impact"]["label"],"Elevated")
 def test_portland_thresholds_drive_coastal_impact(self):
  now=dt.datetime(2026,9,29,18,tzinfo=UTC); hazards={"active_modes":[],"alerts":[],"marine_alerts":[],"winter":{},"rain":{},"wind":{},"cold":{},"tropical":{},"surf":{}}
  state=h.derive_event_state(hazards,water={"forecast_peak_24h_ft":13.2,"forecast_peak_72h_ft":13.2,"latest_observed_ft":11.0},marine={"stations":{}},now=now)
  self.assertEqual(state["phase"],"Approaching"); self.assertEqual(state["impact"]["label"],"Significant"); self.assertIn("coastal_flood",[m["code"] for m in state["active_hazards"]])
 def test_official_tropical_identity_becomes_display_name(self):
  hazards={"active_modes":[{"code":"tropical","label":"Tropical Cyclone","basis":"test"}],"alerts":[],"marine_alerts":[],"winter":{},"rain":{},"wind":{},"cold":{},"surf":{},"tropical":{"storms":[{"id":"AL012026","name":"Arthur","classification":"HU","label":"Hurricane Arthur","min_forecast_track_distance_mi":220}]}}
  state=h.derive_event_state(hazards,now=dt.datetime(2026,8,1,tzinfo=UTC)); self.assertEqual(state["primary_display"],"Hurricane Arthur"); self.assertEqual(state["event_identity"]["storm_id"],"AL012026"); self.assertEqual(state["event_identity"]["naming_authority"],"National Hurricane Center / WMO")
 def test_event_state_can_be_enriched_twice(self):
  now=dt.datetime(2026,9,29,18,tzinfo=UTC)
  hazards={"active_modes":[{"code":"high_surf","label":"High Surf / Wave Impact","basis":"NWS High Surf Advisory"}],"alerts":[{"event":"High Surf Advisory"}],"marine_alerts":[],"winter":{},"rain":{},"wind":{},"cold":{},"tropical":{},"surf":{"max_surf_height_ft":8}}
  first=h.derive_event_state(hazards,now=now)
  hazards["active_modes"]=first["active_hazards"]
  second=h.derive_event_state(hazards,now=now)
  self.assertEqual(second["active_hazards"][0]["basis"],["NWS High Surf Advisory"])
 def test_onshore_component_respects_wind_direction(self):
  self.assertGreater(h.onshore_component(30,"ESE"),29)
  self.assertEqual(h.onshore_component(30,"WNW"),0.0)
 def test_wave_power_proxy_uses_height_and_period(self):
  self.assertAlmostEqual(h.wave_power_proxy_kw_m(6.6,12),23.8,places=1)
  self.assertIsNone(h.wave_power_proxy_kw_m(None,12))
 def test_compound_coastal_impact_promotes_three_factors(self):
  now=dt.datetime(2026,9,29,12,tzinfo=UTC)
  hazards={"surf":{"max_surf_height_ft":8},"hourly_full":[{"start":"2026-09-29T16:00:00Z","wind_mph":28,"gust_mph":32,"wind_direction":"ESE"}],"active_modes":[],"alerts":[],"marine_alerts":[],"winter":{},"rain":{},"wind":{},"cold":{},"tropical":{}}
  water={"high_tides":[{"time":"2026-09-29T16:00:00Z","astronomical_ft":10.5,"modeled_total_ft":11.8,"modeled_time":"2026-09-29T16:00:00Z","modeled_uplift_ft":1.3}],"forecast_peak_24h_ft":11.8,"forecast_peak_72h_ft":11.8}
  marine={"stations":{"44007":{"wave_height_ft":7.0,"dominant_period_sec":12,"direction_deg":110,"wave_direction_deg":120}}}
  state=h.derive_event_state(hazards,water=water,marine=marine,now=now)
  self.assertGreaterEqual(state["coastal_impact"]["impact"]["rank"],1)
  self.assertIn("coastal_impact",[m["code"] for m in state["active_hazards"]])
  self.assertEqual(state["phase"],"Approaching")
  coverage=state["coastal_impact"]["data_coverage"]
  self.assertEqual(coverage["available"],5)
  self.assertEqual(coverage["total"],5)
  self.assertNotIn("confidence",state["coastal_impact"])
 def test_source_coverage_reports_missing_inputs_without_inventing_confidence(self):
  now=dt.datetime(2026,9,29,12,tzinfo=UTC)
  state=h.derive_event_state({"surf":{},"hourly_full":[],"alerts":[],"marine_alerts":[],"active_modes":[]},water={"high_tides":[]},marine={"stations":{}},now=now)
  coverage=state["coastal_impact"]["data_coverage"]
  self.assertEqual((coverage["available"],coverage["total"]),(0,5))
  self.assertEqual(len(coverage["missing"]),5)
  self.assertEqual(coverage["assessed"],5)
  self.assertEqual(coverage["unassessed"],[])
 def test_unrequested_sources_are_not_reported_as_missing(self):
  now=dt.datetime(2026,9,29,12,tzinfo=UTC)
  hazards={"surf":{"max_surf_height_ft":6},"hourly_full":[{"start":"2026-09-29T13:00:00Z","wind_mph":8}],"alerts":[],"marine_alerts":[],"active_modes":[]}
  coverage=h.derive_event_state(hazards,now=now)["coastal_impact"]["data_coverage"]
  self.assertEqual((coverage["available"],coverage["assessed"],coverage["total"]),(2,2,5))
  self.assertEqual(coverage["missing"],[])
  self.assertEqual(len(coverage["unassessed"]),3)
 def test_requested_but_empty_sources_are_reported_as_missing(self):
  now=dt.datetime(2026,9,29,12,tzinfo=UTC)
  hazards={"surf":{},"hourly_full":[],"alerts":[],"marine_alerts":[],"active_modes":[]}
  coverage=h.derive_event_state(hazards,water={},marine={"stations":{}},now=now)["coastal_impact"]["data_coverage"]
  self.assertEqual((coverage["available"],coverage["assessed"],coverage["total"]),(0,5,5))
  self.assertEqual(len(coverage["missing"]),5)
  self.assertEqual(coverage["unassessed"],[])
 def test_source_health_distinguishes_stale_malformed_and_failed_inputs(self):
  now=dt.datetime(2026,9,29,12,tzinfo=UTC)
  hazards={"surf":{"max_surf_height_ft":7,"issued_at":"2026-09-28T00:00:00Z"},"hourly_full":[{"start":"2026-09-29T13:00:00Z","wind_mph":10}],"errors":{"nws_hourly":"malformed response: invalid JSON"},"alerts":[],"marine_alerts":[],"active_modes":[]}
  water={"high_tides":[{"time":"2026-09-29T16:00:00Z","astronomical_ft":10,"modeled_total_ft":11}],"latest_observed_ft":10.2,"latest_observed_at":"2026-09-29T09:00:00Z","source_errors":{"forecast":"upstream unavailable: timeout"}}
  marine={"stations":{"44007":{"wave_height_ft":5,"observed_at":"2026-09-29T07:00:00Z"}}}
  coverage=h.derive_event_state(hazards,water=water,marine=marine,now=now)["coastal_impact"]["data_coverage"]
  by_name={item["name"]:item for item in coverage["sources"]}
  self.assertEqual(by_name["NOAA forecast water level"]["status"],"unavailable")
  self.assertEqual(by_name["NWS surf forecast"]["status"],"stale")
  self.assertEqual(by_name["NWS wind forecast"]["status"],"malformed")
  self.assertEqual(by_name["NDBC 44007 wave observation"]["status"],"stale")
  self.assertEqual(coverage["observations"][0]["status"],"stale")
  self.assertEqual(coverage["available"],1)
 def test_source_fetch_errors_keep_parse_and_upstream_failures_distinct(self):
  original=h.fetch_json
  try:
   h.fetch_json=lambda _url: (_ for _ in ()).throw(json.JSONDecodeError("bad JSON","{",0))
   self.assertTrue(h.safe_json("https://example.test")[1].startswith("malformed response:"))
   h.fetch_json=lambda _url: (_ for _ in ()).throw(urllib.error.HTTPError("https://example.test",503,"busy",{},None))
   self.assertEqual(h.safe_json("https://example.test")[1],"upstream returned HTTP 503")
   h.fetch_json=lambda _url: (_ for _ in ()).throw(TimeoutError("timed out"))
   self.assertTrue(h.safe_json("https://example.test")[1].startswith("upstream unavailable:"))
  finally: h.fetch_json=original
 def test_unsupported_buoy_measurement_is_not_reported_as_an_outage(self):
  now=dt.datetime(2026,9,29,12,tzinfo=UTC)
  hazards={"surf":{},"hourly_full":[],"alerts":[],"marine_alerts":[],"active_modes":[]}
  coverage=h.derive_event_state(hazards,water={},marine={"stations":{"44007":{"wave_height_supported":False}}},now=now)["coastal_impact"]["data_coverage"]
  wave=next(item for item in coverage["sources"] if item["name"]=="NDBC 44007 wave observation")
  self.assertEqual(wave["status"],"unsupported")
  self.assertNotIn("NDBC 44007 wave observation",coverage["unassessed"])
 def test_compound_model_stays_routine_for_current_benign_case(self):
  now=dt.datetime(2026,9,29,12,tzinfo=UTC)
  hazards={"surf":{"max_surf_height_ft":5},"hourly_full":[{"start":"2026-09-29T16:00:00Z","wind_mph":7,"gust_mph":10,"wind_direction":"W"}],"active_modes":[],"alerts":[],"marine_alerts":[],"winter":{},"rain":{},"wind":{},"cold":{},"tropical":{}}
  water={"high_tides":[{"time":"2026-09-29T16:00:00Z","astronomical_ft":10.5,"modeled_total_ft":11.58}],"forecast_peak_24h_ft":11.58,"forecast_peak_72h_ft":11.58}
  state=h.derive_event_state(hazards,water=water,marine={"stations":{}},now=now)
  self.assertEqual(state["coastal_impact"]["impact"]["label"],"Routine")
  self.assertNotIn("coastal_impact",[m["code"] for m in state["active_hazards"]])
 def test_haversine_local_reference(self): self.assertLess(h.haversine_miles(h.SITE_LAT,h.SITE_LON,43.47,-70.38),1)
if __name__=="__main__": unittest.main()
