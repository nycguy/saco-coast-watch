# INFRA-005 Phase A support and cost evidence matrix v1

Observed: 2026-12-14 UTC in the retained Codex Cloud environment. This is a
documentation and capability-qualification record, not an entitlement or
acceptance claim.

## Ranked routes

| Rank | Route / source | What is documented or observed | Status for SacoCast | Cost / security disposition | Next gate |
|---|---|---|---|---|---|
| 1 | Native Codex Cloud controls; selected environment status | The selected environment is connected/running with enforced restricted networking. The assignment and register require GPT-5.6 Luna High, high effort, Standard included usage. The status tool does not expose a model/effort/entitlement receipt, native session continuation, or Mac-disconnection signal. | Runtime availability observed; exact model/effort and subscription entitlement not independently observable from this tool. | No credentials, API key, purchased credits, new account, permission or provider request used. | A supported launch/session receipt and independently reviewable allowance provenance are required before Phase C. |
| 2 | OpenAI Sign in with ChatGPT / compatible programmatic interfaces: [quickstart](https://developers.openai.com/siwc/quickstart), [client ID](https://developers.openai.com/siwc/request-client-id), [token sharing and models](https://developers.openai.com/siwc/token-sharing-open-source/models-and-inference), [cookbook](https://developers.openai.com/cookbook/articles/sign-in-with-chatgpt) | These are the first-party references named by the assignment for sign-in, client registration, token sharing and model/inference boundaries. Read-only retrieval was attempted from this environment and returned CONNECT 403 under the enforced network policy. | Official current support and exact model/entitlement relationship remain unverified in this run. No auth, client registration, token exchange or inference request was attempted. | Reject as a qualification route until current docs, account eligibility, protected storage and zero-incremental-cost provenance are independently verified. | Phase C remains blocked. |
| 3 | GitHub Actions [billing and usage](https://docs.github.com/en/actions/concepts/billing-and-usage) and [secure use](https://docs.github.com/en/actions/reference/security/secure-use) | Four existing workflow files and their trigger declarations were inspected read-only from the baseline. No workflow was dispatched, edited or activated. | Trigger inventory is observed; public-runner limits, billing treatment and security guidance were not independently refreshed because official-doc retrieval returned CONNECT 403. | No Actions minutes, artifacts, secrets, permissions, schedules or external service calls used. Existing production triggers remain untouched. | A separately authorized manual synthetic CI design would need explicit cost/permission review; not part of Phase B. |
| 4 | Native regular Chat / Work planning and independent review | The coordination assignment requires regular GPT-6.2 High planning/review and GPT-5.6 Luna High Work/Codex execution, but this retained executor exposes no native Chat/Work launch, continuation, or independent-review control. | Unverified; synthetic adapter contracts are not native capability evidence. | No prompt relay, session launch, auth, connector use or external messaging performed. | Independent regular Chat review and Work-specific capability must be separately observed before Phase D. |
| 5 | Cloud-only Mac-disconnected certification | No real Mac disconnect, native Work session, real included-usage request, or cross-mode continuation was performed. | Blocked, not inferred from branch state or mocks. | Prototype evidence is synthetic and cannot upgrade LIVE/ORCH acceptance. | Requires Phase A positive supported-interface evidence, exact model/effort, authorization, allowance provenance and owner-approved bounded observation. |

## Read-only trigger inventory

The Phase B evidence records four baseline workflow files and their SHA-256
digests in `PHASE-B-SYNTHETIC-EVIDENCE-v1.json`. Observed trigger keys were
`push`, `schedule`, `workflow_dispatch` and/or `repository_dispatch`. No Action
was executed and no workflow file was changed.

## Phase A disposition

- Verified in this environment: selected Cloud runtime connected/running;
  restricted network policy enforced; requested assignment branch and baseline;
  existing workflow trigger declarations read-only; no secrets or runtime
  variables exposed; synthetic prototype is standard-library-only.
- Not verified: subscription entitlement, exact native model/effort receipt,
  supported Codex CLI/SDK/App Server sign-in route, Sign in with ChatGPT
  eligibility, native Work/regular Chat continuation, independent GPT-6.2 High
  review control, and Mac-disconnected certification.
- The official documentation GET attempts were read-only and failed with
  environment-level `CONNECT tunnel failed, response 403`; this is recorded as
  an evidence limitation, not a claim about the official documentation.
- Phase C and D remain explicitly blocked. The synthetic Phase B result does
  not qualify live orchestration, unattended dispatch, production workflows,
  account access, API inference, or the existing release queue.

