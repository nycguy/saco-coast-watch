# Release Readiness

## Decision

Campaign IV is not release-qualified for production deployment. The eligible full historical capability is integrated and independently verified at M7-development-ready for the next-generation development product. M8 is not authorized by the assignment.

## Ready within development branch

- Full NOAA Portland observations and astronomical predictions with source, datum, quality, coverage, and limitations.
- Full eligible USGS Camp Ellis native observations and NDBC 44007 wave observations with explicit source roles.
- 98 threshold episodes, 54 descriptive clusters, descriptive/temporal statistics, and an independently checked January 2024 reconstruction.
- 2,832,571-row historical export with a SHA-256 manifest and reusable source-native contracts.
- Historical explorer with severity/date/peak/duration/evidence sorting and filtering.
- Two-event comparison with explicit reference times and missing-data preservation.
- Assembled artifact containing 27 verified JSON datasets, the gzip export, and manifest integrity.
- Datum-safe validation and deterministic regression coverage.
- Mobile and desktop emulated Chromium smoke at 390 and 1440, plus repository responsive checks at 320/375/390/430/768/1440.

## Release gates remaining

- UNE reuse authorization and any future private-data publication decision.
- Camp Ellis-to-Portland datum relationship, which remains intentionally unresolved.
- NDBC cmanwx missing-month availability and full variable-specific QC review.
- Rights decision and authorized validation data for UNE adapters.
- Archived issued forecasts and sufficient independent forecast pairs.
- Authoritative Saco Pilot 01 AOI/terrain/road/connectivity products.
- Physical iPhone and assistive-technology review.
- Owner authorization for any publication or deployment.

The existing production 72-hour acceptance cohort remains separate, with earliest possible completion `2026-12-13T02:00:52Z`; this campaign does not declare it accepted.
