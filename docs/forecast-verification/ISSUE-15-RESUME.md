# FCST-003 resume record

- Task: FCST-003 / GitHub issue #15
- Branch: `research/issue-15-forecast-archive`
- Baseline: `d5a55a59ab7872b186f785ace5118bce7c876465`
- Code checkpoint: `18d8308b416540e3234a751cad99ae8c37bd5261` (remote verified before this follow-up hardening)
- Scope: immutable archive, fixed-lead matching and deterministic metrics only
- Production state: unchanged; no schedule, Worker/D1, subscriber, notification or deployment action
- Test command: `python3 -m unittest -v tests.test_issue15_forecast_archive`
- Test result: 12 deterministic tests passed at the prior checkpoint; follow-up hardening adds raw-payload, revision, peak-identity and selection-integrity regressions
- Additional checks: Python compilation passed; `git diff --check` passed
- Evidence: `docs/forecast-verification/ISSUE-15-ARCHIVE-CONTRACT.md`
- Scientific result: no new forecast/observation pairs; no accuracy claim
- Independent review: prior reviewers found selection-integrity, raw-payload, revision and peak-identity gaps; all are addressed in the pending follow-up checkpoint and require fresh exact-commit review
- Next action: publish the follow-up code checkpoint, rerun full no-deploy validation, and have fresh scientific and engineering reviewers inspect the exact artifact; only then consider a separately approved integration decision
