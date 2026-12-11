import pathlib, re, unittest

ROOT=pathlib.Path(__file__).resolve().parents[1]
INDEX=ROOT/'index.html'
EXPECTED_JS=[
 'js/config.js','js/presentation.js','js/location-profiles.js','js/marine-forecast.js','js/marine.js','js/data.js','js/weather.js','js/water-levels.js','js/intelligence.js','js/wave-runup.js','js/coastal-intelligence.js','js/coastal-events.js',
 'js/alerts.js','js/chart.js','js/hazards.js','js/briefing.js','js/app.js','js/map.js','js/webcams.js','js/abellona-player.mjs','js/disclosures.js','js/icons.js'
]

class FrontendArchitectureTests(unittest.TestCase):
 def test_index_is_markup_shell_with_external_assets(self):
  html=INDEX.read_text(encoding='utf-8')
  self.assertLess(len(html),60000)
  self.assertRegex(html,r'href="css/app\.css\?v=[^"]+"')
  self.assertNotRegex(html,r'<style\b')
  inline=[body for attrs,body in re.findall(r'<script\b([^>]*)>([\s\S]*?)</script>',html,re.I) if body.strip()]
  self.assertEqual(inline,[])
  positions=[]
  for src in EXPECTED_JS:
   match=re.search(r'src="'+re.escape(src)+r'\?v=[^"]+"',html)
   self.assertIsNotNone(match,src)
   positions.append(match.start())
  self.assertEqual(positions,sorted(positions))

 def test_release_assets_have_one_coherent_cache_version(self):
  html=INDEX.read_text(encoding='utf-8')
  release=re.search(r'data-release="([^"]+)"',html).group(1)
  assets=re.findall(r'(?:src|href)="((?:js/|css/)[^"]+)"',html)
  self.assertGreater(len(assets),15)
  for asset in assets:self.assertTrue(asset.endswith('?v='+release),asset)

 def test_motion_has_no_app_toggle_and_respects_device_preference(self):
  html=INDEX.read_text(encoding="utf-8")
  css=(ROOT/"css"/"uiux-pro-max.css").read_text(encoding="utf-8")
  self.assertNotIn("uiuxMotionToggle",html)
  self.assertNotIn("js/uiux-pro-max.js",html)
  self.assertNotIn("uiux-motion-off",css)
  self.assertNotIn("uiux-motion-toggle",css)
  self.assertIn("animation:uiux-drift",css)
  self.assertIn("prefers-reduced-motion:reduce",css)

 def test_frontend_modules_exist_and_are_nontrivial(self):
  css=(ROOT/'css'/'app.css').read_text(encoding='utf-8')
  self.assertGreater(len(css),50000)
  self.assertIn(':root{',css)
  for rel in EXPECTED_JS:
   p=ROOT/rel
   self.assertTrue(p.is_file(),rel)
   self.assertGreater(len(p.read_text(encoding='utf-8')),20,rel)

 def test_bootstrap_and_domain_separation(self):
  html=INDEX.read_text(encoding='utf-8')
  app=(ROOT/'js'/'app.js').read_text(encoding='utf-8')
  chart=(ROOT/'js'/'chart.js').read_text(encoding='utf-8')
  briefing=(ROOT/'js'/'briefing.js').read_text(encoding='utf-8')
  mapjs=(ROOT/'js'/'map.js').read_text(encoding='utf-8')
  webcams=(ROOT/'js'/'webcams.js').read_text(encoding='utf-8')
  intelligence=(ROOT/'js'/'intelligence.js').read_text(encoding='utf-8')
  wave_runup=(ROOT/'js'/'wave-runup.js').read_text(encoding='utf-8')
  coastal_intelligence=(ROOT/'js'/'coastal-intelligence.js').read_text(encoding='utf-8')
  hazards=(ROOT/'js'/'hazards.js').read_text(encoding='utf-8')
  self.assertIn('load();',app)
  self.assertIn('renderCoastalIntelligence()',app)
  self.assertIn('function renderChart()',chart)
  self.assertIn('function renderBriefing()',briefing)
  self.assertIn('function campEllisBriefingText(hours)',briefing)
  self.assertIn('official forecast-point total-water value',briefing)
  self.assertIn("L.map('coastalMap'",mapjs)
  self.assertIn('connectFerryLive();',webcams)
  self.assertIn('loadFerryArchive();',webcams)
  self.assertIn('function renderCoastalIntelligence()',intelligence)
  self.assertNotIn('function coastalEventReasons()',intelligence)
  self.assertNotIn('function renderStormMode()',intelligence)
  self.assertIn("if(typeof renderEventFocus==='function')renderEventFocus();",intelligence)
  self.assertIn('function normalizedEventState()',hazards)
  self.assertIn('function eventDisplayTitle(',hazards)
  self.assertIn('function renderHazards()',hazards)
  self.assertIn('function renderCampEllisForecast()',wave_runup)
  self.assertIn('function renderWaveIntelligence()',coastal_intelligence)
  self.assertIn('loadCampEllisForecast()',app)
  self.assertIn('campEllisPanel',html)
  self.assertIn('id="currentConditions"',html)
  self.assertIn('id="locationSelector"',html)
  self.assertIn('id="marineForecastPanel"',html)
  self.assertIn('Significant Wave Height',html)
  self.assertIn('Dominant Wave Period',html)
  self.assertIn('id="marine44007WaterTemp"',html)
  self.assertIn('How source labels work',html)
  self.assertLess(html.index('aria-label="Portland Water-Level Status"'), html.index('id="campEllisPanel"'))
  self.assertIn('coastalIntelligencePanel',html)
  self.assertIn('COASTAL_INTELLIGENCE_MARKUP',coastal_intelligence)
  self.assertLess(app.index('status,metrics,weather,campEllis,coastalIntelligence,brief'), app.index('brief,chart,intel'))
  self.assertIn('async function loadHazards()',hazards)
  self.assertIn('eventPeakSummary',html)
  self.assertIn('eventWhyList',html)
  self.assertIn('eventHistoryPanel',html)
  self.assertIn('ferryArchiveContext',html)
  self.assertIn('ferryArchiveThumbs',html)
  self.assertIn('function renderEventHistory()',briefing)
  self.assertIn('function renderArchiveContext(',webcams)
  self.assertIn('function renderArchiveThumbnails()',webcams)
  self.assertIn('function setActiveArchiveThumb(',webcams)

 def test_hidden_event_summary_does_not_leak_loading_copy(self):
  html=INDEX.read_text(encoding='utf-8')
  css=(ROOT/'css'/'app.css').read_text(encoding='utf-8')
  self.assertIn('id="briefEventRow" hidden',html)
  self.assertIn('id="briefEvent"></span>',html)
  self.assertIn('id="briefEventSection" hidden',html)
  self.assertIn('id="briefFullEvent"></p>',html)
  self.assertNotIn('Adaptive event summary is loading',html)
  self.assertIn('.brief-row[hidden],.brief-section[hidden]{display:none!important}',css)

 def test_residual_chart_interaction_contract(self):
  intelligence=(ROOT/'js'/'intelligence.js').read_text(encoding='utf-8')
  css=(ROOT/'css'/'app.css').read_text(encoding='utf-8')
  self.assertIn("miniLine('residualSpark',rows,'v',true,{",intelligence)
  self.assertIn("['Observed water level'",intelligence)
  self.assertIn("['Astronomical tide'",intelligence)
  self.assertIn("hit.addEventListener('pointermove'",intelligence)
  self.assertIn("hit.addEventListener('pointerdown'",intelligence)
  self.assertIn("event.key==='ArrowLeft'",intelligence)
  self.assertIn('.mini-chart-tooltip{',css)
  self.assertIn('touch-action:pan-y',css)

 def test_impact_timeline_alignment_and_favicon(self):
  html=INDEX.read_text(encoding='utf-8')
  css=(ROOT/'css'/'app.css').read_text(encoding='utf-8')
  favicon=ROOT/'favicon.svg'
  self.assertTrue(favicon.is_file())
  icon=favicon.read_text(encoding='utf-8')
  self.assertIn('viewBox="0 0 64 64"',icon)
  self.assertIn('lighthouse and wave icon',icon)
  self.assertIn('type="image/svg+xml" href="favicon.svg"',html)
  self.assertIn('.impact-forecast-panel{overflow:hidden;padding:18px 0 10px}',css)
  self.assertIn('.impact-forecast-panel .section-head{margin:0 18px 14px}',css)
  self.assertIn('padding:4px 18px 10px',css)
  self.assertIn('.impact-forecast-panel{padding:14px 0 8px}',css)
  self.assertIn('.impact-forecast-panel .section-head{margin:0 14px 12px}',css)

if __name__=='__main__':
 unittest.main()
