# Mandatory owner stop-work notification policy

Owner direction, December 14, 2026 ET. Applies to Jarvis and every SacoCast development lane, including research, engineering, QA, infrastructure, planning and independent review. Development-program alerts are private to Mike, not SacoCast subscriber notifications.

## Trigger and responsibility

Jarvis must proactively notify Mike at detection of any new unexpected lane or program-wide stop-work condition, including terminal work without safe successor admission, failed callback or missed follow-up, exhausted included allowance, missing required model/effort, unavailable connection/auth/access, dependency or approval hold, execution uncertainty, pause or expiry. Notify even if Mike need not act. Distinguish expected completion or planned hold from unexpected interruption; never infer confirmed idleness from stale GitHub commits. An affected lane must not stop independently eligible work.

At each terminal/review transition, record either a verified single successor admission, or the exact stop/unknown reason and next release trigger. Notify at detection using supported private owner communication; do not defer to the next routine report. Aim for within 15 minutes where supported; this is a target, not an established delivery guarantee. If immediate communication fails or is unavailable, record the limitation and use an already authorized private fallback when available. Do not claim delivery without evidence.

## Required alert content

- STOP-WORK (lane or program) or EXECUTION STATE UNKNOWN; planned or unexpected.
- Affected assignment(s), last independently verified activity and timestamp, remaining active/blocked/unknown lanes.
- Specific cause or explicitly unknown, duration where known, attempted recovery, next safe action and trigger.
- Whether owner intervention is required, with the smallest exact decision/action if needed.
- Relevant sanitized GitHub evidence links.

Deduplicate unchanged alerts after initial notice. Remind after six hours unresolved or material change, and notify on verified recovery. Never suppress a newly detected distinct incident because another incident was previously reported. Do not wait six hours to send the initial alert.

## Independent fallback and acceptance

The existing hourly Liveness Watchdog is separately instructed to detect and report these conditions at its first available check, independently of Jarvis. It remains read-only, cannot dispatch/restart sessions, and may see only durable evidence rather than native live state. Project Watch remains independent and unchanged. Hourly schedule is not a real-time guarantee. Owner-visible iPhone notification delivery and actual live stop/recovery behavior must be demonstrated under LIVE-02/03/04/05/06; configuration or saved results are not delivery proof. Do not mark any new acceptance case passed solely because this policy is registered.

No additional dispatch, account, permission, cost, GitHub Actions, production, release or subscriber-notification authority. Existing model, scientific and security restrictions remain.
