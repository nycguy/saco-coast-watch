# INFRA-006-H1 | Host-independent hardening continuation

**Assignment:** `INFRA-006-H1`  
**Coordination branch:** `ops/project-coordination`  
**Fresh coordination head verified:** `7882f2740b08c6ede8c2c2119575901baff41bb4`  
**Pinned upstream:** `openai/symphony@be10a1b79df723d6d7612b5651c8522704dafb2e`  
**D1 reference only:** `6dee54764edf60da5b851db9cd93cc236de03a8b`  
**Status:** host-independent hardening deliverables complete; HOLD remains for Mix verification, D1 repair/acceptance, host qualification, live authentication, dispatch and production.

## Executive result

An actual source-level Symphony patch was prepared in a detached scratch clone. It reduces the dynamic GitHub tool from arbitrary REST access to one host-enforced operation:

```text
GET /repos/<configured-owner>/<configured-repo>/issues/<positive-integer>
```

The patch rejects mutation methods, alternate repositories, absolute URLs, encoded paths, traversal, duplicate slashes, query strings, fragments, control characters, request bodies and non-empty parameters. It removes common GitHub token names from the Codex child environment and redacts a configured token from dynamic-tool response payloads before serialization.

The Elixir patch was not compiled because this executor has neither `elixir` nor `mix`. The source patch, prepared Elixir regression tests and a deterministic Python mock transport were checked statically. The existing six-case integration harness was rerun and expanded with eleven materially new contract cases tied to the D1 review defects. All 17 Python tests passed.

No SacoCast source, workflow, production branch, D1 file, upstream repository, credential, provider, host, live issue or deployment was changed or used.

## Fresh-head and ownership check

The report path was checked on the live coordination branch before publication and was absent. The branch was compared through the GitHub connector with:

```text
base: 7882f2740b08c6ede8c2c2119575901baff41bb4
head: ops/project-coordination
status: identical
ahead_by: 0
behind_by: 0
```

Only this report is being published for the continuation, as required by the assignment.

## Actual Symphony patch prepared in scratch

Scratch clone base:

```text
be10a1b79df723d6d7612b5651c8522704dafb2e
```

The scratch diff is 5 files, 149 insertions and 37 deletions. It is not an upstream push or SacoCast source change.

| Upstream path | Prepared change | SHA-256 after patch |
|---|---|---|
| `elixir/lib/symphony_elixir/github/agent_tool.ex` | GET-only endpoint allowlist, exact configured-repository issue path, path normalization, body and parameter rejection, error messages | `e3c95842c89b066649dd474a9fcf0b06f24c9b08330705f768881d66b8f76890` |
| `elixir/lib/symphony_elixir/github/client.ex` | Repository identity helper and token redaction for dynamic-tool output | `032fcef48e4ce72d5b9c77e7512978a13a2505d2c8737bf9de0e55ebca82f6ca` |
| `elixir/lib/symphony_elixir/codex/app_server.ex` | Unconditionally strips common GitHub token environment names from the child | `07d4eb9238b0c20dce06dd7784260c0d52862e7efc4965d8c03230b582c75c54` |
| `elixir/test/symphony_elixir/github_adapter_test.exs` | Mock-client read-only, identity, bypass, body, parameter and response-redaction tests | `e9ea16440d79ae3d8b6a869f0b947d296d5330a06932bd2584350d357b4dd87e` |
| `elixir/test/symphony_elixir/app_server_test.exs` | Child command assertions for common token stripping | `9f9f448b4c6948086fa6c5c0bc00e873c9f5c8f637c59734b6321bd9c6b0a777` |

The central source changes are:

```elixir
@allowed_methods ["GET"]

defp normalize_path(path, tracker_settings) do
  with {:ok, repo} <- Client.repository_for_tool(tracker_settings),
       true <- safe_path?(path),
       {:ok, issue_number} <- issue_number_from_path(path, repo) do
    {:ok, "/repos/#{encoded_repo(repo)}/issues/#{issue_number}"}
  else
    _ -> {:error, :invalid_path}
  end
end

defp normalize_params(nil), do: {:ok, %{}}
defp normalize_params(params) when is_map(params) and map_size(params) == 0, do: {:ok, %{}}
defp normalize_params(_params), do: {:error, :invalid_params}

defp normalize_body(nil), do: :ok
defp normalize_body(_body), do: {:error, :invalid_body}
```

