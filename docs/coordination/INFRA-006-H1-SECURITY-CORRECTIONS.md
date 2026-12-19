# INFRA-006-H1 | Corrective security and retrievable package continuation

**Status: corrective source/package handoff published; compiled qualification remains blocked and separate independent acceptance is required.**

This continuation addresses H1-SEC-01, H1-SEC-02 and H1-PKG-01 from the independent review at commit `4e96e54afe8982bd1f711065605f877f101b1658`.

## Scope and boundaries

- Repository: `nycguy/saco-coast-watch`
- Coordination branch: `ops/project-coordination`
- Package publication commit: `205e5534a1486c00bcfb38ecfcaeda76e219fad1`
- Pinned upstream: `openai/symphony@be10a1b79df723d6d7612b5651c8522704dafb2e`
- Prior closure report: `docs/coordination/INFRA-006-H1-DEPENDENCY-CLOSURE.md`
- Independent findings: `docs/coordination/INFRA-006-H1-INDEPENDENT-SECURITY-REVIEW.md`

No credentials, host, Oracle account, MacBook, Jarvis, live provider request, issue dispatch, upstream push, production change, workflow change or additional spend was used. The package is not self-accepted and does not clear H1, D1, E1, E2, F1, host qualification, live integration, the transition trial or production.

## H1-SEC-01 correction: assigned-issue authorization

The corrected patch now binds the current issue in trusted host-side session context:

1. `SymphonyElixir.Codex.AppServer.run/4` inserts the current issue into session options before session creation.
2. `DynamicTool.bind/1` and `Tracker.bind_agent_tools/1` capture the issue's native repository and numeric issue identity.
3. `Tracker.execute_bound_agent_tool/4` passes only the captured binding to the adapter. Caller or model-supplied issue arguments do not override it.
4. `GitHub.AgentTool` requires the exact configured repository and exact bound issue number before invoking the GitHub client.
5. Missing, malformed, stale or mismatched bindings fail closed and prevent client invocation.

The new regression covers issue 43 requested while issue 42 is bound and asserts that the client is not called.

## H1-SEC-02 correction: error and diagnostic secret handling

The corrected patch centralizes GitHub secret handling:

- configured provider token values are collected;
- common `GITHUB_TOKEN`, `GH_TOKEN`, `GITHUB_ENTERPRISE_TOKEN` and `GH_ENTERPRISE_TOKEN` values are included;
- maps, lists, tuples, string values and string keys are recursively sanitized;
- successful response bodies are sanitized;
- HTTP and transport/error payloads are sanitized before dynamic-tool output;
- the new regression injects a fake token into a nested transport error and requires that the raw value is absent.

No real secret was used. Child-process environment stripping from the prior patch remains included.

## H1-PKG-01 correction: remotely retrievable package

