> First-cohort analysis retained for provenance. Current decisions, corrected findings and release gates are in [completion/29-Final-Executive-Decision-Report.md](completion/29-Final-Executive-Decision-Report.md) and the completion package.

# Current Production Audit

## Evidence and scope

Read actual main source and AGENTS, PROJECT_STATE, framework pin, workflows, collectors, browser data contracts, alerts README and recent operational records. Clean shallow checkout at bd2402c; PROJECT_STATE code_sha ee8a53b is an earlier checkpoint, not a reset target. Framework local review/recovery/UI review instructions applied as reviewed reference; no new skill installation or application adoption was performed.

Workflow safety: refresh push trigger only main with docs/Markdown exclusions; history push trigger only main with file allowlist; health only schedule/dispatch; Worker only manual dispatch. Research branch pushes do not match these workflows. Never dispatch any workflow on this branch: manual checkout ref could still run production-writing steps. No PR/merge is required for research delivery. Existing schedules continue unchanged.

Operational validation retrieved read-only reports collecting, 22.5 hours, 135/135 observed eligible windows, zero failed samples; this is not 72-hour acceptance. It may lag the newest operational branch commit. Read raw timestamps and workflow SHAs before interpreting subsequent status.

## Actual phone experience

390px rendered capture shows current water status before Camp Ellis and briefing, then water chart and threshold reference, upcoming conditions, official alerts, cameras, weather, recent history, and collapsed “Explore Tides, Map & Data Sources.” The page is long even before expansions. Offshore waves and water temperature are hidden behind “More buoy measurements”; advanced tide/map/source tools are hidden together. These are discovery problems, not evidence that capabilities are low-value.

The top title says water levels reference Portland and the threshold card repeats the applicability. This redundancy has a legitimate scientific purpose. Consolidate long explanatory copy, retain short provenance beside every value. Labels “Minor” can refer to NWS alert severity or Portland flood categories; always include the context.

Ferry camera was still connecting in the initial capture. Do not claim stream success from a rendered player. Abellona source uses actual inline YouTube playback with a fallback, not a current-image claim from a thumbnail. Historical coverage explicitly says captured coverage is not storm duration.

## Inventory and limits

Machine-readable feature disposition inventory covers source, purpose, risks, dependencies and phase. It is an initial inventory, not an exhaustive interaction audit. Browser outputs retain default and expanded text/screenshots at phone/desktop widths for both apps. Browser errors, overflow and engine version are in evidence/browser/results.json when the run completes. Routine live state inspected; severe events require replay fixtures and all dialogs/keyboard flows require a later exhaustive pass. No subscriber preferences were changed.

Accessibility claims are limited to existing regression suite and prototype checks. No full WCAG conformance claim, physical iPhone test, screen-reader session, or mobile network performance measurement is made. Recheck chart keyboard semantics, collapsed-section deep links, dialog focus restoration, alert colors, 200/400% zoom, safe areas and reduced motion.

Technical debt: monolithic HTML and global state make cross-view selection changes risky; introduce contracts at boundaries rather than rewrite. Existing browser-direct acquisition, immutable branch publication and Pages fallback create multiple timestamps; preserve the distinctions. Retained point forecasts are insufficient for fixed-lead verification. Bundling growing archive JSON into routine mobile requests needs measurement.
