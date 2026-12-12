# UX-004 preservation matrix

UX-004 is an isolated development-only shell. It does not replace the SacoCast production route, modify `js/`, `dist/`, Worker/D1 code, schedules, subscribers, or notification delivery.

| Existing capability | Unified surface | Preservation / boundary |
| --- | --- | --- |
| Current conditions and source freshness | Signal Board | Portland water level, Camp Ellis native gage height, publication state and explicit alert retrieval state remain visible. Variables are not merged. |
| Coastal outlook | Coastal Outlook | NWS GYX/70,49 wave guidance is displayed as official future guidance in native units. It is not plotted against Portland water-level thresholds. |
| Historical event library | Evidence Ledger | Retained Portland catalog and observed event rows remain available. Episode category and highest observed severity are displayed separately. |
| Geographic context | Coastal Atlas | MGS shoreline proxy, ANZ154 marine zone, NWS grid polygon and station references use captured coordinates and source semantics. Unqualified Camp Ellis geometry is not invented. |
| Source and integrity disclosure | Source dialog and inline rows | Every data-bearing surface exposes source role, timestamp, scope and an explicit missing/stale/unavailable state. |
| Monitoring preferences | Monitor | Local browser-only preference preview. No permission request, enrollment, delivery, subscriber, Worker or D1 behavior is connected. |
| Production SacoCast | Existing application | No production files or route behavior are changed by UX-004. Integration remains separately gated. |
| Research scenarios | Science | Empty/research-only state remains visible until owner-authorized scientific inputs, CRS/datum, calibration and validation exist. |

## Known open gates

- Physical iPhone Safari safe-area, VoiceOver and touch-comprehension checks remain unverified.
- Participant usability testing remains unperformed and unauthorized.
- Public launch geography, camera/archive rights, notification policy and research scenario availability remain owner decisions.
- Vector-only atlas rendering intentionally has no remote basemap dependency. A later integration may add a qualified basemap under the same failure and text-index contract.
