# INFRA-006-H1 corrected retrievable package

This directory contains the exact UTF-8 input files needed to reconstruct the corrected Symphony package. No binary archive is required. The package is restricted to source, dependency lock, regression tests, identity, checksum and installation/rollback instructions.

Contents:

- `INFRA-006-H1-SECURITY-CORRECTIONS.patch`: complete patch against the pinned upstream commit.
- `mix.exs` and `mix.lock`: exact dependency declarations and lock.
- `app_server_test.exs`, `github_adapter_test.exs`, `dependency_security_test.exs`: changed and new regression tests.
- `SOURCE-IDENTITY.txt`: upstream and patch identity.
- `INSTALL-ROLLBACK.md`: secure reconstruction, executable gates and rollback.
- `SHA256SUMS`: checksums for every retrievable package input.

The patch includes the previous dependency/security hardening and the new H1 corrections. The corrected package is not accepted for installation, live dispatch, host qualification or production. A separate independent review remains required.

The retained qualified x86_64 Elixir/Mix runtime was not available in the current executor. No compiled test result is claimed by this handoff.

