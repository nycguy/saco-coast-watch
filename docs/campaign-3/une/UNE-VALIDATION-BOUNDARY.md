# UNE validation and hosted-workflow boundary

The repository workflow review was read-only. No GitHub-hosted workflow was
triggered from this campaign branch.

## Safe candidate

`.github/workflows/forecast-archive-validation.yml` is the only reviewed
candidate for future owner-authorized hosted validation. It has `contents: read`,
runs deterministic forecast/archive tests, captures one bounded NWS grid
response into `/tmp`, validates source identity and SHA-256, and uploads a
one-day validation artifact. It has no Pages, Worker, D1, secrets, subscriber,
schedule or notification step.

It was not triggered here because doing so would require owner-authorized
workflow execution or a pull request, and this campaign did not create either.
The local system-Chromium smoke and deterministic suites are the actual
validation evidence for this checkpoint.

## Prohibited candidates

- `update-wind-and-publish.yml` is bound to `main`, writes the data-delivery
  branch and can deploy GitHub Pages. It was not invoked.
- `release-worker.yml` inspects production secrets/D1 and can apply migrations,
  change Worker configuration and deploy. It was not invoked.
- `capture-history.yml` is main-bound and writes durable history. It was not
  invoked.

This boundary preserves production SacoCast, schedules, Worker/D1 state,
subscriber records and notification delivery. It does not constitute hosted
browser validation or a production verification claim.
