# Current UX Audit and Preservation Matrix

## Current strengths to preserve

| Capability | Why it works | UX-002 treatment |
| --- | --- | --- |
| Conditions-first opening | Establishes location, scope and current data before analysis | Preserve as the first task and make the selected location explicit. |
| Portland threshold context | Communicates station, units and gauge-only applicability | Keep 12.0/13.0/14.0 ft MLLW together with station and limitations. |
| Source-role labels | “NOAA gauge,” “NOAA Guidance,” “tide only,” Camp Ellis point and official links avoid false equivalence | Turn into reusable provenance badges and evidence rows. |
| Fixed-window briefing | Past 24h, versus a prior capture, next 24h and next 72h are meaningful | Make fixed windows visible and never use visitor last-open time. |
| Full alert text and source links | Supports official interpretation and traceability | Keep expandable but show concise current/expected summary first. |
| Chart keyboard instruction and CSV export | Gives non-pointer and analytical paths | Add table view and preserve export. |
| Camera distinction | Live camera is labeled visual context, not a measurement | Keep live versus captured imagery separate and rights-aware. |
| Degraded values | `--`, “checking,” stale and unavailable text avoid missing=zero | Standardize state labels across all views. |
| Existing deep links and notification settings | Users have established routes and saved preferences | Preserve routes and settings; map them into the next-generation IA through compatibility links. |

## Findings by severity

| Severity | Finding | Evidence | Design response |
| --- | --- | --- | --- |
| P0 | Urgent/future alert context can dominate the first viewport while current gauge status is below it. | Prior UI audit, direct page structure | Current status band remains above event detail; alert cards disclose active now versus expected later. |
| P0 | A missing or blocked source can leave the page in a long “checking” state with many empty metrics. | Direct live render showed connecting/loading states | Every source card has a bounded loading state and a useful fallback task view. |
| P1 | The single long page makes it hard to find history, map, tide tools and source details. | Production tree and prior audit | Task navigator plus section deep links; no capability deletion. |
| P1 | Alert severity and Portland flood category can both use Minor/Moderate/Major language. | Prior audit | Context-qualified labels: “NWS alert severity” versus “Portland gauge flood threshold.” |
| P1 | “More” and nested disclosures hide high-value sea-state and tide information. | Prior production audit | Put current sea state and tide summary in Outlook; keep detailed tools expandable. |
| P1 | Map failure can make geographic intelligence look unavailable. | Windy direct WebGL failure; prior SacoCast map tile limitation | Map/list/chart fallback with explicit map source state. |
| P2 | Repeated explanations are scientifically justified but compete with decision content. | Production render and prior research | Short applicability sentence inline; full explanation in a source drawer. |
| P2 | Dense metric cards are readable on desktop but stack into a long scan on phone. | Direct desktop and prior 390px evidence | Use a priority strip plus horizontally scroll-free vertical evidence rows. |
| P2 | Camera media can be mistaken for measurement. | Current copy already warns; visual prominence still strong | Add “visual context only” badge and timestamp/coverage basis. |

## Prototype audit

The existing prototype correctly retained source-backed wind/wave treatment, reduced motion, skip navigation, focus-visible controls and explicit unavailable states. It introduced atmospheric glow, wave arcs, glass surfaces, Fira typography and a motion toggle. The direction is visually distinctive, but it risks turning operational status into atmosphere, increases contrast and animation review burden, and reads like a general sensor dashboard. The prior generator output also classified the domain imperfectly. UX-002 should use the prototype as a test fixture and visual warning, not as a base to merge.

## Desktop and iPhone-first layout audit

**Desktop:** the current 1363px layout has room for a clear status band, four metrics and forecast context, but the vertical sequence still asks users to scroll through multiple analytical modules. A two-column task view can keep a summary rail visible while the selected analysis changes.

**iPhone:** the current 390px sequence is semantically sound but long. Sticky navigation must not cover content or the browser safe area. A compact bottom action bar may be used only for primary tasks; it must not compete with camera playback or notifications. Full tables and maps should open as sheets with a visible close/back control and deep-linkable title.

## Preservation matrix

| Existing capability | Preserve in UX-002 | Deferred or gated |
| --- | --- | --- |
| NOAA Portland observations, predictions and threshold cards | Yes, current-first | None, except source availability |
| NWS/NHC official alerts and source links | Yes | None |
| Camp Ellis official RR9 guidance with limits | Yes, as a scoped forecast point | No invented component decomposition |
| NDBC buoy measurements | Yes, with measurement identity | No local beach inference |
| Historical event catalog and fixed-window comparisons | Yes, actual captured records only | Full history-scale expansion depends on archive qualification |
| Tide tools, CSV and raw-data paths | Yes | None |
| Cameras and captured imagery | Yes, rights and availability labels | Expanded retention needs separate decision |
| Map and geographic context | Yes with fallback | MapLibre replacement requires spike and approval |
| Alerts and personal monitoring | Yes | No deletion or subscriber migration in UX-001 |
| Dynamic flood/inundation model | Display-only research scenario if qualified | Operational prediction blocked by science/data gates |

