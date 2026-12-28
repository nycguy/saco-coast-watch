import datetime as dt
import importlib.util, pathlib, sys, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'scripts'))
P=ROOT/'scripts'/'capture_history.py'; S=importlib.util.spec_from_file_location('capture_history',P); c=importlib.util.module_from_spec(S); S.loader.exec_module(c)
class CaptureTests(unittest.TestCase):
 def test_active_alerts_filter_expired_future_and_malformed_products(self):
  original=c.fetch_json_report
  try:
   c.fetch_json_report=lambda _url:({"features":[
    {"id":"current","properties":{"event":"Coastal Flood Warning","effective":"2026-09-29T10:00:00Z","ends":"2026-09-29T16:00:00Z"}},
    {"id":"expired","properties":{"event":"Coastal Flood Warning","effective":"2026-09-28T10:00:00Z","ends":"2026-09-29T11:00:00Z"}},
    {"id":"future","properties":{"event":"Coastal Flood Watch","effective":"2026-09-29T13:00:00Z","ends":"2026-09-29T16:00:00Z"}},
    {"id":"bad","properties":{"event":"Coastal Flood Warning","effective":"bad-time","ends":"2026-09-29T16:00:00Z"}}]},None)
   rows=c.active_alerts(dt.datetime(2026,9,29,12,tzinfo=dt.timezone.utc)); self.assertEqual([row["id"] for row in rows],["current"])
  finally: c.fetch_json_report=original
 def test_active_alert_report_preserves_malformed_envelope(self):
  original=c.fetch_json_report
  try:
   c.fetch_json_report=lambda _url: ({"features":{}},None)
   rows,error=c.active_alerts_report(dt.datetime(2026,9,29,12,tzinfo=dt.timezone.utc)); self.assertEqual(rows,[]); self.assertIn('features must be a list',error)
  finally: c.fetch_json_report=original
 def test_active_alert_report_preserves_malformed_nested_properties(self):
  original=c.fetch_json_report
  try:
   c.fetch_json_report=lambda _url: ({"features":[{"properties":[]} ]},None)
   rows,error=c.active_alerts_report(dt.datetime(2026,9,29,12,tzinfo=dt.timezone.utc)); self.assertEqual(rows,[]); self.assertIn('alert feature must be an object',error)
  finally: c.fetch_json_report=original
 def test_active_alert_report_preserves_missing_event(self):
  original=c.fetch_json_report
  try:
   c.fetch_json_report=lambda _url: ({"features":[{"properties":{}}]},None)
   rows,error=c.active_alerts_report(dt.datetime(2026,9,29,12,tzinfo=dt.timezone.utc)); self.assertEqual(rows,[]); self.assertIn('missing event',error)
  finally: c.fetch_json_report=original
 def test_active_alert_report_preserves_fetch_failure(self):
  original=c.fetch_json_report
  try:
   c.fetch_json_report=lambda _url:(None,'upstream unavailable: timeout')
   rows,error=c.active_alerts_report(dt.datetime(2026,9,29,12,tzinfo=dt.timezone.utc)); self.assertEqual(rows,[]); self.assertIn('timeout',error)
  finally: c.fetch_json_report=original
 def test_secondary_source_health_distinguishes_empty_malformed_and_unavailable(self):
  rows,status=c.collect_public_source('News',lambda:[])
  self.assertEqual(rows,[]); self.assertEqual(status['status'],'available'); self.assertEqual(status['item_count'],0)
  rows,status=c.collect_public_source('News',lambda:(_ for _ in ()).throw(c.ET.ParseError('private response detail')))
  self.assertEqual(status['status'],'malformed'); self.assertNotIn('private response detail',str(status))
  rows,status=c.collect_public_source('Community',lambda:(_ for _ in ()).throw(TimeoutError('private url detail')))
  self.assertEqual(status['status'],'unavailable'); self.assertEqual(status['error_type'],'TimeoutError'); self.assertNotIn('private url detail',str(status))
 def test_ndbc_parser(self):
  raw='''#YY MM DD hh mm WDIR WSPD GST WVHT DPD
#yr mo dy hr mn degT m/s m/s m sec
2026 09 27 12 00 090 5.0 7.0 1.2 8
2026 09 27 11 50 999 4.0 99.0 1.1 8
'''
  rows=c.parse_ndbc(raw,'44007'); self.assertEqual(len(rows),2); self.assertEqual(rows[0]['speed_mph'],8.9); self.assertIsNone(rows[0]['gust_mph']); self.assertEqual(rows[1]['gust_mph'],15.7)
 def test_thresholds_on_seed(self):
  ft=11.82; self.assertEqual(c.hc.threshold_margins(ft),{'minor':0.18,'moderate':1.18,'major':2.18})
 def test_local_classification(self):
  t='Camp Ellis road closed after high surf and flooding'; self.assertEqual(c.event_location(t),'Camp Ellis'); self.assertEqual(c.event_category(t),'flooding')
 def test_weather_topic_rejects_general_local_events(self):
  for title in ('Monmouth Academy Girls Varsity Soccer @ Old Orchard Beach','Biddeford Primary School celebrates new wing','Old Orchard Beach football wins showdown with Old Town','Local Flavor: Biddeford arcade reopening and burger night'):
   self.assertFalse(c.coastal_topic(title),title)
  self.assertTrue(c.coastal_topic('Camp Ellis road closed after high surf and coastal flooding'))
  self.assertTrue(c.coastal_topic('Old Orchard Beach sees rough seas and gusty winds'))
 def test_compact_history_filters_old(self):
  hist={'generated_at':'2026-09-27T12:00:00Z','window_basis':'fixed','station':'8418150','thresholds_ft_mllw':{},'snapshots':[{'snapshot_at':'2026-09-10T12:00:00Z'},{'snapshot_at':'2026-09-27T11:00:00Z'}],'daily_rollups':[],'alert_events':[],'local_events':[],'backfill':{},'provenance_notes':{}}
  self.assertEqual(len(c.compact_history(hist,7)['snapshots']),1)
 def test_ndbc_parser_retains_sea_state(self):
  raw='''#YY MM DD hh mm WDIR WSPD GST WVHT DPD APD MWD PRES ATMP WTMP DEWP VIS PTDY TIDE
#yr mo dy hr mn degT m/s m/s m sec sec degT hPa degC degC degC nmi hPa ft
26 09 27 15 00 090 12.0 18.0 2.0 12.0 8.0 100 985.5 10.0 12.0 8.0 MM -3.2 MM
'''
  row=c.parse_ndbc(raw,'44007')[0]
  self.assertEqual(row['wave_height_ft'],6.6)
  self.assertEqual(row['pressure_mb'],985.5)
  self.assertEqual(row['pressure_tendency_mb'],-3.2)
 def test_latest_wave_observation_skips_newer_rows_without_wave_values(self):
  rows=c.parse_ndbc('''#YY MM DD hh mm WDIR WSPD GST WVHT DPD APD MWD PRES ATMP WTMP DEWP VIS PTDY TIDE
#yr mo dy hr mn degT m/s m/s m sec sec degT hPa degC degC degC nmi hPa ft
2026 10 14 17 40 190 3.0 4.0 MM MM MM MM 1006.6 12.1 13.4 11.3 MM MM MM
2026 10 14 17 20 220 3.0 3.0 1.4 7 6.1 96 1006.5 12.1 13.4 11.2 MM MM MM
''','44007')
  self.assertEqual(c.latest_wave_observation(rows)['observed_at'],'2026-10-14T17:20:00Z')
  self.assertEqual(c.latest_wave_observation(rows)['wave_height_ft'],4.6)
 def test_build_high_tide_windows_aligns_model_guidance(self):
  now=dt.datetime(2026,9,29,12,tzinfo=dt.timezone.utc)
  highs=[(dt.datetime(2026,9,29,16,tzinfo=dt.timezone.utc),10.5)]
  model=[(dt.datetime(2026,9,29,15,30,tzinfo=dt.timezone.utc),11.7),(dt.datetime(2026,9,29,16,30,tzinfo=dt.timezone.utc),11.9)]
  preds=[(dt.datetime(2026,9,29,16,30,tzinfo=dt.timezone.utc),10.6)]
  rows=c.build_high_tide_windows(highs,model,preds,now)
  self.assertEqual(rows[0]["modeled_total_ft"],11.9)
  self.assertEqual(rows[0]["modeled_uplift_ft"],1.3)
 def test_event_transition_records_phase_and_impact_changes(self):
  old={'snapshot_at':'2026-09-27T10:00:00Z','event_state':{'phase':'Ongoing','primary_display':'Coastal Storm','impact':{'label':'Significant'}}}
  cur={'snapshot_at':'2026-09-27T12:00:00Z','event_state':{'phase':'Improving','primary_display':'Coastal Storm','impact':{'label':'Elevated'}}}
  e=c.event_transition(old,cur); self.assertEqual(e['from_phase'],'Ongoing'); self.assertEqual(e['to_phase'],'Improving'); self.assertEqual(e['from_impact'],'Significant'); self.assertEqual(e['to_impact'],'Elevated')
