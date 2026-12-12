export const DEFAULT_PREFERENCES = Object.freeze({
  enabled: false,
  quietStart: '22:00',
  quietEnd: '07:00',
  sound: true,
  categories: Object.freeze({ waterLevel: true, waves: true, cameras: false }),
  cameraFreshness: true,
});

export const NOTIFICATION_CATEGORIES = Object.freeze([
  'official_alert',
  'water_observed',
  'water_forecast',
]);

export const NOTIFICATION_SEVERITIES = Object.freeze(['minor', 'moderate', 'major']);

export const DEFAULT_NOTIFICATION_PREFERENCES = Object.freeze({
  enabled: false,
  locations: Object.freeze(['ferry-beach-saco']),
  categories: Object.freeze(['official_alert', 'water_observed']),
  minimumSeverity: 'moderate',
  leadTimesMinutes: Object.freeze([60, 1440]),
  quietHours: Object.freeze({ enabled: true, start: '22:00', end: '07:00', timezone: 'America/New_York' }),
  criticalHazardsOverrideQuietHours: false,
  sound: true,
});

const TIME = /^([01]\d|2[0-3]):([0-5]\d)$/;

export function normalizePreferences(raw = {}) {
  const value = raw && typeof raw === 'object' ? raw : {};
  const categories = value.categories && typeof value.categories === 'object' ? value.categories : {};
  return {
    enabled: value.enabled === true,
    quietStart: TIME.test(value.quietStart) ? value.quietStart : DEFAULT_PREFERENCES.quietStart,
    quietEnd: TIME.test(value.quietEnd) ? value.quietEnd : DEFAULT_PREFERENCES.quietEnd,
    sound: value.sound !== false,
    categories: {
      waterLevel: categories.waterLevel !== false,
      waves: categories.waves !== false,
      cameras: categories.cameras === true,
    },
    cameraFreshness: value.cameraFreshness !== false,
  };
}

function validTimezone(value) {
  if (typeof value !== 'string' || !value.trim()) return false;
  try { new Intl.DateTimeFormat('en-US', { timeZone: value }).format(); return true; } catch { return false; }
}

export function normalizeNotificationPreferences(raw = {}, allowedLocations = DEFAULT_NOTIFICATION_PREFERENCES.locations) {
  const value = raw && typeof raw === 'object' ? raw : {};
  const allowed = Array.isArray(allowedLocations) && allowedLocations.length ? allowedLocations.map(String) : [...DEFAULT_NOTIFICATION_PREFERENCES.locations];
  const locations = Array.isArray(value.locations) ? value.locations.map(String).filter(id => allowed.includes(id)) : [];
  const categories = Array.isArray(value.categories) ? value.categories.filter(category => NOTIFICATION_CATEGORIES.includes(category)) : [];
  const leadTimes = Array.isArray(value.leadTimesMinutes) ? value.leadTimesMinutes.map(Number).filter(minutes => Number.isInteger(minutes) && [60, 360, 1440].includes(minutes)) : [];
  const quiet = value.quietHours && typeof value.quietHours === 'object' ? value.quietHours : {};
  return {
    enabled: value.enabled === true,
    locations: [...new Set(locations.length ? locations : [allowed[0]])],
    categories: [...new Set(categories.length ? categories : [...DEFAULT_NOTIFICATION_PREFERENCES.categories])],
    minimumSeverity: NOTIFICATION_SEVERITIES.includes(value.minimumSeverity) ? value.minimumSeverity : DEFAULT_NOTIFICATION_PREFERENCES.minimumSeverity,
    leadTimesMinutes: [...new Set(leadTimes.length ? leadTimes : [...DEFAULT_NOTIFICATION_PREFERENCES.leadTimesMinutes])].sort((a, b) => a - b),
    quietHours: {
      enabled: quiet.enabled !== false,
      start: TIME.test(quiet.start) ? quiet.start : DEFAULT_NOTIFICATION_PREFERENCES.quietHours.start,
      end: TIME.test(quiet.end) ? quiet.end : DEFAULT_NOTIFICATION_PREFERENCES.quietHours.end,
      timezone: validTimezone(quiet.timezone) ? quiet.timezone : DEFAULT_NOTIFICATION_PREFERENCES.quietHours.timezone,
    },
    criticalHazardsOverrideQuietHours: value.criticalHazardsOverrideQuietHours === true,
    sound: value.sound !== false,
  };
}

