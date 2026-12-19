# INFRA-006-H1 | Security and Symphony/D1 integration report

**Assignment:** `INFRA-006-H1`  
**Scope:** host-independent security and integration continuation  
**Coordination checkpoint:** `9cef6346f9dc405628db970b7d781250d443ac23`  
**Status:** completed for the eligible host-independent scope; host qualification, D1 acceptance, live authentication, live dispatch, and production remain held

## Executive result

The pinned Symphony implementation is not least privilege for SacoCast as shipped. Its GitHub adapter scopes issue polling to a configured repository, but the provider-native `github_api` tool accepts arbitrary relative GitHub REST paths and all of `GET`, `POST`, `PATCH`, `PUT`, and `DELETE`. Prompt instructions and labels cannot compensate for that capability. A host-side deny-by-default read-only boundary is required before any SacoCast use.

The published D1 candidate provides the correct durable primitives for the seam: stable task identities, write-ahead intents, fenced writer lanes, receipt uniqueness, persisted `admission_unknown`, restart conversion of unreceipted intents, and exact-artifact independent acceptance. A local mock bridge exercised those primitives through six security and recovery cases. The bridge made no network calls and had no credentials or dispatch path.

The principal unresolved engineering issue is integration ownership, not the absence of a useful kernel. The next implementation must make Symphony an adapter/executor behind the D1 controller. Symphony must never become a second admission owner, and it must never retry a provider submission after an ambiguous result without an authoritative reconciliation result.

## Immutable source and evidence

| Item | Ref / result |
|---|---|
| SacoCast coordination checkpoint | `9cef6346f9dc405628db970b7d781250d443ac23` |
| Prior H1 report | `33680248645813dd46e36c7e9907b96f04e71d04` |
| Pinned upstream Symphony | `openai/symphony@be10a1b79df723d6d7612b5651c8522704dafb2e` |
| Upstream source archive SHA-256 | `9e24e51f9af122233a794b7785c17bcb3e0670833d89ec9dcb6fbcc0412f7ba0` |
| Upstream `LICENSE` SHA-256 | `c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4` |
| Upstream `elixir/mix.lock` SHA-256 | `f707a715e6a4e91fc865c1c78d286a5211759a94659caa87e6cd6bad12a6f90c` |
| D1 candidate | `6dee54764edf60da5b851db9cd93cc236de03a8b` |
| D1 base | `11cc6e8dd9fed2aee27cb59988388113ed7c9b6a` |
| Execution environment | Linux x86_64 scratch; Python 3.12 available; Elixir/Mix unavailable |

The D1 candidate was checked out in a detached local worktree. No D1 file, SacoCast application file, workflow, deployment, credential, or production branch was modified.

## Exact pinned dependency inventory and security disposition

The versions below are read directly from the pinned upstream lockfile. Advisory references are linked to the reviewed GitHub Advisory Database or upstream security pages. “Reachability” is an assessment of the pinned source, not a claim that a vulnerability was exploited.

| Package in lock | Pinned version | Finding | Reachability in pinned Symphony | Required disposition |
|---|---:|---|---|---|
| `bandit` | `1.10.3` | GHSA-9q9q-324x-93r2 / CVE-2026-39803, unauthenticated chunked-body size-cap bypass; fixed `1.11.1`. GHSA-rf5q-vwxw-gmrf / CVE-2026-39806, chunked trailer worker-pinning DoS; fixed `1.11.1`. GHSA-375f-4r2h-f99j / CVE-2026-39807, client-supplied scheme reflected on plaintext; fixed `1.11.0`. | The optional observability endpoint uses Bandit. It is disabled by default, but the vulnerable package remains in the release dependency graph. | Upgrade at least to a compatible `1.11.1` or later and rerun the complete upstream suite. Do not expose the endpoint during qualification. |
| `plug` | `1.19.1` | GHSA-468c-vq7p-gh64 / CVE-2026-8468, unbounded multipart header buffering; fixed `1.19.2`. | `Phoenix.Endpoint` configures `Plug.Parsers` with multipart support. The endpoint is optional, but this is a reachable parser path if the endpoint is enabled. | Upgrade to at least `1.19.2`, then test multipart and JSON parser behavior. |
| `phoenix` | `1.8.4` | GHSA-628h-q48j-jr6q / CVE-2026-32689, long-poll NDJSON allocation; fixed `1.8.6`. GHSA-6983-jfq8-485w / CVE-2026-56811, unbounded channel joins; fixed `1.8.9`. GHSA-63mc-hw7g-86rr / CVE-2026-56812, presence-key prototype collision; fixed `1.8.9`. | The endpoint sets `longpoll: false` and does not use Phoenix Presence, reducing the applicable paths. The dependency remains part of the optional dashboard stack. | Upgrade to at least `1.8.9` or a later compatible release. Keep long-poll disabled and the dashboard private even after upgrade. |
| `req` | `0.5.17` | GHSA-px9f-whj3-246m / CVE-2026-49756, multipart form-data header injection; fixed `0.6.0`. | The pinned GitHub client uses JSON request bodies and query parameters, not `form_multipart`. The advisory is not shown as reachable through that client path, but other future uses could make it reachable. | Upgrade to `0.6.0` if the dependency graph permits; otherwise forbid multipart construction with untrusted names, filenames, or content types and record an explicit exception. |
| `ecto` | `3.13.5` | The reviewed 2026 SQL-injection advisory GHSA-3gww-3f36-2388 / CVE-2026-66838 is for `postgrex` versions `>=0.19.3,<0.22.4`, not Ecto itself. `postgrex` is not present in the pinned lockfile. | Pinned Symphony uses Ecto schema/config support, not a PostgreSQL adapter. The generic resolver warning must not be reported as an Ecto vulnerability without package-level evidence. | Keep the exact lockfile distinction. Re-run the resolver/audit after upgrades and separately inspect any newly introduced database adapter. |
| `phoenix_live_view` | `1.1.25` | No exact reviewed advisory was assigned to this pinned version in this bounded review. | Dashboard-only dependency. | Re-run the authoritative audit after the Phoenix upgrade; do not infer safety from the absence of a search hit. |

