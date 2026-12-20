# INFRA-006 Codex capability observations

These are bounded, non-dispatch observations made in the E1 executor. They
are evidence of interface availability, not evidence of native-provider
qualification or permission to start a live transition.

| Capability | Observed behavior | Harness disposition |
| --- | --- | --- |
| Codex CLI | `codex-cli 0.172.0-alpha.2` ran locally. Help exposes `exec`, `review`, `resume`, `fork`, `queue`, `worktree`, `--json`, `--output-schema`, sandbox and approval controls. | Use as a candidate adapter only after provider receipt and model/tier gates. |
| Non-interactive execution | `codex exec --help` exposes stdin prompts, `--json`, resume/fork, ephemeral sessions, output schemas, worktree, sandbox and approval options. | Documented interface; no live model call was made because provider reachability failed and no spend/dispatch was authorized. |
| App-server | `codex app-server --print-startup-config` returned `appServerVersion=0.172.0-alpha.2`; `generate-json-schema --experimental` succeeded and emitted v1/v2 JSON-RPC schemas, including lifecycle notifications and permission-approval requests. | Protocol surface exists; daemon/server lifecycle and trusted receipt mapping remain unqualified. |
| Permissions | CLI help exposes read-only/workspace-write/danger sandbox modes, on-request/never approval, automatic approval and dangerous bypass switches. `codex doctor --summary --json` observed managed restricted filesystem, `OnRequest`, and no explicit filesystem paths. | Deterministic admission must remain outside the agent; never use bypass flags for this assignment. |
| Lifecycle events | `codex exec --json` and app-server notification schemas are available as interfaces. No actual provider event stream was started. | Treat events as hints until correlated with an immutable task/intent/receipt and reconciled after restart. |
| Native subagent | A bounded native `spawn_agent` probe actually started and returned a result without changing files; the returned result itself stated that native subagent qualification is not present in the repository evidence. | Capability exists as a supporting role, not an independent reviewer or autonomous admission authority. |
| Skills | Repository/cloud skills were loaded through the skills interface and the runtime/browser guidance was read before use. | Skill instructions are available when explicitly selected; automatic activation in a fresh session remains unverified. |
| SDK | No `openai`, `codex`, or `agents` Python package was installed in the executor. No SDK route was invoked. | Do not add an SDK dependency; app-server/CLI are the available Codex interfaces here. |
| Git worktrees | `git worktree add` created an isolated `/workspace/infra-006-e1` checkout from the accepted D1 branch. | Reusable deterministic isolation for parallel lanes; writer ownership still comes from the D1 journal. |
| Provider independence | The E1 fixture uses a provider-neutral bounded JSONL client and a fake provider with durable idempotency. | Suitable offline contract only; native Codex/Symphony adapters need separate qualification. |

## Benchmark note

The requested Claude Code best-practices URL returned HTTP 403 to the runtime
and failed to open in the Cloud browser with a tunnel error. Therefore no
Claude-specific capability is promoted from that page. The executable benchmark
used here is the same durable control principle already required by the
assignment: deterministic preflight, isolated worktree, write-ahead intent,
bounded retries, explicit test gates, immutable evidence, independent review,
and lookup-before-retry after an ambiguous process failure.
