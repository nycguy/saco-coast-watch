# INFRA-006-H1 | Independent technical security and package review

**Disposition: REWORK/HOLD for the technical package.**

This review is independent of the H1 dependency-closure handoff. It does not accept the package for installation, host qualification, live integration, D1 acceptance, production, or the INFRA-006 transition trial.

## Review identity and scope

- Repository: `nycguy/saco-coast-watch`
- Coordination branch: `ops/project-coordination`
- Review baseline: `0846547b7d794e17c666a2806b9579ad9caae3a8`
- Assignment: `docs/coordination/INFRA-006-H1-ASSIGNMENT.md`
- Pinned upstream: `openai/symphony@be10a1b79df723d6d7612b5651c8522704dafb2e`
- Reviewed handoff: `docs/coordination/INFRA-006-H1-DEPENDENCY-CLOSURE.md`
- Handoff blob SHA: `ef4413b1c9ffb4d5f3f11d5e57877541d099c4bc`

No credentials, real provider requests, issue dispatch, host provisioning, Oracle, MacBook, Jarvis, paid service, production system, workflow, or upstream repository write was used. No implementation source was changed.

The branch and the target independent-review report were checked immediately before publication. The branch remained at the review baseline and no competing report with this path existed.

## Reproducibility evidence

The complete diff was extracted from the immutable closure report's fenced `diff` block.

| Check | Result |
|---|---|
| Complete patch size | 44,238 bytes |
| Complete patch SHA-256 | `5b3e6d9e457a29ebf5fc578fe7b08c201d55752077b312d186c39ba8201a3afa` |
| Pinned source files retrieved | 8 |
| `git apply --check` against pinned files | PASS |
| `git apply --check -R` after application | PASS |
| Resulting `mix.exs` SHA-256 | `edd93216b849aa0e3bf486e120fb2782d218f04e9d7b5473f28ab41ed5aebc3e` |
| Resulting `mix.lock` SHA-256 | `b1acd9e3167b6cf00eaa791c96005d334c0b437d9c97cf3c7e124b588abb3975` |
| Patch byte identity | PASS against the handoff's stated hash |

Commands used:

```text
git apply --check reported.patch
git apply reported.patch
sha256sum reported.patch elixir/mix.exs elixir/mix.lock
git apply --check -R reported.patch
git diff --check
```

The reported patch is reproducible from the published report and applies cleanly to the pinned source. This verifies the patch text and lock/source identity, not the claimed Elixir build or test results.

## Executable test limitation

The current review executor has no `elixir`, `mix`, or `erl` binary. A secure direct clone attempt against the upstream repository failed with a certificate-chain error caused by the executor environment. TLS verification was not disabled and no alternate insecure acquisition route was used.

Therefore these closure claims were not independently rerun here:

- `mix hex.audit`
- `mix build`
- `mix test`
- coverage
- `mix specs.check`
- Credo lint
- Dialyzer
- actual Elixir regression tests
- actual package archive extraction and installation

This is an environment limitation, not a pass. The prior report's executable results remain reported evidence only.

## Adversarial access-control review

The patched boundary is materially stronger than the pinned upstream, but it is not sufficient for SacoCast.

| Control | Result | Evidence |
|---|---|---|
| Mutating methods POST, PATCH, PUT and DELETE | PASS | `@allowed_methods ["GET"]` |
| Request body | PASS | Non-nil body is rejected |
| Query parameters | PASS | Only nil or an empty map is accepted |
| Absolute URL, encoded path, query, fragment, traversal and alternate path forms | PASS at source level | `safe_path?/1` and exact issue-path regex |
| Configured repository identity | PASS at source level | Path is rebuilt from `repository_for_tool/1` |
| Current issue identity | **FAIL** | Any positive issue number in the configured repository is accepted |
| Successful response-body token redaction | PASS, limited | Recursive value redaction is applied to the success response |
| Error and transport-failure token redaction | **FAIL** | Error reasons are inspected and returned without redaction |
| Child-process common GitHub credential removal | PASS at source level, unexecuted | Common GitHub environment names are added to the unset list |
| Public listener and dashboard disabled | NOT PROVEN | No host or executable service configuration was available to execute |
| Durable single admission authority and restart fencing | NOT PROVEN | Outside this patch and not testable from the available runtime |

### Finding H1-SEC-01: issue authorization is not bound to the assigned issue

**Severity: High. Status: REWORK/HOLD.**

