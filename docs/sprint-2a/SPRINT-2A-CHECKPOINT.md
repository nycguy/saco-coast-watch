# SacoCast Sprint 2A checkpoint

Status: release-candidate work in progress; not merged and not deployed.

## Branch dependency

Branch: `implementation/sacocast-s2a-location-marine`

This branch was created directly from the final validated Sprint 1 candidate
`0bafd38a08dff59198737017512121bbf54a0051` on
`implementation/sacocast-s1-discovery-clarity`. Sprint 1 remains independently
reviewable and this branch must not be merged back into it.

The implementation checkpoint before this document update is
`f1c6a09ec973e5d0539a5ae6c2fdc15c36319723`; the final branch SHA is recorded in
the release report after the documentation checkpoint commit.

## Implemented

- Versioned public registry: `data/locations/v1.json`.
- Accessible local selector with Ferry Beach as the default and local preference
  persistence. No accounts, address collection, precise device location or
  property coordinates.
- Evidence-backed profiles for Ferry Beach, Camp Ellis, Old Orchard Beach North
  End/Central/Ocean Park, Pine Point, Kinney Shores and Bay View.
- Applicability labels separating Portland regional water levels, offshore buoy
  observations, local-point metadata, regional marine guidance and unavailable
  information.
- Optional browser-direct NWS Gray CWF presentation for verified `ANZ154`, with
  native period labels, source time, wind/gust/seas/Wave Detail/weather fields,
  original-text disclosure and explicit stale/unavailable states.
- Artifact copying and validation for the registry, deterministic unit tests and
  six-width browser smoke coverage.

## Validation evidence

The complete pinned `bash scripts/validate-local.sh` passed on this branch:

- Python: `194` tests, `0` failures.
- Node/worker/alerts: `255` tests, `255` passed, `0` failures.
- JavaScript/module/service-worker syntax: passed.
- Assembled artifact and schema/data-contract verification: passed.
- Existing browser suites: map; tide/OFS and Coastal Briefing; responsive and
  accessibility; weather alerts; Camp Ellis; EastCast; mocked push UI: passed.
- New S2A browser suite: six widths (`320`, `375`, `390`, `430`, `768`, `1440`),
  persistent selection, Camp Ellis safeguards, recent/stale/outage/HTML
  source states and optional-failure isolation: passed.

Representative screenshots are retained at
`evidence/sprint2a/location-marine-390.png` and
`evidence/sprint2a/location-marine-1440.png`.

## Scientific boundaries

Camp Ellis keeps the existing official `CAMP_ELLIS_SPLASHOVER` identity, but its
reference geometry and marine zone remain null/unverified. No coordinates or
boundaries were fabricated. Portland flood thresholds remain 12.0/13.0/14.0 ft
MLLW and are not applied to individual beaches or properties. No local breaking
wave, nearshore transformation, exposure coefficient, wave runup, quantitative
compound flooding or regional-to-property transfer is performed.

The ANZ154 product is regional coastal-waters guidance, not a beach forecast.
Only variables actually present in the product are rendered. A CWF HTTP 200
containing HTML, wrong geography, stale issuance or incomplete identity fails
closed. Optional marine failures cannot block existing core publication data.

## Independent critical review

This is an internal challenge review, not external expert certification.

| Perspective | Finding | Correction or disposition |
| --- | --- | --- |
| Coastal scientist | A selector is useful only if applicability is explicit. | Kept coarse public references, source roles and limitations visible; retained Camp Ellis null geometry. |
| Marine forecast specialist | Native CWF language is safer than invented hourly wave fields. | Preserved named periods and original text; reject wrong zone/product and stale products. |
| Mobile UI/UX specialist | A selector and forecast can add scrolling burden. | Used one compact selector panel, concise period cards and a disclosure for full text; retained existing sea-state hierarchy. |
| Software architect | Per-user upstream proxying and new publication coupling would increase risk. | Used small browser-direct optional module, versioned static registry and no scheduler/publication changes. |
| Production reliability engineer | Optional source failures must not affect the core. | Marine errors are isolated; existing immutable publication, refresh and recovery paths are unchanged. |
| SacoCast product owner | Location choice must answer what actually changes. | The UI states that public metadata, camera links and applicable official guidance change; it does not claim a differentiated local forecast. |

## Deferred or rejected

Deferred: independently verified point grids for profiles other than the existing
Ferry Beach regional reference, additional New Hampshire locations, new archives,
forecast accuracy statistics, Unified Coastal Outlook, Saco River monitoring,
shoreline mapping, new beach connectors, imagery retention, location-specific
notifications, quiet hours, nearshore wave transformation, runup models,
property-level inundation and quantitative compound flooding.

Rejected for this release: fabricated Camp Ellis geometry, Portland-threshold
transfer, inferred breaking-wave height, arbitrary exposure coefficients and
quantitative forecasts from narrative text.

## Operations and release procedure

Expected recurring operating cost is `$0`: static GitHub Pages assets and the
existing independent atomic publication architecture are used. No production
deployment is authorized by this checkpoint.

Review procedure: validate the pinned local suite, inspect the assembled `dist`
artifact, review screenshots and verify the branch SHA. Deployment, when later
authorized, is the existing validated Pages procedure only; rollback is by
restoring the prior approved main/release commit and its artifact. No scheduler,
Cloudflare configuration, subscriber record or production notification is
changed by Sprint 2A.

## Owner decisions still required

1. Approve whether the non-Ferry profiles should remain in the first public
   launch set after physical-device review.
2. Independently verify additional point forecast grids before adding them.
3. Decide whether a future release should ingest CWF server-side through the
   existing atomic publication path; this candidate intentionally does not add
   that coupling.