The path predicate rejects `://`, `%`, `?`, `#`, `..`, `//`, backslashes, newlines, carriage returns and NUL bytes before the exact issue-path match. The final path is reconstructed from the configured repository and positive issue number, so the child cannot select another repository by changing the path.

The dynamic response passes through a host-side redactor:

```elixir
rest_response(status, Client.redact_tool_payload(response_body, tracker_settings))
```

The child environment now strips the configured token environment and these common names even when a provider binding omits them:

```text
GITHUB_TOKEN
GH_TOKEN
GITHUB_ENTERPRISE_TOKEN
GH_ENTERPRISE_TOKEN
```

This patch intentionally does not expose comments, labels, repository metadata, write endpoints, arbitrary query parameters or arbitrary request bodies. Any broader surface must be separately specified and tested.

## Reproducible test evidence

### Expanded Python contract fixture

The following command uses temporary state and in-memory mocks only:

```text
python3 -m unittest -v h1scratch.integration_contract_test h1scratch.hardening_contract_test
Ran 17 tests in 0.031s
OK
```

The existing six tests passed again:

1. read-only GitHub boundary and path scope;
2. issue identity, intent, lost callback and authoritative reconciliation;
3. restart conversion without resend;
4. unknown state remains blocked until authoritative result;
5. independent lane is not blocked by another lane;
6. exact-artifact independent acceptance and executor self-acceptance rejection.

The new fixture adds these D1-review-linked cases:

| Case | Result |
|---|---|
| Expired writer cannot renew with the old epoch | PASS |
| Expired lane cannot be silently stolen by another writer | PASS |
| Exact duplicate event is idempotent | PASS |
| Conflicting duplicate event ID is rejected, not ignored | PASS |
| Exact completion replay is idempotent | PASS |
| Conflicting completion replay is rejected | PASS |
| Terminal state cannot regress to an admission state | PASS |
| Missing scope, baseline or model evidence cannot reach intent | PASS |
| Restarted intent remains `admission_unknown` and is not blindly resent | PASS |
| Independent acceptance requires a separate reviewer and exact artifact hash | PASS |
| Audit output uses fixed control vocabulary and excludes caller reason text | PASS |
| Actual scratch Symphony source contains GET-only, repository, path, redaction and child-secret guards | PASS |

Additional local checks passed:

```text
python3 -m py_compile h1scratch/integration_contract_test.py h1scratch/hardening_contract_test.py
passed

git -C symphony diff --check
passed
```

The Python fixture is a contract model, not a claim that the unaccepted D1 candidate already satisfies all new cases. It records the behavior the next D1/Symphony integration must implement and independently review.

### Elixir verification boundary

The exact toolchain check returned no executable for either command:

```text
command -v elixir
command -v mix
```

Therefore these were not claimed as executed in this continuation:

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

The prepared Elixir test changes are ready for the next supported executor. They must be run there before the patch can be accepted. The prior H1 build and non-live upstream results remain prior evidence and are not relabeled as a new execution here.

## Dependency security disposition

The pinned lockfile remains unchanged. No fabricated lock hash or untested dependency resolution was produced.

The previously verified advisory review remains the applicable baseline:

| Package | Pinned version | Minimum fixed target identified |
|---|---:|---:|
| `bandit` | `1.10.3` | `1.11.1` for the reviewed three findings |
| `plug` | `1.19.1` | `1.19.2` |
| `phoenix` | `1.8.4` | `1.8.9` for the reviewed findings |
| `req` | `0.5.17` | `0.6.0` |
| `ecto` | `3.13.5` | No Ecto package finding established; the reviewed generic finding belongs to Postgrex, which is not in the pinned lock |

The recommended next dependency lane is:

1. run the Hex resolver in an executor with Elixir/Mix;
2. attempt the minimum compatible targets above;
3. record the exact `mix.lock` diff and new lock checksum;
4. run the full build, format, non-live tests, coverage, specs, lint and dialyzer checks;
5. run targeted parser, endpoint and dynamic-tool regressions;
6. keep optional observability disabled and treat any reachable unresolved advisory as an install blocker.

No dependency upgrade is verified by this report.

## Integration contract for the next implementation lane

Symphony remains an adapter/executor. D1 remains the only admission authority.

### Stable identity and admission

```text
GitHub issue #101
  -> SacoCast assignment identity: GH-101
  -> scope revision: scope-v2
  -> D1 intent identity: persisted before external submission
  -> provider idempotency key: derived from assignment, scope revision and attempt
  -> provider receipt: persisted against the same intent
```

