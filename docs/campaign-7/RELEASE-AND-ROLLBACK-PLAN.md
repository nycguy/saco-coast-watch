# Campaign VII release and rollback plan

This plan is prepared only. No production action is authorized by ENG-008.

## Later release prerequisites

- owner accepts the consolidated matrix and the exact candidate;
- independent QA-001 applicability review is accepted;
- physical iPhone Safari/Home Screen/VoiceOver evidence is named and passed;
- NOTIFY-004/005 owner-controlled delivery gates pass without production test
  leakage;
- OPS-001 reaches 72 actual hours with all failed/missing/cancelled outcomes
  reviewed;
- SCI-002/GIS-005 gates are independently accepted for any promoted feature;
- a separately authorized release runs the existing read-only live preflight,
  pinned tests, artifact verification, Pages/live checks and guarded Worker
  procedure.

## Candidate rollback

The static candidate is immutable and isolated. Remove or expire the review
artifact/preview, or serve the prior verified candidate SHA. No subscriber,
VAPID, Worker/D1, Pages, schedule or production data rollback is needed.

## Production rollback if separately authorized later

Use the existing owner-controlled Pages and Worker rollback procedures, pin the
prior verified application/data revisions, verify live assets and health
read-only, and preserve the current data-delivery LKG. Never force-push a
coordination or production branch, rotate VAPID keys, or delete subscriber
records as a rollback shortcut.
