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

function renderWaveIntelligence() {
  const root = $('coastalIntelligencePanel');
  if (!root) return;
  const data = state.coastalIntelligence;
  const sourceRows = $('coastalIntelSources');
  const observation = data?.offshore_observation || {};
  const windows = Array.isArray(data?.forecast_windows) ? data.forecast_windows : [];
  const timeline = Array.isArray(data?.impact_timeline) ? data.impact_timeline : [];
  const locations = Array.isArray(data?.locations) ? data.locations : [];
  root.hidden = false;
  if (!data) {
    $('coastalIntelStatus').textContent = state.coastalIntelligenceError ? 'Wave intelligence is temporarily unavailable. Missing data is not an all-clear.' : 'Wave intelligence is loading.';
    $('coastalIntelStatus').className = 'coastal-intel-status unavailable';
    return;
  }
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
  renderWaveIntelligence();
}
