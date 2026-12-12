# UX-001 Research Evidence

## Evidence method

Research was conducted on 2026-12-12 using the current coordination register, exact branch heads, repository file reads, direct rendered browser inspection and official source documentation. URLs below are the evidence trail. “Observed” means directly rendered or read during this assignment. “Prior evidence” means a durable record from an earlier isolated branch and is not re-presented as new testing.

## Application evidence

| Surface | Evidence | Finding |
| --- | --- | --- |
| Production dashboard | `https://nycguy.github.io/saco-coast-watch/`, rendered desktop view | Dark teal SacoCast identity, conditions-first header, alerts/refresh, section links, Portland status, four metric cards, Camp Ellis forecast, briefing, outlook, thresholds, alerts, cameras and collapsed tools. |
| Production accessibility tree | Direct browser accessibility snapshot, 2026-12-12 | Semantic headings, skip link, named controls, disclosure actions and source links are present. Initial loading text correctly says sources are being checked and values remain `--`, not zero. |
| Production mobile evidence | `docs/UI_AUDIT_2026-11-28.md` and `docs/next-generation/01-Production-Audit.md` | 390px view is usable but long. Important content can be displaced by alerts and repeated explanations. Physical safe areas and VoiceOver remain unverified. |
| Existing prototype | `ui-prototype/` plus `docs/UIUX_PRO_MAX_VALIDATION_2026-11-29.md` | Actual isolated prototype with atmospheric graphics, glass treatment, source-backed cards, motion toggle and reduced-motion fallback. It passed recorded desktop/mobile prototype checks; it was not production-approved. |
| Campaign IV | `implementation/coastal-platform-campaign-4` at `4175725806493806644e5b38c4150eb18bbc7f89` | Framework-free modular front end with actual historical catalog, forecast archive, geographic context, Camp Ellis products, source states and bounded data contracts. |

## Competitive and adjacent products

| Product | URL | Direct observation or documented pattern | SacoCast implication |
| --- | --- | --- | --- |
| NOAA Coastal Inundation Dashboard | https://tidesandcurrents.noaa.gov/inundationdb/ | Station list, filter/sort, map, topographic/imagery switch, explicit layer groups, legend, latest data and multi-station views. The direct snapshot showed Portland among station rows and layer groups for stations, flood images, tropical systems, NWS flood information and map services. | Reuse the idea of grouped layers and station context, but reduce control density for a local product. A station/source drawer is more understandable than a flat layer list. |
| NOAA dashboard information page | https://www.tidesandcurrents.noaa.gov/inundationdb_info.html | Describes real-time, forecast and historic station information; explains that station-specific thresholds are used and that flooding can involve tides, surge, wind and waves. | Keep threshold applicability next to the station, never imply one gauge is a property map. |
| NWS Eastern Region coastal flood page | https://www.weather.gov/erh/coastalflood | Official product warns that actual water levels can vary with rainfall and wave action and separates forecast tables from hazard maps. | Treat official warning, gauge level, model guidance and impact map as different evidence types. |
| Windy | https://www.windy.com/ | Direct rendered inspection showed a map-first surface and an explicit WebGL overlay failure banner. Official product material emphasizes map parameters, timeline and model comparison. | Provide a non-WebGL data view and preserve forecast time/model identity. A map cannot be the only way to understand conditions. |
| FEMA National Risk Index | https://hazards.fema.gov/nri/ | Map-based risk communication combines hazard, vulnerability and resilience dimensions. | Do not compress SacoCast source observations into a single risk score. Use explainable layers and evidence rows instead. |
| First Street Flood Factor | https://firststreet.org/methodology/flood | Publishes a methodology for location-level flood risk probabilities and depths. | Treat modeled depth/probability as a separately qualified product with method, vintage, uncertainty and location scope, never as a natural extension of Portland gauge values. |
| Esri/Calcite ecosystem | https://developers.arcgis.com/calcite-design-system/ | Offers mature panels, alerts, sheets, tables, tabs, tokens and accessibility guidance. | Borrow interaction patterns and token discipline; do not assume Esri licensing or add the library. |

## Design research conclusions

- **Authority beats novelty:** official source scope, issue/valid/retrieved time and limitations should be visible before decorative visual treatment.
- **Task navigation beats a giant dashboard:** conditions, outlook, history and map need distinct entry points while preserving deep links.
- **The map is a context view:** users still need a list, chart or table to answer “what is happening now?”
- **Progressive disclosure is necessary:** first view should answer current state, next window, source health and action; technical definitions, full alert text and raw records can expand.
- **Failure is a design state:** unavailable, stale, malformed, unsupported and not checked must not collapse into one generic loading state.
- **Cross-source comparisons need visual grammar:** solid observed line, dashed official forecast, dotted model guidance and separate tide line; no blended “confidence” score without validation.

## Source access notes

All competitive URLs were public and accessed without authentication. Live browser rendering can differ by network, WebGL and source-data state. No screenshots from third-party products are redistributed in this branch; the compact wireframe artifact is original work.

