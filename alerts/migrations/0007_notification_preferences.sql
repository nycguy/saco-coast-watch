-- Additive NOTIFY-003 preference contract for existing browser push devices.
-- Existing event_prefs_json remains the compatibility envelope; these typed
-- columns make quiet-hours and safety override values queryable and validate
-- the only currently qualified civil-time zone. No subscriber or alert-state
-- rows are rewritten. Apply only after local migration and rollback rehearsal.
ALTER TABLE push_devices ADD COLUMN quiet_hours_enabled INTEGER NOT NULL DEFAULT 0 CHECK (quiet_hours_enabled IN (0, 1));
ALTER TABLE push_devices ADD COLUMN quiet_hours_start TEXT NOT NULL DEFAULT '22:00';
ALTER TABLE push_devices ADD COLUMN quiet_hours_end TEXT NOT NULL DEFAULT '07:00';
ALTER TABLE push_devices ADD COLUMN quiet_hours_timezone TEXT NOT NULL DEFAULT 'America/New_York' CHECK (quiet_hours_timezone = 'America/New_York');
ALTER TABLE push_devices ADD COLUMN critical_hazard_override INTEGER NOT NULL DEFAULT 1 CHECK (critical_hazard_override IN (0, 1));

CREATE INDEX IF NOT EXISTS push_devices_quiet_hours_idx
  ON push_devices(quiet_hours_enabled, quiet_hours_timezone, updated_at);
