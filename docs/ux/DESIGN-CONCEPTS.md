# Design Concepts

These are intentionally different interaction models, not color variations. All retain SacoCast’s dark coastal identity as a possible brand family, but each establishes a different relationship between current status, time and place.

## Concept A: Signal Board, recommended prototype default

**Idea:** a calm operational console for answering “what is happening and what changes next?”

- Desktop: persistent location/status rail on the left; selected task content in the center; source/limitations drawer on the right when opened.
- iPhone: location band, current status strip, one primary metric group, then a horizontally compact task selector. Details open as full-height sheets.
- Visual language: matte ink and sea-green surfaces, thin measurement rules, white numerals, hazard bands with text and shape, minimal radii and no ambient animation by default.
- Interaction: select `Now`, `Next 24h`, `Next 72h`, `History`, `Map`, `Science`, `Monitor`; the selected view replaces the middle content without losing the location band.
- Best for: repeat monitoring, emergency awareness, data-literate residents and users who need confidence in source boundaries.
- Risk: can feel utilitarian if typography and hierarchy are not carefully authored.

## Concept B: Coastal Atlas

**Idea:** geography is the organizing metaphor; every observation, alert, camera and research layer is a location-linked feature.

- Desktop: large map with a bottom evidence tray and a left layer/source index.
- iPhone: map occupies the first view with a draggable bottom sheet; the sheet always exposes a list alternative and current source summary.
- Visual language: pale sand or light mode by default, deep navy text, contour-like separators and restrained nautical chart references. Dark mode is supported for night use.
- Interaction: choose layer group, tap feature, inspect a time/source card, compare nearby stations, then open chart/history.
- Best for: geographic discovery, local planning, camera/station exploration and future qualified terrain products.
- Risk: map/tiles/WebGL become a single point of failure; current and forecast meaning can be buried. A list/table fallback is mandatory.

## Concept C: Evidence Ledger

**Idea:** a time-oriented briefing that makes source evolution and historical comparison the primary experience.

- Desktop: chronological event/forecast rail on the left and an evidence canvas on the right; charts align observations, tides, forecasts, alerts and captured imagery.
- iPhone: a vertical timeline with “now” pinned at the top, fixed-window chips and expandable evidence rows.
- Visual language: warm paper-white or dark charcoal surfaces, source-specific line styles, date stamps, editorial dividers and quiet accent colors. No decorative weather animation.
- Interaction: scrub fixed windows, select an event, compare a prior forecast snapshot, open source details and export a table.
- Best for: after-action review, historians, researchers and forecast-change questions.
- Risk: slower for urgent current conditions and easy to overread as a complete historical record when coverage is sparse.

## Recommendation and owner decision

Build A as the baseline comparison, B as the map-heavy alternative and C as the history-heavy alternative in UX-002. The owner should choose the direction only after seeing the same tasks and data states in each. A hybrid is acceptable: A’s current/status shell with C’s evidence timeline and B’s geographic feature sheet.

## Shared states required in all concepts

- Normal current conditions
- Active official alert
- Future watch/advisory with “Expected later” label
- Missing source
- Stale source
- Malformed source
- Map/tiles unavailable
- No captured history for selected window
- Research-only scenario
- Offline cached view with retrieval timestamp
- Reduced motion