export function permissionState({ permission = 'default', hasServiceWorker = false, secureContext = true } = {}) {
  if (!secureContext) return { state: 'unsupported', detail: 'Notifications require a secure context.' };
  if (!hasServiceWorker) return { state: 'unsupported', detail: 'This browser cannot register the notification service worker.' };
  if (permission === 'granted') return { state: 'granted', detail: 'Browser permission is granted.' };
  if (permission === 'denied') return { state: 'denied', detail: 'Notifications are blocked in browser or operating-system settings.' };
  return { state: 'not_requested', detail: 'Permission has not been requested.' };
}

export function safeDeepLink(value, base = 'https://example.invalid/sacocast/') {
  try {
    const origin = new URL(base).origin;
    const root = new URL(base);
    const candidate = new URL(typeof value === 'string' && value ? value : root.href, root);
    if (candidate.origin !== origin || !candidate.pathname.startsWith(root.pathname)) return null;
    if (candidate.protocol !== 'https:' && candidate.protocol !== 'http:') return null;
    return candidate;
  } catch { return null; }
}

export function notificationEventStatus(event, allowedLocations = DEFAULT_NOTIFICATION_PREFERENCES.locations) {
  const value = event && typeof event === 'object' ? event : {};
  const allowedRoles = ['official_alert', 'observation', 'official_forecast', 'sacocast_forecast', 'qualified_model_prediction', 'research_only', 'unavailable'];
  const validLocation = allowedLocations.map(String).includes(String(value.location_id));
  const validRole = allowedRoles.includes(value.source_role);
  const validSeverity = NOTIFICATION_SEVERITIES.includes(value.severity);
  const validTimes = Number.isFinite(Date.parse(value.issued_at)) && Number.isFinite(Date.parse(value.valid_from));
  if (!validLocation || !validRole || !validSeverity || !validTimes || value.source_role === 'research_only' || value.source_role === 'unavailable') return { state: 'unavailable', reason: 'Event is missing a qualified location, role, severity or timestamp.' };
  if (value.quality?.state !== 'qualified' || value.quality?.stale === true) return { state: 'unavailable', reason: 'Event source is not currently qualified and fresh.' };
  return { state: 'eligible', reason: null };
}

function minutes(value) {
  const [hour, minute] = value.split(':').map(Number);
  return hour * 60 + minute;
}

export function isQuietHours(time, start, end) {
  if (!TIME.test(time) || !TIME.test(start) || !TIME.test(end)) return false;
  const now = minutes(time), begin = minutes(start), finish = minutes(end);
  if (begin === finish) return true;
  return begin < finish ? now >= begin && now < finish : now >= begin || now < finish;
}

export function suppressDuplicate(candidate, history, windowMinutes = 30) {
  if (!candidate || !Array.isArray(history)) return false;
  const at = Date.parse(candidate.at);
  if (!Number.isFinite(at)) return false;
  return history.some(item => item && item.key === candidate.key && Number.isFinite(Date.parse(item.at)) && Math.abs(at - Date.parse(item.at)) <= windowMinutes * 60 * 1000);
}

export function cameraFreshness(camera, now = Date.now(), maxAgeMinutes = 15) {
  if (!camera || camera.status !== 'available' || !camera.captured_at) return { status: 'unavailable', reason: 'No captured camera frame is available.' };
  const captured = Date.parse(camera.captured_at);
  if (!Number.isFinite(captured) || captured > now + 5 * 60 * 1000) return { status: 'unavailable', reason: 'Camera capture timestamp is invalid or future-dated.' };
  const age = Math.max(0, (now - captured) / 60000);
  return age > maxAgeMinutes ? { status: 'stale', age_minutes: Math.round(age * 10) / 10, reason: 'Captured frame exceeds the freshness window.' } : { status: 'fresh', age_minutes: Math.round(age * 10) / 10 };
}

export function resourceStatus(manifest, maxDatasetBytes = 2 * 1024 * 1024) {
  const datasets = Object.values(manifest?.datasets || {});
  const bytes = datasets.reduce((total, item) => total + Number(item?.bytes || 0), 0);
  const largest = Math.max(0, ...datasets.map(item => Number(item?.bytes || 0)));
  return { dataset_count: datasets.length, total_bytes: bytes, largest_bytes: largest, within_dataset_budget: largest <= maxDatasetBytes };
}
