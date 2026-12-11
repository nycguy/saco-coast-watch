'use strict';

function coastalIntelNumber(value, digits = 1, unit = '') {
  return hasNumericValue(value) ? Number(value).toFixed(digits) + unit : 'Unavailable';
}

function coastalIntelSourceBadge(source) {
  const span = document.createElement('span');
  span.className = 'coastal-intel-source ' + (source?.status === 'available' ? 'available' : 'unavailable');
  span.textContent = source?.status === 'available' ? 'Available' : 'Unavailable';
  span.title = source?.detail || 'Source status unavailable';
  return span;
}

const COASTAL_INTELLIGENCE_MARKUP = `<div class="section-head"><div><div class="eyebrow">Wave intelligence · source-aware</div><h3 id="coastalIntelHeading">Waves, Exposure &amp; Impact Windows</h3><p class="sub">Offshore observations, regional surf guidance, Camp Ellis total-water guidance, and qualitative beach context are shown separately.</p></div><span class="coastal-intel-status" id="coastalIntelStatus">Loading source-aware wave intelligence…</span></div><div class="coastal-intel-grid"><article class="coastal-intel-card"><h4>Offshore Observation</h4><div class="coastal-intel-metrics"><div><span>Significant wave height</span><strong id="coastalIntelWaveHeight">Unavailable</strong></div><div><span>Dominant period</span><strong id="coastalIntelDominantPeriod">Unavailable</strong></div><div><span>Average period</span><strong id="coastalIntelAveragePeriod">Unavailable</strong></div><div><span>Incoming direction</span><strong id="coastalIntelDirection">Unavailable</strong></div><div><span>Relative energy proxy</span><strong id="coastalIntelEnergy">Unavailable</strong></div></div><p class="coastal-intel-note" id="coastalIntelObservationNote">NDBC 44007 is measured offshore, not at a beach.</p></article><article class="coastal-intel-card"><h4>Supported Forecast Windows</h4><div class="coastal-intel-windows" id="coastalIntelWindows"><p>Forecast windows are loading.</p></div><p class="coastal-intel-note">Camp Ellis values are NWS RR9 total water in ft MLLW. Regional surf guidance has no beach-specific breaking-wave height or invented timing here.</p></article></div><details class="coastal-wave-guidance" id="coastalWaveGuidance" hidden><summary>NWS Coastal Grid Wave Guidance</summary><p class="coastal-intel-note" id="coastalWaveGuidanceBasis">Native grid intervals are shown separately; this is not a beach forecast.</p><div id="coastalWaveGuidanceRows" aria-live="polite"></div></details><details class="coastal-map-context" id="coastalMapContext" hidden><summary>Source-aware Map Layers</summary><p class="coastal-intel-note" id="coastalMapContextBasis">Optional layers are shown only with source role and limitations.</p><div id="coastalMapContextRows" aria-live="polite"></div></details><section class="coastal-river-context" aria-labelledby="coastalRiverHeading"><div class="section-head"><div><div class="eyebrow">Upstream context · source-aware</div><h4 id="coastalRiverHeading">Saco River at Cornish</h4></div><span class="coastal-intel-status unavailable" id="coastalRiverStatus">Unavailable</span></div><div class="coastal-river-metrics" id="coastalRiverMetrics"><p>Upstream observations are unavailable.</p></div><p class="coastal-intel-note">USGS Cornish is upstream context. Stage uses station gage datum, not MLLW; it is not a Camp Ellis or estuary forecast.</p></section><details class="coastal-history-library" id="coastalHistoryLibrary"><summary>Historical Coastal Storm Library</summary><div class="coastal-history-library-head"><p class="coastal-intel-note">Sourced dossiers preserve observed outcomes, official reports and incomplete coverage separately. Portland gauge comparisons do not represent Saco beach depth.</p><span class="coastal-intel-status unavailable" id="coastalHistoryLibraryStatus">Loading</span></div><label for="coastalHistoryLibrarySearch">Search historical dossiers</label><input id="coastalHistoryLibrarySearch" type="search" placeholder="Storm, location or hazard"><div class="coastal-history-library-cards" id="coastalHistoryLibraryCards" aria-live="polite"><p>Historical library is loading.</p></div></details><details class="coastal-outlook" id="coastalOutlook"><summary>Unified Coastal Outlook</summary><p class="coastal-intel-note" id="coastalOutlookBasis">Native source times remain separate; this is not a composite risk score.</p><div class="coastal-outlook-lanes" id="coastalOutlookLanes" aria-live="polite"><p>Outlook lanes are loading.</p></div></details><section class="coastal-intel-timeline-wrap" aria-labelledby="coastalIntelTimelineHeading"><h4 id="coastalIntelTimelineHeading">When Drivers Coincide</h4><p class="coastal-intel-note">These windows identify overlapping available drivers; they are not a composite risk score or a beach-specific hazard rating.</p><div class="coastal-intel-timeline" id="coastalIntelTimeline" aria-live="polite"><p>Impact windows are loading.</p></div></section><details class="coastal-intel-locations"><summary>Compare Beach Settings</summary><div class="coastal-intel-location-controls"><label for="coastalIntelLocationSelect">Location</label><select id="coastalIntelLocationSelect"></select></div><div id="coastalIntelLocationProfile" class="coastal-intel-location-profile"></div><p class="coastal-intel-comparison" id="coastalIntelComparison"></p></details><details class="coastal-intel-limits"><summary>Sources, Method &amp; Limitations</summary><div class="coastal-intel-sources" id="coastalIntelSources"></div><p id="coastalIntelMethodology">Wave-energy interpretation is loading.</p><p>Portland flood thresholds are not applied to Camp Ellis or other beaches. Missing data is unavailable, not zero risk. Use official NWS and NOAA products for decisions.</p></details>`;

