# Campaign decision log

## 2026-12-11 — Initialization

- Started from the specified remote Sprint 2A baseline, not from local main.
- Preserved local source-aware coastal-intelligence work because it is not in
  the Sprint 2A ancestry.
- Created a cumulative branch and state files before further implementation.
- Chose integration of the local package as the first executable task because
  it is already implemented and validated, while avoiding duplicate S2A work.
- Retained the existing production acceptance restriction and no-deploy gate.

## Scientific decisions inherited

- Portland 12/13/14 ft MLLW thresholds do not transfer to Camp Ellis or beaches.
- RR9 is Camp Ellis point-specific total water and is not decomposed into tide,
  surge, setup or runup.
- NDBC observations are offshore; they are not breaking-wave measurements.
- NWS CWF is regional coastal-waters guidance, not a beach forecast.
- Missing data is unavailable, never zero risk or an all-clear.

## 2026-12-11 — WP1 Unified Coastal Outlook

- Added a display-only outlook over already captured source snapshots rather
  than adding a new production fetch or changing the delivery architecture.
- Kept Camp Ellis RR9, NDBC 44007 and regional York surf guidance in separate
  lanes with native UTC timestamps and explicit source roles.
- Represented gaps and missing regional timing as unavailable; no values are
  averaged and no composite risk score is produced.
- Preserved the classic timeline, chart/table/CSV routes, location/marine
  panels and existing production acceptance cohort.

## Pending decisions

- Whether non-Ferry profiles remain in the first public launch set after physical
  device review.
- Whether future CWF ingestion belongs in the immutable server-side publication.
- Rights and retention for imagery.
- Owner release authorization after operational acceptance.
