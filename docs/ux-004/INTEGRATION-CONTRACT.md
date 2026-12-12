# UX-004 integration contract

The shell consumes source-aware adapters. Concurrent data assignments can replace development fixtures or provide live-qualified products without changing the view hierarchy or scientific vocabulary.

## Adapter boundary

```js
{
  state: 'available' | 'loading' | 'stale' | 'missing' | 'malformed' |
         'unsupported' | 'not_checked' | 'research_only',
  sourceRole: 'observed' | 'official_forecast' | 'astronomical_tide' |
              'model_guidance' | 'research_only' | 'anecdotal',
  sourceName: string,
  retrievedAt: string | null,
  validFrom: string | null,
  validTo: string | null,
  unit: string | null,
  datum: string | 'not_applicable' | null,
  scope: string,
  limitations: string[]
}
```

## Product seams

| Seam | Required identity | Required evidence |
| --- | --- | --- |
| `location.publicProfile` | `id`, `display_name`, coarse `reference`, source set | Public/coarse reference only; no property or device coordinates. |
| `operational.snapshot` | observation/alert source identities, `retrievedAt` | Current value, role, unit/datum, freshness and alert retrieval outcome. |
| `geographic.layers[]` | source, layer id, geometry, vintage | CRS/geometry provenance, applicability, semantics and explicit unavailable state. |
| `historical.events[]` | `event_id`, category episodes, maximum observation | Fixed window, coverage count, gaps, station/datum and source provenance. |

## Non-negotiable semantics

- Portland thresholds (`12.0`, `13.0`, `14.0 ft MLLW`) apply only to NOAA CO-OPS station `8418150` in MLLW.
- Wave height is a separate physical variable; no shared threshold chart or combined hazard score is allowed.
- Missing values remain missing. Discontinuous observations are rendered as gaps.
- Historical threshold episode category is not replaced by the event's maximum observed severity.
- A map layer never implies a flood extent, property impact, road safety, runup or beach exposure without qualified evidence.
- `research_only` and `official_forecast` are never presented as current observations or active alerts.

The pure helper functions in `ux-004/data-contract.mjs` are the first regression boundary for these rules.
