# IMPACT-002 owner report

Date: 2026-12-12 UTC  
Branch: `research/coastal-independent-flood-validation`

## Result

IMPACT-002 added an independently sourced 2018 storm-observation product from
the USGS 2020-5048 report. It contains four station peaks: Portland and Camp
Ellis for the January 4 nor'easter, and Portland and Camp Ellis for the March
2-4 nor'easter. All four observations are explicitly recorded in feet above
NAVD88. The USGS report identifies the Camp Ellis gage datum as NAVD88 with a
0.00-ft conversion, so the prior generic "native gage height" label is narrowed
for these published 2018 peaks. No conversion to MLLW was applied.

The NOAA Camp Ellis benchmark sheet was also acquired and qualified. It records
the 8418606 station's short 1991 tidal datum relationship to Portland and
benchmark elevations relative to MLLW. It does not, by itself, provide a
current NAVD88-to-MLLW conversion for the USGS sensor series, so it is retained
as datum-control evidence rather than used for a conversion.

## Actual observations

| Event | Portland 8418150 | Camp Ellis 432742070225401 | Reference |
|---|---:|---:|---|
| 2018-01-04 | 8.42 ft NAVD88 at 12:30Z | 8.10 ft NAVD88 at 12:36Z | SIR 2020-5048 Table 6 |
| 2018-03-02 | 7.91 ft NAVD88 at 11:12Z | 7.81 ft NAVD88 at 11:30Z | SIR 2020-5048 Table 6 |

These are total water-level station peaks, not local flood depths, high-water
mark polygons, wave runup measurements or property impacts. They provide a
defensible cross-station event benchmark and a useful datum-qualified local
station record.

## Acquisition and qualification

Acquired source bytes include the GovInfo copy of SIR 2020-5048, a public copy
of SIR 2021-5109, the NOAA Camp Ellis benchmark and datum pages, and the
published USGS data-release metadata page. The USGS ScienceBase/STN data
endpoints returned HTTP 403 in this environment. Therefore, no unverified HWM
point, inundation polygon or ScienceBase child-file value was added. The source
register records that limitation explicitly.

The USGS report documents that the 2018 work used NAVD88 high-water marks and
continuous sensors, but the report's station peak table does not assign one
station-specific uncertainty value to each peak. The product therefore keeps
`uncertainty_ft` null with an explicit explanation rather than inventing a
number. HWM quality ratings and survey uncertainty remain a required next step
when the actual data-release files become retrievable.

## Validation protocol

January 2018 is registered as a calibration candidate and March 2018 as a
held-out validation candidate. This is a future no-leakage partition, not a
claim that a Saco model has been calibrated. Metrics and synthetic cases are
defined in `IMPACT-002-VALIDATION-PROTOCOL.json`; the executable validator
checks event joins, coordinates, datum labels and partition separation.

## Verification

```text
python3 scripts/validate_impact_002.py
PASS: IMPACT-002 event observations, datum policy, joins and partitions validated

python3 -m unittest tests/test_impact_002.py -v
3 tests passed
```

## Remaining blockers

- Retrieve the actual USGS CC0 HWM/storm-sensor shapefiles or STN exports and
  inspect whether any measured points fall within the Saco Pilot AOI.
- Obtain current, survey-backed continuity between the USGS Camp Ellis NAVD88
  gage zero and the NOAA 8418606 tidal datum before expressing Camp Ellis peaks
  in MLLW.
- Recover georeferenced January 2018 HWM points in York County, not only the
  report's county-level count.
- No calibrated dynamic hindcast, flood-depth validation, runup validation or
  prediction skill claim is supported.

No production, `main`, schedule, notification, Worker/D1, or deployment state
changed.