The issue number and registered assignment ID are stable identity. Titles, labels and comments are descriptive or routing inputs only. A changed scope creates a new scope revision and cannot overwrite the prior intent.

### Single admission authority and fencing

- Only D1 may create an admission intent or consume admission budget.
- A lease includes task ID, writer lane, owner identity and epoch.
- An expired owner cannot renew with a stale epoch.
- An expired lane cannot be silently stolen while the prior ownership is unresolved.
- A stopped or blocked lane cannot admit new work.
- Independent lanes may continue when their own gates pass.

### Timeout, restart and reconciliation

- Persist the intent before any provider submission.
- On timeout, process exit, malformed response or lost callback, persist `admission_unknown`.
- On restart, recover uncommitted intents before polling new work.
- Perform one bounded authoritative lookup using the persisted intent and idempotency key.
- A receipt matching another assignment, scope revision or intent is a hard failure.
- Do not blindly resubmit an unknown provider operation.
- Keep unresolved unknown state blocked and auditable.

### Duplicate and completion behavior

- Exact duplicate event IDs are no-ops.
- Conflicting payloads for an existing event ID are rejected.
- Exact completion replays are no-ops and do not consume budget again.
- Conflicting completion replays are rejected.
- Terminal states cannot regress.

### Independent acceptance

The executor must not set independent acceptance. Completion must use `independently_accepted=False`. A separate reviewer must approve the exact immutable artifact hash. The D1 candidate’s optional self-acceptance shortcut remains a D1 repair item and is not accepted by this lane.

## Secure deployment configuration recommendations

These are implementation-ready recommendations only. No host or service was provisioned.

- Use one non-login service account, one worker and persistent state outside `/tmp`.
- Keep the token in a root-owned mode-0600 environment file. Use a fine-grained token limited to this repository and the minimum read operations. Do not grant issue write, contents write, pull-request write, Actions administration, secrets, deployments or organization administration.
- Keep the workflow and executable command root-owned and reviewed. Symphony invokes `codex.command` through `bash -lc`, so it is executable configuration, not issue data.
- Do not pass GitHub token values to the Codex child. Strip configured and common names, and never place a token in a prompt or dynamic-tool argument.
- Keep dynamic-tool logs to method, canonical path and allow/deny decision. Do not log headers, bodies, token values, provider receipts or raw response payloads.
- Do not enable the observability port during qualification. If separately approved later, bind it to loopback and require an external access policy.
- Use service hardening equivalent to `NoNewPrivileges=true`, `PrivateTmp=true`, `ProtectSystem=strict`, `ProtectHome=read-only`, explicit writable paths, `UMask=0077` and bounded restart delay.
- Pin release and binary checksums per architecture. Verify ARM64 and x86_64 separately. Do not use a moving nightly as an immutable release.
- Persist the D1 journal and workspaces on durable storage. Back up only sanitized audit material.

## Exact next Codex implementation scope

Create a separate reviewed integration branch only after the D1 corrective lane provides its accepted API. The first implementation should be limited to:

1. a host-side read-only GitHub boundary around `elixir/lib/symphony_elixir/github/agent_tool.ex` and `client.ex`, with the prepared unit tests;
2. an adapter that consumes persisted D1 intent, receipt and reconciliation operations without owning admission;
3. a durable blocked-state projection for stopped, input-required, auth-expired, provider-unknown and review-required conditions;
4. a stale-epoch and lane-fence integration suite;
5. duplicate/conflict event and completion replay tests;
6. exact-artifact independent acceptance tests with a separate reviewer identity;
7. a dependency upgrade/audit commit produced only after a real Mix resolver run;
8. service configuration tests proving one worker, persistent journal, no public listener, no literal secret and no auto-merge/deploy command.

## Unresolved gates and disposition

- Elixir/Mix runtime unavailable here, so the actual Elixir patch remains compile-pending.
- Dependency lock upgrades remain unverified and must be completed in a supported executor.
- D1 repair is a separate writer lane. This report does not modify or accept D1.
- No host, credentials, provider, live dispatch, Oracle account, MacBook, workflow or production change was used.
- H1 does not clear D1 acceptance, E1/E2, F1, host qualification or production readiness.

**Disposition:** the host-independent hardening continuation is complete for all eligible scratch deliverables. The read-only Symphony patch, prepared regression tests, expanded deterministic contract fixture and implementation-ready integration/security recommendations are published here. HOLD remains until the patch is compiled and tested in Elixir/Mix, dependency upgrades are audited, D1 repairs are independently accepted, and host qualification is separately authorized.
