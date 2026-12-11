# Engineering checkpoint — 2026-12-11 coastal intelligence

## State

- Branch: `codex/coastal-intelligence-release-candidate`
- Release-candidate commit: `d01093fd`
- Base production checkpoint: `bd2402c5986ec912743436f06ba32ed026f49992`
- Production deployment: none; the final 72-hour acceptance cohort remains active.
- Earliest acceptance completion: `2026-12-13T02:00:52Z`.
- Recurring cost: unchanged at $0.

## Completed requirements

- Recovered and evaluated prior product assessments, designs, research and
  reliability evidence.
- Implemented a deterministic source-aware coastal intelligence dataset and UI.
- Added NDBC 44007 offshore wave height, periods, direction and qualified
  relative energy proxy.
- Added supported next-24/72-hour Camp Ellis RR9 and regional surf windows.
- Added a non-scoring coastal driver-coincidence timeline.
- Added qualitative context for all ten requested locations, including Hampton
  Beach versus Saco Bay.
- Added source/method/limitation disclosures and explicit unavailable states.
- Extended the independent data publication and assembled-artifact checks.
- Added deterministic unit, malformed/missing/stale, time-window, geographic,
  browser, mobile overflow and regression coverage.

## Research findings

NDBC 44007 is usable as an offshore observation, not a beach breaking-wave
measurement. NWS Coastal York provides regional surf context. NWS Gray RR9 is
point-specific Camp Ellis total water in ft MLLW and does not justify a
tide/surge/setup/runup decomposition. Maine Geological Survey material
supports qualitative jetty, river-mouth, bathymetry and coastal-process
context. Stable machine-readable NWPS/WaveWatch III and USGS TWL coverage for
the requested product were not sufficiently verified, so those sources were
not presented as integrated data.

## Technical decisions

- Derive schema-1 `data/coastal-intelligence.json` from existing snapshots;
  avoid a wholesale rewrite or new service.
- Keep observations, regional guidance, point forecast, derived proxy and
  qualitative geography visibly separate.
- Never publish a composite risk score, beach-specific wave height, flood
  depth or exposure rating without validated local modeling.
- Preserve existing data-delivery integrity, LKG behavior, workflow gates and
  production monitoring.

## Validation

- Python: 198 passed.
- Node/Worker: 31 passed.
- Full local validation completed, including syntax, artifact checks and
  Chromium smoke stages.
- Candidate browser smoke passed at 390px and 1440px; existing Camp Ellis,
  tide/briefing, weather-alert and responsive/accessibility smokes passed.
- Screenshots: `/tmp/sacocast-coastal-intelligence/coastal-intelligence-390.png`
  and `...-1440.png`.
- Browser evidence is simulated iPhone-sized Chromium, not physical iPhone
  Safari or VoiceOver.

## Outstanding requirements

- Wait for and independently assess the existing 72-hour operational cohort;
  do not reset, shorten or hide evidence.
- Reconcile with current `main`, rerun all relevant tests and verify live
  production only if acceptance passes.
- Validate a stable, authoritative nearshore/TWL source before adding
  quantitative beach-level modeling.
- Complete physical iPhone safe-area and VoiceOver review when available.

## Exact next action

After `2026-12-13T02:00:52Z`, inspect `ops-validation/operational-validation.json`
and its preserved cohort evidence. If every acceptance criterion passes, follow
the release procedure in
`docs/COASTAL-INTELLIGENCE-RELEASE-CANDIDATE.md`; otherwise retain the
candidate and document the failed or missing evidence without deploying it.
