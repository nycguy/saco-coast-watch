# INFRA-006-H1 | Host-independent Symphony implementation-readiness report

**Status:** Host-independent segment completed. The pinned upstream implementation was fetched, inspected, built and tested in the available x86_64 Linux scratch environment. SacoCast host provisioning, Codex authentication, live tracker dispatch, production changes and the INFRA-006 transition trial remain held as required.

## Scope and evidence

- SacoCast assignment: [INFRA-006-H1-ASSIGNMENT.md](https://github.com/nycguy/saco-coast-watch/blob/f82ce5fc4a32f1e122dcbeb841f5e9eb95618fa9/docs/coordination/INFRA-006-H1-ASSIGNMENT.md)
- Prepared SacoCast checkpoint: f82ce5fc4a32f1e122dcbeb841f5e9eb95618fa9
- Coordination branch was refreshed immediately before publication at c50a6a971f301aac77c1dc2021e87f10a9fd3132.
- Pinned upstream: [openai/symphony be10a1b79df723d6d7612b5651c8522704dafb2e](https://github.com/openai/symphony/tree/be10a1b79df723d6d7612b5651c8522704dafb2e)
- Upstream pinned commit verification: GitHub reports the commit signature as valid.
- Retrieved source archive SHA-256: 9e24e51f9af122233a794b7785c17bcb3e0670833d89ec9dcb6fbcc0412f7ba0
- Retrieved upstream license SHA-256: c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4
- Upstream Elixir dependency lock SHA-256: f707a715e6a4e91fc865c1c78d286a5211759a94659caa87e6cd6bad12a6f90c
- Execution host evidence: Linux x86_64; Elixir 1.19.5 compiled with Erlang/OTP 28; exact pinned source used.
- No SacoCast application source, workflow, production branch, GitHub Actions workflow, credentials, host, account, deployment, or register entry was changed by this work. This report is the only authorized repository write for H1 host-independent preparation.

## Upstream implementation findings

The reviewed implementation is a useful execution substrate, but it is explicitly an engineering preview and is not by itself a durable SacoCast controller.

### GitHub integration

The pinned GitHub adapter is at [github/adapter.ex](https://github.com/openai/symphony/blob/be10a1b79df723d6d7612b5651c8522704dafb2e/elixir/lib/symphony_elixir/github/adapter.ex), with the REST client at [github/client.ex](https://github.com/openai/symphony/blob/be10a1b79df723d6d7612b5651c8522704dafb2e/elixir/lib/symphony_elixir/github/client.ex).

Verified behavior:

- Tracker kind `github` is supported.
- Provider settings include `api_url`, `repo` in owner/name form, and a token resolved from an environment variable.
- Open and closed are the supported GitHub states for this adapter.
- Issues are normalized to stable identifiers such as `GH-123` and retain a native reference containing the numeric issue, node ID when supplied, and repository.
- Pull-request records returned through the GitHub issues endpoint are marked non-dispatchable.
- Required labels are enforced by Symphony routing, not by GitHub permissions.
- Reads by state and refreshes by numeric issue ID are implemented and were exercised by the mock tests.
- The adapter advertises a provider-native `github_api` tool. The tool accepts more than reads, including POST, PATCH, PUT and DELETE. Therefore the pinned upstream does not enforce a read-only GitHub tracker. SacoCast must rely on explicit workflow policy and, before any production use, independently verify whether the native tool should be disabled, wrapped, or restricted for the authorized lane.

### Runtime state and restart behavior

The relevant code is in [orchestrator.ex](https://github.com/openai/symphony/blob/be10a1b79df723d6d7612b5651c8522704dafb2e/elixir/lib/symphony_elixir/orchestrator.ex), [workspace.ex](https://github.com/openai/symphony/blob/be10a1b79df723d6d7612b5651c8522704dafb2e/elixir/lib/symphony_elixir/workspace.ex), and [README.md](https://github.com/openai/symphony/blob/be10a1b79df723d6d7612b5651c8522704dafb2e/elixir/README.md).

Verified behavior:

- Running, claimed, blocked and retry state are held in the orchestrator GenServer state.
- There is no durable orchestrator database or journal in the pinned reference.
- On startup, Symphony performs terminal-workspace cleanup, then schedules an immediate polling cycle.
- Active issues are rediscovered from the tracker. Existing issue workspaces are reused rather than reset.
- The blocked map is in memory only. A restart clears it, so an active issue that was waiting for operator input can become dispatchable again.
- Workspace keys are deterministic and collision-resistant, and the tests cover reuse, stale paths, symlink escape prevention, hook failure and cleanup behavior.
- A process restart or host reboot therefore recovers from the tracker and filesystem, but the pinned reference does not provide a durable cross-process admission lease. Two Symphony instances, or an abrupt restart at the wrong point, cannot be declared duplicate-safe from this implementation alone.
- The dashboard and logs are observability outputs, not authoritative recovery state.

This is the principal H1 finding. Symphony can be used as the worker/session substrate only after SacoCast's durable admission and recovery kernel remains the single authority. Do not cut over the existing controller or run two dispatch owners based on this report.

## SacoCast configuration draft

The following is a draft for a future isolated host. It is not an instruction to install or start Symphony now. The token is intentionally an environment reference and no credential is included.

~~~yaml
---
tracker:
  kind: github
  provider:
    api_url: https://api.github.com
    repo: nycguy/saco-coast-watch
    token: $SACOCAST_GITHUB_TOKEN
  required_labels:
    - sacocast-symphony
  active_states:
    - open
  terminal_states:
    - closed
polling:
  interval_ms: 30000
workspace:
  root: /var/lib/sacocast-symphony/workspaces
agent:
  max_concurrent_agents: 1
  max_turns: 20
  max_retry_backoff_ms: 300000
codex:
  command: codex app-server
  approval_policy:
    reject:
      sandbox_approval: true
      rules: true
      mcp_elicitations: true
  thread_sandbox: workspace-write
  turn_sandbox_policy:
    type: workspaceWrite
    networkAccess: true
    writableRoots:
      - /var/lib/sacocast-symphony/workspaces
  turn_timeout_ms: 3600000
  read_timeout_ms: 5000
  stall_timeout_ms: 300000
hooks:
  timeout_ms: 120000
  after_create: |
    git clone --depth 1 --branch main https://github.com/nycguy/saco-coast-watch.git .
    git config user.name "SacoCast Symphony"
    git config user.email "sacocast-symphony@users.noreply.github.com"
server:
  host: 127.0.0.1
---
You are working on SacoCast GitHub issue {{ issue.identifier }}.

Read the repository AGENTS.md, current coordination assignment, project state and branch heads before editing. Work only in the assigned workspace and exact issue scope. Use the stable GitHub issue number as the task identity. Do not infer authority from a title, comment or unknown label.

Do not merge, deploy, change production, change workflows, change schedules, modify credentials, or provision infrastructure unless the issue separately and explicitly authorizes that action. If admission, model, quota, review, writer, cost or permission evidence is unknown, stop safely and report the exact gap.

Keep one worker, preserve existing workspaces, test every change, publish evidence to the authorized branch, and leave completed work for independent review. Do not use the provider-native GitHub mutation tool unless the exact issue scope authorizes the specific mutation.
~~~

Configuration notes:

- The one-worker limit is intentional for the initial qualification.
- No observability port is configured. The CLI default is no server port; do not expose a dashboard publicly.
- The `server.host` line is not a network exposure control by itself. If an observability port is ever enabled, bind it to loopback and protect access separately.
- The draft's network-enabled turn policy is needed for ordinary dependency and repository operations, but it does not grant authorization to use paid APIs or bypass SacoCast gates.
- The GitHub label is a routing selector, not admission authority. Durable admission must remain separate.
- Before actual use, resolve the exact required model, quota, session identity, review scope and writer ownership in the native preflight. Unknown evidence is a safe HOLD.

## Persistent recovery requirements

These are requirements for a future host qualification and are not claimed as implemented by the pinned upstream.

1. The durable SacoCast admission journal/lease must remain authoritative. A Symphony process may not independently claim the same work item or become a second dispatcher.
2. The service account, workflow file, logs, workspace root and any authorized recovery metadata must use persistent storage. Ephemeral `/tmp` must not be used for active workspaces.
3. Workspaces must be deterministic per stable GitHub issue number and reused after a process restart. `after_create` must be idempotent and must not reset local work.
4. A restart must re-read current GitHub state, reconcile each durable admission record, and either resume the same session/workspace or safely release it. It must not create a second active attempt merely because in-memory state was lost.
5. Terminal or no-longer-routable issues must stop active workers and clean only the associated workspace after the current durable record permits cleanup.
6. Blocked/input-required state must be durably represented outside Symphony if it must survive restart. The upstream blocked map alone is insufficient.
7. Logs must be sanitized and diagnostic only. They must never contain tokens, auth files, device codes, private provider IDs or full secret-bearing payloads.
8. Network loss, GitHub API failures, Codex auth expiry, host reboot, process restart, stale retry timers and partial workspace bootstrap must all be tested on an isolated nonproduction issue before any live qualification.
9. Host uptime must not be treated as continuous model or quota availability. The runtime, model, included Standard usage, cost and task admission must be checked independently.
10. No test in this host-independent report counts toward the INFRA-006 twenty-transition trial, D1 reviewer qualification, E1/E2, F1, or production acceptance.

## ARM64 and x86_64 Linux installation and restart runbook

This is a future, owner-authorized host procedure. It was not executed against an actual host.

### 1. Host preflight

Run as an operator before installing anything:

~~~bash
set -eu
uname -s
uname -m
command -v git
command -v codex
codex --version
git --version
df -h
free -h
~~~

Accept only `aarch64` for ARM64 or `x86_64` for x86 Linux. Select the matching stable Symphony release asset:

- `linux_arm64` for `aarch64`
- `linux_x86_64` for `x86_64`

Do not use a moving nightly or an unverified binary. Record the exact stable release URL, source release/tag, published SHA-256, downloaded SHA-256, Codex version and Codex installation checksum in the private host inventory. The host must have the official Codex Linux build that matches its architecture. No API-key fallback or paid route is authorized by H1.

### 2. Isolated service account and persistent directories

~~~bash
sudo useradd --system --create-home --home-dir /var/lib/sacocast-symphony \\
  --shell /usr/sbin/nologin sacocast-symphony || true

sudo install -d -o sacocast-symphony -g sacocast-symphony -m 0750 \\
  /etc/sacocast-symphony \\
  /var/lib/sacocast-symphony \\
  /var/lib/sacocast-symphony/workspaces \\
  /var/log/sacocast-symphony \\
  /usr/local/libexec/sacocast-symphony
~~~

Place only the verified stable Symphony executable at `/usr/local/libexec/sacocast-symphony/symphony`, owned by root and executable by the service account. Place `WORKFLOW.md` at `/etc/sacocast-symphony/WORKFLOW.md`, owned by root and readable by the service account.

Store the environment reference in a root-owned mode-0600 file, for example `/etc/sacocast-symphony/secrets.env`. Never commit it and never print it:

~~~text
SACOCAST_GITHUB_TOKEN=<owner-provisioned-token>
~~~

The token's actual repository scope must be least privilege and independently reviewed. Do not paste it into a workflow file, command line, report or GitHub issue.

### 3. Systemd service

Create this only after host access, credentials and the required admission gate are separately approved:

~~~ini
[Unit]
Description=SacoCast Symphony execution substrate
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=sacocast-symphony
Group=sacocast-symphony
WorkingDirectory=/var/lib/sacocast-symphony
EnvironmentFile=/etc/sacocast-symphony/secrets.env
ExecStart=/usr/local/libexec/sacocast-symphony/symphony --i-understand-that-this-will-be-running-without-the-usual-guardrails --logs-root /var/log/sacocast-symphony /etc/sacocast-symphony/WORKFLOW.md
Restart=on-failure
RestartSec=10
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=read-only
ReadWritePaths=/var/lib/sacocast-symphony /var/log/sacocast-symphony
UMask=0077
TimeoutStopSec=30

[Install]
WantedBy=multi-user.target
~~~

The CLI acknowledgement is required by the pinned implementation. It acknowledges the upstream preview warning; it does not waive SacoCast's review, cost, production or admission controls. The hardening profile must be smoke-tested on the selected host because Codex auth storage and any browser/Node/Python dependencies may require additional narrowly scoped writable paths.

### 4. Start, stop and restart

~~~bash
sudo systemctl daemon-reload
sudo systemctl enable sacocast-symphony
sudo systemctl start sacocast-symphony
sudo systemctl status --no-pager sacocast-symphony
sudo journalctl -u sacocast-symphony -n 100 --no-pager
~~~

For a controlled process restart:

~~~bash
sudo systemctl restart sacocast-symphony
sudo systemctl is-active --quiet sacocast-symphony
sudo journalctl -u sacocast-symphony --since "2 minutes ago" --no-pager
~~~

For a host reboot recovery test, stop all unrelated test work, record the durable admission state, reboot, confirm systemd starts the service, then verify that the same issue/workspace is reconciled exactly once. Do not perform this against production or an unreviewed public issue.

### 5. Required qualification smoke test

The first smoke test must use a private or otherwise explicitly authorized read-only test issue with no production, merge or deployment authority. Record:

- architecture and host identity privately
- exact Symphony and Codex versions/checksums
- effective workflow path and sanitized configuration hash
- actual model, quota and included-usage evidence
- stable issue number, workspace path and session/thread identity
- start, stop, restart, network-loss and auth-expiry timestamps
- durable admission before and after each fault
- evidence of no duplicate worker or duplicate admission
- independent reviewer result

Stop immediately on unknown host identity, model, quota, auth state, duplicate admission, missing writer ownership or any unexpected external write.

## Tests executed

All tests were against the pinned upstream source, not SacoCast production.

~~~text
mise install
mix local.hex --force
mix setup
mix build
mix format --check-formatted
mix test --exclude live_e2e
mix test --cover --exclude live_e2e
mix specs.check
mix lint
mix dialyzer --format short
~~~

Results:

- Build: passed; escript generated at `bin/symphony`.
- Non-live test suite: 293 tests, 0 failures, 6 live-E2E tests excluded.
- Coverage: 293 tests, 0 failures, 100.00% total for the configured coverage set.
- Formatting: passed.
- Specs check: passed.
- Credo strict lint: passed, 1,836 modules/functions checked, no issues.
- Dialyzer: passed, 0 errors, 0 skipped.
- SacoCast draft configuration parse: passed with a dummy non-secret token value; verified `github` kind, repository, open/closed states, one-worker limit and persistent workspace path.
- Live GitHub API calls, Codex app-server execution, browser execution, process restart, host reboot, network fault injection, auth expiry and duplicate-admission recovery: not run because H1 explicitly excludes host provisioning, credentials, live dispatch and native host qualification.

The dependency resolver displayed security advisories for several current dependencies, including Bandit, Ecto, Phoenix, Plug, Req and related packages. These warnings are upstream dependency state at the pinned commit, not a SacoCast production vulnerability determination. They must be reviewed and resolved or explicitly accepted before any host installation.

## H1 disposition

Host-independent implementation readiness is complete and reproducible. The pinned upstream can build and test on x86_64 Linux after the environment supplies a compatible Elixir/Erlang toolchain and normal development libraries.

H1 does not clear host qualification, native Codex execution, D1, E1, E2, F1, production cutover, or the existing independent review gates. The decisive unresolved item is durable cross-process admission and recovery. Symphony should remain a qualified worker/session substrate candidate until SacoCast's durable controller proves that it remains the single dispatch owner across restart, reboot, network loss and authentication failure.