function renderRiverContext(river) {
  const root = $('coastalRiverMetrics');
  const status = $('coastalRiverStatus');
  if (!root || !status) return;
  root.replaceChildren();
  if (!river || river.status !== 'available' || !Array.isArray(river.observations)) {
    status.textContent = 'Unavailable'; status.className = 'coastal-intel-status unavailable';
    const empty = document.createElement('p'); empty.textContent = river?.reason ? 'Upstream observations unavailable: ' + river.reason + '.' : 'Upstream observations are unavailable.'; root.append(empty); return;
  }
  status.textContent = 'Available'; status.className = 'coastal-intel-status available';
  const latest = new Map();
  for (const row of river.observations) latest.set(row.parameter_code, row);
  for (const [code, label, unit] of [['00060', 'Discharge', 'ft³/s'], ['00065', 'Stage', 'ft']]) {
    const row = latest.get(code); const item = document.createElement('div'); item.className = 'coastal-river-metric';
    const name = document.createElement('span'); name.textContent = label; const value = document.createElement('strong'); value.textContent = row ? Number(row.value).toLocaleString() + ' ' + unit : 'Unavailable'; item.append(name, value);
    if (row?.approval_status) { const note = document.createElement('small'); note.textContent = row.approval_status + (row.qualifiers?.length ? ' · ' + row.qualifiers.join(', ') : '') + ' · ' + dayTime(Date.parse(row.valid_at)) + ' ET'; item.append(note); }
    root.append(item);
  }
}

