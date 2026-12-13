# SCI-002 Extension V handoff to ENG-009

Source branch: `research/coastal-science-campaign-2`  
Source checkpoint: `e738631d0578254ab79b61042050bd6723af8bc4`  
Maturity: research-only, implementation-ready evidence with open scientific and rights gates

ENG-009 may consume the compact outputs in this directory inside its existing
isolated candidate and release gates.

## Consumable inputs

| Artifact | Consumer meaning |
| --- | --- |
| `results/aoi-wide-exposure-comparison.json` | 76 AOI-clipped road segments and 30 named-road summaries in EPSG:26919; HAT, HAT+1.6 and HAT+3.9 remain separate modeled scenarios |
| `results/historical-impact-evidence.json` | Direct dune-polygon road joins plus separately typed municipal narrative records |
| `results/operational-source-qualification.json` | Fresh source contracts, units, timestamps, missing-value behavior and rights limitations |
| `results/targeted-science-qualification.json` | NOAA H08258 and USACE 2021 datum/coverage/rights qualification |
| `results/aoi-modeled-road-exposure.png` | Contextual map for research review |

## Required consumer behavior

- Preserve `unknown`, unavailable and zero as distinct states.
- Keep HAT/HAT+1.6/HAT+3.9 scenario provenance. Do not rename HAT+3.9 as
  the City CAAP 3.0 ft scenario.
- Treat exact line/polygon intersections as modeled context only. Do not
  present them as observed flooding, pavement elevation, closure, depth,
  damage probability or operational risk.
- Keep the Extension IV Eagle 8.79 ft and Island View 9.51 ft candidates and
  their research-only labels unchanged.
- Do not publish raw NOAA H08258 or UNE-derived data until source-specific
  permissions are resolved.
- Do not convert Camp Ellis native NAVD88 observations to Portland MLLW or
  change the production thresholds.
- Do not change production code, release order, deployment, schedules,
  Worker/D1 state or notification gates from this handoff.

## Open owner or external evidence

Continuous modern bathymetry, Camp Ellis sensor-zero control, survey-quality
independent HWM/closure geometry, raw USACE point data, forecast-skill cohort
and redistribution permissions remain open. No external request was sent.