The minimum candidate upgrade set is therefore `bandit >=1.11.1`, `plug >=1.19.2`, `phoenix >=1.8.9`, and `req >=0.6.0`, subject to the actual Hex resolver and compatibility tests. This is a recommendation, not a tested lock diff. Elixir and Mix were not installed in this executor, so no candidate lockfile was changed and no upgrade is claimed as verified.

Authoritative references:

- [Bandit chunked-body advisory](https://github.com/mtrudel/bandit/security/advisories/GHSA-9q9q-324x-93r2)
- [Bandit chunked-trailer advisory](https://github.com/mtrudel/bandit/security/advisories/GHSA-rf5q-vwxw-gmrf)
- [Bandit plaintext-scheme advisory](https://github.com/mtrudel/bandit/security/advisories/GHSA-375f-4r2h-f99j)
- [Plug multipart-header advisory](https://github.com/elixir-plug/plug/security/advisories/GHSA-468c-vq7p-gh64)
- [Phoenix long-poll advisory](https://github.com/phoenixframework/phoenix/security/advisories/GHSA-628h-q48j-jr6q)
- [Phoenix unbounded-channel advisory](https://github.com/phoenixframework/phoenix/security/advisories/GHSA-6983-jfq8-485w)
- [Phoenix Presence advisory](https://github.com/phoenixframework/phoenix/security/advisories/GHSA-63mc-hw7g-86rr)
- [Req multipart-header advisory](https://github.com/advisories/GHSA-px9f-whj3-246m)
- [Postgrex comment advisory](https://github.com/elixir-ecto/ecto/security/advisories/GHSA-3gww-3f36-2388)

## Upstream security findings

The relevant pinned implementation is:

- `elixir/lib/symphony_elixir/github/agent_tool.ex`
  - `@allowed_methods ["GET", "POST", "PATCH", "PUT", "DELETE"]`
  - `github_api` passes the normalized method and relative path directly to `Client.request/5`.
- `elixir/lib/symphony_elixir/github/client.ex`
  - `request/5` accepts any method/path supplied by the caller after basic shape validation.
  - The configured repository scopes polling paths, but the dynamic tool does not enforce that repository scope.
- `elixir/lib/symphony_elixir/codex/app_server.ex`
  - Declared tracker-token environment names are removed from the Codex child environment.
  - The child is still given a host-side dynamic tool whose authority is the configured token.
  - The Codex command is executed through `bash -lc`; the workflow file and command therefore require root-owned, trusted configuration.
- `elixir/lib/symphony_elixir_web/endpoint.ex`
  - The optional endpoint enables multipart parsing but sets `longpoll: false`.
- `elixir/lib/symphony_elixir/http_server.ex`
  - The default schema host is `127.0.0.1`, but a configured host can change it. “Default loopback” is not a substitute for a deployment rule that forbids public binding.

The upstream sample workflow is unsuitable for SacoCast without hardening. It uses ten concurrent agents, `approval_policy: never`, `networkAccess: true`, and a shell command that inherits the environment. SacoCast’s draft must use one worker, a workspace-only sandbox, no auto-merge/deploy permission, no observability port, and host-side secret isolation.

## Least-privilege GitHub contract

The proposed boundary is host-side and deny-by-default. It is not a prompt and it is not a label convention.

```text
request(method, path, params, body):
  normalize method and path
  reject any method other than GET
  reject absolute URLs, query strings in path, fragments, traversal, duplicate slashes,
    control characters, and any repository other than nycguy/saco-coast-watch
  allow only:
    GET /repos/nycguy/saco-coast-watch/issues/<positive-integer>
  do not accept a token, Authorization header, or secret-bearing body from Codex
  attach the token only inside the host boundary
  log method/path/decision, never headers, token, response body, or raw payload
```

A future broader read surface, such as labels or comments, must add exact endpoint patterns and tests one at a time. No mutation endpoint is allowed in the first integration lane. A separate explicitly authorized mutation adapter would need its own idempotency, scope, audit, and review contract.

## Executed mock integration harness

The scratch harness imported the published D1 candidate without changing it and supplied two mocks:

1. `DenyByDefaultGitHubBoundary` accepts only repository issue reads and records sanitized request metadata.
2. `MockProvider` stores a deterministic receipt by idempotency key, supports a lost callback, and can return an authoritative non-admission.

The bridge maps a GitHub issue number to a stable Symphony/D1 task identity:

```text
GitHub issue #101
  -> task_id: GH-101
  -> task_key: SacoCast/GH-101@scope-v1#attempt-1
  -> writer lane: selected by the registered scope
  -> idempotency key: <task_key>:attempt-1
```

The issue number is the stable identity. Titles, labels and comments are routing or descriptive inputs only. A changed assignment scope requires a new `scope_revision`; it must not overwrite the old task identity.

Executed cases:

| Case | Result |
|---|---|
| Lowercase/whitespace `GET` normalization with exact issue path | PASS |
| `POST`, `PATCH`, `PUT`, and `DELETE` denial | PASS |
| Absolute URL, other repository, query-string, traversal, duplicate-slash, and `/user` denial | PASS |
| No mutation reached the mock tracker | PASS |
| Token absent from logs and serialized boundary output | PASS |
| Lost provider callback becomes `admission_unknown`; authoritative lookup records the one receipt | PASS |
| Same receipt is idempotent; a second D1 admission is denied | PASS |
| Restart converts a persisted intent to `admission_unknown` without resubmission | PASS |
| Unknown without authoritative receipt/non-admission remains blocked | PASS |
| Authoritative non-admission becomes held, not eligible | PASS |
| A held/occupied writer lane does not block an independent lane | PASS |
| Independent acceptance rejects stale artifact hash and accepts the exact hash only | PASS |

The harness command and output were:

```text
python3 -m unittest h1scratch.integration_contract_test -v
Ran 6 tests in 0.030s
OK
```

The tests used only temporary SQLite files and deterministic in-memory mocks. There were zero provider URLs, GitHub URLs, credentials, subprocess dispatches, or repository writes from the harness.

## Contract between D1 and Symphony

The following is the implementation-ready contract. It is deliberately narrower than Symphony’s generic behavior.

### Admission

1. D1 remains the only component allowed to call `prepare_admission`.
2. The adapter reads the GitHub issue through the read-only boundary and verifies the exact registered repository, issue number, active state, required label policy, assignment ID, `scope_revision`, baseline commit, model, included usage tier, budget and writer lane.
3. D1 persists the intent and lease before the adapter submits anything externally.
4. The adapter submits exactly once with the D1 idempotency key and retains the provider correlation key privately.
5. A successful provider receipt is written to D1 using `record_provider_admission`. A timeout, process exit, network failure, or malformed response is written as `admission_unknown` and is never retried blindly.

### Recovery and reconciliation

On restart, the adapter calls D1 recovery before polling new candidates. Any `intent-recorded` row becomes `admission_unknown`; it does not become eligible. The adapter performs one bounded provider lookup using the persisted idempotency/correlation key.

- authoritative receipt found: call `reconcile_unknown` with that receipt;
- authoritative non-admission: call `reconcile_unknown` with `authoritative_non_admission=True`, leaving the task held for review;
- provider unavailable, ambiguous, or stale: keep `admission_unknown` and escalate; do not submit again.

Provider identity must be checked against the original task key, scope revision, and intent. A receipt from another assignment is a hard failure, not a usable success.

### Blocked and stopped state

Symphony’s in-memory blocked map is not durable and cannot be the source of truth. A Codex input-required, approval-required, auth-expired, or stopped condition must produce a durable D1 hold/event with a reason and correlation digest. A stopped lane may report already-running work, but it must refuse new admissions. An independent lane must continue if global control is still running and its own admission gates pass.

### Completion and independent acceptance

The adapter must call D1 completion with `independently_accepted=False`. Independent review is a separate operation bound to the exact immutable artifact hash. The D1 kernel currently exposes an optional `independently_accepted=True` shortcut; the integration seam must reject that shortcut, because allowing an executor to self-accept violates the stated architecture. This is a concrete next-test requirement rather than an unreported assumption.

Successor release occurs only after D1 holds terminal evidence and a separate valid independent acceptance receipt for the same artifact hash. A GitHub commit alone is not a transaction spanning provider admission and acceptance.

## Secure deployment configuration recommendation

This is a future host runbook update, not an executed installation.

- Use a dedicated non-login service account and persistent directories for the executable, workflow, workspace root, logs and recovery database.
- Keep the GitHub token in a root-owned mode-0600 environment file. Use a fine-grained token limited to this repository, metadata read, and issue read. Do not grant issues write, contents write, pull-request write, Actions administration, secrets, deployments, or organization administration.
- If workspace cloning requires Git authentication, use a separate read-only deploy credential. Never reuse the issue-read token for Git push or deployment.
- Keep `WORKFLOW.md` root-owned and exclude literal tokens. Use environment references only; do not place a token in a prompt visible to Codex.
- Do not pass tracker secrets to the child process. Retain the upstream environment stripping, and add a test that the child environment contains neither configured nor common GitHub token names.
- Do not enable `--port` or `server.port` during initial qualification. If an observability endpoint is separately approved later, bind it to loopback and put authentication/network policy in front of it.
- Use `User=`, `Group=`, `NoNewPrivileges=true`, `PrivateTmp=true`, `ProtectSystem=strict`, `ProtectHome=read-only`, explicit `ReadWritePaths`, `UMask=0077`, bounded restart delay, and no public listener in the service unit.
- Pin the Symphony release and checksum, verify the matching architecture, and record the Codex binary version/checksum. Do not run a moving nightly as a stable release.
- Treat `codex.command` as executable configuration, not issue data. Only a root-owned, reviewed command may be used because Symphony invokes it through `bash -lc`.
- Keep the D1 database on persistent storage. Never use `/tmp` for active workspaces or the journal. Back up only sanitized audit material; provider IDs and raw prompts remain private.

## Reproducible test evidence

### Published D1 candidate

Executed from detached worktree at `6dee54764edf60da5b851db9cd93cc236de03a8b`:

```text
python3 -m unittest discover -s research/infra_006_durable_orchestration -t . -v
Ran 10 tests in 0.099s
OK

python3 -m py_compile research/infra_006_durable_orchestration/*.py
git diff --check
passed
```

These are the D1 candidate’s ten published tests, rerun in the scratch environment. They are not a live-provider or hosted-restart qualification.

### Pinned Symphony

The current executor has no `elixir` or `mix` executable, so the following upstream commands were not rerun in this continuation:

```text
mix setup
mix build
mix format --check-formatted
mix test --exclude live_e2e
mix test --cover --exclude live_e2e
mix specs.check
mix lint
mix dialyzer --format short
```

The prior H1 report records the exact pinned-source execution result: build passed, 293 non-live tests passed, 100% configured coverage, formatting/specs/lint/dialyzer passed, and live external tests were correctly excluded. This continuation does not relabel that prior receipt as a new execution. The dependency-upgrade candidate remains untested until an Elixir/Mix environment is available.

## Open gates and exact next Codex scope

H1 security/integration preparation does not clear D1 independent acceptance, E1/E2, F1, host qualification, or production.

The next Codex implementation should be a separate, reviewed integration branch with only these paths initially:

1. a host-side SacoCast GitHub read-only boundary module and its unit tests;
2. a Symphony adapter seam that consumes D1 intent/receipt operations but cannot call D1 admission twice;
3. a durable blocked-state projection and restart reconciler;
4. contract fixtures covering exact issue identity, stale scope, duplicate intent, duplicate/conflicting receipt, lost callback, unknown provider, lane fencing, stopped lane, independent lane progress, secret redaction, and executor self-acceptance rejection;
5. dependency lock updates after an actual Mix audit, followed by the complete pinned upstream test suite;
6. a non-production service-unit/configuration test that proves no public observability listener, no literal secret, one worker, persistent journal path, and no auto-merge/deploy command.

No live provider adapter, GitHub issue mutation, Oracle host, MacBook host, account creation, workflow change, production deployment, credential transfer, paid API, or trial transition was performed here.

**Disposition:** host-independent security and integration segment complete with executable mock evidence. HOLD for implementation acceptance until the read-only boundary, persistent blocked projection, dependency upgrades/audit, and separate D1/Symphony integration tests are implemented and independently reviewed.

