// Bounded NOTIFY-003 qualification contract. Dispatch callers must still apply
// the existing preference, authentication, rate-limit and delivery controls.
const ALLOWED_SOURCE_ROLES = new Set([
  'official_alert',
  'observation',
  'official_forecast',
  'qualified_model_prediction',
]);
const DISALLOWED_MATURITY = new Set([
  'raw_source_data',
  'structurally_validated',
  'synthetic_numerical_benchmark',
  'hypothetical_research_scenario',
  'actual_site_research_simulation',
  'calibrated_model',
]);

export function normalizeNotificationMetadata(input = {}) {
  const metadata = {
    locationId: typeof input.locationId === 'string' ? input.locationId.trim() : '',
    sourceRole: typeof input.sourceRole === 'string' ? input.sourceRole.trim() : '',
    sourceId: typeof input.sourceId === 'string' ? input.sourceId.trim() : '',
    sourceTime: typeof input.sourceTime === 'string' ? input.sourceTime : null,
    validFrom: typeof input.validFrom === 'string' ? input.validFrom : null,
    validTo: typeof input.validTo === 'string' ? input.validTo : null,
    freshness: typeof input.freshness === 'string' ? input.freshness : 'unknown',
    maturity: typeof input.maturity === 'string' ? input.maturity : 'unknown',
  };
  return metadata.locationId && metadata.sourceRole && metadata.sourceId && metadata.sourceTime ? metadata : null;
}

export function notificationEligibility(input, { allowedLocations = [], now = Date.now(), maxAgeMinutes = 20 } = {}) {
  const metadata = normalizeNotificationMetadata(input);
  if (!metadata) return { eligible: false, reason: 'missing_required_metadata' };
  if (allowedLocations.length && !allowedLocations.includes(metadata.locationId)) return { eligible: false, reason: 'location_not_qualified' };
  if (!ALLOWED_SOURCE_ROLES.has(metadata.sourceRole)) return { eligible: false, reason: 'source_role_not_eligible' };
  if (DISALLOWED_MATURITY.has(metadata.maturity) || metadata.maturity === 'unknown') return { eligible: false, reason: 'maturity_not_eligible' };
  if (!['fresh', 'current'].includes(metadata.freshness)) return { eligible: false, reason: 'freshness_not_eligible' };
  const sourceTime = Date.parse(metadata.sourceTime);
  if (!Number.isFinite(sourceTime)) return { eligible: false, reason: 'source_time_malformed' };
  const ageMinutes = (now - sourceTime) / 60000;
  if (ageMinutes < 0 || ageMinutes > maxAgeMinutes) return { eligible: false, reason: 'source_time_stale_or_future' };
  const validFrom = metadata.validFrom === null ? null : Date.parse(metadata.validFrom);
  const validTo = metadata.validTo === null ? null : Date.parse(metadata.validTo);
  if (metadata.validFrom !== null && !Number.isFinite(validFrom)) return { eligible: false, reason: 'valid_from_malformed' };
  if (metadata.validTo !== null && !Number.isFinite(validTo)) return { eligible: false, reason: 'valid_to_malformed' };
  if (Number.isFinite(validFrom) && now < validFrom) return { eligible: false, reason: 'validity_window_not_started' };
  if (Number.isFinite(validTo) && now > validTo) return { eligible: false, reason: 'validity_window_expired' };
  return { eligible: true, metadata, ageMinutes };
}

export function withNotificationMetadata(payload, metadata) {
  const normalized = normalizeNotificationMetadata(metadata);
  if (!normalized) throw new TypeError('notification metadata is incomplete');
  return { ...payload, notificationMetadata: normalized };
}

// Shared adapter for source readings. Evaluation callers must use this gate;
// metadata on a reading is not an eligibility decision by itself.
export function measurementEligibility(reading, { now = Date.now(), maxAgeMinutes = 20, allowedLocations = [] } = {}) {
  return notificationEligibility({
    locationId: reading?.locationId,
    sourceRole: reading?.sourceRole,
    sourceId: reading?.sourceId,
    sourceTime: reading?.sourceTime || reading?.time,
    validFrom: reading?.validFrom || reading?.time,
    validTo: reading?.validTo || null,
    freshness: reading?.freshness,
    maturity: reading?.maturity,
  }, { now, maxAgeMinutes, allowedLocations });
}
