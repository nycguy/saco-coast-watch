# Campaign III resume instructions

Read `CAMPAIGN-STATE.json` first. Resume on
`implementation/coastal-platform-campaign-3`; do not branch from `main` and do
not reset the existing commits. The durable baseline is the Campaign II
verified HEAD `a36af1e2525da2c1089d32bb9549f03c06bd43cc`.

## Exact next task

Run the complete local validation, then implement WP02: a bounded historical
observation library for both region identities with source-native units,
timestamps, datum, freshness, and explicit missing-state handling. Reuse the
existing forecast verification gate but do not call a weak sample accurate.
Add deterministic tests for station mismatch, duplicate intervals, stale data,
and unavailable sources. Build fresh screenshots only after the artifact is
updated.

After each coherent work package: run focused tests, run the full prescribed
suite before a release-sized checkpoint, commit implementation changes, update
Campaign III state/evidence in a second commit, and push only this development
branch when GitHub access is authorized. Never deploy, merge, touch subscribers,
modify Worker/D1, send notifications, or disturb the protected 72-hour cohort.

If a source returns 403, certificate failure, malformed content, or no data,
record it and continue with independent sources. Missing data is unavailable,
not zero hazard. At or after the next checkpoint, advance WP03 wave fixtures,
WP04 GIS, WP06 river context, WP07 preferences, WP08 accessibility, and WP09
competitive research until meaningful authorized work is exhausted or a genuine
platform limit blocks continuation.