function renderHistoricalLibrary(library) {
  const root = $('coastalHistoryLibraryCards'), search = $('coastalHistoryLibrarySearch'), status = $('coastalHistoryLibraryStatus');
  if (!root || !status) return;
  root.replaceChildren();
  const events = Array.isArray(library?.events) ? library.events : [];
  if (library?.status !== 'available' || !events.length) { status.textContent = library?.reason ? 'Unavailable · ' + library.reason : 'Unavailable'; const empty = document.createElement('p'); empty.textContent = 'No sourced historical dossiers are available in this publication.'; root.append(empty); return; }
  status.textContent = events.length + ' sourced dossier' + (events.length === 1 ? '' : 's');
  const query = String(search?.value || '').trim().toLowerCase();
  const selected = events.filter(event => !query || [event.name, ...(event.locations || []), ...(event.hazards || [])].join(' ').toLowerCase().includes(query));
  if (!selected.length) { const empty = document.createElement('p'); empty.textContent = 'No historical dossier matches this search.'; root.append(empty); return; }
  for (const event of selected) {
    const card = document.createElement('article'); card.className = 'coastal-history-library-card';
    const heading = document.createElement('h5'); heading.textContent = event.name || 'Historical coastal event'; card.append(heading);
    const period = document.createElement('p'); period.textContent = (event.start_at ? dayTime(Date.parse(event.start_at)) : 'Start unavailable') + ' · ' + (event.end_at ? dayTime(Date.parse(event.end_at)) : 'End unavailable'); card.append(period);
    const scope = document.createElement('p'); scope.textContent = 'Locations: ' + (event.locations || []).join(', ') + '. Hazards: ' + (event.hazards || []).join(', ') + '.'; card.append(scope);
    const metric = event.portland_observed_peak; if (metric) { const observed = document.createElement('p'); observed.textContent = 'Portland observed peak: ' + Number(metric.value_ft).toFixed(2) + ' ft MLLW at ' + dayTime(Date.parse(metric.valid_at)) + ' ET. This is a gauge observation, not a Saco beach depth.'; card.append(observed); }
    const roles = [...new Set((event.evidence || []).map(item => item.role).filter(Boolean))]; const evidence = document.createElement('small'); evidence.textContent = 'Evidence roles: ' + (roles.length ? roles.join(', ') : 'Unavailable') + '. ' + (event.capture_completeness || 'Completeness unavailable.'); card.append(evidence);
    const links = document.createElement('p'); links.className = 'coastal-history-links';
    for (const item of (event.evidence || []).slice(0, 3)) {
      if (!/^https:\/\//i.test(String(item?.url || ''))) continue;
      const link = document.createElement('a'); link.href = item.url; link.target = '_blank'; link.rel = 'noopener noreferrer'; link.textContent = (item.role || 'Source').replaceAll('_', ' ') + ' ↗'; links.append(link, ' ');
    }
    if (links.childElementCount) card.append(links);
    root.append(card);
  }
}

function renderUnifiedCoastalOutlook(outlook) {
  const laneRoot = $('coastalOutlookLanes');
  if (!laneRoot) return;
  laneRoot.replaceChildren();
  if (!outlook || !Array.isArray(outlook.lanes)) {
    const empty = document.createElement('p'); empty.textContent = 'Unified outlook unavailable; source lanes remain unknown.'; laneRoot.append(empty); return;
  }
  const basis = $('coastalOutlookBasis');
  if (basis) basis.textContent = (outlook.limitations || 'Native source times remain separate.') + ' No values are averaged or combined into a risk score.';
  for (const lane of outlook.lanes) {
    const card = document.createElement('article'); card.className = 'coastal-outlook-lane';
    const heading = document.createElement('h5'); heading.textContent = lane.label || 'Source lane';
    const status = document.createElement('span'); status.className = 'coastal-intel-source ' + (lane.status === 'available' ? 'available' : 'unavailable'); status.textContent = lane.status === 'available' ? 'Available' : 'Unavailable';
    heading.append(' ', status); card.append(heading);
    const limitation = document.createElement('p'); limitation.className = 'coastal-intel-note'; limitation.textContent = lane.limitation || 'Source limitation unavailable.'; card.append(limitation);
    const points = Array.isArray(lane.points) ? lane.points : [];
    if (!points.length) { const empty = document.createElement('p'); empty.textContent = 'No native timestamps in this lane; no timing is invented.'; card.append(empty); }
    else {
      const list = document.createElement('ul');
      for (const point of points.slice(0, 12)) {
        const item = document.createElement('li');
        const time = document.createElement('time'); time.dateTime = point.valid_at || ''; const stamp = Date.parse(point.valid_at || ''); time.textContent = Number.isFinite(stamp) ? dayTime(stamp) + ' ET' : 'Time unavailable';
        item.append(time, ' · ', String(point.value ?? 'Unavailable'), ' ', String(point.unit || '')); list.append(item);
      }
      card.append(list);
    }
    laneRoot.append(card);
  }
}

function renderCoastalWaveGuidance(forecast) {
  const details = $('coastalWaveGuidance');
  const root = $('coastalWaveGuidanceRows');
  if (!details || !root) return;
  const lanes = Array.isArray(forecast?.lanes) ? forecast.lanes : [];
  details.hidden = !lanes.length || forecast.status === 'stale';
  if (!lanes.length) return;
  root.replaceChildren();
  const basis = $('coastalWaveGuidanceBasis');
  if (basis) basis.textContent = `NWS GYX/70,49 status ${forecast.status || 'unknown'}, updated ${forecast.source?.updated_at ? dayTime(Date.parse(forecast.source.updated_at)) + ' ET' : 'at an unknown time'}. Native grid guidance is not a beach breaking-wave forecast; stale guidance is withheld and unsupported fields remain unavailable.`;
  for (const lane of lanes.slice(0, 4)) {
    const article = document.createElement('article');
    article.className = 'coastal-wave-guidance-lane';
    const heading = document.createElement('h5'); heading.textContent = lane.label || 'NWS wave field';
    const change = lane.endpoint_change;
    if (change) {
      const suffix = document.createElement('small');
      suffix.textContent = change.status === 'available' ? ` · endpoint change ${change.direction} across ${change.sample_count} native intervals` : change.status === 'insufficient_sample' ? ' · endpoint change unavailable: insufficient native intervals' : ' · endpoint change unavailable: direction is circular or native values are incomplete';
      heading.append(suffix);
    }
    article.append(heading);
    const list = document.createElement('ul');
    for (const point of (lane.points || []).slice(0, 12)) {
      const item = document.createElement('li');
      const value = lane.id === 'wave_height' && Number.isFinite(Number(point.value_ft)) ? `${Number(point.value_ft).toFixed(1)} ft` : `${Number(point.value).toFixed(1)} ${point.unit || ''}`.trim();
      item.textContent = `${dayTime(Date.parse(point.valid_at))}–${dayTime(Date.parse(point.valid_end))} ET · ${value}`;
      list.append(item);
    }
    article.append(list); root.append(article);
  }
}

function renderCoastalMapContext(mapContext) {
  const details = $('coastalMapContext');
  const root = $('coastalMapContextRows');
  if (!details || !root) return;
  const layers = Array.isArray(mapContext?.layers) ? mapContext.layers : [];
  details.hidden = !layers.length;
  if (!layers.length) return;
  root.replaceChildren();
  for (const layer of layers.slice(0, 8)) {
    const row = document.createElement('article'); row.className = 'coastal-map-context-row';
    const heading = document.createElement('h5'); heading.textContent = layer.name || layer.source_id || 'Map layer';
    const detail = document.createElement('p'); detail.textContent = `${layer.source_role || 'Role unavailable'} · ${layer.status || 'Status unavailable'} · ${layer.feature_count ?? '—'} features`;
    const note = document.createElement('small'); note.textContent = layer.display_semantics || 'Source semantics are unavailable.';
    row.append(heading, detail, note); root.append(row);
  }
  const basis = $('coastalMapContextBasis');
  if (basis) basis.textContent = mapContext.limitations || 'Optional layers preserve source roles and are not property-level hazard forecasts.';
}

function renderWaveIntelligence() {
  const root = $('coastalIntelligencePanel');
  if (!root) return;
  if (!root.dataset.initialized) {
    root.insertAdjacentHTML('beforeend', COASTAL_INTELLIGENCE_MARKUP);
    root.dataset.initialized = 'true';
  }
  const data = state.coastalIntelligence;
  const sourceRows = $('coastalIntelSources');
  const observation = data?.offshore_observation || {};
  const windows = Array.isArray(data?.forecast_windows) ? data.forecast_windows : [];
  const timeline = Array.isArray(data?.impact_timeline) ? data.impact_timeline : [];
  const locations = Array.isArray(data?.locations) ? data.locations : [];
  const geometrySegments = Array.isArray(data?.geometry_context?.segments) ? data.geometry_context.segments : [];
  root.hidden = false;
  if (!data) {
    $('coastalIntelStatus').textContent = state.coastalIntelligenceError ? 'Wave intelligence is temporarily unavailable. Missing data is not an all-clear.' : 'Wave intelligence is loading.';
    $('coastalIntelStatus').className = 'coastal-intel-status unavailable';
    return;
  }
  renderUnifiedCoastalOutlook(data.outlook);
  renderCoastalWaveGuidance(data.wave_forecast);
  renderCoastalMapContext(data.map_layers);
  renderRiverContext(data.river_context);
  renderHistoricalLibrary(state.historicalLibrary);
  $('coastalIntelStatus').textContent = 'Source-aware coastal context · observations, forecasts, and geographic explanations remain separate.';
  $('coastalIntelStatus').className = 'coastal-intel-status available';
  const values = {
    coastalIntelWaveHeight: coastalIntelNumber(observation.significant_wave_height_ft, 1, ' ft'),
    coastalIntelDominantPeriod: coastalIntelNumber(observation.dominant_period_sec, 1, ' s'),
    coastalIntelAveragePeriod: coastalIntelNumber(observation.average_period_sec, 1, ' s'),
    coastalIntelDirection: hasNumericValue(observation.incoming_direction_deg) ? windCompass(Number(observation.incoming_direction_deg)) + ' · ' + Math.round(Number(observation.incoming_direction_deg)) + '°' : 'Unavailable',
    coastalIntelEnergy: coastalIntelNumber(observation.relative_energy_proxy_kw_m, 1, ' kW/m'),
  };
  for (const [id, value] of Object.entries(values)) {
    const node = $(id);
    if (node) node.textContent = value;
  }
  const obsNote = $('coastalIntelObservationNote');
  if (obsNote) obsNote.textContent = observation.observed_at ? 'NDBC 44007 observed ' + dayTime(Date.parse(observation.observed_at)) + ' ET. ' + (observation.coverage || '') : observation.coverage || 'No recent offshore observation.';
  const windowRoot = $('coastalIntelWindows');
  if (windowRoot) {
    windowRoot.replaceChildren();
    for (const windowData of windows) {
      const card = document.createElement('article');
      card.className = 'coastal-intel-window';
      const title = document.createElement('h5');
      title.textContent = windowData.window === 'next_24h' ? 'Next 24 Hours' : 'Next 72 Hours';
      const peak = document.createElement('strong');
      peak.textContent = hasNumericValue(windowData.camp_ellis_total_water_peak_ft_mllw) ? Number(windowData.camp_ellis_total_water_peak_ft_mllw).toFixed(1) + ' ft MLLW' : 'Unavailable';
      const detail = document.createElement('p');
      detail.textContent = windowData.camp_ellis_peak_at ? 'Camp Ellis RR9 maximum near ' + dayTime(Date.parse(windowData.camp_ellis_peak_at)) + ' ET.' : 'No future Camp Ellis RR9 value in coverage.';
      const surf = document.createElement('p');
      surf.textContent = hasNumericValue(windowData.nws_coastal_york_surf_max_ft) ? 'Regional Coastal York surf guidance: about ' + Number(windowData.nws_coastal_york_surf_max_ft).toFixed(1) + ' ft; timing is not represented here.' : 'Regional surf guidance unavailable.';
      card.append(title, peak, detail, surf);
      windowRoot.append(card);
    }
  }
  const timelineRoot = $('coastalIntelTimeline');
  if (timelineRoot) {
    timelineRoot.replaceChildren();
    if (!timeline.length) {
      const empty = document.createElement('p'); empty.className = 'coastal-intel-empty';
      empty.textContent = 'No upcoming overlap of the available drivers was identified. This does not mean no risk; unavailable drivers remain unknown.';
      timelineRoot.append(empty);
    } else {
      for (const item of timeline.slice(0, 6)) {
        const card = document.createElement('article'); card.className = 'coastal-intel-timeline-item';
        const when = document.createElement('strong');
        when.textContent = item.start && item.end ? dayTime(Date.parse(item.start)) + '–' + dayTime(Date.parse(item.end)) + ' ET' : 'Timing unavailable';
        const note = document.createElement('p'); note.textContent = item.interpretation || 'Available drivers overlap.';
        const drivers = document.createElement('ul');
        for (const driver of item.drivers || []) { const li = document.createElement('li'); li.textContent = driver.label + ': ' + driver.value; drivers.append(li); }
        const basis = document.createElement('small'); basis.textContent = item.basis || 'Official source context; not a composite risk score.';
        card.append(when, note, drivers, basis); timelineRoot.append(card);
      }
    }
  }
  if (sourceRows) {
    sourceRows.replaceChildren();
    for (const source of data.sources || []) {
      const row = document.createElement('div'); row.className = 'coastal-intel-source-row';
      const name = document.createElement('span'); name.textContent = source.name || 'Source';
      row.append(name, coastalIntelSourceBadge(source)); sourceRows.append(row);
    }
  }
  const select = $('coastalIntelLocationSelect'), profile = $('coastalIntelLocationProfile');
  if (select && profile && locations.length && !select.options.length) {
    for (const location of locations) { const option = document.createElement('option'); option.value = location.id; option.textContent = location.name; select.append(option); }
  }
  const showLocation = () => {
    const location = locations.find(item => item.id === select?.value) || locations[0];
    if (!location || !profile) return;
    profile.replaceChildren();
    const heading = document.createElement('h5'); heading.textContent = location.name; profile.append(heading);
    for (const text of [location.setting, location.orientation, location.exposure_context, location.qualifier]) { const p = document.createElement('p'); p.textContent = text; profile.append(p); }
    const geometry = geometrySegments.find(item => { const segment = String(item.name || '').toLowerCase(); const profileName = String(location.name || '').toLowerCase(); return profileName === segment || profileName.startsWith(segment + ' '); });
    if (geometry) { const p = document.createElement('p'); p.textContent = `MGS surveyed ${geometry.name} segment: approximate endpoint bearing ${geometry.bearing_deg}°; survey year ${geometry.survey_year || 'unknown'}. Geometry is historical context only, not a shoreline normal or exposure estimate.`; profile.append(p); }
    else { const p = document.createElement('p'); p.textContent = 'No matching surveyed segment is included in this compact geometry subset; no local orientation or exposure value is inferred.'; profile.append(p); }
  };
  if (select && !select.dataset.bound) { select.addEventListener('change', showLocation); select.dataset.bound = 'true'; }
  showLocation();
  const comparison = $('coastalIntelComparison');
  if (comparison) comparison.textContent = data.comparison?.hampton_vs_saco_bay || 'Nearby beaches can respond differently to the same storm; no quantitative beach comparison is available.';
  const methodology = $('coastalIntelMethodology');
  if (methodology) methodology.textContent = data.methodology?.energy || 'Wave-energy interpretation is unavailable.';
}

async function loadCoastalIntelligence() {
  try {
    const data = await getGeneratedJSON('data/coastal-intelligence.json', 12000);
    if (data?.schema_version !== 1 || !Array.isArray(data?.locations) || !data?.methodology) throw Error('Invalid coastal-intelligence snapshot');
    state.coastalIntelligence = data;
    state.coastalIntelligenceError = null;
  } catch (error) {
    state.coastalIntelligenceError = String(error?.message || error);
  }
  try {
    const history = await getGeneratedJSON('data/coastal-history.json', 12000);
    state.historicalLibrary = history?.historical_library || null;
    state.historicalLibraryError = null;
  } catch (error) {
    state.historicalLibraryError = String(error?.message || error);
  }
  renderWaveIntelligence();
  const search = $('coastalHistoryLibrarySearch');
  if (search && !search.dataset.bound) { search.addEventListener('input', () => renderHistoricalLibrary(state.historicalLibrary)); search.dataset.bound = 'true'; }
}
