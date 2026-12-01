'use strict';

const CAMP_ELLIS_MAX_AGE = 4 * 60 * 60000;

function campEllisValue(value) {
  return hasNumericValue(value) && Number(value) >= -20 && Number(value) <= 40 ? Number(value) : null;
}

function campEllisFresh(data) {
  const generated = Date.parse(data?.generated_at || '');
  return Number.isFinite(generated) && generated <= now() + 10 * 60000 && now() - generated <= CAMP_ELLIS_MAX_AGE;
}

function campEllisFutureSeries(at = now()) {
  return (Array.isArray(state.campEllis?.series) ? state.campEllis.series : [])
    .map(point => ({t: Date.parse(point?.time || ''), v: campEllisValue(point?.total_water_ft_mllw)}))
    .filter(point => Number.isFinite(point.t) && point.v !== null)
    .sort((a, b) => a.t - b.t);
}

function campEllisPeakInHours(hours, at = now()) {
  const points = campEllisFutureSeries(at).filter(point => point.t > at - 10 * 60000 && point.t <= at + hours * 3600000);
  return points.length ? points.reduce((peak, point) => point.v > peak.v ? point : peak) : null;
}

function renderCampEllisChart(points, at) {
  const svg = $('campEllisChart');
  if (!svg) return;
  svg.replaceChildren();
  if (!points.length) {
    const text = document.createElementNS('http://www.w3.org/2000/svg', 'text');
    text.setAttribute('x', '460'); text.setAttribute('y', '115'); text.setAttribute('text-anchor', 'middle');
    text.textContent = 'No usable Camp Ellis forecast hours are available.'; svg.append(text); return;
  }
  const NS = 'http://www.w3.org/2000/svg', W = 920, H = 230, pad = {l: 42, r: 16, t: 22, b: 34};
  const minT = Math.min(...points.map(p => p.t)), maxT = Math.max(...points.map(p => p.t));
  const minV = Math.min(...points.map(p => p.v), 0), maxV = Math.max(...points.map(p => p.v));
  const yMin = Math.floor(minV - 0.5), yMax = Math.ceil(maxV + 0.5);
  const x = t => pad.l + ((t - minT) / Math.max(1, maxT - minT)) * (W - pad.l - pad.r);
  const y = v => H - pad.b - ((v - yMin) / Math.max(1, yMax - yMin)) * (H - pad.t - pad.b);
  const el = (tag, attrs, text) => { const node = document.createElementNS(NS, tag); for (const [key, value] of Object.entries(attrs || {})) node.setAttribute(key, value); if (text !== undefined) node.textContent = text; svg.append(node); return node; };
  [yMin, Math.round((yMin + yMax) / 2), yMax].forEach(value => { el('line', {x1: pad.l, x2: W - pad.r, y1: y(value), y2: y(value), class: 'camp-gridline'}); el('text', {x: pad.l - 7, y: y(value) + 4, 'text-anchor': 'end'}, value + ' ft'); });
  const elapsed = points.filter(p => p.t <= at + 10 * 60000), upcoming = points.filter(p => p.t > at + 10 * 60000);
  const path = subset => subset.length < 2 ? '' : subset.map((p, i) => (i ? 'L' : 'M') + x(p.t).toFixed(1) + ' ' + y(p.v).toFixed(1)).join(' ');
  if (elapsed.length > 1) el('path', {d: path(elapsed), class: 'camp-line elapsed'});
  if (upcoming.length > 1) { const bridge = elapsed.at(-1); el('path', {d: path(bridge ? [bridge, ...upcoming] : upcoming), class: 'camp-line upcoming'}); }
  const nowX = Math.max(pad.l, Math.min(W - pad.r, x(at))); el('line', {x1: nowX, x2: nowX, y1: pad.t, y2: H - pad.b, class: 'camp-now'}); el('text', {x: nowX + 5, y: pad.t + 10, class: 'camp-now-label'}, 'Now');
  points.forEach(point => el('circle', {cx: x(point.t), cy: y(point.v), r: 3.5, class: point.t > at + 10 * 60000 ? 'camp-point upcoming' : 'camp-point elapsed'}));
  el('text', {x: pad.l, y: H - 8}, 'Elapsed'); el('text', {x: W - pad.r, y: H - 8, 'text-anchor': 'end'}, 'Upcoming · ' + dayTime(maxT) + ' ET');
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
    const at = now(), next24 = campEllisPeakInHours(24, at), next72 = campEllisPeakInHours(72, at);
    const peakFt = next72?.v ?? null, peakAt = next72?.t ?? NaN;
    const next24Node = $('campEllisNext24'), next24Time = $('campEllisNext24Time');
    if (peak) peak.innerHTML = peakFt === null ? '--' : peakFt.toFixed(1) + '<em> ft MLLW</em>';
    if (peakTime) peakTime.textContent = Number.isFinite(peakAt) ? 'Next peak: ' + dayTime(peakAt) + ' ET' : 'No future peak in coverage';
    if (next24Node) next24Node.innerHTML = next24 ? next24.v.toFixed(1) + '<em> ft MLLW</em>' : '--<em> ft MLLW</em>';
    if (next24Time) next24Time.textContent = next24 ? 'Maximum near ' + dayTime(next24.t) + ' ET' : 'No future 24-hour value';
    if (stateText) stateText.textContent = 'NWS Gray forecast · not a local observation';
    const freshness = $('campEllisFreshness'); if (freshness) freshness.textContent = ' Issued ' + (state.campEllis.source?.issued_at ? dayTime(Date.parse(state.campEllis.source.issued_at)) + ' ET' : 'time unavailable') + ' · checked ' + dayTime(Date.parse(state.campEllis.generated_at)) + ' ET';
    if (badge) { badge.textContent = 'Official Forecast'; badge.className = 'badge official'; }
    const points = campEllisFutureSeries(at); renderCampEllisChart(points, at);
    const note = $('campEllisChartNote'); if (note) note.textContent = points.some(point => point.t > at + 10 * 60000) ? 'Orange shows upcoming forecast hours; gray shows elapsed hours from the same issued forecast. This is total water level, not a measured beach wave height.' : 'The current forecast has no future hours available. Missing data is not an all-clear.';
  } else {
    if (peak) peak.innerHTML = '--<em> ft</em>';
    if (peakTime) peakTime.textContent = 'Forecast value unavailable';
    const detail = state.campEllis?.source_status?.detail || state.campEllisError || 'NWS Camp Ellis forecast has not been received.';
    if (stateText) stateText.textContent = 'Unavailable: ' + detail + ' Missing data is not an all-clear.';
    if (badge) { badge.textContent = 'Unavailable'; badge.className = 'badge fail'; }
    renderCampEllisChart([], now());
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
