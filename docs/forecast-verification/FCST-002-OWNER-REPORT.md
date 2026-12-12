# FCST-002 owner report: bounded prospective collection

Status: checkpoint completed with recurring-schedule scope explicitly blocked.

Branch: `research/coastal-prospective-capture`

Baseline: `f2068a4befe93a0ba1c47f06830f70c99ba73cce`

## Actual execution

The new runner executed a real bounded capture on 2026-12-12 in the Codex
environment. Collection ID: `fcst-002-20261212T135720Z`.

| Source | Result | Native scope |
| --- | --- | --- |
| NWS GYX grid `70,49` | 200; 12 wave-height intervals | Native grid guidance, metres, issued `2026-12-12T11:19:10Z`; not a beach or gauge forecast |
| NWS GYX RR9 | 200; 72 Camp Ellis total-water intervals | Native `CAMP_ELLIS_SPLASHOVER`, feet MLLW, issued `2026-12-12T12:12:00Z`; components are not inferred |
| NOAA CO-OPS `8418150` | 200; 139 observations | Portland water level, feet MLLW, source `q` flags preserved; latest retrieved observation was `2026-12-12T13:48:00Z` |
| NERACOOS B01 | Not attempted in default run | LIVE-001 public qualification is retained; source-specific ERDDAP/QC adapter remains optional and is not silently substituted |

Raw source SHA-256 values are recorded in the compact evidence and private
bundle. The public evidence contains normalized government-source records and
does not contain private provider identifiers or raw private storage metadata.

The run produced 278 forecast/observation candidate comparisons and zero
eligible pairs. Rejections preserve the reason; the primary rejection is
geographic identity mismatch between Camp Ellis/GYX forecasts and Portland
8418150 observations. No Camp Ellis cross-datum pair, astronomical prediction,
NERACOOS station substitution or accuracy claim was created.

## Controls and recovery

The implementation in `scripts/prospective_forecast_collection.py` enforces:

- declared six-hour cadence;
- 90-day rolling retention;
- at most 500 forecast runs and 25 MiB normalized data;
- 20 MiB total raw data, 512 KiB per response, eight request attempts per run,
  120 seconds execution time and one retry per request;
- HTTPS-only requests, source-specific failure outcomes, a three-failure stop,
  an exclusive lock, atomic writes and deterministic deduplication;
- separate raw files with ordered <=20 MiB chunk hashes;
- checksum ledger plus independent local verification;
- prior native records retained on cap/failure, with no synthesized
  last-known-good values.

The private raw bundle was independently retrieved after upload. Provider
metadata reported owner-only visibility, 33,725 bytes, and SHA-256
`d72d824958a969a8eaff2dc676c1c2183e528e1524106d2c0cb20311c31e6880`, matching
the local bundle. The private Drive object is intentionally not identified in
this public report.

## Schedule and production boundary

`.github/workflows/fcst-002-research-capture.yml` is manual-only and runs on
the research branch with read-only repository permission. It runs the focused
tests, performs one bounded capture, and uploads only compact evidence with a
seven-day workflow-artifact retention. It has no `schedule` trigger. GitHub
Actions scheduled workflows are evaluated from the default branch; enabling a
recurring trigger here would not be a reliable research schedule, while
adding one to `main` would violate FCST-002. A separate research-only runner or
repository would require a further owner-approved isolation/quota decision.

The attempted remote activation was verified with `gh workflow run
fcst-002-research-capture.yml --ref research/coastal-prospective-capture`; the
GitHub API returned `404 Not Found` because this branch-only workflow is not
registered from the default branch. This is a platform registration blocker,
not a capture failure. The local execution above is the actual collection run;
no remote scheduled run is claimed.

No production schedule, `main`, Worker/D1, Pages deployment, subscriber,
notification or OPS-001 acceptance-monitoring state changed.

## Verification evidence

- Focused deterministic suite: 17 tests passed, including the new FCST-002
  collector tests plus the existing archive and verification tests.
- Collection checksum verification: passed; raw and normalized files verified.
- Actual source capture: passed for both NWS products and NOAA CO-OPS.
- Actual private retrieval: passed with matching byte count and SHA-256.
- Compact evidence: `evidence/FCST-002-CAPTURE-2026-12-12.json`.
- No forecast accuracy or event-skill acceptance: correctly not qualified;
  independent compatible observations and event-level sample requirements are
  not yet met.

Next step: retain the manual-only research path, or obtain a separate explicit
owner decision and verified free/private runner before any recurring schedule
is enabled. Do not alter production schedules to accomplish that step.
