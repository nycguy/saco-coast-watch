# NOTIFY-001 infrastructure alternatives

This comparison is a planning qualification, not authorization to provision or deploy any service. Published limits are time-sensitive and must be rechecked by NOTIFY-003 against the actual owner account before activation.

| Candidate | Published no-cost evidence | Strengths | Risks and limits | Decision |
|---|---|---|---|---|
| GitHub Pages + GitHub Actions | Public-repository standard Actions runners have no billable minutes; scheduled workflows may be delayed and public-repository schedules can be disabled after 60 days of inactivity | Existing frontend, branding, tests and data publication; no new host | Not a private subscription store; schedule latency is not a notification SLA; repository workflows cannot safely hold VAPID private keys in frontend/public context | Keep Pages for frontend and Actions for tests/data/publication, not sole notification scheduler |
| Cloudflare Worker + D1 | Workers Free documents 100,000 requests/day, 10 ms CPU/invocation, 128 MB memory and five Cron Triggers/account. D1 Free documents 5 million rows read/day, 100,000 rows written/day and 5 GB total storage | Existing Worker/D1 code, VAPID secrets, HTTP endpoints, scheduled handler and relational lifecycle storage; no new vendor | Free limits are hard; D1 queries fail after daily limits; 10 ms CPU requires small handlers; Cron is UTC and may take up to 15 minutes to propagate changes | Recommended target, with strict bounds, indexes, spending/account safeguards and graceful degradation |
| Cloudflare KV | Free limits document 100,000 reads/day, 1,000 writes/day, 1 GB storage and 1,000 list requests/day | Good for small immutable configuration/cache values | Event and preference lifecycle is relational; per-device writes could exhaust free quota; eventual-consistency semantics complicate deduplication | Do not use for primary subscription/event state |
| Firebase Cloud Messaging | Firebase documents Cloud Messaging as no-cost | Cross-platform provider and mature mobile ecosystem | Adds a vendor SDK/control plane and token model to a standards-based Web Push/VAPID path; future service coupling and privacy/operational review | Evaluate only as fallback if standards-based path fails a tested platform requirement |
| Supabase Edge Functions + database | Current docs document a Free Edge Function limit of 150 seconds wall clock and 2 seconds CPU, plus plan-specific quotas | Familiar API/database model and managed secrets | Adds another vendor and separate quota/billing policy; not needed because existing Worker/D1 already provides the required bounded backend | Not selected |

## Recommended zero-cost posture

Use GitHub Pages for the public PWA, existing GitHub Actions for validated source/publication workflows and the existing separated Cloudflare Worker/D1 for private notification operations. Keep the Cloudflare account on a no-cost plan with no automatic paid upgrade. Add a measured budget guard in the Worker and an owner-visible operational check for request, D1 row and storage headroom. If any free-tier ceiling is reached, the system must stop optional processing, retain data, log the reason privately and avoid paid fallback.

The backend should not fetch every source for every device. Evaluate each source once per scheduled cycle, normalize a compact event snapshot, filter devices by location/category/severity/lead-time and enqueue only material transitions. Indexed queries and bounded batches are mandatory.

## Scheduling recommendation

Use a Cloudflare Cron Trigger for the Worker-side evaluation and queue drain because it is independent of whether GitHub Pages is open and is not subject to GitHub Actions schedule suspension. Keep GitHub Actions as a data/publication path and optional backup dispatch, not as the only trigger. Cron expressions are UTC; schedule windows and notification quiet hours must be stored/evaluated explicitly in the user's configured timezone.

No provider in this table supplies a guaranteed emergency-alert SLA. SacoCast must say that it supplements official NWS and emergency systems.

## Reverification requirements

Before any provisioning or production change, NOTIFY-003 must recheck official pricing/limits, actual account plan and billing lock, current Worker/D1 headroom, cron quota, domain/route configuration, Web Push endpoint reachability and repository secret permissions. The result must be recorded with date, account scope and no secret values.

## Official sources

- GitHub Actions billing: https://docs.github.com/en/actions/concepts/billing-and-usage
- GitHub workflow schedule behavior: https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows
- Cloudflare Workers pricing: https://developers.cloudflare.com/workers/platform/pricing/
- Cloudflare Workers limits: https://developers.cloudflare.com/workers/platform/limits/
- Cloudflare Cron Triggers: https://developers.cloudflare.com/workers/configuration/cron-triggers/
- Cloudflare D1 pricing: https://developers.cloudflare.com/d1/platform/pricing/
- Cloudflare KV limits: https://developers.cloudflare.com/kv/platform/limits/
- Firebase Cloud Messaging: https://firebase.google.com/products/cloud-messaging
- Firebase pricing: https://firebase.google.com/pricing
- Supabase Edge Function limits: https://supabase.com/docs/guides/functions/limits
- Supabase pricing: https://supabase.com/pricing

