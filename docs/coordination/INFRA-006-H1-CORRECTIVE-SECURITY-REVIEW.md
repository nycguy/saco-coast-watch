# INFRA-006-H1 | Independent corrective security/package re-review

Status: **HOLD / REWORK**

Date: 2026-12-19 ET  
Assignment: `docs/coordination/INFRA-006-H1-ASSIGNMENT.md`  
Review checkpoint: `471c0dbe7bb3771fe339af9c9a25d6408de7fb8b`  
Package commit: `205e5534a1486c00bcfb38ecfcaeda76e219fad1`  
Corrective report reviewed: `063821c04780ed0ce45b6c37f2d6674c09ccf811`  
Pinned upstream: `openai/symphony@be10a1b79df723d6d7612b5651c8522704dafb2e`

This is an independent technical re-review. It does not accept the package, qualify a host, authorize installation, authorize live dispatch, or change production. No credentials, live requests, infrastructure, paid service, or source implementation change was used.

## Definitive verdict

The ten package files are retrievable and their published content checksums verify. The package is nevertheless **not reproducible against the stated pinned upstream**.

The published `INFRA-006-H1-SECURITY-CORRECTIONS.patch` has base blob IDs from a different source tree. A fresh checkout reconstructed from the pinned upstream commit fails `git apply --check`, including failures in `dynamic_tool.ex`, `mix.exs`, and `mix.lock`. All ten existing-file patch base IDs compared in this review are mismatches. Therefore:

- H1-PKG-01: **REWORK required**. The package files are retrievable, but the advertised complete patch cannot be applied to the advertised pinned source.
- H1-SEC-01: **UNVERIFIED / HOLD**. The patch text contains the intended trusted assigned-issue binding and denial logic, but the corrected source was not compiled or executed from the pinned upstream package.
- H1-SEC-02: **UNVERIFIED / HOLD**. The patch text contains centralized recursive redaction on success and error paths, but compiled regression evidence for this corrected package is absent.
- Dependency/build/regression gates: **UNEXECUTED** for this corrected package. Prior closure results are not transferable to a corrected source that cannot be reconstructed and was not compiled in this review.

No installation or live/production acceptance is justified.

## Remote package retrieval and integrity

All ten authorized files were fetched from `ops/project-coordination`. Remote blob readback and SHA-256 verification were performed independently.

| File | Remote blob | SHA-256 |
|---|---|---|
| `INFRA-006-H1-SECURITY-CORRECTIONS.patch` | `251cdcb6702e2c20c7b63330e67a8ec8a1e3f6f1` | `32d197e4bff92f201cce59c5ab0503eb2295c007a95c56f834824ff9f901f38b` |
| `mix.exs` | `aadf620b8ba039e088810aad981fc530a27e13fa` | `edd93216b849aa0e3bf486e120fb2782d218f04e9d7b5473f28ab41ed5aebc3e` |
| `mix.lock` | `dc825670e9f8fc74a05c12bba9a6da37cb4b92fb` | `b1acd9e3167b6cf00eaa791c96005d334c0b437d9c97cf3c7e124b588abb3975` |
| `app_server_test.exs` | `dd8cf035558337313e3cd031dd1ac1d5b6b5acfc` | `a2df0647136b7d26105be34bf279ab825659ea99d9ca62f4e7f421656601ec82` |
| `github_adapter_test.exs` | `07aa6107d1317cf87ba71d9aa6e712d4f06083cf` | `57448b0a5313b5401926a8506be6edab72751031b784319531b559229be10e13` |
| `dependency_security_test.exs` | `bb818b8dd543b9d192aa50f36591b8ad6a518cc2` | `c226e1ec68ed271765307f934df80eb6d4a6a776aadb5dc553e49826e9aa51e7` |
| `SOURCE-IDENTITY.txt` | `602644a0389f84a37135716b7d939d523e7af2da` | readback file present |
| `INSTALL-ROLLBACK.md` | `4f2d6f4a09a0fb3747b222725b267094bffa0e52` | readback file present |
| `PACKAGE-README.md` | `e6a236d30e6c2e8f1fff1f112e0936395da062d8` | readback file present |
| `SHA256SUMS` | `f82e1283c78316dc12aca6e90fade03401281456` | manifest readback present |

The published manifest command completed successfully:

```
sha256sum -c SHA256SUMS
# 6 package checks: OK
```

The six payload hashes listed in the manifest all passed. The four metadata/instruction files were also retrieved byte-for-byte; the manifest intentionally covers the six source/test payloads only. No private keys, GitHub token values, credentials, binary toolchains, caches, or private local paths were found in the package inputs. The only token-like values are explicit synthetic test fixtures such as `test-token`.

## Independent pinned-source reconstruction

The pinned upstream files were fetched at `be10a1b79df723d6d7612b5651c8522704dafb2e`, placed in a fresh local Git checkout, and compared to the patch's `index OLD..NEW` base IDs.

