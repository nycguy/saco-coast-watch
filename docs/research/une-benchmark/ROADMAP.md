# SacoCast enhancement roadmap from UNE-002

This is a planning artifact, not an implementation authorization. Machine-readable task traceability is in `ROADMAP.json`; evidence and rights fields are in `SOURCE-INVENTORY.json` and `EVIDENCE.json`.

## Sequence

### 0. Preserve evidence and gates — UB-01

Keep the source registry, provenance, rights gate, allowed-path check and deterministic fixtures as a small reusable foundation. Extend existing INTEL-001–032 and the current SacoCast architecture rather than creating a new intelligence platform. Acceptance: `python3 docs/research/une-benchmark/validate_evidence.py`, plus an independent exact-commit review.

### 1. Contract only the sources that qualify — UB-02

Run a fresh, bounded, read-only contract check for NOAA CO-OPS/NDBC/STOFS/GFS-Wave, NWS, USGS and NERACOOS candidates. Record station/deployment identity, units, datum/sensor-zero, QC, issue/valid semantics, cadence, delay, retention, terms, attribution, CORS/auth and rate limits. A visible endpoint is not automatically reusable. UNE Box, CUMULUS, Sofar, ArcGIS and media remain permission-gated until rights are explicit.

### 2. Link out to UNE where it helps, without cloning — UB-03

If stable links and terms permit, provide clearly attributed links to UNE research pages and keep SacoCast’s own presentation distinct. Do not copy UNE UI, code, assets, data or derived products. Browser and device-sized checks belong to a separately reviewable run if the access surface is restored.

### 3. Build the “decision in seconds” layer — UB-04

Enhance the existing app to answer current local conditions, 24-hour change, next 24/72-hour critical windows, event similarity and official warning status. Use a compact provenance panel and explicit stale/error/unknown states. Optimize mobile legibility and accessibility. Measure 10-second answerability and task success before declaring a baseline or target.

### 4. Add storm recap only after science gates — UB-05

Predeclare eligible retrospective/prospective cohorts. Preserve issue/valid times, forecast revisions, alert IDs and source QC. Use unknown/ineligible rather than zero. Do not publish forecast superiority, flood probability, road/property impact or local threshold transfer without independent validation and a fresh science review.

### 5. Add visual/geospatial context only with rights and vertical control — UB-06

Prefer links to cameras/radar/geospatial sources unless reuse is licensed. Document resolution, vertical control, connectivity, drainage/overwash omissions, uncertainty and independent validation. Do not turn an unvalidated bathtub model into a property or road product.

### 6. Alerts last — UB-07

Official warning integration, configurable notifications, subscriber privacy and production workflow changes are outside UNE-002. A future scope must prove duplicate/late/cancel/update behavior in fixtures, establish opt-in/privacy safeguards and obtain explicit production authorization. No smoke notification is allowed here.

### 7. Operate at zero additional cost — UB-08

Use included/public services only. Bound requests, cache within rights, back off on errors, surface stale sources and measure uptime/freshness. No paid fallback, extra account, paid API or unbounded crawl.

## Milestones

| Milestone | Outcome | Gate |
|---|---|---|
| M0 | Evidence and rights contract passes deterministic validation | independent review |
| M1 | At least one official upstream has stable identity, rights, schema, QC and freshness contract | science + rights review |
| M2 | Mobile “current/change/next” task succeeds in measured user test | UX/accessibility review |
| M3 | Storm recap cohort has eligible equivalent pairs and predeclared metrics | independent science review |
| M4 | Alerts or geospatial context are separately authorized, tested and privacy-reviewed | release review |

## Cost, safety and ownership

All roadmap tasks require the permitted path, current branch, exact acceptance command/fixture, and independent reviewer route shown in `ROADMAP.json`. Engineering tasks stay in Codex lanes; scientific calibration and validation stay in Work/science lanes. No item in this roadmap authorizes production, deployment, subscribers, notifications or data redistribution.
