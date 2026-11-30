'use strict';

const CAMP_ELLIS_MAX_AGE = 4 * 60 * 60000;

function campEllisValue(value) {
  return hasNumericValue(value) && Number(value) >= -20 && Number(value) <= 40 ? Number(value) : null;
}

function campEllisFresh(data) {
  const generated = Date.parse(data?.generated_at || '');
  return Number.isFinite(generated) && generated <= now() + 10 * 60000 && now() - generated <= CAMP_ELLIS_MAX_AGE;
}

function renderCampEllisForecast() {
  const panel = $('campEllisPanel');
  const badge = $('campEllisStatus');
  const stateText = $('campEllisForecastState');
  const peak = $('campEllisPeak');
  const peakTime = $('campEllisPeakTime');
  const series = Array.isArray(state.campEllis?.series) ? state.campEllis.series : [];
  const available = campEllisFresh(state.campEllis) && state.campEllis?.source_status?.status === 'available' && series.length;
  if (panel) panel.hidden = false;
  if (available) {
    const summary = state.campEllis.summary || {};
    const peakFt = campEllisValue(summary.peak_ft_mllw);
    const peakAt = Date.parse(summary.peak_at || '');
    if (peak) peak.innerHTML = peakFt === null ? '--' : peakFt.toFixed(1) + '<em> ft MLLW</em>';
    if (peakTime) peakTime.textContent = Number.isFinite(peakAt) ? 'Peak: ' + dayTime(peakAt) + ' ET' : 'Peak time unavailable';
    if (stateText) stateText.textContent = 'Official NWS point forecast · issued ' + (state.campEllis.source?.issued_at ? dayTime(Date.parse(state.campEllis.source.issued_at)) + ' ET' : 'time unavailable') + '. This is a forecast, not a local observation.';
    if (badge) { badge.textContent = 'Official Forecast'; badge.className = 'badge ok'; }
  } else {
    if (peak) peak.innerHTML = '--<em> ft</em>';
    if (peakTime) peakTime.textContent = 'Forecast value unavailable';
    const detail = state.campEllis?.source_status?.detail || state.campEllisError || 'NWS Camp Ellis forecast has not been received.';
    if (stateText) stateText.textContent = 'Unavailable: ' + detail + ' Missing data is not an all-clear.';
    if (badge) { badge.textContent = 'Unavailable'; badge.className = 'badge fail'; }
  }
}

async function loadCampEllisForecast() {
  try {
    const data = await getGeneratedJSON('data/wave-runup.json', 12000);
    if (data?.schema_version !== 1 || !data?.source_status || !Array.isArray(data?.series)) throw Error('Invalid Camp Ellis forecast snapshot');
    state.campEllis = data;
    state.campEllisError = campEllisFresh(data) ? null : 'NWS Camp Ellis forecast snapshot is older than four hours.';
  } catch (err) {
    state.campEllisError = String(err?.message || err);
  }
  renderCampEllisForecast();
}
