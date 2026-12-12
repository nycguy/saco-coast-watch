# Phase II selective integration handoff

This branch is a research evidence branch. It is not a production release and
must not be merged wholesale into `main` or the active Campaign III branch.

## Recommended integration order

1. Review the source, licensing and datum limitations in this directory.
2. Cherry-pick only the research-software commit(s) after independent review.
3. Keep raw archives outside the application repository and outside the mobile
   delivery path.
4. Publish a small, versioned derived summary product only after its source
   permissions, schema and QA status are approved.
5. Add application adapters on the active implementation branch. Do not copy
   acquisition logic into the application runtime.
6. Validate the assembled artifact and live read-only production behavior
   before any separately authorized deployment.

## Suggested SacoCast minimum product

The first operational product should be a bounded, immutable publication with
freshness and provenance fields, not millions of raw observations. It may
contain:

- current qualified Camp Ellis native observations;
- current qualified UNE wave, weather and water-quality observations;
- Portland threshold summaries for the fixed 12/13/14 ft MLLW levels;
- selected January 2024 and other benchmark event summaries;
- source status, retrieval time, observation time, units, datum and QC state;
- links or identifiers for the historical detail archive.

The product must preserve `unavailable`, `stale`, `provisional` and
`insufficient_sample` states. It must not convert missing measurements to zero,
subtract Camp Ellis native gage height from Portland MLLW, or present an
offshore buoy measurement as a beach breaking-wave or runup estimate.

## Suggested next-generation product

The broader platform can consume separate versioned products for:

- station observations and station metadata;
- event catalog and threshold episodes;
- wave and meteorological features;
- historical analog candidates with feature-level comparisons;
- documented coastal impacts;
- forecast verification pairs;
- scientific limitation and uncertainty metadata.

Each record should carry `source_id`, `station_id`, `observation_time_utc`,
`retrieved_at_utc`, `role`, `value`, `unit`, `datum`, `quality_state`, and
`provenance_ref` where those fields apply. Forecast records additionally need
`issue_time_utc`, `valid_time_utc`, `lead_time_seconds`, and `forecast_source`.

## Data contracts and selective files

The main candidates for a future reviewed integration are the deterministic
summary outputs under `phase2-analysis/` and the documented scripts:

- `scripts/une_box_acquire.py`
- `scripts/profile_une_archive.py`
- `scripts/usgs_camp_ellis_acquire.py`
- `scripts/noaa_portland_archive.py`
- `scripts/ndbc_ncei_acquire.py`
- `scripts/profile_ndbc_archive.py`
- `scripts/analyze_historical_events.py`

The raw `phase2-*` acquisition directories are intentionally not Git
artifacts. The CSV and JSON derived products are research outputs and require
permission and product review before public redistribution.

## Current blockers before operational use

- UNE automated-access and republication terms remain unresolved. A prepared
  technical inquiry is in `REMAINING-BLOCKERS.md`; it has not been sent.
- Camp Ellis has a USGS source label of feet above NAVD88, radar, but the
  authoritative gage-to-Portland-MLLW relationship is unresolved. No absolute
  cross-datum conversion is used.
- Portland project thresholds are retained as station-scoped project
  benchmarks. They should not be represented as universal NOAA flood
  thresholds without a separate official mapping.
- The NDBC 44007 `cmanwx` archive is partial in this acquisition. Archive
  family 404s do not establish that other NDBC products or deployments were
  absent.
- The event detector identifies Portland threshold episodes and descriptive
  72-hour groups. It is not yet a validated storm-segmentation or impact model.
- Forecast verification is not operational: eligible issued forecasts,
  matching rules and sufficient independent samples still need to be assembled.

## Do not integrate yet

Do not display historical analog similarity as a damage probability, do not
create a composite risk score, do not infer impacts from threshold exceedance,
and do not use post-2024 UNE observations as if they were measurements of the
January 2024 storms.

