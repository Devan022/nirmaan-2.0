# Operations Runbook

## Runtime signals

The API exposes `GET /health` for process liveness and `GET /readyz` for database readiness. Health responses are deliberately generic. Every API response includes a validated/generated `X-Request-ID`; structured JSON logs carry the same ID, method, route path, status, and duration. Do not log authorization headers, cookies, request bodies, document names/content, evidence metadata, raw webhooks, credentials, or tenant-sensitive details.

Configure uptime checks for the web site, API liveness, API readiness, and worker liveness. Alert on sustained readiness failure, elevated 5xx rate, latency, database pool saturation, migration failure, outbox age/dead-letter count, object-storage failures, webhook signature failures, and error-monitoring spikes. Route alerts to named on-call ownership before production launch.

## Release and rollback

Only CI-green, reviewed commits merge to `develop`; promotion to `main` is a reviewed release pull request. Verify migration state, `/health`, `/readyz`, web routes, logs, and error monitoring after deployment. Use expand/contract migrations and deploy backward-compatible API/web changes before removing old schema paths.

If a release fails, stop rollout, preserve logs/request IDs, assess database compatibility, and roll back application artifacts only when safe. Prefer a corrective forward migration over restoring a live database. Invoke the incident procedure for confirmed tenant exposure, audit integrity concern, lost data, payment discrepancy, or security event.

## Secrets and access

Use environment-specific managed secret stores with least-privilege service identities. Rotate secrets on personnel/access changes and suspected exposure. Production shell/database access is time-bounded, approved, and audited. Never paste secret values into tickets, chat, logs, GitHub Actions output, screenshots, or committed files.

## Sentry and external monitoring

No monitoring vendor integration is active. Before enabling Sentry or equivalent, approve data processing, region, access roles, retention, scrubbers, sample rates, release naming, alert routing, and a kill switch. Send error metadata and correlation IDs only; block user content, tenant identifiers where unnecessary, documents, evidence, prompts, attachments, payment data, and authentication data.

## Incident minimums

Create incident, security/breach, restore, provider-outage, worker-backlog, and webhook-reconciliation playbooks with owners and escalation contacts before launch. Preserve append-only audit evidence and do not mutate it during diagnosis. Communicate only verified facts; NIRMAAN records must never be presented as an official government approval source.
