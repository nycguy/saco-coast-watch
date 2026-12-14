# ENG-009-P5-A-R1: Campaign VIII candidate manifest identity correction

**State:** READY, pending controlled native admission.

**Executor:** Retained repository-bound native Codex Cloud, GPT-5.6 Luna High, Standard included usage only.

**Reviewer:** Regular Chat GPT-6.2 High.

**Repository:** nycguy/saco-coast-watch

**Branch:** implementation/coastal-platform-campaign-8

**Engineering baseline:** 707725db3d1c33a699c494d648b2d7f606c38a6d

**Original immutable product:** 1f3e724c6da10d8b564c4f0a42bc6bf74a598b9a

**Frozen scientific input:** 9cf8348035369f4a9499f7f269b07186f9601614

## Confirmed defect

The retained Campaign VIII candidate includes manifest.webmanifest with SHA-256 dbf1f23d45fddf379b311da3aefdb55040f7aec1797879f25a2577fde057d4db.

These 756 bytes exactly match the immutable platform/manifest.webmanifest, whose name is SacoCast Coastal Intelligence · Campaign VII Review.

The generic platform builder copies this manifest unchanged, and the Campaign VIII builder does not apply a campaign-specific branding override.

## Permitted correction

Make the smallest candidate-specific change in scripts/build_campaign8_candidate.py so the emitted Campaign VIII web manifest name is:

SacoCast Coastal Intelligence · Campaign VIII Review

Preserve short_name unless independently established that a different short_name is required. The existing SacoCast Review is acceptable.

Do not modify the shared platform manifest, generic Campaign VII build identity, root legacy manifest, HTML titles, application JavaScript, PWA id, start_url, scope, display, colors, icons, service-worker registration, notification behavior or scientific inputs.

A narrowly scoped candidate qualifier assertion and focused regression tests are permitted.

## Required validation

1. Reproduce the incorrect name from the exact prior candidate or original immutable build.
2. Demonstrate that the corrected Campaign VIII builder emits the exact intended name.
3. Compare parsed original and corrected manifests; only the name field may differ.
4. Demonstrate that the generic Campaign VII/platform build retains its original manifest bytes and identity.
5. Add a negative control proving that a Campaign VIII artifact carrying the old Campaign VII manifest name is rejected.
6. Build the corrected candidate from an actual clean immutable checkout. Record the real HEAD, tree, build invocation, exit and qualifier result.
7. Reconcile all 99 datasets and frozen scientific asset hashes; explain every generated metadata difference.
8. Verify that no unrelated product source or behavior changed.

## Transport reconciliation

If the corrected candidate passes, generate its new deterministic local transport archive and authoritative file inventory using the accepted P5-A packaging procedure, with explicit new candidate identity pins.

Preserve the original P5-A archive and evidence. Do not overwrite old artifacts or weaken their original expected hashes.

Record the corrected candidate ID, source commit, manifest hashes, complete inventory digest, archive SHA-256 and exact extraction result.

Do not assume the same candidate ID or prior review evidence proves byte identity of the corrected build.

## Boundaries

No browser launch required. No equivalent P4 tests, CSS correction, map lifecycle patch, installation, hosting, preview activation, access changes, network exposure, real notification, spending or production action.

Private HTTPS remains separately blocked. This correction does not establish physical iPhone installation behavior.

Publish exact scoped code, tests and sanitized evidence to the assigned nonproduction branch. Return the exact checkpoint for independent review.

On terminal completion, Jarvis must reconcile the result and advance the next eligible authorized assignment without another routine owner prompt. If no eligible work remains, surface the exact transport prerequisite rather than manufacture another local task.

User-facing scope is the manifest full name only. The separate shared HTML uses prior-campaign wording; record as observed, don't edit it in this assignment. Document an actual clean post-change revision and label any held successor. No equivalent local loops.
