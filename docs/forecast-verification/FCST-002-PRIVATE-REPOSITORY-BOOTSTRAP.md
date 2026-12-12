# FCST-002 private-repository bootstrap (approval-gated)

This is a reproducible, non-executed bootstrap specification for the
proposed `nycguy/sacocast-scientific-research` repository. It is intentionally
kept in the research branch because the current repository is public and a
branch-only workflow is not registered by GitHub Actions.

## Provisioning gate

Do not create the repository until the owner records all of the following:

- the exact private repository name and owner/access list;
- the actual GitHub plan, included private Actions minutes, current usage,
  artifact allowance, retention policy and remaining headroom;
- a hard $0 billing restriction and confirmation that no paid trial or larger
  runner is enabled;
- approval to store the state ledger and compact research artifacts in that
  private repository; and
- approval of the separate recurring-activation gate after dry runs.

The current account connection cannot read those account-level values. The
owner must obtain them from GitHub billing/Actions settings and attach the
readback to the FCST-002 register; published limits are not measurements.

## Contents and provenance

The private repository must use default branch `main` and contain the exact
collector implementation from source revision
`3231f7b4d417a2e8df4355511a5ab9669c3759a1`, plus the subsequent FCST-002
operations/bundle files from this checkpoint. It must not contain production
credentials, subscriber data, restricted UNE rows, private Drive identifiers,
signed URLs or raw private provider objects.

Copy these paths, preserving their history-independent content and hashes:

- `scripts/prospective_forecast_collection.py`
- `scripts/forecast_archive.py`
- `scripts/forecast_verification.py`
- `scripts/fcst002_operations.py`
- `scripts/fcst002_bundle.py`
- the relevant `tests/` files
- `infra/fcst002-private-repository-template/.github/workflows/fcst-002-research-capture.yml`
- `infra/fcst002-private-repository-template/state/.gitkeep`

The workflow is registered only after the private repository is created with
the workflow on its default branch. The source repository's workflow remains
manual-only and must not be changed to solve this limitation.

## Private-repository workflow behavior

The template accepts native six-hour schedule events, `repository_dispatch`
events from the separately approved dispatcher, and manual recovery. A
deterministic UTC slot ID makes these triggers idempotent. A serialized state
ledger records duplicate attempts, expected versus observed slots, source
outcomes, scientific eligibility, checksums, bundle bytes, latency, failures
and recovery. The workflow commits only the private ledger/health state and
uploads the compact bundle with 90-day retention. Raw source bytes remain in
the authorized private Drive handoff and are never uploaded by this template.

## Dry-run sequence before activation

1. Create the private repository and verify private visibility from an
   independent owner-only session.
2. Push the template to `main`; verify that GitHub registers the workflow and
   that `workflow_dispatch` appears. Do not add a production-branch change.
3. Run a manual dry run with fixture-backed source failures, duplicate slot
   delivery, oversized bundle, checksum mismatch, timeout and recovery. Then
   run one actual bounded capture and independently retrieve the private
   artifact, verifying bytes and SHA-256.
4. Inspect the ledger and health JSON. Confirm no credentials or private IDs
   appear in logs, source, state, artifact names or evidence.
5. Only after the isolated Worker is separately approved, test one
   `repository_dispatch` dry run. Do not enable its Cron Trigger yet.
6. Obtain explicit recurring-activation approval, then observe at least four
   six-hour opportunities/24 hours before claiming operation. Stop before any
   verified account or rolling artifact cap is reached.

Deactivation is reversible: disable the private workflow and Worker Cron
Trigger, revoke the scoped dispatch credential, preserve the private ledger and
last-known-good bundle, and leave production resources untouched.
