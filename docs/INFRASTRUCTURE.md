# Infrastructure

## Environment matrix

| Environment | Purpose                           | Compute and data                                                                                     | External integrations                                |
| ----------- | --------------------------------- | ---------------------------------------------------------------------------------------------------- | ---------------------------------------------------- |
| Local       | developer feedback                | Next.js + API locally; disposable/local PostgreSQL; local-compatible storage emulator only if needed | sandbox/test-only keys in ignored `.env` files       |
| CI          | reproducible validation           | ephemeral GitHub runner; no production database or secrets                                           | no live provider calls                               |
| Staging     | integration and release rehearsal | isolated Vercel Services preview/staging, PostgreSQL, bucket, and worker target                      | provider sandboxes and synthetic records only        |
| Production  | customer service                  | Vercel `web`/`api` services, separate worker target, managed PostgreSQL, private R2 bucket           | approved production providers through secret manager |

Never copy production project content, credentials, backups, or object files into lower environments. Each environment has isolated cloud accounts/projects, databases, buckets, domains, identities, and secret scopes.

## Data and storage

PostgreSQL is the transactional source of truth. Use a managed service with encryption, private network access, automated backups/PITR, monitored connections, and a restricted migration role. Application connections use SQLAlchemy pooling with bounded size and `pool_pre_ping`; Alembic is the only schema-change mechanism. Run `alembic upgrade head` once as an approved release task after a tested backup and before dependent code receives traffic. Never revise an applied migration.

Use Cloudflare R2 through its S3-compatible API for opaque-key private objects. Configure a separate bucket per environment; block public access, use least-privilege bucket credentials, and retain original/quarantine/final object prefixes. The API authorizes the requester before issuing a short-lived, purpose-bound signed upload/download URL. Application containers never store production files persistently. Malware scanning, lifecycle retention, legal hold, checksum policy, and signed-URL TTLs are implementation decisions still to be approved.

## Transactional outbox worker

The worker runs the same `apps/api` codebase in a separate daemon/worker target and polls/claims committed `outbox_events`. It uses bounded batches, a lease/visibility timeout, exponential retry with jitter, and idempotent handler keys. A permanently failed event is retained with failure metadata for manual replay/dead-letter review; it is not silently discarded. Worker shutdown stops new claims, finishes or releases leased work within a bounded period, and records outcome safely.

The scheduling/lease implementation is not yet built. It must be backed by PostgreSQL row locking/leases until a measured need and ADR justify a broker. A Vercel request-serving service must not be used as a continuously polling worker; use an approved Vercel daemon/queue design or a separate worker host. Monitor queue age, attempt count, dead-letter count, handler failures, and worker liveness; alert without including project content in monitoring payloads.

## Backup, restore, and migration procedure

1. Verify managed PostgreSQL backup/PITR status and test restoration to an isolated account on a scheduled basis.
2. Verify private bucket lifecycle/versioning/replication policy as selected; test object recovery separately from database recovery.
3. Before a migration, take/verify a recoverable backup, review the Alembic revision and backward compatibility, and rehearse on staging-scale data where risk warrants it.
4. Apply the migration once with the release role, observe migration and API health, then deploy compatible code.
5. Roll forward with a corrective migration where possible. Restore only through the incident process; never edit production tables manually.

RPO/RTO targets, retention duration, backup location, and recovery ownership are unresolved and block a production-readiness claim.

## Cost-control checklist

- Set compute autoscaling limits, sleep/scale-to-zero policy only where it does not break webhooks or workers, and budgets/alerts per environment.
- Size database instances and connection pools to actual load; use backup retention intentionally and review query/index cost before scaling.
- Apply object lifecycle/retention limits, cap upload sizes, track egress/signed-download volume, and segregate test buckets.
- Set email quotas, sender-domain controls, notification deduplication, and provider spend alerts before enabling delivery.
- Set AI per-organization quotas, token/output caps, model allowlists, caching policy, and budget alerts; do not send restricted content without approval.
- Review Vercel bandwidth/function usage, API host CPU/memory/egress, R2 storage/operations, and third-party monitoring volume monthly.
