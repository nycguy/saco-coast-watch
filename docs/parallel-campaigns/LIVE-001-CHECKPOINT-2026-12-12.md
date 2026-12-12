# LIVE-001 durable checkpoint

Recorded on branch `research/coastal-operational-sources` after the expanded
NERACOOS ERDDAP requirement.

- Implementation/evidence commit: `506cf8467bd916a846238bf7d9a9b8bff87a0208`
- Baseline: `4175725806493806644e5b38c4150eb18bbc7f89`
- Catalog archive SHA-256: `1a2b7d10dd5c336c58e87f31cff02aa530692c0018af146491ce1a9fcf740cd5`
- Qualification archive SHA-256: `14677adee5b4a338f31468022124e99cb21428dd0bf3ad2acc63155d33914ebf`
- Nomogram/licensing record SHA-256: `75ce52614d26b7afba448e385ec8d452bb1e20fa4b158b9f3bef1d18b0d87825`
- Original LIVE-001 evidence SHA-256: `a7c1ad46eec02331ae6d4a1dfb16a743279c7507d711881177f1c41ea0771594`

## Verification

- `python3 -m unittest discover`: 329 passed.
- `python3 -m unittest -v tests/test_coastal_operational_adapters.py`: 14 passed.
- Node test suite: 261 passed.
- Artifact assembly, schema and critical-contract checks: passed.
- `git diff --check` and Python byte-compilation: passed.
- Full `scripts/validate-local.sh`: exits nonzero only at browser smoke because
  the managed Chromium executable is absent at
  `/home/agent/.cache/ms-playwright/chromium-1234/chrome-linux64/chrome`;
  this environment blocker is recorded in the validation log and is unrelated
  to the adapter tests.

## Qualified live evidence

The NERACOOS catalog returned 285 active datasets. Actual current observations
were retrieved for both UNE Spotters, B01 waves/meteorology/surface currents,
and Hohonu Scarborough, Adams Point and Squamscott Mouth gauges. The
`USGS_tide_Saco_ME` catalog entry returned HTTP 404 for its requested data
endpoint and remains unavailable. The full catalog, representative records,
metadata, QC/datum/licensing fields and query failures are in the evidence
archives named above.

The nomogram review found a public 2009 NOAA technical attachment and a 2008
Journal of Ocean Technology article. The historical method is semi-empirical;
the exact fitted splash-over coefficients and machine-readable calibration rows
are not published in the accessible sources. No nomogram warnings or invented
coefficients were implemented.

## Coordination and scope

Private Drive archive copies were uploaded and verified:

- `https://drive.google.com/file/d/1Oz3Ol2Q-v7wv1sgaaH2Xpl3cHaMXRc_4/view`
- `https://drive.google.com/file/d/1EmkbGAO9RQZJi4DSApKZDWS7in-AZiod/view`
- `https://docs.google.com/document/d/18lGRVV_9OyTm4CwfztCk1dmviuNkT0ba/edit`

No production data, schedule, Worker/D1 resource, notification, frontend,
merge or deployment was changed. The master `ops/project-coordination` register
was not accessible by the connected GitHub identity or available ChatGPT Space;
no substitute register was edited. A coordinator with register access must
apply the task-only register update using this checkpoint and the final branch
SHA. UNE-001, SCI-001 and FCST-001 should consume this durable record for
coordination.