All ten existing-file patch bases mismatched:

| File group | Pinned upstream blob | Patch base | Result |
|---|---|---|---|
| app server | `ae3db622f3e88f7109fafd878619e0915eb47246` | `35ebb4d` | MISMATCH |
| dynamic tool | `505c9cbe46030bcb4a79bda09884fed08e7a75c7` | `c933038` | MISMATCH |
| config schema | `6ebb278faca9e9e112058fb0817e6a7aa1201214` | `9e243ea` | MISMATCH |
| GitHub agent tool | `9b42aa767f22778d9b91d05ad29cc145a8ce722d` | `06e1a42` | MISMATCH |
| GitHub client | `8bd63c1b737b7ab570f6bd0721b8921b6fc3ce5d` | `88c811b` | MISMATCH |
| tracker | `f588e6369427e79059ca66bd7415740d78b94fcf` | `0db5d98` | MISMATCH |
| `mix.exs` | `f224c0ecaa472fc9705a366ed53302908318a7d8` | `4c58c15` | MISMATCH |
| `mix.lock` | `c8ef36ee849b44175ee60d3337ca43fb1b77dce3` | `a1abb76` | MISMATCH |
| app-server tests | `4b23aed554dbabb7044e67c678ae517417e9dca9` | `f4972ee` | MISMATCH |
| GitHub adapter tests | `24758530aa20eb4033e986e7f7af87cb34f010ea` | `841fff9` | MISMATCH |

Actual reconstruction command:

```
git apply --check ../review-package/INFRA-006-H1-SECURITY-CORRECTIONS.patch
```

Observed result:

```
error: patch failed: elixir/lib/symphony_elixir/codex/dynamic_tool.ex:10
error: elixir/lib/symphony_elixir/codex/dynamic_tool.ex: patch does not apply
error: patch failed: elixir/mix.exs:119
error: elixir/mix.exs: patch does not apply
error: patch failed: elixir/mix.lock:1
error: elixir/mix.lock: patch does not apply
```

Because the patch does not apply to the stated base, clean apply, reverse-apply, resulting-source hash, and rebuilt-package claims cannot be accepted for this package. The package's `mix.exs` and `mix.lock` are retrievable final files, but that does not repair the non-applicable complete patch.

## Static security review

The corrected patch text contains the following intended controls:

- App-server session setup passes the trusted issue into the session binding.
- Dynamic-tool binding carries repository, native issue number, and nonempty trusted issue identity.
- GitHub tool normalization allows only GET, canonical configured-repository issue paths, empty/null parameters, and no request body.
- Assigned repository and issue number must exactly match the trusted binding before the client callback.
- The bound assigned issue is written into adapter options after caller options, preventing a caller-supplied override through the execution options.
- Response and error paths invoke centralized payload redaction.
- Redaction recursively traverses binaries, lists, map keys and values, and tuples, and includes configured plus common GitHub credential environment names.
- The package tests include issue 43 versus assigned issue 42, unsafe method/path/parameter/body cases, no-client-call denial, nested fake-token error output, and child-environment secret stripping assertions.

These are source-text observations only. They are not executable proof because the package patch does not apply to the pinned source and this executor has no Elixir/Mix/Erlang runtime.

## Runtime and executable gate status

The one bounded runtime qualification check found:

```
elixir=
mix=
erl=
arch=x86_64
local_source=absent
```

No certificate bypass, insecure download, repeated unchanged acquisition attempt, package installation, credential setup, live request, or host provisioning was performed.

The following gates are therefore **UNEXECUTED**, not passed:

- Elixir compilation and `mix deps.get`
- `mix hex.audit`
- `mix build`
- `mix format --check-formatted`
- targeted corrected-package security regressions
- complete non-live regression suite and coverage
- `mix specs.check`
- `mix lint`
- `mix dialyzer --format short`
- compiled secret-redaction, assigned-issue, child-environment, and transport-error adversarial tests

The prior closure's 297-test, 31-targeted-test, clean-audit and build results apply to its earlier tested tree and do not validate this corrected package.

## Required correction

Regenerate the complete corrective patch from exactly `openai/symphony@be10a1b79df723d6d7612b5651c8522704dafb2e), including the prior dependency/security closure and the H1 corrections. Verify in a new clean checkout:

```
git apply --check INFRA-006-H1-SECURITY-CORRECTIONS.patch
git apply INFRA-006-H1-SECURITY-CORRECTIONS.patch
git diff --check
git apply --check -R INFRA-006-H1-SECURITY-CORRECTIONS.patch
sha256sum -c SHA256SUMS
```

Then rerun the full corrected-package Mix security/build/non-live suite with a trusted, independently available x86_64 toolchain. A separate independent review remains required after correction. ARM64, host qualification, live integration, D1 acceptance and production deployment remain outside this verdict.

## Scope protection

Only this review report is being published. No source, dependency, package, workflow, deployment, host, credential, external issue, or production state was changed.
