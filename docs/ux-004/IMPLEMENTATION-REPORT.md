# UX-004 implementation report

**Task:** UX-004 · Unified Hybrid Coastal Intelligence Experience  
**Branch:** `implementation/coastal-platform-hybrid-ux`  
**Scope:** isolated development/review artifact; no merge or deployment

## Result

UX-004 now contains one coherent application under `ux-004/`, combining:

- Signal Board for current conditions and the first-read status band.
- Coastal Outlook for time-bounded official guidance.
- Coastal Atlas for grounded vector geography, layer controls and a text-first feature index.
- Evidence Ledger for fixed historical event windows and scientific comparison.
- Science for role vocabulary and integration boundaries.
- Monitor for a local-only preference preview with no enrollment or delivery.

The application uses a single location header, task navigator, semantic status badges, shared evidence rows, source dialog, chart/table pairings and responsive tokens. The three UX-002 concepts are integrated by task, not concatenated as separate applications.

## Corrections made

- Water levels and wave heights use separate charts, units and source roles.
- Portland MLLW thresholds are rendered only in the Portland station chart and explicitly scoped.
- Historical episode category and maximum severity are separate fields and table columns.
- Chart gaps are preserved as gaps; no missing observations become zero or interpolated values.
- Geographic markers and layers use captured coordinates and GeoJSON. Unqualified Camp Ellis geometry, current shoreline, bathymetry, inundation and exposure are not drawn.
- Alert retrieval failure is visible as `Unavailable`; it is not converted into “no hazard.”
- Forecast, observation, research-only and unavailable states have distinct text, shape and line treatments.
- The atlas is vector-first to avoid a remote basemap becoming a false completeness signal or an offline broken-image artifact.

## Review evidence

- [Mobile Signal Board](evidence/unified-390-full.png)
- [Desktop Signal Board](evidence/unified-1440-full.png)
- [Mobile Coastal Atlas](evidence/atlas-390-full.png)
- [Desktop Evidence Ledger](evidence/ledger-1440-full.png)
- [Browser report](evidence/ux004-browser-report.json)
- [Preservation matrix](PRESERVATION-MATRIX.md)
- [Integration contract](INTEGRATION-CONTRACT.md)

## Explicit limits

The artifact is not production-connected. Physical iPhone Safari/VoiceOver, representative participant comprehension, launch geography, camera retention rights, notification policy and research scenario publication remain open owner/release gates.
