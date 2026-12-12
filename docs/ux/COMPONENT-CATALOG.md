# Reusable Component Catalog

Components are framework-neutral specifications for UX-002. Each component must have content, keyboard, touch, source and degraded-state behavior.

| Component | Required anatomy | Behavior and states |
| --- | --- | --- |
| Location Header | Name, region, time zone, applicability, Change Location | Persistent; never hides selected source scope; saved location uses public profile or coarse area, not private address. |
| Current Status Band | Status label, plain-language summary, active/expected qualifier, source coverage | `Normal`, `Noteworthy`, `Active Alert`, `Expected Later`, `Unavailable`; text and icon/shape accompany color. |
| Evidence Row | Metric, value/unit, role badge, station/location, timestamp, freshness, source link | Missing is `Unavailable`, stale is `Stale`, unsupported is `Not Reported`; no zero substitution. |
| Source Badge | Observation, Official Forecast, Astronomical Tide, Model Guidance, Research, Anecdotal | Badge includes accessible text and optional line-style key. |
| Task Navigator | Current, Outlook, History, Map, Science, Monitor | Desktop tabs/side rail; phone segmented scroll-safe control. Deep links map to task and selected subview. |
| Time Window Control | Now, 24h, 72h, fixed prior window, custom research window | Fixed windows are explicit; visitor last-open time is never the comparison baseline. |
| Coastal Timeline | Time axis, observed/forecast/tide lanes, event markers, selected point | Keyboard point selection; table equivalent; shows elapsed versus upcoming forecast hours. |
| Alert Card | Event, NWS status, active/expected timing, zone, issued/ends, official link | Collapsed summary first; full official text expands; aggregate status qualified by horizon. |
| Data Table | Same values as chart/map, source role, time, unit, datum | Required fallback for every complex chart and map-driven metric. |
| Map Shell | Map canvas, layer groups, legend, selected feature tray, map status | Pan/zoom/tap/keyboard where supported; list mode when tiles/WebGL fail; no map-only meaning. |
| Layer Group | Group label, checkbox/switch, source, date, applicability | Groups: stations, alerts, cameras, water geometry, research; layer availability is explicit. |
| Scenario Control | Scenario name, slider/select, datum, assumptions, research label | Cannot imply operational forecast; scenario value and coverage are always shown. |
| Source Drawer | Source, issue/valid/retrieved, unit/datum, method, limitations, raw link | Opens as a sheet/dialog with focus management; permanent source link remains available. |
| Camera Card | Live/captured label, timestamp/coverage, visual-context warning, source owner | No measurement language; unavailable media has link and text alternative. |
| Notification Form | Location, category, threshold, channel, confirmation and privacy | Explicit opt-in; no subscriber migration or settings deletion; errors retain values. |
| Status Toast/Inline Notice | Severity icon, text, dismiss or retry, affected scope | Use inline notices for durable data state; live region only for meaningful updates. |

## Component state contract

Every data-bearing component accepts `available`, `loading`, `stale`, `missing`, `malformed`, `unsupported`, `not_checked` and `research_only` states where applicable. It also accepts `sourceRole`, `sourceName`, `retrievedAt`, `validFrom`, `validTo`, `unit`, `datum`, `scope` and `limitations`. This contract prevents visual polish from hiding scientific state.

## Interaction requirements

- Minimum intended touch target: 44 by 44 CSS pixels; the token proposal uses 2.75rem.
- Focus must be visible against both dark and light surfaces.
- Dialogs and sheets trap focus only while modal, return focus on close and are dismissible without gesture-only interaction.
- Every chart has an equivalent table or structured list.
- Every map layer has a legend and a textual feature list.
- Every animation has a static state; use `prefers-reduced-motion` and an explicit pause/disable control for any nonessential motion.
- Buttons say what they do: “Open Official Alert,” “Show Data Table,” “Change Location,” “Retry Source.”

