const PRODUCT = 'coastal-intelligence-platform';
const STORAGE = 'cip:verified-publication:v1';
const PREFERENCES = 'cip:notification-preferences:v1';
const MANIFEST = './data/publication-manifest.json';
const state = { publication: null, datasets: {}, failures: {}, regions: [], selected: null };
const $ = id => document.getElementById(id);
const safeJson = value => { try { return JSON.parse(value); } catch (_) { return null; } };
async function digest(text) { const bytes = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text)); return [...new Uint8Array(bytes)].map(v => v.toString(16).padStart(2, '0')).join(''); }
function setStatus(text, kind = '') { const el = $('integrityStatus'); el.textContent = text; el.className = 'status-pill ' + kind; }
async function loadPublication() {
  const response = await fetch(MANIFEST, { cache: 'no-store' });
  if (!response.ok) throw Error('Publication manifest HTTP ' + response.status);
  const manifest = await response.json();
  if (manifest.protocol !== 'immutable-local-v1' || !manifest.publication_id || manifest.product_id !== PRODUCT) throw Error('Unsupported publication manifest');
  const entries = Object.entries(manifest.datasets || {});
  const results = await Promise.allSettled(entries.map(async ([path, meta]) => {
    const raw = await (await fetch('./' + path, { cache: 'no-store' })).text();
    if (raw.length > Number(meta.max_bytes || 262144)) throw Error('Dataset exceeds byte cap');
    if (await digest(raw) !== meta.sha256) throw Error('SHA-256 mismatch');
    const document = safeJson(raw); if (!document || typeof document !== 'object') throw Error('Malformed JSON');
    return [path, document];
  }));
  results.forEach((result, index) => { const path = entries[index][0]; if (result.status === 'fulfilled') state.datasets[path] = result.value[1]; else state.failures[path] = result.reason?.message || 'Unavailable'; });
  if (!state.datasets['data/regions/v1.json']) throw Error('Region registry failed integrity validation');
  state.publication = manifest;
  try { localStorage.setItem(STORAGE, JSON.stringify({ manifest, datasets: state.datasets })); } catch (_) {}
}
function restoreLastKnownGood() { try { const cached = safeJson(localStorage.getItem(STORAGE)); if (cached?.datasets?.['data/regions/v1.json']) { state.publication = cached.manifest; state.datasets = cached.datasets; return true; } } catch (_) {} return false; }
function numeric(value) { return value !== null && value !== undefined && value !== '' && Number.isFinite(Number(value)); }
function format(value, unit = '') { return numeric(value) ? Number(value).toFixed(unit === ' ft MLLW' ? 2 : 1) + unit : 'Unavailable'; }
function regionById(id) { return state.regions.find(region => region.id === id) || state.regions[0]; }
function currentObservation(dataset, station) { const rows = dataset?.observations || []; return rows.filter(row => Number.isFinite(Number(row.v))).sort((a, b) => Date.parse(a.observed_at) - Date.parse(b.observed_at)).at(-1) || null; }
function renderRegion() {
  const region = regionById(state.selected); if (!region) return; state.selected = region.id;
  const snapshot = state.datasets['data/regions/' + region.id + '.json'];
  const water = currentObservation(snapshot?.water_level, region.water_level.station);
  const wave = snapshot?.wave || {};
  $('regionSelect').value = region.id;
  $('regionMeta').textContent = region.display_name + ' · ' + region.water_level.name + ' gauge · ' + (snapshot?.retrieved_at ? 'retrieved ' + new Date(snapshot.retrieved_at).toLocaleString() : 'source unavailable');
  $('waterValue').textContent = format(water?.v, ' ft MLLW'); $('waterMeta').textContent = water ? 'NOAA CO-OPS ' + region.water_level.station + ' · observed ' + water.t : 'NOAA CO-OPS ' + region.water_level.station + ' · unavailable';
  $('waveValue').textContent = format(wave.significant_wave_height_ft, ' ft'); $('waveMeta').textContent = wave.observed_at ? 'NOAA NDBC ' + region.marine.station + ' · observed ' + wave.observed_at : 'NOAA NDBC ' + region.marine.station + ' · unavailable';
  $('directionValue').textContent = numeric(wave.direction_deg) ? Math.round(wave.direction_deg) + '°' : 'Unavailable'; $('directionMeta').textContent = wave.direction_role || 'Native direction only; no shoreline transformation';
  $('comparison').innerHTML = state.regions.map(item => { const s = state.datasets['data/regions/' + item.id + '.json']; const o = currentObservation(s?.water_level, item.water_level.station); return '<div class="comparison-item"><strong>' + item.display_name + '</strong><br><small>' + (o ? format(o.v, ' ft MLLW') + ' at ' + o.t : 'Water observation unavailable') + ' · ' + item.water_level.name + ' · ' + item.water_level.datum + '</small></div>'; }).join('');
  renderHistory(region, snapshot); renderWave(state.datasets['data/wave-intelligence.json'] || wave); renderSources(region, snapshot);
}
function renderHistory(region, snapshot) { const observations = (snapshot?.water_level?.observations || []).filter(row => numeric(row?.v)); const values = observations.map(row => Number(row.v)); const min = Math.min(...values); const max = Math.max(...values); $('historyStatus').textContent = observations.length ? observations.length + ' observations' : 'Unavailable'; $('historyStatus').className = 'badge ' + (observations.length ? 'ok' : 'unavailable'); $('historySummary').textContent = observations.length ? 'NOAA CO-OPS ' + region.water_level.station + ' · ' + observations.length + ' six-minute observations · range ' + min.toFixed(2) + '–' + max.toFixed(2) + ' ft MLLW' : 'NOAA CO-OPS ' + region.water_level.station + ' observations unavailable'; const span = max - min || 1; $('historyChart').innerHTML = observations.slice(-120).map(row => '<div class="history-bar" tabindex="0" style="height:' + (12 + ((Number(row.v) - min) / span) * 88) + '%"><span>' + row.t + ' · ' + Number(row.v).toFixed(2) + ' ft MLLW</span></div>').join(''); }
function renderWave(wave) { const lanes = Array.isArray(wave.lanes) ? wave.lanes : []; $('waveStatus').textContent = wave.status || 'Unavailable'; $('waveStatus').className = 'badge ' + (wave.status === 'available' ? 'ok' : 'degraded'); $('waveLanes').innerHTML = lanes.length ? lanes.map(lane => { const point = lane.points?.at(0); const value = point?.value; const unit = point?.unit === 'm' ? ' m' : point?.unit === 's' ? ' s' : '°'; const width = Math.min(100, Math.max(4, Number(value) * (lane.id.includes('direction') ? .28 : 12))); return '<div class="lane"><div><strong>' + lane.label + '</strong><br><small>' + (point?.valid_at || 'valid time unavailable') + '</small></div><div class="bar" aria-hidden="true"><i style="width:' + width + '%"></i></div><strong>' + (Number.isFinite(Number(value)) ? Number(value).toFixed(1) + unit : 'Unavailable') + '</strong></div>'; }).join('') : '<p class="muted">' + (wave.reason || 'No native wave lanes were published.') + '</p>'; }
function renderSources(region, snapshot) { const sources = [region.water_level.source, region.marine.source, 'National Weather Service']; const sourceFailures = state.regions.filter(item => state.datasets['data/regions/' + item.id + '.json']?.wave?.status === 'unavailable').length; $('sourceRegister').innerHTML = sources.map(name => '<div class="source-item"><strong>' + name + '</strong><small>' + (name === 'NOAA CO-OPS' ? 'Station ' + region.water_level.station + ' · ' + region.water_level.datum : name === 'NOAA NDBC' ? 'Station ' + region.marine.station + ' · offshore observation' : 'Wave guidance is shown only when captured and integrity-checked') + '</small></div>').join('') + '<div class="source-item"><strong>Publication ' + (state.publication?.publication_id || 'unavailable') + '</strong><small>' + (Object.keys(state.failures).length + sourceFailures) + ' independently failed source dataset(s); ' + Object.keys(state.datasets).length + ' verified dataset(s)</small></div>'; }
function loadPreferences() { const p = safeJson(localStorage.getItem(PREFERENCES)) || { enabled: false, cameraFreshness: true, quietStart: '22:00', quietEnd: '07:00' }; $('notifyEnabled').checked = p.enabled; $('cameraFreshness').checked = p.cameraFreshness; $('quietStart').value = p.quietStart; $('quietEnd').value = p.quietEnd; ['notifyEnabled','cameraFreshness','quietStart','quietEnd'].forEach(id => $(id).addEventListener('change', () => { localStorage.setItem(PREFERENCES, JSON.stringify({ enabled: $('notifyEnabled').checked, cameraFreshness: $('cameraFreshness').checked, quietStart: $('quietStart').value, quietEnd: $('quietEnd').value })); })); }
async function main() { try { await loadPublication(); setStatus(Object.keys(state.failures).length ? 'Degraded · verified partial' : 'Verified publication', Object.keys(state.failures).length ? 'degraded' : 'ok'); } catch (error) { if (!restoreLastKnownGood()) { setStatus('Unavailable', 'unavailable'); $('publicationValue').textContent = 'Unavailable'; $('publicationMeta').textContent = error.message; return; } setStatus('Last known good', 'degraded'); } const registry = state.datasets['data/regions/v1.json']; state.regions = registry.regions || []; state.selected = registry.default_region_id; $('regionSelect').innerHTML = state.regions.map(r => '<option value="' + r.id + '">' + r.display_name + '</option>').join(''); $('regionSelect').addEventListener('change', event => { state.selected = event.target.value; renderRegion(); }); $('publicationValue').textContent = state.publication?.publication_id || 'Unavailable'; $('publicationMeta').textContent = 'Immutable local bundle · ' + Object.keys(state.datasets).length + ' verified dataset(s)'; loadPreferences(); renderRegion(); }
main();