The app-server passes the current issue to the dynamic tool executor in `elixir/lib/symphony_elixir/codex/app_server.ex`, but the tracker boundary does not use it. In the pinned upstream `tracker.ex`, `execute_bound_agent_tool/4` accepts `opts) and forwards only `tracker_settings` to the adapter. The patched `github/agent_tool.ex` then accepts any path matching:

```text
/repos/<configured-owner>/<configured-repo>/issues/<positive-number>
```

The exact source-level probe produced:

```text
current issue:   /repos/octo/repo/issues/42
different issue: /repos/octo/repo/issues/43
other repo:      rejected
encoded/query/traversal forms: rejected
```

Both issue 42 and issue 43 are accepted by the patched normalizer. Repository restriction is therefore present, but issue-level authorization is absent. A worker handling one assigned issue can read unrelated issues in the same repository. This violates the assignment requirement for repository and issue identity and can disclose unrelated private issue content even though mutation is blocked.

Required correction:

1. Bind the expected issue identity into the per-session tool binding.
2. Require the request's issue number, repository and, where available, native issue reference to match that binding.
3. Reject a different issue before the client is called.
4. Add a regression proving that issue 43 cannot be read while issue 42 is assigned.
5. Do not rely on the prompt, labels or the issue title as authorization.

### Finding H1-SEC-02: error-path secret redaction is incomplete

**Severity: High. Status: REWORK/HOLD.**

The patch applies `Client.redact_tool_payload/2` only on the successful client-result path:

```text
rest_response(status, Client.redact_tool_payload(response_body, tracker_settings))
```

The error path instead executes:

```text
failure_response(tool_error_payload(reason))
```

and `tool_error_payload/1` calls `inspect(reason)` directly. The redaction helper is never applied to that reason. A transport or mock error term containing the configured token can therefore be returned in the tool output.

The source-level adversarial probe confirmed the behavioral difference:

```text
success body containing test-token -> [REDACTED]
error reason containing test-token   -> test-token remains present
```

This is a confirmed code-path gap. It does not require a real token or provider request to establish the missing redaction operation.

Required correction:

1. Centralize sanitization before every dynamic-tool response, including success, HTTP error and transport/error terms.
2. Recursively sanitize strings in maps, lists, tuples and structured exception terms, or avoid returning raw inspected terms.
3. Redact every configured secret value and the common GitHub token environment values, not just a token found in one response body.
4. Add regressions for nested response values, HTTP error bodies, transport errors, redirect errors and malformed client terms.
5. Verify logs and child-process diagnostics do not reintroduce the same values.

## Dependency and package review

The authoritative EEF records independently support the reported fixed-version boundaries for the sampled findings:

- `lazy_html` CVE-2026-92106 affects versions before 0.1.13.
- `phoenix_live_view` CVE-2026-64941 is fixed at 1.1.33 in the 1.1 series.
- `yaml_elixir` CVE-2026-140436 affects versions before 2.13.0.
- `ecto` CVE-2026-118391 affects versions before 3.14.3.

The final lock records versions beyond those fixed boundaries, including `lazy_html 0.1.17`, `phoenix_live_view 1.1.36`, `yaml_elixir 2.13.1`, `decimal 3.2.1` and `ecto 3.15.0`. This is consistent with the handoff's claimed dependency direction, but I could not independently execute Hex audit in this environment.

Sources:

- https://cna.erlef.org/cves/CVE-2026-92106.html
- https://cna.erlef.org/cves/CVE-2026-64941.html
- https://cna.erlef.org/cves/CVE-2026-140436.html
- https://cna.erlef.org/cves/CVE-2026-118391.html

## Package delivery finding

### Finding H1-PKG-01: claimed archive and installation manifest are not retrievable

**Severity: High for package handoff. Status: HOLD.**

The closure report claims a 20,239-byte archive:

```text
SacoCast-INFRA-006-H1-Symphony-package.tar.gz
SHA-256 ca7f2a35083b962f247267ca79b40382802eeeb2e6bf31b146ccd0507794f4ab
```

The current public repository contains no matching archive, patch file, `INSTALL-ROLLBACK.md`, `SOURCE-IDENTITY.txt` or `SHA256SUMS) file. The GitHub Actions artifact listing also reports zero artifacts. The complete patch is embedded in the closure report and is reproducible, but the claimed archive itself is not independently retrievable.

Per the assignment, the archive must therefore be treated as unavailable, not as a delivered package. Publish the exact package bytes through an authorized retrievable artifact channel, or publish all package input files and verify their remote readback and hashes. Do not report an installation-ready package until that evidence exists.

## Deployment and host controls

The closure evidence does not prove an executable deployment configuration. The earlier host-independent report contains a future systemd/runbook design, but no host was provisioned and no service was started. The following remain unqualified:

- service-account permissions and filesystem modes
- `NoNewPrivileges`, `PrivateTmp`, `ProtectSystem` and `ReadWritePaths) behavior on the target host
- no public listener and dashboard disablement
- restart and reboot recovery
- network-loss and auth-expiry handling
- token isolation under local and SSH launch paths
- actual rollback from the delivered package

These controls require a separately authorized nonproduction host qualification after the two source-level findings are corrected.

## Final verdict

**Technical package verdict: REWORK/HOLD.**

What passed independently:

- exact patch extraction and SHA-256 verification
- clean application to the pinned upstream files
- reverse application check
- source and lock hash verification
- static deny-by-default checks for method, body, query, repository and path forms
- authoritative advisory-version cross-check for the sampled advisories

What prevents acceptance:

1. The tool can read an arbitrary issue in the configured repository rather than only the assigned issue.
2. Error-path output can expose a secret because redaction is not applied to inspected error reasons.
3. The claimed package archive and installation manifest are not retrievable.
4. The actual Mix audit/build/test gates could not be independently rerun in this executor.
5. Host, service, restart, admission and deployment controls remain design-only.

No production or implementation changes were made. A fresh independent review is required after the corrective patch, actual package delivery, and executable test evidence are available.
