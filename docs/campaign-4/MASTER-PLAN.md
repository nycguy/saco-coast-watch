# Campaign IV Master Plan

Campaign IV extends the development-only `coastal-intelligence-platform` from the latest Campaign III implementation baseline while preserving the production SacoCast application, Worker, D1, schedules, subscriber records, and acceptance cohort.

## Baseline and boundaries

- Repository: `nycguy/saco-coast-watch`
- Campaign III implementation baseline: `afef969b6ff329846a3a14a28637159dbfd0845b`
- Campaign III listed prior checkpoint: `dbc69f330a44b68503529855c188f99bd562fa1e`
- UNE Phase II source: `63ad7ddd8e93f5fdb74df9c8be9ba615fdcef279`
- Terrain Phase I source: `ff85378aabd15619322e100f60501bccd0fdfafc`
- Engineering framework pin: `4d4b7f0b022bd57490c76cf6db98484486ec91d0`
- Campaign IV branch: `implementation/coastal-platform-campaign-4`

No research branch was merged wholesale. The first integration uses the existing bounded NOAA event library and adds reproducible compact products, explicit contracts, and tested UI views. Raw research archives remain outside routine mobile delivery and are not redistributed.

## Execution order

1. Recover and checksum research packages where authorized access exists; record exact failures.
2. Define versioned station, event, observation, quality, provenance, datum, and publication contracts.
3. Derive and publish the bounded Portland threshold catalog and descriptive statistics.
4. Add event exploration, comparison, January 2024 context, and mobile-accessible tables.
5. Validate source roles, missing data, datum safety, publication integrity, and product isolation.
6. Establish fixture-only UNE adapters, impact/forecast/GIS handoff contracts, and explicit maturity gates.
7. Run repository, artifact, Chromium, responsive, accessibility, and regression validation.
8. Commit a code checkpoint, then commit this durable campaign state. No deployment is authorized.

## Scientific posture

The initial catalog is a qualified, bounded product over four retained NOAA event windows (768 qualified observations, 10 threshold episodes). It is not the complete UNE Phase II archive, a long-term climate record, a storm detector, a damage model, a forecast verification result, or a flood prediction. January 2024 values are shown from the retained repository observations; reported research-package values that cannot be independently verified from accessible source records remain explicitly unintegrated.
