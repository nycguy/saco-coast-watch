# ENG-007 consolidated release readiness report

Date: 2026-12-12 UTC  
Branch: `implementation/coastal-platform-campaign-6`  
Candidate boundary: isolated nonproduction Campaign VI PWA; zero recurring cost

## Outcome

The independently executable Campaign VI engineering scope is qualified for
nonproduction review. The candidate is not production-ready because owner
device acceptance, exact private AOI reproducibility, independent QA closure,
OPS-001 observation and scientific gates remain open. No production deploy,
Worker/D1 mutation, subscriber enrollment, VAPID change, schedule activation or
live push was performed.

## Closed in this checkpoint

- Eastern Time is consistent across platform human-facing tables, charts,
  history and threshold notification text through the shared
  `America/New_York` formatter with explicit EST/EDT labels. Machine records
  remain UTC.
- EastCast now boots from repository-vendored Leaflet JavaScript and CSS;
  CDN failure can no longer prevent initialization. Campaign VI’s atlas
  remains vector-first with an accessible feature-list fallback and no remote
  basemap dependency.
- All GitHub Actions references are pinned to immutable commit SHAs. The
  nonproduction review-artifact workflow is manual-only and uploads a static
  candidate; it does not deploy Pages or establish a recurring job.
- Ferry HLS capture is isolated to the official stream, retries once for
  bounded segment rollover, deletes partial output, and publishes unavailable
  rather than substituting a poster or another source. A live probe succeeded
  on this checkpoint; Abellona remains a live embed without copied imagery.
- A dependency-free artifact qualification script verifies local assets,
  publication hashes, PWA identity, Eastern display, push-only worker
  boundary, public location registry and absence of private GIS storage URLs.
- QA-001 reconciliation records which historical findings apply to Campaign
  VI and which target the retired location/offline-cache contract. It does not
  relabel developer tests as independent QA.

## Qualification evidence

| Surface | Result |
| --- | --- |
| Python regression/security/data contracts | `python3 -m unittest discover -s tests`: **354 passed** |
| Node/Worker contracts | `node --test tests/*.mjs alerts/test/*.test.mjs`: **271 passed** |
| Syntax | Platform, shared formatter, notification modules and service worker: **passed** |
| Platform artifact | Offline build: **50 datasets**, publication hashes and required assets qualified |
| Independent artifact check | `scripts/qualify_campaign6_release.py`: **qualified**, 50 datasets / 8 public locations |
| Campaign VI browser smoke | **passed** at 320/375/390/430/768/1440 CSS px using repository-managed Chromium |
| EastCast browser smoke | **passed** on mobile and desktop with local Leaflet assets |
| Regression browser suite | Tide/OFS, responsive/accessibility, weather alerts, Camp Ellis, coastal intelligence, EastCast, push UI and location/marine checks: **passed** |
| Webcam source probe | Ferry HLS `ok`; Abellona `live_embed`; no copied Abellona image |
| Full local validator | All unit, Node, syntax and artifact stages passed. Its legacy `map_smoke.py` remains blocked by zero remotely loaded basemap tiles in this environment; current Campaign VI vector-first map smoke passed separately. |

## Remaining release gates

1. GIS-005 still has 19 exact candidate-resident matches, one resident
   `road-elevation-profiles.csv` checksum mismatch and seven branch-resident
   omissions. The exact INFRA-004 private AOI archive was verified by the
   owner’s Drive manifest but could not be downloaded into this environment:
   signed-storage requests are rejected by the execution network proxy. No
   private bytes or substitute geometry were committed.
2. QA-001’s original independent report remains `release_blocked` for its
   pre-Campaign-VI artifact. The Campaign VI reconciliation is complete, but
   owner QA must accept the applicability mapping.
3. Physical iPhone, Safari Home Screen, VoiceOver, locked-device Notification
   Center and real push receipt remain owner-assisted. The procedure is in
   `PHYSICAL-IPHONE-ACCEPTANCE.md`.
4. NOTIFY-002/003/004 are reconciled as follows: existing Worker/D1 and
   migrations are retained and covered by the full Node suite; NOTIFY-003 is
   local metadata/freshness/maturity contract-qualified; NOTIFY-004 remains
   integrated release/owner approval rather than live delivery. No enrollment,
   secret, D1 or Worker mutation occurred.
5. OPS-001, production webcam freshness and SCI-002 research gates remain
   outside this isolated candidate. No scientific capability was promoted to
   unblock qualified application behavior.

## Review handoff

See `HOSTED-REVIEW-CANDIDATE.md` for the manual static-candidate workflow and
local HTTP review command, and `PHYSICAL-IPHONE-ACCEPTANCE.md` for the owner
device procedure. Any hosted review remains nonproduction and must not be
promoted to Pages or production without separate owner authorization.