if __name__=='__main__': unittest.main()

class LocalReportRegressionTests(unittest.TestCase):
 def setUp(self): self.now=dt.datetime(2026,11,28,14,tzinfo=dt.timezone.utc)
 def report(self,title,**fields):
  return {'headline':title,'published_at':'2026-11-28T13:00:00Z','source':'Public News','url':'https://example.test/'+str(len(title)),**fields}
 def test_rejects_live_false_positives_and_accepts_real_local_impacts(self):
  bad=[self.report('Scarborough volleyball storms into Class A final',source='Portland Press Herald'),self.report('Exceptional Coastal Living Near Biddeford Pool'),self.report('Scarborough flash flooding',source='This is the Coast'),self.report('A surf competition flies into Scarborough this November',source='Perth is OK!')]
  self.assertEqual(c.qualifying_local_reports(bad,self.now),[])
  for item in [self.report('Camp Ellis storm mitigation tested during nor’easter',source='Reuters'),self.report('Scarborough, Maine sees high surf'),self.report('Scarborough coastal flooding',source='WMTW')]:
   self.assertTrue(c.local_weather_report(item,self.now),item)
 def test_report_time_geography_and_deduplication(self):
  good=self.report('Saco high surf and flooding')
  rows=[good,{**good,'url':good['url']+'?utm_source=rss'},self.report('Saco storm',published_at='2026-11-20T13:00:00Z'),self.report('Saco rain',published_at='bad'),self.report('Saco wind',published_at='2026-11-28T15:00:00Z'),self.report('Scarborough flooding'),self.report('Saco flooding',url='https://[broken')]
  self.assertEqual(c.qualifying_local_reports(rows,self.now),[good])
