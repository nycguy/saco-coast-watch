# SCI-002 Execution Extension III, external evidence and scientific gate closure

Date: 2026-12-12 UTC, with human-facing times in Eastern Time.

## Result

This extension added targeted external evidence and re-used the existing private derivatives. It did not repeat the 417,175-record MGS bulk acquisition, the 422,154,939-byte terrain archive transfer, or the earlier descriptive inventory.

MGS documentation now supports a defensible source-method description: RTK positioning, approximately 20 m transects, Hydromagic processing, Geoid18B/NAVD88 output context, and 10 m natural-neighbor raster production only where point distribution supports it. The published MGS change-analysis report documents a ±0.10 m threshold for gridded surfaces. That threshold was tested as a conditional sensitivity against the existing point-median screen, not promoted to point-level qualification.

The sensitivity yielded 9,538, 6,005, 4,121 and 2,545 candidate cells at absolute deltas of 0.10, 0.15, 0.20 and 0.30 m respectively. All remain descriptive; qualified change cells remain zero.

## Camp Ellis and bathymetry

NOAA benchmark evidence and USGS station metadata support the identity of the native Camp Ellis NAVD88 context. They do not establish current radar sensor-zero continuity or a survey-backed uncertainty. No Portland MLLW conversion was applied.

A real USACE 2021 Saco River condition survey provides a partial channel-survey route with MLLW depths, NAD83 Maine West control, multibeam/RTK metadata and a reported 5.37 ft MLLW-to-NAVD88 correction. The report does not provide continuous local AOI coverage. The bathymetry gate remains not passed.

## Independent historical validation

USGS/FEMA January/March 2018 HWM, sensor and inundation products were identified as an authoritative independent route, including Camp Ellis event peaks of approximately 8.10 ft on January 4 and 7.81 ft on March 2, 2018. The STN endpoint returned HTTP 403 in this environment, so no HWM geometry was copied and no spatial validation claim was made.

## Modeling and permissions

No new wave or hydrodynamic model run was scientifically justified because continuous bathymetry, common vertical control, structure geometry and independent spatial observations remain incomplete. Prior synthetic benchmarks were not repeated. MGS redistribution and derived-product terms, UNE reuse, and forecast-skill eligibility remain unresolved.

## Published artifacts

- `SCI-002-EXTERNAL-EVIDENCE-EXTENSION-III.json`
- `SCI-002-MGS-NSS-THRESHOLD-SENSITIVITY.json`
- `SCI-002-EXTERNAL-DEPENDENCY-REGISTER.md`
- `SCI-002-ENG-009-COMPACT-DERIVATIVE-HANDOFF-III.json`
- `SCI-002-ENG-009-COMPACT-DERIVATIVE-HANDOFF-III.md`

No production code, main branch, application deployment, external correspondence, Drive permissions or restricted dataset access changed.
