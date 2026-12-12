# Campaign IV Owner Report

## A. Data recovery

No raw Phase II package was recovered from accessible repository or Drive locations. Package A-I hashes and exact access limitation are in `DATA-HANDOFF-REGISTER.md`. Actual data available to the implementation is the existing bounded NOAA Portland event library, bounded Camp Ellis context, and existing source registries. The newly derived catalog contains 768 qualified observations and 10 episodes.

## B. Application functionality

The next-generation development product now publishes compact Portland historical catalog/statistics products, a threshold explorer, an event comparison view, and accessible tabular alternatives. Existing event records provide bounded January 2024 context. UNE, forecast, impact, and terrain features remain explicitly gated where authoritative data or rights are absent. Existing SacoCast functionality remains unchanged.

## C. Scientific validation

Threshold equality, quality filtering, gap handling, station scope, time handling, and datum rejection are covered by deterministic tests. The retained January peaks are reported as 30-minute repository observations, not as the finer-resolution research handoff benchmarks. No trend, damage, forecast-skill, flood-probability, or cross-datum claim is made.

## D. Engineering

Added the catalog derivation and data-contract modules, compact products, artifact integration, explorer/comparison UI, tests, and campaign evidence. Full prescribed local validation passed: 315 Python tests, 261 Node tests, syntax/artifact checks, responsive/accessibility checks, and pinned Chromium smoke. Screenshots are in `evidence/`. No production deployment, Worker/D1 write, schedule change, subscriber mutation, or notification occurred.

## E. Product differentiation

SacoCast remains the convenient local monitoring and regional-context product. The next-generation product retains its separate namespace and adds research-oriented historical exploration, comparison, provenance, and future GIS/verification extension points. Shared contracts and publication patterns do not merge the product identities.

## F. Saco Pilot 01 readiness

Datum-aware AOI, terrain, road-profile, connectivity, scenario, and historical-evidence contracts are recorded as dependencies. No final AOI polygon, terrain raster, road low-point product, or operational flood layer was invented or published.

## G. Release readiness

Bounded historical capability is M6. UNE remains M4, forecast verification M3, impact library M4, and Saco Pilot GIS M3. M7/M8 gates remain open; owner authorization is required for any deployment.

## H. GitHub

Starting SHA: `afef969b6ff329846a3a14a28637159dbfd0845b`. Source refs: UNE `63ad7ddd8e93f5fdb74df9c8be9ba615fdcef279`; terrain `ff85378aabd15619322e100f60501bccd0fdfafc`. The Campaign IV branch is local pending the final checkpoint and branch-push result. Final SHA will be recorded in `CAMPAIGN-STATE.json` and `PROJECT_STATE.json` after commit.

## I. Continuation

Recover packages A-I through an authorized durable handoff, expand the full qualified archive, verify January benchmarks, then implement cited impacts, fixture-only analogs, and GIS contracts as dependencies become available.

## J. Execution

Active execution time was not instrumented independently, so no duration is claimed. Execution concluded at this checkpoint after implementation, deterministic testing, browser validation, and durable-record preparation; it did not conclude because of a production or platform failure.
