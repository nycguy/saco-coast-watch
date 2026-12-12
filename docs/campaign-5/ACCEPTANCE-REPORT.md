# ENG-006 Campaign V acceptance report

Date: 2026-12-12 UTC
Branch: `implementation/coastal-platform-campaign-5`
Product: `coastal-intelligence-platform`
Boundary: nonproduction development candidate; zero recurring cost

## Outcome

The integrated development candidate is verified for the qualified scope. The approved hybrid interface is live in the isolated platform artifact: Signal Board for current evidence, Coastal Outlook for native forecast guidance, Coastal Atlas for qualified geographic intelligence, and Evidence Ledger for historical events and permission-cleared impact evidence. SacoCast remains independent.

Preview: [Cloud preview portal](https://f7806f73276081919ed07fa286eb353c--8765--preview.chatgpt.site/)

## Acceptance evidence

- Historical intelligence: the existing 937,688-row qualified observation contract, 98 threshold episodes, 54 descriptive clusters, comparison/statistics/export products and provenance remain in the artifact.
- Operational data: NERACOOS ERDDAP qualification retains 285 catalog datasets; both eligible UNE Spotter IDs are shown as source-native representative observations. Restricted UNE Box data remains excluded.
- Geographic data: terrain collar metadata, coverage masks, native road elevation profiles, USGS 3DHP flowlines and NOAA ENC infrastructure are included. The Atlas explicitly withholds floodwater, runup, property, closure and safety claims.
- Impact evidence: the 16-record permission-cleared library is surfaced in the Ledger with event, place precision, reported fact, uncertainty and rights state.
- Forecast verification: the no-claim state is retained because the independent inventory has zero eligible pairs.
- Integrity: the artifact has 50 JSON/GeoJSON datasets, each with byte size and SHA-256 in `data/publication-manifest.json`; the app verifies the manifest and has bounded last-known-good recovery.
- Schema regressions: the SacoCast validation artifact was rebuilt and `scripts/verify_site_artifact.py dist` passed for both `data/coastal-intelligence.json` and `data/locations/v1.json` contracts.

## Test evidence

| Area | Result |
| --- | --- |
| Python unit/regression/integration/scientific/security/governance suite | 345 passed |
| Node and alert tests | 261 passed |
| SacoCast assembled-artifact schema validation | Passed |
| Campaign V integration tests | 5 passed |
| Desktop browser navigation and source dialogs | All six views; no failed requests or page errors |
| Mobile browser acceptance | 390px viewport; no horizontal overflow; Signal/Atlas/Ledger screenshots captured |
| Browser visual evidence | `docs/campaign-5/evidence/campaign-v-*.png` |

## Prioritized remaining-defect register

1. **High — GIS exact AOI reproducibility gate remains blocked.** The verified INFRA-004 archive handoff is present and checksum-documented, but the exact source-materialization pair required by GIS-005 is not available in this checkout. The application keeps the terrain products visibly bounded and does not claim reproducibility.
2. **Medium — QA-001 independent harness was not available.** The QA assignment was consumed, but no independent final qualification result was present to run or attach. This report is not a QA-001 release claim.
3. **Medium — operational refresh is intentionally not scheduled.** NERACOOS/Spotter values are qualified captured evidence; the candidate has no recurring runner, notifications, or production feed writes.
4. **Low — map projection remains text/vector-first for GIS research products.** The Atlas presents qualified source inventory and existing public geometry; projected terrain/hydrography overlays remain lazy-loadable research inputs until the AOI gate is cleared.

No production-blocking defect was found inside the verified scope. The first two items are genuine qualification blockers for stronger scientific/release claims, not reasons to widen the deployment boundary.
