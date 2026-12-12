# QA-001 reconciliation for Campaign VI

This record keeps QA-001 independent while mapping its findings to the
Campaign VI artifact. The QA branch remains the owner of the original report;
ENG-007 does not overwrite its evidence or call developer tests independent.

| QA-001 surface | Campaign VI disposition | Evidence |
| --- | --- | --- |
| Location registry mismatch | Not applicable to the current platform surface | `platform/app.mjs` consumes `data/locations/v1.json`; Campaign VI does not load the legacy `data/coastal-intelligence.json` UI contract. |
| Offline PWA cache | Not applicable by approved requirement | Campaign VI is explicitly online-first. `platform/push-sw.js` is push/click routing only, has no `fetch` handler and does not cache coastal data. Missing data stays unavailable rather than becoming stale. |
| External Leaflet boot | Corrected | EastCast now loads the repository-vendored Leaflet 1.9.4 JavaScript and CSS. The Campaign VI platform already loads its local runtime. |
| External map tiles | Corrected for Campaign VI platform; EastCast remains source-linked | Campaign VI atlas is vector-first with no remote basemap dependency and an accessible feature-list fallback. EastCast’s live NOAA/NWS overlays remain explicitly remote official layers and are not treated as local scientific evidence. |
| Floating Actions references | Corrected | All Actions references under `.github/workflows` are pinned to immutable commit SHAs with the release tag retained in a comment. |
| EastCast initialization timeout | Corrected for local dependency failure | Leaflet no longer waits on a CDN. `tests/eastcast_smoke.py` remains the browser qualification for map initialization and responsive behavior. |

The independent, dependency-free artifact check is
`scripts/qualify_campaign6_release.py`. It verifies the assembled artifact’s
local asset closure, publication hashes, PWA identity, Eastern Time display
contract, push-only boundary, public location registry and absence of private
GIS storage URLs. Browser smoke remains a separate qualification layer.

Still owner-assisted: physical iPhone/VoiceOver behavior, real locked-device
push receipt, production source health, and any promotion of research-only GIS
or SCI-002 capability.