The exact package inputs are published under [docs/coordination/infra-006-h1-package](https://github.com/nycguy/saco-coast-watch/tree/ops/project-coordination/docs/coordination/infra-006-h1-package).

| File | Size | SHA-256 |
|---|---:|---|
| [INFRA-006-H1-SECURITY-CORRECTIONS.patch](https://github.com/nycguy/saco-coast-watch/blob/ops/project-coordination/docs/coordination/infra-006-h1-package/INFRA-006-H1-SECURITY-CORRECTIONS.patch) | 53,095 | `32d197e4bff92f201cce59c5ab0503eb2295c007a95c56f834824ff9f901f38b` |
| [mix.exs](https://github.com/nycguy/saco-coast-watch/blob/ops/project-coordination/docs/coordination/infra-006-h1-package/mix.exs) | 3,319 | `edd93216b849aa0e3bf486e120fb2782d218f04e9d7b5473f28ab41ed5aebc3e` |
| [mix.lock](https://github.com/nycguy/saco-coast-watch/blob/ops/project-coordination/docs/coordination/infra-006-h1-package/mix.lock) | 13,080 | `b1acd9e3167b6cf00eaa791c96005d334c0b437d9c97cf3c7e124b588abb3975` |
| [app_server_test.exs](https://github.com/nycguy/saco-coast-watch/blob/ops/project-coordination/docs/coordination/infra-006-h1-package/app_server_test.exs) | 52,487 | `a2df0647136b7d26105be34bf279ab825659ea99d9ca62f4e7f421656601ec82` |
| [github_adapter_test.exs](https://github.com/nycguy/saco-coast-watch/blob/ops/project-coordination/docs/coordination/infra-006-h1-package/github_adapter_test.exs) | 18,402 | `57448b0a5313b5401926a8506be6edab72751031b784319531b559229be10e13` |
| [dependency_security_test.exs](https://github.com/nycguy/saco-coast-watch/blob/ops/project-coordination/docs/coordination/infra-006-h1-package/dependency_security_test.exs) | 1,342 | `c226e1ec68ed271765307f934df80eb6d4a6a776aadb5dc553e49826e9aa51e7` |
| [SOURCE-IDENTITY.txt](https://github.com/nycguy/saco-coast-watch/blob/ops/project-coordination/docs/coordination/infra-006-h1-package/SOURCE-IDENTITY.txt) | 828 | identity manifest |
| [INSTALL-ROLLBACK.md](https://github.com/nycguy/saco-coast-watch/blob/ops/project-coordination/docs/coordination/infra-006-h1-package/INSTALL-ROLLBACK.md) | 3,353 | installation and rollback procedure |
| [PACKAGE-README.md](https://github.com/nycguy/saco-coast-watch/blob/ops/project-coordination/docs/coordination/infra-006-h1-package/PACKAGE-README.md) | 1,194 | package scope and limits |
| [SHA256SUMS](https://github.com/nycguy/saco-coast-watch/blob/ops/project-coordination/docs/coordination/infra-006-h1-package/SHA256SUMS) | 527 | payload checksum manifest |

No binary archive is required. The package is fully reconstructible from the exact UTF-8 inputs.

## Reproducibility evidence

Executed in the isolated scratch reconstruction:

```text
git apply --check corrected.patch                       PASS
git apply corrected.patch                               PASS
git diff --check                                        PASS
git apply --check -R corrected.patch                    PASS
separate clean-checkout apply                          PASS
separate clean-checkout reverse apply                  PASS
mix.exs SHA-256                                         PASS
mix.lock SHA-256                                        PASS
SHA256SUMS -c                                           PASS
remote readback of all 10 package files                 PASS
remote bytes equal local package bytes                  10/10 PASS
```

The package patch was generated against the pinned upstream file set and re-applied in a separate clean scratch checkout. The remote GitHub readback matched every local package input byte-for-byte.

## Compiled test and audit status

The current executor does not contain `elixir`, `mix` or `erl`. The previously qualified x86_64 Elixir 1.19.5 / Erlang OTP 28.5 runtime was not retained in this executor. I did not repeat the prior blocked insecure toolchain acquisition and did not bypass TLS.

Consequently, these gates remain **UNEXECUTED in this continuation**, not passed:

- `mix deps.get`
- `mix hex.audit`
- `mix build`
- `mix format --check-formatted`
- targeted compiled security regressions
- complete non-live test suite
- coverage
- specs check
- lint
- Dialyzer

The lock and dependency files preserve the prior closure candidate, but a fresh audit and compiled test run must be performed by the retained qualified runtime before any installation decision.

## Handoff and next gate

The corrective package is now retrievable and reconstructible. A separate reviewer must independently:

1. retrieve the package from GitHub at or after commit `205e5534a1486c00bcfb38ecfcaeda76e219fad1`;
2. verify `SHA256SUMS);
3. apply the patch to the pinned upstream commit;
4. run the actual Mix audit, build, targeted regressions and complete non-live gates;
5. adversarially verify assigned-issue denial, missing/stale binding denial and error-path secret absence;
6. report independent PASS, REWORK or HOLD.

No self-acceptance or live/production permission is granted by this handoff.
