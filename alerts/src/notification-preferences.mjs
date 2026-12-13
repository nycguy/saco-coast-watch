/**
 * Canonical notification preferences shared by the Web Push API and delivery
 * workers.  The legacy event selector keys intentionally remain top-level so
 * older enrolled devices continue to deserialize safely.
 */
export const QUIET_HOURS_TIMEZONE = 'America/New_York';
export const DEFAULT_QUIET_HOURS = Object.freeze({
  enabled: false,
  start: '22:00',
  end: '07:00',
  timezone: QUIET_HOURS_TIMEZONE,
});

const LOCAL_TIME = /^([01]\d|2[0-3]):([0-5]\d)$/;
const CLOCK = new Intl.DateTimeFormat('en-US', {
  timeZone: QUIET_HOURS_TIMEZONE,
  hour: '2-digit',
  minute: '2-digit',
  hourCycle: 'h23',
});

function booleanOr(value, fallback) {
  return value === undefined ? fallback : typeof value === 'boolean' ? value : null;
}

function localTimeOr(value, fallback) {
  if (value === undefined) return fallback;
  return typeof value === 'string' && LOCAL_TIME.test(value) ? value : null;
}

/**
 * Normalize the only currently qualified civil-time zone.  IANA zone names
 * are not interchangeable fixed offsets: Intl applies the US DST rules for
 * America/New_York at the instant being evaluated.
 */
export function normalizeQuietHours(value) {
  const source = value == null ? {} : value;
  if (typeof source !== 'object' || Array.isArray(source)) return null;
  const enabled = booleanOr(source.enabled, DEFAULT_QUIET_HOURS.enabled);
  const start = localTimeOr(source.start, DEFAULT_QUIET_HOURS.start);
  const end = localTimeOr(source.end, DEFAULT_QUIET_HOURS.end);
  const timezone = source.timezone === undefined ? QUIET_HOURS_TIMEZONE : source.timezone;
  if (enabled === null || start === null || end === null || timezone !== QUIET_HOURS_TIMEZONE) return null;
  return { enabled, start, end, timezone };
}

/**
 * Accept both the nested contract and the briefly-used flat field spelling so
 * old clients can be upgraded without losing a saved preference.
 */
export function normalizeNotificationPreferences(value) {
  const source = value == null ? {} : value;
  if (typeof source !== 'object' || Array.isArray(source)) return null;
  const result = {};
  for (const key of ['starts', 'ends', 'changes', 'sound']) {
    const normalized = booleanOr(source[key], true);
    if (normalized === null) return null;
    result[key] = normalized;
  }
  const quietInput = source.quietHours ?? (
    source.quietHoursEnabled !== undefined || source.quietHoursStart !== undefined || source.quietHoursEnd !== undefined || source.quietHoursTimezone !== undefined
      ? { enabled: source.quietHoursEnabled, start: source.quietHoursStart, end: source.quietHoursEnd, timezone: source.quietHoursTimezone }
      : undefined
  );
  const quietHours = normalizeQuietHours(quietInput);
  if (!quietHours) return null;
  const criticalHazardOverride = booleanOr(
    source.criticalHazardOverride ?? source.criticalOverride ?? source.criticalHazardsOverrideQuietHours,
    true,
  );
  if (criticalHazardOverride === null) return null;
  return { ...result, quietHours, criticalHazardOverride };
}

function localMinutes(epochSeconds) {
  if (!Number.isFinite(epochSeconds)) return null;
  const parts = Object.fromEntries(CLOCK.formatToParts(new Date(epochSeconds * 1000)).map(part => [part.type, part.value]));
  const hour = Number(parts.hour), minute = Number(parts.minute);
  return Number.isInteger(hour) && Number.isInteger(minute) ? hour * 60 + minute : null;
}

function clockMinutes(value) {
  const match = LOCAL_TIME.exec(value);
  return match ? Number(match[1]) * 60 + Number(match[2]) : null;
}

/** Return true when the local wall clock is inside the configured quiet span. */
export function isWithinQuietHours(preferences, epochSeconds) {
  const normalized = normalizeNotificationPreferences(preferences);
  if (!normalized?.quietHours.enabled) return false;
  const current = localMinutes(epochSeconds);
  const start = clockMinutes(normalized.quietHours.start);
  const end = clockMinutes(normalized.quietHours.end);
  if (current === null || start === null || end === null) return false;
  if (start === end) return true; // Explicit 24-hour quiet mode.
  return start < end ? current >= start && current < end : current >= start || current < end;
}

/**
 * Critical hazards bypass quiet hours only when the owner has left the safety
 * override enabled.  A malformed preference never authorizes delivery.
 */
export function notificationSuppression(preferences, { epochSeconds = Math.floor(Date.now() / 1000), criticalHazard = false } = {}) {
  const normalized = normalizeNotificationPreferences(preferences);
  if (!normalized) return { suppressed: true, reason: 'invalid_preferences' };
  if (criticalHazard === true && normalized.criticalHazardOverride === true) {
    return { suppressed: false, reason: 'critical_hazard_override', preferences: normalized };
  }
  if (isWithinQuietHours(normalized, epochSeconds)) {
    return { suppressed: true, reason: 'quiet_hours', preferences: normalized };
  }
  return { suppressed: false, reason: 'outside_quiet_hours', preferences: normalized };
}
