// Human-facing time contract. Raw records remain UTC ISO strings; only display
// text is converted here so device locale/timezone cannot change interpretation.
export const EASTERN_TIME_ZONE = 'America/New_York';

export function formatEastern(value, options = {}) {
  const stamp = Date.parse(value);
  if (!Number.isFinite(stamp)) return 'Time unavailable';
  const displayOptions = { ...options };
  // Callers may select calendar fields, but may not override the owner-approved
  // timezone. The short name makes EST/EDT explicit at DST boundaries.
  delete displayOptions.timeZone;
  const timeZoneName = displayOptions.timeZoneName === undefined ? 'short' : displayOptions.timeZoneName;
  delete displayOptions.timeZoneName;
  return new Intl.DateTimeFormat('en-US', {
    month: 'short',
    day: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
    ...displayOptions,
    timeZone: EASTERN_TIME_ZONE,
    timeZoneName,
  }).format(stamp);
}
