# INFRA-006-H1 corrected package installation and rollback

This package is a source patch and exact dependency handoff for the pinned upstream only. It is not an authorization to install, authenticate, dispatch, deploy or run Symphony.

## Inputs

Use a clean checkout of openai/symphony at commit be10a1b79df723d6d7612b5651c8522704dafb2e. Retrieve every file in this directory from the same coordination-branch commit. Verify SHA256SUMS before applying anything.

## Secure prerequisites

- Use an owner-authorized isolated nonproduction workspace.
- Use a trusted CA bundle and keep certificate and hostname verification enabled.
- Do not use real GitHub credentials for test runs. Use only fake tokens with local mock transport.
- Do not expose a dashboard or public listener.
- Do not enable live dispatch, automatic merge, deployment, or production access.
- Confirm the exact x86_64 Elixir 1.19.5 / Erlang OTP 28.5 toolchain or independently qualify an equivalent toolchain. ARM64 is unqualified.
- Stop on a missing, stale or ambiguous assigned-issue binding, unknown writer, unknown model/quota, or any unexpected external write.

## Reconstruct and verify

```bash
set -euo pipefail
git clone https://github.com/openai/symphony.git symphony
cd symphony
git checkout --detach be10a1b79df723d6d7612b5651c8522704dafb2e
sha256sum -c /path/to/INFRA-006-H1-package/SHA256SUMS
git apply --check /path/to/INFRA-006-H1-package/INFRA-006-H1-SECURITY-CORRECTIONS.patch
git apply /path/to/INFRA-006-H1-package/INFRA-006-H1-SECURITY-CORRECTIONS.patch
git diff --check
```

The patch must apply only to the pinned commit. The resulting `elixir/mix.exs` and `elixir/mix.lock` must match the checksums in SHA256SUMS.

## Required executable gates

Run in `elixir/` with trusted TLS:

```bash
mix deps.get
mix hex.audit
mix build
mix format --check-formatted
mix test --exclude live_e2e
mix test --cover --exclude live_e2e
mix specs.check
mix lint
mix dialyzer --format short
git diff --check
```

Run the targeted security regressions at minimum:

```bash
mix test test/symphony_elixir/github_adapter_test.exs \
  test/symphony_elixir/app_server_test.exs \
  test/symphony_elixir/dependency_security_test.exs
```

The expected package-level security assertions are:

- issue 43 is denied when issue 42 is the trusted session binding, with no client invocation;
- missing, mismatched and malformed bindings are denied;
- POST, PATCH, PUT and DELETE remain denied;
- alternate repository, encoded, traversal, query, fragment, body and nonempty parameter paths remain denied;
- configured and common GitHub token values are absent from success, HTTP-error, transport-error and nested diagnostic output;
- common GitHub credential environment names remain stripped from child processes;
- dependency lock remains at the stated fixed versions.

Do not claim these gates passed unless they actually execute successfully.

## Rollback

From the patched clean checkout:

```bash
git apply --check -R /path/to/INFRA-006-H1-package/INFRA-006-H1-SECURITY-CORRECTIONS.patch
git apply -R /path/to/INFRA-006-H1-package/INFRA-006-H1-SECURITY-CORRECTIONS.patch
git checkout --detach be10a1b79df723d6d7612b5651c8522704dafb2e
git clean -fdx
```

Stop any local test process before rollback. Never run rollback against production or a workspace containing unrelated user work.

