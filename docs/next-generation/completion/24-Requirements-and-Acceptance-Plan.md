# Product Requirements and Acceptance Plan

requirements-traceability-v2.csv assigns NG-001–NG-038 to capability groups and connects their functional, scientific, data, engineering, accessibility, performance, security, failure, dependencies, schemas, experiments and acceptance requirements. The 507-surface register identifies static controls/metrics/details and the runtime registry supplements it. Existing R-001–R-012 are retained first-pass references. A requirement or design document is not a passed test.

| Suite | Required counterexamples and gates |
|---|---|
| Data | Null/nonfinite/999/MM; malformed/naive/future timestamps; wrong station/grid/zone; unit/datum mismatch; quality/provisional flags; stale publication; forecast horizon; HTTP 200 HTML; conflicting same-product revisions; 429/503/backoff |
| Archive | Nominal cycle vs genuine issuance/publication; capture after valid time; retrospective archive vs operational cohort; duplicate weighting; incomplete/missing run; wrong station/datum; sample-size/coverage gates |
| Publication | Corrupt required bundle rejects whole revision; corrupt/missing optional pack keeps base; cross-revision pack rejection; whole LKG age; unsupported version; storage quota; optional outages independent |
| Interface | 17 states, six widths, named controls/visible focus; keyboard range/table/dialog; 200% font stress; 400% zoom and screen reader before release; non-color hazards; deep-link opening and browser-back; no tiny chart ticks; explicit archived/current context |
| Notifications | Mock providers; device/origin/auth; retry/idempotency; failure isolation; quiet hours/DST/expiry; unavailable cannot end; additive migration preserves metrics/channels/sound; global daily/monthly cap and fair delivery |
| Cost | Actual compressed transfer, packed Git growth, indexed rows, CPU/subrequests, mail/push retries, spikes, actual account plan and reserve; stop optional work without paid upgrade |
| Regression | Existing pinned validate-local.sh, artifact allowlist, canonical URLs and every retained useful control; exact source/build revision and live checks only after separately authorized release |

Minimum production evidence: all capability-specific data/science/rights/cost gates resolved; meaningful unit and deterministic integration tests; existing regression suite; six-width and keyboard/accessibility validation; artifact allowlist/diff/security review; rollback rehearsal; owner release authorization. Full WCAG compliance, actual device sound, physical iPhone safe areas and user delivery are not certified by headless tests.

Scientific guardrails are release vetoes: preserve Portland 12/13/14 ft MLLW, never sum offshore waves into water, never decompose RR9, never transfer regional data to properties, never use missing data as safe, never invent historical forecasts. Advanced blocks must not delay independent S1 changes.
