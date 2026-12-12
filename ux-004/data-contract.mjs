/**
 * UX-004 integration helpers.
 *
 * These functions intentionally stay independent of the view layer so the
 * operational, geographic and historical assignments can later plug into the
 * same shell without changing hazard semantics.
 */

export const PORTLAND_THRESHOLDS = Object.freeze({ minor: 12, moderate: 13, major: 14 });

export function isFiniteNumber(value) {
  return value !== null && value !== undefined && value !== '' && Number.isFinite(Number(value));
}

export function sourceState({ status, retrievedAt, now = Date.now(), maxAgeHours = 6 } = {}) {
  if (status === 'missing' || status === 'unavailable' || status === 'malformed') return status;
  if (!retrievedAt || !Number.isFinite(Date.parse(retrievedAt))) return 'not_checked';
  return now - Date.parse(retrievedAt) > maxAgeHours * 60 * 60 * 1000 ? 'stale' : 'available';
}

export function thresholdScope(stationId, datum) {
  return String(stationId) === '8418150' && String(datum).toUpperCase() === 'MLLW'
    ? PORTLAND_THRESHOLDS
    : null;
}

export function classifyEpisode(episode, thresholds = PORTLAND_THRESHOLDS) {
  const category = episode?.severity || 'unknown';
  const peak = Number(episode?.peak_ft_mllw);
  const maximumSeverity = Number.isFinite(peak)
    ? Object.entries(thresholds).reverse().find(([, value]) => peak >= value)?.[0] || 'below threshold'
    : 'unknown';
  return { category, maximumSeverity, categoryIsMaximum: category === maximumSeverity };
}

export function separateSeries({ water = [], waves = [] } = {}) {
  return {
    water: water.map(row => ({ ...row, variable: 'water_level', unit: row.unit || 'ft', datum: row.datum || 'MLLW' })),
    waves: waves.map(row => ({ ...row, variable: 'wave_height', unit: row.unit || 'm', datum: 'not_applicable' })),
  };
}

export function contiguousSegments(rows = [], valueKey = 'value') {
  const segments = [];
  let current = [];
  rows.forEach(row => {
    if (isFiniteNumber(row?.[valueKey])) current.push(row);
    else if (current.length) { segments.push(current); current = []; }
  });
  if (current.length) segments.push(current);
  return segments;
}

export function featureStatus({ available = false, stale = false, malformed = false } = {}) {
  if (malformed) return { label: 'Malformed', state: 'malformed' };
  if (!available) return { label: 'Unavailable', state: 'missing' };
  if (stale) return { label: 'Stale', state: 'stale' };
  return { label: 'Available', state: 'available' };
}

export function normalizeHistoricalEvents(catalog = {}) {
  const byEvent = new Map();
  (catalog.episodes || []).forEach(episode => {
    const existing = byEvent.get(episode.event_id) || {
      id: episode.event_id,
      name: episode.event_name,
      episodes: [],
      maximumPeak: null,
    };
    existing.episodes.push(episode);
    if (!existing.maximumPeak || Number(episode.peak_ft_mllw) > Number(existing.maximumPeak.peak_ft_mllw)) existing.maximumPeak = episode;
    byEvent.set(episode.event_id, existing);
  });
  return [...byEvent.values()].map(event => ({
    ...event,
    maxSeverity: classifyEpisode(event.maximumPeak).maximumSeverity,
  }));
}

export function integrationContract() {
  return {
    location: { key: 'public coarse location', required: ['id', 'display_name', 'reference', 'observations', 'limitations'] },
    operational: { key: 'source-aware operational snapshot', required: ['status', 'retrieved_at', 'water_level', 'alerts', 'limitations'] },
    geographic: { key: 'qualified vector layers', required: ['status', 'features', 'source', 'vintage', 'semantics'] },
    historical: { key: 'event evidence catalog', required: ['event_id', 'category', 'maximum_observed', 'coverage', 'gaps', 'provenance'] },
  };
}
