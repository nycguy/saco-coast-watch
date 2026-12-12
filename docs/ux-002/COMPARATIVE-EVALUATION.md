# UX-002 Comparative Design Evaluation

**Assignment:** UX-002 · Interactive Next-Generation Coastal Platform Design Alternatives  
**Branch:** `research/coastal-platform-ux`  
**Status:** Prototype checkpoint complete; owner direction required  
**Decision rule:** Do not select, merge or integrate a final direction without owner approval.

## What was built

| Alternative | Organizing logic | Strongest task | Primary tradeoff |
| --- | --- | --- | --- |
| A · Signal Board | Current status and next change | “Is the coast affected now?” | Utilitarian; geography is secondary |
| B · Coastal Atlas | Place, feature and source | “Where is this evidence?” | Map can fail; current urgency can be buried |
| C · Evidence Ledger | Time, event and source evolution | “What happened and what changed?” | Slower for urgent current conditions; sparse history can look complete |

They are separate layouts and interaction models, not color variants. All three share the same location band, evidence roles, state rehearsal controls, source dialog, monitor preference preview, chart/table contract and limitations language.

## Common task script

1. Identify the selected location and whether the latest observation is current, stale or unavailable.
2. Read the water observation with station, unit, datum and timestamp.
3. Find what is expected in the next 24/72 hours and distinguish official guidance from an active alert.
4. Explore a retained historical event and inspect a chart/table equivalent.
5. Locate a station or shoreline feature and recover meaning when the map fails.
6. Inspect source provenance and uncertainty.
7. Open personal monitoring, set a local preference and understand delivery/privacy boundaries.

## Evaluation

### A · Signal Board

Best default for a repeat visitor or a user making a time-sensitive check. The first content is a compact interpretation, observed metrics, alert retrieval state and an evidence drawer. Outlook, history, science and monitor are task tabs rather than a long scroll. The prototype’s chart makes observed water and NWS guidance visibly different, and its degraded controls rehearse stale, missing and offline states.

Risk: the dense measurement vocabulary needs careful editorial polish and plain-language help. It is the least discoverable option for geographic exploration.

### B · Coastal Atlas

Best for geographic intelligence. The layer index, map canvas and text-first feature tray make place and applicability explicit. The actual MGS shoreline proxy is rendered with survey vintage and “not current exposure” language. Selecting the map-failure rehearsal leaves a usable feature list, which meets the map/WebGL failure requirement.

Risk: the map occupies the strongest visual position. The location band and feature list reduce that risk, but a future operational release would still need an urgent-status treatment above or inside the map shell.

### C · Evidence Ledger

Best for historical review and forecast-change questions. The event rail, fixed comparison windows, selected-moment inspector, separate evidence-role rows and table fallback make source evolution legible. It uses actual retained Portland water-level rows from the historical storm library and preserves sparse coverage rather than implying continuity.

Risk: the event rail is not the fastest path to current status. It should not be the primary landing view for an alert-seeking resident.

## Recommended direction for owner review

Recommend **A · Signal Board as the default shell**, subject to owner approval, with a possible hybrid composed of:

- Signal Board’s current/status band and task navigator;
- Evidence Ledger’s event rail and source-evolution inspector for History;
- Coastal Atlas’s feature tray, layer groups and map-to-list fallback for Map.

This is a recommendation, not a selection. Owner review should confirm: initial public locations; whether research scenarios belong in a first release; camera/archive rights; the meaning of saved locations; and the boundary against property-level flood, road-safety or local-runup claims.

## Preservation map

| Existing capability | UX-002 representation | Preservation status |
| --- | --- | --- |
| Current water levels and source freshness | Signal metrics, location band, source drawer | Represented |
| Camp Ellis source-native gage | Metric and provenance state | Represented with datum limitation |
| Coastal outlook / NWS guidance | Outlook chart and forecast role | Represented as official grid guidance |
| Historical storms and threshold episodes | Ledger event rail, Signal history, table | Represented with bounded coverage |
| Geographic context and shoreline proxy | Atlas map, layers, feature list | Represented as descriptive geometry |
| Alerts | Explicit unavailable feed state | Represented; no false “all clear” |
| Cameras | Source register / unavailable boundary | Represented as not checked or unavailable |
| River context | Explicit upstream unavailable state | Represented; no derived impact |
| Notification preferences | Local-only monitor preview | Represented without production enrollment |
| Existing production route and release workflows | Not modified | Preserved |

## Open decision register

1. Owner direction: A, B, C or hybrid — pending.
2. Initial public location profiles — pending.
3. Research-only scenario inclusion — pending.
4. Camera retention and rights scope — pending.
5. Physical iPhone Safari safe-area and VoiceOver verification — pending.
6. Representative-participant comprehension study — pending.

## Non-claims

This checkpoint does not establish scientific validation, forecast accuracy, operational flood forecasting, accessibility certification, physical iPhone coverage or production readiness.
