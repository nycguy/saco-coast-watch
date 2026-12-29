# Coastal alert deduplication — ISSUE-018

## Root cause

The NWS point and marine active-alert requests were normalized independently and then concatenated by `derive_event_state()`. The same Small Craft Advisory could therefore survive as two official products in Automatic Event Focus, even when both feeds carried the same NWS product. The presentation layer also rendered the full headline, description, and instruction as one repetitive paragraph.

## Fix

- Normalize CAP/NWS product identifiers, URLs, geographic metadata, and product content.
- Consolidate point and marine products after each feed's existing validity, cancellation, and applicability checks. A shared authoritative product ID is preferred, but explicit conflicting coverage still prevents a merge. Without an ID, the event, exact valid interval, geographic coverage, and full product content must match.
- Keep the canonical product in its first feed collection and retain all source labels and valid official URLs on the merged record. Source failures and malformed/expired products remain fail-closed and are not replaced with old data.
- When no authoritative ID is present, also require matching machine-readable NWS identity fields; products with different parameters, severity, urgency, certainty, or response metadata remain separate.
- Add a presentation-layer guard for legacy or hand-built snapshots, preserve warning/watch/advisory sorting, and render concise effective/expiration/location/fact summaries with an accessible expandable full-text disclosure and touch-sized controls.
- Initialize generated disclosures through the shared ARIA/chevron behavior and assert the expanded state in browser regression coverage.
- Bump the static asset release marker to `20261229-alert-dedup-1`.

## Evidence

- Assignment: [GitHub issue #18](https://github.com/nycguy/saco-coast-watch/issues/18)
- Code candidate reviewed: `1fb6e1de54ef91f5e77a8a4e6e8114a0e0fa6bd3`; independent review requested changes, which were addressed in the follow-up.
- Deterministic Python suite: 222 tests passed.
- Deterministic Node/Worker suite: 36 tests passed; all JavaScript syntax checks passed.
- Assembled validation artifact: built and verified successfully.
- New regression coverage includes the December 29 duplicate Small Craft Advisory, authoritative-ID and fallback dedupe, geographic boundaries, different overlapping validity periods, malformed/expired products, missing collections, and source failures. Browser fixture coverage asserts one card, both official links, key wind facts, and expandable full text.
- The repository's prescribed browser smoke runner was attempted. It could not bind its local server because this managed environment denies socket creation (`PermissionError: [Errno 1] Operation not permitted`) on both the configured `8765` port and an alternate port; the Cloud browser also rejected local/file URLs. No browser smoke result is claimed from this environment.

## Release status

No production release is claimed in this report. The release PR and independent review remain required before any merge. If merged under the repository release policy, verify the live Pages site shows one Small Craft Advisory and keeps unrelated official alerts visible.
