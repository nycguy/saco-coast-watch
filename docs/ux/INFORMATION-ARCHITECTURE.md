# Information Architecture and Task Model

## Product structure

The next-generation product is independent from the SacoCast production route. It uses a selected coastal location and a shared evidence contract, but it does not rename, replace or redirect the existing product.

### Primary tasks

1. **Current Conditions**: What is happening now? Which sources are current, stale or unavailable?
2. **Coastal Outlook**: What changes in the next 24 and 72 hours? What is observed, official forecast, astronomical tide or model guidance?
3. **Historical Intelligence**: What captured events and prior forecast snapshots are comparable? What is the coverage basis?
4. **Geographic Intelligence**: Where are stations, alerts, cameras, water geometry and qualified layers? What does a selected feature mean?
5. **Predictive Intelligence**: What research scenarios or qualified models exist, with assumptions and uncertainty? What is explicitly not available?
6. **Personal Monitoring**: Which location and threshold/event preferences are saved? How will delivery work and what privacy applies?

### Supporting surfaces

- Source and data-quality drawer
- Definitions and “How to read” help
- Data table and CSV export
- Notification/privacy settings
- About, methodology and limitations

## Recommended hierarchy

```text
Selected location + source state
  Current Conditions
    Immediate status
    Observed metrics
    Official active alerts
    Source availability
  Coastal Outlook
    Next 24 hours
    Next 72 hours
    Tide / wind / wave comparison
    Forecast evolution
  Historical Intelligence
    Event catalog
    Compare fixed windows
    Forecast snapshots
    January 2024 reference
  Geographic Intelligence
    Map or map fallback
    Stations and alerts
    Cameras and imagery
    Qualified terrain/water layers
  Predictive Intelligence
    Qualified model guidance
    Research scenarios
    Assumptions and uncertainty
  Personal Monitoring
    Saved locations
    Event categories
    Thresholds and delivery channels
    Privacy and device management
```

## Navigation alternatives evaluated

| Alternative | Strength | Risk | Decision |
| --- | --- | --- | --- |
| Long page with anchor links | Lowest migration risk; preserves current mental model | Poor task separation; repeated scrolling on iPhone | Preserve as compatibility mode, not new default |
| Five-item bottom navigation | Reachable on phone; clear task grouping | Safe-area, labels, and map/camera competition; weak desktop analogue | Use only if physical iPhone testing supports it |
| Compact task navigator plus persistent location/event band | Supports deep links, desktop/phone and progressive disclosure | Requires view state, back semantics and more implementation work | Recommended for UX-002 |
| Map-first shell | Strong geographic orientation | Hides current values and fails when map/WebGL/tiles fail | Build as an alternative concept, not default |

## Progressive disclosure rules

- Level 0: current status, selected location, source availability, one-sentence interpretation and primary action.
- Level 1: metric details, 24h/72h chart, active/expected alert summary, source badges.
- Level 2: definitions, full official text, raw timestamp rows, model settings and methodology.
- Level 3: downloadable records, provenance manifest, scenario assumptions and research caveats.

Never hide the existence of a warning, stale source or data limitation behind Level 2. Hide detail, not meaning.

## Core task flows

| Task | Landing path | Completion condition |
| --- | --- | --- |
| “Is the coast affected now?” | Current Conditions → status band → source rows | User can state current status, station scope and whether data are complete |
| “What should I watch next?” | Current Conditions → Coastal Outlook → 24h/72h | User can identify next window, evidence roles and official links |
| “What happened during a prior event?” | Historical Intelligence → event card → compare | User sees captured coverage, timestamps and non-comparable gaps |
| “Where is this source or alert?” | Geographic Intelligence → layer group → feature detail | User can identify location, source, time and applicability |
| “What does this scenario mean?” | Predictive Intelligence → scenario → assumptions | User sees hypothetical/research label and does not confuse it with a warning |
| “How do I get notified?” | Personal Monitoring → location/category → delivery | User understands channel, privacy, confirmation and best-effort limits |

## Selected-location model

The location header must show: display name, region, coordinates or station scope when relevant, time zone, selected source set and “change location.” A location can be a public profile, station, camera, map point or research AOI. A saved location is not a public property record and must not expose precise private addresses.

