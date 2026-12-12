# QA 001 owner report

QA-001 delivered an independent executable qualification harness and ran it against the current assembled SacoCast artifact. The result is a durable blocked checkpoint, not final release qualification.

## Completion summary

- Branch: `research/coastal-platform-release-qualification`
- Harness commit: `885340b1a93e35599d052283d6334b180b29f1e7`
- Final remote checkpoint: `315864ff4f0930b9118bf7e591fffe7eb6abd556`
- Baseline: Campaign IV `4175725806493806644e5b38c4150eb18bbc7f89`
- QA unit tests: 4 passed
- Existing suites: Python 315 passed; Node/Worker 261 passed
- Artifact verification: passed
- Independent static findings: 19 P1
- Browser passes: tide/briefing, responsive/accessibility, weather alerts, Camp Ellis, coastal intelligence, push UI and location/marine
- Browser failures: map external tiles `0/18`, 98.71% blank pixels; EastCast Leaflet initialization timeout
- Production or deployment state changed: no
- Recurring cost added: no

## Deliverables

- `qa/release_qualification.py`: artifact, PWA, science, geography, integrity, privacy, workflow, accessibility, offline and budget probes.
- `qa/failure_model.py`: deterministic all-or-nothing publication and last-known-good failure model.
- `qa/test_release_qualification.py`: synthetic regression tests for missing assets, registry mismatches, PWA identity and failure injection.
- `qa/run_release_qualification.py`: executable gate runner and JSON evidence writer.
- `docs/qa-001/RELEASE-QUALIFICATION.md`: framework, gate matrix, defect register, acceptance gates, integration instructions, cost budget and rollback.
- `docs/qa-001/evidence/release-qualification.json`: machine-readable run evidence.

## Decision

QA-001 is `release_blocked`. The highest priority fixes for ENG-006 are the location registry join mismatch and the absent main-PWA offline shell/data path. Floating workflow action versions, EastCast’s external executable Leaflet dependency, managed-browser version drift and external map tile failure remain qualification gates. No release, merge, deployment, production data write, notification or schedule change was performed.

## Next action

ENG-006 should integrate the QA harness without rewriting it, resolve the P1 findings, rerun the exact commands in the release qualification document, and request independent review of the new evidence. Physical iPhone Safari/VoiceOver and the 72-hour operational cohort remain separate gates.

