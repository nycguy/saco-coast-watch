# Campaign IV Owner Report

## A. Data recovery

The eligible NOAA Portland, USGS Camp Ellis, and NDBC 44007 archive chunks were independently retrieved from the authorized DATA-003 Drive handoff and verified against its manifest. Reassembled archive hashes, chunk hashes, and the independent benchmark calculation are recorded in `evidence/ENG-005-FULL-HISTORICAL-VALIDATION.md`. Raw archives remain outside Git. UNE packages were not read, copied, or published because reuse authorization remains unresolved.

## B. Application functionality

The next-generation development product now publishes full NOAA observations and astronomical predictions, full eligible USGS and NDBC derived products, 98 threshold episodes, 54 descriptive clusters, descriptive/temporal statistics, January 2024 reconstruction context, source provenance, and a 2,832,571-row gzip CSV export. The explorer, comparison view, accessible tables, and export metadata are isolated under the Coastal Intelligence Platform namespace. Existing SacoCast functionality remains unchanged.

## C. Scientific validation

Threshold equality, quality filtering, gap handling, station scope, time handling, datum rejection, source-native roles, export integrity, and UNE exclusion are covered by deterministic tests. The recovered archive independently reproduces the January 10 and January 13 Portland, Camp Ellis, and NDBC benchmark values. No trend, damage, forecast-skill, flood-probability, or cross-datum claim is made.

## D. Engineering

Added the reproducible full-archive builder, source-native historical contracts, derived products, export/provenance sidecars, artifact integration, explorer/comparison UI, tests, and campaign evidence. No production deployment, Worker/D1 write, schedule change, subscriber mutation, or notification occurred.

## E. Product differentiation

SacoCast remains the convenient local monitoring and regional-context product. The next-generation product retains its separate namespace and adds research-oriented historical exploration, comparison, provenance, and future GIS/verification extension points. Shared contracts and publication patterns do not merge the product identities.

## F. Saco Pilot 01 readiness

Datum-aware AOI, terrain, road-profile, connectivity, scenario, and historical-evidence contracts are recorded as dependencies. No final AOI polygon, terrain raster, road low-point product, or operational flood layer was invented or published.

## G. Release readiness

Eligible historical capability is M7-development-ready for this branch: full archive products, independently reproduced benchmarks, provenance, export, regression coverage, and browser validation are complete. UNE remains M4, forecast verification M3, impact library M4, and Saco Pilot GIS M3. Production M8 is not authorized; owner authorization is required for any deployment.

## H. GitHub

Starting SHA: `4175725806493806644e5b38c4150eb18bbc7f89`. Implementation checkpoint: `cd98522f49aac859d42371d54af90bd1722eb0c6`; evidence checkpoint: `4f379b726cc6ea40fb1d7cde0be8670c7ae584df`; final branch head: `8a585864b55af207711d03a11a9c4a5fa7e62740` (coverage-label polish). DATA-003 source ref: `1e2e2d588d060c1097cbd69a0604f167ab1f4ec8`. The Campaign IV branch remains isolated; deployment was not performed.

## I. Continuation

Resolve UNE reuse authorization, Camp Ellis datum mapping, and NDBC missing-month availability; then continue with cited impact evidence, fixture-only analogs, and GIS contracts as dependencies become available. Do not merge or deploy this branch.

## J. Execution

Active execution time was not instrumented independently, so no duration is claimed. Execution concluded at this checkpoint after implementation, deterministic testing, browser validation, and durable-record preparation; it did not conclude because of a production or platform failure.
