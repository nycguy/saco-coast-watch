# SacoCast data-delivery freshness incident

Evidence date: 2026-11-29  
Application head reviewed: `b5daee54ffa2b4aa6cf36b358afc61afa801e1ad`  
Failed health run: [46238016582](https://github.com/nycguy/saco-coast-watch/actions/runs/46238016582)

## Outcome

The health monitor behaved correctly. At 07:26:39 UTC it verified the public delivery endpoint and rejected manifest `261afce81128cf99` because its `published_at` value was 102.6 minutes old against the 30-minute publication limit. Several independently delivered datasets also have a 45-minute maximum age, so this was a real degraded-data condition rather than a timestamp or monitoring false positive.

The last preceding refresh, [46230366332](https://github.com/nycguy/saco-coast-watch/actions/runs/46230366332), completed successfully. It published data-delivery commit `9062e19eb527660673371d2772b5ff773719ff66` at 05:44:01 UTC, retained all seven required datasets, and completed Pages and independent-delivery verification. The incident was caused by missing or heavily delayed GitHub scheduled-workflow invocations after that successful run.

## Evidence

### Required delivery datasets

The manifest contained seven datasets with hashes, generated timestamps and source-specific age limits:

1. `data/wind.json`
2. `data/coastal-alerts.json`
3. `data/hazards.json`
4. `data/coastal-briefing.json`
5. `data/coastal-history.json`
6. `data/webcams/webcams.json`
7. `eastcast/data/snapshot.json`

The failed monitor reached and verified the public raw-content endpoint before applying freshness checks. There was no missing manifest, hash mismatch, CORS failure, authentication failure or malformed timestamp in the recorded failure.

### Refresh schedule behavior

The refresh workflow declares `*/10 * * * *`. Since independent delivery was introduced, the observed scheduled refresh starts were:

| Run | Started UTC | Gap from prior scheduled refresh | Result |
| --- | --- | ---: | --- |
| 45983473711 | 2026-11-27 10:36 | n/a | success |
| 46058094062 | 2026-11-27 19:38 | 542.1 min | success |
| 46096734520 | 2026-11-28 02:10 | 392.1 min | success |
| 46135926694 | 2026-11-28 10:35 | 505.5 min | success |
| 46176029255 | 2026-11-28 18:28 | 472.5 min | success |
| 46203835829 | 2026-11-28 23:54 | 326.4 min | success |
| 46230366332 | 2026-11-29 05:43 | 348.8 min | success |

The mean observed gap was about 431 minutes, versus the declared 10-minute cadence. The history workflow showed comparable multi-hour gaps. The health workflow itself, declared every 15 minutes, ran only four scheduled times between 2026-11-28 10:54 UTC and 2026-11-29 07:26 UTC, with gaps of 467.3, 321.9 and 443.0 minutes.

Run creation and runner start timestamps were the same for the relevant runs. The evidence therefore points to scheduled events being delayed or omitted before job creation, not to a job waiting for a runner after GitHub created it.

## Cause evaluation

| Candidate | Result | Evidence |
| --- | --- | --- |
| GitHub scheduled-workflow delay or omission | **Verified proximate cause** | Declared 10- and 15-minute schedules produced multi-hour gaps across refresh, history and health workflows. |
| Refresh workflow failure | Not the triggering cause | Run 46230366332 succeeded through collection, validation, Pages deployment and data publication. |
| Publication or branch-update failure | Not observed | Data-delivery commit 9062e19 advanced successfully and the public manifest was readable. |
| Authentication or permissions | Not observed | The refresh wrote the delivery branch and deployed Pages. The health job read the endpoint with contents-read permission. |
| Concurrency or cancellation | Not observed | No relevant refresh cancellation occurred; `pages` uses `cancel-in-progress: false`. |
| Incorrect threshold | Not supported | At 102.6 minutes, the manifest exceeded both the 30-minute publication limit and multiple 45-minute dataset limits. |
| Missing upstream data | Not observed in the triggering run | All seven datasets were published and verified. |
| Stale or incorrect manifest timestamp | Not observed | Manifest time aligned with run and data-delivery commit timing. |
| Monitoring defect | Not observed | Deterministic freshness tests cover fresh, stale, future-dated and stale-dataset cases; the recorded calculation was correct. |
| Actions billing or private-runner restriction | Not observed | This is a public repository using standard hosted runners; no private Actions minutes were consumed. |

GitHub does not expose the intended nominal fire time of a skipped cron event in the run record, so the platform-level reason for each omitted invocation is unavailable. The repository evidence is sufficient to establish that the declared cadence was not delivered.

## Correction decision

No application or threshold change is justified by this incident alone.

Raising the freshness limit would conceal genuinely stale user-visible data. Re-running or weakening the monitor would not make the data current. Changing cron minute offsets may reduce top-of-hour contention but does not explain or reliably correct the observed multi-hour omissions across non-zero minute slots. Adding more GitHub schedules would increase usage while depending on the same unreliable mechanism.

The current safe behavior is retained:

- a failed refresh cannot advance the public delivery branch;
- the manifest represents the last successfully validated snapshot;
- stale data fail health checks;
- Pages remains the explicit last-known-good fallback;
- user-visible source timestamps and degraded states remain available;
- no test, threshold or monitoring signal was weakened.

A reliable sub-hour freshness objective requires an architecture decision about a scheduler independent of GitHub scheduled Actions, potentially using the already-operated zero-cost Worker cron. That change would require a written data-publication design, free-tier capacity review, rollback path, deterministic tests, and the existing manual Worker release gate. It is not safe to infer authorization for that production architecture change from this incident review.

## Verification performed

- Inspected application instructions, state, workflows, scripts and deterministic tests at exact main head.
- Inspected refresh, history and health run history and exact failed-job logs.
- Verified the current delivery-branch head, public manifest structure and seven-dataset inventory.
- Confirmed the last refresh and branch publication succeeded.
- Confirmed the monitor failed for the recorded 102.6-minute age.
- Confirmed no relevant PR, main commit, production workflow dispatch, Worker release or threshold change was made during diagnosis.

## Efficiency and cost

| Metric | Value | Type |
| --- | ---: | --- |
| Owner interventions | 0 | measured |
| Manual code/result transfers | 0 | measured |
| Private Actions consumption | 0 minutes | measured from public-repository scope |
| Production workflow runs triggered by review | 0 | measured |
| Failed workflow runs caused by review | 0 | measured |
| Recurring infrastructure expenditure added | $0 | measured |
| Avoided unproven workflow or threshold changes | 1 decision | measured |
| GitHub scheduler internal reason and account-wide AI usage | unavailable | unavailable |

## Next decision

Choose the operational freshness objective:

1. Treat GitHub scheduled Actions as best-effort and retain explicit degraded-service signaling, with no claim of sub-hour delivery.
2. Authorize design and gated implementation of a zero-cost independent scheduler/publication path that can meet a defined freshness objective.

Until that decision, the production application should remain unchanged and the failed monitor should remain visible as valid evidence.
