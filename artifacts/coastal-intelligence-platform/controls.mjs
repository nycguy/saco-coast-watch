export const DEFAULT_PREFERENCES = Object.freeze({
  enabled: false,
  quietStart: '22:00',
  quietEnd: '07:00',
  sound: true,
  categories: Object.freeze({ waterLevel: true, waves: true, cameras: false }),
  cameraFreshness: true,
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
