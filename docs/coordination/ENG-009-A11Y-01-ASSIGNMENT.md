# ENG-009-A11Y-01: Accessible evidence table scrolling

Status: bounded Codex assignment registered for planning. GO to queue only. Execution requires the admission checks below. No release authorization.

## Baseline and ownership
Repository nycguy/saco-coast-watch. Assigned branch implementation/coastal-platform-campaign-8. Expected immutable HEAD 42d01e75e11d04f72b26e717f4ab5d0579902843. Recheck HEAD and active writers immediately before admission. If HEAD moved, inspect intervening changes and stop if this work is already covered or ownership cannot be established. Read AGENTS.md, PROJECT_STATE.json, the pinned engineering recovery instructions and SacoCast campaign recovery companion, and the current coordination register and approach. Preserve the branch history.

## Objective and permitted writes
Reproduce the narrow-screen and keyboard behavior of wide research/evidence and history tables in platform/app.mjs and platform/styles.css, including Island View Street. Implement the smallest supported improvement to scrollable regions. Provide a meaningful accessible name, visible focus and an overflow cue when scrolling is needed. Make keyboard scrolling usable and avoid adding tab stops to non-overflowing tables. Re-evaluate after view rendering and resizing without duplicate listeners or focus loss. Preserve native table, caption and header semantics and all displayed scientific content.

Writes are limited to platform/app.mjs, platform/styles.css, focused deterministic and browser regression tests under tests/, and sanitized ENG-009 evidence and the required checkpoint/state under docs/campaign-8/ and PROJECT_STATE.json. Inspect existing test and build conventions first. Any necessary additional path requires a scope amendment before editing. Commit tested code, then checkpoint it in a second commit and verify the remote head.

## Tests and review evidence
Test real Tab/Shift+Tab and arrow-key scrolling in pinned Playwright Chromium at 320, 390, 768 and 1440 CSS px. Cover wide and non-overflowing tables, navigation/rerender and resize, missing or empty data, and unchanged captions, units, datum, provenance and research-only labels. Verify focus visibility, cue visibility and absence of unnecessary tab stops. Capture before/after measurements and representative screenshots with exact source and artifact identity. Record browser version, viewport, commands, results and limitations. Emulation does not establish physical Safari, touch or VoiceOver acceptance.

Run bash scripts/validate-local.sh, focused tests, syntax/diff checks, and the existing candidate build and assembled-artifact qualification applicable to this branch. Record any external map or environment failure explicitly with independent evidence; do not disable TLS or silently skip a failed gate. Use pinned browser dependencies only. Report the exact code and checkpoint SHAs, changed paths, test counts, artifact hashes and open gates.

A separate GPT-6.2 High regular Chat reviewer must inspect the exact diff, reproduce keyboard and responsive controls from the pinned checkpoint, check semantic and scientific preservation and compare negative controls. Record an independent disposition, evidence references and unresolved failures. The implementer cannot self-approve.

## Admission and stop rules
Use one native Codex Cloud session only after actual GPT-5.6 Luna High Standard included allowance, zero purchased credits, writer exclusivity and current baseline are verified. Record observed settings and allowance. If any required setting or access cannot be verified, hold execution and report the blocker. Stop if no reproducible improvement remains. Resume this same assignment from its verified checkpoint after interruption.

No main merge, deployment, preview, hosting, private Actions, paid API, new access, scientific data changes, notifications, Worker/D1, schedules or subscriber changes. P5-B HTTPS and physical iPhone acceptance, scientific and operational gates remain separate. No equivalent P4 rerun.
